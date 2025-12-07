from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def main_menu_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🛒 ثبت سفارش", callback_data="order")],
        [InlineKeyboardButton(text="📦 پیگیری سفارش", callback_data="track")],
        [InlineKeyboardButton(text="🎫 پشتیبانی و تیکت", callback_data="support")],
        [InlineKeyboardButton(text="👛 کیف پول", callback_data="wallet")],
        [InlineKeyboardButton(text="👤 حساب کاربری", callback_data="profile")],
    ])
