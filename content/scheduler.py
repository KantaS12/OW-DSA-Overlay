"""Simplified SM-2 spaced repetition.

State per card: ease factor, current interval (days), repetition count, next-due timestamp.
On correct: ease nudges up, interval grows by ease factor.
On wrong:   reps reset, interval back to 1 day, ease drops slightly.
Cards never seen are always eligible.
"""
import json
import random
from datetime import datetime, timedelta
from pathlib import Path


class Scheduler:
    def __init__(self, library, progress_path):
        self.library = library
        self.progress_path = Path(progress_path)
        self.progress = self._load()

    # ----- persistence -----
    def _load(self):
        if self.progress_path.exists():
            try:
                with open(self.progress_path, encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, OSError):
                return {}
        return {}

    def _save(self):
        self.progress_path.parent.mkdir(exist_ok=True, parents=True)
        with open(self.progress_path, "w", encoding="utf-8") as f:
            json.dump(self.progress, f, indent=2)

    # ----- internals -----
    def _entry(self, card_id):
        if card_id not in self.progress:
            self.progress[card_id] = {
                "ease": 2.5,
                "interval_days": 0,
                "reps": 0,
                "due": datetime.utcnow().isoformat(),
            }
        return self.progress[card_id]

    # ----- public API -----
    def next_card(self):
        """Return a random card that is unseen or due. None if everything's scheduled later."""
        now = datetime.utcnow()
        unseen = []
        due = []
        for cid in self.library.all_ids():
            entry = self.progress.get(cid)
            if entry is None:
                unseen.append(cid)
            else:
                try:
                    if datetime.fromisoformat(entry["due"]) <= now:
                        due.append(cid)
                except (ValueError, KeyError):
                    unseen.append(cid)
        # Prefer unseen so the user gets exposure to new material first.
        pool = unseen if unseen else due
        if not pool:
            return None
        return self.library.get(random.choice(pool))

    def grade(self, card_id, correct: bool):
        entry = self._entry(card_id)
        if correct:
            if entry["reps"] == 0:
                entry["interval_days"] = 1
            elif entry["reps"] == 1:
                entry["interval_days"] = 3
            else:
                entry["interval_days"] = max(1, round(entry["interval_days"] * entry["ease"]))
            entry["reps"] += 1
            entry["ease"] = min(3.0, entry["ease"] + 0.1)
        else:
            entry["reps"] = 0
            entry["interval_days"] = 1
            entry["ease"] = max(1.3, entry["ease"] - 0.2)
        entry["due"] = (datetime.utcnow() + timedelta(days=entry["interval_days"])).isoformat()
        self._save()
