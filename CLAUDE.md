# Chinese learning repo

The user is learning Mandarin (Simplified + Pinyin) from zero. Their native language is Portuguese; lessons are written in English.

Every session MUST be recorded:
- New lesson → `lessons/NN-topic/README.md` (explanation, vocab, grammar, dialogue, exercises). Add it to the roadmap in the root README and `progress/roadmap.md`.
- New words → the topic file in `vocabulary/` (and its index count), then run `.venv/bin/python anki/make_audio.py` and `.venv/bin/python anki/build_deck.py` (venv: `python3 -m venv .venv && .venv/bin/pip install genanki edge-tts`). To push into Anki: close Anki, run `/usr/bin/python -I anki/setup_collection.py ~/.local/share/Anki2/"User 1"/collection.anki2`, reopen. Never change DECK_ID/MODEL_ID or the guid scheme in that script.
- New grammar point → its own file in `grammar/`, listed in `grammar/README.md`.
- New characters → `characters/README.md`. Mnemonics the user creates → `characters/mnemonics.md` (they appear on the Anki cards; never edit them in Anki). For new words also re-run `anki/make_components.py` with Make Me a Hanzi's dictionary.txt.
- Pronunciation notes → `pronunciation/`.
- Media (audio, recordings, images, videos watched) → `media/`.
- Always add a dated entry at the top of `progress/log.md` and update the stats in `progress/README.md`.
- Correct the user's `answers.md` with explanations, then commit.
