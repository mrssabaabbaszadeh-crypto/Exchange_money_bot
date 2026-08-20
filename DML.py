import mysql.connector
from config import *

def insert_user(cid, first_name, last_name=None, username=None, phone=None):
    conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
    cur = conn.cursor()
    SQL_QUERY = "INSERT INTO CUSTOMER (CID, FIRST_NAME, LAST_NAME, USERNAME, PHONE) VALUES (%s, %s, %s, %s, %s);"
    cur.execute(SQL_QUERY, (cid, first_name, last_name, username, phone))
    conn.commit()
    cur.close()
    conn.close()
    return True

def insert_currency_data(name, buy_price, sell_price):
    """وارد کردن ارز جدید"""
    conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
    cur = conn.cursor()
    SQL_QUERY = "INSERT INTO CURRENCY (NAME, BUY_PRICE, SELL_PRICE) VALUES (%s, %s, %s);"
    cur.execute(SQL_QUERY, (name, buy_price, sell_price))
    cid = cur.lastrowid
    conn.commit()
    cur.close()
    conn.close()
    return cid

def insert_transaction_data(user_cid, from_currency, to_currency, amount, rate, total):
    """ثبت تراکنش جدید"""
    conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
    cur = conn.cursor()
    SQL_QUERY = "INSERT INTO TRANSACTION (USER_CID, FROM_CURRENCY, TO_CURRENCY, AMOUNT, RATE, TOTAL) VALUES (%s, %s, %s, %s, %s, %s);"
    cur.execute(SQL_QUERY, (user_cid, from_currency, to_currency, amount, rate, total))
    tid = cur.lastrowid
    conn.commit()
    cur.close()
    conn.close()
    return tid

def insert_alert_data(user_cid, currency, target_price, condition):
    """ثبت هشدار جدید"""
    conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
    cur = conn.cursor()
    SQL_QUERY = "INSERT INTO ALERT (USER_CID, CURRENCY, TARGET_PRICE, CONDITION) VALUES (%s, %s, %s, %s);"
    cur.execute(SQL_QUERY, (user_cid, currency, target_price, condition))
    aid = cur.lastrowid
    conn.commit()
    cur.close()
    conn.close()
    return aid

def update_user_balance(cid, new_balance):
    """به‌روزرسانی موجودی کاربر"""
    conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
    cur = conn.cursor()
    SQL_QUERY = "UPDATE CUSTOMER SET BALANCE = %s WHERE CID = %s;"
    cur.execute(SQL_QUERY, (new_balance, cid))
    conn.commit()
    cur.close()
    conn.close()
    return True

def update_currency_price(currency_name, buy_price, sell_price):
    """به‌روزرسانی قیمت ارز"""
    conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
    cur = conn.cursor()
    SQL_QUERY = "UPDATE CURRENCY SET BUY_PRICE = %s, SELL_PRICE = %s WHERE NAME = %s;"
    cur.execute(SQL_QUERY, (buy_price, sell_price, currency_name))
    conn.commit()
    cur.close()
    conn.close()
    return True