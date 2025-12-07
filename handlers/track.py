import logging
from aiogram import Dispatcher, types
from aiogram import F
from keyboards.main_menu import main_menu_keyboard
from keyboards.track_menu import track_menu_keyboard
from utils.database import get_order, get_user_orders, get_or_create_user

logger = logging.getLogger(__name__)

async def safe_edit_text(callback: types.CallbackQuery, text: str, reply_markup=None, parse_mode='HTML'):
    """ویرایش امن پیام با مدیریت خطای 'message is not modified'"""
    try:
        await callback.message.edit_text(text, reply_markup=reply_markup, parse_mode=parse_mode)
    except Exception as e:
        # اگر پیام تغییر نکرده باشد یا خطای دیگری رخ دهد، فقط answer می‌کنیم
        logger.debug(f"خطا در ویرایش پیام: {e}")

def register_track_handlers(dp: Dispatcher):
    dp.callback_query.register(cb_track, F.data == 'track')
    dp.callback_query.register(cb_track_back, F.data == 'track_back')
    dp.callback_query.register(cb_order_history, F.data == 'order_history')
    # پردازش شماره سفارش
    # فقط پیام‌هایی که با ORD- شروع می‌شوند را پردازش می‌کنیم
    dp.message.register(handle_track_order, F.text.startswith('ORD-'))

async def cb_track(callback: types.CallbackQuery):
    """نمایش صفحه پیگیری سفارش"""
    text = (
        "📦 <b>پیگیری سفارش</b>\n\n"
        "🔍 برای پیگیری سفارش خود، یکی از روش‌های زیر را انتخاب کنید:\n\n"
        "📝 <b>روش 1:</b> شماره سفارش خود را ارسال کنید\n"
        "📋 <b>روش 2:</b> مشاهده تاریخچه سفارش‌ها\n\n"
        "💡 <i>شماره سفارش را می‌توانید از ایمیل تایید یا پیام ربات دریافت کنید.</i>"
    )
    await safe_edit_text(callback, text, track_menu_keyboard())
    await callback.answer()

async def cb_track_back(callback: types.CallbackQuery):
    """بازگشت به منوی اصلی"""
    from keyboards.main_menu import main_menu_keyboard
    text = (
        "🏠 <b>منوی اصلی</b>\n\n"
        "از منوی زیر انتخاب کنید:"
    )
    await safe_edit_text(callback, text, main_menu_keyboard())
    await callback.answer()

async def handle_track_order(msg: types.Message):
    """پردازش شماره سفارش"""
    order_id = msg.text.strip()
    
    # جستجوی سفارش در دیتابیس
    order = await get_order(order_id)
    
    if order:
        # تبدیل وضعیت به فارسی
        status_map = {
            'pending': '⏳ در حال پیگیری',
            'processing': '⏳ در حال پردازش',
            'completed': '✅ تکمیل شده',
            'cancelled': '❌ لغو شده'
        }
        status_text = status_map.get(order['status'], order['status'])
        
        # تبدیل قیمت به فرمت خوانا
        price_toman = order['price'] // 10 if order['price'] > 0 else 0
        
        text = (
            f"📦 <b>جزئیات سفارش #{order_id}</b>\n\n"
            f"📊 <b>وضعیت:</b> {status_text}\n"
            f"🎵 <b>سرویس:</b> {order['service'].title()}\n"
            f"📅 <b>پلن:</b> {order['duration']}\n"
            f"💰 <b>مبلغ:</b> {price_toman:,} تومان\n"
            f"📆 <b>تاریخ ثبت:</b> {order['created_at'][:10]}\n\n"
        )
        
        if order['status'] == 'completed':
            text += "✅ سفارش شما با موفقیت تکمیل شده است.\n\n"
        elif order['status'] == 'pending':
            text += "⏳ سفارش شما در حال پیگیری است. به زودی فعال خواهد شد.\n\n"
        else:
            text += "⏳ سفارش شما در حال پردازش است.\n\n"
        
        text += "💬 برای سوالات بیشتر با پشتیبانی تماس بگیرید."
    else:
        text = (
            f"❌ <b>سفارش یافت نشد!</b>\n\n"
            f"شماره سفارش <code>{order_id}</code> در سیستم یافت نشد.\n\n"
            f"🔍 لطفاً شماره سفارش را دوباره بررسی کنید:\n"
            f"• شماره سفارش را از پیام تایید ربات کپی کنید\n"
            f"• مطمئن شوید که شماره را به درستی وارد کرده‌اید\n\n"
            f"💡 می‌توانید از منوی '📋 تاریخچه سفارش‌ها' نیز استفاده کنید."
        )
    
    await msg.answer(text, reply_markup=track_menu_keyboard(), parse_mode='HTML')

async def cb_order_history(callback: types.CallbackQuery):
    """مشاهده تاریخچه سفارش‌ها"""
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
        
        text = "📋 <b>تاریخچه سفارش‌ها</b>\n\n"
        
        for order in orders[:10]:  # حداکثر 10 سفارش آخر
            status_text = status_map.get(order['status'], order['status'])
            price_toman = order['price'] // 10 if order['price'] > 0 else 0
            
            text += (
                f"🎫 <b>سفارش #{order['order_id']}</b>\n"
                f"🎵 {order['service'].title()} - {order['duration']}\n"
                f"📊 وضعیت: {status_text}\n"
                f"💰 مبلغ: {price_toman:,} تومان\n"
                f"📆 تاریخ: {order['created_at'][:10]}\n\n"
            )
        
        if len(orders) > 10:
            text += f"💡 نمایش {len(orders)} سفارش آخر\n\n"
        
        text += "💡 برای جزئیات بیشتر، شماره سفارش را ارسال کنید."
    else:
        text = (
            "📋 <b>تاریخچه سفارش‌ها</b>\n\n"
            "شما هنوز سفارشی ثبت نکرده‌اید.\n\n"
            "💡 برای ثبت سفارش جدید، از منوی اصلی استفاده کنید."
        )
    
    await safe_edit_text(callback, text, track_menu_keyboard())
    await callback.answer()

