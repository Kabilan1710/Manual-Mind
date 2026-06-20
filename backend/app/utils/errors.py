from app.shared.exceptions import (
    AIProviderError,
    ApplicationError,
    FileTooLargeError,
    IngestionError,
    InvalidFileTypeError,
    ProviderConfigurationError,
    RetrievalError,
    StorageError,
    VectorStoreError,
)

LLMConfigurationError = ProviderConfigurationError

__all__ = [
    "AIProviderError",
    "ApplicationError",
    "FileTooLargeError",
    "IngestionError",
    "InvalidFileTypeError",
    "LLMConfigurationError",
    "ProviderConfigurationError",
    "RetrievalError",
    "StorageError",
    "VectorStoreError",
]
