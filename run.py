import sys
import traceback
from bot.config import load_config
from bot.webhook_server import create_flask_app
from bot.polling_runner import run_polling


def setup_webhook_config(cfg):
    """تنظیم خودکار وبهوک یا پولینگ بر اساس config"""
    try:
        from set_webhook_from_env import set_webhook_from_config
        import asyncio
        asyncio.run(set_webhook_from_config(cfg))
        print("Webhook/Polling settings applied successfully")
    except Exception as e:
        print(f"Error in auto webhook/polling setup: {e}")
        traceback.print_exc()
        
        # در حالت پولینگ، اگر تنظیم وبهوک با خطا مواجه شد، ادامه بده
        if not cfg.USE_WEBHOOK:
            print("\n⚠️ Warning: Webhook setup failed, but continuing in polling mode...")
            print("This is expected if bot token is invalid or network issue exists.")
            return
        else:
            print("\n❌ Fatal error in webhook setup. Please run manually:")
            print("   python set_webhook_from_env.py")
            print("Or check your .env settings.")
            sys.exit(1)


if __name__ == "__main__":
    cfg = load_config()
    print(f"Configuration loaded: USE_WEBHOOK={cfg.USE_WEBHOOK}")
    print(f"Proxy URL: {cfg.PROXY_URL}")
    
    # تنظیم خودکار وبهوک/پولینگ
    setup_webhook_config(cfg)
    
    if cfg.USE_WEBHOOK:
        app = create_flask_app(cfg)
        print(f"Starting webhook service on port 8000")
        print(f"Webhook URL: {cfg.WEBHOOK_URL}")
        app.run(host="0.0.0.0", port=8000, debug=False)
    else:
        print("Starting polling mode...")
        try:
            run_polling(cfg)
        except Exception as e:
            print(f"❌ Error in polling mode: {e}")
            traceback.print_exc()