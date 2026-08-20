import mysql.connector
from config import *  #dql  gereftan etelat

def get_user_by_cid(cid):
    conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
    cur = conn.cursor(dictionary=True)
    SQL_QUERY = "SELECT * FROM CUSTOMER WHERE CID = %s"
    cur.execute(SQL_QUERY, (cid,))
    user = cur.fetchone()
    cur.close()
    conn.close()
    return user

def get_all_currencies():
    """دریافت لیست همه ارزها"""
    conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
    cur = conn.cursor(dictionary=True)
    SQL_QUERY = "SELECT * FROM CURRENCY"
    cur.execute(SQL_QUERY)
    currencies = cur.fetchall()
    cur.close()
    conn.close()
    return currencies

def get_currency_by_name(name):
    """دریافت اطلاعات یک ارز با نام"""
    conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
    cur = conn.cursor(dictionary=True)
    SQL_QUERY = "SELECT * FROM CURRENCY WHERE NAME = %s"
    cur.execute(SQL_QUERY, (name,))
    currency = cur.fetchone()
    cur.close()
    conn.close()
    return currency

def get_user_transactions(cid):
    """دریافت تراکنش‌های کاربر"""
    conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
    cur = conn.cursor(dictionary=True)
    SQL_QUERY = """
        SELECT * FROM TRANSACTION 
        WHERE USER_CID = %s 
        ORDER BY REGISTER_DATE DESC
    """
    cur.execute(SQL_QUERY, (cid,))
    transactions = cur.fetchall()
    cur.close()
    conn.close()
    return transactions

def get_user_alerts(cid):
    """دریافت هشدارهای فعال کاربر"""
    conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
    cur = conn.cursor(dictionary=True)
    SQL_QUERY = """
        SELECT * FROM ALERT 
        WHERE USER_CID = %s AND IS_ACTIVE = 'YES'
        ORDER BY REGISTER_DATE DESC
    """
    cur.execute(SQL_QUERY, (cid,))
    alerts = cur.fetchall()
    cur.close()
    conn.close()
    return alerts

def get_all_users():
    conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
    cur = conn.cursor(dictionary=True)
    SQL_QUERY = "SELECT CID, FIRST_NAME, LAST_NAME, USERNAME, PHONE, BALANCE, IS_BLOCKED FROM CUSTOMER;"
    cur.execute(SQL_QUERY)
    users = cur.fetchall()
    cur.close()
    conn.close()
    return users



def get_all_spam_users():
    """دریافت لیست کاربران بلاک شده"""
    conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
    cur = conn.cursor(dictionary=True)
    SQL_QUERY = "SELECT CID, SPAM_SCORE, IS_BLOCKED FROM CUSTOMER WHERE IS_BLOCKED = 'YES';"
    cur.execute(SQL_QUERY)
    users = cur.fetchall()
    cur.close()
    conn.close()
    return users

if __name__ == "__main__":
    currencies = get_all_currencies()
    print(currencies)