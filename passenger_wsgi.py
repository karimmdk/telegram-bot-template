from __future__ import annotations

import os
import sys
import traceback
from pathlib import Path

# تنظیم encoding پیش‌فرض به UTF-8
os.environ['PYTHONIOENCODING'] = 'utf-8'
os.environ['LC_ALL'] = 'C.UTF-8'
os.environ['LANG'] = 'C.UTF-8'

BASE_DIR = Path(__file__).resolve().parent
os.chdir(BASE_DIR)
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

try:
    from bot.config import load_config
    from bot.logging_config import setup_logging
    from bot.webhook_server import create_flask_app

    cfg = load_config()
    
    # راه‌اندازی لاگ‌گیری قبل از هر چیز
    logger = setup_logging(cfg)
    logger.info("=" * 50)
    logger.info("Starting Telegram Bot Application")
    logger.info("=" * 50)
    
    application = create_flask_app(cfg)
    logger.info("Flask application created successfully")

except Exception as e:
    # لاگ خطا در صورت عدم امکان راه‌اندازی
    error_msg = traceback.format_exc()
    
    # سعی کن لاگ کنی به فایل اگر ممکن باشد
    try:
        log_file = BASE_DIR / "logs" / "startup_error.log"
        log_file.parent.mkdir(exist_ok=True)
        with open(log_file, 'w', encoding='utf-8') as f:
            f.write(error_msg)
    except:
        pass
    
    # ایجاد اپلیکیشن Flask حداقلی برای نمایش خطا
    from flask import Flask, jsonify
    application = Flask(__name__)

    @application.get("/health")
    def health():
        return jsonify({
            "ok": False, 
            "error": "Application failed to start",
            "details": error_msg[-1000:]  # آخرین 1000 کاراکتر
        }), 500