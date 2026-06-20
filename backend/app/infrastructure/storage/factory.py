from __future__ import annotations

from app.infrastructure.config import Settings, settings
from app.infrastructure.storage.local import LocalStorageProvider
from app.infrastructure.storage.protocols import StorageProvider
from app.shared.exceptions import ProviderConfigurationError


class StorageProviderFactory:
    def __init__(self, config: Settings = settings) -> None:
        self.config = config

    def create(self) -> StorageProvider:
        if self.config.storage_provider == "local":
            return LocalStorageProvider(self.config)
        raise ProviderConfigurationError(
            f"Unsupported storage provider: {self.config.storage_provider}"
        )

