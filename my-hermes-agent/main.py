import asyncio

from adapters.discord_bot import DiscordBot
from adapters.telegram_bot import TelegramBot
from config import settings
from core.agent import Agent
from core.llm_provider import LLMProvider
from memory.db import MemoryDatabase
from memory.file_memory import FileMemory
from skills.execute_code import ExecuteCodeTool


async def initialize() -> tuple[
    Agent,
    MemoryDatabase
]:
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

    agent = Agent(
        llm_provider=llm_provider,
        file_memory=file_memory,
        database=database,
        tools=tools,
        max_iterations=8
    )

    return agent, database


async def main() -> None:
    agent, database = await initialize()

    telegram_bot = TelegramBot(
        token=settings.telegram_bot_token,
        allowed_user_id=settings.allowed_user_id,
        agent=agent
    )

    discord_bot = DiscordBot(
        token=settings.discord_bot_token,
        allowed_user_id=settings.discord_allowed_user_id,
        agent=agent
    )

    telegram_application = telegram_bot.build_application()

    await telegram_application.initialize()
    await telegram_application.start()

    if telegram_application.updater is None:
        raise RuntimeError("Telegram updater is not available")

    await telegram_application.updater.start_polling()
    print("Telegram bot is online.")

    try:
        await discord_bot.start()
    finally:
        await telegram_application.updater.stop()
        await telegram_application.stop()
        await telegram_application.shutdown()


if __name__ == "__main__":
    asyncio.run(main())
