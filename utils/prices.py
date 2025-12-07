"""تابع استخراج قیمت از final_messages"""
import re
from texts.final_messages import FINAL_MESSAGES

def extract_price_from_message(message: str) -> int:
    """استخراج قیمت از پیام (به تومان)"""
    # جستجوی الگوی "💰 هزینه: X,XXX,XXX تومان"
    match = re.search(r'💰 هزینه:\s*([\d,]+)', message)
    if match:
        price_str = match.group(1).replace(',', '')
        return int(price_str)
    return 0

def get_price_for_plan(service: str, duration: str) -> int:
    """دریافت قیمت برای یک پلن خاص"""
    key = f"{service}_{duration}"
    message = FINAL_MESSAGES.get(key, "")
    if message:
        return extract_price_from_message(message)
    return 0

# دیکشنری قیمت‌ها برای دسترسی سریع
PRICES = {}
for key, message in FINAL_MESSAGES.items():
    price = extract_price_from_message(message)
    if price > 0:
        PRICES[key] = price

