from pathlib import Path

removed = 0
for folder, patterns in [
    (Path("out"), ("*.mp4", "*.wav", "*.json")),
    (Path("public/assets"), ("*.mp3", "*.wav")),
]:
    if folder.exists():
        for pat in patterns:
            for f in folder.glob(pat):
                f.unlink()
                removed += 1

print(f"Cleaned {removed} generated media/manifest files.")
