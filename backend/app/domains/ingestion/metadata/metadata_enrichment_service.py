from __future__ import annotations

from typing import Any

from app.domains.ingestion.metadata.device_classifier import DeviceClassifier
from app.domains.ingestion.metadata.error_code_extractor import ErrorCodeExtractor
from app.domains.ingestion.metadata.topic_extractor import TopicExtractor
from app.domains.ingestion.tables.table_serializer import SerializedTable


class MetadataEnrichmentService:
    """Extract commercial retrieval metadata from manuals, sections, and tables."""

    def __init__(
        self,
        device_classifier: DeviceClassifier | None = None,
        error_extractor: ErrorCodeExtractor | None = None,
        topic_extractor: TopicExtractor | None = None,
    ) -> None:
        self.device_classifier = device_classifier or DeviceClassifier()
        self.error_extractor = error_extractor or ErrorCodeExtractor()
        self.topic_extractor = topic_extractor or TopicExtractor()

    def enrich_document(
        self,
        parsed_document: dict[str, Any],
        section_titles: list[str],
        tables: list[SerializedTable],
    ) -> dict[str, Any]:
        text = parsed_document.get("text", "")
        topics = self.topic_extractor.extract(text)
        specification_data = [table.metadata for table in tables if table.metadata.get("table_type") == "specification"]
        return {
            "device_brand": self.device_classifier.extract_brand(parsed_document.get("metadata", {}), text),
            "device_model": self.device_classifier.extract_model(text),
            "device_category": self.device_classifier.classify_category(text),
            "device_type": self.device_classifier.classify_category(text),
            "error_codes": self.error_extractor.extract(text),
            "section_titles": section_titles,
            "specification_data": specification_data,
            **topics,
        }

