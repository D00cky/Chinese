"""Build anki/chinese.apkg from the tables in vocabulary/*.md.

Usage:  .venv/bin/python anki/build_deck.py

Each word gets a stable ID based on its Hanzi, so re-importing the .apkg
updates existing cards (and keeps their review history) instead of duplicating them.
"""
import json
import re
from html import escape
from pathlib import Path

import genanki

ROOT = Path(__file__).resolve().parent.parent
VOCAB_DIR = ROOT / "vocabulary"
OUT = ROOT / "anki" / "chinese.apkg"
AUDIO_DIR = ROOT / "media" / "audio" / "words"  # made by anki/make_audio.py
COMPONENTS = ROOT / "anki" / "data" / "components.json"  # made by anki/make_components.py
MNEMONICS = ROOT / "characters" / "mnemonics.md"  # the user's own memory hooks

# Fixed IDs: never change them, or Anki will treat the deck/note type as new.
DECK_ID = 1734100001
MODEL_ID = 1734100002

CSS = """
.card { font-family: "Noto Sans", sans-serif; font-size: 22px; text-align: center;
        color: #222; background: #fafafa; }
.nightMode.card, .night_mode .card { color: #eee; background: #1e1e1e; }
.hanzi { font-family: "Noto Sans CJK SC", "Source Han Sans SC", sans-serif;
         font-size: 72px; margin: 20px 0; }
.pinyin { font-size: 30px; color: #c0392b; }
.night_mode .pinyin { color: #ff7b6b; }
.meaning { font-size: 26px; margin-top: 10px; }
.notes { font-size: 16px; color: #888; margin-top: 16px; }
.lesson { font-size: 13px; color: #aaa; margin-top: 24px; }
.breakdown { display: inline-block; text-align: left; font-size: 18px; margin-top: 18px;
             padding: 10px 16px; border-radius: 8px; background: rgba(127,127,127,.12); }
.breakdown .ch { font-size: 26px; }
.breakdown .hint { color: #888; font-style: italic; }
.role-meaning { color: #27ae60; } .role-sound { color: #2980b9; }
.mnemonic { font-size: 18px; margin-top: 12px; color: #d68910; }
"""

BACK_DETAILS = """
<div class="pinyin">{{Pinyin}}</div>
<div class="meaning">{{Meaning}}</div>
{{#Notes}}<div class="notes">{{Notes}}</div>{{/Notes}}
{{#Mnemonic}}<div class="mnemonic">💡 {{Mnemonic}}</div>{{/Mnemonic}}
{{#Breakdown}}<div class="breakdown">{{Breakdown}}</div>{{/Breakdown}}
<div class="lesson">Lesson {{Lesson}}</div>
{{Audio}}
"""

MODEL = genanki.Model(
    MODEL_ID,
    "Chinese Vocab (repo)",
    fields=[
        {"name": "Hanzi"},
        {"name": "Pinyin"},
        {"name": "Meaning"},
        {"name": "Lesson"},
        {"name": "Notes"},
        {"name": "Audio"},
        {"name": "Breakdown"},
        {"name": "Mnemonic"},
    ],
    templates=[
        {
            # Read: see the character, recall the sound and meaning.
            "name": "Recognition",
            "qfmt": '<div class="hanzi">{{Hanzi}}</div>',
            "afmt": '<div class="hanzi">{{Hanzi}}</div><hr id="answer">' + BACK_DETAILS,
        },
        {
            # Produce: see the meaning, recall the character (write it on paper!).
            "name": "Production",
            "qfmt": '<div class="meaning">{{Meaning}}</div>'
                    '<div class="notes">Say it and write the characters</div>',
            "afmt": '<div class="meaning">{{Meaning}}</div><hr id="answer">'
                    '<div class="hanzi">{{Hanzi}}</div>'
                    '<div class="pinyin">{{Pinyin}}</div>'
                    '{{#Mnemonic}}<div class="mnemonic">💡 {{Mnemonic}}</div>{{/Mnemonic}}'
                    '{{#Breakdown}}<div class="breakdown">{{Breakdown}}</div>{{/Breakdown}}'
                    '<div class="lesson">Lesson {{Lesson}}</div>'
                    "{{Audio}}",
        },
    ],
    css=CSS,
)


def parse_table(path: Path):
    """Yield dicts for each row of the markdown table(s) in a vocabulary file."""
    header = None
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line.startswith("|"):
            header = None
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if header is None:
            header = [c.lower() for c in cells]
            continue
        if all(re.fullmatch(r":?-+:?", c) for c in cells):
            continue
        yield dict(zip(header, cells))


def breakdown_html(word: str, comps: dict) -> str:
    """One line per character: how it's built and where it comes from."""
    lines = []
    for ch in dict.fromkeys(word):  # unique, in order
        e = comps.get(ch)
        if not e:
            continue
        parts = []
        for c in e["components"]:
            label = escape(c["meaning"] or c["pinyin"])
            if c["role"] == "meaning":
                parts.append(f'<span class="role-meaning">{c["char"]} {label} (meaning)</span>')
            elif c["role"] == "sound":
                parts.append(f'<span class="role-sound">{c["char"]} {escape(c["pinyin"])} (sound)</span>')
            else:
                parts.append(f"{c['char']} {label}")
        line = f'<span class="ch">{ch}</span> {escape(e["pinyin"])}'
        if parts:
            line += " = " + " + ".join(parts)
        if e["type"] == "pictographic" and e["hint"]:
            line += f' <span class="hint">· picture: {escape(e["hint"])}</span>'
        elif e["type"] == "ideographic" and e["hint"]:
            line += f' <span class="hint">· {escape(e["hint"])}</span>'
        lines.append(line)
    return "<br>".join(lines)


def md_bold(text: str) -> str:
    return re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", text)


def load_mnemonics() -> dict:
    if not MNEMONICS.exists():
        return {}
    return {r["hanzi"]: r["mnemonic"] for r in parse_table(MNEMONICS)
            if r.get("hanzi") and r.get("mnemonic")}


def main():
    comps = json.loads(COMPONENTS.read_text(encoding="utf-8")) if COMPONENTS.exists() else {}
    mnemonics = load_mnemonics()
    deck = genanki.Deck(DECK_ID, "中文 Chinese")
    seen = set()
    media = []
    for path in sorted(VOCAB_DIR.glob("*.md")):
        if path.name == "README.md":
            continue
        topic = path.stem
        for row in parse_table(path):
            hanzi = row.get("hanzi", "")
            if not hanzi or hanzi in seen:
                continue
            seen.add(hanzi)
            lesson = row.get("lesson", "")
            audio_file = AUDIO_DIR / f"zh_{hanzi}.mp3"
            audio = ""
            if audio_file.exists():
                media.append(str(audio_file))
                audio = f"[sound:{audio_file.name}]"
            note = genanki.Note(
                model=MODEL,
                fields=[hanzi, row.get("pinyin", ""), row.get("meaning", ""),
                        lesson, row.get("notes", ""), audio,
                        breakdown_html(hanzi, comps), md_bold(escape(mnemonics.get(hanzi, "")))],
                guid=genanki.guid_for("chinese-repo", hanzi),
                tags=[f"topic::{topic}"] + ([f"lesson::{lesson}"] if lesson else []),
            )
            deck.add_note(note)
    pkg = genanki.Package(deck)
    pkg.media_files = media
    pkg.write_to_file(OUT)
    print(f"{len(seen)} notes ({len(seen) * 2} cards), {len(media)} audio files -> {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
