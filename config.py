"""
Spelling Master — Configuration
All game constants, level definitions, scoring rules, and API URLs.
"""

import os

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SOURCE_DATA_DIR = os.path.join(BASE_DIR, "data")
BUNDLED_VOCAB_DB_PATH = os.path.join(SOURCE_DATA_DIR, "vocabulary_db.json")

# Vercel's deployed filesystem is read-only except for /tmp. Keep the bundled
# vocabulary in the deployment and place runtime-generated files in /tmp.
if os.environ.get("VERCEL"):
    DATA_DIR = os.path.join("/tmp", "spelling-master")
else:
    DATA_DIR = SOURCE_DATA_DIR

VOCAB_DB_PATH = os.path.join(DATA_DIR, "vocabulary_db.json")
PLAYER_DATA_PATH = os.path.join(DATA_DIR, "player_data.json")
DAILY_CHALLENGE_PATH = os.path.join(DATA_DIR, "daily_challenge.json")

# ---------------------------------------------------------------------------
# External APIs
# ---------------------------------------------------------------------------
DICTIONARY_API_URL = "https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
RANDOM_WORD_API_URL = "https://random-word-api.herokuapp.com/word"

# ---------------------------------------------------------------------------
# Scoring
# ---------------------------------------------------------------------------
POINTS_BY_ATTEMPT = {
    1: 100,   # First attempt
    2: 90,    # Second attempt
    3: 80,    # Third attempt
    4: 70,    # Fourth attempt
    5: 60,    # Fifth attempt
}

LEVEL_COMPLETE_BONUS = 500
STREAK_5_BONUS = 100
STREAK_10_BONUS = 300
DAILY_CHALLENGE_MULTIPLIER = 2

# Maximum attempts per word
MAX_ATTEMPTS = 5

# Skip cost
SKIP_COST_PERCENT = 0.25
SKIP_COST_MIN = 50
SKIP_COST_MAX = 200

# Penalty for exhausting all attempts
FAIL_PENALTY = 25

# ---------------------------------------------------------------------------
# Level Definitions
# ---------------------------------------------------------------------------
LEVELS = {
    1: {
        "name": "Level 1 — Daily Foundations",
        "theme": "neon-blue",
        "categories": ["Daily Life", "Food", "Animals", "Nature"],
        "words_required": 10,
        "description": "Master the vocabulary of everyday life, from the food on your table to the animals in your backyard.",
    },
    2: {
        "name": "Level 2 — World of Knowledge",
        "theme": "neon-purple",
        "categories": ["Education", "Geography", "Sports"],
        "words_required": 10,
        "description": "Explore the vocabulary of classrooms, continents, and competitions.",
    },
    3: {
        "name": "Level 3 — Science & Innovation",
        "theme": "matrix-green",
        "categories": ["Science", "Technology", "Environment"],
        "words_required": 10,
        "description": "Decode the language of discovery, from circuits to ecosystems.",
    },
    4: {
        "name": "Level 4 — Leaders & Communicators",
        "theme": "light-scholar",
        "categories": ["Leadership", "Communication", "Business"],
        "words_required": 15,
        "description": "Command the vocabulary of boardrooms, speeches, and strategic thinking.",
    },
    5: {
        "name": "Level 5 — The Grand Challenge",
        "theme": "cyber-fusion",
        "categories": ["History", "Science", "Leadership", "Business", "Communication"],
        "words_required": 15,
        "description": "Face the most demanding vocabulary from every discipline. Only true scholars prevail.",
    },
}

TOTAL_CAMPAIGN_WORDS = sum(l["words_required"] for l in LEVELS.values())  # 60

# ---------------------------------------------------------------------------
# Categories (all 14)
# ---------------------------------------------------------------------------
ALL_CATEGORIES = [
    "Daily Life", "Food", "Animals", "Nature",
    "Education", "Geography", "Sports",
    "Science", "Technology", "Environment",
    "Leadership", "Communication", "Business",
    "History",
]

# ---------------------------------------------------------------------------
# Themes (for Infinite Mode rotation)
# ---------------------------------------------------------------------------
THEMES = ["neon-blue", "neon-purple", "matrix-green", "light-scholar", "cyber-fusion"]

# ---------------------------------------------------------------------------
# Ranks (ordered)
# ---------------------------------------------------------------------------
RANKS = [
    {
        "name": "Beginner",
        "icon": "🌱",
        "min_words": 0,
        "min_score": 0,
        "min_level": 0,
        "min_achievements": 0,
    },
    {
        "name": "Student",
        "icon": "📖",
        "min_words": 10,
        "min_score": 500,
        "min_level": 1,
        "min_achievements": 1,
    },
    {
        "name": "Scholar",
        "icon": "🎓",
        "min_words": 25,
        "min_score": 2000,
        "min_level": 2,
        "min_achievements": 3,
    },
    {
        "name": "Expert",
        "icon": "⚡",
        "min_words": 50,
        "min_score": 5000,
        "min_level": 4,
        "min_achievements": 5,
    },
    {
        "name": "Master",
        "icon": "👑",
        "min_words": 50,
        "min_score": 8000,
        "min_level": 5,
        "min_achievements": 7,
    },
    {
        "name": "Grandmaster",
        "icon": "🏆",
        "min_words": 150,
        "min_score": 15000,
        "min_level": 5,
        "min_achievements": 8,
    },
    {
        "name": "Legendary Scholar",
        "icon": "🌟",
        "min_words": 300,
        "min_score": 30000,
        "min_level": 5,
        "min_achievements": 10,
    },
]

# ---------------------------------------------------------------------------
# Word Validation
# ---------------------------------------------------------------------------
WORD_MIN_LENGTH = 3
WORD_MAX_LENGTH = 20

# Words that should never enter the game (sample blocklist)
BLOCKED_WORDS = {
    "damn", "hell", "crap", "ass", "piss", "dick", "bastard",
    "slut", "bitch", "fuck", "shit", "cock", "cum", "porn",
    "sexy", "nude", "drug", "weed", "meth", "heroin",
}
