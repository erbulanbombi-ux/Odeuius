import discord


class DiscordBot:
    def __init__(
        self,
        token: str,
        agent,
        allowed_user_id: int | None = None
    ) -> None:
        self.token = token
        self.agent = agent
        self.allowed_user_id = allowed_user_id

        intents = discord.Intents.default()
        intents.message_content = True
        self.client = discord.Client(intents=intents)
        self.client.event(self.on_ready)
        self.client.event(self.on_message)

    async def on_ready(self) -> None:
        if self.client.user is not None:
            print(f"Discord bot is online as {self.client.user}")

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

    async def on_message(self, message: discord.Message) -> None:
        if message.author.bot:
            return

        content = message.content.strip()

        if not content:
            return

        try:
            async with message.channel.typing():
                answer = await self.handle_message(
                    user_id=str(message.author.id),
                    content=content
                )

            for start in range(0, len(answer), 2000):
                await message.channel.send(answer[start:start + 2000])
        except Exception as exc:
            await message.channel.send(
                f"Agent error: {type(exc).__name__}: {exc}"
            )

    async def start(self) -> None:
        await self.client.start(self.token)
