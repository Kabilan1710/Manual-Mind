from __future__ import annotations

from app.domains.interactions.session.conversation_state_manager import ConversationStateManager
from app.domains.interactions.session.interaction_context_manager import InteractionContext, InteractionContextManager
from app.domains.interactions.session.session_persistence_service import SessionPersistenceService


class SessionOrchestrator:
    def __init__(
        self,
        persistence_service: SessionPersistenceService,
        state_manager: ConversationStateManager | None = None,
        context_manager: InteractionContextManager | None = None,
    ) -> None:
        self.persistence_service = persistence_service
        self.state_manager = state_manager or ConversationStateManager()
        self.context_manager = context_manager or InteractionContextManager()

    def start(
        self,
        session_id: str,
        user_id: int | None = None,
        device_name: str | None = None,
        device_type: str | None = None,
        connection_id: str | None = None,
        interaction_id: str | None = None,
    ) -> InteractionContext:
        self.persistence_service.ensure(session_id, user_id=user_id, device_name=device_name, device_type=device_type)
        return self.context_manager.build(session_id, connection_id=connection_id, interaction_id=interaction_id)

