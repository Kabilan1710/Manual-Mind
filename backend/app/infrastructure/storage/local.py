from __future__ import annotations

import asyncio
import re
from pathlib import Path
from typing import BinaryIO
from uuid import uuid4

from app.infrastructure.config import Settings, settings
from app.infrastructure.storage.protocols import StoredObject
from app.shared.exceptions import FileTooLargeError, StorageError


class LocalStorageProvider:
    """Local filesystem storage adapter with a cloud-storage-compatible interface."""

    def __init__(self, config: Settings = settings) -> None:
        self.config = config
        self.storage_dir = config.manuals_storage_dir

    async def save_stream(self, stream: BinaryIO, filename: str, max_bytes: int) -> StoredObject:
        self.storage_dir.mkdir(parents=True, exist_ok=True)
        destination = self.storage_dir / self._unique_filename(filename)
        size = 0
        try:
            with destination.open("wb") as buffer:
                while True:
                    chunk = await asyncio.to_thread(stream.read, 1024 * 1024)
                    if not chunk:
                        break
                    size += len(chunk)
                    if size > max_bytes:
                        destination.unlink(missing_ok=True)
                        raise FileTooLargeError()
                    await asyncio.to_thread(buffer.write, chunk)
        except FileTooLargeError:
            raise
        except Exception as exc:
            destination.unlink(missing_ok=True)
            raise StorageError("Failed to store uploaded file.", {"filename": filename}) from exc

        return StoredObject(
            path=destination,
            relative_path=self.config.relative_to_project(destination),
            filename=destination.name,
            size_bytes=size,
        )

    def _unique_filename(self, filename: str) -> str:
        safe_name = self._sanitize_filename(filename)
        return f"{uuid4().hex}-{safe_name}"

    def _sanitize_filename(self, filename: str) -> str:
        original = Path(filename or "manual.pdf").name
        stem = Path(original).stem
        suffix = Path(original).suffix.lower() or ".pdf"
        safe_stem = re.sub(r"[^A-Za-z0-9_.-]+", "-", stem).strip(".-") or "manual"
        return f"{safe_stem}{suffix}"

