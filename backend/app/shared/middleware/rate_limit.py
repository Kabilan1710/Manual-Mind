from __future__ import annotations

from collections.abc import Awaitable, Callable

from fastapi import Request, Response
from starlette.middleware.base import BaseHTTPMiddleware

from app.domains.interactions.rate_limit.request_guard import RequestGuard


class RateLimitPreparationMiddleware(BaseHTTPMiddleware):
    """Queue-ready placeholder for commercial quota and throttling enforcement."""

    def __init__(self, app, enabled: bool = False, requests_per_minute: int = 120) -> None:
        super().__init__(app)
        self.enabled = enabled
        self.requests_per_minute = requests_per_minute
        self.guard = RequestGuard()

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        if self.enabled:
            client = request.client.host if request.client else "anonymous"
            self.guard.enforce(f"http:{client}", self.requests_per_minute)
        response = await call_next(request)
        response.headers["x-rate-limit-policy"] = (
            f"{self.requests_per_minute}/minute" if self.enabled else "disabled"
        )
        return response
