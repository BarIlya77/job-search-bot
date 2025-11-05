# simple_worker_v2.py
import asyncio
import aio_pika
import json
from database import db
from deepseek_client import DeepSeekClient
from config import RABBITMQ_URL, QUEUE_VACANCIES


async def main():
    """Упрощенный воркер без сложных проверок"""
    print("🚀 Запуск воркера обработки вакансий...")

    # Инициализация БД
    await db.create_tables()
    print("✅ База данных готова")

    try:
        # Подключаемся к RabbitMQ
        connection = await aio_pika.connect_robust(RABBITMQ_URL)
        channel = await connection.channel()

        # Получаем очередь
        queue = await channel.declare_queue(QUEUE_VACANCIES, durable=True)

        print("✅ Подключение к RabbitMQ установлено")
        print(f"🔄 Ожидание вакансий в очереди '{QUEUE_VACANCIES}'...")

        # Обработчик сообщений
        async def process_message(message):
            async with message.process():
                try:
                    # Декодируем сообщение
                    body = message.body.decode('utf-8')
                    vacancy_data = json.loads(body)

                    print(f"\n🎯 НОВАЯ ВАКАНСИЯ: {vacancy_data.get('name', 'Unknown')}")

                    # Обрабатываем вакансию
                    deepseek = DeepSeekClient()
                    cover_letter = await deepseek.generate_cover_letter(vacancy_data)

                    if cover_letter:
                        # Сохраняем в БД
                        vacancy = await db.get_vacancy_by_hh_id(vacancy_data['hh_id'])
                        if vacancy:
                            await db.mark_cover_letter_generated(vacancy.id, cover_letter)
                            print(f"✅ Письмо сгенерировано и сохранено!")
                        else:
                            print(f"⚠️ Вакансия не найдена в БД")
                    else:
                        print(f"❌ Не удалось сгенерировать письмо")

                except Exception as e:
                    print(f"❌ Ошибка обработки: {e}")

        # Начинаем слушать очередь
        await queue.consume(process_message)

        print("\n✅ ВОРКЕР ЗАПУЩЕН!")
        print("💤 Ожидание сообщений... (Ctrl+C для выхода)")

        # Ждем вечно
        await asyncio.Future()

    except KeyboardInterrupt:
        print("\n👋 Завершение работы...")
    except Exception as e:
        print(f"❌ Ошибка: {e}")
    finally:
        try:
            await connection.close()
        except:
            pass


if __name__ == "__main__":
    asyncio.run(main())
