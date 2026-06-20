from __future__ import annotations

from fastapi import Depends
from sqlalchemy.orm import Session

from app.domains.chat.repository import ChatHistoryRepository
from app.domains.chat.conversation_repository import ConversationSessionRepository
from app.domains.chat.memory.conversation_memory_manager import ConversationMemoryManager
from app.domains.chat.orchestration.conversational_response_orchestrator import ConversationalResponseOrchestrator
from app.domains.ingestion.orchestrator import IngestionOrchestrator
from app.domains.interactions.async_runtime.async_interaction_manager import AsyncInteractionManager
from app.domains.interactions.ingestion.ingestion_job_manager import IngestionJobManager
from app.domains.interactions.session.session_orchestrator import SessionOrchestrator
from app.domains.interactions.session.session_persistence_service import SessionPersistenceService
from app.domains.interactions.streaming.streaming_response_manager import StreamingResponseManager
from app.domains.interactions.websocket.websocket_manager import WebSocketManager
from app.domains.manuals.repository import ManualRepository
from app.domains.manuals.service import ManualService
from app.domains.retrieval.pipeline import RetrievalPipeline
from app.domains.system.service import SystemHealthService
from app.infrastructure.database import get_db
from app.infrastructure.providers.factory import AIProviderFactory
from app.infrastructure.storage.factory import StorageProviderFactory


def get_manual_service(db: Session = Depends(get_db)) -> ManualService:
    return ManualService(ManualRepository(db))


def get_chat_repository(db: Session = Depends(get_db)) -> ChatHistoryRepository:
    return ChatHistoryRepository(db)


def get_conversation_session_repository(
    db: Session = Depends(get_db),
) -> ConversationSessionRepository:
    return ConversationSessionRepository(db)


def get_provider_factory() -> AIProviderFactory:
    return AIProviderFactory()


_WEBSOCKET_MANAGER = WebSocketManager()
_INGESTION_JOB_MANAGER = IngestionJobManager()
_ASYNC_INTERACTION_MANAGER = AsyncInteractionManager()


def get_ingestion_orchestrator(
    manual_service: ManualService = Depends(get_manual_service),
    provider_factory: AIProviderFactory = Depends(get_provider_factory),
) -> IngestionOrchestrator:
    return IngestionOrchestrator(
        manual_service=manual_service,
        storage_provider=StorageProviderFactory().create(),
        embedding_provider=provider_factory.embedding_provider(),
        vector_provider=provider_factory.vector_provider(),
    )


def get_conversational_response_orchestrator(
    chat_repository: ChatHistoryRepository = Depends(get_chat_repository),
    session_repository: ConversationSessionRepository = Depends(get_conversation_session_repository),
    provider_factory: AIProviderFactory = Depends(get_provider_factory),
) -> ConversationalResponseOrchestrator:
    retrieval_pipeline = RetrievalPipeline(
        embedding_provider=provider_factory.embedding_provider(),
        vector_provider=provider_factory.vector_provider(),
    )
    memory_manager = ConversationMemoryManager(
        session_repository=session_repository,
        chat_repository=chat_repository,
    )
    return ConversationalResponseOrchestrator(
        memory_manager=memory_manager,
        retrieval_pipeline=retrieval_pipeline,
        llm_provider=provider_factory.llm_provider(),
    )


def get_streaming_response_manager(
    chat_repository: ChatHistoryRepository = Depends(get_chat_repository),
    session_repository: ConversationSessionRepository = Depends(get_conversation_session_repository),
    provider_factory: AIProviderFactory = Depends(get_provider_factory),
) -> StreamingResponseManager:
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
        llm_provider=provider_factory.llm_provider(),
    )
    return StreamingResponseManager(orchestrator=orchestrator)


def get_websocket_manager() -> WebSocketManager:
    return _WEBSOCKET_MANAGER


def get_async_interaction_manager() -> AsyncInteractionManager:
    return _ASYNC_INTERACTION_MANAGER


def get_ingestion_job_manager() -> IngestionJobManager:
    return _INGESTION_JOB_MANAGER


def get_session_orchestrator(
    session_repository: ConversationSessionRepository = Depends(get_conversation_session_repository),
) -> SessionOrchestrator:
    persistence = SessionPersistenceService(session_repository)
    return SessionOrchestrator(persistence)


def get_system_health_service(
    provider_factory: AIProviderFactory = Depends(get_provider_factory),
) -> SystemHealthService:
    return SystemHealthService(provider_factory)
