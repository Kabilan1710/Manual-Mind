from __future__ import annotations

import asyncio
from collections.abc import AsyncIterator


class TokenStreamOrchestrator:
    async def stream_text(self, text: str, chunk_size: int = 32) -> AsyncIterator[str]:
        for index in range(0, len(text), chunk_size):
            await asyncio.sleep(0)
            yield text[index : index + chunk_size]

