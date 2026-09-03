import mysql.connector
from config import *

def drop_n_create_database(Database_name):
    conn = mysql.connector.connection.MySQLConnection(**database_config)
    cur = conn.cursor()
    cur.execute(f"DROP DATABASE IF EXISTS {Database_name};")
    cur.execute(f"CREATE DATABASE IF NOT EXISTS {Database_name};")
    conn.commit()
    cur.close()
    conn.close()
    print('Database created successfully')

def create_customer_table():
    conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
    cur = conn.cursor()
    cur.execute("""
                CREATE TABLE CUSTOMER (
                    `CID`               BIGINT UNSIGNED NOT NULL PRIMARY KEY,
                    `FIRST_NAME`        VARCHAR(100) NOT NULL,
                    `LAST_NAME`         VARCHAR(100),
                    `USERNAME`          VARCHAR(150),
                    `PHONE`             VARCHAR(13),
                    `BALANCE`           BIGINT UNSIGNED NOT NULL DEFAULT 0,
                    `IS_BLOCKED`        ENUM('YES', 'NO') DEFAULT 'NO',
                    `SPAM_SCORE`        TINYINT UNSIGNED NOT NULL DEFAULT 0,
                    `EXPIRE_SPAM`       DATETIME DEFAULT CURRENT_TIMESTAMP,
                    `REGISTER_DATE`     DATETIME DEFAULT CURRENT_TIMESTAMP,
                    `LAST_UPDATE`       DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                );""")
    conn.commit()
    cur.close()
    conn.close()
    print('table customer created successfully')

def create_currency_table():
    """جدول ارزها برای صرافی"""
    conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
    cur = conn.cursor()
    cur.execute("""
                CREATE TABLE CURRENCY (
                    `ID`                INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
                    `NAME`              VARCHAR(50) NOT NULL UNIQUE,
                    `BUY_PRICE`         BIGINT UNSIGNED NOT NULL DEFAULT 0,
                    `SELL_PRICE`        BIGINT UNSIGNED NOT NULL DEFAULT 0,
                    `LAST_UPDATE`       DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
                )AUTO_INCREMENT=1000;""")
    conn.commit()
    cur.close()
    conn.close()
    print('table currency created successfully')

def create_transaction_table():
    """جدول تراکنش‌های صرافی"""
    conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
    cur = conn.cursor()
    cur.execute("""
                CREATE TABLE TRANSACTION (
                    `ID`                INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
                    `USER_CID`          BIGINT UNSIGNED NOT NULL,
                    `FROM_CURRENCY`     VARCHAR(50) NOT NULL,
                    `TO_CURRENCY`       VARCHAR(50) NOT NULL,
                    `AMOUNT`            BIGINT UNSIGNED NOT NULL,
                    `RATE`              BIGINT UNSIGNED NOT NULL,
                    `TOTAL`             BIGINT UNSIGNED NOT NULL,
                    `REGISTER_DATE`     DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (USER_CID) REFERENCES CUSTOMER(CID)
                )AUTO_INCREMENT=10000;""")
    conn.commit()
    cur.close()
    conn.close()
    print('table transaction created successfully')

def create_alert_table():
    """جدول هشدارهای قیمتی"""
    conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
    cur = conn.cursor()
    cur.execute("""
                CREATE TABLE ALERT (
                    `ID`                INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
                    `USER_CID`          BIGINT UNSIGNED NOT NULL,
                    `CURRENCY`          VARCHAR(50) NOT NULL,
                    `TARGET_PRICE`      BIGINT UNSIGNED NOT NULL,
                    `CONDITION`         ENUM('ABOVE', 'BELOW') NOT NULL,
                    `IS_ACTIVE`         ENUM('YES', 'NO') DEFAULT 'YES',
                    `REGISTER_DATE`     DATETIME DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (USER_CID) REFERENCES CUSTOMER(CID)
                )AUTO_INCREMENT=10000;""")
    conn.commit()
    cur.close()
    conn.close()
    print('table alert created successfully')


def create_wallet_table():
    """جدول کیف پول کاربران"""
    conn = mysql.connector.connection.MySQLConnection(**database_config, database=database_name)
    cur = conn.cursor()
    cur.execute("""
                CREATE TABLE WALLET (
                    `ID`                INT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
                    `USER_CID`          BIGINT UNSIGNED NOT NULL,
                    `CURRENCY_ID`       INT UNSIGNED NOT NULL,
                    `BALANCE`           BIGINT UNSIGNED NOT NULL DEFAULT 0,
                    `LAST_UPDATE`       DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
                    FOREIGN KEY (USER_CID) REFERENCES CUSTOMER(CID),
                    FOREIGN KEY (CURRENCY_ID) REFERENCES CURRENCY(ID),
                    UNIQUE KEY (USER_CID, CURRENCY_ID)
                ) AUTO_INCREMENT=1000;""")
    conn.commit()
    cur.close()
    conn.close()
    print('table wallet created successfully')

if __name__ == '__main__':
    drop_n_create_database(database_name)
    create_customer_table()
    create_currency_table()
    create_transaction_table()
    create_alert_table()
    create_wallet_table()



