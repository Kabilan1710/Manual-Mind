from app.infrastructure.logging import configure_logging, get_logger

logger = get_logger("compat")

__all__ = ["configure_logging", "get_logger", "logger"]
