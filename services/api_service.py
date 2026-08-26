"""
Spelling Master — External API Service
Integrates with Free Dictionary API and Random Word API.
Handles graceful fallback when offline.
"""

import requests
import logging
from config import DICTIONARY_API_URL, RANDOM_WORD_API_URL

logger = logging.getLogger(__name__)

# Timeout for API calls (seconds)
API_TIMEOUT = 5


def fetch_word_definition(word):
    """
    Fetch enriched word data from the Free Dictionary API.

    Returns dict with:
        - definition, example, part_of_speech, synonyms, phonetic
    Or None if the API call fails.
    """
    try:
        url = DICTIONARY_API_URL.format(word=word.strip().lower())
        response = requests.get(url, timeout=API_TIMEOUT)

        if response.status_code != 200:
            logger.warning(f"Dictionary API returned {response.status_code} for '{word}'")
            return None

        data = response.json()
        if not data or not isinstance(data, list):
            return None

        entry = data[0]
        result = {
            "word": entry.get("word", word),
            "phonetic": entry.get("phonetic", ""),
            "definitions": [],
            "synonyms": [],
            "part_of_speech": "",
            "example": "",
            "definition": "",
        }

        # Extract all meanings
        for meaning in entry.get("meanings", []):
            pos = meaning.get("partOfSpeech", "")
            if not result["part_of_speech"]:
                result["part_of_speech"] = pos

            for syn in meaning.get("synonyms", []):
                if syn not in result["synonyms"]:
                    result["synonyms"].append(syn)

            for defn in meaning.get("definitions", []):
                d = {
                    "definition": defn.get("definition", ""),
                    "example": defn.get("example", ""),
                    "part_of_speech": pos,
                }
                result["definitions"].append(d)

                # Use first definition and example as primary
                if not result["definition"] and d["definition"]:
                    result["definition"] = d["definition"]
                if not result["example"] and d["example"]:
                    result["example"] = d["example"]

        # Limit synonyms to 5
        result["synonyms"] = result["synonyms"][:5]

        return result

    except requests.exceptions.RequestException as e:
        logger.warning(f"Dictionary API request failed for '{word}': {e}")
        return None
    except (ValueError, KeyError, IndexError) as e:
        logger.warning(f"Dictionary API parse error for '{word}': {e}")
        return None


def fetch_random_word():
    """
    Fetch a random word from the Random Word API.
    Returns a single word string, or None if the call fails.
    """
    try:
        response = requests.get(RANDOM_WORD_API_URL, timeout=API_TIMEOUT)
        if response.status_code != 200:
            logger.warning(f"Random Word API returned {response.status_code}")
            return None

        data = response.json()
        if isinstance(data, list) and len(data) > 0:
            return data[0]
        return None

    except requests.exceptions.RequestException as e:
        logger.warning(f"Random Word API request failed: {e}")
        return None
    except (ValueError, KeyError) as e:
        logger.warning(f"Random Word API parse error: {e}")
        return None


def enrich_word_data(word):
    """
    Fetch full enriched data for a word.
    Combines dictionary API results with validation.

    Returns enriched dict or None.
    """
    api_data = fetch_word_definition(word)
    if not api_data:
        return None

    return {
        "word": api_data["word"],
        "definition": api_data["definition"],
        "example": api_data.get("example", ""),
        "part_of_speech": api_data.get("part_of_speech", ""),
        "synonyms": api_data.get("synonyms", []),
        "phonetic": api_data.get("phonetic", ""),
        "all_definitions": api_data.get("definitions", []),
    }


def fetch_and_validate_random_word():
    """
    Fetch a random word and validate it through the dictionary API.
    Returns a fully enriched word entry ready for the game, or None.
    """
    from services.word_validator import validate_word_with_definition, categorize_word, estimate_difficulty

    word = fetch_random_word()
    if not word:
        return None

    # Get definition from dictionary API
    enriched = enrich_word_data(word)
    if not enriched or not enriched.get("definition"):
        return None

    # Validate the word
    is_valid, reason = validate_word_with_definition(word, enriched["definition"])
    if not is_valid:
        logger.info(f"Random word '{word}' rejected: {reason}")
        return None

    # Build complete word entry
    return {
        "word": enriched["word"],
        "definition": enriched["definition"],
        "category": categorize_word(word, enriched["definition"]),
        "difficulty": estimate_difficulty(word),
        "example": enriched.get("example", f"The word '{word}' is used in academic contexts."),
        "part_of_speech": enriched.get("part_of_speech", ""),
        "synonyms": enriched.get("synonyms", []),
        "level": 0,  # 0 = not assigned to a campaign level (Infinite/bonus)
    }
