from __future__ import annotations

from app.infrastructure.database.session import check_database
from app.infrastructure.providers.factory import AIProviderFactory
from app.shared.exceptions import ApplicationError, ProviderConfigurationError


class SystemHealthService:
    def __init__(self, provider_factory: AIProviderFactory | None = None) -> None:
        self.provider_factory = provider_factory or AIProviderFactory()

    async def database(self) -> dict[str, str]:
        check_database()
        return {"status": "running"}

    async def vectorstore(self) -> dict[str, str]:
        provider = self.provider_factory.vector_provider()
        healthy = await provider.health_check()
        if not healthy:
            raise ApplicationError("Vector store is unavailable.", code="vectorstore_unhealthy", status_code=503)
        return {"status": "running"}

    async def llm(self) -> dict[str, str]:
        provider = self.provider_factory.llm_provider()
        try:
            healthy = await provider.health_check()
        except ProviderConfigurationError:
            # Propagate configuration problems (e.g., invalid API key)
            raise
        if not healthy:
            raise ApplicationError("LLM provider is unavailable.", code="llm_unhealthy", status_code=503)
        return {"status": "running"}

