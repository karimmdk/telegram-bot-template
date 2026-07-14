from __future__ import annotations

from .config import Config
from .telegram_app import build_application


def run_polling(cfg: Config) -> None:
    app = build_application(cfg)
    app.run_polling(drop_pending_updates=True)
