from __future__ import annotations

from app.shared.utils.retry import retry_async


class RetryOrchestrator:
    async def run(self, operation, attempts: int = 2):
        return await retry_async(operation, attempts=attempts)

