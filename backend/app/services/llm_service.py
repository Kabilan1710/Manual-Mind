from __future__ import annotations

from typing import Literal

from app.core.config import settings
from app.core.logger import get_logger
from app.utils.errors import LLMConfigurationError

from llm.ollama_client import OllamaLLMClient
from llm.openai_client import OpenAILLMClient


logger = get_logger("llm_service")
Provider = Literal["openai", "ollama"]


class LLMService:
    def __init__(self) -> None:
        self._openai_client: OpenAILLMClient | None = None
        self._ollama_client: OllamaLLMClient | None = None

    def _get_openai_client(self, model_name: str | None = None) -> OpenAILLMClient:
        if not settings.openai_api_key:
            raise LLMConfigurationError("OPENAI_API_KEY is required for the OpenAI provider.")
        if self._openai_client is None or model_name:
            self._openai_client = OpenAILLMClient(
                api_key=settings.openai_api_key,
                model_name=model_name or settings.model_name,
                temperature=settings.llm_temperature,
            )
        return self._openai_client

    def _get_ollama_client(self, model_name: str | None = None) -> OllamaLLMClient:
        if self._ollama_client is None or model_name:
            self._ollama_client = OllamaLLMClient(
                host=settings.ollama_host,
                model_name=model_name or settings.ollama_model,
            )
        return self._ollama_client

    async def generate(
        self,
        prompt: str,
        provider: Provider | None = None,
        model_name: str | None = None,
        system_prompt: str | None = None,
    ) -> str:
        selected_provider = (provider or settings.llm_provider).lower()
        logger.info("llm_generate provider=%s", selected_provider)

        if selected_provider == "openai":
            return await self._get_openai_client(model_name).generate(
                prompt=prompt,
                system_prompt=system_prompt,
            )
        if selected_provider == "ollama":
            return await self._get_ollama_client(model_name).generate(
                prompt=prompt,
                system_prompt=system_prompt,
            )

        raise LLMConfigurationError(f"Unsupported LLM provider: {selected_provider}")


def get_llm_service() -> LLMService:
    return LLMService()

