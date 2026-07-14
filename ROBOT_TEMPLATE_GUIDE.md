# قالب ربات تلگرام (Polling + Webhook)

این پروژه یک **قالب آماده** برای ساخت ربات تلگرام با دو حالت اجراست:

- **Polling**: مناسب برای اجرا روی سیستم شخصی/سرور بدون وبهوک
- **Webhook (Flask + Passenger/cPanel)**: مناسب برای هاست‌هایی مثل cPanel که وب‌سرور درخواست‌های تلگرام را به اپ Flask می‌رسانند

---

## ساختار پوشه‌ها

```bash
➜  template-log-webhook tree -a .
.
├── bot
│   ├── config.py
│   ├── db.py
│   ├── handlers
│   │   ├── base_handlers.py
│   │   ├── custom_handlers.py
│   │   ├── database_handlers.py
│   │   └── __init__.py
│   ├── __init__.py
│   ├── logging_config.py
│   ├── polling_runner.py
│   ├── register_handlers.py
│   ├── telegram_app.py
│   └── webhook_server.py
├── .env
├── .env.example
├── help.txt
├── .htaccess
├── passenger_wsgi.py
├── requirements.txt
├── run.py
└── set_webhook_from_env.py
3 directories, 20 files
```

---

## توضیح کامل فایل‌ها

### `bot/config.py`
مسئول **خواندن تنظیمات پروژه از فایل `.env`** و ساخت یک شیء Config است.

کارهایی که انجام می‌دهد:
- `load_dotenv(..., override=True)` برای اینکه زیر Passenger هم `.env` به‌درستی لود شود.
- تبدیل متغیر `USE_WEBHOOK` به بولین.
- اگر `USE_WEBHOOK=1` باشد، وجود `WEBHOOK_URL` را چک می‌کند.
- مسیرهای نسبی (`users.sqlite3`, `help.txt`, `logs/`) را به مسیر **مطلق** تبدیل می‌کند تا روی سرور اشتباه ساخته نشوند.

---

### `bot/logging_config.py`
تنظیم سیستم لاگ‌گیری پروژه.

معمولاً:
- سطح لاگ را از `.env` می‌گیرد (مثلاً DEBUG/INFO)
- خروجی لاگ را همزمان در **کنسول** و فایل‌های داخل `logs/` ذخیره می‌کند
- فرمت لاگ را یکدست می‌کند (زمان، نام ماژول، سطح، پیام)

---

### `bot/db.py`
لایه دیتابیس (SQLite) برای ذخیره اطلاعات کاربران.

معمولاً شامل:
- کلاس `UsersDB`
- متدهایی مثل:
  - `init()` برای ساخت جدول‌ها
  - `upsert_user(user)` برای ذخیره/آپدیت کاربر
  - `export_users()` یا مشابه آن برای خروجی گرفتن (مثلاً برای دستور `/sendusers`)

---

### `bot/handlers/`
این پوشه محل نگهداری **منطق دستورات و هندلرها** است.

#### `bot/handlers/base_handlers.py`
هندلرهای پایه و عمومی، مثل:
- `start_cmd` → پیام شروع
- `help_cmd` → خواندن `help.txt` و ارسال راهنما
- `echo_text` → پاسخ به متن‌ها (در حالت نمونه)
- `track_user` → ثبت کاربر در دیتابیس **بدون اینکه اجازه دهد خطا باعث قطع پاسخ‌دهی شود**

نکته مهم: `track_user` باید طوری نوشته شود که اگر دیتابیس خطا داد، فقط لاگ کند و `raise` نکند.

#### `bot/handlers/custom_handlers.py`
اینجا جای دستورهای اختصاصی شماست (قابل گسترش برای پروژه‌های واقعی).

#### `bot/handlers/database_handlers.py`
هندلرهای مرتبط با دیتابیس. مثال رایج:
- `/sendusers` → ارسال فایل دیتابیس یا خروجی CSV برای ادمین

#### `bot/handlers/__init__.py`
برای اینکه Python این پوشه را به‌عنوان پکیج بشناسد.

---

### `bot/register_handlers.py`
**مهم‌ترین فایل برای توسعه**: ثبت همه‌ی handler ها در یک نقطه مشترک.

مزیت:
- از این به بعد برای اضافه کردن دستور جدید، فقط **یک جا** تغییر می‌دهید.
- هم Polling و هم Webhook دقیقاً از همین لیست handler استفاده می‌کنند.

معمولاً شامل دو تابع:
- `setup_app(app, cfg)`  
  کارهای مشترک مثل:
  - اضافه کردن error handler
  - ساخت/راه‌اندازی دیتابیس و ذخیره در `app.bot_data`
  - ذخیره `help_file` و `config` در `bot_data`

- `register_handlers(app)`  
  فقط handler ها را ثبت می‌کند.

> پیشنهاد ساختار گروه‌ها (group):
> - group=1 برای Command ها
> - group=2 برای متن‌ها
> - group=99 برای `track_user` تا هیچ‌وقت جلوی پاسخ‌دهی را نگیرد

---

### `bot/telegram_app.py`
ساخت `Application` برای حالت Polling.

کارهایی که انجام می‌دهد:
- ساخت `Application.builder().token(...)`
- تنظیم پروکسی (اگر در `.env` ست شده باشد)
- صدا زدن `setup_app()` و `register_handlers()` از فایل مشترک

---

### `bot/polling_runner.py`
اجرای polling به صورت ساده:
- `app = build_application(cfg)`
- `app.run_polling(...)`

---

### `bot/webhook_server.py`
سرور Flask برای وبهوک تلگرام.

کارهایی که انجام می‌دهد:
- ساخت Flask app
- روت `/health` برای تست سلامت
- روت `/telegram` (و در صورت نیاز `/telegram/<secret>`) برای دریافت آپدیت‌های تلگرام
- چک کردن سکرت (`WEBHOOK_SECRET_TOKEN`) از:
  - هدر `X-Telegram-Bot-Api-Secret-Token`
  - یا از مسیر URL (اگر در URL گذاشته شده باشد)
- ساخت Application و پردازش آپدیت‌ها با `app.process_update(...)`

> در این پروژه، وبهوک طوری طراحی شده که در محیط Passenger پایدار کار کند و به Thread/Runner وابسته نباشد.

---

### `.env` و `.env.example`
- `.env.example` نمونه تنظیمات است
- `.env` تنظیمات واقعی شماست (توکن و آدرس وبهوک و...)

نمونه کلیدهای رایج:
- `BOT_TOKEN=...`
- `USE_WEBHOOK=0 یا 1`
- `WEBHOOK_URL=https://.../telegram`
- `WEBHOOK_SECRET_TOKEN=...` (اختیاری ولی پیشنهادی)
- `PROXY_URL=...` (اختیاری)
- `USERS_DB_PATH=users.sqlite3`
- `HELP_FILE=help.txt`
- `LOGS_DIR=logs`

---

### `help.txt`
متن راهنمای ربات که با دستور `/help` نمایش داده می‌شود.

---

### `.htaccess`
برای پروژه‌هایی که روی cPanel/Apache هستند، معمولاً برای:
- ریدایرکت/Rewrite مسیرها به Passenger
- جلوگیری از لیست شدن دایرکتوری‌ها
- تنظیمات امنیتی و هدرها

(محتوای دقیقش به تنظیمات هاست شما بستگی دارد.)

---

### `passenger_wsgi.py`
**Entry-point** برنامه برای Passenger.

کارهایی که انجام می‌دهد:
- تنظیم encoding
- تنظیم `sys.path`
- لود config
- راه‌اندازی logging
- ساخت `application` که Passenger آن را اجرا می‌کند:
  - `application = create_flask_app(cfg)`

اگر خطایی در startup رخ دهد:
- یک Flask کوچک ساخته می‌شود که `/health` را با جزئیات خطا برگرداند.

---

### `requirements.txt`
لیست کتابخانه‌های لازم (مثل `python-telegram-bot`, `Flask`, `python-dotenv`, ...)

---

### `run.py`
اسکریپت اجرای دستی (برای لوکال/تست):

- config را لود می‌کند
- با توجه به `USE_WEBHOOK`:
  - اگر وبهوک: Flask app را روی یک پورت اجرا می‌کند
  - اگر polling: `run_polling(cfg)` را اجرا می‌کند
- همچنین تلاش می‌کند `set_webhook_from_env.py` را خودکار اجرا کند (برای ست/حذف وبهوک)

---

### `set_webhook_from_env.py`
اسکریپت تنظیم وبهوک از روی `.env`:

- اگر `USE_WEBHOOK=1`:
  - `setWebhook` را صدا می‌زند و URL وبهوک را ست می‌کند
  - (در صورت وجود) secret token را هم ست می‌کند
- اگر `USE_WEBHOOK=0`:
  - `deleteWebhook` را صدا می‌زند تا وبهوک حذف شود

---

## راهنمای اضافه کردن دستور جدید (بهترین روش)

### قدم 1) هندلر را بساز
مثلاً داخل `bot/handlers/custom_handlers.py`:

```python
from telegram import Update
from telegram.ext import ContextTypes

async def ping_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("pong ✅")
```

### قدم 2) هندلر را فقط یک جا ثبت کن
داخل `bot/register_handlers.py` در تابع `register_handlers(app)`:

```python
from telegram.ext import CommandHandler
from .handlers.custom_handlers import ping_cmd

app.add_handler(CommandHandler("ping", ping_cmd), group=1)
```

✅ همین. چون polling و webhook هر دو از `register_handlers.py` استفاده می‌کنند، دستور شما در هر دو حالت فعال می‌شود.

### قدم 3) راهنما را آپدیت کن (اختیاری ولی پیشنهادی)
داخل `help.txt` یک خط اضافه کن:

```
/ping - تست پاسخ ربات
```

---

## دسترسی به دیتابیس و تنظیمات داخل هندلرها

### دیتابیس
داخل هر هندلر:

```python
db = context.bot_data["users_db"]
```

### کانفیگ
```python
cfg = context.bot_data["config"]
```

---

## تست سریع توسعه

### تست در حالت Polling (سریع‌ترین)
1) در `.env` بگذار:
   - `USE_WEBHOOK=0`
2) اجرا:
   ```bash
   python run.py
   ```
3) در تلگرام دستور جدید را تست کن.

### تست در حالت Webhook
1) در `.env` بگذار:
   - `USE_WEBHOOK=1`
   - `WEBHOOK_URL=.../telegram`
2) وبهوک را ست کن:
   ```bash
   python set_webhook_from_env.py
   ```
3) در تلگرام تست کن و لاگ‌ها را چک کن.

---

## نکات مهم برای توسعه پایدار
- در هندلرهایی مثل `track_user` **هیچ‌وقت raise نکن**؛ فقط لاگ کن.
- برای کارهای سنگین (پردازش ویدیو، دانلود، OCR، ...) از صف/JobQueue یا سیستم جدا (Celery/Redis) استفاده کن تا وبهوک تایم‌اوت نشود.
- اگر دستورهای ادمین داری، حتماً chat_id ادمین را چک کن.
- از `WEBHOOK_SECRET_TOKEN` استفاده کن تا هر کسی نتواند به وبهوک POST بزند.

---

