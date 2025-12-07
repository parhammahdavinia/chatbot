from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def track_menu_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📋 تاریخچه سفارش‌ها", callback_data="order_history")],
        [InlineKeyboardButton(text="💬 تماس با پشتیبانی", callback_data="support")],
        [InlineKeyboardButton(text="🔙 بازگشت به منو", callback_data="back_main")],
    ])

