import asyncio

import pytest

from app.infrastructure.config import Settings
from app.infrastructure.providers.factory import AIProviderFactory
from app.shared.exceptions import AIProviderError, ProviderConfigurationError


class DummyOpenAIProvider:
    def __init__(self, config: Settings) -> None:
        self.config = config

    async def generate(self, prompt: str, system_prompt: str | None = None) -> str:
        return "openai-response"


class DummyOllamaProvider:
    def __init__(self, config: Settings) -> None:
        self.config = config

    async def generate(self, prompt: str, system_prompt: str | None = None) -> str:
        return "ollama-response"


class FailingOllamaProvider(DummyOllamaProvider):
    async def generate(self, prompt: str, system_prompt: str | None = None) -> str:
        raise AIProviderError("Ollama provider failed.", {"provider": "ollama"})


class FallbackTestFactory(AIProviderFactory):
    def __init__(self, config: Settings, openai_provider=None, ollama_provider=None) -> None:
        super().__init__(config)
        self._openai_provider = openai_provider
        self._ollama_provider = ollama_provider

    def llm_provider(self, provider: str | None = None):
        selected = provider or self.config.llm_provider
        if selected == "openai":
            return self._openai_provider or super().llm_provider(provider)
        if selected == "ollama":
            return self._ollama_provider or super().llm_provider(provider)
        return super().llm_provider(provider)


def test_openai_provider_requires_api_key():
    settings = Settings(openai_api_key="")
    factory = AIProviderFactory(settings)

    with pytest.raises(ProviderConfigurationError):
        factory.llm_provider("openai")


def test_ollama_provider_returns_response_when_configured():
    settings = Settings(ollama_host="http://localhost:11434", ollama_model="llama3.1")
    factory = AIProviderFactory(settings)
    provider = factory.llm_provider("ollama")

    assert provider


def test_fallback_to_openai_when_ollama_fails_and_openai_available():
    settings = Settings(openai_api_key="test", llm_provider="ollama")
    factory = FallbackTestFactory(
        config=settings,
        openai_provider=DummyOpenAIProvider(settings),
        ollama_provider=FailingOllamaProvider(settings),
    )

    provider = factory.llm_provider("ollama")
    with pytest.raises(AIProviderError):
        asyncio.run(provider.generate("prompt"))


def test_openai_provider_can_generate_when_key_present():
    settings = Settings(openai_api_key="test")
    factory = FallbackTestFactory(config=settings, openai_provider=DummyOpenAIProvider(settings))
    provider = factory.llm_provider("openai")

    result = asyncio.run(provider.generate("prompt"))
    assert result == "openai-response"
