import asyncio, json, math, os, re, sys, urllib.request
from pathlib import Path
from dotenv import load_dotenv
from tts_tamil import synthesize_tamil

load_dotenv()
CAST_PATH = Path("config/cast_bible.json")

def load_cast_bible():
    return json.loads(CAST_PATH.read_text(encoding="utf-8")) if CAST_PATH.exists() else {}

PROMPT = """Output ONLY valid JSON (no markdown) for a 35s Tamil YouTube Short (1080x1920, 60fps).
Exact keys required:
{"titleTa":"...","youtubeTitle":"... #shorts","youtubeDescription":"...","youtubeTags":["TamilStories","Shorts"],"narrationTa":"70-90 words in pure natural Tamil script (no English words)","scenes":[{"id":"scene_1","weight":1.0,"cameraKeyframes":[{"frame":0,"zoom":1.0,"x":0,"y":0},{"frame":300,"zoom":1.07,"x":0,"y":-14}],"payload":{"kind":"dialogue","setting":"village","chapterBadgeTa":"புதிர் 1","speakerNameTa":"தாத்தா","bubbleTextTa":"...","propBadgeTa":"யோசித்துப் பாருங்கள்!","actors":[{"id":"thatha","facing":"right","emotion":"explaining","pose":"pointing","heldProp":"locked_chest","isSpeaking":true},{"id":"ravi","facing":"left","emotion":"thinking","pose":"thinking_chin","heldProp":"magnifying_glass","isSpeaking":false}]}}]}
Rules: Use 3-4 scenes. Keep the same 2 cast IDs ("ravi","meena","thatha","king","student") and same "setting" ("village","palace","room","office","outdoor","classroom"). Emotions: neutral,thinking,surprised,happy,confused,explaining. Poses: idle,explaining,thinking_chin,pointing,hands_up. Props: none,magnifying_glass,locked_chest,clock,book,torch,scroll. Pure Tamil script only."""

def parse_json(raw):
    txt = re.sub(r"^```json\s*|\s*```$", "", raw.strip(), flags=re.MULTILINE).strip()
    s, e = txt.find("{"), txt.rfind("}")
    if s != -1 and e > s:
        txt = txt[s:e+1]
    obj = json.loads(txt)
    if isinstance(obj, dict) and "scenes" not in obj and len(obj) == 1:
        inner = next(iter(obj.values()))
        if isinstance(inner, dict):
            obj = inner
    return obj

def find_narration(spec, fallback):
    for k in ("narrationTa", "narration", "voiceoverTa", "voiceover", "scriptTa", "script", "storyTa", "story"):
        v = spec.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()
        if isinstance(v, list):
            joined = " ".join(str(x).strip() for x in v if str(x).strip())
            if joined:
                return joined
    lines = []
    for sc in spec.get("scenes", []):
        p = sc.get("payload", {}) if isinstance(sc, dict) else {}
        for f in ("bubbleTextTa", "headlineTa", "headerTa", "questionOrHookTa", "subTextTa"):
            t = p.get(f)
            if isinstance(t, str) and t.strip() and t.strip() not in lines:
                lines.append(t.strip())
    return " ".join(lines) if lines else fallback

def normalize_payload(p, title, cast):
    kind = p.get("kind", "dialogue")
    if kind == "dialogue":
        p.setdefault("setting", "village")
        p.setdefault("chapterBadgeTa", "சிந்தனைக் கதை")
        p.setdefault("bubbleTextTa", title)
        actors = p.get("actors") or [
            {"id": "thatha", "facing": "right", "emotion": "explaining", "pose": "pointing", "heldProp": "locked_chest", "isSpeaking": True},
            {"id": "ravi", "facing": "left", "emotion": "thinking", "pose": "thinking_chin", "heldProp": "magnifying_glass", "isSpeaking": False},
        ]
        p["actors"] = actors
        for i, a in enumerate(actors):
            cid = a.get("id", "thatha" if i == 0 else "ravi")
            prof = cast.get(cid, {})
            a["id"] = cid
            a["nameTa"] = prof.get("nameTa") or a.get("nameTa") or "ரவி"
            a.setdefault("facing", "right" if i == 0 else "left")
            a.setdefault("emotion", "explaining")
            a.setdefault("pose", "explaining" if a.get("isSpeaking") else "idle")
            a.setdefault("heldProp", "none")
            a.setdefault("isSpeaking", i == 0)
    elif kind == "fact":
        p.setdefault("badgeTa", "அறிவியல் உண்மை")
        p.setdefault("questionOrHookTa", p.get("descriptionTa") or title)
        for m in p.get("metrics", []):
            m["value"] = float(m.get("value") or m.get("numericValue") or 0)
            m["maxBarValue"] = float(m.get("maxBarValue") or m["value"] or 100)
    elif kind == "science":
        p.setdefault("headerTa", title)
        p.setdefault("svgViewBox", "0 0 846 680")
        for i, path in enumerate(p.get("basePaths", [])):
            path.setdefault("id", f"p_{i}")
            path["durationFrames"] = min(int(path.get("durationFrames", 40)), 55)
            path["startFrameOffset"] = min(int(path.get("startFrameOffset", i * 15)), 90)
            if path.get("flowParticles") is True:
                path["flowParticles"] = {"count": 7, "color": path.get("stroke", "#FACC15")}
    elif kind == "timeline":
        p.setdefault("badgeTa", "முக்கிய நிகழ்வுகள்")
        p.setdefault("headerTa", title)
    return p

def call_llm_json(topic, genre, cast=None):
    cast = cast if cast is not None else load_cast_bible()
    model = os.getenv("OLLAMA_MODEL", "gemma4:e4b")
    print(f"Generating Tamil storyboard with {model}...")
    body = json.dumps({
        "model": model,
        "messages": [
            {"role": "system", "content": f"{PROMPT}\nCAST_BIBLE:{json.dumps(cast, ensure_ascii=False)}"},
            {"role": "user", "content": f'Topic: "{topic}" | Genre: "{genre}". Output JSON with narrationTa and scenes.'},
        ],
        "stream": False,
        "format": "json",
        "options": {"temperature": 0.6},
    }).encode("utf-8")
    req = urllib.request.Request(os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat"), data=body, headers={"Content-Type": "application/json"}, method="POST")
    with urllib.request.urlopen(req, timeout=240) as resp:
        return parse_json(json.loads(resp.read().decode("utf-8"))["message"]["content"])

def build_manifest(spec, slug, genre, cast=None):
    cast = cast if cast is not None else load_cast_bible()
    Path("out").mkdir(parents=True, exist_ok=True)
    title = spec.get("titleTa") or spec.get("title") or "சிந்தனைக் கதை"
    narration = find_narration(spec, title)
    audio_rel = f"assets/{slug}.mp3"
    timings_abs = Path("out") / f"{slug}_timings.json"
    asyncio.run(synthesize_tamil(narration, Path("public") / audio_rel, timings_abs))
    tdata = json.loads(timings_abs.read_text(encoding="utf-8"))
    total_frames = max(600, math.ceil((tdata["totalDurationMs"] / 1000.0) * 60))
    scenes = spec.get("scenes") or [{"id": "scene_1", "weight": 1.0, "payload": {"kind": "dialogue", "bubbleTextTa": title}}]
    w_sum = sum(float(s.get("weight", 1.0)) for s in scenes) or 1.0
    cursor, built = 0, []
    for idx, s in enumerate(scenes):
        dur = max(120, total_frames - cursor) if idx == len(scenes) - 1 else max(150, round((float(s.get("weight", 1.0)) / w_sum) * total_frames))
        cam = s.get("cameraKeyframes") or [{"frame": 0, "zoom": 1.0, "x": 0, "y": 0}, {"frame": dur - 1, "zoom": 1.07, "x": 0, "y": -16}]
        cam[-1]["frame"] = dur - 1
        built.append({"id": s.get("id", f"scene_{idx+1}"), "startFrame": cursor, "durationInFrames": dur, "cameraKeyframes": cam, "payload": normalize_payload(s.get("payload", {}), title, cast)})
        cursor += dur
    manifest = {
        "id": slug, "genre": genre, "titleTa": title,
        "youtubeTitle": spec.get("youtubeTitle") or f"{title} #shorts",
        "youtubeDescription": spec.get("youtubeDescription") or f"{title} #TamilStories #Shorts",
        "youtubeTags": spec.get("youtubeTags") or ["shorts", "tamil", "logical stories"],
        "fps": 60, "width": 1080, "height": 1920, "audioFile": audio_rel,
        "cast": cast, "words": tdata["words"], "scenes": built,
    }
    mpath = Path("out") / f"{slug}_manifest.json"
    mpath.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Manifest ready -> {mpath} ({cursor} frames @ 60fps)")
    return mpath

if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(1)
    c = load_cast_bible()
    sl = sys.argv[3] if len(sys.argv) > 3 else re.sub(r"[^a-z0-9]+", "_", sys.argv[1].lower()).strip("_")[:36] or "tamil_short"
    build_manifest(call_llm_json(sys.argv[1], sys.argv[2], c), sl, sys.argv[2], c)
