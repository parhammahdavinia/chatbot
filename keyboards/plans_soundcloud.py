from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def soundcloud_plans_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="1 ماهه", callback_data="plan_soundcloud_1m")],
        [InlineKeyboardButton(text="3 ماهه", callback_data="plan_soundcloud_3m")],
        [InlineKeyboardButton(text="6 ماهه", callback_data="plan_soundcloud_6m")],
        [InlineKeyboardButton(text="1 ساله", callback_data="plan_soundcloud_12m")],
        [InlineKeyboardButton(text="🔙 بازگشت", callback_data="stream")],
    ])
