"""
Spelling Master — Word Validator
Validates online words before they enter the game.
Rejects slang, offensive words, abbreviations, rare/technical words.
"""

import re
from config import WORD_MIN_LENGTH, WORD_MAX_LENGTH, BLOCKED_WORDS


# Additional patterns to reject
_REJECT_PATTERNS = [
    re.compile(r"^[A-Z]{2,}$"),          # All-caps abbreviations/acronyms
    re.compile(r"[0-9]"),                  # Contains numbers
    re.compile(r"[-_/\\]"),                # Contains hyphens or special chars
    re.compile(r"[^a-zA-Z]"),              # Non-alphabetic characters
    re.compile(r"^.{1,2}$"),               # Too short
]

# Suffixes that suggest overly technical or jargon words
_TECHNICAL_SUFFIXES = [
    "ectomy", "oscopy", "ization", "ological", "istically",
]


def validate_word(word, definition=None):
    """
    Validate a word for inclusion in the game.

    Returns:
        (is_valid: bool, reason: str)
    """
    if not word or not isinstance(word, str):
        return False, "Empty or invalid word"

    word_clean = word.strip().lower()

    # Length check
    if len(word_clean) < WORD_MIN_LENGTH:
        return False, f"Word too short (min {WORD_MIN_LENGTH} characters)"
    if len(word_clean) > WORD_MAX_LENGTH:
        return False, f"Word too long (max {WORD_MAX_LENGTH} characters)"

    # Non-alphabetic characters
    if not word_clean.isalpha():
        return False, "Word contains non-alphabetic characters"

    # All-caps check (acronyms)
    if word.isupper() and len(word) > 1:
        return False, "Word appears to be an acronym"

    # Blocked words (offensive/slang)
    if word_clean in BLOCKED_WORDS:
        return False, "Word is blocked (inappropriate content)"

    # Check for very technical suffixes (if definition not provided to verify)
    if not definition:
        for suffix in _TECHNICAL_SUFFIXES:
            if word_clean.endswith(suffix) and len(word_clean) > 12:
                return False, "Word appears to be highly technical"

    return True, "Valid"


def validate_word_with_definition(word, definition):
    """
    Extended validation that also checks the definition for appropriateness.
    """
    is_valid, reason = validate_word(word, definition)
    if not is_valid:
        return False, reason

    if not definition or len(definition.strip()) < 10:
        return False, "Definition too short or missing"

    # Check for medical/legal jargon indicators in definition
    jargon_indicators = [
        "surgical procedure", "pharmaceutical", "pathological",
        "jurisprudence", "cytoplasmic",
    ]
    def_lower = definition.lower()
    for indicator in jargon_indicators:
        if indicator in def_lower:
            return False, "Definition suggests overly technical content"

    return True, "Valid"


def categorize_word(word, definition=""):
    """
    Attempt to auto-categorize a word based on its definition.
    Returns a category string.
    """
    def_lower = (definition or "").lower()
    word_lower = word.lower()

    category_keywords = {
        "Science": ["scientific", "chemical", "biology", "physics", "atom", "cell",
                     "experiment", "hypothesis", "molecule", "organism", "energy"],
        "Technology": ["computer", "digital", "software", "hardware", "internet",
                       "algorithm", "data", "network", "cyber", "electronic"],
        "Nature": ["plant", "forest", "ocean", "mountain", "river", "weather",
                    "climate", "geological", "natural", "earth"],
        "Animals": ["animal", "species", "mammal", "bird", "fish", "insect",
                     "predator", "habitat", "wildlife"],
        "Food": ["food", "cook", "eat", "meal", "ingredient", "recipe",
                  "flavor", "nutrition", "dish", "cuisine"],
        "Education": ["school", "student", "learn", "teach", "study", "academic",
                       "university", "knowledge", "education"],
        "History": ["historical", "ancient", "century", "war", "empire", "dynasty",
                     "civilization", "revolution", "colonial"],
        "Geography": ["country", "continent", "region", "territory", "ocean",
                       "island", "latitude", "longitude", "population"],
        "Sports": ["sport", "game", "team", "player", "competition", "athletic",
                    "exercise", "fitness", "tournament"],
        "Environment": ["environment", "pollution", "climate", "conservation",
                         "sustainable", "renewable", "ecosystem", "emission"],
        "Leadership": ["leader", "manage", "authority", "govern", "decision",
                        "inspire", "strategy", "delegate", "motivate"],
        "Communication": ["speak", "write", "language", "communicate", "express",
                           "speech", "dialogue", "conversation", "rhetoric"],
        "Business": ["business", "company", "market", "trade", "profit", "invest",
                      "economic", "finance", "commercial", "corporate"],
        "Daily Life": ["daily", "home", "family", "routine", "common", "everyday",
                        "household", "personal"],
    }

    for category, keywords in category_keywords.items():
        for keyword in keywords:
            if keyword in def_lower or keyword in word_lower:
                return category

    return "General"


def estimate_difficulty(word):
    """
    Estimate a difficulty rating (1-5) based on word properties.
    """
    length = len(word)
    difficulty = 1

    if length >= 5:
        difficulty = 2
    if length >= 7:
        difficulty = 3
    if length >= 10:
        difficulty = 4
    if length >= 13:
        difficulty = 5

    # Bonus difficulty for uncommon letter patterns
    uncommon = set("qxzjk")
    if any(c in uncommon for c in word.lower()):
        difficulty = min(5, difficulty + 1)

    # Double letters add slight difficulty
    for i in range(len(word) - 1):
        if word[i] == word[i + 1]:
            difficulty = min(5, difficulty + 1)
            break

    return difficulty
