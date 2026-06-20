from app.domains.ingestion.chunking.semantic_chunker import SemanticChunker
from app.domains.ingestion.structure.section_detector import DocumentSection


def test_semantic_chunk_metadata_is_enriched():
    section = DocumentSection(
        section_id="s1",
        title="Troubleshooting",
        level=1,
        page_number=4,
        content="Problem: device will not start.\n\nSolution: hold reset for 5 seconds.",
        content_type="troubleshooting",
        metadata={"semantic_tags": ["troubleshooting"]},
    )
    chunks = SemanticChunker(max_chars=500).chunk_sections([section], {"device_type": "printer"})
    assert chunks
    assert chunks[0].metadata["section_name"] == "Troubleshooting"
    assert chunks[0].metadata["content_type"] == "troubleshooting"
    assert chunks[0].metadata["device_type"] == "printer"
    assert chunks[0].quality_score > 0

