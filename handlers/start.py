import logging
from aiogram import Dispatcher, types
from aiogram import F
from aiogram.filters import Command
from keyboards.main_menu import main_menu_keyboard

logger = logging.getLogger(__name__)

def register_start(dp: Dispatcher):
    dp.message.register(cmd_start, Command('start'))
    dp.callback_query.register(cb_back_main, F.data == 'back_main')

async def cmd_start(msg: types.Message):
    logger.info(f"📩 پیام /start از کاربر {msg.from_user.id} (@{msg.from_user.username})")
    user = msg.from_user
    text = (
        f"🎉 <b>خوش آمدید {user.first_name or 'کاربر'}!</b>\n\n"
        "🤖 به <b>ParsaBot</b> خوش آمدید\n"
        "فروشگاه آنلاین اکانت‌های پریمیوم موزیک و استریم\n\n"
        "✨ <b>ویژگی‌های ما:</b>\n"
        "⭐ قیمت مناسب و رقابتی\n"
        "⭐ پشتیبانی 24/7\n"
        "⭐ ضمانت کامل اکانت\n"
        "⭐ فعال‌سازی سریع\n"
        "⭐ تمدید نامحدود\n\n"
        "🎵 <b>سرویس‌های ما:</b>\n"
        "• Spotify | Apple Music | YouTube Music\n"
        "• SoundCloud | Radio Javan | Deezer\n"
        "• و ده‌ها سرویس دیگر...\n\n"
        "📱 از منوی زیر انتخاب کنید:"
    )
    await msg.answer(text, reply_markup=main_menu_keyboard(), parse_mode='HTML')

async def cb_back_main(callback: types.CallbackQuery):
    """بازگشت به منوی اصلی"""
    user = callback.from_user
    text = (
        f"🏠 <b>منوی اصلی</b>\n\n"
        f"سلام {user.first_name or 'کاربر'}! 👋\n\n"
        "از منوی زیر انتخاب کنید:"
    )
    await callback.message.edit_text(text, reply_markup=main_menu_keyboard(), parse_mode='HTML')
    await callback.answer()
