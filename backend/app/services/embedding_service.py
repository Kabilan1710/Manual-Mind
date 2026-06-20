from __future__ import annotations

import asyncio
from typing import Iterable, List

from app.core.config import settings
from app.core.logger import get_logger

from embeddings.embedding_model import SentenceTransformerEmbeddingModel


logger = get_logger("embedding_service")


class EmbeddingService:
    def __init__(self, model_name: str | None = None) -> None:
        self.model = SentenceTransformerEmbeddingModel(
            model_name=model_name or settings.embedding_model_name,
        )

    async def embed_text(self, text: str) -> List[float]:
        logger.info("embedding_single_text")
        return await asyncio.to_thread(self.model.embed_text, text)

    async def embed_batch(self, texts: Iterable[str]) -> List[List[float]]:
        items = list(texts)
        logger.info("embedding_batch count=%s", len(items))
        return await asyncio.to_thread(self.model.embed_batch, items)


def get_embedding_service() -> EmbeddingService:
    return EmbeddingService()

