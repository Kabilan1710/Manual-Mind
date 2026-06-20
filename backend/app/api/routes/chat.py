from __future__ import annotations

from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Query

from app.api.dependencies import get_chat_repository, get_conversation_session_repository, get_provider_factory
from app.domains.chat.conversation_repository import ConversationSessionRepository
from app.domains.chat.memory.conversation_memory_manager import ConversationMemoryManager
from app.domains.chat.repository import ChatHistoryRepository
from app.domains.chat.schemas import ChatHistoryItem, ChatRequest, ChatResponse, ChatSessionSummary
from app.domains.chat.orchestration.conversational_response_orchestrator import ConversationalResponseOrchestrator
from app.domains.retrieval.pipeline import RetrievalPipeline
from app.infrastructure.providers.factory import AIProviderFactory


router = APIRouter(prefix="/chat", tags=["chat"])


def _session_saved(memory_state: dict | None) -> bool:
    return bool((memory_state or {}).get("saved"))


def _history_to_summary(session, messages) -> ChatSessionSummary:
    ordered = sorted(messages, key=lambda item: item.timestamp)
    first = ordered[0] if ordered else None
    last = ordered[-1] if ordered else None
    title = (first.question if first else session.session_id).strip()
    if len(title) > 70:
        title = f"{title[:67]}..."
    return ChatSessionSummary(
        session_id=session.session_id,
        title=title or "Saved chat",
        message_count=len(ordered),
        saved=_session_saved(session.memory_state),
        device_name=session.device_name,
        device_type=session.device_type,
        last_question=last.question if last else None,
        last_response=last.response if last else None,
        intent=last.intent if last else None,
        confidence_score=last.confidence_score if last else None,
        updated_at=session.updated_at,
    )


@router.post("", response_model=ChatResponse)
async def chat(
    payload: ChatRequest,
    chat_repository: ChatHistoryRepository = Depends(get_chat_repository),
    session_repository: ConversationSessionRepository = Depends(get_conversation_session_repository),
    provider_factory: AIProviderFactory = Depends(get_provider_factory),
) -> ChatResponse:
    retrieval_pipeline = RetrievalPipeline(
        embedding_provider=provider_factory.embedding_provider(),
        vector_provider=provider_factory.vector_provider(),
    )
    memory_manager = ConversationMemoryManager(
        session_repository=session_repository,
        chat_repository=chat_repository,
    )
    orchestrator = ConversationalResponseOrchestrator(
        memory_manager=memory_manager,
        retrieval_pipeline=retrieval_pipeline,
        llm_provider=provider_factory.llm_provider(payload.provider),
    )
    result = await orchestrator.respond(
        question=payload.question,
        top_k=payload.top_k,
        session_id=payload.session_id,
        user_id=payload.user_id,
        device_name=payload.device_name,
        device_type=payload.device_type,
    )

    timestamp = datetime.now(timezone.utc)
    chat_repository.create(
        user_id=payload.user_id,
        question=payload.question,
        response=result.formatted_response,
        timestamp=timestamp,
        session_id=result.session_id,
        intent=result.intent,
        retrieval_trace=result.retrieval_trace,
        citations={"items": result.citations},
        confidence_score=float(result.confidence.get("answer_confidence", 0.0)),
        hallucination_risk=float(result.confidence.get("hallucination_risk", 0.0)),
    )

    return ChatResponse(
        session_id=result.session_id,
        question=payload.question,
        response=result.formatted_response,
        intent=result.intent,
        citations=result.citations,
        confidence=result.confidence,
        troubleshooting=result.troubleshooting,
        warnings=result.warnings,
        source_chunks=[
            {"text": chunk.text, "score": chunk.score, "metadata": chunk.metadata}
            for chunk in result.source_chunks
        ],
        timestamp=timestamp,
    )


@router.get("/sessions", response_model=list[ChatSessionSummary])
async def list_chat_sessions(
    user_id: int | None = Query(default=None),
    chat_repository: ChatHistoryRepository = Depends(get_chat_repository),
    session_repository: ConversationSessionRepository = Depends(get_conversation_session_repository),
) -> list[ChatSessionSummary]:
    sessions = session_repository.list_recent(user_id=user_id)
    messages = chat_repository.list_session_messages(user_id=user_id)
    messages_by_session: dict[str, list] = {}
    for message in messages:
        if message.session_id:
            messages_by_session.setdefault(message.session_id, []).append(message)
    return [
        _history_to_summary(session, messages_by_session.get(session.session_id, []))
        for session in sessions
    ]


@router.post("/sessions/{session_id}/save", response_model=ChatSessionSummary)
async def save_chat_session(
    session_id: str,
    chat_repository: ChatHistoryRepository = Depends(get_chat_repository),
    session_repository: ConversationSessionRepository = Depends(get_conversation_session_repository),
) -> ChatSessionSummary:
    session = session_repository.mark_saved(session_id)
    if session is None:
        raise HTTPException(status_code=404, detail="Chat session not found.")
    return _history_to_summary(session, chat_repository.by_session(session_id))


@router.get("/history", response_model=list[ChatHistoryItem])
async def chat_history(
    session_id: str,
    chat_repository: ChatHistoryRepository = Depends(get_chat_repository),
) -> list[ChatHistoryItem]:
    return chat_repository.by_session(session_id)
