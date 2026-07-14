from __future__ import annotations

import asyncio
import logging
from pathlib import Path

from flask import Flask, request, jsonify
from telegram import Update
from telegram.ext import Application

from .config import Config
from .register_handlers import setup_app, register_handlers


def create_flask_app(cfg: Config) -> Flask:
    flask_app = Flask(__name__)
    logger = logging.getLogger("telegram_bot")

    def _check_secret(path_token: str | None) -> bool:
        """
        اگر WEBHOOK_SECRET_TOKEN ست شده باشد:
        - یا باید هدر Telegram درست باشد
        - یا اگر توی URL آمده باشد همان باشد
        """
        if not cfg.WEBHOOK_SECRET_TOKEN:
            return True

        got_header = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
        return (got_header == cfg.WEBHOOK_SECRET_TOKEN) or (path_token == cfg.WEBHOOK_SECRET_TOKEN)

    def _build_ptb_app() -> Application:
        """
        ساخت Application و ثبت handler ها از فایل مشترک register_handlers.py
        """
        builder = Application.builder().token(cfg.BOT_TOKEN)

        # Proxy (اگر ست شده باشد)
        if cfg.PROXY_URL:
            builder = builder.proxy(cfg.PROXY_URL).get_updates_proxy(cfg.PROXY_URL)

        app = builder.build()

        # اطمینان از وجود مسیر DB
        db_path = Path(cfg.USERS_DB_PATH)
        db_path.parent.mkdir(parents=True, exist_ok=True)

        # setup_app: DB + bot_data + error handler
        setup_app(app, cfg)

        # register_handlers: فقط ثبت دستورها و پیام‌ها
        register_handlers(app)

        return app

    async def _process_update_async(update_json: dict) -> None:
        """
        پردازش آپدیت داخل همان درخواست (بدون Runner/Thread).
        """
        app = _build_ptb_app()

        # initialize/shutdown را مدیریت می‌کند (بدون start/stop دائمی)
        async with app:
            upd = Update.de_json(update_json, app.bot)
            if not upd:
                logger.warning("Failed to parse update")
                return

            uid = getattr(upd, "update_id", "unknown")
            logger.debug(f"Processing update {uid} ...")

            await app.process_update(upd)

            logger.debug(f"Update {uid} processed")

    def _run_coro(coro):
        """
        اجرای coroutine با asyncio.run در محیط WSGI (Passenger).
        """
        try:
            asyncio.get_running_loop()
        except RuntimeError:
            return asyncio.run(coro)
        else:
            # اگر به هر دلیل loop در حال اجرا باشد (نادر در Passenger)،
            # بهتر است خطا بدهیم تا در لاگ مشخص شود.
            raise RuntimeError("Cannot run coroutine: event loop is already running")

    @flask_app.get("/health")
    def health():
        return jsonify(
            {
                "ok": True,
                "use_webhook": bool(cfg.USE_WEBHOOK),
                "has_secret": bool(cfg.WEBHOOK_SECRET_TOKEN),
            }
        )

    # هم /telegram و هم /telegram/<secretpath> را قبول کن
    @flask_app.post("/telegram", strict_slashes=False)
    @flask_app.post("/telegram/<path:path_token>", strict_slashes=False)
    def telegram_webhook_post(path_token: str | None = None):
        logger.debug("Webhook endpoint called")

        if not _check_secret(path_token):
            logger.warning("Invalid secret token received (header or path).")
            return jsonify({"ok": False, "error": "bad secret token"}), 401

        try:
            update_json = request.get_json(force=True, silent=False)
            if not update_json:
                logger.warning("Empty update received")
                return jsonify({"ok": False, "error": "empty update"}), 400

            update_id = update_json.get("update_id", "unknown")
            logger.debug(f"Received update ID: {update_id}")

            _run_coro(_process_update_async(update_json))

            return jsonify({"ok": True})

        except Exception as e:
            logger.error(f"Error processing webhook: {e}", exc_info=True)
            return jsonify({"ok": False, "error": str(e)}), 500

    return flask_app
