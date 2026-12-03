import asyncio
import json
import sys
from pathlib import Path
import edge_tts

VOICE = "ta-IN-ValluvarNeural"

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

    if not word_timings:
        words = [w for w in text.split() if w.strip()]
        est_total_ms = max(2000, len(words) * 420)
        step = est_total_ms / max(1, len(words))
        for i, w in enumerate(words):
            word_timings.append({"word": w, "startMs": int(i * step), "endMs": int((i + 1) * step - 20)})

    total_ms = word_timings[-1]["endMs"] + 450 if word_timings else 10000
    timings_out.write_text(json.dumps({"voice": VOICE, "totalDurationMs": total_ms, "words": word_timings}, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved Tamil audio -> {mp3_out} ({len(word_timings)} synced words, {total_ms}ms)")

if __name__ == "__main__":
    if len(sys.argv) < 4:
        print("Usage: python scripts/tts_tamil.py '<tamil_text>' public/assets/ep.mp3 out/timings.json")
        sys.exit(1)
    asyncio.run(synthesize_tamil(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])))
