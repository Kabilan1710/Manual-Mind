from __future__ import annotations

import asyncio
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Dict

from fastapi import UploadFile

from app.core.config import settings
from app.core.logger import get_logger
from app.utils.errors import FileTooLargeError, InvalidFileTypeError
from app.utils.file_utils import build_unique_pdf_path, is_pdf_upload

from processing.pdf_parser import PDFParser


logger = get_logger("pdf_service")


@dataclass(frozen=True)
class StoredManualFile:
    path: Path
    relative_path: str
    filename: str
    size_bytes: int


class PDFService:
    def __init__(self, storage_dir: Path | None = None, max_upload_bytes: int | None = None) -> None:
        self.storage_dir = storage_dir or settings.manuals_storage_dir
        self.max_upload_bytes = max_upload_bytes or settings.max_upload_bytes
        self.parser = PDFParser()

    async def save_upload(self, file: UploadFile) -> StoredManualFile:
        if not is_pdf_upload(file):
            raise InvalidFileTypeError("Only PDF files are accepted.")

        self.storage_dir.mkdir(parents=True, exist_ok=True)
        destination = build_unique_pdf_path(self.storage_dir, file.filename)
        total_bytes = 0

        with destination.open("wb") as buffer:
            while True:
                chunk = await file.read(1024 * 1024)
                if not chunk:
                    break
                total_bytes += len(chunk)
                if total_bytes > self.max_upload_bytes:
                    destination.unlink(missing_ok=True)
                    raise FileTooLargeError("Uploaded PDF exceeds the configured size limit.")
                await asyncio.to_thread(buffer.write, chunk)

        logger.info(
            "manual_uploaded filename=%s path=%s size_bytes=%s",
            file.filename,
            destination,
            total_bytes,
        )
        return StoredManualFile(
            path=destination,
            relative_path=settings.relative_to_project(destination),
            filename=destination.name,
            size_bytes=total_bytes,
        )

    async def extract_text(self, file_path: str | Path) -> Dict[str, Any]:
        logger.info("pdf_extraction_started path=%s", file_path)
        result = await asyncio.to_thread(self.parser.parse, file_path)
        logger.info(
            "pdf_extraction_completed path=%s pages=%s",
            file_path,
            result.get("total_pages"),
        )
        return result


def get_pdf_service() -> PDFService:
    return PDFService()
