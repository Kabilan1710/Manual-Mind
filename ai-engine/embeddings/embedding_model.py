from __future__ import annotations

from typing import Iterable, List


class EmbeddingError(Exception):
    """Raised when embedding generation fails."""


class SentenceTransformerEmbeddingModel:
    def __init__(
        self,
        model_name: str = "sentence-transformers/all-MiniLM-L6-v2",
        normalize_embeddings: bool = True,
        batch_size: int = 32,
    ) -> None:
        self.model_name = model_name
        self.normalize_embeddings = normalize_embeddings
        self.batch_size = batch_size
        self._model = None

    @property
    def model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            self._model = SentenceTransformer(self.model_name)
        return self._model

    def embed_text(self, text: str) -> List[float]:
        return self.embed_batch([text])[0]

    def embed_batch(self, texts: Iterable[str]) -> List[List[float]]:
        items = [text if text is not None else "" for text in texts]
        if not items:
            return []
        try:
            embeddings = self.model.encode(
                items,
                batch_size=self.batch_size,
                show_progress_bar=False,
                normalize_embeddings=self.normalize_embeddings,
                convert_to_numpy=True,
            )
        except Exception as exc:  # pragma: no cover - depends on model runtime
            raise EmbeddingError(f"Failed to generate embeddings: {exc}") from exc
        return embeddings.astype("float32").tolist()

