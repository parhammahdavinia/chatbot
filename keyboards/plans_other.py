from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def other_plans_kb(service_key: str):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="1 ماهه", callback_data=f"plan_{service_key}_1m")],
        [InlineKeyboardButton(text="3 ماهه", callback_data=f"plan_{service_key}_3m")],
        [InlineKeyboardButton(text="6 ماهه", callback_data=f"plan_{service_key}_6m")],
        [InlineKeyboardButton(text="1 ساله", callback_data=f"plan_{service_key}_12m")],
        [InlineKeyboardButton(text="🔙 بازگشت", callback_data="stream")],
    ])
