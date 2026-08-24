from typing import Any

from openai import AsyncOpenAI


class LLMProvider:
    def __init__(
        self,
        api_key: str,
        base_url: str,
        model_name: str
    ) -> None:
        self.model_name = model_name

        self.client = AsyncOpenAI(
            api_key=api_key,
            base_url=base_url.rstrip("/")
        )

    async def chat(
        self,
        messages: list[dict[str, Any]],
        tools: list[dict[str, Any]] | None = None
    ):
        kwargs: dict[str, Any] = {
            "model": self.model_name,
            "messages": messages,
            "temperature": 0.2
        }

        if tools:
            kwargs["tools"] = tools
            kwargs["tool_choice"] = "auto"

        return await self.client.chat.completions.create(
            **kwargs
        )