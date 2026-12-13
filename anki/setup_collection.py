"""Import anki/chinese.apkg into an Anki collection and configure FSRS on the deck.

Anki must be CLOSED when you run this (it edits the collection file directly).
Uses the Python library bundled with Anki itself, so run it with the system Python in isolated mode
(-I, so the repo's own anki/ folder doesn't shadow the library):

  /usr/bin/python -I anki/setup_collection.py ~/.local/share/Anki2/"User 1"/collection.anki2

Safe to run again: it updates existing notes and re-applies the same settings.
"""
import sys
from pathlib import Path

from anki.collection import Collection, ImportAnkiPackageOptions, ImportAnkiPackageRequest
from anki.import_export_pb2 import ImportAnkiPackageUpdateCondition as Update

APKG = Path(__file__).resolve().parent / "chinese.apkg"
DECK_NAME = "中文 Chinese"
PRESET_NAME = "中文 FSRS"


def main():
    col = Collection(sys.argv[1])
    try:
        log = col.import_anki_package(ImportAnkiPackageRequest(
            package_path=str(APKG),
            options=ImportAnkiPackageOptions(
                # The repo is the source of truth for words and card layout.
                merge_notetypes=True,
                update_notes=Update.IMPORT_ANKI_PACKAGE_UPDATE_CONDITION_ALWAYS,
                update_notetypes=Update.IMPORT_ANKI_PACKAGE_UPDATE_CONDITION_ALWAYS,
                with_scheduling=False, with_deck_configs=False,
            ),
        )).log
        print(f"import: {len(log.new)} new, {len(log.updated)} updated, "
              f"{len(log.duplicate)} unchanged")

        did = col.decks.id_for_name(DECK_NAME)
        if did is None:
            sys.exit(f"deck {DECK_NAME!r} not found after import")

        # Own preset, so other decks keep their settings.
        existing = [c for c in col.decks.all_config() if c["name"] == PRESET_NAME]
        conf = existing[0] if existing else col.decks.get_config(
            col.decks.add_config_returning_id(PRESET_NAME))

        conf["new"]["perDay"] = 10
        conf["new"]["delays"] = [10.0, 1440.0]   # 10m 1d
        conf["new"]["bury"] = True
        conf["rev"]["perDay"] = 9999
        conf["rev"]["bury"] = True
        conf["buryInterdayLearning"] = True
        conf["lapse"]["delays"] = [10.0]
        conf["lapse"]["leechFails"] = 8
        conf["lapse"]["leechAction"] = 1         # tag only
        conf["desiredRetention"] = 0.90
        col.decks.update_config(conf)

        deck = col.decks.get(did)
        deck["conf"] = conf["id"]
        col.decks.save(deck)

        # FSRS is a collection-wide switch (Deck options → FSRS).
        col.set_config("fsrs", True)

        cards = col.find_cards(f'"deck:{DECK_NAME}"')
        print(f"deck {DECK_NAME!r}: {len(cards)} cards, preset {PRESET_NAME!r}, "
              f"FSRS on, retention {conf['desiredRetention']}")
    finally:
        col.close()


if __name__ == "__main__":
    main()
