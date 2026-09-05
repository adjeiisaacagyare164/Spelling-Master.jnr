"""
Spelling Master — Flask Application
Main entry point and API routes.
"""

import os
import logging
# pyrefly: ignore [missing-import]
from flask import Flask, render_template, jsonify, request

from config import LEVELS, THEMES, MAX_ATTEMPTS, DATA_DIR
from models.player import load_player, save_player, reset_player, add_to_journal, add_high_score
from models.vocabulary import VocabularyDB
from models.achievements import check_achievements, get_achievement_list, ACHIEVEMENT_DEFS
from models.daily_challenge import (
    is_daily_challenge_available,
    complete_daily_challenge,
)
from services.game_engine import (
    check_answer,
    calculate_score,
    calculate_skip_cost,
    get_hint,
    update_streak,
    check_level_complete,
    apply_fail_penalty,
)
from services.api_service import enrich_word_data, fetch_and_validate_random_word
from services.rank_service import calculate_rank, get_next_rank

# ---------------------------------------------------------------------------
# Setup
# ---------------------------------------------------------------------------
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.secret_key = os.urandom(24)

VALID_MODES = {"campaign", "infinite", "daily"}

# Ensure data directory exists
os.makedirs(DATA_DIR, exist_ok=True)

# Initialize vocabulary database
vocab_db = VocabularyDB()

# ---------------------------------------------------------------------------
# Page Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    """Serve the main SPA page."""
    return render_template("index.html")


# ---------------------------------------------------------------------------
# Player API
# ---------------------------------------------------------------------------

@app.route("/api/player", methods=["GET"])
def api_get_player():
    """Load player data."""
    player = load_player()
    # Update rank on load
    rank_name, rank_icon = calculate_rank(player)
    player["rank"] = rank_name
    player["rank_icon"] = rank_icon
    return jsonify(player)


@app.route("/api/player", methods=["POST"])
def api_save_player():
    """Save player data."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "A JSON object is required"}), 400
    save_player(data)
    return jsonify({"status": "saved"})


@app.route("/api/player/reset", methods=["POST"])
def api_reset_player():
    """Reset player to fresh state."""
    player = reset_player()
    return jsonify(player)


@app.route("/api/player/set-name", methods=["POST"])
def api_set_name():
    """Set or update player name."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "A JSON object is required"}), 400

    name = data.get("name", "")
    if not isinstance(name, str):
        return jsonify({"error": "Name must be text"}), 400
    name = name.strip()
    if not name:
        return jsonify({"error": "Name is required"}), 400

    player = load_player()
    player["profile"]["name"] = name
    player["profile"]["sessions"] += 1
    save_player(player)
    return jsonify(player)


# ---------------------------------------------------------------------------
# Vocabulary API
# ---------------------------------------------------------------------------

@app.route("/api/vocabulary/next", methods=["GET"])
def api_next_word():
    """
    Get the next word to play.
    Query params:
        mode: 'campaign' or 'infinite' or 'daily'
        level: level number (for campaign)
    """
    mode = request.args.get("mode", "campaign")
    player = load_player()

    if mode == "daily":
        word_entry = vocab_db.get_daily_word()
        if word_entry:
            return jsonify({
                "word_data": {
                    "definition": word_entry["definition"],
                    "category": word_entry.get("category", "General"),
                    "difficulty": word_entry.get("difficulty", 1),
                    "example": word_entry.get("example", ""),
                    "word_length": len(word_entry["word"]),
                    "word_id": word_entry["word"],
                },
                "is_daily": True,
                "daily_available": is_daily_challenge_available(player),
            })
        return jsonify({"error": "No daily challenge available"}), 404

    elif mode == "infinite":
        # Infinite mode — pull from local DB first, then try online
        seen = player.get("seen_words", [])
        candidates = vocab_db.get_words_for_infinite(exclude=seen)

        if candidates:
            word_entry = candidates[0]
        else:
            # Try fetching a new word online
            word_entry = fetch_and_validate_random_word()
            if word_entry:
                vocab_db.add_imported_word(word_entry)
            else:
                # Reset seen words and retry from local DB
                player["seen_words"] = []
                save_player(player)
                candidates = vocab_db.get_words_for_infinite()
                word_entry = candidates[0] if candidates else None

        if not word_entry:
            return jsonify({"error": "No words available"}), 404

        return jsonify({
            "word_data": {
                "definition": word_entry["definition"],
                "category": word_entry.get("category", "General"),
                "difficulty": word_entry.get("difficulty", 1),
                "example": word_entry.get("example", ""),
                "word_length": len(word_entry["word"]),
                "word_id": word_entry["word"],
            },
            "is_daily": False,
        })

    else:
        # Campaign mode
        level = player["campaign"]["current_level"]
        if player["campaign"]["completed"]:
            return jsonify({"campaign_complete": True})

        seen = player.get("seen_words", [])
        candidates = vocab_db.get_words_for_level(level, exclude=seen)

        if not candidates:
            # Level might be complete, check
            return jsonify({"error": "No more words for this level"}), 404

        word_entry = candidates[0]
        level_config = LEVELS.get(level, {})
        level_data = player["campaign"]["levels"].get(str(level), {})

        return jsonify({
            "word_data": {
                "definition": word_entry["definition"],
                "category": word_entry.get("category", "General"),
                "difficulty": word_entry.get("difficulty", 1),
                "example": word_entry.get("example", ""),
                "word_length": len(word_entry["word"]),
                "word_id": word_entry["word"],
            },
            "level": level,
            "level_name": level_config.get("name", f"Level {level}"),
            "level_theme": level_config.get("theme", "neon-blue"),
            "words_done": level_data.get("words_done", 0),
            "words_required": level_config.get("words_required", 10),
            "is_daily": False,
        })


@app.route("/api/vocabulary/validate", methods=["POST"])
def api_validate_answer():
    """
    Validate a player's spelling answer.
    Body: { word_id, answer, attempt, mode, is_daily, used_hints }
    """
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "A JSON object is required"}), 400

    word_id = data.get("word_id")
    answer = data.get("answer")
    attempt = data.get("attempt", 1)
    mode = data.get("mode", "campaign")
    is_daily = data.get("is_daily", False)
    used_hints = data.get("used_hints", False)

    if not isinstance(word_id, str) or not word_id.strip():
        return jsonify({"error": "A valid word_id is required"}), 400
    if not isinstance(answer, str):
        return jsonify({"error": "Answer must be text"}), 400
    if mode not in VALID_MODES:
        return jsonify({"error": "Invalid game mode"}), 400
    if not isinstance(attempt, int) or isinstance(attempt, bool) or not 1 <= attempt <= MAX_ATTEMPTS:
        return jsonify({"error": f"Attempt must be between 1 and {MAX_ATTEMPTS}"}), 400
    if not isinstance(is_daily, bool) or not isinstance(used_hints, bool):
        return jsonify({"error": "is_daily and used_hints must be boolean"}), 400
    if is_daily != (mode == "daily"):
        return jsonify({"error": "Daily flag does not match game mode"}), 400

    player = load_player()
    word_entry = _find_word_entry(word_id)
    if not _word_exists(word_id):
        return jsonify({"error": "Unknown word"}), 404

    if mode == "daily":
        daily_word = vocab_db.get_daily_word()
        if not daily_word or daily_word["word"].lower() != word_id.lower():
            return jsonify({"error": "Word is not today's challenge"}), 400
        if not is_daily_challenge_available(player):
            return jsonify({"error": "Today's challenge is already complete"}), 409

    correct = check_answer(answer, word_id)

    result = {
        "correct": correct,
        "correct_word": word_id,
        "attempt": attempt,
        "points_earned": 0,
        "bonuses": [],
        "new_achievements": [],
        "level_complete": False,
        "campaign_complete": False,
        "streak": player["streak"]["current"],
        "total_score": player["score"],
    }

    if correct:
        # Calculate score
        points = calculate_score(attempt, is_daily=is_daily)
        player["score"] += points
        player["stats"]["total_score"] = player["score"]
        player["stats"]["total_correct"] += 1

        if not used_hints:
            player["stats"]["no_hint_correct"] = player["stats"].get("no_hint_correct", 0) + 1

        # Track seen word
        if word_id.lower() not in [w.lower() for w in player.get("seen_words", [])]:
            player.setdefault("seen_words", []).append(word_id.lower())

        # Update streak
        bonuses = update_streak(player, True)
        result["bonuses"] = bonuses

        # Add to journal
        if word_entry:
            add_to_journal(player, word_entry)

        # Mode-specific logic
        if mode == "campaign":
            level = player["campaign"]["current_level"]
            level_key = str(level)
            player["campaign"]["levels"][level_key]["words_done"] += 1
            player["campaign"]["levels"][level_key]["score"] += points

            # Check level completion
            level_complete = check_level_complete(player, level)
            result["level_complete"] = level_complete
            result["campaign_complete"] = player["campaign"]["completed"]

            if level_complete:
                result["bonuses"].append({
                    "type": "level_complete",
                    "value": 500,
                    "message": "🎉 Level Complete! +500 points",
                })

        elif mode == "infinite":
            player["infinite_mode"]["words_done"] += 1
            player["infinite_mode"]["score"] += points
            if player["streak"]["current"] > player["infinite_mode"].get("best_streak", 0):
                player["infinite_mode"]["best_streak"] = player["streak"]["current"]

        elif mode == "daily":
            complete_daily_challenge(player)

        # Update rank
        rank_name, rank_icon = calculate_rank(player)
        player["rank"] = rank_name
        player["rank_icon"] = rank_icon

        # Check achievements
        new_achievements = check_achievements(player)
        result["new_achievements"] = [
            {
                "id": a,
                "name": ACHIEVEMENT_DEFS[a]["name"],
                "description": ACHIEVEMENT_DEFS[a]["description"],
                "icon": ACHIEVEMENT_DEFS[a]["icon"],
            }
            for a in new_achievements
        ]

        result["points_earned"] = points
        result["streak"] = player["streak"]["current"]
        result["total_score"] = player["score"]
        result["rank"] = player["rank"]
        result["rank_icon"] = player["rank_icon"]

        # Build review data
        review = {
            "word": word_id,
            "definition": word_entry.get("definition", "") if word_entry else "",
            "category": word_entry.get("category", "") if word_entry else "",
            "difficulty": word_entry.get("difficulty", 1) if word_entry else 1,
            "example": word_entry.get("example", "") if word_entry else "",
            "part_of_speech": word_entry.get("part_of_speech", "") if word_entry else "",
            "synonyms": word_entry.get("synonyms", []) if word_entry else [],
        }
        result["review"] = review

    else:
        # Wrong answer
        player["stats"]["total_incorrect"] += 1
        remaining = MAX_ATTEMPTS - attempt

        if remaining <= 0:
            # All attempts exhausted
            apply_fail_penalty(player)
            update_streak(player, False)

            # Mark as failed but continue
            if word_id.lower() not in [w.lower() for w in player.get("seen_words", [])]:
                player.setdefault("seen_words", []).append(word_id.lower())

            if mode == "campaign":
                level_key = str(player["campaign"]["current_level"])
                player["campaign"]["levels"][level_key]["perfect"] = False

            word_entry = _find_word_entry(word_id)
            result["failed"] = True
            result["reveal"] = {
                "word": word_id,
                "definition": word_entry.get("definition", "") if word_entry else "",
                "example": word_entry.get("example", "") if word_entry else "",
            }
        else:
            # Generate hint for next attempt
            word_entry = _find_word_entry(word_id)
            definition = word_entry.get("definition", "") if word_entry else ""
            hints = get_hint(word_id, remaining, definition)
            result["hints"] = hints

        result["streak"] = player["streak"]["current"]
        result["total_score"] = player["score"]

    save_player(player)
    return jsonify(result)


@app.route("/api/vocabulary/skip", methods=["POST"])
def api_skip_word():
    """Skip the current word at a score cost."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "A JSON object is required"}), 400

    word_id = data.get("word_id")
    mode = data.get("mode", "campaign")
    if not isinstance(word_id, str) or not word_id.strip():
        return jsonify({"error": "A valid word_id is required"}), 400
    if mode not in VALID_MODES:
        return jsonify({"error": "Invalid game mode"}), 400
    if not _word_exists(word_id):
        return jsonify({"error": "Unknown word"}), 404

    player = load_player()
    if mode == "daily":
        daily_word = vocab_db.get_daily_word()
        if not daily_word or daily_word["word"].lower() != word_id.lower():
            return jsonify({"error": "Word is not today's challenge"}), 400
        if not is_daily_challenge_available(player):
            return jsonify({"error": "Today's challenge is already complete"}), 409
    cost = calculate_skip_cost(player["score"])
    player["score"] = max(0, player["score"] - cost)
    player["stats"]["total_score"] = player["score"]
    player["stats"]["total_skipped"] = player["stats"].get("total_skipped", 0) + 1

    # Reset streak on skip
    update_streak(player, False)

    # Mark word as seen
    if word_id.lower() not in [w.lower() for w in player.get("seen_words", [])]:
        player.setdefault("seen_words", []).append(word_id.lower())

    if mode == "campaign":
        level_key = str(player["campaign"]["current_level"])
        player["campaign"]["levels"][level_key]["perfect"] = False

    save_player(player)
    return jsonify({
        "skipped": True,
        "cost": cost,
        "total_score": player["score"],
        "streak": player["streak"]["current"],
    })


@app.route("/api/vocabulary/hint", methods=["POST"])
def api_get_hint():
    """Get hints for the current word."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "A JSON object is required"}), 400

    word_id = data.get("word_id")
    attempts_remaining = data.get("attempts_remaining", MAX_ATTEMPTS)
    if not isinstance(word_id, str) or not word_id.strip():
        return jsonify({"error": "A valid word_id is required"}), 400
    if not isinstance(attempts_remaining, int) or isinstance(attempts_remaining, bool) or not 1 <= attempts_remaining <= MAX_ATTEMPTS:
        return jsonify({"error": f"attempts_remaining must be between 1 and {MAX_ATTEMPTS}"}), 400

    word_entry = _find_word_entry(word_id)
    if word_entry.get("word", "").lower() != word_id.lower():
        return jsonify({"error": "Unknown word"}), 404
    definition = word_entry.get("definition", "")
    hints = get_hint(word_id, attempts_remaining, definition)
    return jsonify(hints)


# ---------------------------------------------------------------------------
# Journal API
# ---------------------------------------------------------------------------

@app.route("/api/journal", methods=["GET"])
def api_get_journal():
    """Get the player's vocabulary journal."""
    player = load_player()
    journal = player.get("journal", [])

    # Optional filters
    category = request.args.get("category")
    search = request.args.get("search", "").lower()
    sort_by = request.args.get("sort", "date")  # date, alpha, difficulty

    if category:
        journal = [e for e in journal if e.get("category", "").lower() == category.lower()]
    if search:
        journal = [
            e for e in journal
            if search in e.get("word", "").lower() or search in e.get("definition", "").lower()
        ]

    if sort_by == "alpha":
        journal.sort(key=lambda x: x.get("word", "").lower())
    elif sort_by == "difficulty":
        journal.sort(key=lambda x: x.get("difficulty", 1), reverse=True)
    else:
        journal.sort(key=lambda x: x.get("date_learned", ""), reverse=True)

    return jsonify({
        "journal": journal,
        "total": len(player.get("journal", [])),
    })


# ---------------------------------------------------------------------------
# Achievements API
# ---------------------------------------------------------------------------

@app.route("/api/achievements", methods=["GET"])
def api_get_achievements():
    """Get all achievements with unlock status."""
    player = load_player()
    achievements = get_achievement_list(player)
    total = len(achievements)
    unlocked = sum(1 for a in achievements if a["unlocked"])
    return jsonify({
        "achievements": achievements,
        "total": total,
        "unlocked": unlocked,
        "percent": int((unlocked / total) * 100) if total > 0 else 0,
    })


# ---------------------------------------------------------------------------
# Statistics API
# ---------------------------------------------------------------------------

@app.route("/api/stats", methods=["GET"])
def api_get_stats():
    """Get player statistics dashboard data."""
    player = load_player()
    stats = player.get("stats", {})
    campaign = player.get("campaign", {})
    infinite = player.get("infinite_mode", {})

    # Campaign progress
    levels_completed = sum(
        1 for l in campaign.get("levels", {}).values() if l.get("completed")
    )

    rank_name, rank_icon = calculate_rank(player)
    next_rank = get_next_rank(player)

    return jsonify({
        "total_words_learned": len(player.get("journal", [])),
        "total_correct": stats.get("total_correct", 0),
        "total_incorrect": stats.get("total_incorrect", 0),
        "total_skipped": stats.get("total_skipped", 0),
        "highest_streak": stats.get("highest_streak", 0),
        "current_streak": player.get("streak", {}).get("current", 0),
        "rank": rank_name,
        "rank_icon": rank_icon,
        "next_rank": next_rank,
        "total_score": player.get("score", 0),
        "total_sessions": player.get("profile", {}).get("sessions", 0),
        "campaign_levels_completed": levels_completed,
        "campaign_complete": campaign.get("completed", False),
        "infinite_words": infinite.get("words_done", 0),
        "infinite_score": infinite.get("score", 0),
        "daily_challenges_completed": stats.get("daily_challenges_completed", 0),
        "no_hint_correct": stats.get("no_hint_correct", 0),
        "vocab_db_size": vocab_db.word_count(),
    })


# ---------------------------------------------------------------------------
# Daily Challenge API
# ---------------------------------------------------------------------------

@app.route("/api/daily-challenge", methods=["GET"])
def api_daily_challenge():
    """Get today's daily challenge word."""
    player = load_player()
    available = is_daily_challenge_available(player)

    word_entry = vocab_db.get_daily_word()
    if not word_entry:
        return jsonify({"error": "No daily challenge available"}), 404

    return jsonify({
        "available": available,
        "word_data": {
            "definition": word_entry["definition"],
            "category": word_entry.get("category", "General"),
            "difficulty": word_entry.get("difficulty", 1),
            "example": word_entry.get("example", ""),
            "word_length": len(word_entry["word"]),
            "word_id": word_entry["word"],
        } if available else None,
        "streak": player.get("daily_challenge", {}).get("streak", 0),
    })


# ---------------------------------------------------------------------------
# High Scores API
# ---------------------------------------------------------------------------

@app.route("/api/highscores", methods=["GET"])
def api_highscores():
    """Get high scores list."""
    player = load_player()
    return jsonify({
        "high_scores": player.get("high_scores", []),
        "current_score": player.get("score", 0),
    })


# ---------------------------------------------------------------------------
# Word Enrichment API
# ---------------------------------------------------------------------------

@app.route("/api/word/enrich", methods=["POST"])
def api_enrich_word():
    """Fetch enriched data for a word from the Dictionary API."""
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify({"error": "A JSON object is required"}), 400

    word = data.get("word", "")
    if not isinstance(word, str):
        return jsonify({"error": "Word must be text"}), 400
    word = word.strip()
    if not word:
        return jsonify({"error": "No word provided"}), 400

    enriched = enrich_word_data(word)
    if enriched:
        return jsonify(enriched)
    return jsonify({"error": "Could not fetch word data"}), 404


# ---------------------------------------------------------------------------
# Level Config API
# ---------------------------------------------------------------------------

@app.route("/api/levels", methods=["GET"])
def api_get_levels():
    """Get level configurations."""
    player = load_player()
    levels = []
    for num, config in LEVELS.items():
        level_data = player["campaign"]["levels"].get(str(num), {})
        levels.append({
            "number": num,
            "name": config["name"],
            "theme": config["theme"],
            "categories": config["categories"],
            "words_required": config["words_required"],
            "description": config["description"],
            "completed": level_data.get("completed", False),
            "words_done": level_data.get("words_done", 0),
            "score": level_data.get("score", 0),
        })
    return jsonify({"levels": levels, "themes": THEMES})


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _find_word_entry(word_id):
    """Find a word entry in the vocabulary database."""
    for w in vocab_db.all_words:
        if w["word"].lower() == word_id.lower():
            return w
    return {"word": word_id, "definition": "", "category": "General", "difficulty": 1, "example": ""}


def _word_exists(word_id):
    """Return whether a word exists in the bundled or imported vocabulary."""
    return any(w.get("word", "").lower() == word_id.lower() for w in vocab_db.all_words)


# ---------------------------------------------------------------------------
# Run
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    logger.info("🎮 Spelling Master starting on http://localhost:5000")
    app.run(debug=True, host="0.0.0.0", port=5000)
