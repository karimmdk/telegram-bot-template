from __future__ import annotations

import logging
from pathlib import Path

from telegram.ext import Application

from .config import Config
from .register_handlers import setup_app, register_handlers


def build_application(cfg: Config) -> Application:
    logger = logging.getLogger("telegram_bot.app_builder")
    logger.info("Building Telegram application...")

    builder = Application.builder().token(cfg.BOT_TOKEN)

    # Proxy
    if cfg.PROXY_URL:
        builder = builder.proxy(cfg.PROXY_URL).get_updates_proxy(cfg.PROXY_URL)
        logger.info(f"Using proxy: {cfg.PROXY_URL}")

    app = builder.build()

    # فقط مسیر DB را بساز، init داخل setup_app انجام می‌شود
    db_path = Path(cfg.USERS_DB_PATH)
    db_path.parent.mkdir(parents=True, exist_ok=True)

    setup_app(app, cfg)
    register_handlers(app)

    logger.info("Application built successfully")
    return app
