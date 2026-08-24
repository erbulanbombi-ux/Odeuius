import asyncio

from telegram import Update
from telegram.constants import ChatAction
from telegram.ext import (
    Application,
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters
)


class TelegramBot:
    def __init__(
        self,
        token: str,
        allowed_user_id: int,
        agent
    ) -> None:
        self.token = token
        self.allowed_user_id = allowed_user_id
        self.agent = agent
        self.application: Application | None = None

    def is_allowed(self, update: Update) -> bool:
        if update.effective_user is None:
            return False

        return update.effective_user.id == self.allowed_user_id

    async def start(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if not self.is_allowed(update):
            return

        if update.message is None:
            return

        await update.message.reply_text(
            "ODEUIUS is online."
        )

    async def reset(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if not self.is_allowed(update):
            return

        if update.message is None:
            return

        user_id = str(update.effective_user.id)

        await self.agent.database.clear_user_history(
            user_id
        )

        await update.message.reply_text(
            "Conversation history has been cleared."
        )

    async def handle_message(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        if not self.is_allowed(update):
            return

        if update.message is None:
            return

        if not update.message.text:
            return

        user_id = str(update.effective_user.id)
        user_message = update.message.text.strip()

        if not user_message:
            return

        await update.message.chat.send_action(
            ChatAction.TYPING
        )

        try:
            answer = await self.agent.run(
                user_id=user_id,
                user_message=user_message
            )

            if len(answer) <= 4096:
                await update.message.reply_text(
                    answer
                )
                return

            for start in range(0, len(answer), 4096):
                chunk = answer[start:start + 4096]

                await update.message.reply_text(
                    chunk
                )

        except Exception as exc:
            await update.message.reply_text(
                f"Agent error: {type(exc).__name__}: {exc}"
            )

    async def handle_unknown_user(
        self,
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
    ) -> None:
        return

    def build_application(self) -> Application:
        application = (
            ApplicationBuilder()
            .token(self.token)
            .build()
        )

        application.add_handler(
            CommandHandler(
                "start",
                self.start
            )
        )

        application.add_handler(
            CommandHandler(
                "reset",
                self.reset
            )
        )

        application.add_handler(
            MessageHandler(
                filters.TEXT & ~filters.COMMAND,
                self.handle_message
            )
        )

        application.add_handler(
            MessageHandler(
                filters.ALL,
                self.handle_unknown_user
            )
        )

        self.application = application

        return application

    async def run(self) -> None:
        application = self.build_application()
        await application.initialize()
        await application.start()
        if application.updater is None:
            raise RuntimeError("Telegram updater is unavailable")
        await application.updater.start_polling(
            allowed_updates=Update.ALL_TYPES
        )
        try:
            await asyncio.Event().wait()
        finally:
            await application.updater.stop()
            await application.stop()
            await application.shutdown()