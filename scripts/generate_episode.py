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

SYSTEM_PROMPT = """You are a senior 60fps motion-graphics director and Tamil communicator.
Output ONLY valid JSON (no markdown fences, no commentary) for a high-retention 30-45 second Tamil YouTube Short (1080x1920, 60fps).
RULES:
1. narrationTa: Natural spoken Tamil (65-95 words) with an immediate hook in the first 3 seconds.
2. Include 3 to 4 dynamic scenes (weight 1.0 each) mixing science, story, fact, or timeline payloads.
3. science: svgViewBox "0 0 846 680", basePaths with d, stroke, startFrameOffset, durationFrames, flowParticles; callouts with labelTa, x in [40..540], y in [40..540], delayFrames.
4. story: skyColors [hex1, hex2], midgroundSvgD, foregroundSvgD in 1200x1920, focalIconName from ["Flame","Zap","Rocket","Atom","BookOpen","Compass","Sparkles","Globe","Brain","Cpu","Sun","Moon","Shield","Award","Lightbulb"], particleMode from ["embers","stars","rain","dust"].
5. fact: 2 to 3 metrics with labelTa, numeric value, suffixTa, maxBarValue, color.
6. timeline: 3 milestones with markerTa, titleTa, detailTa, accentColor.
7. Every scene MUST include cameraKeyframes with smooth zoom/pan.
SCHEMA: {"titleTa":"","youtubeTitle":"","youtubeDescription":"","youtubeTags":[""],"narrationTa":"","scenes":[{"id":"scene_1","weight":1.0,"cameraKeyframes":[{"frame":0,"zoom":1.0,"x":0,"y":0},{"frame":300,"zoom":1.08,"x":0,"y":-18}],"payload":{"kind":"science"}}]}"""

def extract_json_object(raw_text: str) -> dict:
    cleaned = re.sub(r"^```json\s*|\s*```$", "", raw_text.strip(), flags=re.MULTILINE).strip()
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        cleaned = cleaned[start : end + 1]
    return json.loads(cleaned)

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
        built_scenes.append({"id": s.get("id", f"scene_{idx+1}"), "startFrame": cursor, "durationInFrames": dur, "cameraKeyframes": cam, "payload": s["payload"]})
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
