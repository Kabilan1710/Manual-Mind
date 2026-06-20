from __future__ import annotations

from app.domains.chat.grounding.citation_mapper import CitationMapper
from app.domains.vectorstore.schemas import VectorSearchResult


class GroundingEngine:
    def __init__(self, citation_mapper: CitationMapper | None = None) -> None:
        self.citation_mapper = citation_mapper or CitationMapper()

    def assemble(self, chunks: list[VectorSearchResult], max_chunks: int = 6) -> tuple[str, list[dict]]:
        selected = chunks[:max_chunks]
        blocks = []
        citations = self.citation_mapper.map(selected)
        for citation, chunk in zip(citations, selected):
            blocks.append(
                f"[{citation['citation_id']}] section={citation['section_name']} page={citation['page_number']}\n{chunk.text}"
            )
        return ("\n\n".join(blocks) or "No grounded manual context is available."), citations

