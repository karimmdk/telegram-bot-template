from __future__ import annotations

import os
import logging
import logging.handlers
from pathlib import Path
from .config import Config


def setup_logging(cfg: Config) -> logging.Logger:
    """تنظیم سیستم لاگ‌گیری"""
    
    # ایجاد پوشه لاگ‌ها
    logs_dir = Path(cfg.LOGS_DIR)
    logs_dir.mkdir(parents=True, exist_ok=True)
    
    # تعیین سطح لاگ از env
    log_level_str = os.getenv("LOG_LEVEL", "INFO").upper()
    log_level = getattr(logging, log_level_str, logging.INFO)
    
    # logger اصلی
    logger = logging.getLogger("telegram_bot")
    logger.setLevel(logging.DEBUG)  # پایین‌ترین سطح برای ریشه
    
    # حذف handlerهای قبلی
    logger.handlers.clear()
    
    # فرمت لاگ
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    
    # Handler برای فایل لاگ عمومی
    file_handler = logging.handlers.RotatingFileHandler(
        filename=logs_dir / 'bot.log',
        maxBytes=10*1024*1024,  # 10 MB
        backupCount=5,
        encoding='utf-8'
    )
    file_handler.setLevel(log_level)
    file_handler.setFormatter(formatter)
    
    # Handler برای فایل خطاها
    error_handler = logging.handlers.RotatingFileHandler(
        filename=logs_dir / 'errors.log',
        maxBytes=5*1024*1024,  # 5 MB
        backupCount=3,
        encoding='utf-8'
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(formatter)
    
    # Handler برای console (فقط در حالت دیباگ)
    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_handler.setFormatter(formatter)
    
    # اضافه کردن handlerها
    logger.addHandler(file_handler)
    logger.addHandler(error_handler)
    logger.addHandler(console_handler)
    
    # تنظیم لاگ‌گیرهای دیگر
    telegram_logger = logging.getLogger("telegram")
    telegram_logger.setLevel(logging.WARNING)
    
    http_logger = logging.getLogger("httpx")
    http_logger.setLevel(logging.WARNING)
    
    aiohttp_logger = logging.getLogger("aiohttp")
    aiohttp_logger.setLevel(logging.WARNING)
    
    logger.info(f"Logging system initialized. Level: {log_level_str}")
    logger.info(f"Logs directory: {logs_dir}")
    
    return logger