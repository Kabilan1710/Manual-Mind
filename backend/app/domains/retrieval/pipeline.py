from __future__ import annotations

from dataclasses import dataclass

from app.domains.retrieval.hybrid_retriever import HybridRetriever
from app.domains.vectorstore.schemas import VectorSearchResult
from app.infrastructure.config import Settings, settings
from app.infrastructure.logging import get_logger
from app.infrastructure.providers.protocols import EmbeddingProvider, VectorProvider
from app.shared.exceptions import RetrievalError
from app.shared.utils.timing import measure_time


logger = get_logger("retrieval.pipeline")


@dataclass(frozen=True)
class RetrievalResult:
    query: str
    query_embedding: list[float]
    chunks: list[VectorSearchResult]


class RetrievalPipeline:
    """Embeds queries and retrieves candidate chunks from the configured vector store."""

    def __init__(
        self,
        embedding_provider: EmbeddingProvider,
        vector_provider: VectorProvider,
        config: Settings = settings,
        hybrid_retriever: HybridRetriever | None = None,
    ) -> None:
        self.embedding_provider = embedding_provider
        self.vector_provider = vector_provider
        self.config = config
        self.hybrid_retriever = hybrid_retriever or HybridRetriever(vector_provider)

    async def retrieve(
        self,
        query: str,
        top_k: int,
        metadata_filters: dict[str, str] | None = None,
    ) -> RetrievalResult:
        top_k = min(max(1, top_k), self.config.max_vector_results)
        try:
            with measure_time() as embedding_timer:
                embedding = await self.embedding_provider.embed_text(query)
            with measure_time() as retrieval_timer:
                chunks = await self.hybrid_retriever.retrieve(
                    query=query,
                    query_embedding=embedding,
                    top_k=top_k,
                    metadata_filters=metadata_filters,
                )
        except Exception as exc:
            raise RetrievalError("Retrieval pipeline failed.", {"top_k": top_k}) from exc

        logger.info(
            "retrieval_completed",
            top_k=top_k,
            chunk_count=len(chunks),
            embedding_duration_ms=embedding_timer.duration_ms,
            retrieval_duration_ms=retrieval_timer.duration_ms,
            scores=[round(chunk.score, 4) for chunk in chunks],
            retrieval_scores=[chunk.metadata.get("retrieval_score") for chunk in chunks],
            content_types=[chunk.metadata.get("content_type") for chunk in chunks],
        )
        return RetrievalResult(query=query, query_embedding=embedding, chunks=chunks)
