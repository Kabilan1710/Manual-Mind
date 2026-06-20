from app.domains.chat.grounding.citation_mapper import CitationMapper
from app.domains.vectorstore.schemas import VectorSearchResult


def test_citation_mapper_creates_traceable_entries():
    citations = CitationMapper().map(
        [VectorSearchResult("Reset using switch", 0.1, {"chunk_id": "c1", "section_name": "Troubleshooting", "page_number": 6})]
    )
    assert citations[0]["citation_id"] == "C1"
    assert citations[0]["chunk_id"] == "c1"

