from __future__ import annotations

from dataclasses import dataclass, field
from uuid import uuid4

from app.models.chat import ChatHistory
from app.models.conversation_session import ConversationSession


@dataclass(frozen=True)
class SessionContext:
    session_id: str
    summary: str
    short_term_memory: list[dict[str, str]] = field(default_factory=list)
    memory_state: dict = field(default_factory=dict)
    troubleshooting_state: dict = field(default_factory=dict)
    device_name: str | None = None
    device_type: str | None = None


class SessionContextManager:
    def ensure_session_id(self, session_id: str | None) -> str:
        return session_id or uuid4().hex

    def build_context(
        self,
        session: ConversationSession,
        messages: list[ChatHistory],
    ) -> SessionContext:
        short_term = [
            {"question": item.question, "response": item.response}
            for item in messages[-5:]
        ]
        return SessionContext(
            session_id=session.session_id,
            summary=session.summary or "",
            short_term_memory=short_term,
            memory_state=session.memory_state or {},
            troubleshooting_state=session.troubleshooting_state or {},
            device_name=session.device_name,
            device_type=session.device_type,
        )

