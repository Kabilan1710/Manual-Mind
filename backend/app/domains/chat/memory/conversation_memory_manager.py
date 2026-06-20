from __future__ import annotations

from app.domains.chat.conversation_repository import ConversationSessionRepository
from app.domains.chat.memory.conversation_summarizer import ConversationSummarizer
from app.domains.chat.memory.memory_retriever import MemoryRetriever
from app.domains.chat.memory.session_context_manager import SessionContext, SessionContextManager
from app.domains.chat.repository import ChatHistoryRepository
from app.infrastructure.logging import get_logger


logger = get_logger("chat.memory")


class ConversationMemoryManager:
    def __init__(
        self,
        session_repository: ConversationSessionRepository,
        chat_repository: ChatHistoryRepository,
        session_context_manager: SessionContextManager | None = None,
        summarizer: ConversationSummarizer | None = None,
        memory_retriever: MemoryRetriever | None = None,
    ) -> None:
        self.session_repository = session_repository
        self.chat_repository = chat_repository
        self.session_context_manager = session_context_manager or SessionContextManager()
        self.summarizer = summarizer or ConversationSummarizer()
        self.memory_retriever = memory_retriever or MemoryRetriever()

    def load(
        self,
        session_id: str | None,
        user_id: int | None = None,
        device_name: str | None = None,
        device_type: str | None = None,
    ) -> SessionContext:
        stable_id = self.session_context_manager.ensure_session_id(session_id)
        session = self.session_repository.get_or_create(
            session_id=stable_id,
            user_id=user_id,
            device_name=device_name,
            device_type=device_type,
        )
        messages = self.chat_repository.recent_by_session(stable_id, limit=8)
        context = self.session_context_manager.build_context(session, messages)
        logger.info("conversation_memory_loaded", session_id=stable_id, recent_turn_count=len(messages))
        return context

    def persist(
        self,
        context: SessionContext,
        confidence_score: float | None = None,
        troubleshooting_state: dict | None = None,
        memory_state: dict | None = None,
    ) -> None:
        messages = self.chat_repository.recent_by_session(context.session_id, limit=8)
        summary = self.summarizer.summarize(messages, context.summary)
        self.session_repository.update_state(
            session_id=context.session_id,
            summary=summary,
            memory_state=memory_state or context.memory_state,
            troubleshooting_state=troubleshooting_state or context.troubleshooting_state,
            last_confidence_score=confidence_score,
        )

