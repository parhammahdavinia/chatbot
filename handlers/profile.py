import logging
from aiogram import Dispatcher, types
from aiogram import F
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from keyboards.main_menu import main_menu_keyboard
from keyboards.profile_menu import profile_menu_keyboard
from utils.database import get_or_create_user, get_user_balance, get_user_orders, get_user_transactions

logger = logging.getLogger(__name__)

def register_profile_handlers(dp: Dispatcher):
    dp.callback_query.register(cb_profile, F.data == 'profile')
    dp.callback_query.register(cb_profile_back, F.data == 'profile_back')
    dp.callback_query.register(cb_my_orders, F.data == 'my_orders')
    dp.callback_query.register(cb_statistics, F.data == 'statistics')
    dp.callback_query.register(cb_settings, F.data == 'settings')

async def cb_profile(callback: types.CallbackQuery):
    """نمایش صفحه حساب کاربری"""
    user = callback.from_user
    user_id = user.id
    
    # ایجاد یا دریافت کاربر از دیتابیس
    user_data = await get_or_create_user(
        user_id=user_id,
        username=user.username,
        first_name=user.first_name
    )
    
    # دریافت آمار از دیتابیس
    orders = await get_user_orders(user_id)
    transactions = await get_user_transactions(user_id)
    balance_rial = await get_user_balance(user_id)
    balance_toman = balance_rial // 10
    
    # محاسبه مجموع خریدها
    total_spent = sum([order['price'] for order in orders if order['status'] != 'cancelled'])
    total_spent_toman = total_spent // 10
    
    # تعداد سرویس‌های فعال
    active_services = len([o for o in orders if o['status'] in ['pending', 'processing', 'completed']])
    
    # تعیین سطح کاربری بر اساس مجموع خرید
    if total_spent_toman >= 5000000:
        level = '💎 الماس'
    elif total_spent_toman >= 2000000:
        level = '⭐ طلایی'
    elif total_spent_toman >= 1000000:
        level = '🥈 نقره‌ای'
    else:
        level = '🥉 برنزی'
    
    text = (
        f"👤 <b>حساب کاربری</b>\n\n"
        f"🆔 <b>شناسه کاربری:</b> <code>{user_id}</code>\n"
        f"👤 <b>نام:</b> {user.first_name or 'نامشخص'}\n"
        f"📱 <b>نام کاربری:</b> @{user.username or 'نامشخص'}\n\n"
        f"📊 <b>آمار کلی:</b>\n"
        f"• تعداد سفارش‌ها: {len(orders)}\n"
        f"• سرویس‌های فعال: {active_services}\n"
        f"• مجموع خریدها: {total_spent_toman:,} تومان\n"
        f"• موجودی کیف پول: {balance_toman:,} تومان\n"
        f"• سطح کاربری: {level}\n"
        f"• عضو از: {user_data.get('created_at', 'نامشخص')[:10]}\n\n"
        f"💡 <i>برای مشاهده جزئیات بیشتر، از منوی زیر استفاده کنید.</i>"
    )
    
    await callback.message.edit_text(text, reply_markup=profile_menu_keyboard(), parse_mode='HTML')
    await callback.answer()

async def cb_profile_back(callback: types.CallbackQuery):
    """بازگشت به منوی اصلی"""
    from handlers.start import cmd_start
    await cmd_start(callback.message)
    await callback.answer()

async def cb_my_orders(callback: types.CallbackQuery):
    """مشاهده سفارش‌های کاربر"""
    user_id = callback.from_user.id
    
    # دریافت سفارش‌های کاربر از دیتابیس
    orders = await get_user_orders(user_id)
    
    if orders:
        status_map = {
            'pending': '⏳ در حال پیگیری',
            'processing': '⏳ در حال پردازش',
            'completed': '✅ تکمیل شده',
            'cancelled': '❌ لغو شده'
        }
        
        text = "📦 <b>سفارش‌های من</b>\n\n"
        
        for order in orders[:10]:  # حداکثر 10 سفارش آخر
            status_text = status_map.get(order['status'], order['status'])
            price_toman = order['price'] // 10 if order['price'] > 0 else 0
            
            text += (
                f"🎫 <b>سفارش #{order['order_id']}</b>\n"
                f"🎵 {order['service'].title()} - {order['duration']}\n"
                f"📊 وضعیت: {status_text}\n"
                f"💰 مبلغ: {price_toman:,} تومان\n"
                f"📅 تاریخ ثبت: {order['created_at'][:10]}\n\n"
            )
        
        if len(orders) > 10:
            text += f"💡 نمایش {len(orders)} سفارش آخر\n\n"
        
        text += "💡 برای جزئیات بیشتر، روی سفارش مورد نظر کلیک کنید."
    else:
        text = (
            "📦 <b>سفارش‌های من</b>\n\n"
            "شما هنوز سفارشی ثبت نکرده‌اید.\n\n"
            "💡 برای ثبت سفارش جدید، از منوی اصلی استفاده کنید."
        )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 بازگشت", callback_data="profile")],
    ])
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode='HTML')
    await callback.answer()

async def cb_statistics(callback: types.CallbackQuery):
    """آمار و گزارشات"""
    user_id = callback.from_user.id
    
    # دریافت آمار از دیتابیس
    orders = await get_user_orders(user_id)
    transactions = await get_user_transactions(user_id)
    
    # محاسبه آمار
    total_orders = len(orders)
    successful_orders = len([o for o in orders if o['status'] == 'completed'])
    cancelled_orders = len([o for o in orders if o['status'] == 'cancelled'])
    total_spent = sum([o['price'] for o in orders if o['status'] != 'cancelled'])
    total_spent_toman = total_spent // 10
    
    # محاسبه سرویس‌های محبوب
    service_count = {}
    for order in orders:
        service = order['service']
        service_count[service] = service_count.get(service, 0) + 1
    
    popular_services = sorted(service_count.items(), key=lambda x: x[1], reverse=True)[:3]
    
    # تعیین سطح کاربری
    if total_spent_toman >= 5000000:
        level = '💎 الماس'
        discount = '10%'
    elif total_spent_toman >= 2000000:
        level = '⭐ طلایی'
        discount = '5%'
    elif total_spent_toman >= 1000000:
        level = '🥈 نقره‌ای'
        discount = '3%'
    else:
        level = '🥉 برنزی'
        discount = '0%'
    
    text = (
        "📊 <b>آمار و گزارشات</b>\n\n"
        "📈 <b>آمار خرید:</b>\n"
        f"• کل سفارش‌ها: {total_orders}\n"
        f"• سفارش‌های موفق: {successful_orders}\n"
        f"• سفارش‌های لغو شده: {cancelled_orders}\n"
        f"• مجموع مبلغ: {total_spent_toman:,} تومان\n\n"
    )
    
    if popular_services:
        text += "🎵 <b>سرویس‌های محبوب شما:</b>\n"
        for i, (service, count) in enumerate(popular_services, 1):
            text += f"{i}. {service.title()} ({count} بار)\n"
        text += "\n"
    
    text += (
        f"🏆 <b>سطح کاربری:</b> {level}\n"
        f"• تخفیف ویژه: {discount}\n"
        f"• پشتیبانی اولویت‌دار\n"
        f"• هدیه ماهانه\n\n"
        "💡 <i>با خرید بیشتر، به سطح بالاتر ارتقا پیدا کنید!</i>"
    )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔙 بازگشت", callback_data="profile")],
    ])
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode='HTML')
    await callback.answer()

async def cb_settings(callback: types.CallbackQuery):
    """تنظیمات حساب کاربری"""
    text = (
        "⚙️ <b>تنظیمات حساب کاربری</b>\n\n"
        "🔔 <b>اعلان‌ها:</b>\n"
        "✅ فعال\n"
        "• اعلان سفارش جدید\n"
        "• اعلان تمدید اشتراک\n"
        "• اعلان تخفیف‌ها\n\n"
        "🔐 <b>امنیت:</b>\n"
        "• تغییر رمز عبور\n"
        "• فعال‌سازی دو مرحله‌ای\n\n"
        "🌐 <b>زبان:</b> فارسی\n\n"
        "💡 <i>برای تغییر تنظیمات، روی گزینه مورد نظر کلیک کنید.</i>"
    )
    
    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔔 تنظیمات اعلان‌ها", callback_data="notification_settings")],
        [InlineKeyboardButton(text="🔐 تنظیمات امنیت", callback_data="security_settings")],
        [InlineKeyboardButton(text="🔙 بازگشت", callback_data="profile")],
    ])
    
    await callback.message.edit_text(text, reply_markup=keyboard, parse_mode='HTML')
    await callback.answer()

