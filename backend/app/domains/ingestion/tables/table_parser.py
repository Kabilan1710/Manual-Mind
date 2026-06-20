from __future__ import annotations

from pathlib import Path

from app.domains.ingestion.tables.table_serializer import SerializedTable, TableSerializer
from app.infrastructure.logging import get_logger


logger = get_logger("ingestion.tables")


class TableParser:
    """Extract PDF tables and serialize them into searchable technical text."""

    def __init__(self, serializer: TableSerializer | None = None) -> None:
        self.serializer = serializer or TableSerializer()

    def parse(self, file_path: str | Path) -> list[SerializedTable]:
        try:
            import pdfplumber
        except ImportError:
            logger.warning("table_parser_dependency_missing")
            return []

        tables: list[SerializedTable] = []
        try:
            with pdfplumber.open(str(file_path)) as pdf:
                for page_index, page in enumerate(pdf.pages, start=1):
                    for table in page.extract_tables() or []:
                        serialized = self.serializer.serialize(table, page_number=page_index)
                        if serialized.text:
                            tables.append(serialized)
        except Exception as exc:
            logger.warning("table_extraction_failed", error=str(exc), path=str(file_path))
        logger.info("tables_extracted", table_count=len(tables), path=str(file_path))
        return tables

