from __future__ import annotations

from pathlib import Path

from fastapi import UploadFile

from app.shared.exceptions import InvalidFileTypeError


PDF_CONTENT_TYPES = {"application/pdf", "application/x-pdf", ""}


class ManualUploadValidator:
    """Validate incoming manual uploads before storage and processing."""

    def validate_pdf(self, file: UploadFile) -> None:
        filename = file.filename or ""
        content_type = (file.content_type or "").lower()
        if Path(filename).suffix.lower() != ".pdf" or content_type not in PDF_CONTENT_TYPES:
            raise InvalidFileTypeError()

