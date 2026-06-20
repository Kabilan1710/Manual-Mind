from __future__ import annotations

from app.domains.interactions.events.event_bus import EventBus
from app.domains.interactions.events.interaction_events import InteractionEvent


class PipelineEventDispatcher:
    def __init__(self, event_bus: EventBus | None = None) -> None:
        self.event_bus = event_bus or EventBus()

    async def dispatch(self, name: str, session_id: str, payload: dict | None = None) -> None:
        await self.event_bus.publish(
            InteractionEvent(name=name, session_id=session_id, payload=payload or {})
        )

