from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def youtube_plans_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="1 ماهه", callback_data="plan_youtube_1m")],
        [InlineKeyboardButton(text="3 ماهه", callback_data="plan_youtube_3m")],
        [InlineKeyboardButton(text="6 ماهه", callback_data="plan_youtube_6m")],
        [InlineKeyboardButton(text="1 ساله", callback_data="plan_youtube_12m")],
        [InlineKeyboardButton(text="🔙 بازگشت", callback_data="stream")],
    ])
