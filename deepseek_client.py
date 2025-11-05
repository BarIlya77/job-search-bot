# deepseek_client.py
import aiohttp
import json
import random
from config import DEEPSEEK_API_KEY, DEEPSEEK_API_URL


class DeepSeekClient:
    def __init__(self):
        self.api_key = DEEPSEEK_API_KEY

    async def generate_cover_letter(self, vacancy_data):
        """Генерирует сопроводительное письмо только для Python-вакансий"""
        # Проверяем, подходит ли вакансия (только Python-разработка)
        if not self._is_python_vacancy(vacancy_data):
            print(f"⏩ Пропуск не-Python вакансии: {vacancy_data['name']}")
            return None

        print(f"🔧 Генерация письма для Python-вакансии: {vacancy_data['name']}")
        return self._generate_python_letter(vacancy_data)

    def _is_python_vacancy(self, vacancy_data):
        """Проверяет, является ли вакансия Python-разработкой"""
        name = vacancy_data['name'].lower()
        description = vacancy_data.get('description', '').lower()
        skills = vacancy_data.get('skills', '').lower()

        # Ключевые слова для Python-вакансий
        python_keywords = [
            'python', 'питон', 'fastapi', 'django', 'flask',
            'backend', 'бэкенд', 'разработчик', 'developer'
        ]

        # Проверяем наличие ключевых слов в названии, описании или навыках
        text_to_check = f"{name} {description} {skills}"

        return any(keyword in text_to_check for keyword in python_keywords)

    def _generate_python_letter(self, vacancy_data):
        """Генерирует письмо для Python-вакансий по вашему шаблону"""

        # Определяем обращение
        company = vacancy_data['company']
        vacancy_name = vacancy_data['name']

        # Создаем персонализированную часть о привлекательности вакансии
        attraction_part = self._get_attraction_part(vacancy_data)

        letter = f"""
Уважаемые команда {company}!

С большим интересом изучил вакансию «{vacancy_name}». Меня особенно привлекло {attraction_part}.

Мой опыт сосредоточен в области backend-разработки на Python. На практике я применял следующие технологии:

Backend: Python, FastAPI/Django/Flask, REST API

Базы данных: PostgreSQL, SQLite

Инструменты: Git, Docker, Linux

Свой интерес к разработке я подкрепил созданием нескольких проектов. Ключевой из них — аналог Twitter с полной бэкенд-реализацией на FastAPI. В нем я самостоятельно проектировал API, работал с базой данных и реализовывал основную бизнес-логику платформы. Исходный код этого и других проектов доступен на https://github.com/BarIlya77.

Ищу команду, где смогу применять и развивать свои навыки, решая реальные задачи. Уверен, что мой технический бэкграунд и готовность к интенсивному обучению позволят мне быстро начать приносить пользу.

Буду рад обсудить, как мои навыки могут быть полезны вашей компании.

С уважением,
Илья Баранов
Телефон: +7 902 801 68 14
Telegram: @barilya
GitHub: https://github.com/BarIlya77

P.S. Как специалист, увлеченный эффективностью и автоматизацией, я разработал бота для отслеживания релевантных вакансий. Этот отклик был отправлен с его помощью. Готов рассказать о технической реализации и показать код!
"""

        return letter.strip()

    def _get_attraction_part(self, vacancy_data):
        """Создает персонализированную часть о том, что привлекло в вакансии"""
        name = vacancy_data['name'].lower()
        description = vacancy_data.get('description', '').lower()
        company = vacancy_data['company']

        attraction_options = [
            "возможность работать с современным стеком Python",
            "шанс присоединиться к сильной команде для решения интересных задач",
            "перспектива участия в разработке масштабных проектов",
            "возможность углубленного изучения backend-разработки",
            "перспектива работы над высоконагруженными системами",
            f"ваш продукт и возможность внести вклад в его развитие",
            "современный технологический стек и подходы к разработке"
        ]

        # Пробуем найти более релевантный вариант на основе описания
        if 'fastapi' in description:
            return "работа с FastAPI и современными асинхронными фреймворками"
        elif 'django' in description:
            return "использование Django для создания надежных веб-приложений"
        elif 'postgresql' in description or 'баз' in description:
            return "работа с базами данных и оптимизация запросов"
        elif 'микросервис' in description:
            return "архитектура микросервисов и распределенных систем"
        elif 'api' in description:
            return "разработка и проектирование API"
        else:
            return random.choice(attraction_options)

    def _build_prompt(self, vacancy_data):
        """Создает промпт для генерации письма (не используется в заглушке)"""
        return f"""
На основе этой вакансии составь профессиональное сопроводительное письмо:

ДОЛЖНОСТЬ: {vacancy_data['name']}
КОМПАНИЯ: {vacancy_data['company']}
ОПИСАНИЕ ВАКАНСИИ: {vacancy_data['description'][:1000]}
ТРЕБУЕМЫЕ НАВЫКИ: {vacancy_data['skills']}
ОПЫТ РАБОТЫ: {vacancy_data['experience']}

Сгенерируй только текст письма.
"""
