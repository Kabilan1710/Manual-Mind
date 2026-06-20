from __future__ import annotations

from fastapi import WebSocket

from app.domains.interactions.websocket.connection_registry import ConnectionRegistry
from app.domains.interactions.websocket.event_broadcaster import EventBroadcaster
from app.domains.interactions.websocket.session_channel_manager import SessionChannelManager
from app.shared.schemas.streaming_event_models import StreamingEvent


class WebSocketManager:
    def __init__(
        self,
        registry: ConnectionRegistry | None = None,
        broadcaster: EventBroadcaster | None = None,
        channel_manager: SessionChannelManager | None = None,
    ) -> None:
        self.registry = registry or ConnectionRegistry()
        self.broadcaster = broadcaster or EventBroadcaster()
        self.channel_manager = channel_manager or SessionChannelManager()

    async def connect(self, session_id: str, websocket: WebSocket) -> str:
        await websocket.accept()
        connection_id = self.channel_manager.connection_id()
        self.registry.add(session_id, connection_id, websocket)
        return connection_id

    def disconnect(self, session_id: str, connection_id: str) -> None:
        self.registry.remove(session_id, connection_id)

    async def send_event(self, session_id: str, event: StreamingEvent) -> None:
        await self.broadcaster.broadcast(self.registry.connections(session_id), event)

