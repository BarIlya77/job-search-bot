# Job Search Bot for HH.ru

🤖 Асинхронный бот для автоматизации поиска работы на HH.ru

## 🚀 Возможности

- 🔍 **Поиск вакансий** через HH.ru API
- 🤖 **Автоматическая фильтрация** Python/Backend вакансий
- 📝 **Генерация сопроводительных писем**
- 🗃️ **Сохранение в базу данных** SQLite
- 🔄 **Асинхронная обработка** через RabbitMQ
- 📊 **Анализ результатов**

## 🛠 Установка

### 1. Клонирование репозитория
```bash
git clone <repository-url>
cd HH_job_search_bot
```

### 2. Настройка окружения
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate  # Windows

pip install -r requirements.txt
cp .env.example .env
```

### 3. Запуск RabbitMQ
```bash
docker run -d --name rabbitmq -p 5672:5672 -p 15672:15672 rabbitmq:management
```

## 🎯 Использование
### Основные команды:

# Запуск воркера (обработка вакансий)
python simple_worker_v2.py

# Поиск новых вакансий
python main.py

# Просмотр готовых писем для ручной отправки
python manual_sender.py

📁 Структура проекта
hh_api.py - работа с API HH.ru
database.py - управление базой данных
rabbitmq_manager.py - очереди сообщений
deepseek_client.py - генерация писем
processors.py - обработчики вакансий

## ⚙️ Конфигурация

Настройки в config.py и .env:
Параметры поиска вакансий
Настройки RabbitMQ
Ключи API (при необходимости)

## 🤝 Разработка
# Проект использует:

Python 3.8+
SQLAlchemy (асинхронный)
RabbitMQ (aio-pika)
HH.ru OpenAPI

## 📄 Лицензия
