import asyncio

from adapters.telegram_bot import TelegramBot
from config import settings
from core.agent import Agent
from core.llm_provider import LLMProvider
from memory.db import MemoryDatabase
from memory.file_memory import FileMemory
from skills.execute_code import ExecuteCodeTool
from telegram.error import InvalidToken


async def create_agent() -> Agent:
    database = MemoryDatabase()
    await database.initialize()

    file_memory = FileMemory(
        user_file="USER.md",
        memory_file="MEMORY.md"
    )

    llm_provider = LLMProvider(
        api_key=settings.openai_api_key,
        base_url=settings.openai_base_url,
        model_name=settings.model_name
    )

    tools = [
        ExecuteCodeTool()
    ]

    return Agent(
        llm_provider=llm_provider,
        file_memory=file_memory,
        database=database,
        tools=tools,
        max_iterations=8
    )


async def main() -> None:
    agent = await create_agent()

    bot = TelegramBot(
        token=settings.telegram_bot_token,
        allowed_user_id=settings.allowed_user_id,
        agent=agent
    )

    await bot.run()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except InvalidToken as exc:
        raise RuntimeError(
            "Telegram rejected TELEGRAM_BOT_TOKEN. Update the root .env file with the current BotFather token."
        ) from exc
