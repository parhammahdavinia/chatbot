from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def support_menu_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="❓ سوالات متداول", callback_data="faq")],
        [
            InlineKeyboardButton(text="🎫 ایجاد تیکت", callback_data="create_ticket"),
            InlineKeyboardButton(text="📋 تیکت‌های من", callback_data="my_tickets")
        ],
        [InlineKeyboardButton(text="👨‍💼 تماس با ادمین", callback_data="contact_admin")],
        [InlineKeyboardButton(text="🔙 بازگشت به منو", callback_data="back_main")],
    ])

def faq_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎫 ایجاد تیکت", callback_data="create_ticket")],
        [InlineKeyboardButton(text="🔙 بازگشت", callback_data="support")],
    ])

