from __future__ import annotations

from dataclasses import replace

from app.domains.retrieval.retrieval_scorer import RetrievalScorer
from app.domains.vectorstore.schemas import VectorSearchResult


class Reranker:
    """Rerank results with section-aware technical relevance boosts."""

    intent_preferences = {
        "error": {"error_code", "troubleshooting", "troubleshooting_table"},
        "fault": {"error_code", "troubleshooting", "troubleshooting_table"},
        "maintain": {"maintenance", "warning"},
        "install": {"setup", "instruction", "warning"},
        "setup": {"setup", "instruction"},
        "spec": {"specification", "table"},
    }

    def __init__(self, scorer: RetrievalScorer | None = None) -> None:
        self.scorer = scorer or RetrievalScorer()

    def rerank(self, query: str, results: list[VectorSearchResult]) -> list[VectorSearchResult]:
        reranked = []
        lowered = query.lower()
        preferred = set()
        for token, content_types in self.intent_preferences.items():
            if token in lowered:
                preferred.update(content_types)
        for result in results:
            score = self.scorer.score(query, result)
            content_type = result.metadata.get("content_type") or result.metadata.get("section_type")
            if content_type in preferred:
                score += 0.15
            metadata = {**result.metadata, "retrieval_score": round(score, 4)}
            reranked.append(replace(result, metadata=metadata))
        return sorted(reranked, key=lambda item: item.metadata.get("retrieval_score", 0), reverse=True)

