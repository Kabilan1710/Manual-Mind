from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class ManualResponse(BaseModel):
    id: int
    device_name: str
    brand: str | None = None
    model: str | None = None
    file_path: str
    device_category: str | None = None
    semantic_metadata: dict | None = None
    uploaded_at: datetime

    class Config:
        from_attributes = True


class ManualUploadResponse(BaseModel):
    id: int
    device_name: str
    brand: str | None = None
    model: str | None = None
    file_path: str
    filename: str
    indexed_chunk_count: int = Field(default=0)
    uploaded_at: datetime

    class Config:
        from_attributes = True
