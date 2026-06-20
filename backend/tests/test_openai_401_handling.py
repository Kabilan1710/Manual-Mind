import asyncio

from app.infrastructure.config import Settings
from app.infrastructure.providers.factory import AIProviderFactory
from app.shared.exceptions import ProviderConfigurationError, AIProviderError


class MockOpenAIProvider:
    def __init__(self, config: Settings) -> None:
        self.config = config

    async def generate(self, prompt: str, system_prompt: str | None = None) -> str:
        raise Exception("HTTP 401 Unauthorized: invalid_api_key")


class MockOllamaProvider:
    def __init__(self, config: Settings) -> None:
        self.config = config

    async def generate(self, prompt: str, system_prompt: str | None = None) -> str:
        raise AIProviderError("Ollama provider failed.", {"provider": "ollama"})


class TestFactory(AIProviderFactory):
    def __init__(self, config: Settings, openai_provider=None, ollama_provider=None) -> None:
        super().__init__(config)
        self._openai_provider = openai_provider
        self._ollama_provider = ollama_provider

    def llm_provider(self, provider: str | None = None):
        selected = provider or self.config.llm_provider
        if selected == "openai":
            return self._openai_provider or super().llm_provider(provider)
        if selected == "ollama":
            # If both a mock ollama and mock openai provider are provided, return a FallbackLLMProvider
            if self._ollama_provider and self._openai_provider:
                from app.infrastructure.providers.llm import FallbackLLMProvider

                return FallbackLLMProvider(primary=self._ollama_provider, fallback=self._openai_provider)
            return self._ollama_provider or super().llm_provider(provider)
        return super().llm_provider(provider)


def test_openai_401_bubbles_up():
    settings = Settings(openai_api_key="test", llm_provider="ollama")
    factory = TestFactory(config=settings, openai_provider=MockOpenAIProvider(settings), ollama_provider=MockOllamaProvider(settings))

    provider = factory.llm_provider("ollama")

    try:
        asyncio.run(provider.generate("prompt"))
        assert False, "expected ProviderConfigurationError"
    except ProviderConfigurationError:
        assert True
    except AIProviderError:
        assert False, "expected configuration error to bubble up, not generic AIProviderError"
