"""
Spelling Master — Daily Challenge
One special word per day with double scoring.
"""

import json
import os
from datetime import datetime

from config import DAILY_CHALLENGE_PATH, DATA_DIR


def get_daily_challenge_state():
    """Load the daily challenge tracking file."""
    if os.path.exists(DAILY_CHALLENGE_PATH):
        try:
            with open(DAILY_CHALLENGE_PATH, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError):
            pass
    return {"date": None, "word": None, "completed_by": []}


def save_daily_challenge_state(state):
    """Persist daily challenge state."""
    os.makedirs(DATA_DIR, exist_ok=True)
    with open(DAILY_CHALLENGE_PATH, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)


def is_daily_challenge_available(player):
    """Check if the player has already completed today's daily challenge."""
    today = datetime.now().strftime("%Y-%m-%d")
    last = player.get("daily_challenge", {}).get("last_completed_date")
    return last != today


def complete_daily_challenge(player):
    """Mark today's daily challenge as completed for the player."""
    today = datetime.now().strftime("%Y-%m-%d")
    if "daily_challenge" not in player:
        player["daily_challenge"] = {}

    last = player["daily_challenge"].get("last_completed_date")

    # Check if yesterday was completed to maintain streak
    player["daily_challenge"]["last_completed_date"] = today
    player["daily_challenge"]["streak"] = player["daily_challenge"].get("streak", 0) + 1
    player["stats"]["daily_challenges_completed"] = (
        player["stats"].get("daily_challenges_completed", 0) + 1
    )
    return player
