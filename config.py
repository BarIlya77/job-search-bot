# config.py
import os
from dotenv import load_dotenv

load_dotenv()

# HH.ru API
HH_API_URL = "https://api.hh.ru/vacancies"

# База данных
DATABASE_URL = "sqlite+aiosqlite:///vacancies.db"

# RabbitMQ
RABBITMQ_URL = os.getenv("RABBITMQ_URL", "amqp://guest:guest@localhost:5672/")

# DeepSeek API
DEEPSEEK_API_KEY = os.getenv("DEEPSEEK_API_KEY")
DEEPSEEK_API_URL = "https://api.deepseek.com/v1/chat/completions"

# Очереди RabbitMQ
QUEUE_VACANCIES = "vacancies_to_process"
QUEUE_COVER_LETTERS = "cover_letters_to_send"

# Параметры поиска
DEFAULT_SEARCH_PARAMS = {
    "text": "Python разработчик",
    "area": 1,
    "per_page": 5,
    "page": 0,
}

# Настройки асинхронности
MAX_CONCURRENT_REQUESTS = 2
REQUEST_DELAY = 0.3
