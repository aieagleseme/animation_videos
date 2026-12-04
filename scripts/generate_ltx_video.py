from __future__ import annotations
import json
import os
import subprocess
import sys
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(dotenv_path=Path(".env"), override=True)

def unload_ollama():
    for env_key in ("OLLAMA_STORY_MODEL", "OLLAMA_SCIENCE_MODEL", "OLLAMA_MODEL"):
        model = os.getenv(env_key)
        if model:
            subprocess.run(["ollama", "stop", model], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)

def render_ltx_pack(prompt_json_path: Path, ref_image: Path | None = None) -> Path:
    pack = json.loads(prompt_json_path.read_text(encoding="utf-8"))
    slug = prompt_json_path.stem.replace("_veo_prompts", "")
    clips_dir = Path("out") / f"{slug}_clips"
    clips_dir.mkdir(parents=True, exist_ok=True)

    ltx_py = os.getenv("LTX_PYTHON", ".venv_mlx/bin/python")
    model_repo = os.getenv("LTX_MODEL_REPO", "default").strip()
    width = os.getenv("LTX_WIDTH", "512")
    height = os.getenv("LTX_HEIGHT", "896")
    num_frames = os.getenv("LTX_NUM_FRAMES", "97")
    fps = os.getenv("LTX_FPS", "24")

    unload_ollama()
    clip_files = []
    scenes = pack.get("scenes", [])

    for idx, sc in enumerate(scenes, start=1):
        clip_out = clips_dir / f"scene_{idx}.mp4"
        print(f"[{idx}/{len(scenes)}] Rendering Scene {idx} with LTX MLX ({width}x{height}, {num_frames} frames)...")
        cmd = [
            "caffeinate", "-i",
            ltx_py, "-m", "mlx_video.generate_av",
            "--prompt", sc.get("videoPrompt", ""),
            "--width", str(width),
            "--height", str(height),
            "--num-frames", str(num_frames),
            "--fps", str(fps),
            "--output-path", str(clip_out),
        ]
        if model_repo and model_repo.lower() != "default":
            cmd.extend(["--model-repo", model_repo])
        if ref_image and ref_image.exists():
            cmd.extend(["--image", str(ref_image), "--image-strength", "0.8"])
        subprocess.run(cmd, check=True)
        clip_files.append(clip_out)

    concat_list = clips_dir / "clips.txt"
    concat_list.write_text("\n".join(f"file '{c.name}'" for c in clip_files) + "\n", encoding="utf-8")

    raw_joined = Path("out") / f"{slug}_ltx_raw.mp4"
    final_short = Path("out") / f"{slug}_ltx_1080x1920.mp4"

    subprocess.run(["ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat_list), "-c", "copy", str(raw_joined)], check=True)
    subprocess.run(
        [
            "ffmpeg", "-y", "-i", str(raw_joined),
            "-vf", "scale=1080:1920:flags=lanczos,fps=60",
            "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p",
            "-c:a", "aac", "-b:a", "192k",
            str(final_short),
        ],
        check=True,
    )
    print(f"Final 1080x1920 60fps LTX Short -> {final_short}")
    return final_short

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python scripts/generate_ltx_video.py out/<slug>_veo_prompts.json [reference_image.png]")
        sys.exit(1)
    json_file = Path(sys.argv[1])
    ref_file = Path(sys.argv[2]) if len(sys.argv) > 2 else None
    out_video = render_ltx_pack(json_file, ref_file)
    subprocess.run(["open", str(out_video)], check=False)
