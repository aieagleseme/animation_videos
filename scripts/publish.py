import json
import re
import sys
from pathlib import Path
from generate_episode import build_manifest, call_llm_json, load_cast_bible
from render_and_upload import render_short, upload_to_youtube

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python scripts/publish.py '<topic>' <science|story|fact|history> [--private] [--render-only]")
        sys.exit(1)

    topic = sys.argv[1]
    genre = sys.argv[2]
    private_mode = "--private" in sys.argv
    render_only = "--render-only" in sys.argv

    bible = load_cast_bible()
    slug = re.sub(r"[^a-z0-9]+", "_", topic.lower()).strip("_")[:36] or "tamil_short"
    spec = call_llm_json(topic, genre, bible)
    manifest_path = build_manifest(spec, slug, genre, bible)

    manifest_data = json.loads(manifest_path.read_text(encoding="utf-8"))
    mp4_path = Path("out") / f"{slug}.mp4"
    render_short(manifest_path, mp4_path)

    if not render_only:
        upload_to_youtube(mp4_path, manifest_data, privacy="private" if private_mode else "public")
