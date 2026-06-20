from __future__ import annotations

from typing import Any, Dict, Iterable, List

from embeddings.embedding_model import SentenceTransformerEmbeddingModel


class Vectorizer:
    def __init__(self, embedding_model: SentenceTransformerEmbeddingModel | None = None) -> None:
        self.embedding_model = embedding_model or SentenceTransformerEmbeddingModel()

    def vectorize_chunks(self, chunks: Iterable[Dict[str, Any]]) -> List[Dict[str, Any]]:
        chunk_items = list(chunks)
        texts = [chunk["text"] for chunk in chunk_items]
        vectors = self.embedding_model.embed_batch(texts)
        return [
            {
                "text": chunk["text"],
                "embedding": vector,
                "metadata": chunk.get("metadata", {}),
            }
            for chunk, vector in zip(chunk_items, vectors)
        ]

