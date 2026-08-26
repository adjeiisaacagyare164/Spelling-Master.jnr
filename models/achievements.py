"""
Spelling Master — Achievement Definitions & Tracking
"""

from datetime import datetime

# Achievement definitions: id → metadata
ACHIEVEMENT_DEFS = {
    "first_victory": {
        "name": "First Victory",
        "description": "Answer your first word correctly",
        "icon": "🏅",
        "category": "milestone",
    },
    "hot_streak": {
        "name": "Hot Streak",
        "description": "Get 5 consecutive correct answers",
        "icon": "🔥",
        "category": "streak",
    },
    "vocabulary_explorer": {
        "name": "Vocabulary Explorer",
        "description": "Learn 25 words",
        "icon": "📚",
        "category": "vocabulary",
    },
    "dictionary_explorer": {
        "name": "Dictionary Explorer",
        "description": "Learn 100 words",
        "icon": "📖",
        "category": "vocabulary",
    },
    "word_collector": {
        "name": "Word Collector",
        "description": "Learn 200 words",
        "icon": "🗃️",
        "category": "vocabulary",
    },
    "no_hint_champion": {
        "name": "No-Hint Champion",
        "description": "Answer 10 words correctly without using any hints",
        "icon": "🧠",
        "category": "skill",
    },
    "perfect_level": {
        "name": "Perfect Level",
        "description": "Complete a level with no wrong answers",
        "icon": "⭐",
        "category": "performance",
    },
    "campaign_champion": {
        "name": "Campaign Champion",
        "description": "Complete all 5 campaign levels",
        "icon": "👑",
        "category": "campaign",
    },
    "infinite_scholar": {
        "name": "Infinite Scholar",
        "description": "Answer 50 words in Infinite Mode",
        "icon": "♾️",
        "category": "infinite",
    },
    "master_speller": {
        "name": "Master Speller",
        "description": "Reach 10,000 total score",
        "icon": "🌟",
        "category": "score",
    },
}


def check_achievements(player):
    """
    Check all achievement conditions against player state.
    Returns list of newly unlocked achievement IDs.
    """
    newly_unlocked = []
    achievements = player.get("achievements", {})
    stats = player.get("stats", {})
    journal = player.get("journal", [])
    campaign = player.get("campaign", {})
    infinite = player.get("infinite_mode", {})
    streak = player.get("streak", {})

    checks = {
        "first_victory": stats.get("total_correct", 0) >= 1,
        "hot_streak": streak.get("best", 0) >= 5,
        "vocabulary_explorer": len(journal) >= 25,
        "dictionary_explorer": len(journal) >= 100,
        "word_collector": len(journal) >= 200,
        "no_hint_champion": stats.get("no_hint_correct", 0) >= 10,
        "perfect_level": any(
            lvl.get("completed") and lvl.get("perfect")
            for lvl in campaign.get("levels", {}).values()
        ),
        "campaign_champion": campaign.get("completed", False),
        "infinite_scholar": infinite.get("words_done", 0) >= 50,
        "master_speller": player.get("score", 0) >= 10000,
    }

    for ach_id, condition in checks.items():
        if condition and not achievements.get(ach_id, {}).get("unlocked"):
            achievements[ach_id] = {
                "unlocked": True,
                "date": datetime.now().isoformat(),
            }
            newly_unlocked.append(ach_id)

    player["achievements"] = achievements
    return newly_unlocked


def get_achievement_list(player):
    """
    Return full list of achievements with unlock status for display.
    """
    achievements = player.get("achievements", {})
    result = []
    for ach_id, meta in ACHIEVEMENT_DEFS.items():
        status = achievements.get(ach_id, {})
        result.append({
            "id": ach_id,
            "name": meta["name"],
            "description": meta["description"],
            "icon": meta["icon"],
            "category": meta["category"],
            "unlocked": status.get("unlocked", False),
            "date": status.get("date"),
        })
    return result


def unlocked_count(player):
    """Count how many achievements are unlocked."""
    return sum(
        1 for a in player.get("achievements", {}).values()
        if a.get("unlocked")
    )
