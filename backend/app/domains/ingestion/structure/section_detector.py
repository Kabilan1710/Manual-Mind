from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from app.domains.ingestion.structure.content_classifier import ContentClassifier
from app.domains.ingestion.structure.heading_parser import HeadingParser


@dataclass
class DocumentSection:
    section_id: str
    title: str
    level: int
    page_number: int | None
    content: str
    content_type: str
    parent_id: str | None = None
    children: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


class SectionDetector:
    """Build hierarchy-preserving sections from page-wise extracted content."""

    def __init__(
        self,
        heading_parser: HeadingParser | None = None,
        classifier: ContentClassifier | None = None,
    ) -> None:
        self.heading_parser = heading_parser or HeadingParser()
        self.classifier = classifier or ContentClassifier()

    def detect(self, pages: list[dict[str, Any]]) -> list[DocumentSection]:
        sections: list[DocumentSection] = []
        current_title = "Document Overview"
        current_level = 1
        current_page: int | None = pages[0].get("page_number") if pages else None
        buffer: list[str] = []
        stack: list[DocumentSection] = []

        def flush() -> None:
            if not buffer and sections:
                return
            section_id = f"section-{len(sections) + 1}"
            content = "\n".join(buffer).strip()
            parent = self._nearest_parent(stack, current_level)
            section = DocumentSection(
                section_id=section_id,
                title=current_title,
                level=current_level,
                page_number=current_page,
                content=content,
                content_type=self.classifier.classify(content, current_title),
                parent_id=parent.section_id if parent else None,
                metadata={"semantic_tags": self.classifier.tags(f"{current_title}\n{content}")},
            )
            if parent:
                parent.children.append(section_id)
            sections.append(section)
            stack[:] = [item for item in stack if item.level < current_level]
            stack.append(section)
            buffer.clear()

        for page in pages:
            page_number = page.get("page_number")
            for line in (page.get("text") or "").splitlines():
                heading = self.heading_parser.parse_line(line, page_number)
                if heading:
                    flush()
                    current_title = heading.title
                    current_level = heading.level
                    current_page = heading.page_number
                else:
                    buffer.append(line)
        flush()
        return [section for section in sections if section.content or section.title]

    def _nearest_parent(self, stack: list[DocumentSection], level: int) -> DocumentSection | None:
        for section in reversed(stack):
            if section.level < level:
                return section
        return None

