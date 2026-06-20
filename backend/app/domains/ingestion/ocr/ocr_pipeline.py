from __future__ import annotations

import asyncio
from pathlib import Path
from typing import Any

from app.domains.ingestion.ocr.image_preprocessor import ImagePreprocessor
from app.domains.ingestion.ocr.ocr_quality_analyzer import OCRQualityAnalyzer
from app.infrastructure.logging import get_logger
from app.shared.utils.timing import measure_time


logger = get_logger("ingestion.ocr")


class OCRPipeline:
    """Fallback OCR pipeline for scanned or low-text PDFs."""

    def __init__(
        self,
        quality_analyzer: OCRQualityAnalyzer | None = None,
        preprocessor: ImagePreprocessor | None = None,
        dpi: int = 220,
    ) -> None:
        self.quality_analyzer = quality_analyzer or OCRQualityAnalyzer()
        self.preprocessor = preprocessor or ImagePreprocessor()
        self.dpi = dpi

    async def apply_if_needed(self, file_path: str | Path, parsed_document: dict[str, Any]) -> dict[str, Any]:
        quality = self.quality_analyzer.quality_score(parsed_document)
        if not self.quality_analyzer.needs_ocr(parsed_document):
            logger.info("ocr_skipped", extraction_quality=quality)
            parsed_document["metadata"]["ocr_applied"] = False
            parsed_document["metadata"]["extraction_quality"] = quality
            return parsed_document

        with measure_time() as timer:
            ocr_pages = await asyncio.to_thread(self._ocr_pdf, file_path)
        if not ocr_pages:
            logger.warning("ocr_unavailable_or_empty", path=str(file_path), extraction_quality=quality)
            parsed_document["metadata"]["ocr_applied"] = False
            parsed_document["metadata"]["ocr_unavailable"] = True
            parsed_document["metadata"]["extraction_quality"] = quality
            return parsed_document

        text = "\n\n".join(page["text"] for page in ocr_pages)
        parsed_document.update({"pages": ocr_pages, "text": text, "total_pages": len(ocr_pages)})
        parsed_document["metadata"]["ocr_applied"] = True
        parsed_document["metadata"]["extraction_quality"] = self.quality_analyzer.quality_score(parsed_document)
        logger.info("ocr_completed", page_count=len(ocr_pages), duration_ms=timer.duration_ms)
        return parsed_document

    def _ocr_pdf(self, file_path: str | Path) -> list[dict[str, Any]]:
        try:
            import pytesseract
            from pdf2image import convert_from_path
        except ImportError:
            return []

        pages = []
        for index, image in enumerate(convert_from_path(str(file_path), dpi=self.dpi), start=1):
            processed = self.preprocessor.preprocess(image)
            text = pytesseract.image_to_string(processed) or ""
            pages.append({"page_number": index, "text": text, "metadata": {"page_number": index, "ocr": True}})
        return pages

