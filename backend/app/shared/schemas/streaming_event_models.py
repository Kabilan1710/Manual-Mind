from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Literal

from pydantic import BaseModel, Field


class StreamingEvent(BaseModel):
    event: Literal[
        "response_started",
        "token",
        "retrieval_completed",
        "citations_generated",
        "confidence_updated",
        "hallucination_warning",
        "troubleshooting_progress",
        "response_completed",
        "error",
    ]
    session_id: str
    sequence: int
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    payload: dict[str, Any] = Field(default_factory=dict)

