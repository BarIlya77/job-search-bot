# hh_api.py
import aiohttp
import asyncio
from datetime import datetime
from config import HH_API_URL, DEFAULT_SEARCH_PARAMS, MAX_CONCURRENT_REQUESTS, REQUEST_DELAY


class AsyncHHApi:
    def __init__(self):
        self.base_url = HH_API_URL
        self.semaphore = asyncio.Semaphore(MAX_CONCURRENT_REQUESTS)
        self.request_delay = REQUEST_DELAY

    async def _make_request(self, url, params=None):
        """Асинхронный метод для выполнения запросов с обработкой ошибок"""
        async with self.semaphore:
            await asyncio.sleep(self.request_delay)

            try:
                timeout = aiohttp.ClientTimeout(total=30)
                async with aiohttp.ClientSession(timeout=timeout) as session:
                    async with session.get(url, params=params) as response:
                        if response.status == 200:
                            return await response.json()
                        else:
                            print(f"HTTP {response.status} для {url}")
                            return None
            except aiohttp.ClientError as e:
                print(f"Ошибка при запросе к {url}: {e}")
                return None
            except asyncio.TimeoutError:
                print(f"Таймаут при запросе к {url}")
                return None

    async def search_vacancies(self, custom_params=None):
        """Асинхронный поиск вакансий"""
        params = DEFAULT_SEARCH_PARAMS.copy()
        if custom_params:
            params.update(custom_params)

        print(f"Выполняем поиск вакансий с параметрами:")
        for key, value in params.items():
            print(f"  {key}: {value}")

        result = await self._make_request(self.base_url, params)

        if result:
            await self._print_search_stats(result)
            return result
        else:
            print("Не удалось получить данные от HH API")
            return None

    async def get_vacancy_details(self, vacancy_id):
        """Асинхронное получение полных деталей вакансии"""
        url = f"{self.base_url}/{vacancy_id}"
        return await self._make_request(url)

    async def get_complete_vacancy_data(self, vacancy_list_item):
        """Получает полные данные вакансии по ID из списка"""
        vacancy_id = vacancy_list_item['id']
        full_details = await self.get_vacancy_details(vacancy_id)

        if full_details:
            return self.parse_vacancy_data(full_details)
        else:
            print(f"Не удалось загрузить детали для {vacancy_id}, используем сниппет")
            return self.parse_vacancy_data(vacancy_list_item)

    async def get_multiple_complete_vacancies(self, vacancy_items):
        """Параллельная загрузка полных данных для списка вакансий"""
        tasks = []
        for item in vacancy_items:
            task = self.get_complete_vacancy_data(item)
            tasks.append(task)

        results = await asyncio.gather(*tasks, return_exceptions=True)

        complete_vacancies = []
        for result in results:
            if not isinstance(result, Exception) and result is not None:
                complete_vacancies.append(result)

        return complete_vacancies

    async def _print_search_stats(self, result):
        """Вывод статистики по результатам поиска"""
        if 'found' in result:
            print(f"\n=== РЕЗУЛЬТАТЫ ПОИСКА ===")
            print(f"Найдено вакансий: {result['found']}")
            print(f"Страница: {result.get('page', 0) + 1} из {result.get('pages', 1)}")
            print(f"Получено ID: {len(result.get('items', []))}")

    def parse_vacancy_data(self, raw_vacancy):
        """Упрощенный парсинг данных вакансии"""
        # Зарплата
        salary_from = salary_to = salary_currency = None
        if raw_vacancy.get('salary'):
            salary = raw_vacancy['salary']
            salary_from = salary.get('from')
            salary_to = salary.get('to')
            salary_currency = salary.get('currency')

        # Описание (полное или из сниппета)
        description = raw_vacancy.get('description', '')
        if not description and raw_vacancy.get('snippet'):
            snippet = raw_vacancy['snippet']
            requirement = snippet.get('requirement', '')
            responsibility = snippet.get('responsibility', '')
            description = f"Требования: {requirement}\nОбязанности: {responsibility}"

        # Навыки
        skills = ''
        if raw_vacancy.get('key_skills'):
            skills = ', '.join([skill['name'] for skill in raw_vacancy['key_skills']])

        return {
            'hh_id': str(raw_vacancy['id']),
            'name': raw_vacancy.get('name', ''),
            'company': raw_vacancy.get('employer', {}).get('name', ''),
            'salary_from': salary_from,
            'salary_to': salary_to,
            'salary_currency': salary_currency,
            'experience': raw_vacancy.get('experience', {}).get('name', ''),
            'employment': raw_vacancy.get('employment', {}).get('name', ''),
            'description': description,
            'skills': skills,
            'url': f"https://hh.ru/vacancy/{raw_vacancy['id']}"
        }
