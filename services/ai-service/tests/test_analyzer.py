from app.services.analyzer import (
    analyze_document,
    count_sentences,
    count_words,
)


def test_count_words():
    assert count_words("Python is powerful") == 3


def test_count_words_with_empty_text():
    assert count_words("") == 0


def test_count_sentences():
    text = "Python is useful. Backend is interesting!"
    assert count_sentences(text) == 2


def test_count_sentences_with_empty_text():
    assert count_sentences("") == 0


def test_analyze_document_returns_expected_fields():
    result = analyze_document(
        "Python is useful for backend development."
    )

    assert "character_count" in result
    assert "word_count" in result
    assert "sentence_count" in result
    assert "average_word_length" in result
    assert "keywords" in result


def test_analyze_document_with_empty_text():
    result = analyze_document("")

    assert result["character_count"] == 0
    assert result["word_count"] == 0
    assert result["sentence_count"] == 0
    assert result["keywords"] == []


def test_analyzer_respects_max_results():
    result = analyze_document(
        "Python backend development. Python programming.",
        max_results=2,
    )

    assert len(result["keywords"]) <= 2