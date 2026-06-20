from __future__ import annotations

from app.domains.chat.conversation_repository import ConversationSessionRepository


class SessionPersistenceService:
    def __init__(self, repository: ConversationSessionRepository) -> None:
        self.repository = repository

    def ensure(self, session_id: str, user_id: int | None = None, device_name: str | None = None, device_type: str | None = None):
        return self.repository.get_or_create(session_id, user_id=user_id, device_name=device_name, device_type=device_type)

    def recent_messages(self, session_id: str, limit: int = 8):
        return self.repository.recent_messages(session_id, limit=limit)

