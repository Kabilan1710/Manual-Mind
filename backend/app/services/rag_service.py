from __future__ import annotations
from typing import Any, Dict
from app.infrastructure.logging import get_logger
from app.services.embedding_service import EmbeddingService
from app.services.llm_service import LLMService
from app.services.vector_service import FAISSVectorStore, VectorSearchResult
from rag.prompt_builder import PromptBuilder

logger = get_logger("rag_service")


class RAGService:
    def __init__(self, embedding_service=None, vector_store=None,
                 llm_service=None, prompt_builder=None) -> None:
        self.embedding_service = embedding_service or EmbeddingService()
        self.vector_store = vector_store or FAISSVectorStore()
        self.llm_service = llm_service or LLMService()
        self.prompt_builder = prompt_builder or PromptBuilder()

    async def answer(self, question: str, provider: str | None = None,
                     top_k: int = 5) -> Dict[str, Any]:
        query_embedding = await self.embedding_service.embed_text(question)
        chunks = self.vector_store.search(query_embedding, top_k=top_k)
        prompt = self.prompt_builder.build(question=question, chunks=chunks)
        response = await self.llm_service.generate(prompt=prompt, provider=provider)
        return {"response": response,
                "source_chunks": [{"text": c.text, "score": c.score, "metadata": c.metadata}
                                   for c in chunks]}


def get_rag_service() -> RAGService:
    return RAGService()
