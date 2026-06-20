from __future__ import annotations

import asyncio

from app.infrastructure.config import Settings, settings
from app.infrastructure.logging import get_logger
from app.shared.exceptions import AIProviderError
from app.shared.utils.retry import retry_async
from app.shared.utils.timing import measure_time

from embeddings.embedding_model import SentenceTransformerEmbeddingModel


logger = get_logger("providers.embeddings")


class SentenceTransformerEmbeddingProvider:
    def __init__(self, config: Settings = settings) -> None:
        self.config = config
        self.model = SentenceTransformerEmbeddingModel(config.embedding_model_name)

    async def embed_text(self, text: str) -> list[float]:
        embeddings = await self.embed_batch([text])
        return embeddings[0]

    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        async def operation() -> list[list[float]]:
            with measure_time() as timer:
                result = await asyncio.wait_for(
                    asyncio.to_thread(self.model.embed_batch, texts),
                    timeout=self.config.embedding_timeout_seconds,
                )
            logger.info("embedding_completed", item_count=len(texts), duration_ms=timer.duration_ms)
            return result

        try:
            return await retry_async(operation, attempts=self.config.embedding_max_retries + 1)
        except Exception as exc:
            raise AIProviderError("Embedding provider failed.", {"provider": "sentence_transformers"}) from exc

