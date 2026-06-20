from __future__ import annotations

import logging
from pathlib import Path
from typing import Any, Dict, List

from processing.metadata_extractor import MetadataExtractor
from processing.text_cleaner import TextCleaner


logger = logging.getLogger(__name__)


class PDFParser:
    def __init__(self) -> None:
        self.cleaner = TextCleaner()
        self.metadata_extractor = MetadataExtractor()

    def parse(self, file_path: str | Path) -> Dict[str, Any]:
        path = Path(file_path)
        if not path.exists():
            raise FileNotFoundError(f"PDF not found: {path}")

        pages = self.extract_pages(path)
        metadata = self.metadata_extractor.extract(path)
        text = "\n\n".join(page["text"] for page in pages if page["text"])
        total_pages = metadata.get("total_pages") or len(pages)
        return {
            "file_path": str(path),
            "metadata": metadata,
            "total_pages": total_pages,
            "text": text,
            "pages": pages,
        }

    def extract_text(self, file_path: str | Path) -> str:
        parsed = self.parse(file_path)
        return parsed["text"]

    def extract_pages(self, file_path: str | Path) -> List[Dict[str, Any]]:
        path = Path(file_path)
        plumber_pages = self._extract_with_pdfplumber(path)
        pypdf_pages = self._extract_with_pypdf(path)

        page_count = max(len(plumber_pages), len(pypdf_pages))
        pages: List[Dict[str, Any]] = []
        for index in range(page_count):
            plumber_text = plumber_pages[index] if index < len(plumber_pages) else ""
            pypdf_text = pypdf_pages[index] if index < len(pypdf_pages) else ""
            text = plumber_text or pypdf_text
            pages.append(
                {
                    "page_number": index + 1,
                    "text": self.cleaner.clean(text),
                    "metadata": {"source": str(path), "page_number": index + 1},
                }
            )
        return pages

    def _extract_with_pdfplumber(self, path: Path) -> List[str]:
        import pdfplumber

        pages: List[str] = []
        try:
            with pdfplumber.open(str(path)) as pdf:
                for page in pdf.pages:
                    pages.append(page.extract_text() or "")
        except Exception as exc:
            logger.warning("pdfplumber_extraction_failed path=%s error=%s", path, exc)
        return pages

    def _extract_with_pypdf(self, path: Path) -> List[str]:
        from pypdf import PdfReader

        try:
            reader = PdfReader(str(path))
            return [page.extract_text() or "" for page in reader.pages]
        except Exception as exc:
            logger.warning("pypdf_extraction_failed path=%s error=%s", path, exc)
            return []
