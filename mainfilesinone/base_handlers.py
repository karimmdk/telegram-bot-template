from __future__ import annotations

import logging
from io import BytesIO
from pathlib import Path
from telegram import Update
from telegram.ext import ContextTypes

from ..db import UsersDB

logger = logging.getLogger(__name__)


async def track_user(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """ردگیری کاربر در دیتابیس (نباید هیچ‌وقت باعث fail شدن پاسخ‌دهی شود)"""
    user = update.effective_user
    if not user:
        return

    db: UsersDB = context.bot_data.get("users_db")
    if not db:
        logger.warning("users_db is missing in bot_data")
        return

    try:
        db.upsert_user(user)
    except Exception as e:
        # خیلی مهم: اینجا نباید raise کنیم، وگرنه بقیه هندلرها هم به مشکل می‌خورند
        logger.error(f"track_user failed: {e}", exc_info=True)


async def start_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message:
        await update.message.reply_text("سلام! ربات آنلاین است ✅\n/help را بزن.")
    else:
        logger.warning("start_cmd called without update.message")


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    help_file: str = context.bot_data["help_file"]
    p = Path(help_file)

    logger.info(f"Looking for help file at: {help_file}")

    if not p.exists():
        logger.error(f"Help file not found at: {help_file}")
        p.parent.mkdir(parents=True, exist_ok=True)

        default_help = """🤖 ربات تلگرام - قالب پایه

📋 دستورات موجود:

/start - شروع کار با ربات
/help - نمایش این راهنما
/sendusers - دریافت فایل دیتابیس کاربران
/newcommand - دستور جدید تستی
/cmd1 - دستور شماره ۱
/cmd2 - دستور شماره ۲

📊 امکانات:
- ذخیره کاربران در دیتابیس
- پشتیبانی از Webhook و Polling
- ساختار ماژولار برای توسعه
- مدیریت خطاها

🛠️ توسعه:
برای اضافه کردن دستورات جدید، فایل custom_handlers.py را ویرایش کنید."""
        try:
            p.write_text(default_help, encoding="utf-8")
            logger.info(f"Created default help file at: {help_file}")
        except Exception as e:
            logger.error(f"Failed to create help file: {e}", exc_info=True)
            if update.message:
                await update.message.reply_text(default_help)
            return

    try:
        text = p.read_text(encoding="utf-8", errors="replace")
        if update.message:
            if len(text) <= 4000:
                await update.message.reply_text(text)
                return

            bio = BytesIO(text.encode("utf-8"))
            bio.name = "help.txt"
            await update.message.reply_document(document=bio, caption="راهنما")
            logger.info("Help file sent successfully")
    except Exception as e:
        logger.error(f"Error reading help file: {e}", exc_info=True)
        if update.message:
            await update.message.reply_text(f"خطا در خواندن فایل راهنما: {e}")


async def echo_text(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    if update.message and update.message.text:
        await update.message.reply_text(f"گفتی: {update.message.text}")
