from __future__ import annotations

from app.domains.vectorstore.schemas import VectorSearchResult


class RetrievalFilters:
    """Metadata and threshold filters for enterprise retrieval precision."""

    def apply(
        self,
        results: list[VectorSearchResult],
        metadata_filters: dict[str, str] | None = None,
        min_score: float | None = None,
    ) -> list[VectorSearchResult]:
        filtered = results
        if metadata_filters:
            filtered = [
                result
                for result in filtered
                if all(str(result.metadata.get(key, "")).lower() == value.lower() for key, value in metadata_filters.items())
            ]
        if min_score is not None:
            filtered = [result for result in filtered if result.metadata.get("retrieval_score", 0) >= min_score]
        return filtered

