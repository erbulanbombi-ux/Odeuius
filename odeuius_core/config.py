from __future__ import annotations

from dataclasses import dataclass
import os
from pathlib import Path


def _load_dotenv(path: Path) -> None:
    """Load simple KEY=VALUE entries without overriding the process environment."""
    if not path.is_file():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key, value = key.strip(), value.strip()
        if not key or key in os.environ:
            continue
        if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
            value = value[1:-1]
        os.environ[key] = value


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
        _load_dotenv(root / ".env")
        return cls(
            api_key=os.getenv("ODEUIUS_API_KEY") or os.getenv("OPENAI_API_KEY"),
            model=os.getenv("ODEUIUS_MODEL", "gpt-4o-mini"),
            base_url=os.getenv("ODEUIUS_BASE_URL", "https://api.openai.com/v1").rstrip("/"),
            workspace=root,
            state_dir=root / ".odeuius",
            allow_commands=allow_commands,
        )
