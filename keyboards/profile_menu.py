from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def profile_menu_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📦 سفارش‌های من", callback_data="my_orders")],
        [InlineKeyboardButton(text="📊 آمار و گزارشات", callback_data="statistics")],
        [InlineKeyboardButton(text="⚙️ تنظیمات", callback_data="settings")],
        [InlineKeyboardButton(text="🔙 بازگشت به منو", callback_data="back_main")],
    ])

