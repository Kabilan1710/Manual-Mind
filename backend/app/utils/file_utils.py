from __future__ import annotations

import re
from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile


PDF_CONTENT_TYPES = {"application/pdf", "application/x-pdf"}


def sanitize_filename(filename: str | None) -> str:
    original = Path(filename or "manual.pdf").name
    stem = Path(original).stem
    suffix = Path(original).suffix.lower() or ".pdf"
    safe_stem = re.sub(r"[^A-Za-z0-9_.-]+", "-", stem).strip(".-")
    if not safe_stem:
        safe_stem = "manual"
    return f"{safe_stem}{suffix}"


def is_pdf_upload(file: UploadFile) -> bool:
    filename = file.filename or ""
    content_type = (file.content_type or "").lower()
    has_pdf_extension = Path(filename).suffix.lower() == ".pdf"
    has_pdf_content_type = content_type in PDF_CONTENT_TYPES or content_type == ""
    return has_pdf_extension and has_pdf_content_type


def build_unique_pdf_path(storage_dir: Path, filename: str | None) -> Path:
    safe_name = sanitize_filename(filename)
    unique_name = f"{uuid4().hex}-{safe_name}"
    return storage_dir / unique_name

