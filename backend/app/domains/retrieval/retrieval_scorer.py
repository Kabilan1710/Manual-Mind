from __future__ import annotations

from app.domains.vectorstore.schemas import VectorSearchResult


class RetrievalScorer:
    """Combine semantic distance, keyword overlap, and content priority."""

    def score(self, query: str, result: VectorSearchResult) -> float:
        query_terms = {term.lower() for term in query.split() if len(term) > 2}
        text_terms = {term.strip(".,:;()[]").lower() for term in result.text.split()}
        overlap = len(query_terms & text_terms) / max(1, len(query_terms))
        priority = float(result.metadata.get("content_priority", 50)) / 100
        semantic = 1 / (1 + max(result.score, 0))
        return round((semantic * 0.55) + (overlap * 0.25) + (priority * 0.20), 4)

