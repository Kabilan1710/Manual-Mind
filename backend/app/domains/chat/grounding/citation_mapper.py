from __future__ import annotations

from app.domains.vectorstore.schemas import VectorSearchResult


class CitationMapper:
    def map(self, chunks: list[VectorSearchResult]) -> list[dict]:
        citations = []
        for index, chunk in enumerate(chunks, start=1):
            citations.append(
                {
                    "citation_id": f"C{index}",
                    "section_name": chunk.metadata.get("section_name") or chunk.metadata.get("section_type"),
                    "page_number": chunk.metadata.get("page_number"),
                    "chunk_id": chunk.metadata.get("chunk_id"),
                    "content_type": chunk.metadata.get("content_type"),
                    "excerpt": chunk.text[:220],
                }
            )
        return citations

