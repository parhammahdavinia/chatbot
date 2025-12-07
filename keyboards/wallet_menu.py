from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def wallet_menu_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💳 شارژ کیف پول", callback_data="charge_wallet")],
        [InlineKeyboardButton(text="📋 تاریخچه تراکنش‌ها", callback_data="transactions")],
        [InlineKeyboardButton(text="💳 روش‌های پرداخت", callback_data="payment_methods")],
        [InlineKeyboardButton(text="🔙 بازگشت به منو", callback_data="back_main")],
    ])

def payment_methods_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="💳 شارژ کیف پول", callback_data="charge_wallet")],
        [InlineKeyboardButton(text="🔙 بازگشت", callback_data="wallet")],
    ])

