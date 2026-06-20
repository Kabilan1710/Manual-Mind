from __future__ import annotations

import asyncio
from collections.abc import Awaitable


class TaskCoordinator:
    async def run(self, coroutine: Awaitable):
        task = asyncio.create_task(coroutine)
        return await task

