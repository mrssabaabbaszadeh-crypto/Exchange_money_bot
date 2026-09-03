import os
from dotenv import load_dotenv

load_dotenv()  

database_name = os.environ.get('database_name')
database_config = {
    'user': os.environ.get('database_user'),
    'password': os.environ.get('database_password'),
    'host': os.environ.get('database_host')
}

SPAM_LOWER_LIMIT = 0      # حد پایین (زیر این = آنبلاک)
SPAM_UPPER_LIMIT = 5      # حد بالا (بالای این = بلاک)
SPAM_DECAY_TIME = 60      # چند ثانیه بعد امتیاز کم بشه (60 = 1 دقیقه)
SPAM_DECAY_AMOUNT = 1     # هر بار چقدر کم بشه
SPAM_ADD_AMOUNT = 1       # هر بار اسپم چقدر به امتیاز اضافه بشه