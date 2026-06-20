from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import BinaryIO, Protocol


@dataclass(frozen=True)
class StoredObject:
    path: Path
    relative_path: str
    filename: str
    size_bytes: int


class StorageProvider(Protocol):
    async def save_stream(self, stream: BinaryIO, filename: str, max_bytes: int) -> StoredObject:
        """Persist a binary stream and return object metadata."""

