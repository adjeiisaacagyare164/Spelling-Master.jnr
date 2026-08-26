"""
Spelling Master — Core Game Engine
Scoring, hints, streaks, skip cost, and answer validation.
"""

from config import (
    MAX_ATTEMPTS,
    POINTS_BY_ATTEMPT,
    LEVEL_COMPLETE_BONUS,
    STREAK_5_BONUS,
    STREAK_10_BONUS,
    SKIP_COST_PERCENT,
    SKIP_COST_MIN,
    SKIP_COST_MAX,
    FAIL_PENALTY,
    DAILY_CHALLENGE_MULTIPLIER,
    LEVELS,
)


def check_answer(submitted, correct):
    """
    Check if the submitted answer matches the correct word.
    Case-insensitive, strips whitespace.
    """
    return submitted.strip().lower() == correct.strip().lower()


def calculate_score(attempt_number, is_daily=False):
    """
    Calculate points earned for a correct answer.
    attempt_number: which attempt was used (1-5, where 1 = first try).
    """
    base = POINTS_BY_ATTEMPT.get(attempt_number, 60)
    if is_daily:
        base *= DAILY_CHALLENGE_MULTIPLIER
    return base


def calculate_skip_cost(current_score):
    """
    Calculate the cost of skipping a word.
    25% of current score, clamped between min and max.
    """
    cost = int(current_score * SKIP_COST_PERCENT)
    return max(SKIP_COST_MIN, min(SKIP_COST_MAX, cost))


def get_hint(word, attempts_remaining, definition):
    """
    Generate progressive hints based on remaining attempts.
    More attempts remaining = weaker hints.
    Fewer attempts remaining = stronger hints.

    Returns a dict of hint information to display.
    """
    hints = {
        "definition": definition,
        "word_length": len(word),
        "first_letter": None,
        "last_letter": None,
        "partial": None,
        "strong_clue": None,
    }

    if attempts_remaining <= 4:
        # After first wrong answer — reveal first letter
        hints["first_letter"] = word[0].upper()

    if attempts_remaining <= 3:
        # After second wrong answer — reveal last letter
        hints["last_letter"] = word[-1].upper()

    if attempts_remaining <= 2:
        # After third wrong answer — reveal partial positions
        # Show every other letter
        partial = []
        for i, ch in enumerate(word):
            if i == 0 or i == len(word) - 1 or i % 3 == 0:
                partial.append(ch.upper())
            else:
                partial.append("_")
        hints["partial"] = " ".join(partial)

    if attempts_remaining <= 1:
        # After fourth wrong answer — strong clue
        # Show most letters, leaving only 1-2 blanked
        strong = []
        blanked = 0
        max_blanks = max(1, len(word) // 4)
        for i, ch in enumerate(word):
            if i > 0 and i < len(word) - 1 and blanked < max_blanks and i % 3 == 1:
                strong.append("_")
                blanked += 1
            else:
                strong.append(ch.upper())
        hints["strong_clue"] = " ".join(strong)

    return hints


def update_streak(player, correct):
    """
    Update player's streak. Returns list of bonus events (e.g., streak milestones).
    """
    bonuses = []

    if correct:
        player["streak"]["current"] += 1
        if player["streak"]["current"] > player["streak"]["best"]:
            player["streak"]["best"] = player["streak"]["current"]
            player["stats"]["highest_streak"] = player["streak"]["best"]

        # Check streak bonuses
        if player["streak"]["current"] == 5:
            bonuses.append({
                "type": "streak_bonus",
                "value": STREAK_5_BONUS,
                "message": "🔥 5 Streak Bonus! +{} points".format(STREAK_5_BONUS),
            })
            player["score"] += STREAK_5_BONUS
            player["stats"]["total_score"] = player["score"]

        elif player["streak"]["current"] == 10:
            bonuses.append({
                "type": "streak_bonus",
                "value": STREAK_10_BONUS,
                "message": "🔥🔥 10 Streak Bonus! +{} points".format(STREAK_10_BONUS),
            })
            player["score"] += STREAK_10_BONUS
            player["stats"]["total_score"] = player["score"]

        elif player["streak"]["current"] > 10 and player["streak"]["current"] % 10 == 0:
            # Every additional 10-streak
            bonuses.append({
                "type": "streak_bonus",
                "value": STREAK_10_BONUS,
                "message": "🔥🔥 {} Streak Bonus! +{} points".format(
                    player["streak"]["current"], STREAK_10_BONUS
                ),
            })
            player["score"] += STREAK_10_BONUS
            player["stats"]["total_score"] = player["score"]
    else:
        player["streak"]["current"] = 0

    return bonuses


def check_level_complete(player, level):
    """
    Check if the current level is complete based on words done.
    Returns True if level just completed.
    """
    level_config = LEVELS.get(level)
    if not level_config:
        return False

    level_key = str(level)
    level_data = player["campaign"]["levels"].get(level_key, {})
    words_done = level_data.get("words_done", 0)

    if words_done >= level_config["words_required"] and not level_data.get("completed"):
        level_data["completed"] = True
        player["campaign"]["levels"][level_key] = level_data

        # Award level complete bonus
        player["score"] += LEVEL_COMPLETE_BONUS
        player["stats"]["total_score"] = player["score"]

        # Advance to next level
        if level < 5:
            player["campaign"]["current_level"] = level + 1
        else:
            # Campaign complete!
            player["campaign"]["completed"] = True
            player["infinite_mode"]["unlocked"] = True

        return True
    return False


def apply_fail_penalty(player):
    """Deduct points when all attempts are exhausted."""
    player["score"] = max(0, player["score"] - FAIL_PENALTY)
    player["stats"]["total_score"] = player["score"]
