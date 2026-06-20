from __future__ import annotations

from app.domains.interactions.events.pipeline_event_dispatcher import PipelineEventDispatcher


class ResponseEventDispatcher:
    def __init__(self, dispatcher: PipelineEventDispatcher | None = None) -> None:
        self.dispatcher = dispatcher or PipelineEventDispatcher()

    async def emit(self, name: str, session_id: str, payload: dict | None = None) -> None:
        await self.dispatcher.dispatch(name, session_id, payload or {})

