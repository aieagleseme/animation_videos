from __future__ import annotations
import asyncio
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path
import edge_tts

VOICE = "ta-IN-ValluvarNeural"

def get_mp3_duration_ms(mp3_path: Path) -> int:
    try:
        out = subprocess.check_output(["afinfo", str(mp3_path)], text=True)
        match = re.search(r"estimated duration:\s*([0-9.]+)\s*sec", out)
        if match:
            return int(float(match.group(1)) * 1000)
    except Exception:
        pass
    return 0

def convert_to_wav_16k(mp3_path: Path, wav_path: Path) -> bool:
    wav_path.parent.mkdir(parents=True, exist_ok=True)
    if shutil.which("ffmpeg"):
        res = subprocess.run(
            ["ffmpeg", "-y", "-i", str(mp3_path), "-ar", "16000", "-ac", "1", str(wav_path)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        return res.returncode == 0 and wav_path.exists()
    if shutil.which("afconvert"):
        res = subprocess.run(
            ["afconvert", "-f", "WAVE", "-d", "LEI16@16000", "-c", "1", str(mp3_path), str(wav_path)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        return res.returncode == 0 and wav_path.exists()
    return False

def extract_rhubarb_visemes(mp3_path: Path, temp_dir: Path) -> list[dict]:
    rhubarb_bin = Path("bin/rhubarb")
    if not rhubarb_bin.exists():
        return []
    wav_path = temp_dir / f"{mp3_path.stem}_rhubarb.wav"
    lip_json = temp_dir / f"{mp3_path.stem}_rhubarb.json"
    try:
        if not convert_to_wav_16k(mp3_path, wav_path):
            return []
        res = subprocess.run(
            [str(rhubarb_bin), "-r", "phonetic", "-f", "json", str(wav_path), "-o", str(lip_json)],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=False,
        )
        if res.returncode == 0 and lip_json.exists():
            data = json.loads(lip_json.read_text(encoding="utf-8"))
            return data.get("mouthCues", [])
    finally:
        if wav_path.exists():
            wav_path.unlink()
        if lip_json.exists():
            lip_json.unlink()
    return []

async def synthesize_tamil(text: str, mp3_out: Path, timings_out: Path, rate: str = "+4%"):
    mp3_out.parent.mkdir(parents=True, exist_ok=True)
    timings_out.parent.mkdir(parents=True, exist_ok=True)
    communicate = edge_tts.Communicate(text=text, voice=VOICE, rate=rate)

    word_timings = []
    audio_bytes = bytearray()

    async for chunk in communicate.stream():
        ctype = chunk.get("type")
        if ctype == "audio":
            audio_bytes.extend(chunk["data"])
        elif ctype == "WordBoundary":
            start_ms = int(chunk["offset"] // 10_000)
            dur_ms = int(chunk.get("duration", 2_500_000) // 10_000)
            word = chunk["text"].strip()
            if word:
                word_timings.append({
                    "word": word,
                    "startMs": start_ms,
                    "endMs": max(start_ms + 80, start_ms + dur_ms),
                })

    mp3_out.write_bytes(bytes(audio_bytes))
    actual_ms = get_mp3_duration_ms(mp3_out)

    if not word_timings:
        words = [w for w in text.split() if w.strip()]
        total_speech_ms = actual_ms if actual_ms > 1000 else max(3000, len(words) * 430)
        weights = [max(2, len(w)) for w in words]
        total_weight = sum(weights) or 1
        cursor_ms = 80.0
        usable_ms = max(1000.0, total_speech_ms - 220.0)
        for w, wt in zip(words, weights):
            span = (wt / total_weight) * usable_ms
            word_timings.append({
                "word": w,
                "startMs": int(cursor_ms),
                "endMs": int(cursor_ms + max(120.0, span - 25.0)),
            })
            cursor_ms += span

    mouth_cues = extract_rhubarb_visemes(mp3_out, timings_out.parent)
    total_ms = max(actual_ms, word_timings[-1]["endMs"] + 350 if word_timings else 10000)
    payload = {
        "voice": VOICE,
        "totalDurationMs": total_ms,
        "words": word_timings,
        "mouthCues": mouth_cues,
    }
    timings_out.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved Tamil audio -> {mp3_out} ({len(word_timings)} words, {len(mouth_cues)} Rhubarb visemes, {total_ms}ms)")

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python scripts/tts_tamil.py '<tamil_text>' public/assets/ep.mp3 out/timings.json")
        sys.exit(1)
    asyncio.run(synthesize_tamil(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])))
