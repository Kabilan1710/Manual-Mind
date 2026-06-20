from __future__ import annotations

import time


class QuotaManager:
    def __init__(self) -> None:
        self._buckets: dict[str, list[float]] = {}

    def allow(self, key: str, limit: int, window_seconds: int = 60) -> bool:
        now = time.time()
        bucket = [item for item in self._buckets.get(key, []) if now - item < window_seconds]
        if len(bucket) >= limit:
            self._buckets[key] = bucket
            return False
        bucket.append(now)
        self._buckets[key] = bucket
        return True

