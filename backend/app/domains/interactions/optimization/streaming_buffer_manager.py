from __future__ import annotations


class StreamingBufferManager:
    def __init__(self) -> None:
        self._buffer: list[str] = []

    def append(self, token: str) -> None:
        self._buffer.append(token)

    def flush(self) -> str:
        payload = "".join(self._buffer)
        self._buffer.clear()
        return payload

