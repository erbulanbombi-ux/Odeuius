from pathlib import Path


class FileMemory:
    def __init__(
        self,
        user_file: str = "USER.md",
        memory_file: str = "MEMORY.md"
    ) -> None:
        self.user_path = Path(user_file)
        self.memory_path = Path(memory_file)

    async def read_file(self, path: Path) -> str:
        if not path.exists():
            return ""

        return await self._read_text(path)

    async def _read_text(self, path: Path) -> str:
        import asyncio

        return await asyncio.to_thread(
            path.read_text,
            encoding="utf-8"
        )

    async def get_user_context(self) -> str:
        content = await self.read_file(self.user_path)

        if not content:
            return "No user profile is available."

        return content

    async def get_memory_context(self) -> str:
        content = await self.read_file(self.memory_path)

        if not content:
            return "No persistent memory is available."

        return content

    async def build_system_context(self) -> str:
        user_context = await self.get_user_context()
        memory_context = await self.get_memory_context()

        return (
            "You are ODEUIUS, an autonomous AI agent built around a "
            "ReAct-style architecture.\n\n"
            "Your job is to understand the user's request, reason about "
            "what needs to be done, use available tools when required, "
            "and provide a useful final answer.\n\n"
            "You have access to persistent user context and memory.\n\n"
            "USER PROFILE:\n"
            f"{user_context}\n\n"
            "PERSISTENT MEMORY:\n"
            f"{memory_context}\n\n"
            "Operational rules:\n"
            "Be truthful.\n"
            "Do not claim that an action succeeded if it did not.\n"
            "Use tools only when necessary.\n"
            "Prefer completing the user's task over explaining how you "
            "would complete it.\n"
            "Keep the final answer clear and practical."
        )