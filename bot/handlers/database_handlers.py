from __future__ import annotations

import logging
from pathlib import Path
from telegram import Update
from telegram.ext import ContextTypes

from ..db import UsersDB

logger = logging.getLogger(__name__)


async def send_users_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """ارسال فایل دیتابیس کاربران با دستور /sendusers"""
    db: UsersDB = context.bot_data["users_db"]
    db_path = db.db_path
    path = Path(db_path)
    
    logger.info(f"Looking for database at: {db_path}")

    if not path.exists():
        logger.error(f"Database file not found at: {db_path}")
        await update.message.reply_text("❌ دیتابیس کاربران یافت نشد.\nربات هنوز کاربری را ثبت نکرده است.")
        return

    try:
        await update.message.reply_document(
            document=open(db_path, "rb"), 
            filename=f"users_{Path(db_path).name}"
        )
        logger.info(f"Database file sent successfully: {db_path}")
    except Exception as e:
        logger.error(f"Error sending database file: {e}", exc_info=True)
        await update.message.reply_text(f"❌ خطا در ارسال فایل دیتابیس: {e}")