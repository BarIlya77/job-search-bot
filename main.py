# main.py
import asyncio
from hh_api import AsyncHHApi
from database import db


async def main():
    print("=== ПРОСТОЙ БОТ ДЛЯ HH.RU ===")

    # Инициализация БД
    await db.create_tables()
    print("✅ База данных готова")

    # Поиск вакансий
    hh_api = AsyncHHApi()
    search_result = await hh_api.search_vacancies()

    if not search_result or not search_result.get('items'):
        print("❌ Не найдено вакансий")
        return

    # Обрабатываем найденные вакансии
    print(f"📝 Найдено {len(search_result['items'])} вакансий")

    new_count = 0
    for item in search_result['items']:
        # Получаем полные данные
        complete_data = await hh_api.get_complete_vacancy_data(item)
        if not complete_data:
            continue

        # Сохраняем в БД
        vacancy = await db.save_vacancy(complete_data)
        if vacancy:
            new_count += 1
            print(f"  ✅ Новая: {vacancy.name}")
        else:
            print(f"  ⏩ Дубликат: {complete_data['name']}")

    # Показываем статистику
    all_vacancies = await db.get_all_vacancies()
    unprocessed = await db.get_unprocessed_vacancies()

    print(f"\n=== СТАТИСТИКА ===")
    print(f"Всего в БД: {len(all_vacancies)}")
    print(f"Новых сегодня: {new_count}")
    print(f"Ожидают обработки: {len(unprocessed)}")

    # Показываем несколько непроцессированных
    if unprocessed:
        print(f"\nСледующие для обработки:")
        for vacancy in unprocessed[:3]:
            print(f"  - {vacancy.name}")


if __name__ == "__main__":
    asyncio.run(main())