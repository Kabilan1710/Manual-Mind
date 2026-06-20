from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict, Iterable, List, Sequence

import numpy as np

from app.core.config import settings
from app.core.logger import get_logger


logger = get_logger("vector_service")


@dataclass(frozen=True)
class VectorSearchResult:
    text: str
    score: float
    metadata: Dict[str, Any]


class FAISSVectorStore:
    def __init__(
        self,
        index_dir: Path | None = None,
        index_name: str | None = None,
        dimension: int | None = None,
    ) -> None:
        self.index_dir = index_dir or settings.vector_storage_dir
        self.index_name = index_name or settings.vector_index_name
        self.dimension = dimension or settings.embedding_dimension
        self.index_path = self.index_dir / f"{self.index_name}.index"
        self.metadata_path = self.index_dir / f"{self.index_name}.metadata.json"
        self.index = None
        self.documents: List[Dict[str, Any]] = []
        self.load()

    def _import_faiss(self):
        import faiss  # type: ignore

        return faiss

    def _new_index(self, dimension: int):
        faiss = self._import_faiss()
        return faiss.IndexFlatL2(dimension)

    def _as_matrix(self, vectors: Sequence[Sequence[float]]) -> np.ndarray:
        matrix = np.asarray(vectors, dtype="float32")
        if matrix.ndim == 1:
            matrix = matrix.reshape(1, -1)
        if matrix.ndim != 2:
            raise ValueError("Vectors must be a 2D array-like structure.")
        return matrix

    def add_vectors(
        self,
        vectors: Sequence[Sequence[float]],
        texts: Iterable[str],
        metadatas: Iterable[Dict[str, Any]] | None = None,
        persist: bool = True,
    ) -> List[int]:
        matrix = self._as_matrix(vectors)
        if matrix.size == 0:
            return []

        vector_dimension = matrix.shape[1]
        if self.index is None:
            self.dimension = vector_dimension
            self.index = self._new_index(vector_dimension)
        elif vector_dimension != self.dimension:
            raise ValueError(
                f"Vector dimension mismatch. Expected {self.dimension}, received {vector_dimension}."
            )

        text_items = list(texts)
        metadata_items = list(metadatas or [{} for _ in text_items])
        if len(text_items) != len(matrix) or len(metadata_items) != len(matrix):
            raise ValueError("Vectors, texts, and metadata must have matching lengths.")

        start_id = len(self.documents)
        self.index.add(matrix)
        ids = []
        for offset, (text, metadata) in enumerate(zip(text_items, metadata_items)):
            doc_id = start_id + offset
            ids.append(doc_id)
            self.documents.append({"id": doc_id, "text": text, "metadata": metadata})

        logger.info("vectors_added count=%s index=%s", len(ids), self.index_name)
        if persist:
            self.save()
        return ids

    def search(self, query_vector: Sequence[float], top_k: int = 5) -> List[VectorSearchResult]:
        if self.index is None or self.index.ntotal == 0:
            return []

        faiss = self._import_faiss()
        query = np.asarray(query_vector, dtype="float32").reshape(1, -1)
        if query.shape[1] != self.dimension:
            raise ValueError(
                f"Query dimension mismatch. Expected {self.dimension}, received {query.shape[1]}."
            )

        limit = min(top_k, self.index.ntotal)
        distances, indices = self.index.search(query, limit)
        results: List[VectorSearchResult] = []
        for score, index_id in zip(distances[0], indices[0]):
            if index_id == -1:
                continue
            document = self.documents[int(index_id)]
            results.append(
                VectorSearchResult(
                    text=document["text"],
                    score=float(score),
                    metadata=document.get("metadata", {}),
                )
            )

        logger.info("vector_search top_k=%s returned=%s", top_k, len(results))
        return results

    def save(self) -> None:
        self.index_dir.mkdir(parents=True, exist_ok=True)
        if self.index is not None:
            faiss = self._import_faiss()
            faiss.write_index(self.index, str(self.index_path))

        payload = {
            "dimension": self.dimension,
            "index_name": self.index_name,
            "documents": self.documents,
        }
        self.metadata_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
        logger.info("faiss_index_saved path=%s", self.index_path)

    def load(self) -> None:
        self.index_dir.mkdir(parents=True, exist_ok=True)
        if self.index_path.exists():
            faiss = self._import_faiss()
            self.index = faiss.read_index(str(self.index_path))
            self.dimension = self.index.d

        if self.metadata_path.exists():
            payload = json.loads(self.metadata_path.read_text(encoding="utf-8"))
            self.dimension = int(payload.get("dimension", self.dimension))
            self.documents = list(payload.get("documents", []))


def get_vector_store() -> FAISSVectorStore:
    return FAISSVectorStore()
