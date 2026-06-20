from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class InteractionContext:
    session_id: str
    connection_id: str | None = None
    interaction_id: str | None = None


class InteractionContextManager:
    def build(self, session_id: str, connection_id: str | None = None, interaction_id: str | None = None) -> InteractionContext:
        return InteractionContext(session_id=session_id, connection_id=connection_id, interaction_id=interaction_id)

