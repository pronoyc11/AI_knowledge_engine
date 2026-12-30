from collections.abc import Callable

from app.services.analyzer import analyze_document


def get_analyzer() -> Callable:
    return analyze_document
