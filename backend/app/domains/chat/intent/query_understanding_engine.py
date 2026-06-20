from __future__ import annotations

from dataclasses import dataclass

from app.domains.chat.intent.intent_classifier import IntentClassifier


@dataclass(frozen=True)
class QueryUnderstanding:
    normalized_query: str
    intent: str
    device_mentions: list[str]
    error_codes: list[str]


class QueryUnderstandingEngine:
    def __init__(self, intent_classifier: IntentClassifier | None = None) -> None:
        self.intent_classifier = intent_classifier or IntentClassifier()

    def understand(self, query: str) -> QueryUnderstanding:
        normalized = " ".join(query.strip().split())
        terms = [term.strip(".,:;()") for term in normalized.split()]
        device_mentions = [term for term in terms if term.isupper() and len(term) >= 3][:5]
        error_codes = [term for term in terms if any(char.isdigit() for char in term) and any(char.isalpha() for char in term)][:5]
        return QueryUnderstanding(
            normalized_query=normalized,
            intent=self.intent_classifier.classify(normalized),
            device_mentions=device_mentions,
            error_codes=error_codes,
        )

