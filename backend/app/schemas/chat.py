from __future__ import annotations

from datetime import datetime
from typing import Any, Dict, List, Literal, Optional

from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    question: str = Field(..., min_length=1)
    user_id: Optional[int] = None
    provider: Optional[Literal["openai", "ollama"]] = None
    top_k: int = Field(default=5, ge=1, le=20)


class SourceChunk(BaseModel):
    text: str
    score: float
    metadata: Dict[str, Any] = Field(default_factory=dict)


class ChatResponse(BaseModel):
    question: str
    response: str
    source_chunks: List[SourceChunk] = Field(default_factory=list)
    timestamp: datetime

