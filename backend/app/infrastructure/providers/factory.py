from __future__ import annotations

from app.infrastructure.config import Settings, settings
from app.infrastructure.providers.embeddings import SentenceTransformerEmbeddingProvider
from app.infrastructure.providers.llm import FallbackLLMProvider, OllamaProvider, OpenAIProvider
from app.infrastructure.providers.protocols import EmbeddingProvider, LLMProvider, VectorProvider
from app.shared.exceptions import ProviderConfigurationError


class AIProviderFactory:
    """Factory for replaceable AI providers."""

    def __init__(self, config: Settings = settings) -> None:
        self.config = config

    def embedding_provider(self) -> EmbeddingProvider:
        if self.config.embedding_provider == "sentence_transformers":
            return SentenceTransformerEmbeddingProvider(self.config)
        raise ProviderConfigurationError(
            f"Unsupported embedding provider: {self.config.embedding_provider}"
        )

    def llm_provider(self, provider: str | None = None) -> LLMProvider:
        selected = provider or self.config.llm_provider
        explicit_openai_requested = provider == "openai"

        if selected == "openai":
            if self.config.openai_api_key:
                return OpenAIProvider(self.config)
            if explicit_openai_requested:
                raise ProviderConfigurationError("OPENAI_API_KEY is required for OpenAI.")
            if self.config.ollama_host and self.config.ollama_model:
                return OllamaProvider(self.config)
            raise ProviderConfigurationError(
                "OPENAI_API_KEY is required for OpenAI, and no Ollama configuration is available."
            )

        if selected == "ollama":
            primary = OllamaProvider(self.config)
            if self.config.openai_api_key:
                fallback = OpenAIProvider(self.config)
                return FallbackLLMProvider(primary=primary, fallback=fallback)
            return primary

        raise ProviderConfigurationError(f"Unsupported LLM provider: {selected}")

    def vector_provider(self) -> VectorProvider:
        from app.domains.vectorstore.providers.faiss_store import FAISSVectorStoreProvider

        if self.config.vector_provider == "faiss":
            return FAISSVectorStoreProvider(self.config)
        raise ProviderConfigurationError(
            f"Unsupported vector provider: {self.config.vector_provider}"
        )

