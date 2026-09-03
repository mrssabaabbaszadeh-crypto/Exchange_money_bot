import mysql.connector
from config import *

def insert_user(cid, first_name, last_name=None, username=None, phone=None):
    try:
        conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
        cur = conn.cursor()
        SQL_QUERY = "INSERT INTO CUSTOMER (CID, FIRST_NAME, LAST_NAME, USERNAME, PHONE) VALUES (%s, %s, %s, %s, %s);"
        cur.execute(SQL_QUERY, (cid, first_name, last_name, username, phone))
        conn.commit()
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"insert_user error: {e}")
        return False

def insert_transaction(user_cid, from_currency, to_currency, amount, rate, total):
    try:
        conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
        cur = conn.cursor()
        SQL_QUERY = "INSERT INTO TRANSACTION (USER_CID, FROM_CURRENCY, TO_CURRENCY, AMOUNT, RATE, TOTAL) VALUES (%s, %s, %s, %s, %s, %s);"
        cur.execute(SQL_QUERY, (user_cid, from_currency, to_currency, amount, rate, total))
        tid = cur.lastrowid
        conn.commit()
        cur.close()
        conn.close()
        return tid
    except Exception as e:
        print(f"insert_transaction error: {e}")
        return None

def insert_alert(user_cid, currency, target_price, condition):
    try:
        conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
        cur = conn.cursor()
        # استفاده از بک‌تیک برای CONDITION
        SQL_QUERY = "INSERT INTO ALERT (USER_CID, CURRENCY, TARGET_PRICE, `CONDITION`) VALUES (%s, %s, %s, %s);"
        cur.execute(SQL_QUERY, (user_cid, currency, target_price, condition))
        aid = cur.lastrowid
        conn.commit()
        cur.close()
        conn.close()
        return aid
    except Exception as e:
        print(f"insert_alert error: {e}")
        return None

def update_balance(cid, new_balance):
    try:
        conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
        cur = conn.cursor()
        SQL_QUERY = "UPDATE CUSTOMER SET BALANCE = %s WHERE CID = %s;"
        cur.execute(SQL_QUERY, (new_balance, cid))
        conn.commit()
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"update_balance error: {e}")
        return False

def update_phone(cid, phone):
    try:
        conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
        cur = conn.cursor()
        SQL_QUERY = "UPDATE CUSTOMER SET PHONE = %s WHERE CID = %s;"
        cur.execute(SQL_QUERY, (phone, cid))
        conn.commit()
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"update_phone error: {e}")
        return False

def deactivate_alert(alert_id):
    try:
        conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
        cur = conn.cursor()
        SQL_QUERY = "UPDATE ALERT SET IS_ACTIVE = 'NO' WHERE ID = %s;"
        cur.execute(SQL_QUERY, (alert_id,))
        conn.commit()
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"deactivate_alert error: {e}")
        return False

def update_spam_score(cid, new_score):
    try:
        conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
        cur = conn.cursor()
        SQL_QUERY = "UPDATE CUSTOMER SET SPAM_SCORE = %s WHERE CID = %s;"
        cur.execute(SQL_QUERY, (new_score, cid))
        conn.commit()
        cur.close()
        conn.close()
        return True
    except Exception as e:
        print(f"update_spam_score error: {e}")
        return False