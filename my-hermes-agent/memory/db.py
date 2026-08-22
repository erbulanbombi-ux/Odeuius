from pathlib import Path
from typing import Any

import aiosqlite


class MemoryDatabase:
    def __init__(self, database_path: str = "odeuius.db") -> None:
        self.database_path = Path(database_path)

    async def initialize(self) -> None:
        async with aiosqlite.connect(self.database_path) as database:
            await database.execute(
                """
                CREATE TABLE IF NOT EXISTS messages (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id TEXT NOT NULL,
                    role TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

            await database.execute(
                """
                CREATE INDEX IF NOT EXISTS idx_messages_user_id
                ON messages(user_id)
                """
            )

            await database.commit()

    async def add_message(
        self,
        user_id: str,
        role: str,
        content: str
    ) -> None:
        async with aiosqlite.connect(self.database_path) as database:
            await database.execute(
                """
                INSERT INTO messages (user_id, role, content)
                VALUES (?, ?, ?)
                """,
                (user_id, role, content)
            )

            await database.commit()

    async def get_recent_messages(
        self,
        user_id: str,
        limit: int = 20
    ) -> list[dict[str, Any]]:
        async with aiosqlite.connect(self.database_path) as database:
            database.row_factory = aiosqlite.Row

            cursor = await database.execute(
                """
                SELECT role, content, created_at
                FROM messages
                WHERE user_id = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (user_id, limit)
            )

            rows = await cursor.fetchall()

        rows.reverse()

        return [
            {
                "role": row["role"],
                "content": row["content"],
                "created_at": row["created_at"]
            }
            for row in rows
        ]

    async def clear_user_history(self, user_id: str) -> None:
        async with aiosqlite.connect(self.database_path) as database:
            await database.execute(
                """
                DELETE FROM messages
                WHERE user_id = ?
                """,
                (user_id,)
            )

            await database.commit()