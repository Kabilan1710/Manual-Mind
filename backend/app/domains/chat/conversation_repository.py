from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.chat import ChatHistory
from app.models.conversation_session import ConversationSession


class ConversationSessionRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_by_session_id(self, session_id: str) -> ConversationSession | None:
        return self.db.query(ConversationSession).filter(ConversationSession.session_id == session_id).first()

    def list_recent(self, user_id: int | None = None, limit: int = 50) -> list[ConversationSession]:
        query = self.db.query(ConversationSession)
        if user_id is not None:
            query = query.filter(ConversationSession.user_id == user_id)
        return list(query.order_by(ConversationSession.updated_at.desc()).limit(limit).all())

    def get_or_create(
        self,
        session_id: str,
        user_id: int | None = None,
        device_name: str | None = None,
        device_type: str | None = None,
    ) -> ConversationSession:
        session = self.get_by_session_id(session_id)
        if session is not None:
            return session
        session = ConversationSession(
            session_id=session_id,
            user_id=user_id,
            device_name=device_name,
            device_type=device_type,
            memory_state={},
            troubleshooting_state={},
        )
        self.db.add(session)
        self.db.commit()
        self.db.refresh(session)
        return session

    def update_state(
        self,
        session_id: str,
        summary: str | None = None,
        memory_state: dict | None = None,
        troubleshooting_state: dict | None = None,
        last_confidence_score: float | None = None,
    ) -> ConversationSession | None:
        session = self.get_by_session_id(session_id)
        if session is None:
            return None
        if summary is not None:
            session.summary = summary
        if memory_state is not None:
            session.memory_state = memory_state
        if troubleshooting_state is not None:
            session.troubleshooting_state = troubleshooting_state
        if last_confidence_score is not None:
            session.last_confidence_score = last_confidence_score
        session.updated_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(session)
        return session

    def recent_messages(self, session_id: str, limit: int = 8) -> list[ChatHistory]:
        return list(
            self.db.query(ChatHistory)
            .filter(ChatHistory.session_id == session_id)
            .order_by(ChatHistory.timestamp.desc())
            .limit(limit)
            .all()
        )[::-1]

    def mark_saved(self, session_id: str) -> ConversationSession | None:
        session = self.get_by_session_id(session_id)
        if session is None:
            return None
        session.memory_state = {**(session.memory_state or {}), "saved": True}
        session.updated_at = datetime.now(timezone.utc)
        self.db.commit()
        self.db.refresh(session)
        return session
