from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.domains.ingestion.structure.section_detector import DocumentSection, SectionDetector


@dataclass(frozen=True)
class DocumentStructure:
    sections: list[DocumentSection]
    section_titles: list[str]
    content_types: dict[str, int]


class DocumentStructureAnalyzer:
    """Analyze manuals into section hierarchy and technical content categories."""

    def __init__(self, detector: SectionDetector | None = None) -> None:
        self.detector = detector or SectionDetector()

    def analyze(self, parsed_document: dict[str, Any]) -> DocumentStructure:
        sections = self.detector.detect(parsed_document.get("pages", []))
        counts: dict[str, int] = {}
        for section in sections:
            counts[section.content_type] = counts.get(section.content_type, 0) + 1
        return DocumentStructure(
            sections=sections,
            section_titles=[section.title for section in sections],
            content_types=counts,
        )

