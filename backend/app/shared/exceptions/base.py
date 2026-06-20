from __future__ import annotations

from dataclasses import dataclass
from typing import Any


@dataclass
class ApplicationError(Exception):
    """Base domain exception with a stable code and public message."""

    message: str
    code: str = "application_error"
    status_code: int = 500
    details: dict[str, Any] | None = None


class InvalidFileTypeError(ApplicationError):
    def __init__(self, message: str = "Only PDF files are accepted.") -> None:
        super().__init__(message=message, code="invalid_file_type", status_code=400)


class FileTooLargeError(ApplicationError):
    def __init__(self, message: str = "Uploaded file exceeds the configured size limit.") -> None:
        super().__init__(message=message, code="file_too_large", status_code=413)


class StorageError(ApplicationError):
    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(message=message, code="storage_error", status_code=500, details=details)


class IngestionError(ApplicationError):
    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(message=message, code="ingestion_error", status_code=500, details=details)


class AIProviderError(ApplicationError):
    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(message=message, code="ai_provider_error", status_code=503, details=details)


class ProviderConfigurationError(ApplicationError):
    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(
            message=message,
            code="provider_configuration_error",
            status_code=401,
            details=details,
        )


class VectorStoreError(ApplicationError):
    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(message=message, code="vectorstore_error", status_code=503, details=details)


class RetrievalError(ApplicationError):
    def __init__(self, message: str, details: dict[str, Any] | None = None) -> None:
        super().__init__(message=message, code="retrieval_error", status_code=503, details=details)

