from __future__ import annotations

import asyncio

from app.infrastructure.config import Settings, settings
from app.infrastructure.logging import get_logger
from app.infrastructure.providers.protocols import LLMProvider
from app.shared.exceptions import AIProviderError, ProviderConfigurationError
from app.shared.utils.retry import retry_async
from app.shared.utils.timing import measure_time

from llm.ollama_client import OllamaLLMClient
from llm.openai_client import OpenAILLMClient


logger = get_logger("providers.llm")


class OpenAIProvider(LLMProvider):
    def __init__(self, config: Settings = settings) -> None:
        if not config.openai_api_key:
            raise ProviderConfigurationError("OPENAI_API_KEY is required for OpenAI.")
        self.config = config
        self.name = "openai"
        self.client = OpenAILLMClient(
            api_key=config.openai_api_key,
            model_name=config.model_name,
            temperature=config.llm_temperature,
        )

    async def generate(self, prompt: str, system_prompt: str | None = None) -> str:
        async def operation() -> str:
            with measure_time() as timer:
                response = await asyncio.wait_for(
                    self.client.generate(prompt=prompt, system_prompt=system_prompt),
                    timeout=self.config.llm_timeout_seconds,
                )
            logger.info("llm_completed", provider="openai", duration_ms=timer.duration_ms)
            return response

        try:
            return await retry_async(operation, attempts=self.config.llm_max_retries + 1)
        except ProviderConfigurationError:
            raise
        except Exception as exc:
            msg = str(exc) or ""
            if "401" in msg or "Unauthorized" in msg or "invalid_api_key" in msg.lower():
                logger.warning("openai_unauthorized", error=msg)
                raise ProviderConfigurationError("OPENAI_API_KEY is invalid or unauthorized.") from exc
            raise AIProviderError("OpenAI provider failed.", {"provider": "openai"}) from exc

    async def health_check(self) -> bool:
        try:
            # lightweight check: attempt a very short generation with a tight timeout
            await asyncio.wait_for(self.client.generate(prompt="ping", system_prompt=None), timeout=2)
            return True
        except ProviderConfigurationError:
            raise
        except Exception:
            return False


class OllamaProvider(LLMProvider):
    def __init__(self, config: Settings = settings) -> None:
        self.config = config
        self.name = "ollama"
        self.client = OllamaLLMClient(host=config.ollama_host, model_name=config.ollama_model)

    async def generate(self, prompt: str, system_prompt: str | None = None) -> str:
        async def operation() -> str:
            with measure_time() as timer:
                response = await asyncio.wait_for(
                    self.client.generate(prompt=prompt, system_prompt=system_prompt),
                    timeout=self.config.llm_timeout_seconds,
                )
            logger.info("llm_completed", provider="ollama", duration_ms=timer.duration_ms)
            return response

        try:
            return await retry_async(operation, attempts=self.config.llm_max_retries + 1)
        except Exception as exc:
            raise AIProviderError("Ollama provider failed.", {"provider": "ollama"}) from exc

    async def health_check(self) -> bool:
        try:
            await asyncio.wait_for(self.client.generate(prompt="ping", system_prompt=None), timeout=2)
            return True
        except Exception:
            return False


class FallbackLLMProvider(LLMProvider):
    def __init__(self, primary: LLMProvider, fallback: LLMProvider) -> None:
        self.primary = primary
        self.fallback = fallback
        self.name = f"{getattr(primary, 'name', 'primary')}+fallback"

    async def generate(self, prompt: str, system_prompt: str | None = None) -> str:
        try:
            return await self.primary.generate(prompt=prompt, system_prompt=system_prompt)
        except AIProviderError as exc:
            logger.warning(
                "llm_fallback_triggered",
                primary=getattr(self.primary, "name", "primary"),
                fallback=getattr(self.fallback, "name", "fallback"),
                error=str(exc),
            )
            try:
                return await self.fallback.generate(prompt=prompt, system_prompt=system_prompt)
            except ProviderConfigurationError:
                # Surface configuration errors (like invalid API key) directly
                raise
            except Exception as fallback_exc:
                msg = str(fallback_exc) or ""
                if "401" in msg or "Unauthorized" in msg or "invalid_api_key" in msg.lower():
                    logger.warning("fallback_unauthorized", error=msg)
                    raise ProviderConfigurationError("Fallback provider returned unauthorized error.") from fallback_exc
                raise AIProviderError(
                    "Both primary and fallback LLM providers failed.",
                    {
                        "primary": getattr(self.primary, "name", "primary"),
                        "fallback": getattr(self.fallback, "name", "fallback"),
                    },
                ) from fallback_exc
        except Exception as exc:
            raise AIProviderError(
                "Primary LLM provider failed.",
                {"provider": getattr(self.primary, "name", "primary")},
            ) from exc

    async def health_check(self) -> bool:
        # Try primary first; if it reports configuration issues, surface them.
        try:
            primary_ok = await self.primary.health_check()
            if primary_ok:
                return True
        except ProviderConfigurationError:
            # configuration issues should be propagated (e.g., invalid API key)
            raise
        except Exception:
            pass

        # Try fallback
        try:
            fallback_ok = await self.fallback.health_check()
            return bool(fallback_ok)
        except ProviderConfigurationError:
            raise
        except Exception:
            return False

