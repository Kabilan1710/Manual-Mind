from __future__ import annotations

from dataclasses import dataclass
from typing import Any
from uuid import uuid4

from app.domains.ingestion.chunking.chunk_quality_evaluator import ChunkQualityEvaluator
from app.domains.ingestion.structure.section_detector import DocumentSection


@dataclass(frozen=True)
class SemanticChunk:
    text: str
    metadata: dict[str, Any]
    quality_score: float


class SemanticChunker:
    """Section-aware chunker that preserves instructional and troubleshooting continuity."""

    def __init__(
        self,
        max_chars: int = 1200,
        min_chars: int = 180,
        evaluator: ChunkQualityEvaluator | None = None,
    ) -> None:
        self.max_chars = max_chars
        self.min_chars = min_chars
        self.evaluator = evaluator or ChunkQualityEvaluator()

    def chunk_sections(
        self,
        sections: list[DocumentSection],
        base_metadata: dict[str, Any] | None = None,
    ) -> list[SemanticChunk]:
        chunks: list[SemanticChunk] = []
        for section in sections:
            parts = self._split_section(section.content)
            for index, part in enumerate(parts):
                metadata = {
                    **(base_metadata or {}),
                    **section.metadata,
                    "chunk_id": uuid4().hex,
                    "section_id": section.section_id,
                    "section_name": section.title,
                    "chapter": section.title if section.level == 1 else None,
                    "content_type": section.content_type,
                    "section_type": section.content_type,
                    "page_number": section.page_number,
                    "parent_section_id": section.parent_id,
                    "semantic_tags": section.metadata.get("semantic_tags", []),
                    "content_priority": self._priority(section.content_type),
                }
                text = f"{section.title}\n{part}".strip()
                chunks.append(SemanticChunk(text=text, metadata=metadata, quality_score=self.evaluator.score(text)))
        return chunks

    def _split_section(self, text: str) -> list[str]:
        paragraphs = [item.strip() for item in text.split("\n\n") if item.strip()]
        if not paragraphs:
            return []
        chunks: list[str] = []
        current = ""
        for paragraph in paragraphs:
            candidate = f"{current}\n\n{paragraph}".strip() if current else paragraph
            if len(candidate) <= self.max_chars or len(current) < self.min_chars:
                current = candidate
            else:
                chunks.append(current)
                current = paragraph
        if current:
            chunks.append(current)
        return chunks

    def _priority(self, content_type: str) -> int:
        return {
            "warning": 100,
            "error_code": 95,
            "troubleshooting": 90,
            "maintenance": 75,
            "setup": 70,
            "specification": 65,
        }.get(content_type, 50)

