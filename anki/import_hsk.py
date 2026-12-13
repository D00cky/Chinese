"""Convert an HSK word list (JSON) into a vocabulary/*.md table, sorted by frequency.

Source: https://github.com/drkameleon/complete-hsk-vocabulary (MIT License)
  wordlists/exclusive/new/<level>.json  (HSK 3.0)

Usage:
  python3 -I anki/import_hsk.py <downloaded.json> <level label, e.g. HSK1> vocabulary/hsk1.md
Then rebuild the deck: .venv/bin/python anki/build_deck.py
"""
import json
import sys
from pathlib import Path


def clean(text: str) -> str:
    return text.replace("|", "/").strip()


NOISE = ("surname", "variant of", "old variant", "used in", "unofficial variant",
         "abbr. for", "see ", "(Note:")


# Manual fixes: the reading to teach for words where the automatic choice is wrong.
PREFERRED_READING = {"了": "le", "得": "de", "着": "zhe", "地": "de"}


def is_noise(form) -> bool:
    m = (form.get("meanings") or [""])[0]
    return any(m.startswith(n) or n in m[:25] for n in NOISE) or form["transcriptions"]["pinyin"][:1].isupper()


def short_meaning(form) -> str:
    parts = []
    for m in form["meanings"]:
        if is_noise({"meanings": [m], "transcriptions": form["transcriptions"]}):
            continue
        if parts and len("; ".join(parts + [m])) > 70:
            break
        parts.append(m)
    return "; ".join(parts) or form["meanings"][0]


def main():
    src, label, out = Path(sys.argv[1]), sys.argv[2], Path(sys.argv[3])
    words = json.loads(src.read_text(encoding="utf-8"))
    # Lower number = more common. Words without frequency go last.
    words.sort(key=lambda w: w.get("frequency") or 10**9)

    rows = []
    for w in words:
        forms = w.get("forms") or []
        if not forms:
            continue
        good = [f for f in forms if f.get("meanings") and not is_noise(f)] or forms
        # Prefer the reading with the most meanings: usually the common one (个 gè, 和 hé).
        main_form = max(good, key=lambda f: len(f["meanings"]))
        want = PREFERRED_READING.get(w["simplified"])
        main_form = next((f for f in forms if f["transcriptions"]["pinyin"] == want), main_form)
        # Write each word as one unit, like textbooks do: "nán hái r" becomes "nánháir".
        pinyin = main_form["transcriptions"]["pinyin"].replace(" ", "")
        meaning = short_meaning(main_form)
        others = [f"{f['transcriptions']['pinyin']}: {short_meaning(f)}"
                  for f in good if f is not main_form
                  and f["transcriptions"]["pinyin"] != pinyin][:2]
        rows.append((w["simplified"], pinyin, meaning, label, " · ".join(others)))

    lines = [
        f"# {label} core vocabulary ({len(rows)} words)",
        "",
        "Sorted from most to least common. Source: complete-hsk-vocabulary (MIT), HSK 3.0 list.",
        "",
        "| Hanzi | Pinyin | Meaning | Lesson | Notes |",
        "|-------|--------|---------|--------|-------|",
    ]
    lines += ["| " + " | ".join(clean(c) for c in r) + " |" for r in rows]
    out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"{len(rows)} words -> {out}")


if __name__ == "__main__":
    main()
