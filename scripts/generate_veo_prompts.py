from __future__ import annotations
import json
import os
import re
import subprocess
import sys
import urllib.request
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(dotenv_path=Path(".env"), override=True)

SYSTEM_PROMPT = """You are a Tamil cinema & AI video director creating 32-second vertical (9:16) short film prompt packs for Google Veo 3 / Flow, LTX-2.3, and Wan 2.2.
Output ONLY valid JSON (no markdown fences) matching this schema:
{
  "titleEn": "Kaalai Coffee Kalatta",
  "titleTa": "காலை காபி கலாட்டா",
  "hookSummary": "A 32-second vertical (9:16) Tamil village family Short built around a relatable morning scene.",
  "masterAnchors": {
    "setting": "Traditional Tamil village house courtyard (mutram) with terracotta roof tiles, carved wooden pillars, red oxide veranda floor, and golden morning sunlight filtering through coconut palms.",
    "characters": [
      {
        "name": "Amma (45)",
        "description": "Warm Tamil mother in a maroon cotton saree with a thin gold border, small red bindi, braided hair with fresh white jasmine flowers."
      }
    ]
  },
  "scenes": [
    {
      "sceneNumber": 1,
      "timeRange": "0:00-0:08",
      "sceneTitle": "The Wake-Up Complaint",
      "dialogues": [
        {
          "speaker": "Amma",
          "tamil": "ஏங்க, மணி ஏழரை ஆச்சு... உங்க பொண்ணு இன்னும் எழுந்திருக்கல!",
          "english": "Hey, it's 7:30... your daughter still hasn't woken up!"
        }
      ],
      "videoPrompt": "Vertical 9:16, photorealistic live-action cinema, 35mm lens, warm golden morning sunlight. [Repeat exact setting and full character wardrobe descriptions from masterAnchors, camera motion, facial expression, natural Tamil spoken dialogue line, and Audio cues. End with: No background music.]"
    }
  ]
}

RULES:
1. Create 4 scenes of 8 seconds each (0:00-0:08, 0:08-0:16, 0:16-0:24, 0:24-0:32).
2. In EVERY scene's "videoPrompt", repeat the FULL clothing, age, hair, and setting details from "masterAnchors" so outfits and backgrounds never drift between clips.
3. Write natural spoken Tamil in "tamil" and embed that exact Tamil line inside "videoPrompt" along with camera motion, ambient sounds, and "No background music."
4. If visual style is "2d-animation", use "2D Indian Tamil storybook animation, warm painted cel-shaded style, clean vector outlines" across all prompts."""

def extract_json(raw_text: str) -> dict:
    cleaned = re.sub(r"^```json\s*|\s*```$", "", raw_text.strip(), flags=re.MULTILINE).strip()
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start != -1 and end != -1 and end > start:
        cleaned = cleaned[start : end + 1]
    return json.loads(cleaned)

def generate_prompt_pack(topic: str, visual_style: str = "live-action") -> Path:
    model = os.getenv("OLLAMA_STORY_MODEL") or os.getenv("OLLAMA_MODEL", "gemma4:12b")
    unload = os.getenv("OLLAMA_UNLOAD_AFTER_GEN", "true").lower() == "true"
    print(f"Generating 4-clip Veo/LTX Tamil prompt pack with {model} ({visual_style})...")

    req_payload: dict = {
        "model": model,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f'Concept: "{topic}"\nVisual Style: "{visual_style}"\nReturn ONLY valid JSON.'},
        ],
        "stream": False,
        "format": "json",
        "options": {"temperature": 0.65},
    }
    if unload:
        req_payload["keep_alive"] = 0

    req = urllib.request.Request(
        os.getenv("OLLAMA_URL", "http://localhost:11434/api/chat"),
        data=json.dumps(req_payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=300) as resp:
        data = extract_json(json.loads(resp.read().decode("utf-8"))["message"]["content"])

    slug = re.sub(r"[^a-z0-9]+", "_", data.get("titleEn", topic).lower()).strip("_")[:40] or "tamil_veo_short"
    Path("out").mkdir(parents=True, exist_ok=True)

    json_out = Path("out") / f"{slug}_veo_prompts.json"
    json_out.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    anchors = data.get("masterAnchors", {})
    md_lines = [
        f"# {data.get('titleEn', topic)} ({data.get('titleTa', '')})",
        "",
        data.get("hookSummary", ""),
        "",
        "## Master Visual Anchors",
        "",
        f"- **Setting:** {anchors.get('setting', '')}",
    ]
    for ch in anchors.get("characters", []):
        md_lines.append(f"- **{ch.get('name', 'Character')}:** {ch.get('description', '')}")

    md_lines.extend(["", "## Scene-by-Scene Script & Prompts", ""])
    for sc in data.get("scenes", []):
        md_lines.append(f"### Scene {sc.get('sceneNumber')} ({sc.get('timeRange')}): {sc.get('sceneTitle')}")
        md_lines.append("")
        for d in sc.get("dialogues", []):
            md_lines.append(f"- **{d.get('speaker')}:** \"{d.get('tamil')}\" ({d.get('english')})")
        md_lines.extend(["", "```text", sc.get("videoPrompt", ""), "```", ""])

    md_out = Path("out") / f"{slug}_veo_prompts.md"
    md_out.write_text("\n".join(md_lines), encoding="utf-8")
    print(f"Saved Markdown -> {md_out}")
    print(f"Saved JSON     -> {json_out}")
    return md_out

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scripts/generate_veo_prompts.py '<story idea>' [live-action|2d-animation]")
        sys.exit(1)
    style_arg = sys.argv[2] if len(sys.argv) > 2 else "live-action"
    out_md = generate_prompt_pack(sys.argv[1], style_arg)
    subprocess.run(["open", str(out_md)], check=False)
