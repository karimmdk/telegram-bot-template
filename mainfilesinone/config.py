from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv


def _to_bool(v: str | None, default: bool = False) -> bool:
    if v is None:
        return default
    return str(v).strip().lower() in {"1", "true", "yes", "y", "on"}


@dataclass(frozen=True)
class Config:
    BOT_TOKEN: str
    PROXY_URL: str | None
    USE_WEBHOOK: bool
    WEBHOOK_URL: str | None
    WEBHOOK_SECRET_TOKEN: str | None
    USERS_DB_PATH: str
    HELP_FILE: str
    LOGS_DIR: str


def load_config() -> Config:
    project_root = Path(__file__).resolve().parent.parent  # .../basebot
    dotenv_path = project_root / ".env"

    # زیر Passenger حتماً با مسیر مطلق لود کن + override
    load_dotenv(dotenv_path=dotenv_path, override=True)

    bot_token = os.getenv("BOT_TOKEN", "").strip()
    if not bot_token:
        raise RuntimeError("BOT_TOKEN is missing in .env")

    proxy_url = os.getenv("PROXY_URL", "").strip() or None
    use_webhook = _to_bool(os.getenv("USE_WEBHOOK"), default=False)

    webhook_url = os.getenv("WEBHOOK_URL", "").strip() or None
    if use_webhook and not webhook_url:
        raise RuntimeError("USE_WEBHOOK=1 but WEBHOOK_URL is missing")

    webhook_secret = os.getenv("WEBHOOK_SECRET_TOKEN", "").strip() or None

    users_db = os.getenv("USERS_DB_PATH", "users.sqlite3").strip()
    help_file = os.getenv("HELP_FILE", "help.txt").strip()
    logs_dir = os.getenv("LOGS_DIR", "logs").strip()

    # مسیرهای نسبی را مطلق کن تا جای اشتباه ساخته نشود
    if not Path(users_db).is_absolute():
        users_db = str((project_root / users_db).resolve())
    if not Path(help_file).is_absolute():
        help_file = str((project_root / help_file).resolve())
    if not Path(logs_dir).is_absolute():
        logs_dir = str((project_root / logs_dir).resolve())

    return Config(
        BOT_TOKEN=bot_token,
        PROXY_URL=proxy_url,
        USE_WEBHOOK=use_webhook,
        WEBHOOK_URL=webhook_url,
        WEBHOOK_SECRET_TOKEN=webhook_secret,
        USERS_DB_PATH=users_db,
        HELP_FILE=help_file,
        LOGS_DIR=logs_dir,
    )