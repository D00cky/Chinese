# 中文 Chinese: from zero

My log for learning Mandarin Chinese (Simplified characters + Pinyin), starting from scratch.

## Repo structure

| Folder | What goes there |
|--------|-----------------|
| [`lessons/`](lessons/) | Numbered lessons: explanation, dialogue, exercises, my `answers.md` |
| [`grammar/`](grammar/) | One file per grammar point (rule, examples, mistakes) |
| [`vocabulary/`](vocabulary/) | Words grouped by topic |
| [`characters/`](characters/) | Hanzi I can write, with radicals and memory hooks |
| [`pronunciation/`](pronunciation/) | Pinyin, tones, tone-change rules |
| [`media/`](media/) | Audio, my recordings, images, videos/series/songs log |
| [`resources/`](resources/) | Apps, books, websites |
| [`anki/`](anki/) | Flashcard deck built from `vocabulary/`, FSRS setup |
| [`progress/`](progress/) | Roadmap checklist, study log, stats |

## Routine for each session

1. Study the lesson and **say every example out loud**.
2. Write exercise answers in `lessons/NN-*/answers.md`.
3. Add new words to `vocabulary/`, grammar points to `grammar/`, characters to `characters/`.
   Then rebuild and import the Anki deck (`.venv/bin/python anki/build_deck.py`).
4. Do your Anki reviews **every day**.
5. Add an entry to [`progress/log.md`](progress/log.md) and tick [`progress/roadmap.md`](progress/roadmap.md).
6. Commit and push.

About 20–30 minutes a day works better than one long session a week.

## Roadmap (HSK 1 level)

| # | Lesson | Goal |
|---|--------|------|
| 00 | [Pinyin & the 4 tones](lessons/00-pinyin-and-tones/) | Read and pronounce any pinyin syllable |
| 01 | [Greetings & first sentences](lessons/01-greetings/) | Say hello, give your name, say thank you |
| 02 | Numbers 0–99 | Count, say your age and phone number |
| 03 | Family & 有 (to have) | Talk about your family |
| 04 | Questions: 吗, 什么, 谁, 哪儿 | Ask basic questions |
| 05 | Dates & time | Days, months, telling time |
| 06 | Food & ordering | Order in a restaurant |
| 07 | Measure words (个, 本, 杯…) | Count things correctly |
| 08 | Places & directions | Ask where things are |
| 09 | Verbs of activity & 了 | Talk about what you did |
| 10 | HSK 1 review | Mock test |

## Useful tools

- **Pleco** (phone app): the best Chinese dictionary
- **Anki** (with FSRS): spaced-repetition flashcards, see [`anki/`](anki/)
- **Pinyin typing**: add a Chinese (Pinyin) input method (e.g. `fcitx5-chinese-addons` on Linux)
- **HSK Standard Course 1**: the standard beginner textbook

## Credits & licenses

- HSK word lists: [complete-hsk-vocabulary](https://github.com/drkameleon/complete-hsk-vocabulary) (MIT)
- Character breakdowns in `anki/data/components.json`: derived from [Make Me a Hanzi](https://github.com/skishore/makemeahanzi) `dictionary.txt` (LGPL-3.0)
- Word audio in `media/audio/words/`: generated with Microsoft Edge neural TTS via [edge-tts](https://github.com/rany2/edge-tts)
