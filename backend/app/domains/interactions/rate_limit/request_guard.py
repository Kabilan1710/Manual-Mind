from __future__ import annotations

from app.domains.interactions.rate_limit.rate_limit_engine import RateLimitEngine
from app.shared.exceptions import ApplicationError


class RequestGuard:
    def __init__(self, rate_limit_engine: RateLimitEngine | None = None) -> None:
        self.rate_limit_engine = rate_limit_engine or RateLimitEngine()

    def enforce(self, key: str, limit: int) -> None:
        if not self.rate_limit_engine.check(key, limit=limit):
            raise ApplicationError("Rate limit exceeded.", code="rate_limit_exceeded", status_code=429)

