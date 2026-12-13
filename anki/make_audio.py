"""Generate one MP3 per word in vocabulary/*.md with a native Mandarin neural voice (edge-tts).

Usage:  .venv/bin/python anki/make_audio.py
Files go to media/audio/words/zh_<hanzi>.mp3. Existing files are skipped, so it only downloads new words.
The words' text is sent to Microsoft's online TTS service; nothing else is.
"""
import asyncio
import sys
from pathlib import Path

import edge_tts

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_deck import ROOT, VOCAB_DIR, parse_table  # noqa: E402

VOICE = "zh-CN-XiaoxiaoNeural"
AUDIO_DIR = ROOT / "media" / "audio" / "words"
PARALLEL = 6


def audio_path(hanzi: str) -> Path:
    return AUDIO_DIR / f"zh_{hanzi}.mp3"


def all_words():
    words = []
    for path in sorted(VOCAB_DIR.glob("*.md")):
        if path.name == "README.md":
            continue
        for row in parse_table(path):
            h = row.get("hanzi", "")
            if h and h not in words:
                words.append(h)
    return words


async def main():
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)
    todo = [w for w in all_words() if not audio_path(w).exists()]
    print(f"{len(todo)} words to generate")
    sem = asyncio.Semaphore(PARALLEL)
    failed = []

    async def one(word):
        async with sem:
            tmp = audio_path(word).with_suffix(".part")
            for attempt in range(3):
                try:
                    await edge_tts.Communicate(word, VOICE, rate="-10%").save(str(tmp))
                    tmp.rename(audio_path(word))
                    return
                except Exception as e:  # network hiccups: retry
                    err = e
                    await asyncio.sleep(2 * (attempt + 1))
            tmp.unlink(missing_ok=True)
            failed.append((word, err))

    await asyncio.gather(*(one(w) for w in todo))
    print(f"done. failed: {len(failed)}", *failed, sep="\n")


if __name__ == "__main__":
    asyncio.run(main())
