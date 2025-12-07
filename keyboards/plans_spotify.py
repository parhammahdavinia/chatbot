from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def spotify_plans_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="1 ماهه", callback_data="plan_spotify_1m")],
        [InlineKeyboardButton(text="3 ماهه", callback_data="plan_spotify_3m")],
        [InlineKeyboardButton(text="6 ماهه", callback_data="plan_spotify_6m")],
        [InlineKeyboardButton(text="1 ساله", callback_data="plan_spotify_12m")],
        [InlineKeyboardButton(text="🔙 بازگشت", callback_data="stream")],
    ])
