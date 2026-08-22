import json
from typing import Any

from memory.db import MemoryDatabase
from memory.file_memory import FileMemory
from skills.base_tool import BaseTool


class Agent:
    def __init__(
        self,
        llm_provider,
        file_memory: FileMemory,
        database: MemoryDatabase,
        tools: list[BaseTool] | None = None,
        max_iterations: int = 8
    ) -> None:
        self.llm_provider = llm_provider
        self.file_memory = file_memory
        self.database = database
        self.tools = {
            tool.name: tool
            for tool in (tools or [])
        }
        self.max_iterations = max_iterations

    def get_tool_schemas(self) -> list[dict[str, Any]]:
        return [
            tool.openai_schema()
            for tool in self.tools.values()
        ]

    async def build_messages(
        self,
        user_id: str,
        user_message: str
    ) -> list[dict[str, Any]]:
        system_context = (
            await self.file_memory.build_system_context()
        )

        history = await self.database.get_recent_messages(
            user_id=user_id,
            limit=20
        )

        messages: list[dict[str, Any]] = [
            {
                "role": "system",
                "content": system_context
            }
        ]

        for message in history:
            messages.append(
                {
                    "role": message["role"],
                    "content": message["content"]
                }
            )

        messages.append(
            {
                "role": "user",
                "content": user_message
            }
        )

        return messages

    async def run(
        self,
        user_id: str,
        user_message: str
    ) -> str:
        messages = await self.build_messages(
            user_id=user_id,
            user_message=user_message
        )

        await self.database.add_message(
            user_id=user_id,
            role="user",
            content=user_message
        )

        tool_schemas = self.get_tool_schemas()

        for _ in range(self.max_iterations):
            response = await self.llm_provider.chat(
                messages=messages,
                tools=tool_schemas
            )

            choice = response.choices[0]
            assistant_message = choice.message

            assistant_content = assistant_message.content

            assistant_record: dict[str, Any] = {
                "role": "assistant",
                "content": assistant_content or ""
            }

            if assistant_message.tool_calls:
                assistant_record["tool_calls"] = [
                    {
                        "id": tool_call.id,
                        "type": tool_call.type,
                        "function": {
                            "name": tool_call.function.name,
                            "arguments": tool_call.function.arguments,
                        },
                    }
                    for tool_call in assistant_message.tool_calls
                ]
            messages.append(assistant_record)

            if not assistant_message.tool_calls:
                final_answer = (
                    assistant_content
                    if assistant_content
                    else "I could not produce a final answer."
                )

                await self.database.add_message(
                    user_id=user_id,
                    role="assistant",
                    content=final_answer
                )

                return final_answer

            for tool_call in assistant_message.tool_calls:
                tool_name = tool_call.function.name
                raw_arguments = tool_call.function.arguments

                tool = self.tools.get(tool_name)

                if tool is None:
                    tool_result = (
                        f"Unknown tool: {tool_name}"
                    )
                else:
                    try:
                        arguments = json.loads(raw_arguments)

                        if not isinstance(arguments, dict):
                            raise ValueError(
                                "Tool arguments must be a JSON object"
                            )

                        tool_result = await tool.execute(
                            arguments
                        )

                    except Exception as exc:
                        tool_result = (
                            f"Tool execution error: "
                            f"{type(exc).__name__}: {exc}"
                        )

                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tool_call.id,
                        "content": tool_result
                    }
                )

        final_answer = (
            "The agent reached the maximum number of reasoning steps."
        )

        await self.database.add_message(
            user_id=user_id,
            role="assistant",
            content=final_answer
        )

        return final_answer
