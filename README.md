# ParsaBot - ربات تلگرام فروش اکانت پرمیوم

ربات تلگرام برای فروش اکانت‌های پرمیوم اپلیکیشن‌های مختلف موزیک و استریم.

## ویژگی‌ها

- 🎧 پشتیبانی از 13 سرویس موزیک مختلف (Spotify, Apple Music, YouTube Music, SoundCloud و ...)
- 📦 ثبت و پیگیری سفارش با دیتابیس SQLite
- 💰 مدیریت کیف پول با شارژ دلخواه
- 🎫 سیستم پشتیبانی و تیکت
- 👤 حساب کاربری با آمار و گزارشات
- 🗄️ دیتابیس کامل برای ذخیره اطلاعات
- 🔄 سیستم FSM برای مدیریت جریان کاربر
- 📊 پیگیری سفارش‌ها و تاریخچه تراکنش‌ها

## نصب و راه‌اندازی

### پیش‌نیازها

- Python 3.8 یا بالاتر
- Token ربات تلگرام از [@BotFather](https://t.me/BotFather)

### نصب

1. کلون کردن یا دانلود پروژه
2. نصب وابستگی‌ها:
```bash
pip install -r requirements.txt
```

3. تنظیم Token:
   - فایل `utils/config.example.py` را به `utils/config.py` کپی کنید
   - `BOT_TOKEN` را با توکن ربات خود جایگزین کنید

### اجرا

```bash
python main.py
```

## ساختار پروژه

```
parsabot/
├── handlers/          # Handler های ربات
│   ├── start.py       # Handler شروع و منوهای اصلی
│   ├── order.py       # Handler سفارش‌گیری
│   ├── track.py       # Handler پیگیری سفارش
│   ├── wallet.py      # Handler کیف پول
│   ├── support.py     # Handler پشتیبانی
│   └── profile.py     # Handler حساب کاربری
├── keyboards/         # کیبوردهای اینلاین
│   ├── main_menu.py
│   ├── order_menu.py
│   ├── stream_menu.py
│   └── plans_*.py     # کیبوردهای پلن‌های مختلف
├── texts/             # متون پیام‌ها
│   ├── final_messages.py
│   └── service_details.py
├── utils/             # ابزارها
│   ├── config.py      # تنظیمات (Token) - باید از config.example.py کپی شود
│   ├── config.example.py  # نمونه فایل config
│   ├── database.py    # مدیریت دیتابیس SQLite
│   └── prices.py      # استخراج قیمت‌ها
├── .gitignore         # فایل‌های نادیده گرفته شده
├── requirements.txt   # وابستگی‌های پروژه
└── main.py            # فایل اصلی
```

## سرویس‌های پشتیبانی شده

- Spotify
- Apple Music
- YouTube Music
- SoundCloud
- Radio Javan
- Castbox
- Musixmatch
- Deezer
- SiriusXM
- DJcity
- iHeartRadio
- TuneIn
- FitRadio

## توسعه

برای افزودن قابلیت‌های جدید:

1. Handler جدید در `handlers/` ایجاد کنید
2. Keyboard مربوطه در `keyboards/` اضافه کنید
3. Handler را در `main.py` ثبت کنید

## نکات امنیتی

⚠️ **مهم**: Token ربات را در فایل `config.py` هاردکد نکنید. بهتر است از متغیرهای محیطی یا فایل `.env` استفاده کنید.

## مجوز

این پروژه برای استفاده شخصی و تجاری آزاد است.

