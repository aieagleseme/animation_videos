import asyncio
import json
import math
import os
import re
import sys
import urllib.request
from pathlib import Path
from dotenv import load_dotenv
from tts_tamil import synthesize_tamil

load_dotenv()

CAST_BIBLE_PATH = Path("config/cast_bible.json")

def load_cast_bible() -> dict:
    if CAST_BIBLE_PATH.exists():
        return json.loads(CAST_BIBLE_PATH.read_text(encoding="utf-8"))
    return {}

SYSTEM_PROMPT = """You are a senior 60fps 2D animation director and Tamil storyteller (like Tamil Logical Tales).
Output ONLY valid JSON (no markdown fences) for a 30-45 second Tamil YouTube Short (1080x1920, 60fps).

CONSISTENCY & CONTINUITY RULES:
1. Write ALL on-screen labels, dialogue bubbles, headers, and narration in pure natural Tamil script (zero English words in parentheses).
2. narrationTa: 65-95 words of engaging spoken Tamil with an immediate logical puzzle or curiosity hook in the first 3 seconds.
3. Use the FIXED recurring cast IDs provided in CAST_BIBLE ("ravi", "meena", "thatha", "king", "student"). Do NOT change their outfits or hairstyles mid-story—keep the same 2 character IDs across the dialogue scenes!
4. Keep the SAME "setting" across consecutive dialogue turns unless the story explicitly moves to a new location.
5. Track props consistently: if a character holds "magnifying_glass", "locked_chest", "clock", "book", "torch", or "scroll", keep that prop in their hand across scenes until the clue is solved.
6. dialogue payload: {"kind":"dialogue","setting":"village|palace|room|office|outdoor|classroom","chapterBadgeTa":"புதிர் 1","speakerNameTa":"தாத்தா","bubbleTextTa":"...","propBadgeTa":"யோசித்துப் பாருங்கள்!","actors":[{"id":"thatha","facing":"right","emotion":"explaining","pose":"pointing","heldProp":"locked_chest","isSpeaking":true},{"id":"ravi","facing":"left","emotion":"thinking","pose":"thinking_chin","heldProp":"magnifying_glass","isSpeaking":false}]}
   Valid emotions: ["neutral","thinking","surprised","happy","confused","explaining"].
   Valid poses: ["idle","explaining","thinking_chin","pointing","hands_up"].
   Valid heldProp: ["none","magnifying_glass","locked_chest","clock","book","torch","scroll"].
7. science, fact, and timeline payloads are also supported for explanations or reveals.
8. Include cameraKeyframes on every scene."""

def extract_json_object(raw_text: str) -> dict:
    cleaned = re.sub(r"^```json\s*|\s*```$", "", raw_text.strip(), flags=re.MULTILINE).strip()
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        cleaned = cleaned[start : end + 1]
    return json.loads(cleaned)

def normalize_payload(payload: dict, fallback_title: str, cast_bible: dict) -> dict:
    kind = payload.get("kind", "dialogue")
    if kind == "dialogue":
        payload.setdefault("setting", "village")
        payload.setdefault("chapterBadgeTa", "சிந்தனைக் கதை")
        payload.setdefault("bubbleTextTa", fallback_title)
        for idx, a in enumerate(payload.get("actors", [])):
            cid = a.get("id", "ravi" if idx == 0 else "meena")
            profile = cast_bible.get(cid, {})
            a["id"] = cid
            a["nameTa"] = profile.get("nameTa") or a.get("nameTa") or "ரவி"
            a.setdefault("facing", "right" if idx == 0 else "left")
            a.setdefault("emotion", "explaining")
            a.setdefault("pose", "explaining" if a.get("isSpeaking") else "idle")
            a.setdefault("heldProp", "none")
            a.setdefault("isSpeaking", idx == 0)
    elif kind == "fact":
        payload.setdefault("badgeTa", "அறிவியல் உண்மை")
        payload.setdefault("questionOrHookTa", payload.get("descriptionTa") or fallback_title)
        for m in payload.get("metrics", []):
            if "value" not in m and "numericValue" in m:
                m["value"] = float(m["numericValue"])
            m["value"] = float(m.get("value", 0))
            m["maxBarValue"] = float(m.get("maxBarValue") or m["value"] or 100)
    elif kind == "science":
        payload.setdefault("headerTa", fallback_title)
        payload.setdefault("svgViewBox", "0 0 846 680")
        for idx, p in enumerate(payload.get("basePaths", [])):
            p.setdefault("id", f"path_{idx}")
            p["durationFrames"] = min(int(p.get("durationFrames", 40)), 55)
            p["startFrameOffset"] = min(int(p.get("startFrameOffset", idx * 15)), 90)
            if p.get("flowParticles") is True:
                p["flowParticles"] = {"count": 7, "color": p.get("stroke", "#FACC15")}
    elif kind == "timeline":
        payload.setdefault("badgeTa", "படிப்படியான நிகழ்வுகள்")
        payload.setdefault("headerTa", fallback_title)
    return payload

def call_llm_json(topic: str, genre: str, cast_bible: dict) -> dict:
    model_name = os.getenv("OLLAMA_MODEL", "gemma4:12b")
    print(f"Generating consistent Tamil storyboard with {model_name}...")
    cast_summary = json.dumps(cast_bible, ensure_ascii=False)
    req_body = json.dumps({
        "model": model_name,
        "messages": [
            {"role": "system", "content": f"{SYSTEM_PROMPT}\n\nCAST_BIBLE:\n{cast_summary}"},
            {"role": "user", "content": f'Topic: "{topic}"\nPrimary Genre: "{genre}"\nReturn ONLY valid JSON.'},
        ],
        "stream": False,
        "format": "json",
        "options": {"temperature": 0.6},
    }).encode("utf-8")
    req = urllib.request.Request(
        os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat"),
        data=req_body,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=240) as resp:
        content = json.loads(resp.read().decode("utf-8"))["message"]["content"]
        return extract_json_object(content)

def build_manifest(spec: dict, slug: str, genre: str, cast_bible: dict) -> Path:
    audio_rel = f"assets/{slug}.mp3"
    timings_abs = Path("out") / f"{slug}_timings.json"
    asyncio.run(synthesize_tamil(spec["narrationTa"], Path("public") / audio_rel, timings_abs))
    timing_data = json.loads(timings_abs.read_text(encoding="utf-8"))

    total_frames = max(600, math.ceil((timing_data["totalDurationMs"] / 1000.0) * 60))
    scenes = spec["scenes"]
    total_weight = sum(float(s.get("weight", 1.0)) for s in scenes) or 1.0

    cursor = 0
    built_scenes = []
    for idx, s in enumerate(scenes):
        dur = max(120, total_frames - cursor) if idx == len(scenes) - 1 else max(150, round((float(s.get("weight", 1.0)) / total_weight) * total_frames))
        cam = s.get("cameraKeyframes") or [{"frame": 0, "zoom": 1.0, "x": 0, "y": 0}, {"frame": dur - 1, "zoom": 1.07, "x": 0, "y": -16}]
        cam[-1]["frame"] = dur - 1
        norm_payload = normalize_payload(s["payload"], spec.get("titleTa", ""), cast_bible)
        built_scenes.append({"id": s.get("id", f"scene_{idx+1}"), "startFrame": cursor, "durationInFrames": dur, "cameraKeyframes": cam, "payload": norm_payload})
        cursor += dur

    manifest = {
        "id": slug,
        "genre": genre,
        "titleTa": spec["titleTa"],
        "youtubeTitle": spec["youtubeTitle"],
        "youtubeDescription": spec["youtubeDescription"],
        "youtubeTags": spec.get("youtubeTags", ["shorts", "tamil", "logical stories"]),
        "fps": 60,
        "width": 1080,
        "height": 1920,
        "audioFile": audio_rel,
        "cast": cast_bible,
        "words": timing_data["words"],
        "scenes": built_scenes,
    }
    manifest_path = Path("out") / f"{slug}_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Manifest ready -> {manifest_path} ({cursor} frames @ 60fps)")
    return manifest_path

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python scripts/generate_episode.py '<topic>' <science|story|fact|history> [slug]")
        sys.exit(1)
    bible = load_cast_bible()
    slug_arg = sys.argv[3] if len(sys.argv) > 3 else re.sub(r"[^a-z0-9]+", "_", sys.argv[1].lower()).strip("_")[:36] or "tamil_short"
    build_manifest(call_llm_json(sys.argv[1], sys.argv[2], bible), slug_arg, sys.argv[2], bible)
