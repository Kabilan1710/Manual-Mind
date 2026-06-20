from __future__ import annotations

from typing import Any, Protocol


class EmbeddingProvider(Protocol):
    async def embed_text(self, text: str) -> list[float]:
        """Generate one embedding."""

    async def embed_batch(self, texts: list[str]) -> list[list[float]]:
        """Generate embeddings in batch."""


class LLMProvider(Protocol):
    async def generate(self, prompt: str, system_prompt: str | None = None) -> str:
        """Generate a response for a prompt."""

    async def health_check(self) -> bool:
        """Return true when the LLM provider can serve requests."""


class VectorProvider(Protocol):
    async def add_vectors(
        self,
        vectors: list[list[float]],
        texts: list[str],
        metadatas: list[dict[str, Any]],
    ) -> list[int]:
        """Add vectors to the store."""

    async def search(self, query_vector: list[float], top_k: int) -> list[Any]:
        """Search by vector."""

    async def health_check(self) -> bool:
        """Return true when the provider can serve requests."""

