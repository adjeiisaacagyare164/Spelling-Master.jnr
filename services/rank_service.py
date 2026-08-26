"""
Spelling Master — Rank Service
Calculates player rank based on progress, score, vocabulary, and achievements.
"""

from config import RANKS
from models.achievements import unlocked_count


def calculate_rank(player):
    """
    Determine the player's current rank based on multiple criteria.
    Returns (rank_name, rank_icon).
    """
    words_learned = len(player.get("journal", []))
    score = player.get("score", 0)
    campaign = player.get("campaign", {})
    ach_count = unlocked_count(player)

    # Determine highest completed level
    max_level = 0
    for level_num in range(1, 6):
        level_data = campaign.get("levels", {}).get(str(level_num), {})
        if level_data.get("completed"):
            max_level = level_num

    # Find the highest rank the player qualifies for
    current_rank = RANKS[0]
    for rank in RANKS:
        if (
            words_learned >= rank["min_words"]
            and score >= rank["min_score"]
            and max_level >= rank["min_level"]
            and ach_count >= rank["min_achievements"]
        ):
            current_rank = rank
        else:
            break

    return current_rank["name"], current_rank["icon"]


def get_next_rank(player):
    """
    Get the requirements for the next rank.
    Returns dict with rank info and progress percentages, or None if at max rank.
    """
    current_name = player.get("rank", "Beginner")

    # Find current rank index
    current_idx = 0
    for i, rank in enumerate(RANKS):
        if rank["name"] == current_name:
            current_idx = i
            break

    if current_idx >= len(RANKS) - 1:
        return None  # Already at max rank

    next_rank = RANKS[current_idx + 1]
    words_learned = len(player.get("journal", []))
    score = player.get("score", 0)
    ach_count = unlocked_count(player)

    campaign = player.get("campaign", {})
    max_level = 0
    for level_num in range(1, 6):
        level_data = campaign.get("levels", {}).get(str(level_num), {})
        if level_data.get("completed"):
            max_level = level_num

    def pct(current, required):
        if required == 0:
            return 100
        return min(100, int((current / required) * 100))

    return {
        "name": next_rank["name"],
        "icon": next_rank["icon"],
        "progress": {
            "words": {
                "current": words_learned,
                "required": next_rank["min_words"],
                "percent": pct(words_learned, next_rank["min_words"]),
            },
            "score": {
                "current": score,
                "required": next_rank["min_score"],
                "percent": pct(score, next_rank["min_score"]),
            },
            "level": {
                "current": max_level,
                "required": next_rank["min_level"],
                "percent": pct(max_level, next_rank["min_level"]),
            },
            "achievements": {
                "current": ach_count,
                "required": next_rank["min_achievements"],
                "percent": pct(ach_count, next_rank["min_achievements"]),
            },
        },
    }
