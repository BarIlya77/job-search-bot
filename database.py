# database.py
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy import select
from models import Base, Vacancy
from config import DATABASE_URL
from datetime import datetime  # Добавляем импорт!


class Database:
    def __init__(self):
        self.engine = create_async_engine(DATABASE_URL, echo=True)
        self.async_session = async_sessionmaker(
            self.engine,
            class_=AsyncSession,
            expire_on_commit=False
        )

    async def create_tables(self):
        """Создает таблицы при первом запуске"""
        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)

    async def save_vacancy(self, vacancy_data):
        """Сохраняет вакансию если её ещё нет"""
        async with self.async_session() as session:
            try:
                # Проверяем есть ли уже такая вакансия
                result = await session.execute(
                    select(Vacancy).where(Vacancy.hh_id == vacancy_data['hh_id'])
                )
                existing = result.scalar_one_or_none()

                if existing:
                    return None  # Уже есть

                # Создаем новую вакансию
                vacancy = Vacancy(**vacancy_data)
                session.add(vacancy)
                await session.commit()
                await session.refresh(vacancy)
                return vacancy
            except Exception as e:
                await session.rollback()
                print(f"Ошибка при сохранении вакансии: {e}")
                return None

    async def vacancy_exists(self, hh_id):
        """Проверяет существует ли вакансия"""
        async with self.async_session() as session:
            result = await session.execute(
                select(Vacancy).where(Vacancy.hh_id == hh_id)
            )
            return result.scalar_one_or_none() is not None

    async def get_vacancy_by_hh_id(self, hh_id):
        """Получает вакансию по HH ID"""
        async with self.async_session() as session:
            result = await session.execute(
                select(Vacancy).where(Vacancy.hh_id == hh_id)
            )
            return result.scalar_one_or_none()

    async def mark_cover_letter_generated(self, vacancy_id, cover_letter_text):
        """Помечает что письмо сгенерировано и сохраняет текст"""
        async with self.async_session() as session:
            try:
                result = await session.execute(
                    select(Vacancy).where(Vacancy.id == vacancy_id)
                )
                vacancy = result.scalar_one_or_none()

                if vacancy:
                    vacancy.processed = True
                    vacancy.cover_letter_generated = True
                    vacancy.cover_letter = cover_letter_text
                    vacancy.cover_letter_generated_at = datetime.utcnow()  # Теперь работает!
                    await session.commit()
                    print(f"✅ Письмо успешно сохранено в БД для вакансии ID: {vacancy_id}")
                    return True
                else:
                    print(f"❌ Вакансия с ID {vacancy_id} не найдена")
                    return False
            except Exception as e:
                await session.rollback()
                print(f"❌ Ошибка при сохранении письма: {e}")
                return False

    async def get_unprocessed_vacancies(self):
        """Получает непроцессированные вакансии"""
        async with self.async_session() as session:
            result = await session.execute(
                select(Vacancy).where(Vacancy.processed == False)
            )
            return result.scalars().all()

    async def get_vacancies_with_cover_letters(self):
        """Получает вакансии с сгенерированными письмами"""
        async with self.async_session() as session:
            result = await session.execute(
                select(Vacancy).where(Vacancy.cover_letter_generated == True)
            )
            return result.scalars().all()

    async def get_all_vacancies(self):
        """Получает все вакансии (для отладки)"""
        async with self.async_session() as session:
            result = await session.execute(select(Vacancy))
            return result.scalars().all()


# Глобальный экземпляр
db = Database()
