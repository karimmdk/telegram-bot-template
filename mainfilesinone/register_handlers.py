from __future__ import annotations

import logging
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

from .config import Config
from .db import UsersDB

from .handlers.base_handlers import track_user, start_cmd, help_cmd, echo_text
from .handlers.database_handlers import send_users_cmd
from .handlers.custom_handlers import my_command, command1, command2


async def _on_error(update: object, context: ContextTypes.DEFAULT_TYPE) -> None:
    logging.getLogger("telegram_bot.errors").error(
        "Unhandled exception while processing an update",
        exc_info=context.error,
    )


def setup_app(app: Application, cfg: Config) -> None:
    """
    کارهای مشترک بین polling و webhook:
    - error handler
    - init DB و bot_data
    """
    app.add_error_handler(_on_error)

    users_db = UsersDB(cfg.USERS_DB_PATH)
    users_db.init()

    app.bot_data["users_db"] = users_db
    app.bot_data["help_file"] = cfg.HELP_FILE
    app.bot_data["config"] = cfg


def register_handlers(app: Application) -> None:
    """
    فقط ثبت handler ها. هر دستور جدید را فقط همین‌جا اضافه کن.
    (setup_app باید قبلش صدا زده شود)
    """
    logger = logging.getLogger("telegram_bot.handlers")

    # گروه 1: دستورات
    app.add_handler(CommandHandler("start", start_cmd), group=1)
    app.add_handler(CommandHandler("help", help_cmd), group=1)
    app.add_handler(CommandHandler("sendusers", send_users_cmd), group=1)

    app.add_handler(CommandHandler("newcommand", my_command), group=1)
    app.add_handler(CommandHandler("cmd1", command1), group=1)
    app.add_handler(CommandHandler("cmd2", command2), group=1)

    # گروه 2: متن‌های معمولی
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, echo_text), group=2)

    # گروه 99: آخر از همه (برای جلوگیری از گیر کردن پاسخ‌دهی)
    app.add_handler(MessageHandler(filters.ALL, track_user), group=99)

    logger.info("All handlers registered successfully")
