import logging
import uuid
from datetime import datetime
from aiogram import Dispatcher, types, F
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext
from keyboards.order_menu import order_menu_keyboard
from keyboards.stream_menu import stream_menu_keyboard
from keyboards.service_plans import create_service_plans_keyboard
from keyboards.main_menu import main_menu_keyboard
from texts.final_messages import FINAL_MESSAGES
from texts.service_details import format_service_message
from utils.database import get_or_create_user, create_order
from utils.prices import get_price_for_plan

logger = logging.getLogger(__name__)

# FSM States برای ثبت سفارش
class OrderStates(StatesGroup):
    waiting_for_credentials = State()  # در انتظار دریافت ایمیل و پسورد

async def handle_credentials(msg: types.Message, state: FSMContext):
    """دریافت ایمیل و پسورد از کاربر"""
    data = await state.get_data()
    service = data.get('service')
    duration = data.get('duration')
    plan_key = data.get('plan_key')
    
    if not service or not duration:
        await msg.answer("❌ خطا در پردازش سفارش. لطفاً دوباره تلاش کنید.")
        await state.clear()
        return
    
    # دریافت متن پیام کاربر (ایمیل و پسورد)
    credentials = msg.text.strip()
    
    # استخراج ایمیل و پسورد (فرض می‌کنیم کاربر به صورت "email password" یا فقط "email" ارسال می‌کند)
    parts = credentials.split()
    email = parts[0] if len(parts) > 0 else credentials
    password = parts[1] if len(parts) > 1 else ""
    
    # ایجاد شماره سفارش
    order_id = f"ORD-{uuid.uuid4().hex[:8].upper()}"
    
    # دریافت قیمت
    price = get_price_for_plan(service, duration)
    
    # ایجاد کاربر در دیتابیس (اگر وجود نداشته باشد)
    await get_or_create_user(
        user_id=msg.from_user.id,
        username=msg.from_user.username,
        first_name=msg.from_user.first_name
    )
    
    # ثبت سفارش در دیتابیس
    await create_order(
        order_id=order_id,
        user_id=msg.from_user.id,
        service=service,
        plan=plan_key,
        duration=duration,
        price=price,
        email=email,
        password=password
    )
    
    # پیام تایید
    text = (
        "✅ <b>درخواست شما دریافت شد</b>\n\n"
        f"📦 <b>شماره سفارش:</b> <code>{order_id}</code>\n"
        f"🎵 <b>سرویس:</b> {service.title()}\n"
        f"📅 <b>پلن:</b> {duration}\n\n"
        "🔄 <b>سفارش شما در حال پیگیری است</b>\n\n"
        "💡 می‌توانید از منوی '📦 پیگیری سفارش' وضعیت سفارش خود را بررسی کنید."
    )
    
    await msg.answer(text, reply_markup=main_menu_keyboard(), parse_mode='HTML')
    await state.clear()
    logger.info(f"✅ سفارش ثبت شد: {order_id} برای کاربر {msg.from_user.id}")

def register_order_handlers(dp: Dispatcher):
    dp.callback_query.register(cb_order, F.data == 'order')
    dp.callback_query.register(cb_stream, F.data == 'stream')
    dp.callback_query.register(cb_back_main, F.data == 'back_main')
    # service buttons
    svc_prefix = 'svc_'
    dp.callback_query.register(cb_service, F.data.startswith(svc_prefix))
    # plan buttons (مدت اشتراک)
    dp.callback_query.register(cb_plan, F.data.startswith('plan_'))
    # دریافت ایمیل و پسورد
    dp.message.register(handle_credentials, OrderStates.waiting_for_credentials)

async def cb_order(callback: types.CallbackQuery):
    logger.info(f"🛒 کاربر {callback.from_user.id} دکمه 'ثبت سفارش' را زد")
    await callback.message.edit_text('📦 <b>ثبت سفارش</b>\nنوع سرویس را انتخاب کنید:', reply_markup=order_menu_keyboard(), parse_mode='HTML')
    await callback.answer()

async def cb_stream(callback: types.CallbackQuery):
    await callback.message.edit_text('🎧 <b>استریم موزیک</b>\nیک سرویس انتخاب کنید:', reply_markup=stream_menu_keyboard(), parse_mode='HTML')
    await callback.answer()

async def cb_service(callback: types.CallbackQuery):
    data = callback.data  # svc_spotify etc
    service_key = data.replace('svc_','')
    # نمایش پیام تفصیلی سرویس از service_details.py با دکمه‌های مدت اشتراک
    msg = format_service_message(service_key)
    kb = create_service_plans_keyboard(service_key)
    await callback.message.edit_text(msg, reply_markup=kb, parse_mode='HTML')
    await callback.answer()

async def cb_plan(callback: types.CallbackQuery, state: FSMContext):
    # format: plan_{service}_{dur}
    parts = callback.data.split('_')
    logger.info(f"📋 کاربر {callback.from_user.id} مدت اشتراک {callback.data} را انتخاب کرد")
    
    if len(parts) == 3:
        # format: plan_{service}_{dur}
        _, service, dur = parts
        key = f"{service}_{dur}"
    else:
        await callback.answer("❌ خطا در شناسایی مدت اشتراک", show_alert=True)
        return
    
    # ذخیره اطلاعات در state
    await state.update_data(
        service=service,
        duration=dur,
        plan_key=key
    )
    
    # نمایش پیام نهایی از final_messages.py
    msg = FINAL_MESSAGES.get(key)
    if not msg:
        msg = f"📝 {service.title()} - {dur}\nلطفاً اطلاعات لازم را ارسال کنید."
    
    await callback.message.edit_text(msg, parse_mode='HTML')
    await state.set_state(OrderStates.waiting_for_credentials)
    await callback.answer()

async def cb_back_main(callback: types.CallbackQuery):
    from keyboards.main_menu import main_menu_keyboard
    text = (
        "🎉 <b>خوش آمدید!</b>\n\n"
        "ما فروش اکانت پرمیوم اپلیکیشن‌های مختلف را انجام می‌دهیم.\n"
        "⭐ قیمت مناسب\n"
        "⭐ پشتیبانی سریع\n"
        "⭐ ضمانت کامل اکانت\n\n"
        "از منوی زیر انتخاب کنید:"
    )
    await callback.message.edit_text(text, reply_markup=main_menu_keyboard(), parse_mode='HTML')
    await callback.answer()
