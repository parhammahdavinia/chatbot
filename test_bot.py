"""اسکریپت تست برای بررسی اتصال ربات به API تلگرام"""
import asyncio
from aiogram import Bot
from utils.config import BOT_TOKEN

async def test_connection():
    try:
        print("🔍 در حال تست اتصال به API تلگرام...")
        bot = Bot(token=BOT_TOKEN)
        bot_info = await bot.get_me()
        
        print("\n" + "="*50)
        print("✅ اتصال موفق!")
        print("="*50)
        print(f"🤖 نام ربات: {bot_info.first_name}")
        print(f"👤 نام کاربری: @{bot_info.username}")
        print(f"🆔 شناسه ربات: {bot_info.id}")
        print(f"✅ ربات فعال است: {not bot_info.is_bot}")
        print("="*50 + "\n")
        
        # بستن session
        await bot.session.close()
        return True
    except Exception as e:
        print("\n" + "="*50)
        print("❌ خطا در اتصال!")
        print("="*50)
        print(f"خطا: {e}")
        print("\nلطفاً بررسی کنید:")
        print("1. Token ربات درست است؟")
        print("2. اینترنت متصل است؟")
        print("3. Token در config.py صحیح است؟")
        print("="*50 + "\n")
        return False

if __name__ == "__main__":
    asyncio.run(test_connection())

