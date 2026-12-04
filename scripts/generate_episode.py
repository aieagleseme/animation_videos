from __future__ import annotations
import asyncio, json, math, os, re, sys, urllib.request
from pathlib import Path
from dotenv import load_dotenv
from tts_tamil import synthesize_tamil

load_dotenv(dotenv_path=Path(".env"), override=True)
CAST_PATH = Path("config/cast_bible.json")

def load_cast_bible() -> dict:
    return json.loads(CAST_PATH.read_text(encoding="utf-8")) if CAST_PATH.exists() else {}

def select_model(genre: str, override_model: str | None = None) -> str:
    if override_model:
        return override_model
    g = genre.lower().strip()
    if g in ("story", "history"):
        return os.getenv("OLLAMA_STORY_MODEL") or os.getenv("OLLAMA_MODEL", "gemma4:12b")
    if g in ("science", "fact"):
        return os.getenv("OLLAMA_SCIENCE_MODEL") or os.getenv("OLLAMA_MODEL", "qwen3:14b")
    return os.getenv("OLLAMA_MODEL", "gemma4:12b")

PROMPT = """You are a 2D Tamil animated story & science director (style: Tamil Logical Tales).
Output ONLY valid JSON (no markdown fences) for a 35-45 second vertical YouTube Short (1080x1920, 60fps).
Exact top-level keys required:
{
  "titleTa": "கதையின் தலைப்பு",
  "youtubeTitle": "தமிழ் தலைப்பு #shorts",
  "youtubeDescription": "கதை சுருக்கம் #TamilStories #Shorts",
  "youtubeTags": ["TamilStories", "TamilAnimation", "Shorts"],
  "narrationTa": "75 முதல் 95 வார்த்தைகளில் உணர்ச்சிப்பூர்வமான தமிழ் கதை...",
  "scenes": [
    {
      "id": "scene_1",
      "weight": 1.0,
      "cameraKeyframes": [
        {"frame": 0, "zoom": 1.0, "x": 0, "y": 0},
        {"frame": 300, "zoom": 1.06, "x": 0, "y": -14}
      ],
      "payload": {
        "kind": "dialogue",
        "setting": "village",
        "shotType": "wide",
        "chapterBadgeTa": "பகுதி 1",
        "speakerNameTa": "தாத்தா",
        "bubbleTextTa": "இந்த பழைய பெட்டிக்குள் ஒரு பெரிய ரகசியம் இருக்கு!",
        "propBadgeTa": "கவனித்துப் பாருங்கள்",
        "actors": [
          {"id": "thatha", "facing": "right", "emotion": "explaining", "pose": "pointing", "heldProp": "locked_chest", "isSpeaking": true},
          {"id": "ravi", "facing": "left", "emotion": "surprised", "pose": "thinking_chin", "heldProp": "magnifying_glass", "isSpeaking": false}
        ]
      }
    }
  ]
}
RULES:
1. Pure natural Tamil script everywhere (zero English words in parentheses).
2. Use 3 to 4 scenes. For stories/riddles, keep the same 2 cast IDs from CAST_BIBLE ("ravi","meena","thatha","king","student") and the same "setting" ("village","palace","room","office","outdoor","classroom").
3. Alternate "shotType" across dialogue scenes: "wide" -> "medium" -> "closeup" -> "medium".
4. Emotions: neutral, thinking, surprised, happy, confused, explaining.
5. Poses: idle, explaining, thinking_chin, pointing, hands_up, namaste, walking.
6. Props: none, magnifying_glass, locked_chest, clock, book, torch, scroll.
7. For science/fact genres, use kind "science" (svgViewBox "0 0 846 680") or "fact" (metrics with labelTa, value, suffixTa, maxBarValue, color)."""

def parse_json(raw: str) -> dict:
    txt = re.sub(r"^```json\s*|\s*```$", "", raw.strip(), flags=re.MULTILINE).strip()
    s, e = txt.find("{"), txt.rfind("}")
    if s != -1 and e > s:
        txt = txt[s : e + 1]
    obj = json.loads(txt)
    if isinstance(obj, dict) and "scenes" not in obj and len(obj) == 1:
        inner = next(iter(obj.values()))
        if isinstance(inner, dict):
            obj = inner
    return obj

def find_narration(spec: dict, fallback: str) -> str:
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


def attach_background_plate(p: dict):
    bg_name = p.get("backgroundName") or p.get("setting") or "village"
    for candidate in (bg_name, p.get("setting", "village")):
        plate = Path("public/backgrounds") / f"{candidate}.png"
        if plate.exists():
            p["backgroundImage"] = f"backgrounds/{candidate}.png"
            break

def normalize_payload(p: dict, title: str, cast: dict, scene_idx: int) -> dict:
    kind = p.get("kind", "dialogue")
    shot_cycle = ["wide", "medium", "closeup", "medium"]
    if kind == "dialogue":
        p.setdefault("setting", "village")
        attach_background_plate(p)
        if p.get("shotType") not in ("wide", "medium", "closeup"):
            p["shotType"] = shot_cycle[scene_idx % len(shot_cycle)]
        p.setdefault("chapterBadgeTa", f"பகுதி {scene_idx + 1}")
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

def call_llm_json(topic: str, genre: str, cast: dict | None = None, override_model: str | None = None) -> dict:
    cast = cast if cast is not None else load_cast_bible()
    model = select_model(genre, override_model)
    unload = os.getenv("OLLAMA_UNLOAD_AFTER_GEN", "true").lower() == "true"
    print(f"Generating Tamil storyboard with {model} (genre={genre})...")

    payload_req = {
        "model": model,
        "messages": [
            {"role": "system", "content": f"{PROMPT}\nCAST_BIBLE:{json.dumps(cast, ensure_ascii=False)}"},
            {"role": "user", "content": f'Topic: "{topic}" | Genre: "{genre}". Output JSON with narrationTa and scenes.'},
        ],
        "stream": False,
        "format": "json",
        "options": {"temperature": 0.6},
    }
    if unload:
        payload_req["keep_alive"] = 0

    req = urllib.request.Request(
        os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat"),
        data=json.dumps(payload_req).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=300) as resp:
        return parse_json(json.loads(resp.read().decode("utf-8"))["message"]["content"])

def build_manifest(spec: dict, slug: str, genre: str, cast: dict | None = None) -> Path:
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
        built.append({"id": s.get("id", f"scene_{idx+1}"), "startFrame": cursor, "durationInFrames": dur, "cameraKeyframes": cam, "payload": normalize_payload(s.get("payload", {}), title, cast, idx)})
        cursor += dur
    manifest = {
        "id": slug, "genre": genre, "titleTa": title,
        "youtubeTitle": spec.get("youtubeTitle") or f"{title} #shorts",
        "youtubeDescription": spec.get("youtubeDescription") or f"{title} #TamilStories #Shorts",
        "youtubeTags": spec.get("youtubeTags") or ["shorts", "tamil", "logical stories"],
        "fps": 60, "width": 1080, "height": 1920, "audioFile": audio_rel,
        "cast": cast, "words": tdata["words"], "mouthCues": tdata.get("mouthCues", []), "scenes": built,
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
