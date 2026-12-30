import re
from collections import Counter
from typing import TypedDict


class analyze_result(TypedDict):
    character_count: int
    word_count: int
    sentence_count: int
    average_word_length: float | int
    keywords: list[tuple[str, int]]


STOP = {"the", "is", "a", "i", "to", "in", "it"}


def normalize_text(text) -> str:
    return re.sub(r"\s+", " ", text).strip()


def count_characters(text) -> int:
    return len(text)


def count_words(text) -> int:
    return len(text.split())


def words(text) -> list[str]:
    return re.findall(r"[a-zA-Z]+", text)


def avg_word_length(text) -> float | int:
    all_words = words(text)
    if not all_words:
        return 0.0
    return sum(len(w) for w in all_words) / len(all_words)


def keywords(text: str, max_results: int = 5) -> list[tuple[str, int]]:
    all_words = [w for w in words(text) if w not in STOP]
    return Counter(all_words).most_common(max_results)


# + is the "one or more" quantifier in regex. It makes the character class greedily consume all consecutive sentence-ending characters as a single match.
# [...] is a character class — it matches one character from the set inside. So [.!?] means "match a ., a !, or a ?".
def count_sentences(text: str) -> int:
    return len(re.findall(r"[.!?]+", text))


def analyze_document(text: str, max_results: int = 5) -> analyze_result:
    character_count = count_characters(text)
    word_count = count_words(text)
    sentence_count = count_sentences(text)
    average_word_length = avg_word_length(text)
    all_keywords = keywords(text, max_results)

    return {
        "character_count": character_count,
        "word_count": word_count,
        "sentence_count": sentence_count,
        "average_word_length": average_word_length,
        "keywords": all_keywords,
    }
