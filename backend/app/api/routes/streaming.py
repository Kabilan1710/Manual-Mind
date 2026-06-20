from __future__ import annotations

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse

from app.api.dependencies import get_streaming_response_manager
from app.domains.chat.schemas import ChatRequest
from app.domains.interactions.streaming.streaming_response_manager import StreamingResponseManager


router = APIRouter(prefix="/api/v1/interactions", tags=["interactions"])


@router.post("/chat/stream")
async def stream_chat(
    payload: ChatRequest,
    manager: StreamingResponseManager = Depends(get_streaming_response_manager),
) -> StreamingResponse:
    stream = manager.stream_chat(
        question=payload.question,
        top_k=payload.top_k,
        session_id=payload.session_id,
        user_id=payload.user_id,
        device_name=payload.device_name,
        device_type=payload.device_type,
    )
    return StreamingResponse(stream, media_type="text/event-stream")

