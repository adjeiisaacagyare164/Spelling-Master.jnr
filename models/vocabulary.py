"""
Spelling Master — Vocabulary Database Manager
Loads, queries, and expands the vocabulary database.
"""

import json
import os
import random
from datetime import datetime

from config import BUNDLED_VOCAB_DB_PATH, VOCAB_DB_PATH, DATA_DIR


class VocabularyDB:
    """Manages the vocabulary database (built-in + imported words)."""

    def __init__(self):
        self.data = self._load()

    def _load(self):
        """Load vocabulary from JSON file."""
        source_path = VOCAB_DB_PATH if os.path.exists(VOCAB_DB_PATH) else BUNDLED_VOCAB_DB_PATH
        if os.path.exists(source_path):
            try:
                with open(source_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except (json.JSONDecodeError, IOError):
                return {"words": [], "imported_words": [], "last_updated": ""}
        return {"words": [], "imported_words": [], "last_updated": ""}

    def save(self):
        """Persist vocabulary database to JSON."""
        os.makedirs(DATA_DIR, exist_ok=True)
        self.data["last_updated"] = datetime.now().isoformat()
        with open(VOCAB_DB_PATH, "w", encoding="utf-8") as f:
            json.dump(self.data, f, indent=2, ensure_ascii=False)

    @property
    def all_words(self):
        """Return all words (built-in + imported)."""
        return self.data.get("words", []) + self.data.get("imported_words", [])

    def get_words_for_level(self, level, exclude=None):
        """
        Get words assigned to a specific campaign level.
        Optionally exclude already-seen words.
        """
        exclude = set(w.lower() for w in (exclude or []))
        from config import LEVELS
        level_config = LEVELS.get(level)
        if not level_config:
            return []

        categories = [c.lower() for c in level_config["categories"]]
        candidates = []
        for w in self.all_words:
            if w.get("level") == level or w.get("category", "").lower() in categories:
                if w["word"].lower() not in exclude:
                    candidates.append(w)

        random.shuffle(candidates)
        return candidates

    def get_words_for_infinite(self, exclude=None):
        """Get random words for Infinite Mode from local DB."""
        exclude = set(w.lower() for w in (exclude or []))
        candidates = [w for w in self.all_words if w["word"].lower() not in exclude]
        random.shuffle(candidates)
        return candidates

    def get_random_word(self, exclude=None):
        """Get a single random word from the full database."""
        exclude = set(w.lower() for w in (exclude or []))
        candidates = [w for w in self.all_words if w["word"].lower() not in exclude]
        if not candidates:
            return None
        return random.choice(candidates)

    def get_daily_word(self, date_seed=None):
        """
        Get a deterministic word for the daily challenge based on the date.
        Same date always returns same word.
        """
        if date_seed is None:
            date_seed = datetime.now().strftime("%Y-%m-%d")

        all_w = self.all_words
        if not all_w:
            return None

        # Deterministic selection based on date hash
        seed = sum(ord(c) for c in date_seed) * 31 + len(date_seed)
        idx = seed % len(all_w)
        return all_w[idx]

    def add_imported_word(self, word_entry):
        """
        Add a validated online word to the imported_words list.
        Prevents duplicates.
        """
        existing = set(
            w["word"].lower()
            for w in self.data.get("words", []) + self.data.get("imported_words", [])
        )
        if word_entry["word"].lower() in existing:
            return False

        word_entry["imported_date"] = datetime.now().isoformat()
        if "imported_words" not in self.data:
            self.data["imported_words"] = []
        self.data["imported_words"].append(word_entry)
        self.save()
        return True

    def word_count(self):
        """Total number of words in the database."""
        return len(self.all_words)

    def search(self, query):
        """Search words by partial match on word or definition."""
        query = query.lower()
        return [
            w for w in self.all_words
            if query in w["word"].lower() or query in w.get("definition", "").lower()
        ]

    def get_by_category(self, category):
        """Filter words by category."""
        return [w for w in self.all_words if w.get("category", "").lower() == category.lower()]

    def get_by_difficulty(self, difficulty):
        """Filter words by difficulty level."""
        return [w for w in self.all_words if w.get("difficulty") == difficulty]
