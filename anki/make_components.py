"""Extract character breakdowns (components + origin hint) for every character in vocabulary/*.md.

Source: Make Me a Hanzi dictionary.txt (https://github.com/skishore/makemeahanzi), LGPL-3.0.
Download dictionary.txt, then:
  python3 -I anki/make_components.py <path/to/dictionary.txt>
Writes anki/data/components.json (only the characters we use), which build_deck.py reads.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "anki" / "data" / "components.json"
IDS_OPERATORS = set(chr(c) for c in range(0x2FF0, 0x2FFC))

# Friendlier names for components whose dictionary definition is missing, odd or too technical.
NAME_OVERRIDES = {
    "丷": "two drops", "乛": "hook", "乚": "hook", "亅": "hook", "⺊": "divination", "⺍": "small",
    "冂": "border", "冋": "border", "丨": "line", "亻": "person", "人": "person",
    "刖": "cut", "里": "village", "青": "blue-green", "亥": "pig (zodiac)", "巳": "snake (zodiac)",
    "尼": "nun", "斤": "axe", "丩": "tangle", "彐": "hand (snout)", "娄": "to drag",
    "叚": "borrow", "丂": "breath", "矦": "target", "里": "village", "丁": "nail",
}


def vocab_chars():
    chars = []
    for path in sorted((ROOT / "vocabulary").glob("*.md")):
        if path.name == "README.md":
            continue
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.startswith("|"):
                continue
            first = line.strip("|").split("|")[0].strip()
            for ch in first:
                if "一" <= ch <= "鿿" and ch not in chars:
                    chars.append(ch)
    return chars


def short_def(entry):
    if not entry or not entry.get("definition"):
        return ""
    return entry["definition"].split(";")[0].split(",")[0].strip()


def main():
    data = {}
    for line in Path(sys.argv[1]).read_text(encoding="utf-8").splitlines():
        e = json.loads(line)
        data[e["character"]] = e

    out, missing = {}, []
    for ch in vocab_chars():
        e = data.get(ch)
        if not e:
            missing.append(ch)
            continue
        ety = e.get("etymology") or {}
        parts = [c for c in e.get("decomposition", "") if c not in IDS_OPERATORS and c != "？"]
        comps = []
        for c in parts:
            role = ""
            if ety.get("type") == "pictophonetic":
                if c == ety.get("semantic"):
                    role = "meaning"
                elif c == ety.get("phonetic"):
                    role = "sound"
            ce = data.get(c, {})
            comps.append({"char": c, "meaning": NAME_OVERRIDES.get(c) or short_def(ce),
                          "pinyin": (ce.get("pinyin") or [""])[0], "role": role})
        out[ch] = {
            "pinyin": (e.get("pinyin") or [""])[0],
            "meaning": short_def(e),
            "type": ety.get("type", ""),
            "hint": ety.get("hint", ""),
            "radical": e.get("radical", ""),
            "components": comps,
        }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{len(out)} characters -> {OUT.relative_to(ROOT)}; missing: {''.join(missing) or 'none'}")


if __name__ == "__main__":
    main()
