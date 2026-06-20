from __future__ import annotations

from datetime import datetime

from sqlalchemy.orm import Session

from app.models.chat import ChatHistory


class ChatHistoryRepository:
    """Persistence boundary for chat history."""

    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self,
        user_id: int | None,
        question: str,
        response: str,
        timestamp: datetime,
        session_id: str | None = None,
        intent: str | None = None,
        retrieval_trace: dict | None = None,
        citations: dict | None = None,
        confidence_score: float | None = None,
        hallucination_risk: float | None = None,
    ) -> ChatHistory:
        chat = ChatHistory(
            user_id=user_id,
            question=question,
            response=response,
            timestamp=timestamp,
            session_id=session_id,
            intent=intent,
            retrieval_trace=retrieval_trace,
            citations=citations,
            confidence_score=confidence_score,
            hallucination_risk=hallucination_risk,
        )
        self.db.add(chat)
        self.db.commit()
        self.db.refresh(chat)
        return chat

    def recent_by_session(self, session_id: str, limit: int = 8) -> list[ChatHistory]:
        return list(
            self.db.query(ChatHistory)
            .filter(ChatHistory.session_id == session_id)
            .order_by(ChatHistory.timestamp.desc())
            .limit(limit)
            .all()
        )[::-1]

    def by_session(self, session_id: str) -> list[ChatHistory]:
        return list(
            self.db.query(ChatHistory)
            .filter(ChatHistory.session_id == session_id)
            .order_by(ChatHistory.timestamp.asc())
            .all()
        )

    def list_session_messages(self, user_id: int | None = None) -> list[ChatHistory]:
        query = self.db.query(ChatHistory).filter(ChatHistory.session_id.isnot(None))
        if user_id is not None:
            query = query.filter(ChatHistory.user_id == user_id)
        return list(query.order_by(ChatHistory.timestamp.desc()).all())
