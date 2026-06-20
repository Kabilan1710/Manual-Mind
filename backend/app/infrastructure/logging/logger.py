from __future__ import annotations

import logging
import sys
from typing import Any

try:
    import structlog
except ImportError:  # pragma: no cover - local lightweight test fallback
    structlog = None  # type: ignore[assignment]


class _KeywordSafeLogger:
    def __init__(self, logger: logging.Logger) -> None:
        self.logger = logger

    def info(self, event: str, **kwargs: Any) -> None:
        self.logger.info("%s %s", event, kwargs)

    def warning(self, event: str, **kwargs: Any) -> None:
        self.logger.warning("%s %s", event, kwargs)

    def exception(self, event: str, **kwargs: Any) -> None:
        self.logger.exception("%s %s", event, kwargs)


def configure_logging(environment: str = "development") -> None:
    """Configure JSON structured logging for application and AI pipeline events."""

    if structlog is None:
        logging.basicConfig(
            format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
            stream=sys.stdout,
            level=logging.INFO,
        )
        return

    timestamper = structlog.processors.TimeStamper(fmt="iso", utc=True)
    processors: list[Any] = [
        structlog.contextvars.merge_contextvars,
        structlog.processors.add_log_level,
        structlog.processors.StackInfoRenderer(),
        structlog.processors.format_exc_info,
        timestamper,
        structlog.processors.JSONRenderer(),
    ]

    logging.basicConfig(format="%(message)s", stream=sys.stdout, level=logging.INFO)
    structlog.configure(
        processors=processors,
        wrapper_class=structlog.make_filtering_bound_logger(logging.INFO),
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )


def get_logger(name: str | None = None):
    if structlog is None:
        return _KeywordSafeLogger(logging.getLogger(name or "device_manual_chatbot"))
    return structlog.get_logger(name or "device_manual_chatbot")


def bind_context(**values: Any) -> None:
    if structlog is None:
        return
    structlog.contextvars.bind_contextvars(**values)


def clear_context() -> None:
    if structlog is None:
        return
    structlog.contextvars.clear_contextvars()
