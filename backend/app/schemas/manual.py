from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class ManualBase(BaseModel):
    device_name: str = Field(..., min_length=1, max_length=255)
    brand: Optional[str] = Field(default=None, max_length=255)
    model: Optional[str] = Field(default=None, max_length=255)


class ManualCreate(ManualBase):
    file_path: str


class ManualResponse(ManualBase):
    id: int
    file_path: str
    uploaded_at: datetime

    class Config:
        orm_mode = True
        from_attributes = True


class ManualUploadResponse(BaseModel):
    id: int
    device_name: str
    brand: Optional[str] = None
    model: Optional[str] = None
    file_path: str
    filename: str
    uploaded_at: datetime

    class Config:
        orm_mode = True
        from_attributes = True

