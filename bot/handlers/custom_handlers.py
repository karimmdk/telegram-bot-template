# این فایل برای اضافه کردن هندلرهای سفارشی ربات جدید است
# می‌توانید هندلرهای خود را اینجا اضافه کنید

from telegram import Update
from telegram.ext import ContextTypes

async def my_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("دستور جدید!")

async def command1(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("دستور جدید!")

async def command2(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("دستور جدید!")
