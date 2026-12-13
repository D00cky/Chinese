# Anki

The deck is built automatically from the tables in `vocabulary/`.

## Update the deck after adding words
```sh
.venv/bin/python anki/make_audio.py      # native-voice MP3s for new words -> media/audio/words/
.venv/bin/python anki/build_deck.py      # creates anki/chinese.apkg
anki anki/chinese.apkg                   # or File → Import in Anki
```
Every word has a stable ID, so importing again **updates** cards and keeps your review history.

The back of each card also shows the **character breakdown** (components, green = meaning, blue = sound, from `anki/data/components.json`)
and your **mnemonic** 💡 from [`characters/mnemonics.md`](../characters/mnemonics.md). To refresh the breakdown data after adding words:
`python3 -I anki/make_components.py <makemeahanzi dictionary.txt>` (source: github.com/skishore/makemeahanzi, LGPL-3.0).

Each word creates 2 cards:
- **Recognition**: 汉字 → pinyin + meaning (reading)
- **Production**: meaning → 汉字 (say it out loud and write it on paper before flipping)

## Automatic import + FSRS (recommended)
With Anki **closed**:
```sh
/usr/bin/python -I anki/setup_collection.py ~/.local/share/Anki2/"User 1"/collection.anki2
```
This imports or updates the deck, creates the preset **中文 FSRS** with the settings below, and turns FSRS on.
`-I` is needed so the repo's `anki/` folder doesn't hide Anki's own Python library.

## FSRS setup by hand (same settings)

FSRS is Anki's modern scheduler. It predicts when you're about to forget each card,
which means fewer reviews for the same retention.

Click the ⚙️ next to the **中文 Chinese** deck → **Options**:

| Section | Setting | Value | Why |
|---------|---------|-------|-----|
| Daily Limits | New cards/day | **10** | ~20 new cards a day (2 per word). Raise later if reviews feel easy |
| Daily Limits | Maximum reviews/day | **9999** | Never hide due reviews. A backlog breaks FSRS |
| New Cards | Learning steps | **10m 1d** | FSRS handles longer intervals; keep steps short |
| Lapses | Relearning steps | **10m** | |
| Lapses | Leech threshold / action | **8 / Tag Only** | Find words that don't stick and fix them (mnemonic, example) |
| Burying | Bury new / review / interday siblings | **all ON** | Recognition and production of the same word don't show up on the same day |
| **FSRS** | FSRS | **ON** | |
| FSRS | Desired retention | **0.90** | Best balance of effort and memory. 0.85 = fewer reviews; 0.95 = many more |
| FSRS | Optimize | press it after **~400+ reviews**, then about once a month | Fits the algorithm to *your* memory. Until then the default parameters are good |

Click **Save**.

## Grading rules (important for FSRS)
- **Again**: you didn't remember, or got the **tone** wrong. A wrong tone means a wrong word.
- **Good**: you remembered. This should be most of your presses.
- **Hard**: you remembered, but with real effort. **Never** press Hard when you forgot.
- **Easy**: instant and effortless. Use it rarely.

Don't change your grading habits or reset cards. FSRS learns from your history.

## Phone
Install **AnkiDroid** (Android) or **AnkiMobile** (iOS), create an AnkiWeb account, and click **Sync** in Anki on the desktop.
Audio is real MP3 files (voice zh-CN-XiaoxiaoNeural, made by `anki/make_audio.py`), so it plays everywhere, Linux included.
It plays on the back of the card. Single characters with several readings (了, 地, 都, 还…) may be read with the other reading. Trust the pinyin on the card.
