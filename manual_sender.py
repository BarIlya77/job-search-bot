# manual_sender.py
import asyncio
from database import db


async def show_ready_responses():
    """Показывает готовые отклики для ручной отправки"""
    await db.create_tables()

    vacancies = await db.get_vacancies_with_cover_letters()

    if not vacancies:
        print("❌ Нет вакансий с готовыми письмами")
        return

    print(f"🎯 Найдено {len(vacancies)} готовых откликов")
    print("=" * 60)

    for i, vacancy in enumerate(vacancies, 1):
        print(f"\n{i}. {vacancy.name}")
        print(f"   💼 Компания: {vacancy.company}")
        print(f"   🔗 Ссылка: {vacancy.url}")
        print(f"   📅 Создано: {vacancy.cover_letter_generated_at}")
        print(f"   📝 Письмо ({len(vacancy.cover_letter)} симв.):")
        print("-" * 40)
        print(vacancy.cover_letter)
        print("-" * 40)

        if i < len(vacancies):  # Не показывать после последней вакансии
            input("\n⏎ Нажмите Enter для следующей вакансии...")


async def export_to_files():
    """Экспортирует отклики в отдельные файлы"""
    vacancies = await db.get_vacancies_with_cover_letters()

    for i, vacancy in enumerate(vacancies, 1):
        filename = f"response_{vacancy.hh_id}.txt"

        content = f"""ВАКАНСИЯ: {vacancy.name}
КОМПАНИЯ: {vacancy.company}
ССЫЛКА: {vacancy.url}

ГОТОВЫЙ ОТКЛИК:
{vacancy.cover_letter}
"""
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(content)

        print(f"✅ Файл создан: {filename}")


async def mark_as_sent(vacancy_id):
    """Помечает вакансию как отправленную"""
    async with db.async_session() as session:
        from sqlalchemy import select
        from models import Vacancy

        result = await session.execute(select(Vacancy).where(Vacancy.id == vacancy_id))
        vacancy = result.scalar_one_or_none()

        if vacancy:
            vacancy.applied = True
            vacancy.applied_at = Vacancy.updated_at
            await session.commit()
            print(f"✅ Вакансия {vacancy.name} помечена как отправленная")


if __name__ == "__main__":
    import sys

    if len(sys.argv) > 1 and sys.argv[1] == "export":
        asyncio.run(export_to_files())
    else:
        asyncio.run(show_ready_responses())
        