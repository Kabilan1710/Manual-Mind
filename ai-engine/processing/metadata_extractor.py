from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict


logger = logging.getLogger(__name__)


class MetadataExtractor:
    def extract(self, file_path: str | Path) -> Dict[str, Any]:
        from pypdf import PdfReader

        path = Path(file_path)
        try:
            reader = PdfReader(str(path))
            raw_metadata = reader.metadata or {}
            total_pages = len(reader.pages)
        except Exception as exc:
            logger.warning("pdf_metadata_extraction_failed path=%s error=%s", path, exc)
            raw_metadata = {}
            total_pages = 0
        return {
            "source": str(path),
            "filename": path.name,
            "total_pages": total_pages,
            "title": raw_metadata.get("/Title"),
            "author": raw_metadata.get("/Author"),
            "creator": raw_metadata.get("/Creator"),
            "producer": raw_metadata.get("/Producer"),
        }
