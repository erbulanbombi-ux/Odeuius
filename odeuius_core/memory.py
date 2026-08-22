from __future__ import annotations

import json
from pathlib import Path
import re
from typing import Any


class SessionMemory:
    """Append-only JSONL conversation storage with no external service."""

    def __init__(self, state_dir: Path, session: str) -> None:
        safe_session = re.sub(r"[^a-zA-Z0-9_.-]+", "_", session).strip(".") or "default"
        self.path = state_dir / "sessions" / f"{safe_session}.jsonl"
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def load(self, limit: int = 30) -> list[dict[str, Any]]:
        if not self.path.exists():
            return []
        records: list[dict[str, Any]] = []
        for line in self.path.read_text(encoding="utf-8").splitlines():
            try:
                records.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        return records[-limit:]

    def append(self, message: dict[str, Any]) -> None:
        with self.path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(message, ensure_ascii=False) + "\n")
