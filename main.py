import asyncio
import logging
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.client.session.aiohttp import AiohttpSession
from utils.config import BOT_TOKEN


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)


async def main():
    try:
        logger.info("🚀 در حال راه‌اندازی ربات...")

        # ---------------------------
        #   🔥 اضافه کردن پروکسی V2Ray
        # ---------------------------
        proxy = "http://127.0.0.1:10808"   # mixed port v2rayN

        session = AiohttpSession(proxy=proxy)

        bot = Bot(
            token=BOT_TOKEN,
            session=session,
            default=DefaultBotProperties(parse_mode="HTML")
        )

        dp = Dispatcher()

        # ---------------------------
        #   🗄️ راه‌اندازی دیتابیس
        # ---------------------------
        from utils.database import init_db
        await init_db()
        logger.info("✅ دیتابیس راه‌اندازی شد")

        # ---------------------------
        #   🔍 تست اتصال
        # ---------------------------
        logger.info("🔍 در حال اتصال به API تلگرام...")
        try:
            bot_info = await bot.get_me()
            logger.info(f"✅ ربات وصل شد: @{bot_info.username}")
        except Exception as e:
            print("\n❌ اتصال به تلگرام برقرار نشد — VPN/V2Ray را چک کنید.\n")
            raise e

        # ---------------------------
        #   ثبت هندلرها
        # ---------------------------
        from handlers.start import register_start
        from handlers.order import register_order_handlers
        from handlers.track import register_track_handlers
        from handlers.support import register_support_handlers
        from handlers.wallet import register_wallet_handlers
        from handlers.profile import register_profile_handlers

        register_start(dp)
        register_order_handlers(dp)
        register_track_handlers(dp)
        register_support_handlers(dp)
        register_wallet_handlers(dp)
        register_profile_handlers(dp)

        logger.info("✅ همه هندلرها ثبت شدند")

        print(f"\n🤖 ربات @{bot_info.username} آماده است!")
        print("📡 در حال گوش دادن به پیام‌ها...\n")

        # ---------------------------
        #   Polling
        # ---------------------------
        await dp.start_polling(bot)

    except KeyboardInterrupt:
        print("⏹️ ربات متوقف شد")

    except Exception as e:
        print(f"❌ خطا در اجرای ربات: {e}")
        raise


if __name__ == "__main__":
    asyncio.run(main())
