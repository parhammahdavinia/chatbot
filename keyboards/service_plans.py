from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def create_service_plans_keyboard(service_key: str):
    """ساخت کیبورد برای نمایش دکمه‌های مدت اشتراک"""
    keyboard = [
        [
            InlineKeyboardButton(text="1 ماهه", callback_data=f"plan_{service_key}_1m"),
            InlineKeyboardButton(text="3 ماهه", callback_data=f"plan_{service_key}_3m")
        ],
        [
            InlineKeyboardButton(text="6 ماهه", callback_data=f"plan_{service_key}_6m"),
            InlineKeyboardButton(text="1 ساله", callback_data=f"plan_{service_key}_12m")
        ],
        [InlineKeyboardButton(text="🔙 بازگشت", callback_data="stream")]
    ]
    
    return InlineKeyboardMarkup(inline_keyboard=keyboard)

