from __future__ import annotations


class OllamaLLMClient:
    def __init__(self, host: str, model_name: str) -> None:
        self.host = host
        self.model_name = model_name
        self._client = None

    @property
    def client(self):
        if self._client is None:
            from ollama import AsyncClient

            self._client = AsyncClient(host=self.host)
        return self._client

    async def generate(self, prompt: str, system_prompt: str | None = None) -> str:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        response = await self.client.chat(model=self.model_name, messages=messages)
        if isinstance(response, dict):
            return response.get("message", {}).get("content", "")
        message = getattr(response, "message", None)
        if isinstance(message, dict):
            return message.get("content", "")
        return getattr(message, "content", "") if message else ""

