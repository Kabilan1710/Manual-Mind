from __future__ import annotations

from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1)
    user_id: int | None = None
    provider: Literal["openai", "ollama"] | None = None
    top_k: int = Field(default=5, ge=1, le=20)
    session_id: str | None = None
    device_name: str | None = None
    device_type: str | None = None


class SourceChunk(BaseModel):
    text: str
    score: float
    metadata: dict[str, Any] = Field(default_factory=dict)


class ChatResponse(BaseModel):
    session_id: str
    question: str
    response: str
    intent: str
    citations: list[dict[str, Any]] = Field(default_factory=list)
    confidence: dict[str, float | str | bool] = Field(default_factory=dict)
    troubleshooting: dict[str, Any] = Field(default_factory=dict)
    warnings: list[str] = Field(default_factory=list)
    source_chunks: list[SourceChunk] = Field(default_factory=list)
    timestamp: datetime


class ChatHistoryItem(BaseModel):
    id: int
    user_id: int | None = None
    question: str
    response: str
    session_id: str | None = None
    intent: str | None = None
    citations: dict[str, Any] | None = None
    confidence_score: float | None = None
    hallucination_risk: float | None = None
    timestamp: datetime

    class Config:
        from_attributes = True


class ChatSessionSummary(BaseModel):
    session_id: str
    title: str
    message_count: int = 0
    saved: bool = False
    device_name: str | None = None
    device_type: str | None = None
    last_question: str | None = None
    last_response: str | None = None
    intent: str | None = None
    confidence_score: float | None = None
    updated_at: datetime | None = None
