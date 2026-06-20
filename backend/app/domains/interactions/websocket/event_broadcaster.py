from __future__ import annotations

from app.shared.schemas.streaming_event_models import StreamingEvent


class EventBroadcaster:
    async def broadcast(self, connections, event: StreamingEvent) -> None:
        for websocket in list(connections):
            await websocket.send_json(event.model_dump(mode="json"))

