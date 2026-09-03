import mysql.connector
from config import *

def get_user_by_cid(cid):
    try:
        conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
        cur = conn.cursor(dictionary=True)
        SQL_QUERY = "SELECT * FROM CUSTOMER WHERE CID = %s"
        cur.execute(SQL_QUERY, (cid,))
        user = cur.fetchone()
        cur.close()
        conn.close()
        return user
    except Exception as e:
        print(f"get_user_by_cid error: {e}")
        return None

def get_all_users():
    try:
        conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
        cur = conn.cursor(dictionary=True)
        SQL_QUERY = "SELECT CID, FIRST_NAME, LAST_NAME, USERNAME, PHONE, BALANCE, IS_BLOCKED FROM CUSTOMER;"
        cur.execute(SQL_QUERY)
        users = cur.fetchall()
        cur.close()
        conn.close()
        return users
    except Exception as e:
        print(f"get_all_users error: {e}")
        return []

def get_user_transactions(cid):
    try:
        conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
        cur = conn.cursor(dictionary=True)
        SQL_QUERY = "SELECT * FROM TRANSACTION WHERE USER_CID = %s ORDER BY REGISTER_DATE DESC"
        cur.execute(SQL_QUERY, (cid,))
        transactions = cur.fetchall()
        cur.close()
        conn.close()
        return transactions
    except Exception as e:
        print(f"get_user_transactions error: {e}")
        return []

def get_user_alerts(cid):
    try:
        conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
        cur = conn.cursor(dictionary=True)
        # استفاده از بک‌تیک برای CONDITION
        SQL_QUERY = "SELECT * FROM ALERT WHERE USER_CID = %s AND IS_ACTIVE = 'YES' ORDER BY REGISTER_DATE DESC"
        cur.execute(SQL_QUERY, (cid,))
        alerts = cur.fetchall()
        cur.close()
        conn.close()
        return alerts
    except Exception as e:
        print(f"get_user_alerts error: {e}")
        return []

def get_all_active_alerts():
    try:
        conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
        cur = conn.cursor(dictionary=True)
        SQL_QUERY = "SELECT * FROM ALERT WHERE IS_ACTIVE = 'YES'"
        cur.execute(SQL_QUERY)
        alerts = cur.fetchall()
        cur.close()
        conn.close()
        return alerts
    except Exception as e:
        print(f"get_all_active_alerts error: {e}")
        return []

def get_user_wallets(cid):
    try:
        user = get_user_by_cid(cid)
        if user:
            return [{'currency': 'تومان', 'balance': user['BALANCE']}]
        return []
    except Exception as e:
        print(f"get_user_wallets error: {e}")
        return []

def get_transaction_by_id(tid):
    try:
        conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
        cur = conn.cursor(dictionary=True)
        SQL_QUERY = "SELECT * FROM TRANSACTION WHERE ID = %s"
        cur.execute(SQL_QUERY, (tid,))
        transaction = cur.fetchone()
        cur.close()
        conn.close()
        return transaction
    except Exception as e:
        print(f"get_transaction_by_id error: {e}")
        return None

if __name__ == "__main__":
    transaction = get_user_transactions(cid=True)
    print(transaction)