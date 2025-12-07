import logging
from aiogram import Dispatcher, types
from aiogram import F
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from keyboards.main_menu import main_menu_keyboard
from keyboards.wallet_menu import wallet_menu_keyboard, payment_methods_keyboard
from utils.database import get_or_create_user, get_user_balance, update_user_balance, get_user_transactions, create_transaction

logger = logging.getLogger(__name__)

# FSM States برای شارژ کیف پول
class WalletStates(StatesGroup):
    waiting_for_custom_amount = State()  # در انتظار دریافت مبلغ دلخواه

def register_wallet_handlers(dp: Dispatcher):
    dp.callback_query.register(cb_wallet, F.data == 'wallet')
    dp.callback_query.register(cb_wallet_back, F.data == 'wallet_back')
    dp.callback_query.register(cb_charge_wallet, F.data == 'charge_wallet')
    dp.callback_query.register(cb_charge_amount, F.data.startswith('charge_'))
    dp.callback_query.register(cb_transactions, F.data == 'transactions')
    dp.callback_query.register(cb_payment_methods, F.data == 'payment_methods')
    # دریافت مبلغ دلخواه
    dp.message.register(handle_custom_charge, WalletStates.waiting_for_custom_amount)

async def cb_wallet(callback: types.CallbackQuery):
    """نمایش صفحه کیف پول"""
    user_id = callback.from_user.id
    
    # ایجاد کاربر در دیتابیس (اگر وجود نداشته باشد)
    await get_or_create_user(
        user_id=user_id,
        username=callback.from_user.username,
        first_name=callback.from_user.first_name
    )
    
    # دریافت موجودی از دیتابیس
    balance_rial = await get_user_balance(user_id)
    balance_toman = balance_rial // 10  # تبدیل به تومان
    
    # دریافت تراکنش‌ها برای آمار
    transactions = await get_user_transactions(user_id)
    
    text = (
        "👛 <b>کیف پول</b>\n\n"
        f"💰 <b>موجودی فعلی:</b> {balance_toman:,} تومان\n\n"
        "📊 <b>آمار سریع:</b>\n"
        f"• تعداد تراکنش‌ها: {len(transactions)}\n"
    )
    
    if transactions:
        last_trans = transactions[0]
        text += f"• آخرین تراکنش: {last_trans['created_at'][:10]}\n"
    
    text += "\n💡 <i>می‌توانید موجودی خود را افزایش دهید یا تراکنش‌ها را مشاهده کنید.</i>"
    
    await callback.message.edit_text(text, reply_markup=wallet_menu_keyboard(), parse_mode='HTML')
    await callback.answer()

async def cb_wallet_back(callback: types.CallbackQuery):
    """بازگشت به منوی اصلی"""
    from handlers.start import cmd_start
    await cmd_start(callback.message)
    await callback.answer()

async def cb_charge_wallet(callback: types.CallbackQuery):
    """شارژ کیف پول"""
    text = (
        "💳 <b>شارژ کیف پول</b>\n\n"
        "💰 مبلغ مورد نظر برای شارژ را انتخاب کنید:\n\n"
        "💡 <i>یا مبلغ دلخواه خود را وارد کنید (حداقل 10,000 تومان)</i>\n\n"
        "📝 <b>نکات مهم:</b>\n"
        "• حداقل مبلغ شارژ: 10,000 تومان\n"
        "• حداکثر مبلغ شارژ: 10,000,000 تومان\n"
        "• بدون درگاه پرداخت - شارژ فوری\n"
        "• شارژ فوری پس از تایید"
    )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="💰 50,000 تومان", callback_data="charge_50000"),
            InlineKeyboardButton(text="💰 100,000 تومان", callback_data="charge_100000")
        ],
        [
            InlineKeyboardButton(text="💰 200,000 تومان", callback_data="charge_200000"),
            InlineKeyboardButton(text="💰 500,000 تومان", callback_data="charge_500000")
        ],
        [
            InlineKeyboardButton(text="💰 1,000,000 تومان", callback_data="charge_1000000"),
            InlineKeyboardButton(text="💰 مبلغ دلخواه", callback_data="charge_custom")
        ],
        [InlineKeyboardButton(text="🔙 بازگشت", callback_data="wallet")],
    ])
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode='HTML')
    await callback.answer()

async def cb_charge_amount(callback: types.CallbackQuery, state: FSMContext):
    """پردازش شارژ با مبلغ مشخص"""
    user_id = callback.from_user.id
    data = callback.data  # charge_50000, charge_custom, etc.
    
    if data == "charge_custom":
        # درخواست مبلغ دلخواه
        text = (
            "💰 <b>شارژ با مبلغ دلخواه</b>\n\n"
            "لطفاً مبلغ مورد نظر را به تومان وارد کنید:\n\n"
            "📝 <b>نکات:</b>\n"
            "• حداقل: 10,000 تومان\n"
            "• حداکثر: 10,000,000 تومان\n"
            "• فقط عدد وارد کنید (بدون کاما یا تومان)\n\n"
            "مثال: 150000"
        )
        await callback.message.edit_text(text, parse_mode='HTML')
        await state.set_state(WalletStates.waiting_for_custom_amount)
        await callback.answer()
    else:
        # استخراج مبلغ از callback_data
        amount_str = data.replace("charge_", "")
        try:
            amount_toman = int(amount_str)
            amount_rial = amount_toman * 10  # تبدیل به ریال
            
            # اعتبارسنجی مبلغ
            if amount_toman < 10000:
                await callback.answer("❌ حداقل مبلغ شارژ 10,000 تومان است", show_alert=True)
                return
            if amount_toman > 10000000:
                await callback.answer("❌ حداکثر مبلغ شارژ 10,000,000 تومان است", show_alert=True)
                return
            
            # شارژ کیف پول
            await get_or_create_user(user_id, callback.from_user.username, callback.from_user.first_name)
            await update_user_balance(user_id, amount_rial)
            await create_transaction(user_id, "charge", amount_rial, f"شارژ کیف پول - {amount_toman:,} تومان")
            
            text = (
                f"✅ <b>کیف پول شما شارژ شد</b>\n\n"
                f"💰 مبلغ: {amount_toman:,} تومان\n"
                f"✅ موجودی جدید شما به زودی به‌روزرسانی می‌شود.\n\n"
                "💡 می‌توانید از منوی کیف پول موجودی خود را مشاهده کنید."
            )
            
            await callback.message.edit_text(text, reply_markup=wallet_menu_keyboard(), parse_mode='HTML')
            await callback.answer("✅ کیف پول شما شارژ شد")
        except ValueError:
            await callback.answer("❌ خطا در پردازش مبلغ", show_alert=True)

async def handle_custom_charge(msg: types.Message, state: FSMContext):
    """پردازش مبلغ دلخواه شارژ"""
    user_id = msg.from_user.id
    
    try:
        amount_toman = int(msg.text.strip().replace(',', '').replace('تومان', '').strip())
        amount_rial = amount_toman * 10  # تبدیل به ریال
        
        # اعتبارسنجی مبلغ
        if amount_toman < 10000:
            await msg.answer("❌ حداقل مبلغ شارژ 10,000 تومان است.\n\nلطفاً مبلغ دیگری وارد کنید:")
            return
        if amount_toman > 10000000:
            await msg.answer("❌ حداکثر مبلغ شارژ 10,000,000 تومان است.\n\nلطفاً مبلغ دیگری وارد کنید:")
            return
        
        # شارژ کیف پول
        await get_or_create_user(user_id, msg.from_user.username, msg.from_user.first_name)
        await update_user_balance(user_id, amount_rial)
        await create_transaction(user_id, "charge", amount_rial, f"شارژ کیف پول - {amount_toman:,} تومان")
        
        text = (
            f"✅ <b>کیف پول شما شارژ شد</b>\n\n"
            f"💰 مبلغ: {amount_toman:,} تومان\n"
            f"✅ موجودی جدید شما به زودی به‌روزرسانی می‌شود.\n\n"
            "💡 می‌توانید از منوی کیف پول موجودی خود را مشاهده کنید."
        )
        
        await msg.answer(text, reply_markup=wallet_menu_keyboard(), parse_mode='HTML')
        await state.clear()
        logger.info(f"✅ کیف پول شارژ شد: {user_id} - {amount_toman:,} تومان")
        
    except ValueError:
        await msg.answer("❌ لطفاً یک عدد معتبر وارد کنید.\n\nمثال: 150000")

async def cb_transactions(callback: types.CallbackQuery):
    """مشاهده تراکنش‌ها"""
    user_id = callback.from_user.id
    
    # دریافت تراکنش‌ها از دیتابیس
    transactions = await get_user_transactions(user_id)
    
    if transactions:
        text = "📋 <b>تاریخچه تراکنش‌ها</b>\n\n"
        
        for i, trans in enumerate(transactions[:20], 1):  # حداکثر 20 تراکنش آخر
            amount_toman = trans['amount'] // 10 if trans['amount'] > 0 else 0
            type_emoji = "➕" if trans['type'] == 'charge' else "➖"
            type_text = "شارژ" if trans['type'] == 'charge' else "خرید"
            
            text += f"{i}. {type_emoji} {type_text} - {amount_toman:,} تومان\n"
            text += f"   📅 {trans['created_at'][:10]}\n"
            if trans.get('description'):
                text += f"   📝 {trans['description']}\n"
            text += "\n"
        
        if len(transactions) > 20:
            text += f"💡 نمایش {len(transactions)} تراکنش آخر\n\n"
        
        text += "💡 برای جزئیات بیشتر، روی تراکنش مورد نظر کلیک کنید."
    else:
        text = (
            "📋 <b>تاریخچه تراکنش‌ها</b>\n\n"
            "شما هنوز تراکنشی ندارید.\n\n"
            "💡 برای شارژ کیف پول، از منوی کیف پول استفاده کنید."
        )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 بازگشت", callback_data="wallet")],
    ])
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode='HTML')
    await callback.answer()

async def cb_payment_methods(callback: types.CallbackQuery):
    """روش‌های پرداخت"""
    text = (
        "💳 <b>روش‌های پرداخت</b>\n\n"
        "✅ <b>روش‌های موجود:</b>\n\n"
        "1️⃣ <b>کیف پول ربات</b>\n"
        "پرداخت سریع از موجودی کیف پول\n"
        "⚡ فوری و بدون کارمزد\n\n"
        "2️⃣ <b>درگاه پرداخت آنلاین</b>\n"
        "پرداخت با کارت بانکی\n"
        "🔒 امن و مطمئن\n\n"
        "3️⃣ <b>کارت به کارت</b>\n"
        "واریز به شماره کارت\n"
        "📱 پس از واریز، رسید را ارسال کنید\n\n"
        "💡 <i>پرداخت از طریق کیف پول سریع‌تر و راحت‌تر است.</i>"
    )
    
    await callback.message.edit_text(text, reply_markup=payment_methods_keyboard(), parse_mode='HTML')
    await callback.answer()

