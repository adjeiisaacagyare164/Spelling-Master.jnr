"""
Spelling Master — Player Data Model
Handles all player state: profile, campaign, scores, journal, achievements, stats.
Persists to JSON file.
"""

import json
import os
from datetime import datetime

from config import PLAYER_DATA_PATH, DATA_DIR


def _default_player():
    """Return a fresh player data structure."""
    return {
        "profile": {
            "name": "",
            "created": datetime.now().isoformat(),
            "sessions": 0,
            "last_played": None,
        },
        "campaign": {
            "current_level": 1,
            "completed": False,
            "levels": {
                "1": {"completed": False, "words_done": 0, "score": 0, "perfect": True},
                "2": {"completed": False, "words_done": 0, "score": 0, "perfect": True},
                "3": {"completed": False, "words_done": 0, "score": 0, "perfect": True},
                "4": {"completed": False, "words_done": 0, "score": 0, "perfect": True},
                "5": {"completed": False, "words_done": 0, "score": 0, "perfect": True},
            },
        },
        "score": 0,
        "streak": {
            "current": 0,
            "best": 0,
        },
        "rank": "Beginner",
        "rank_icon": "🌱",
        "infinite_mode": {
            "unlocked": False,
            "words_done": 0,
            "score": 0,
            "best_streak": 0,
        },
        "journal": [],  # [{word, definition, category, difficulty, example, date_learned, correct_count}]
        "achievements": {},  # {id: {unlocked: bool, date: str}}
        "stats": {
            "total_correct": 0,
            "total_incorrect": 0,
            "total_skipped": 0,
            "total_words_learned": 0,
            "highest_streak": 0,
            "total_score": 0,
            "total_sessions": 0,
            "no_hint_correct": 0,
            "daily_challenges_completed": 0,
        },
        "seen_words": [],  # Words already shown in campaign
        "daily_challenge": {
            "last_completed_date": None,
            "streak": 0,
        },
        "settings": {
            "sound": True,
            "animations": True,
            "difficulty_preference": "normal",
        },
        "high_scores": [],  # [{name, score, date, words_learned}]
    }


def load_player():
    """Load player data from JSON file, or return default if no save exists."""
    if os.path.exists(PLAYER_DATA_PATH):
        try:
            with open(PLAYER_DATA_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            # Merge with defaults to handle schema evolution
            default = _default_player()
            _merge_defaults(data, default)
            return data
        except (json.JSONDecodeError, IOError):
            return _default_player()
    return _default_player()


def save_player(data):
    """Persist player data to JSON file."""
    os.makedirs(os.path.dirname(PLAYER_DATA_PATH), exist_ok=True)
    data["profile"]["last_played"] = datetime.now().isoformat()
    with open(PLAYER_DATA_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def reset_player():
    """Delete save file and return fresh player data."""
    if os.path.exists(PLAYER_DATA_PATH):
        os.remove(PLAYER_DATA_PATH)
    return _default_player()


def add_to_journal(player, word_entry):
    """
    Add a word to the player's vocabulary journal.
    If the word already exists, increment correct_count.
    """
    for entry in player["journal"]:
        if entry["word"].lower() == word_entry["word"].lower():
            entry["correct_count"] = entry.get("correct_count", 0) + 1
            return player

    journal_entry = {
        "word": word_entry["word"],
        "definition": word_entry.get("definition", ""),
        "category": word_entry.get("category", "General"),
        "difficulty": word_entry.get("difficulty", 1),
        "example": word_entry.get("example", ""),
        "date_learned": datetime.now().isoformat(),
        "correct_count": 1,
        "part_of_speech": word_entry.get("part_of_speech", ""),
        "synonyms": word_entry.get("synonyms", []),
    }
    player["journal"].append(journal_entry)
    player["stats"]["total_words_learned"] = len(player["journal"])
    return player


def add_high_score(player):
    """Snapshot the current score into high_scores list."""
    entry = {
        "name": player["profile"]["name"],
        "score": player["score"],
        "date": datetime.now().isoformat(),
        "words_learned": len(player["journal"]),
    }
    player["high_scores"].append(entry)
    player["high_scores"].sort(key=lambda x: x["score"], reverse=True)
    player["high_scores"] = player["high_scores"][:10]  # Keep top 10
    return player


def _merge_defaults(data, defaults):
    """Recursively merge default keys into data dict (preserves existing values)."""
    for key, value in defaults.items():
        if key not in data:
            data[key] = value
        elif isinstance(value, dict) and isinstance(data.get(key), dict):
            _merge_defaults(data[key], value)
