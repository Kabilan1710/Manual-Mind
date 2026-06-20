from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any

import numpy as np

from app.domains.vectorstore.schemas import VectorSearchResult
from app.infrastructure.config import Settings, settings
from app.infrastructure.logging import get_logger
from app.shared.exceptions import VectorStoreError
from app.shared.utils.timing import measure_time


logger = get_logger("vectorstore.faiss")


class FAISSVectorStoreProvider:
    """FAISS adapter behind the vector provider contract."""

    def __init__(self, config: Settings = settings) -> None:
        self.config = config
        self.index_dir = config.vector_storage_dir
        self.index_name = config.vector_index_name
        self.dimension = config.embedding_dimension
        self.index_path = self.index_dir / f"{self.index_name}.index"
        self.metadata_path = self.index_dir / f"{self.index_name}.metadata.json"
        self.index = None
        self.documents: list[dict[str, Any]] = []
        self._load()

    async def add_vectors(
        self,
        vectors: list[list[float]],
        texts: list[str],
        metadatas: list[dict[str, Any]],
    ) -> list[int]:
        return await asyncio.to_thread(self._add_vectors_sync, vectors, texts, metadatas)

    async def search(self, query_vector: list[float], top_k: int) -> list[VectorSearchResult]:
        top_k = min(top_k, self.config.max_vector_results)
        return await asyncio.wait_for(
            asyncio.to_thread(self._search_sync, query_vector, top_k),
            timeout=self.config.vector_search_timeout_seconds,
        )

    async def health_check(self) -> bool:
        self.index_dir.mkdir(parents=True, exist_ok=True)
        return True

    def _import_faiss(self):
        import faiss  # type: ignore

        return faiss

    def _new_index(self, dimension: int):
        return self._import_faiss().IndexFlatL2(dimension)

    def _matrix(self, vectors: list[list[float]]) -> np.ndarray:
        matrix = np.asarray(vectors, dtype="float32")
        if matrix.ndim == 1:
            matrix = matrix.reshape(1, -1)
        if matrix.ndim != 2:
            raise VectorStoreError("Vectors must be a 2D array.")
        return matrix

    def _add_vectors_sync(
        self,
        vectors: list[list[float]],
        texts: list[str],
        metadatas: list[dict[str, Any]],
    ) -> list[int]:
        with measure_time() as timer:
            matrix = self._matrix(vectors)
            if len(texts) != len(matrix) or len(metadatas) != len(matrix):
                raise VectorStoreError("Vectors, texts, and metadata length mismatch.")
            if self.index is None:
                self.dimension = matrix.shape[1]
                self.index = self._new_index(self.dimension)
            if matrix.shape[1] != self.dimension:
                raise VectorStoreError("Vector dimension mismatch.")

            start_id = len(self.documents)
            self.index.add(matrix)
            ids = []
            for offset, (text, metadata) in enumerate(zip(texts, metadatas)):
                document_id = start_id + offset
                ids.append(document_id)
                self.documents.append({"id": document_id, "text": text, "metadata": metadata})
            self._save()
        logger.info("vector_indexed", count=len(ids), duration_ms=timer.duration_ms)
        return ids

    def _search_sync(self, query_vector: list[float], top_k: int) -> list[VectorSearchResult]:
        with measure_time() as timer:
            if self.index is None or self.index.ntotal == 0:
                logger.warning("vector_search_empty_index")
                return []
            query = np.asarray(query_vector, dtype="float32").reshape(1, -1)
            if query.shape[1] != self.dimension:
                raise VectorStoreError("Query vector dimension mismatch.")
            distances, indices = self.index.search(query, min(top_k, self.index.ntotal))
            results = []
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
        logger.info(
            "vector_search_completed",
            top_k=top_k,
            result_count=len(results),
            duration_ms=timer.duration_ms,
            scores=[round(result.score, 4) for result in results],
        )
        return results

    def _save(self) -> None:
        self.index_dir.mkdir(parents=True, exist_ok=True)
        if self.index is not None:
            self._import_faiss().write_index(self.index, str(self.index_path))
        payload = {
            "dimension": self.dimension,
            "index_name": self.index_name,
            "documents": self.documents,
        }
        self.metadata_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def _load(self) -> None:
        self.index_dir.mkdir(parents=True, exist_ok=True)
        if self.index_path.exists():
            self.index = self._import_faiss().read_index(str(self.index_path))
            self.dimension = int(self.index.d)
        if self.metadata_path.exists():
            payload = json.loads(self.metadata_path.read_text(encoding="utf-8"))
            self.documents = list(payload.get("documents", []))
            self.dimension = int(payload.get("dimension", self.dimension))

