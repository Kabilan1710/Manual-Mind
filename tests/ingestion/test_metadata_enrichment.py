from app.domains.ingestion.metadata.metadata_enrichment_service import MetadataEnrichmentService


def test_metadata_enrichment_extracts_error_codes_and_topics():
    parsed = {
        "metadata": {"title": "ACME Pump Manual"},
        "text": "Model PX-200. Warning: do not open. Error E-101 cause and solution. Clean filter monthly.",
    }
    metadata = MetadataEnrichmentService().enrich_document(parsed, ["Troubleshooting"], [])
    assert "E-101" in metadata["error_codes"]
    assert "clean" in metadata["maintenance_topics"]
    assert metadata["device_model"] == "PX-200"

