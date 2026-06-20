from __future__ import annotations

from collections import defaultdict
from fastapi import WebSocket


class ConnectionRegistry:
    def __init__(self) -> None:
        self._connections: dict[str, dict[str, WebSocket]] = defaultdict(dict)

    def add(self, session_id: str, connection_id: str, websocket: WebSocket) -> None:
        self._connections[session_id][connection_id] = websocket

    def remove(self, session_id: str, connection_id: str) -> None:
        if session_id in self._connections:
            self._connections[session_id].pop(connection_id, None)
            if not self._connections[session_id]:
                self._connections.pop(session_id, None)

    def connections(self, session_id: str) -> list[WebSocket]:
        return list(self._connections.get(session_id, {}).values())

