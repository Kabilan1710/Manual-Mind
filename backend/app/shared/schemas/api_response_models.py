from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Generic, TypeVar

from pydantic import BaseModel, Field


T = TypeVar("T")


class ResponseMeta(BaseModel):
    api_version: str = "v1"
    request_id: str | None = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class APIResponse(BaseModel, Generic[T]):
    success: bool = True
    meta: ResponseMeta = Field(default_factory=ResponseMeta)
    data: T


class AsyncAcceptedResponse(BaseModel):
    success: bool = True
    meta: ResponseMeta = Field(default_factory=ResponseMeta)
    job_id: str
    status: str
    message: str

