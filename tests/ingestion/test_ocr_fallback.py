from app.domains.ingestion.ocr.ocr_quality_analyzer import OCRQualityAnalyzer


def test_ocr_quality_analyzer_detects_sparse_pdf_text():
    parsed = {"pages": [{"text": ""}, {"text": "tiny"}]}
    analyzer = OCRQualityAnalyzer()
    assert analyzer.needs_ocr(parsed)
    assert analyzer.quality_score(parsed) < 0.1

