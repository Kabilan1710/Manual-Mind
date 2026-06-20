from __future__ import annotations


class OpenAILLMClient:
    def __init__(self, api_key: str, model_name: str, temperature: float = 0.2) -> None:
        if not api_key:
            raise ValueError("api_key is required for OpenAI.")
        self.api_key = api_key
        self.model_name = model_name
        self.temperature = temperature
        self._client = None

    @property
    def client(self):
        if self._client is None:
            from openai import AsyncOpenAI

            self._client = AsyncOpenAI(api_key=self.api_key)
        return self._client

    async def generate(self, prompt: str, system_prompt: str | None = None) -> str:
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        response = await self.client.chat.completions.create(
            model=self.model_name,
            messages=messages,
            temperature=self.temperature,
        )
        return response.choices[0].message.content or ""

