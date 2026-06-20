from __future__ import annotations

from app.domains.retrieval.reranker import Reranker
from app.domains.retrieval.retrieval_filters import RetrievalFilters
from app.domains.vectorstore.schemas import VectorSearchResult
from app.infrastructure.providers.protocols import VectorProvider


class HybridRetriever:
    """Hybrid semantic + keyword + metadata retrieval orchestration."""

    def __init__(
        self,
        vector_provider: VectorProvider,
        reranker: Reranker | None = None,
        filters: RetrievalFilters | None = None,
    ) -> None:
        self.vector_provider = vector_provider
        self.reranker = reranker or Reranker()
        self.filters = filters or RetrievalFilters()

    async def retrieve(
        self,
        query: str,
        query_embedding: list[float],
        top_k: int,
        metadata_filters: dict[str, str] | None = None,
        min_score: float = 0.15,
    ) -> list[VectorSearchResult]:
        candidates = await self.vector_provider.search(query_embedding, top_k * 3)
        keyword_boosted = self._keyword_expand(query, candidates)
        reranked = self.reranker.rerank(query, keyword_boosted)
        filtered = self.filters.apply(reranked, metadata_filters=metadata_filters, min_score=min_score)
        return filtered[:top_k]

    def _keyword_expand(self, query: str, candidates: list[VectorSearchResult]) -> list[VectorSearchResult]:
        terms = {term.lower() for term in query.split() if len(term) > 2}
        exact = [
            candidate for candidate in candidates
            if terms and any(term in candidate.text.lower() for term in terms)
        ]
        seen = set()
        merged = []
        for item in exact + candidates:
            key = (item.text, item.metadata.get("chunk_id"))
            if key not in seen:
                seen.add(key)
                merged.append(item)
        return merged

