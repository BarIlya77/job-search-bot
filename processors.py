# processors.py
import asyncio
from database import db
from deepseek_client import DeepSeekClient
from rabbitmq_manager import rabbitmq


class VacancyProcessor:
    def __init__(self):
        self.deepseek = DeepSeekClient()

    async def process_vacancy(self, vacancy_data):
        """Обрабатывает вакансию: генерирует письмо и сохраняет в БД"""
        print(f"🔧 Обработка вакансии: {vacancy_data['name']}")

        # Генерируем сопроводительное письмо
        cover_letter = await self.deepseek.generate_cover_letter(vacancy_data)

        if cover_letter:
            print("✅ Сопроводительное письмо сгенерировано")

            # Находим вакансию в БД
            vacancy = await db.get_vacancy_by_hh_id(vacancy_data['hh_id'])

            if vacancy:
                print(f"🔍 Найдена вакансия в БД: ID {vacancy.id}")

                # Сохраняем письмо в БД
                success = await db.mark_cover_letter_generated(vacancy.id, cover_letter)

                if success:
                    print(f"💾 Письмо сохранено в БД для: {vacancy_data['name']}")

                    # Показываем превью
                    preview = cover_letter[:100] + "..." if len(cover_letter) > 100 else cover_letter
                    print(f"📝 Превью письма: {preview}")
                else:
                    print(f"❌ Ошибка сохранения письма в БД")
            else:
                print(f"❌ Вакансия не найдена в БД: {vacancy_data['hh_id']}")
        else:
            print(f"❌ Не удалось сгенерировать письмо для {vacancy_data['name']}")


# Глобальный экземпляр
vacancy_processor = VacancyProcessor()
