"""Loads cards from JSON. Validates basic shape and rejects malformed entries loudly."""
import json
from pathlib import Path


REQUIRED_FIELDS = {"id", "topic", "question", "options", "correct"}


class CardLibrary:
    def __init__(self, path):
        self.path = Path(path)
        with open(self.path, encoding="utf-8") as f:
            data = json.load(f)
        cards = data.get("cards", [])
        self.cards = {}
        for c in cards:
            missing = REQUIRED_FIELDS - set(c)
            if missing:
                raise ValueError(f"Card {c.get('id', '?')} missing fields: {missing}")
            if not (0 <= c["correct"] < len(c["options"])):
                raise ValueError(f"Card {c['id']} has out-of-range 'correct' index")
            self.cards[c["id"]] = c

    def all_ids(self):
        return list(self.cards.keys())

    def get(self, card_id):
        return self.cards[card_id]
