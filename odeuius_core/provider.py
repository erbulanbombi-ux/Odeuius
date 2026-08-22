from __future__ import annotations

import json
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


class OpenAICompatibleProvider:
    """Small dependency-free client for OpenAI-compatible chat endpoints."""

    def __init__(self, *, api_key: str | None, base_url: str, model: str) -> None:
        self.api_key, self.base_url, self.model = api_key, base_url, model

    def complete(self, messages: list[dict[str, Any]], tools: list[dict[str, Any]]) -> dict[str, Any]:
        if not self.api_key:
            raise RuntimeError("Set ODEUIUS_API_KEY (or OPENAI_API_KEY) before starting a model session.")
        payload = json.dumps({"model": self.model, "messages": messages, "tools": tools, "tool_choice": "auto"}).encode("utf-8")
        request = Request(
            f"{self.base_url}/chat/completions",
            data=payload,
            method="POST",
            headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
        )
        try:
            with urlopen(request, timeout=90) as response:
                data = json.loads(response.read().decode("utf-8"))
                return data["choices"][0]["message"]
        except HTTPError as error:
            details = error.read().decode("utf-8", "replace")[:500]
            raise RuntimeError(f"Provider returned HTTP {error.code}: {details}") from error
        except URLError as error:
            raise RuntimeError(f"Could not reach model provider: {error.reason}") from error
        except (json.JSONDecodeError, KeyError, IndexError, TypeError) as error:
            raise RuntimeError("Provider returned an invalid chat-completions response.") from error
