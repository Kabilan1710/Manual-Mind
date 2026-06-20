from __future__ import annotations


class OCRQualityAnalyzer:
    """Estimate whether extracted PDF text is too sparse and needs OCR fallback."""

    def needs_ocr(self, parsed_document: dict, min_chars_per_page: int = 80) -> bool:
        pages = parsed_document.get("pages", [])
        if not pages:
            return True
        page_count = max(1, len(pages))
        char_count = sum(len(page.get("text", "").strip()) for page in pages)
        sparse_pages = sum(1 for page in pages if len(page.get("text", "").strip()) < min_chars_per_page)
        return (char_count / page_count) < min_chars_per_page or sparse_pages / page_count > 0.5

    def quality_score(self, parsed_document: dict) -> float:
        pages = parsed_document.get("pages", [])
        if not pages:
            return 0.0
        avg_chars = sum(len(page.get("text", "")) for page in pages) / len(pages)
        return round(min(avg_chars / 900, 1.0), 3)

