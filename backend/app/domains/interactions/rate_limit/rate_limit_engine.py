from __future__ import annotations

from app.domains.interactions.rate_limit.quota_manager import QuotaManager


class RateLimitEngine:
    def __init__(self, quota_manager: QuotaManager | None = None) -> None:
        self.quota_manager = quota_manager or QuotaManager()

    def check(self, key: str, limit: int, window_seconds: int = 60) -> bool:
        return self.quota_manager.allow(key, limit, window_seconds)

