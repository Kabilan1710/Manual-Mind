from __future__ import annotations

from typing import Any, List


class VectorRetriever:
    def __init__(self, embedding_model: Any, vector_store: Any) -> None:
        self.embedding_model = embedding_model
        self.vector_store = vector_store

    def retrieve(self, question: str, top_k: int = 5) -> List[Any]:
        query_vector = self.embedding_model.embed_text(question)
        return self.vector_store.search(query_vector=query_vector, top_k=top_k)

