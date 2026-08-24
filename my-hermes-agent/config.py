import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


load_dotenv(Path(__file__).resolve().parents[1] / ".env")


def require_environment_variable(name: str) -> str:
    value = os.getenv(name)

    if value is None:
        raise RuntimeError(f"Environment variable {name} is not configured")

    value = value.strip()

    if not value:
        raise RuntimeError(f"Environment variable {name} is empty")

    return value


def optional_environment_variable(name: str, default: str) -> str:
    value = os.getenv(name)

    if value is None:
        return default

    value = value.strip()

    return value if value else default


@dataclass(frozen=True)
class Settings:
    telegram_bot_token: str
    discord_bot_token: str
    openai_api_key: str
    openai_base_url: str
    model_name: str
    allowed_user_id: int
    discord_allowed_user_id: int

    @classmethod
    def from_environment(cls) -> "Settings":
        telegram_bot_token = require_environment_variable(
            "TELEGRAM_BOT_TOKEN"
        )

        discord_bot_token = optional_environment_variable(
            "DISCORD_BOT_TOKEN",
            ""
        )

        openai_api_key = (
            os.getenv("OPENAI_API_KEY")
            or os.getenv("ODEUIUS_API_KEY")
            or ""
        ).strip()
        if not openai_api_key:
            raise RuntimeError(
                "OPENAI_API_KEY or ODEUIUS_API_KEY is not configured"
            )

        openai_base_url = optional_environment_variable(
            "OPENAI_BASE_URL",
            os.getenv("ODEUIUS_BASE_URL", "https://api.openai.com/v1")
        )

        model_name = optional_environment_variable(
            "MODEL_NAME",
            os.getenv("ODEUIUS_MODEL", "gpt-4o-mini")
        )

        allowed_user_id_text = require_environment_variable(
            "ALLOWED_USER_ID"
        )

        try:
            allowed_user_id = int(allowed_user_id_text)
        except ValueError as exc:
            raise RuntimeError(
                "ALLOWED_USER_ID must be an integer"
            ) from exc

        discord_allowed_user_id_text = optional_environment_variable(
            "DISCORD_ALLOWED_USER_ID",
            allowed_user_id_text
        )

        try:
            discord_allowed_user_id = int(discord_allowed_user_id_text)
        except ValueError as exc:
            raise RuntimeError(
                "DISCORD_ALLOWED_USER_ID must be an integer"
            ) from exc

        return cls(
            telegram_bot_token=telegram_bot_token,
            discord_bot_token=discord_bot_token,
            openai_api_key=openai_api_key,
            openai_base_url=openai_base_url,
            model_name=model_name,
            allowed_user_id=allowed_user_id,
            discord_allowed_user_id=discord_allowed_user_id
        )


settings = Settings.from_environment()
