from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from pathlib import Path


def _utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


class UsersDB:
    def __init__(self, db_path: str):
        self.db_path = str(Path(db_path))

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=30)
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA foreign_keys=ON;")
        return conn

    def init(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    username TEXT,
                    first_name TEXT,
                    last_name TEXT,
                    language_code TEXT,
                    is_bot INTEGER NOT NULL DEFAULT 0,
                    first_seen TEXT NOT NULL,
                    last_seen TEXT NOT NULL,
                    message_count INTEGER NOT NULL DEFAULT 0
                )
                """
            )

    # در تابع upsert_user
    def upsert_user(self, user) -> None:
        # user: SimpleNamespace یا شیء مشابه
        now = _utc_now_iso()
        
        # استخراج مقادیر با در نظر گرفتن missing attributes
        user_id = getattr(user, 'id', None)
        username = getattr(user, 'username', None)
        first_name = getattr(user, 'first_name', None)
        last_name = getattr(user, 'last_name', None)
        language_code = getattr(user, 'language_code', None)
        is_bot = getattr(user, 'is_bot', False)
        
        if user_id is None:
            return  # کاربر ID ندارد، ذخیره نکن
        
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO users (
                    user_id, username, first_name, last_name, language_code,
                    is_bot, first_seen, last_seen, message_count
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, 1)
                ON CONFLICT(user_id) DO UPDATE SET
                    username=excluded.username,
                    first_name=excluded.first_name,
                    last_name=excluded.last_name,
                    language_code=excluded.language_code,
                    is_bot=excluded.is_bot,
                    last_seen=excluded.last_seen,
                    message_count=users.message_count + 1
                """,
                (
                    user_id,
                    username,
                    first_name,
                    last_name,
                    language_code,
                    1 if is_bot else 0,
                    now,
                    now,
                ),
            )
