import telebot
from telebot.types import ReplyKeyboardMarkup, ReplyKeyboardRemove, InlineKeyboardMarkup, InlineKeyboardButton, KeyboardButton
from telebot.util import antiflood
from requests_forwarder import setup_proxy
from DML import *
from DQL import *
import threading
import time
import os
import requests
from datetime import datetime, timedelta

setup_proxy(proxy_token=os.environ.get("proxy_token"))
API_TOKEN = os.environ.get('API_TOKEN')
admins = [8322986571]
SUPPORT_CID = 8322986571

os.makedirs('Data', exist_ok=True)

bot = telebot.TeleBot(API_TOKEN, num_threads=10)

user_steps = dict()
user_data = dict()
known_users = list()
spam_users = list()

hideboard = ReplyKeyboardRemove()

#   تنظیمات Anti-Spam
# ====================================================

SPAM_LOWER_LIMIT = 0
SPAM_UPPER_LIMIT = 5
SPAM_DECAY_TIME = 60
SPAM_DECAY_AMOUNT = 1
SPAM_ADD_AMOUNT = 1

# ====================================================
#   دیکشنری تو در تو برای دکمه‌های شیشه‌ای
# ====================================================

menu_data = {
    'main': {
        'title': '🏠 منوی اصلی',
        'back': None,
        'buttons': {
            'convert': {'text': '💱 تبدیل ارز', 'next': 'currency'},
            'alert': {'text': '🔔 هشدار قیمتی', 'next': 'alert_main'},
            'history': {'text': '📋 تاریخچه', 'next': 'history_menu'},
            'wallet': {'text': '👛 کیف پول', 'next': 'wallet_menu'},
            'help': {'text': '❓ راهنما', 'next': 'help_menu'},
        }
    },
    'currency': {
        'title': 'انتخاب ارز مبدا',
        'back': 'main',
        'buttons': {
            'USD': {'text': 'دلار', 'next': 'amount'},
            'EUR': {'text': 'یورو', 'next': 'amount'},
            'GBP': {'text': 'پوند', 'next': 'amount'},
            'AED': {'text': 'درهم', 'next': 'amount'},
            'TRY': {'text': 'لیر', 'next': 'amount'},
            'GOLD18': {'text': 'طلای ۱۸', 'next': 'amount'},
            'GOLD24': {'text': 'طلای ۲۴', 'next': 'amount'},
            'COIN': {'text': 'سکه طلا', 'next': 'amount'},
        }
    },
    'amount': {
        'title': 'انتخاب مقدار',
        'back': 'currency',
        'buttons': {
            '10': {'text': '۱۰', 'next': 'confirm'},
            '50': {'text': '۵۰', 'next': 'confirm'},
            '100': {'text': '۱۰۰', 'next': 'confirm'},
            '500': {'text': '۵۰۰', 'next': 'confirm'},
            '1000': {'text': '۱۰۰۰', 'next': 'confirm'},
            'manual': {'text': '✏️ دستی', 'next': 'manual'},
        }
    },
    'confirm': {
        'title': 'تأیید نهایی',
        'back': 'amount',
        'buttons': {
            'confirm': {'text': '✅ تأیید', 'next': 'done'},
            'cancel': {'text': '❌ انصراف', 'next': 'main'},
        }
    },
    'alert_main': {
        'title': 'بخش هشدار قیمتی',
        'back': 'main',
        'buttons': {
            'alert_new': {'text': '➕ هشدار جدید', 'next': 'alert_currency'},
            'alert_list': {'text': '📋 هشدارهای من', 'next': 'alert_list_show'},
        }
    },
    'alert_currency': {
        'title': 'انتخاب ارز برای هشدار',
        'back': 'alert_main',
        'buttons': {
            'USD': {'text': 'دلار', 'next': 'alert_price'},
            'EUR': {'text': 'یورو', 'next': 'alert_price'},
            'GBP': {'text': 'پوند', 'next': 'alert_price'},
            'AED': {'text': 'درهم', 'next': 'alert_price'},
            'TRY': {'text': 'لیر', 'next': 'alert_price'},
            'GOLD18': {'text': 'طلای ۱۸', 'next': 'alert_price'},
            'GOLD24': {'text': 'طلای ۲۴', 'next': 'alert_price'},
            'COIN': {'text': 'سکه طلا', 'next': 'alert_price'},
        }
    },
    'alert_price': {
        'title': 'وارد کردن قیمت هدف',
        'back': 'alert_currency',
        'buttons': {
            'back': {'text': '↩️ بازگشت', 'next': 'alert_currency'},
            'cancel': {'text': '❌ انصراف', 'next': 'main'},
        }
    },
    'alert_list_show': {
        'title': 'لیست هشدارهای شما',
        'back': 'alert_main',
        'buttons': {
            'back': {'text': '↩️ بازگشت', 'next': 'alert_main'},
        }
    },
    'history_menu': {
        'title': 'تاریخچه تراکنش‌ها',
        'back': 'main',
        'buttons': {
            'back': {'text': '↩️ بازگشت', 'next': 'main'},
        }
    },
    'wallet_menu': {
        'title': 'کیف پول شما',
        'back': 'main',
        'buttons': {
            'back': {'text': '↩️ بازگشت', 'next': 'main'},
        }
    },
    'help_menu': {
        'title': 'راهنمای ربات',
        'back': 'main',
        'buttons': {
            'back': {'text': '↩️ بازگشت', 'next': 'main'},
        }
    },
    'done': {
        'title': '✅ تبدیل با موفقیت انجام شد!',
        'back': 'main',
        'buttons': {
            'back': {'text': '↩️ بازگشت به منو', 'next': 'main'},
        }
    },
}

# ====================================================
#   توابع کمکی
# ====================================================

def build_inline_menu(menu_key, selected=None):
    menu = menu_data.get(menu_key)
    if not menu:
        return None
    
    markup = InlineKeyboardMarkup(row_width=3)
    buttons = []
    
    for key, btn_data in menu['buttons'].items():
        text = btn_data['text']
        if selected == key:
            text = f'✅ {text}'
        buttons.append(InlineKeyboardButton(text, callback_data=f'menu_{menu_key}_{key}'))
    
    if 'back' in menu and menu['back']:
        buttons.append(InlineKeyboardButton('↩️ بازگشت', callback_data=f'menu_{menu["back"]}_back'))
    
    buttons.append(InlineKeyboardButton('❌ انصراف', callback_data='menu_main_cancel'))
    
    for i in range(0, len(buttons), 3):
        row = buttons[i:i+3]
        markup.add(*row)
    
    return markup

def get_menu_title(menu_key):
    menu = menu_data.get(menu_key)
    return menu.get('title', '') if menu else ''

# ====================================================
#   توابع Anti-Spam
# ====================================================

def add_spam_score(cid, amount=SPAM_ADD_AMOUNT):
    conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
    cur = conn.cursor()
    cur.execute("SELECT SPAM_SCORE FROM CUSTOMER WHERE CID = %s", (cid,))
    result = cur.fetchone()
    if result:
        new_score = result[0] + amount
        SQL_QUERY = "UPDATE CUSTOMER SET SPAM_SCORE = %s, EXPIRE_SPAM = NOW() WHERE CID = %s;"
        cur.execute(SQL_QUERY, (new_score, cid))
        if new_score >= SPAM_UPPER_LIMIT:
            block_user(cid)
        conn.commit()
        cur.close()
        conn.close()
        return True
    return False

def block_user(cid):
    conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
    cur = conn.cursor()
    SQL_QUERY = "UPDATE CUSTOMER SET IS_BLOCKED = 'YES' WHERE CID = %s;"
    cur.execute(SQL_QUERY, (cid,))
    conn.commit()
    cur.close()
    conn.close()
    return True

def unblock_user(cid):
    conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
    cur = conn.cursor()
    SQL_QUERY = "UPDATE CUSTOMER SET IS_BLOCKED = 'NO', SPAM_SCORE = 0 WHERE CID = %s;"
    cur.execute(SQL_QUERY, (cid,))
    conn.commit()
    cur.close()
    conn.close()
    return True

def decay_spam_scores():
    conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
    cur = conn.cursor()
    expire_time = datetime.now() - timedelta(seconds=SPAM_DECAY_TIME)
    SQL_QUERY = """
        UPDATE CUSTOMER 
        SET SPAM_SCORE = GREATEST(SPAM_SCORE - %s, 0),
            EXPIRE_SPAM = NOW()
        WHERE EXPIRE_SPAM < %s AND SPAM_SCORE > 0 AND IS_BLOCKED = 'NO'
    """
    cur.execute(SQL_QUERY, (SPAM_DECAY_AMOUNT, expire_time))
    SQL_QUERY = """
        UPDATE CUSTOMER 
        SET IS_BLOCKED = 'NO'
        WHERE SPAM_SCORE <= %s AND IS_BLOCKED = 'YES'
    """
    cur.execute(SQL_QUERY, (SPAM_LOWER_LIMIT,))
    conn.commit()
    cur.close()
    conn.close()
    return True

def get_spam_info(cid):
    conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
    cur = conn.cursor(dictionary=True)
    SQL_QUERY = "SELECT SPAM_SCORE, IS_BLOCKED, EXPIRE_SPAM FROM CUSTOMER WHERE CID = %s;"
    cur.execute(SQL_QUERY, (cid,))
    info = cur.fetchone()
    cur.close()
    conn.close()
    return info

def is_spam(cid):
    if cid not in known_users:
        user = get_user_by_cid(cid)
        if not user:
            first_name = bot.get_chat(cid).first_name or ''
            insert_user(cid, first_name)
        known_users.append(cid)
    
    spam_info = get_spam_info(cid)
    if spam_info and spam_info['IS_BLOCKED'] == 'YES':
        return True
    return False

def handle_spam(cid):
    add_spam_score(cid)
    spam_info = get_spam_info(cid)
    if spam_info and spam_info['IS_BLOCKED'] == 'YES':
        bot.send_message(cid, '🚫 شما به دلیل ارسال پیام‌های مکرر بلاک شدید!')
    else:
        remaining = SPAM_UPPER_LIMIT - spam_info['SPAM_SCORE']
        bot.send_message(cid, f'⚠️ لطفاً از ارسال پیام‌های مکرر خودداری کنید!')
        bot.send_message(cid, f'امتیاز اسپم شما: {spam_info["SPAM_SCORE"]}/{SPAM_UPPER_LIMIT}')

def is_spam_detected(cid):
    current_time = time.time()
    last_message_time = user_data.get(cid, {}).get('last_message_time', 0)
    user_data.setdefault(cid, {})['last_message_time'] = current_time
    if current_time - last_message_time < 1:
        return True
    return False

# ====================================================
#   توابع قیمت
# ====================================================

def get_real_prices():
    try:
        url = "https://api.exchangerate-api.com/v4/latest/USD"
        response = requests.get(url, timeout=5)
        if response.status_code == 200:
            data = response.json()
            rates = data['rates']
            return {
                'USD': rates.get('USD', 58000),
                'EUR': rates.get('EUR', 63000),
                'GBP': rates.get('GBP', 73000),
                'AED': rates.get('AED', 15800),
                'TRY': rates.get('TRY', 1800),
                'GOLD18': 2800000,
                'GOLD24': 3700000,
                'COIN': 350000000,
            }
    except:
        pass
    
    return {
        'USD': 58000,
        'EUR': 63000,
        'GBP': 73000,
        'AED': 15800,
        'TRY': 1800,
        'GOLD18': 2800000,
        'GOLD24': 3700000,
        'COIN': 350000000,
    }

def send_message(*args, **kwargs):
    try:
        return bot.send_message(*args, **kwargs)
    except:
        return None

# ====================================================
#   لیستنر
# ====================================================

def listener(messages):
    for m in messages:
        if m.content_type == 'text':
            print(f"{m.chat.first_name} [{m.chat.id}]: {m.text}")
        elif m.content_type == 'contact':
            print(f"{m.chat.first_name} [{m.chat.id}]: new contact received")
        elif m.content_type == 'location':
            print(f"{m.chat.first_name} [{m.chat.id}]: new location received")

bot.set_update_listener(listener)

# ====================================================
#   هندلر دکمه‌های شیشه‌ای
# ====================================================

@bot.callback_query_handler(func=lambda call: True)
def callback_query_handler_method(call):
    cid = call.message.chat.id
    mid = call.message.message_id
    call_id = call.id
    data = call.data
    
    if is_spam(cid):
        bot.answer_callback_query(call_id, 'شما بلاک هستید!')
        return
    
    print(f'cid: {cid}, mid: {mid}, call_id: {call_id}, data: {data}')
    
    if data.startswith('menu_'):
        parts = data.split('_')
        if len(parts) >= 3:
            menu_key = parts[1]
            button_key = parts[2]
            
            if button_key == 'back':
                handle_back(cid, mid, call_id, menu_key)
                return
            
            if button_key == 'cancel':
                handle_cancel(cid, mid, call_id)
                return
            
            handle_button(cid, mid, call_id, menu_key, button_key)
            return
    
    if data == 'nothing':
        bot.answer_callback_query(call_id, 'nothing here')
        return

def handle_button(cid, mid, call_id, menu_key, button_key):
    menu = menu_data.get(menu_key)
    if not menu:
        return
    
    btn_data = menu['buttons'].get(button_key)
    if not btn_data:
        return
    
    next_menu = btn_data.get('next')
    
    if menu_key == 'currency':
        user_data.setdefault(cid, {})
        user_data[cid]['currency'] = button_key
        user_data[cid]['currency_text'] = btn_data['text']
    
    if menu_key == 'amount':
        if button_key != 'manual':
            user_data.setdefault(cid, {})
            user_data[cid]['amount'] = int(button_key)
    
    if next_menu:
        if menu_key == 'currency':
            new_markup = build_inline_menu(menu_key, button_key)
            bot.edit_message_reply_markup(cid, mid, reply_markup=new_markup)
            bot.answer_callback_query(call_id, f'{btn_data["text"]} انتخاب شد')
            time.sleep(0.5)
        
        show_menu(cid, mid, next_menu, call_id)
    else:
        bot.answer_callback_query(call_id, 'عملیات انجام شد')

def handle_back(cid, mid, call_id, menu_key):
    menu = menu_data.get(menu_key)
    if menu and menu.get('back'):
        bot.answer_callback_query(call_id, 'بازگشت')
        show_menu(cid, mid, menu['back'], call_id)

def handle_cancel(cid, mid, call_id):
    bot.answer_callback_query(call_id, 'انصراف')
    user_steps.pop(cid, None)
    user_data.pop(cid, None)
    show_menu(cid, mid, 'main', call_id)

def show_menu(cid, mid, menu_key, call_id=None):
    title = get_menu_title(menu_key)
    content = ''
    
    if menu_key == 'confirm':
        currency = user_data.get(cid, {}).get('currency_text', 'دلار')
        amount = user_data.get(cid, {}).get('amount', 0)
        prices = get_real_prices()
        currency_key = user_data.get(cid, {}).get('currency', 'USD')
        price = prices.get(currency_key, 58000)
        total = amount * price
        content = f'\n\nخلاصه تبدیل:\n─────────────────\nارز: {currency}\nمقدار: {amount}\nنرخ: {price:,} تومان\n─────────────────\nمجموع: {total:,} تومان'
    
    if menu_key == 'done':
        currency = user_data.get(cid, {}).get('currency_text', 'دلار')
        amount = user_data.get(cid, {}).get('amount', 0)
        prices = get_real_prices()
        currency_key = user_data.get(cid, {}).get('currency', 'USD')
        price = prices.get(currency_key, 58000)
        total = amount * price
        
        insert_transaction_data(cid, currency_key, 'TOMAN', amount, price, total)
        user = get_user_by_cid(cid)
        if user:
            update_user_balance(cid, user['BALANCE'] + total)
        
        content = f'\n\n{amount} {currency} = {total:,} تومان'
    
    if menu_key == 'history_menu':
        transactions = get_user_transactions(cid)
        if transactions:
            content = '\n\n─────────────────\n'
            for t in transactions[-5:]:
                content += f"{t['AMOUNT']} {t['FROM_CURRENCY']} = {t['TOTAL']:,} تومان\n{t['REGISTER_DATE']}\n─────────────────\n"
        else:
            content = '\n\nهیچ تراکنشی یافت نشد!'
    
    if menu_key == 'wallet_menu':
        user = get_user_by_cid(cid)
        content = f'\n\nموجودی: {user["BALANCE"]:,} تومان' if user else '\n\nکاربر یافت نشد!'
    
    if menu_key == 'alert_list_show':
        alerts = get_user_alerts(cid)
        if alerts:
            content = '\n\n─────────────────\n'
            for a in alerts:
                content += f"{a['CURRENCY']}: {a['TARGET_PRICE']:,} تومان\n─────────────────\n"
        else:
            content = '\n\nهیچ هشداری ثبت نشده است!'
    
    if menu_key == 'help_menu':
        content = '\n\n─────────────────\nقیمت لحظه ای: نمایش قیمت ارزها و طلا\nکیف پول: نمایش موجودی شما\nتبدیل ارز: تبدیل ارز با ۳ مرحله\nتاریخچه: مشاهده تراکنش‌ها\nهشدار: ثبت و مدیریت هشدار'
    
    new_markup = build_inline_menu(menu_key)
    
    if call_id:
        bot.edit_message_text(f'{title}{content}', cid, mid, reply_markup=new_markup)
        bot.answer_callback_query(call_id, f'منو: {title}')
    else:
        bot.send_message(cid, f'{title}{content}', reply_markup=new_markup)

# ====================================================
#   منوی اصلی (دکمه‌های معمولی)
# ====================================================

def main_menu():
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add('💰 قیمت لحظه ای', '👛 کیف پول من')
    keyboard.add('💱 تبدیل ارز', '📋 تاریخچه')
    keyboard.add('🔔 هشدار قیمتی', '❓ راهنما')
    return keyboard

# ====================================================
#   کامندها و دکمه‌های منو
# ====================================================

@bot.message_handler(commands=['start'])
def send_welcome(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, '🚫 شما بلاک هستید!')
        return
    
    user = get_user_by_cid(cid)
    if not user:
        first_name = message.chat.first_name or ''
        username = message.chat.username or ''
        insert_user(cid, first_name, '', username)
    
    bot.reply_to(message, 'به ربات صرافی خوش آمدید!')
    bot.send_message(cid, 'منوی اصلی:', reply_markup=main_menu())

@bot.message_handler(func=lambda m: m.text == '💰 قیمت لحظه ای')
def show_prices(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, '🚫 شما بلاک هستید!')
        return
    
    if is_spam_detected(cid):
        handle_spam(cid)
        return
    
    prices = get_real_prices()
    
    names = {
        'USD': 'دلار',
        'EUR': 'یورو',
        'GBP': 'پوند',
        'AED': 'درهم',
        'TRY': 'لیر',
        'GOLD18': 'طلای ۱۸',
        'GOLD24': 'طلای ۲۴',
        'COIN': 'سکه طلا',
    }
    
    text = '📊 قیمت لحظه ای:\n─────────────────────\n'
    for key, price in prices.items():
        name = names.get(key, key)
        text += f'{name}: {price:,} تومان\n'
    
    bot.send_message(cid, text, reply_markup=main_menu())

@bot.message_handler(func=lambda m: m.text == '👛 کیف پول من')
def show_wallet(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, '🚫 شما بلاک هستید!')
        return
    
    if is_spam_detected(cid):
        handle_spam(cid)
        return
    
    show_menu(cid, None, 'wallet_menu')

@bot.message_handler(func=lambda m: m.text == '💱 تبدیل ارز')
def convert_start(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, '🚫 شما بلاک هستید!')
        return
    
    if is_spam_detected(cid):
        handle_spam(cid)
        return
    
    show_menu(cid, None, 'currency')

@bot.message_handler(func=lambda m: m.text == '📋 تاریخچه')
def show_history(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, '🚫 شما بلاک هستید!')
        return
    
    if is_spam_detected(cid):
        handle_spam(cid)
        return
    
    show_menu(cid, None, 'history_menu')

@bot.message_handler(func=lambda m: m.text == '🔔 هشدار قیمتی')
def alert_start(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, '🚫 شما بلاک هستید!')
        return
    
    if is_spam_detected(cid):
        handle_spam(cid)
        return
    
    show_menu(cid, None, 'alert_main')

@bot.message_handler(func=lambda m: m.text == '❓ راهنما')
def show_help_menu(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, '🚫 شما بلاک هستید!')
        return
    
    if is_spam_detected(cid):
        handle_spam(cid)
        return
    
    show_menu(cid, None, 'help_menu')

# ====================================================
#   سایر دستورات
# ====================================================

@bot.message_handler(commands=['help'])
def command_help_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, '🚫 شما بلاک هستید!')
        return
    
    help_text = "📋 دستورات:\n─────────────────────\n"
    help_text += "/start - شروع\n/help - راهنما\n"
    help_text += "/get_info - دریافت اطلاعات\n/get_keyboard - دکمه معمولی\n"
    help_text += "/inlineKeyboard - دکمه شیشه‌ای\n/send_photo - ارسال عکس\n"
    help_text += "/send_document - ارسال فایل\n/show_user_info - اطلاعات کاربر\n"
    help_text += "/convert_currency - تبدیل ارز\n/show_prices - قیمت لحظه‌ای\n"
    help_text += "/show_wallet - کیف پول\n/show_history - تاریخچه\n"
    help_text += "/support - پشتیبانی\n/req_contact - شماره تماس\n"
    help_text += "/edit_message - ویرایش پیام\n/delete_message - حذف پیام\n"
    help_text += "/markdown - متن فرمت‌دار\n"
    
    if cid in admins:
        help_text += "\n***** 👑 ادمین *****\n"
        help_text += "/broadcast - ارسال همگانی\n"
        help_text += "/unblock - آنبلاک کاربر\n"
        help_text += "/spam_info - اطلاعات اسپم\n"
    
    bot.send_message(cid, help_text)

@bot.message_handler(commands=['get_info'])
def command_get_info_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, '🚫 شما بلاک هستید!')
        return
    
    bot.send_message(cid, 'نام خود را وارد کنید:')
    user_steps[cid] = 'A'

@bot.message_handler(commands=['get_keyboard'])
def command_get_keyboard_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, '🚫 شما بلاک هستید!')
        return
    
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add('دکمه ۱', 'دکمه ۲')
    keyboard.add('دکمه ۳')
    bot.send_message(cid, 'دکمه‌های معمولی:', reply_markup=keyboard)

@bot.message_handler(commands=['inlineKeyboard'])
def command_inlineKeyboard_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, '🚫 شما بلاک هستید!')
        return
    
    show_menu(cid, None, 'main')

@bot.message_handler(commands=['send_photo'])
def command_send_photo_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, '🚫 شما بلاک هستید!')
        return
    
    bot.send_photo(cid, "https://cdn.pixabay.com/photo/2015/04/23/22/00/tree-736885_1280.jpg", caption="عکس نمونه")

@bot.message_handler(commands=['send_document'])
def command_send_document_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, '🚫 شما بلاک هستید!')
        return
    
    with open('sample.txt', 'w', encoding='utf-8') as f:
        f.write('فایل نمونه\nتاریخ: ' + datetime.now().strftime('%Y-%m-%d %H:%M'))
    with open('sample.txt', 'rb') as f:
        bot.send_document(cid, f, caption="فایل نمونه")
    os.remove('sample.txt')

@bot.message_handler(commands=['show_user_info'])
def command_show_user_info_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, '🚫 شما بلاک هستید!')
        return
    
    user = get_user_by_cid(cid)
    if user:
        info = f"📋 اطلاعات کاربر:\n─────────────────────\nنام: {user['FIRST_NAME']}\n"
        info += f"نام خانوادگی: {user['LAST_NAME']}\nیوزرنیم: {user['USERNAME']}\n"
        info += f"موجودی: {user['BALANCE']:,} تومان\nوضعیت: {user['IS_BLOCKED']}"
        bot.send_message(cid, info)
    else:
        bot.send_message(cid, "❌ کاربر یافت نشد!")

@bot.message_handler(commands=['show_prices'])
def command_show_prices_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, '🚫 شما بلاک هستید!')
        return
    
    show_prices(message)

@bot.message_handler(commands=['show_wallet'])
def command_show_wallet_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, '🚫 شما بلاک هستید!')
        return
    
    show_menu(cid, None, 'wallet_menu')

@bot.message_handler(commands=['show_history'])
def command_show_history_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, '🚫 شما بلاک هستید!')
        return
    
    show_menu(cid, None, 'history_menu')

@bot.message_handler(commands=['convert_currency'])
def command_convert_currency_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, '🚫 شما بلاک هستید!')
        return
    
    show_menu(cid, None, 'currency')

@bot.message_handler(commands=['support'])
def command_support_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, '🚫 شما بلاک هستید!')
        return
    
    bot.send_message(cid, '📩 پیام خود را ارسال کنید تا به پشتیبانی ارسال شود.')
    user_steps[cid] = 'support'

@bot.message_handler(commands=['req_contact'])
def command_req_contact_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, '🚫 شما بلاک هستید!')
        return
    
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(KeyboardButton('📱 ارسال شماره', request_contact=True))
    keyboard.add(KeyboardButton('📍 ارسال موقعیت', request_location=True))
    bot.send_message(cid, '📱 شماره خود را ارسال کنید:', reply_markup=keyboard)

@bot.message_handler(commands=['edit_message'])
def command_edit_message_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, '🚫 شما بلاک هستید!')
        return
    
    sent = bot.send_message(cid, '✏️ این پیام ویرایش میشود...')
    time.sleep(2)
    bot.edit_message_text('✅ پیام ویرایش شد!', cid, sent.message_id)

@bot.message_handler(commands=['delete_message'])
def command_delete_message_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, '🚫 شما بلاک هستید!')
        return
    
    sent = bot.send_message(cid, '🗑️ این پیام حذف میشود...')
    time.sleep(2)
    bot.delete_message(cid, sent.message_id)

@bot.message_handler(commands=['markdown'])
def command_markdown_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, '🚫 شما بلاک هستید!')
        return
    
    text = """*متن پررنگ*
_متن ایتالیک_
__متن زیرخط__
||متن مخفی||
[کلیک کنید](https://t.me/PythonClass2_Bot)"""
    bot.send_message(cid, text, parse_mode="MarkdownV2")

# ====================================================
#   دستورات ادمین
# ====================================================

@bot.message_handler(commands=['broadcast'])
def command_broadcast_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        return
    
    if cid not in admins:
        bot.reply_to(message, '❌ شما دسترسی ندارید!')
        return
    
    bot.send_message(cid, '📢 پیام همگانی را وارد کنید:')
    user_steps[cid] = 'broadcast'

@bot.message_handler(commands=['unblock'])
def command_unblock_handler(message):
    cid = message.chat.id
    if cid not in admins:
        bot.reply_to(message, '❌ شما دسترسی ندارید!')
        return
    
    parts = message.text.split()
    if len(parts) == 2:
        try:
            user_cid = int(parts[1])
            unblock_user(user_cid)
            bot.send_message(cid, f'✅ کاربر {user_cid} آنبلاک شد.')
        except:
            bot.send_message(cid, '❌ فرمت: /unblock CID')
    else:
        bot.send_message(cid, '❌ فرمت: /unblock CID')

@bot.message_handler(commands=['spam_info'])
def command_spam_info_handler(message):
    cid = message.chat.id
    if cid not in admins:
        bot.reply_to(message, '❌ شما دسترسی ندارید!')
        return
    
    parts = message.text.split()
    if len(parts) == 2:
        try:
            user_cid = int(parts[1])
            info = get_spam_info(user_cid)
            if info:
                bot.send_message(cid, f"""
📊 اطلاعات اسپم کاربر {user_cid}:
─────────────────────
امتیاز اسپم: {info['SPAM_SCORE']}/{SPAM_UPPER_LIMIT}
وضعیت: {info['IS_BLOCKED']}
انقضا: {info['EXPIRE_SPAM']}
""")
            else:
                bot.send_message(cid, '❌ کاربر یافت نشد!')
        except:
            bot.send_message(cid, '❌ فرمت: /spam_info CID')
    else:
        bot.send_message(cid, '❌ فرمت: /spam_info CID')

# ====================================================
#   هندلرهای مرحله‌ای
# ====================================================

@bot.message_handler(func=lambda m: user_steps.get(m.chat.id) == 'A')
def user_step_A_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        return
    
    first_name = message.text
    bot.send_message(cid, 'نام خانوادگی را وارد کنید:')
    user_data.setdefault(cid, {'first_name': first_name, 'last_name': ''})
    user_steps[cid] = 'B'

@bot.message_handler(func=lambda m: user_steps.get(m.chat.id) == 'B')
def user_step_B_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        return
    
    last_name = message.text
    first_name = user_data.get(cid, {}).get('first_name')
    bot.send_message(cid, f'نام کامل: {first_name} {last_name}')
    user_steps.pop(cid, None)
    user_data.pop(cid, None)

@bot.message_handler(func=lambda m: user_steps.get(m.chat.id) == 'support')
def handle_support(message):
    cid = message.chat.id
    if is_spam(cid):
        return
    
    bot.forward_message(SUPPORT_CID, cid, message.message_id)
    bot.send_message(cid, '✅ پیام به پشتیبانی ارسال شد.')
    user_steps.pop(cid, None)

@bot.message_handler(func=lambda m: user_steps.get(m.chat.id) == 'broadcast')
def handle_broadcast(message):
    cid = message.chat.id
    if cid not in admins:
        return
    
    users = get_all_users()
    count = 0
    for user in users:
        try:
            antiflood(bot.send_message, user['CID'], message.text)
            count += 1
        except:
            pass
    
    bot.send_message(cid, f'✅ پیام برای {count} کاربر ارسال شد.')
    user_steps.pop(cid, None)

# ====================================================
#   دریافت Contact و Location
# ====================================================

@bot.message_handler(content_types=['contact'])
def content_contact_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        return
    
    phone = message.contact.phone_number
    user_cid = message.contact.user_id
    
    if user_cid == cid:
        update_phone(cid, phone)
        bot.send_message(cid, f'✅ شماره ثبت شد: {phone}')
    else:
        bot.send_message(cid, '❌ لطفاً شماره خود را ارسال کنید.')

@bot.message_handler(content_types=['location'])
def content_location_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        return
    
    lat = message.location.latitude
    lon = message.location.longitude
    bot.send_message(cid, f'📍 موقعیت: {lat}, {lon}')

# ====================================================
#   Multithreading - کارگرهای پس‌زمینه
# ====================================================

def worker():
    global known_users
    while True:
        try:
            users = get_all_users()
            known_users = [user['CID'] for user in users]
            print(f'🔄 Worker: {len(known_users)} کاربر در دیتابیس')
        except Exception as e:
            print(f'❌ Worker error: {e}')
        time.sleep(30)

def spam_worker():
    while True:
        try:
            decay_spam_scores()
            print(f'🔄 اسپم دیکی شد در {datetime.now()}')
        except Exception as e:
            print(f'❌ خطا در دیکی اسپم: {e}')
        time.sleep(SPAM_DECAY_TIME)

# اجرای تردها
threading.Thread(target=worker, daemon=True).start()
threading.Thread(target=spam_worker, daemon=True).start()

# ====================================================
#   هندلر سایر پیام‌ها
# ====================================================

@bot.message_handler(func=lambda message: True)
def echo_message(message):
    cid = message.chat.id
    if is_spam(cid):
        return
    
    if is_spam_detected(cid):
        handle_spam(cid)
        return
    
    bot.reply_to(message, '❌ لطفاً از دکمه‌های منو یا دستورات استفاده کنید.')

# ====================================================
#   اجرا
# ====================================================

if __name__ == "__main__":
    print("🤖 Bot starting...")
    print("📱 Connected to Telegram")
    
    try:
        bot.infinity_polling(skip_pending=True)
    except Exception as e:
        print(f"❌ Error: {e}")