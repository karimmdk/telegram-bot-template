from __future__ import annotations

import os
import json
import asyncio
import sys
from pathlib import Path

from dotenv import load_dotenv
from telegram.ext import Application

# اضافه کردن پوشه bot به مسیر
here = Path(__file__).resolve().parent
bot_path = here / "bot"
if str(bot_path) not in sys.path:
    sys.path.insert(0, str(bot_path))

from config import Config

def load_env_force() -> None:
    """بارگذاری اجباری .env"""
    dotenv_path = here / ".env"
    if not dotenv_path.exists():
        dotenv_path = here.parent / ".env"
    
    load_dotenv(dotenv_path=dotenv_path, override=True)

def to_bool(v: str | None) -> bool:
    """تبدیل به boolean"""
    if not v:
        return False
    return v.strip().lower() in {"1", "true", "yes", "y", "on"}

async def set_webhook_from_config(cfg: Config) -> None:
    """
    تنظیم یا حذف وبهوک بر اساس Config
    قابل استفاده از طریق run.py
    """
    token = cfg.BOT_TOKEN
    use_webhook = cfg.USE_WEBHOOK
    webhook_url = cfg.WEBHOOK_URL
    secret = cfg.WEBHOOK_SECRET_TOKEN
    proxy_url = cfg.PROXY_URL

    if not token:
        raise RuntimeError("BOT_TOKEN is missing")

    # ساخت Application با builder
    builder = Application.builder().token(token)
    
    if proxy_url:
        builder = builder.proxy(proxy_url).get_updates_proxy(proxy_url)
        print(f"📡 Using proxy: {proxy_url}")
    
    app = builder.build()
    
    # گرفتن bot از application
    bot = app.bot

    if use_webhook:
        if not webhook_url:
            raise RuntimeError("USE_WEBHOOK=1 but WEBHOOK_URL is missing")

        res = await bot.set_webhook(
            url=webhook_url,
            secret_token=secret,
            drop_pending_updates=True,
        )
        print(f"✅ وبهوک تنظیم شد: {webhook_url}")
        print("setWebhook:", res)
    else:
        res = await bot.delete_webhook(drop_pending_updates=True)
        print("✅ وبهوک حذف شد (حالت پولینگ)")
        print("deleteWebhook:", res)

    info = await bot.get_webhook_info()
    print("\n📊 وضعیت فعلی وبهوک:")
    print(json.dumps(info.to_dict(), ensure_ascii=False, indent=2))

async def main() -> None:
    """تابع اصلی برای اجرای دستی فایل"""
    load_env_force()
    
    # لود config از پکیج bot
    from config import load_config
    cfg = load_config()
    
    await set_webhook_from_config(cfg)

if __name__ == "__main__":
    asyncio.run(main())