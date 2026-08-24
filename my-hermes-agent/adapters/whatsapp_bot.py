from typing import Awaitable, Callable


class WhatsAppBot:
    def __init__(
        self,
        agent,
        allowed_user_id: str | None = None
    ) -> None:
        self.agent = agent
        self.allowed_user_id = allowed_user_id

    async def handle_message(
        self,
        user_id: str,
        content: str
    ) -> str:
        if (
            self.allowed_user_id is not None
            and str(user_id) != str(self.allowed_user_id)
        ):
            return "Unauthorized."

        return await self.agent.run(
            user_id=str(user_id),
            user_message=content
        )

    async def process_webhook_event(
        self,
        event: dict,
        send_message: Callable[[str], Awaitable[None]]
    ) -> None:
        user_id = str(
            event.get("user_id", "")
        )

        content = str(
            event.get("content", "")
        )

        if not user_id or not content:
            return

        answer = await self.handle_message(
            user_id=user_id,
            content=content
        )

        await send_message(answer)