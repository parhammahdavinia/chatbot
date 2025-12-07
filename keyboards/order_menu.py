from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def order_menu_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎧 استریم موزیک", callback_data="stream")],
        [InlineKeyboardButton(text="🔙 بازگشت", callback_data="back_main")],
    ])
