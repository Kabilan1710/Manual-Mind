from __future__ import annotations

from uuid import uuid4


class SessionChannelManager:
    def connection_id(self) -> str:
        return uuid4().hex

