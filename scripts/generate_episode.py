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

SYSTEM_PROMPT = """You are a senior 60fps motion-graphics director and Tamil science/story communicator.
Output ONLY valid JSON (no markdown fences) for a 30-45 second Tamil YouTube Short (1080x1920, 60fps).
CRITICAL RULES:
1. Write ALL on-screen labels, headers, titles, and narration in pure, natural Tamil script (no English words in parentheses like (Thrust) and no non-Tamil letters).
2. narrationTa: 65-95 words of engaging spoken Tamil with a strong hook in the first 3 seconds.
3. Include 3 to 4 scenes (weight 1.0 each) mixing science, story, fact, or timeline.
4. science payload: {"kind":"science","headerTa":"...","subHeaderTa":"...","svgViewBox":"0 0 846 680","basePaths":[{"id":"p1","d":"M ...","stroke":"#38BDF8","strokeWidth":6,"startFrameOffset":0,"durationFrames":40,"flowParticles":{"count":7,"color":"#FACC15"}}],"callouts":[{"labelTa":"...","x":120,"y":120,"delayFrames":35,"accentColor":"#FACC15"}]}
5. fact payload: {"kind":"fact","badgeTa":"...","questionOrHookTa":"...","metrics":[{"labelTa":"...","value":11.2,"suffixTa":"கி.மீ/வி","maxBarValue":15,"color":"#FACC15"}]}
6. story payload: {"kind":"story","eraOrChapterTa":"...","headlineTa":"...","skyColors":["#0F172A","#1E293B"],"midgroundSvgD":"M0 1200 L1200 1000 L1200 1920 L0 1920 Z","foregroundSvgD":"M0 1450 L1300 1350 L1300 1920 L0 1920 Z","focalIconName":"Rocket","accentColor":"#FACC15","particleMode":"stars"}
7. timeline payload: {"kind":"timeline","badgeTa":"...","headerTa":"...","milestones":[{"markerTa":"படி 1","titleTa":"...","detailTa":"...","accentColor":"#38BDF8"}]}
8. Include cameraKeyframes on every scene."""

def extract_json_object(raw_text: str) -> dict:
    cleaned = re.sub(r"^```json\s*|\s*```$", "", raw_text.strip(), flags=re.MULTILINE).strip()
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        cleaned = cleaned[start : end + 1]
    return json.loads(cleaned)

def normalize_payload(payload: dict, fallback_title: str) -> dict:
    kind = payload.get("kind", "fact")
    if kind == "fact":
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

def call_llm_json(topic: str, genre: str) -> dict:
    model_name = os.getenv("OLLAMA_MODEL", "gemma4:e4b")
    print(f"Generating Tamil storyboard with {model_name}...")
    req_body = json.dumps({
        "model": model_name,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f'Topic: "{topic}"\nPrimary Genre: "{genre}"\nReturn ONLY valid JSON.'},
        ],
        "stream": False,
        "format": "json",
        "options": {"temperature": 0.65},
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

def build_manifest(spec: dict, slug: str, genre: str) -> Path:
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
        norm_payload = normalize_payload(s["payload"], spec.get("titleTa", ""))
        built_scenes.append({"id": s.get("id", f"scene_{idx+1}"), "startFrame": cursor, "durationInFrames": dur, "cameraKeyframes": cam, "payload": norm_payload})
        cursor += dur

    manifest = {
        "id": slug,
        "genre": genre,
        "titleTa": spec["titleTa"],
        "youtubeTitle": spec["youtubeTitle"],
        "youtubeDescription": spec["youtubeDescription"],
        "youtubeTags": spec.get("youtubeTags", ["shorts", "tamil"]),
        "fps": 60,
        "width": 1080,
        "height": 1920,
        "audioFile": audio_rel,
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
    slug_arg = sys.argv[3] if len(sys.argv) > 3 else re.sub(r"[^a-z0-9]+", "_", sys.argv[1].lower()).strip("_")[:36] or "tamil_short"
    build_manifest(call_llm_json(sys.argv[1], sys.argv[2]), slug_arg, sys.argv[2])
