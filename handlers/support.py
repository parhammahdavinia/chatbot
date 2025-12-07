import logging
import uuid
from aiogram import Dispatcher, types
from aiogram import F
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from keyboards.main_menu import main_menu_keyboard
from keyboards.support_menu import support_menu_keyboard, faq_keyboard
from utils.database import get_or_create_user, create_ticket, get_user_tickets

logger = logging.getLogger(__name__)

# FSM States برای ایجاد تیکت
class SupportStates(StatesGroup):
    waiting_for_ticket_message = State()  # در انتظار دریافت پیام تیکت

def register_support_handlers(dp: Dispatcher):
    dp.callback_query.register(cb_support, F.data == 'support')
    dp.callback_query.register(cb_support_back, F.data == 'support_back')
    dp.callback_query.register(cb_faq, F.data == 'faq')
    dp.callback_query.register(cb_create_ticket, F.data == 'create_ticket')
    dp.callback_query.register(cb_my_tickets, F.data == 'my_tickets')
    dp.callback_query.register(cb_contact_admin, F.data == 'contact_admin')
    # دریافت پیام تیکت
    dp.message.register(handle_ticket_message, SupportStates.waiting_for_ticket_message)

async def cb_support(callback: types.CallbackQuery):
    """نمایش صفحه پشتیبانی"""
    text = (
        "🎫 <b>پشتیبانی و تیکت</b>\n\n"
        "👋 سلام! ما اینجا هستیم تا به شما کمک کنیم.\n\n"
        "📋 <b>خدمات پشتیبانی:</b>\n"
        "• پاسخ به سوالات متداول\n"
        "• ایجاد تیکت پشتیبانی\n"
        "• مشاهده تیکت‌های قبلی\n"
        "• تماس مستقیم با ادمین\n\n"
        "⏰ <b>ساعات پاسخگویی:</b>\n"
        "🕐 24 ساعته - 7 روز هفته\n\n"
        "💡 <i>برای سوالات سریع، ابتدا بخش سوالات متداول را بررسی کنید.</i>"
    )
    await callback.message.edit_text(text, reply_markup=support_menu_keyboard(), parse_mode='HTML')
    await callback.answer()

async def cb_support_back(callback: types.CallbackQuery):
    """بازگشت به منوی اصلی"""
    from handlers.start import cmd_start
    await cmd_start(callback.message)
    await callback.answer()

async def cb_faq(callback: types.CallbackQuery):
    """نمایش سوالات متداول"""
    text = (
        "❓ <b>سوالات متداول (FAQ)</b>\n\n"
        "📌 سوالات پرتکرار کاربران:\n\n"
        "1️⃣ <b>چگونه سفارش ثبت کنم؟</b>\n"
        "از منوی اصلی، گزینه '🛒 ثبت سفارش' را انتخاب کنید و مراحل را دنبال کنید.\n\n"
        "2️⃣ <b>چقدر طول می‌کشد تا اکانت فعال شود؟</b>\n"
        "معمولاً بین 5 دقیقه تا 2 ساعت پس از تایید پرداخت.\n\n"
        "3️⃣ <b>آیا اکانت‌ها ضمانت دارند؟</b>\n"
        "بله، تمام اکانت‌ها تا آخرین روز اشتراک ضمانت دارند.\n\n"
        "4️⃣ <b>چگونه می‌توانم سفارش را پیگیری کنم؟</b>\n"
        "از منوی اصلی، گزینه '📦 پیگیری سفارش' را انتخاب کنید.\n\n"
        "5️⃣ <b>روش‌های پرداخت چیست؟</b>\n"
        "پرداخت از طریق کیف پول ربات، کارت به کارت و یا درگاه پرداخت.\n\n"
        "6️⃣ <b>آیا امکان تمدید اکانت وجود دارد؟</b>\n"
        "بله، تمام اکانت‌ها قابلیت تمدید نامحدود دارند.\n\n"
        "💬 اگر پاسخ سوال خود را نیافتید، می‌توانید تیکت ایجاد کنید."
    )
    await callback.message.edit_text(text, reply_markup=faq_keyboard(), parse_mode='HTML')
    await callback.answer()

async def cb_create_ticket(callback: types.CallbackQuery, state: FSMContext):
    """ایجاد تیکت جدید"""
    text = (
        "🎫 <b>ایجاد تیکت پشتیبانی</b>\n\n"
        "لطفاً موضوع و متن پیام خود را ارسال کنید.\n\n"
        "📝 <b>نکات مهم:</b>\n"
        "• موضوع را به صورت خلاصه بنویسید\n"
        "• توضیحات کامل و واضح باشد\n"
        "• شماره سفارش (در صورت وجود) را ذکر کنید\n\n"
        "💡 <i>پیام خود را در یک پیام ارسال کنید.</i>\n\n"
        "⏰ زمان پاسخگویی: حداکثر 24 ساعت"
    )
    await callback.message.edit_text(text, parse_mode='HTML')
    await state.set_state(SupportStates.waiting_for_ticket_message)
    await callback.answer("✅ لطفاً پیام خود را ارسال کنید")

async def handle_ticket_message(msg: types.Message, state: FSMContext):
    """دریافت و ثبت پیام تیکت"""
    user_id = msg.from_user.id
    message_text = msg.text.strip()
    
    # ایجاد کاربر در دیتابیس (اگر وجود نداشته باشد)
    await get_or_create_user(
        user_id=user_id,
        username=msg.from_user.username,
        first_name=msg.from_user.first_name
    )
    
    # ایجاد شماره تیکت
    ticket_id = f"T-{uuid.uuid4().hex[:6].upper()}"
    
    # استخراج موضوع (اولین خط یا 50 کاراکتر اول)
    lines = message_text.split('\n')
    subject = lines[0][:50] if lines else message_text[:50]
    if len(subject) < 10:
        subject = "تیکت پشتیبانی"
    
    # ثبت تیکت در دیتابیس
    await create_ticket(ticket_id, user_id, subject, message_text)
    
    text = (
        f"✅ <b>تیکت شما ایجاد شد</b>\n\n"
        f"🎫 <b>شماره تیکت:</b> <code>{ticket_id}</code>\n"
        f"📌 <b>موضوع:</b> {subject}\n\n"
        "🔄 <b>تیکت شما در حال بررسی است</b>\n\n"
        "⏰ زمان پاسخگویی: حداکثر 24 ساعت\n\n"
        "💡 می‌توانید از منوی '📋 تیکت‌های من' وضعیت تیکت خود را بررسی کنید."
    )
    
    await msg.answer(text, reply_markup=support_menu_keyboard(), parse_mode='HTML')
    await state.clear()
    logger.info(f"✅ تیکت ایجاد شد: {ticket_id} برای کاربر {user_id}")

async def cb_my_tickets(callback: types.CallbackQuery):
    """مشاهده تیکت‌های کاربر"""
    user_id = callback.from_user.id
    
    # دریافت تیکت‌های کاربر از دیتابیس
    tickets = await get_user_tickets(user_id)
    
    if tickets:
        status_map = {
            'open': '⏳ در انتظار پاسخ',
            'answered': '✅ پاسخ داده شده',
            'closed': '🔒 بسته شده'
        }
        
        text = "📋 <b>تیکت‌های شما</b>\n\n"
        for ticket in tickets[:10]:  # حداکثر 10 تیکت آخر
            status_text = status_map.get(ticket['status'], ticket['status'])
            text += (
                f"🎫 <b>تیکت #{ticket['ticket_id']}</b>\n"
                f"📌 موضوع: {ticket['subject']}\n"
                f"📊 وضعیت: {status_text}\n"
                f"📆 تاریخ: {ticket['created_at'][:10]}\n\n"
            )
        
        if len(tickets) > 10:
            text += f"💡 نمایش {len(tickets)} تیکت آخر\n\n"
        
        text += "💡 برای مشاهده جزئیات بیشتر، روی تیکت مورد نظر کلیک کنید."
    else:
        text = (
            "📋 <b>تیکت‌های شما</b>\n\n"
            "شما هنوز تیکتی ایجاد نکرده‌اید.\n\n"
            "💡 برای ایجاد تیکت جدید، از منوی پشتیبانی استفاده کنید."
        )
    
    await callback.message.edit_text(text, reply_markup=support_menu_keyboard(), parse_mode='HTML')
    await callback.answer()

async def cb_contact_admin(callback: types.CallbackQuery):
    """تماس مستقیم با ادمین"""
    text = (
        "👨‍💼 <b>تماس با ادمین</b>\n\n"
        "📞 <b>راه‌های ارتباطی:</b>\n\n"
        "💬 <b>تلگرام:</b>\n"
        "@admin_username\n\n"
        "📧 <b>ایمیل:</b>\n"
        "support@example.com\n\n"
        "⏰ <b>ساعات پاسخگویی:</b>\n"
        "24 ساعته - 7 روز هفته\n\n"
        "💡 <i>برای پاسخ سریع‌تر، از طریق ربات تیکت ایجاد کنید.</i>"
    )
    await callback.message.edit_text(text, reply_markup=support_menu_keyboard(), parse_mode='HTML')
    await callback.answer()

