from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    """Runtime configuration read only from explicit environment variables."""

    api_key: str | None
    model: str
    base_url: str
    workspace: Path
    state_dir: Path
    allow_commands: bool

    @classmethod
    def from_environment(cls, workspace: Path | None = None, *, allow_commands: bool = False) -> "Settings":
        root = (workspace or Path.cwd()).resolve()
        return cls(
            api_key=os.getenv("ODEUIUS_API_KEY") or os.getenv("OPENAI_API_KEY"),
            model=os.getenv("ODEUIUS_MODEL", "gpt-4o-mini"),
            base_url=os.getenv("ODEUIUS_BASE_URL", "https://api.openai.com/v1").rstrip("/"),
            workspace=root,
            state_dir=root / ".odeuius",
            allow_commands=allow_commands,
        )
