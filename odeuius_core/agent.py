from __future__ import annotations

import json
from typing import Callable

from .config import Settings
from .memory import SessionMemory
from .provider import OpenAICompatibleProvider
from .tools import TOOL_DEFINITIONS, WorkspaceTools

SYSTEM_PROMPT = """You are Odeuius, a careful local coding assistant. Explain intended changes before tool use. Keep all paths within the workspace. Never claim an action succeeded unless a tool result confirms it. Prefer small, reversible changes."""


class OdeuiusAgent:
    def __init__(self, settings: Settings, session: str = "default", approve: Callable[[str], bool] | None = None) -> None:
        self.memory = SessionMemory(settings.state_dir, session)
        self.provider = OpenAICompatibleProvider(api_key=settings.api_key, base_url=settings.base_url, model=settings.model)
        self.tools = WorkspaceTools(settings.workspace, allow_commands=settings.allow_commands, approve=approve or (lambda _: False))

    def ask(self, text: str) -> str:
        messages = [{"role": "system", "content": SYSTEM_PROMPT}, *self.memory.load(), {"role": "user", "content": text}]
        self.memory.append({"role": "user", "content": text})
        for _ in range(8):
            reply = self.provider.complete(messages, TOOL_DEFINITIONS)
            messages.append(reply)
            calls = reply.get("tool_calls") or []
            if not calls:
                answer = reply.get("content") or "Model returned an empty response."
                self.memory.append({"role": "assistant", "content": answer})
                return answer
            self.memory.append(reply)
            for call in calls:
                function = call.get("function") or {}
                name = function.get("name")
                if not name or not call.get("id"):
                    messages.append({"role": "tool", "tool_call_id": call.get("id", "invalid"), "content": "Invalid tool call returned by the model."})
                    continue
                try:
                    arguments = json.loads(function.get("arguments", "{}"))
                except (json.JSONDecodeError, TypeError):
                    arguments = {}
                if not isinstance(arguments, dict):
                    arguments = {}
                output = self.tools.call(name, arguments)
                messages.append({"role": "tool", "tool_call_id": call["id"], "content": output})
                self.memory.append({"role": "tool", "tool_call_id": call["id"], "content": output})
        return "Stopped after eight tool calls; please review the intermediate results."
