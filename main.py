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
import openpyxl
from openpyxl.styles import Font, Alignment
from datetime import datetime, timedelta

# ====================================================
#   تنظیمات اولیه
# ====================================================

setup_proxy(os.environ.get('proxy_token'))
API_TOKEN = os.environ.get('API_TOKEN')
admins = [8322986571]
SUPPORT_CID = 8322986571

os.makedirs('Data', exist_ok=True)
os.makedirs('Invoices', exist_ok=True)

bot = telebot.TeleBot(API_TOKEN, num_threads=10)

user_steps = dict()
user_data = dict()
known_users = list()
spam_users = list()

hideboard = ReplyKeyboardRemove()

# ====================================================
#   تنظیمات Anti-Spam
# ====================================================

SPAM_LOWER_LIMIT = 0
SPAM_UPPER_LIMIT = 5
SPAM_DECAY_TIME = 60
SPAM_DECAY_AMOUNT = 1
SPAM_ADD_AMOUNT = 1

# ====================================================
#   منوی اصلی (دکمه‌های معمولی)
# ====================================================

def main_menu():
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add('قیمت لحظه ای', 'کیف پول من')
    keyboard.add('تبدیل ارز', 'تاریخچه')
    keyboard.add('هشدار قیمتی', 'راهنما')
    return keyboard

# ====================================================
#   دیکشنری تو در تو برای دکمه‌های شیشه‌ای
# ====================================================

menu_data = {
    'main': {
        'title': 'منوی اصلی', 'back': None,
        'buttons': {
            'convert': {'text': 'تبدیل ارز', 'next': 'currency'},
            'alert': {'text': 'هشدار قیمتی', 'next': 'alert_main'},
            'history': {'text': 'تاریخچه', 'next': 'history_menu'},
            'wallet': {'text': 'کیف پول', 'next': 'wallet_menu'},
            'help': {'text': 'راهنما', 'next': 'help_menu'},
        }
    },
    'currency': {
        'title': 'ارز/دارایی مبدا را انتخاب کنید:', 'back': 'main',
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
        'title': 'مقدار را انتخاب کنید:', 'back': 'currency',
        'buttons': {
            '10': {'text': '۱۰', 'next': 'confirm'},
            '50': {'text': '۵۰', 'next': 'confirm'},
            '100': {'text': '۱۰۰', 'next': 'confirm'},
            '500': {'text': '۵۰۰', 'next': 'confirm'},
            '1000': {'text': '۱۰۰۰', 'next': 'confirm'},
            'manual': {'text': 'دستی', 'next': 'manual'},
        }
    },
    'manual': {
        'title': 'مقدار را وارد کنید:', 'back': 'amount',
        'buttons': {'back': {'text': 'بازگشت', 'next': 'amount'}, 'cancel': {'text': 'انصراف', 'next': 'main'}}
    },
    'confirm': {
        'title': 'تأیید نهایی خرید', 'back': 'amount',
        'buttons': {'confirm': {'text': '✅ تأیید خرید', 'next': 'done'}, 'cancel': {'text': '❌ انصراف', 'next': 'main'}}
    },
    'alert_main': {
        'title': 'بخش هشدار قیمتی', 'back': 'main',
        'buttons': {
            'alert_new': {'text': '➕ هشدار جدید', 'next': 'alert_currency'},
            'alert_list': {'text': '📋 هشدارهای من', 'next': 'alert_list_show'},
        }
    },
    'alert_currency': {
        'title': 'ارز/دارایی را انتخاب کنید:', 'back': 'alert_main',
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
        'title': 'قیمت هدف را وارد کنید:', 'back': 'alert_currency',
        'buttons': {'back': {'text': 'بازگشت', 'next': 'alert_currency'}, 'cancel': {'text': 'انصراف', 'next': 'main'}}
    },
    'alert_confirm': {
        'title': 'تأیید هشدار', 'back': 'alert_price',
        'buttons': {'confirm': {'text': '✅ تأیید و ثبت', 'next': 'alert_saved'}, 'cancel': {'text': '❌ انصراف', 'next': 'main'}}
    },
    'alert_saved': {
        'title': '✅ هشدار با موفقیت ثبت شد!', 'back': 'main',
        'buttons': {'back': {'text': 'بازگشت به منو', 'next': 'main'}}
    },
    'alert_list_show': {
        'title': 'لیست هشدارهای شما', 'back': 'alert_main',
        'buttons': {'back': {'text': 'بازگشت', 'next': 'alert_main'}}
    },
    'history_menu': {
        'title': 'تاریخچه تراکنش‌ها', 'back': 'main',
        'buttons': {'back': {'text': 'بازگشت به منو', 'next': 'main'}}
    },
    'wallet_menu': {
        'title': 'کیف پول شما', 'back': 'main',
        'buttons': {'back': {'text': 'بازگشت به منو', 'next': 'main'}}
    },
    'help_menu': {
        'title': 'راهنمای ربات', 'back': 'main',
        'buttons': {'back': {'text': 'بازگشت به منو', 'next': 'main'}}
    },
    'done': {
        'title': 'تبدیل با موفقیت انجام شد!', 'back': 'main',
        'buttons': {'back': {'text': 'بازگشت به منو', 'next': 'main'}}
    },
}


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
        buttons.append(InlineKeyboardButton(text, callback_data=f'menu|{menu_key}|{key}'))

    if menu.get('back'):
        buttons.append(InlineKeyboardButton('⬅️ بازگشت', callback_data=f'menu|{menu["back"]}|back'))

    if menu_key != 'main':
        buttons.append(InlineKeyboardButton('❌ انصراف', callback_data='menu|main|cancel'))

    for i in range(0, len(buttons), 3):
        markup.add(*buttons[i:i+3])
    return markup


def get_menu_title(menu_key):
    menu = menu_data.get(menu_key)
    return menu.get('title', '') if menu else ''


def safe_edit_or_send(cid, mid, text, reply_markup=None, call_id=None):
    try:
        if mid is not None:
            bot.edit_message_text(text, cid, mid, reply_markup=reply_markup)
        else:
            bot.send_message(cid, text, reply_markup=reply_markup)
    except Exception as e:
        print(f'edit/send menu error: {e}')
        if mid is not None:
            try:
                bot.send_message(cid, text, reply_markup=reply_markup)
            except Exception as e2:
                print(f'send fallback error: {e2}')
    finally:
        if call_id:
            try:
                bot.answer_callback_query(call_id)
            except Exception:
                pass


# ====================================================
#   توابع Anti-Spam
# ====================================================

def add_spam_score(cid, amount=SPAM_ADD_AMOUNT):
    try:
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
    except:
        pass
    return False

def block_user(cid):
    try:
        conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
        cur = conn.cursor()
        SQL_QUERY = "UPDATE CUSTOMER SET IS_BLOCKED = 'YES' WHERE CID = %s;"
        cur.execute(SQL_QUERY, (cid,))
        conn.commit()
        cur.close()
        conn.close()
        return True
    except:
        pass
    return False

def unblock_user(cid):
    try:
        conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
        cur = conn.cursor()
        SQL_QUERY = "UPDATE CUSTOMER SET IS_BLOCKED = 'NO', SPAM_SCORE = 0 WHERE CID = %s;"
        cur.execute(SQL_QUERY, (cid,))
        conn.commit()
        cur.close()
        conn.close()
        return True
    except:
        pass
    return False

def decay_spam_scores():
    try:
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
    except:
        pass
    return False

def get_spam_info(cid):
    try:
        conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
        cur = conn.cursor(dictionary=True)
        SQL_QUERY = "SELECT SPAM_SCORE, IS_BLOCKED, EXPIRE_SPAM FROM CUSTOMER WHERE CID = %s;"
        cur.execute(SQL_QUERY, (cid,))
        info = cur.fetchone()
        cur.close()
        conn.close()
        return info
    except:
        pass
    return None

def is_spam(cid):
    try:
        if cid not in known_users:
            user = get_user_by_cid(cid)
            if not user:
                first_name = bot.get_chat(cid).first_name or ''
                insert_user(cid, first_name)
            known_users.append(cid)
        spam_info = get_spam_info(cid)
        if spam_info and spam_info['IS_BLOCKED'] == 'YES':
            return True
    except:
        pass
    return False

def handle_spam(cid):
    add_spam_score(cid)
    spam_info = get_spam_info(cid)
    if spam_info and spam_info['IS_BLOCKED'] == 'YES':
        bot.send_message(cid, 'شما بلاک هستید!')
    else:
        remaining = SPAM_UPPER_LIMIT - spam_info['SPAM_SCORE']
        bot.send_message(cid, f'امتیاز اسپم شما: {spam_info["SPAM_SCORE"]}/{SPAM_UPPER_LIMIT}')

def is_spam_detected(cid):
    current_time = time.time()
    last_message_time = user_data.get(cid, {}).get('last_message_time', 0)
    user_data.setdefault(cid, {})['last_message_time'] = current_time
    if current_time - last_message_time < 1:
        return True
    return False

# ====================================================
#   توابع قیمت (API جدید با قیمت‌های ثابت طلا و سکه)
# ====================================================

_price_cache = {'data': None, 'timestamp': 0}
PRICE_CACHE_TTL = 600  # ۱۰ دقیقه

def get_real_prices():
    global _price_cache
    
    if _price_cache['data'] and (time.time() - _price_cache['timestamp'] < PRICE_CACHE_TTL):
        return _price_cache['data']
    
    try:
        # دریافت قیمت ارزها
        url = "https://api.exchangerate-api.com/v4/latest/USD"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        rates = data.get('rates', {})
        
        usd_to_irr = 58000
        
        gold_18_price = 2800000   # طلای ۱۸ عیار
        gold_24_price = 3700000   # طلای ۲۴ عیار
        coin_price = 350000000    # سکه طلا
        
        prices = {
            "USD": rates.get("USD", 0) * usd_to_irr,
            "EUR": rates.get("EUR", 0) * usd_to_irr,
            "GBP": rates.get("GBP", 0) * usd_to_irr,
            "AED": rates.get("AED", 0) * usd_to_irr,
            "TRY": rates.get("TRY", 0) * usd_to_irr,
            "GOLD18": gold_18_price,
            "GOLD24": gold_24_price,
            "COIN": coin_price,
        }
        
        _price_cache['data'] = prices
        _price_cache['timestamp'] = time.time()
        print(f"✅ Prices updated at {datetime.now().strftime('%H:%M:%S')}")
        return prices
        
    except Exception as e:
        print(f"❌ get_real_prices error: {e}")
    
    return _price_cache['data'] or {
        "USD": 0, "EUR": 0, "GBP": 0, "AED": 0, "TRY": 0,
        "GOLD18": 0, "GOLD24": 0, "COIN": 0,
    }

# ====================================================
#   چک کردن هشدارها
# ====================================================

def check_alerts_worker():
    while True:
        try:
            prices = get_real_prices() or {}
            alerts = get_all_active_alerts()
            
            for alert in alerts:
                current_price = prices.get(alert['CURRENCY'], 0)
                target_price = alert['TARGET_PRICE']
                
                if current_price == 0:
                    continue
                
                # استفاده از بک‌تیک برای CONDITION
                if alert.get('CONDITION') == 'ABOVE' and current_price >= target_price:
                    bot.send_message(
                        alert['USER_CID'],
                        f'هشدار! {alert["CURRENCY"]} به {current_price:,} رسید.'
                    )
                    deactivate_alert(alert['ID'])
                    
                elif alert.get('CONDITION') == 'BELOW' and current_price <= target_price:
                    bot.send_message(
                        alert['USER_CID'],
                        f'هشدار! {alert["CURRENCY"]} به {current_price:,} رسید.'
                    )
                    deactivate_alert(alert['ID'])
            
            time.sleep(60)
            
        except:
            time.sleep(60)

# ====================================================
#   لیستنر
# ====================================================

def listener(messages):
    for m in messages:
        if m.content_type == 'text':
            print(f"{m.chat.first_name} [{m.chat.id}]: {m.text}")

bot.set_update_listener(listener)

# ====================================================
#   هندلر دکمه‌های شیشه‌ای
# ====================================================

@bot.callback_query_handler(func=lambda call: True)
def callback_query_handler_method(call):
    cid = call.message.chat.id
    mid = call.message.message_id
    call_id = call.id
    data = call.data or ''

    if is_spam(cid):
        bot.answer_callback_query(call_id, 'شما بلاک هستید!')
        return

    print(f'cid: {cid}, mid: {mid}, call_id: {call_id}, data: {data}')

    if data.startswith('menu|'):
        parts = data.split('|', 2)
        if len(parts) != 3:
            bot.answer_callback_query(call_id, 'دستور نامعتبر')
            return
        menu_key, button_key = parts[1], parts[2]

        if button_key == 'back':
            handle_back(cid, mid, call_id, menu_key)
            return
        if button_key == 'cancel':
            handle_cancel(cid, mid, call_id)
            return

        handle_button(cid, mid, call_id, menu_key, button_key)
        return

    if data.startswith('history|page|'):
        try:
            page = int(data.rsplit('|', 1)[1])
        except ValueError:
            bot.answer_callback_query(call_id, 'صفحه نامعتبر')
            return
        user_data.setdefault(cid, {})['history_page'] = page
        show_history_page(cid, mid, page, call_id)
        return

    bot.answer_callback_query(call_id, 'دستور نامعتبر')


def handle_button(cid, mid, call_id, menu_key, button_key):
    menu = menu_data.get(menu_key)
    if not menu:
        bot.answer_callback_query(call_id, 'منو پیدا نشد')
        return

    btn_data = menu['buttons'].get(button_key)
    if not btn_data:
        bot.answer_callback_query(call_id, 'دکمه نامعتبر')
        return

    if menu_key == 'currency':
        user_data.setdefault(cid, {})['currency'] = button_key
        user_data[cid]['currency_text'] = btn_data['text']

    if menu_key == 'amount':
        if button_key == 'manual':
            user_steps[cid] = 'convert_manual'
            safe_edit_or_send(cid, mid, 'مقدار را وارد کنید:', build_inline_menu('manual'), call_id)
            return
        user_data.setdefault(cid, {})['amount'] = int(button_key)

    if menu_key == 'alert_currency':
        user_data.setdefault(cid, {})['alert_currency'] = button_key
        user_data[cid]['alert_currency_text'] = btn_data['text']
        user_steps[cid] = 'alert_price_manual'
        safe_edit_or_send(
            cid, mid,
            f'قیمت هدف را برای {btn_data["text"]} وارد کنید:',
            build_inline_menu('alert_price'), call_id
        )
        return

    if menu_key == 'alert_confirm' and button_key == 'confirm':
        currency = user_data.get(cid, {}).get('alert_currency')
        currency_text = user_data.get(cid, {}).get('alert_currency_text', 'دلار')
        target_price = user_data.get(cid, {}).get('alert_target_price')
        if not currency or target_price is None:
            bot.answer_callback_query(call_id, 'اطلاعات هشدار ناقص است')
            return

        aid = insert_alert(cid, currency, target_price, 'ABOVE')
        if aid is None:
            bot.answer_callback_query(call_id, 'ثبت هشدار ناموفق بود')
            return

        user_steps.pop(cid, None)
        user_data.pop(cid, None)
        bot.answer_callback_query(call_id, 'هشدار ثبت شد')
        try:
            bot.edit_message_text(
                f'✅ هشدار ثبت شد\n\n{currency_text}: {target_price:,} تومان\n\n'
                'هر وقت قیمت به این مقدار یا بیشتر برسد، به شما اطلاع می‌دهیم.',
                cid, mid, reply_markup=build_inline_menu('alert_saved')
            )
        except Exception as e:
            print(f'alert confirm edit error: {e}')
        return

    if menu_key == 'alert_confirm' and button_key == 'cancel':
        handle_cancel(cid, mid, call_id)
        return

    next_menu = btn_data.get('next')
    if next_menu == 'done':
        user_steps[cid] = 'CONVERT_CONFIRM'

    if next_menu:
        show_menu(cid, mid, next_menu, call_id)
    else:
        bot.answer_callback_query(call_id, 'عملیات انجام شد')


def handle_back(cid, mid, call_id, menu_key):
    menu = menu_data.get(menu_key)
    if not menu or not menu.get('back'):
        bot.answer_callback_query(call_id, 'منوی اصلی')
        handle_cancel(cid, mid, call_id)
        return

    if menu_key in ('alert_price', 'alert_confirm', 'alert_currency', 'alert_main'):
        user_steps.pop(cid, None)
    if menu_key in ('manual', 'confirm', 'amount', 'currency'):
        user_steps.pop(cid, None)

    show_menu(cid, mid, menu['back'], call_id)


def handle_cancel(cid, mid, call_id):
    user_steps.pop(cid, None)
    user_data.pop(cid, None)
    try:
        bot.answer_callback_query(call_id, 'انصراف')
    except Exception:
        pass
    try:
        bot.edit_message_text('عملیات لغو شد.', cid, mid)
    except Exception:
        pass
    bot.send_message(cid, 'منوی اصلی:', reply_markup=main_menu())


def generate_invoice_file(cid, currency, amount, price, total, tid):
    try:
        filename = os.path.join('Invoices', f'invoice_{cid}_{datetime.now():%Y%m%d_%H%M%S}.xlsx')
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = 'فاکتور'

        ws['A1'] = 'فاکتور صرافی'
        ws['A1'].font = Font(bold=True, size=16)
        ws.merge_cells('A1:B1')
        ws['A1'].alignment = Alignment(horizontal='center')

        rows = [
            ('شماره تراکنش', tid or '-'),
            ('شناسه کاربر', cid),
            ('تاریخ', datetime.now().strftime('%Y-%m-%d %H:%M:%S')),
            ('دارایی', currency),
            ('مقدار', amount),
            ('نرخ واحد', price),
            ('مبلغ کل', total),
            ('واحد مبلغ', 'تومان'),
        ]
        for row, (label, value) in enumerate(rows, start=3):
            ws.cell(row=row, column=1, value=label).font = Font(bold=True)
            ws.cell(row=row, column=2, value=value)

        ws.column_dimensions['A'].width = 20
        ws.column_dimensions['B'].width = 28
        for row in ws.iter_rows(min_row=3, max_row=3+len(rows)-1, min_col=1, max_col=2):
            for cell in row:
                cell.alignment = Alignment(horizontal='right')

        wb.save(filename)
        return filename
    except Exception as e:
        print(f'generate_invoice_file error: {e}')
        return None


def show_menu(cid, mid, menu_key, call_id=None):
    title = get_menu_title(menu_key)
    content = ''

    if menu_key == 'confirm':
        data = user_data.get(cid, {})
        currency = data.get('currency_text', 'دلار')
        amount = data.get('amount', 0)
        prices = get_real_prices() or {}
        currency_key = data.get('currency', 'USD')
        price = prices.get(currency_key, 0)
        if price <= 0:
            content = '\n\n❌ قیمت این دارایی در حال حاضر در دسترس نیست. لطفاً بعداً دوباره تلاش کنید.'
        else:
            total = amount * price
            user_data[cid]['price'] = price
            user_data[cid]['total'] = total
            content = f'\n\nدارایی: {currency}\nمقدار: {amount:,}\nنرخ: {price:,.0f} تومان\nمبلغ کل: {total:,.0f} تومان'

    if menu_key == 'done':
        data = user_data.get(cid, {})
        currency = data.get('currency_text', 'دلار')
        amount = data.get('amount', 0)
        currency_key = data.get('currency', 'USD')
        price = data.get('price', 0)
        total = data.get('total', 0)

        if price <= 0 or total <= 0:
            bot.answer_callback_query(call_id, 'قیمت معتبر نیست') if call_id else None
            return

        user = get_user_by_cid(cid)
        if not user:
            safe_edit_or_send(cid, mid, '❌ کاربر یافت نشد.', build_inline_menu('main'), call_id)
            return

        tid = insert_transaction(cid, currency_key, 'TOMAN', amount, price, total)
        if tid is None:
            safe_edit_or_send(cid, mid, '❌ ثبت تراکنش ناموفق بود.', build_inline_menu('main'), call_id)
            return

        update_balance(cid, user.get('BALANCE', 0) + total)
        invoice_file = generate_invoice_file(cid, currency, amount, price, total, tid)

        user_steps.pop(cid, None)
        user_data.pop(cid, None)

        try:
            bot.answer_callback_query(call_id, 'تراکنش ثبت شد') if call_id else None
            bot.edit_message_text(
                f'✅ تبدیل با موفقیت انجام شد!\n\n{amount:,} {currency} = {total:,.0f} تومان',
                cid, mid, reply_markup=build_inline_menu('done')
            )
        except Exception as e:
            print(f'done edit error: {e}')
            bot.send_message(cid, f'✅ تبدیل با موفقیت انجام شد!\n\n{amount:,} {currency} = {total:,.0f} تومان')

        if invoice_file:
            try:
                with open(invoice_file, 'rb') as f:
                    bot.send_document(cid, f, caption='📄 فاکتور تراکنش')
                os.remove(invoice_file)
            except Exception as e:
                print(f'invoice send error: {e}')
        return

    if menu_key == 'history_menu':
        show_history_page(cid, mid, 0, call_id)
        return

    if menu_key == 'wallet_menu':
        user = get_user_by_cid(cid)
        content = f'\n\nموجودی: {user.get("BALANCE", 0):,.0f} تومان' if user else '\n\nکاربر یافت نشد!'

    if menu_key == 'alert_list_show':
        alerts = get_user_alerts(cid)
        if not alerts:
            user_steps.pop(cid, None)
            user_data.pop(cid, None)
            if call_id:
                try:
                    bot.answer_callback_query(call_id, 'هشدار یافت نشد')
                except Exception:
                    pass
            try:
                bot.edit_message_text('❌ هشدار یافت نشد.', cid, mid)
            except Exception:
                bot.send_message(cid, '❌ هشدار یافت نشد.')
            bot.send_message(cid, 'منوی اصلی:', reply_markup=main_menu())
            return

        content = '\n\n─────────────────\n'
        for a in alerts:
            currency = a.get('CURRENCY', '-')
            target = a.get('TARGET_PRICE', 0)
            condition = '≥' if a.get('CONDITION') == 'ABOVE' else '≤'
            content += f'🔔 {currency}  {condition}  {target:,.0f} تومان\n─────────────────\n'

    if menu_key == 'alert_price':
        currency_text = user_data.get(cid, {}).get('alert_currency_text', 'دلار')
        content = f'\n\nلطفاً قیمت هدف {currency_text} را به تومان وارد کنید.'

    if menu_key == 'alert_confirm':
        data = user_data.get(cid, {})
        currency_text = data.get('alert_currency_text', 'دلار')
        target = data.get('alert_target_price', 0)
        content = f'\n\nدارایی: {currency_text}\nقیمت هدف: {target:,.0f} تومان\n\n'
        content += 'اگر قیمت به این مقدار یا بیشتر برسد، پیام هشدار برای شما ارسال می‌شود.'

    if menu_key == 'help_menu':
        content = '\n\n─────────────────\nقیمت لحظه‌ای: نمایش قیمت\nکیف پول: موجودی شما\nتبدیل ارز: تبدیل و ثبت تراکنش\nتاریخچه: تراکنش‌ها\nهشدار: ثبت و مشاهده هشدارها'

    markup = build_inline_menu(menu_key)
    safe_edit_or_send(cid, mid, f'{title}{content}', markup, call_id)


def show_history_page(cid, mid, page, call_id=None):
    transactions = get_user_transactions(cid)
    
    if not transactions:
        content = '\n\nهیچ تراکنشی یافت نشد!'
        markup = build_inline_menu('history_menu')
        if call_id:
            bot.edit_message_text(f'تاریخچه{content}', cid, mid, reply_markup=markup)
            bot.answer_callback_query(call_id, 'تاریخچه')
        else:
            bot.send_message(cid, f'تاریخچه{content}', reply_markup=markup)
        return
    
    total_pages = (len(transactions) + 4) // 5
    if page >= total_pages:
        page = total_pages - 1
    if page < 0:
        page = 0
    
    start = page * 5
    end = start + 5
    page_items = transactions[start:end]
    
    content = '\n\n─────────────────\n'
    for t in page_items:
        content += f"{t['AMOUNT']} {t['FROM_CURRENCY']} = {t['TOTAL']:,} تومان\n{t['REGISTER_DATE']}\n─────────────────\n"
    
    markup = InlineKeyboardMarkup()
    if page > 0:
        markup.add(InlineKeyboardButton('⬅️ قبلی', callback_data=f'history|page|{page-1}'))
    if page < total_pages - 1:
        markup.add(InlineKeyboardButton('➡️ بعدی', callback_data=f'history|page|{page+1}'))
    markup.add(InlineKeyboardButton('بازگشت به منو', callback_data='menu|main|back'))
    
    user_data.setdefault(cid, {})['history_page'] = page
    text = f"تاریخچه (صفحه {page+1}/{total_pages}){content}"
    
    if call_id:
        bot.edit_message_text(text, cid, mid, reply_markup=markup)
        bot.answer_callback_query(call_id, f'صفحه {page+1}')
    else:
        bot.send_message(cid, text, reply_markup=markup)

# ====================================================
#   هندلر مقدار دستی
# ====================================================

@bot.message_handler(func=lambda m: user_steps.get(m.chat.id) == 'convert_manual')
def handle_convert_manual(message):
    cid = message.chat.id
    if is_spam(cid):
        return
    try:
        amount = int(message.text.replace(',', '').replace('٬', '').strip())
        if amount <= 0:
            raise ValueError

        user_data.setdefault(cid, {})['amount'] = amount
        currency = user_data[cid].get('currency_text', 'دلار')
        prices = get_real_prices() or {}
        currency_key = user_data[cid].get('currency', 'USD')
        price = prices.get(currency_key, 0)
        if price <= 0:
            bot.send_message(cid, '❌ قیمت این دارایی در حال حاضر در دسترس نیست.')
            return

        total = amount * price
        user_data[cid]['price'] = price
        user_data[cid]['total'] = total
        user_steps[cid] = 'CONVERT_CONFIRM'

        content = (f'تأیید نهایی\n\nدارایی: {currency}\nمقدار: {amount:,}\n'
                   f'نرخ: {price:,.0f} تومان\nمبلغ کل: {total:,.0f} تومان')
        bot.send_message(cid, content, reply_markup=build_inline_menu('confirm'))
    except ValueError:
        bot.send_message(cid, '❌ لطفاً یک عدد صحیح و بزرگ‌تر از صفر وارد کنید.')


# ====================================================
#   هندلر قیمت هدف هشدار
# ====================================================

@bot.message_handler(func=lambda m: user_steps.get(m.chat.id) == 'alert_price_manual')
def handle_alert_price_manual(message):
    cid = message.chat.id
    if is_spam(cid):
        return

    try:
        target_price = int(message.text.replace(',', '').replace('٬', '').strip())
        if target_price <= 0:
            raise ValueError

        data = user_data.get(cid, {})
        currency = data.get('alert_currency')
        currency_text = data.get('alert_currency_text', 'دلار')
        if not currency:
            bot.send_message(cid, '❌ ابتدا ارز را انتخاب کنید.')
            user_steps.pop(cid, None)
            return

        user_data[cid]['alert_target_price'] = target_price
        user_steps[cid] = 'ALERT_CONFIRM'

        bot.send_message(
            cid,
            f'🔔 تأیید هشدار\n\nدارایی: {currency_text}\n'
            f'قیمت هدف: {target_price:,} تومان\n\n'
            'اگر قیمت به این مقدار یا بیشتر برسد، به شما اطلاع می‌دهیم.',
            reply_markup=build_inline_menu('alert_confirm')
        )

    except ValueError:
        bot.send_message(cid, '❌ لطفاً یک قیمت معتبر و بزرگ‌تر از صفر وارد کنید.')


@bot.message_handler(func=lambda m: user_steps.get(m.chat.id) == 'CONVERT_CONFIRM')
def handle_convert_confirm_text(message):
    cid = message.chat.id
    if is_spam(cid):
        return
    bot.send_message(cid, 'لطفاً از دکمه «تأیید خرید» یا «انصراف» استفاده کنید.',
                     reply_markup=build_inline_menu('confirm'))


@bot.message_handler(func=lambda m: user_steps.get(m.chat.id) == 'ALERT_CONFIRM')
def handle_alert_confirm_text(message):
    cid = message.chat.id
    if is_spam(cid):
        return
    bot.send_message(cid, 'لطفاً از دکمه «تأیید و ثبت» یا «انصراف» استفاده کنید.',
                     reply_markup=build_inline_menu('alert_confirm'))


# ====================================================
#   کامندها و دکمه‌های منو
# ====================================================

@bot.message_handler(commands=['start'])
def send_welcome(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, 'شما بلاک هستید!')
        return
    
    try:
        user = get_user_by_cid(cid)
        if not user:
            first_name = message.chat.first_name or ''
            username = message.chat.username or ''
            insert_user(cid, first_name, '', username)
    except:
        pass
    
    bot.reply_to(message, 'به ربات صرافی خوش آمدید!')
    bot.send_message(cid, 'منوی اصلی:', reply_markup=main_menu())

@bot.message_handler(func=lambda m: m.text == 'قیمت لحظه ای')
def show_prices(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, 'شما بلاک هستید!')
        return
    
    if is_spam_detected(cid):
        handle_spam(cid)
        return
    
    prices = get_real_prices()
    if not prices:
        bot.send_message(cid, '❌ در حال حاضر دریافت قیمت‌ها امکان‌پذیر نیست.', reply_markup=main_menu())
        return
    
    names = {
        'USD': 'دلار',
        'EUR': 'یورو',
        'GBP': 'پوند',
        'AED': 'درهم',
        'TRY': 'لیر',
        'GOLD18': 'طلای ۱۸',
        'GOLD24': 'طلای ۲۴',
        'COIN': 'سکه امامی',
    }
    
    text = 'قیمت لحظه ای:\n─────────────────────\n'
    for key, price in prices.items():
        name = names.get(key, key)
        if price == 0:
            text += f'{name}: در دسترس نیست\n'
        else:
            text += f'{name}: {price:,.0f} تومان\n'
    
    bot.send_message(cid, text, reply_markup=main_menu())

@bot.message_handler(func=lambda m: m.text == 'کیف پول من')
def show_wallet(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, 'شما بلاک هستید!')
        return
    
    if is_spam_detected(cid):
        handle_spam(cid)
        return
    
    show_menu(cid, None, 'wallet_menu')

@bot.message_handler(func=lambda m: m.text == 'تبدیل ارز')
def convert_start(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, 'شما بلاک هستید!')
        return
    
    if is_spam_detected(cid):
        handle_spam(cid)
        return
    
    show_menu(cid, None, 'currency')

@bot.message_handler(func=lambda m: m.text == 'تاریخچه')
def show_history(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, 'شما بلاک هستید!')
        return
    
    if is_spam_detected(cid):
        handle_spam(cid)
        return
    
    show_history_page(cid, None, 0, None)

@bot.message_handler(func=lambda m: m.text == 'هشدار قیمتی')
def alert_start(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, 'شما بلاک هستید!')
        return
    
    if is_spam_detected(cid):
        handle_spam(cid)
        return
    
    show_menu(cid, None, 'alert_main')

@bot.message_handler(func=lambda m: m.text == 'راهنما')
def show_help_menu(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, 'شما بلاک هستید!')
        return
    bot.send_message(cid, get_help_text(cid), reply_markup=main_menu())

def get_help_text(cid):
    text = (
        "📚 دستورات ربات\n"
        "─────────────────────\n"
        "/start - شروع ربات\n"
        "/help - راهنمای کامل\n"
        "/get_info - دریافت اطلاعات\n"
        "/get_keyboard - دکمه معمولی\n"
        "/inlineKeyboard - دکمه شیشه‌ای\n"
        "/show_user_info - اطلاعات کاربر\n"
        "/convert_currency - تبدیل ارز\n"
        "/show_prices - قیمت لحظه‌ای ارز، طلا و سکه\n"
        "/show_wallet - کیف پول\n"
        "/show_history - تاریخچه تراکنش‌ها\n"
        "/support - پشتیبانی\n"
        "/req_contact - ارسال شماره تماس و موقعیت\n"
        "/edit_message - تست ویرایش پیام\n"
        "/delete_message - تست حذف پیام\n"
    )
    if cid in admins:
        text += (
            "\n👑 ***** ادمین *****\n"
            "─────────────────────\n"
            "/broadcast - ارسال همگانی\n"
            "/unblock CID - آنبلاک کاربر\n"
            "/spam_info CID - اطلاعات اسپم\n"
        )
    return text

# ====================================================
#   سایر دستورات
# ====================================================

@bot.message_handler(commands=['help'])
def command_help_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, 'شما بلاک هستید!')
        return
    bot.send_message(cid, get_help_text(cid), reply_markup=main_menu())


@bot.message_handler(commands=['get_info'])
def command_get_info_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, 'شما بلاک هستید!')
        return
    
    bot.send_message(cid, 'نام خود را وارد کنید:')
    user_steps[cid] = 'A'

@bot.message_handler(commands=['get_keyboard'])
def command_get_keyboard_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, 'شما بلاک هستید!')
        return
    
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add('دکمه ۱', 'دکمه ۲')
    keyboard.add('دکمه ۳')
    bot.send_message(cid, 'دکمه‌های معمولی:', reply_markup=keyboard)

@bot.message_handler(commands=['inlineKeyboard'])
def command_inlineKeyboard_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, 'شما بلاک هستید!')
        return
    
    show_menu(cid, None, 'main')

@bot.message_handler(commands=['show_user_info'])
def command_show_user_info_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, 'شما بلاک هستید!')
        return
    
    try:
        user = get_user_by_cid(cid)
        if user:
            info = f"اطلاعات کاربر:\n─────────────────────\nنام: {user['FIRST_NAME']}\n"
            info += f"نام خانوادگی: {user['LAST_NAME'] or ''}\n"
            info += f"یوزرنیم: {user['USERNAME'] or ''}\n"
            info += f"موجودی: {user['BALANCE']:,} تومان\n"
            info += f"وضعیت: {user['IS_BLOCKED']}"
            bot.send_message(cid, info)
        else:
            bot.send_message(cid, 'کاربر یافت نشد!')
    except:
        pass

@bot.message_handler(commands=['show_prices'])
def command_show_prices_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, 'شما بلاک هستید!')
        return
    show_prices(message)

@bot.message_handler(commands=['show_wallet'])
def command_show_wallet_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, 'شما بلاک هستید!')
        return
    show_menu(cid, None, 'wallet_menu')

@bot.message_handler(commands=['show_history'])
def command_show_history_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, 'شما بلاک هستید!')
        return
    show_history_page(cid, None, 0, None)

@bot.message_handler(commands=['convert_currency'])
def command_convert_currency_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, 'شما بلاک هستید!')
        return
    show_menu(cid, None, 'currency')

@bot.message_handler(commands=['support'])
def command_support_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, 'شما بلاک هستید!')
        return
    bot.send_message(cid, 'پیام خود را ارسال کنید:')
    user_steps[cid] = 'support'

@bot.message_handler(commands=['req_contact'])
def command_req_contact_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, 'شما بلاک هستید!')
        return
    keyboard = ReplyKeyboardMarkup(resize_keyboard=True)
    keyboard.add(KeyboardButton('ارسال شماره', request_contact=True))
    keyboard.add(KeyboardButton('ارسال موقعیت', request_location=True))
    bot.send_message(cid, 'شماره خود را ارسال کنید:', reply_markup=keyboard)

@bot.message_handler(commands=['edit_message'])
def command_edit_message_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, 'شما بلاک هستید!')
        return
    sent = bot.send_message(cid, 'این پیام ویرایش میشود...')
    time.sleep(2)
    bot.edit_message_text('پیام ویرایش شد!', cid, sent.message_id)

@bot.message_handler(commands=['delete_message'])
def command_delete_message_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        bot.reply_to(message, 'شما بلاک هستید!')
        return
    sent = bot.send_message(cid, 'این پیام حذف میشود...')
    time.sleep(2)
    bot.delete_message(cid, sent.message_id)

# ====================================================
#   دستورات ادمین
# ====================================================

@bot.message_handler(commands=['broadcast'])
def command_broadcast_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        return
    if cid not in admins:
        bot.reply_to(message, 'دسترسی ندارید!')
        return
    bot.send_message(cid, 'پیام همگانی را وارد کنید:')
    user_steps[cid] = 'broadcast'

@bot.message_handler(commands=['unblock'])
def command_unblock_handler(message):
    cid = message.chat.id
    if cid not in admins:
        bot.reply_to(message, 'دسترسی ندارید!')
        return
    parts = message.text.split()
    if len(parts) == 2:
        try:
            user_cid = int(parts[1])
            unblock_user(user_cid)
            bot.send_message(cid, f'کاربر {user_cid} آنبلاک شد.')
        except:
            bot.send_message(cid, 'فرمت: /unblock CID')
    else:
        bot.send_message(cid, 'فرمت: /unblock CID')

@bot.message_handler(commands=['spam_info'])
def command_spam_info_handler(message):
    cid = message.chat.id
    if cid not in admins:
        bot.reply_to(message, 'دسترسی ندارید!')
        return
    parts = message.text.split()
    if len(parts) == 2:
        try:
            user_cid = int(parts[1])
            info = get_spam_info(user_cid)
            if info:
                bot.send_message(cid, f"""
اطلاعات اسپم کاربر {user_cid}:
─────────────────────
امتیاز: {info['SPAM_SCORE']}/{SPAM_UPPER_LIMIT}
وضعیت: {info['IS_BLOCKED']}
""")
            else:
                bot.send_message(cid, 'کاربر یافت نشد!')
        except:
            bot.send_message(cid, 'فرمت: /spam_info CID')
    else:
        bot.send_message(cid, 'فرمت: /spam_info CID')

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
    bot.send_message(cid, 'پیام ارسال شد.')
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
    bot.send_message(cid, f'پیام برای {count} کاربر ارسال شد.')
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
        bot.send_message(cid, f'شماره ثبت شد: {phone}')
    else:
        bot.send_message(cid, 'شماره خود را ارسال کنید.')

@bot.message_handler(content_types=['location'])
def content_location_handler(message):
    cid = message.chat.id
    if is_spam(cid):
        return
    lat = message.location.latitude
    lon = message.location.longitude
    bot.send_message(cid, f'موقعیت: {lat}, {lon}')

# ====================================================
#   Multithreading
# ====================================================

def worker():
    global known_users
    while True:
        try:
            users = get_all_users()
            known_users = [user['CID'] for user in users]
        except:
            pass
        time.sleep(30)

def spam_worker():
    while True:
        try:
            decay_spam_scores()
        except:
            pass
        time.sleep(SPAM_DECAY_TIME)

threading.Thread(target=worker, daemon=True).start()
threading.Thread(target=spam_worker, daemon=True).start()
threading.Thread(target=check_alerts_worker, daemon=True).start()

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
    bot.reply_to(message, 'لطفاً از دکمه‌های منو استفاده کنید.')

# ====================================================
#   اجرا
# ====================================================

if __name__ == "__main__":
    print("Bot starting...")
    try:
        bot.infinity_polling(skip_pending=True)
    except Exception as e:
        print(f"Error: {e}")