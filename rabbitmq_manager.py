# rabbitmq_manager.py (исправленная версия)
import aio_pika
import json
import asyncio
from config import RABBITMQ_URL, QUEUE_VACANCIES, QUEUE_COVER_LETTERS


class RabbitMQManager:
    def __init__(self):
        self.connection = None
        self.channel = None

    async def connect(self):
        """Подключение к RabbitMQ"""
        try:
            self.connection = await aio_pika.connect_robust(RABBITMQ_URL)
            self.channel = await self.connection.channel()

            # Устанавливаем лимит неподтвержденных сообщений
            await self.channel.set_qos(prefetch_count=1)

            # Объявляем очереди
            await self.channel.declare_queue(QUEUE_VACANCIES, durable=True)
            await self.channel.declare_queue(QUEUE_COVER_LETTERS, durable=True)

            print("✅ Подключение к RabbitMQ установлено")
            return True
        except Exception as e:
            print(f"❌ Ошибка подключения к RabbitMQ: {e}")
            return False

    async def send_vacancy_to_queue(self, vacancy_data):
        """Отправляет вакансию в очередь на обработку"""
        if not self.channel:
            if not await self.connect():
                return False

        try:
            message_body = json.dumps(vacancy_data, ensure_ascii=False)
            message = aio_pika.Message(
                body=message_body.encode('utf-8'),
                delivery_mode=aio_pika.DeliveryMode.PERSISTENT
            )

            await self.channel.default_exchange.publish(
                message,
                routing_key=QUEUE_VACANCIES
            )
            print(f"📤 Вакансия отправлена в очередь: {vacancy_data['name']}")
            return True
        except Exception as e:
            print(f"❌ Ошибка отправки в очередь: {e}")
            return False

    async def consume_vacancies(self, callback):
        """Потребляет вакансии из очереди и передает в callback"""
        if not self.channel:
            if not await self.connect():
                return

        try:
            queue = await self.channel.declare_queue(QUEUE_VACANCIES, durable=True)

            print(f"🔍 Очередь {QUEUE_VACANCIES} готова, сообщений: {queue.message_count}")

            async def process_message(message: aio_pika.IncomingMessage):
                async with message.process():
                    try:
                        vacancy_data = json.loads(message.body.decode('utf-8'))
                        print(f"🎯 Начало обработки: {vacancy_data['name']}")
                        await callback(vacancy_data)
                        print(f"✅ Завершена обработка: {vacancy_data['name']}")
                    except Exception as e:
                        print(f"❌ Ошибка обработки сообщения: {e}")

            # Запускаем потребление
            await queue.consume(process_message)
            print(f"🔄 Воркер запущен и слушает очередь '{QUEUE_VACANCIES}'")

            # НЕ завершаем функцию - держим соединение активным
            await asyncio.Future()  # Бесконечное ожидание

        except Exception as e:
            print(f"❌ Ошибка потребления очереди: {e}")
            raise

    async def close(self):
        """Закрывает соединение"""
        if self.connection:
            await self.connection.close()
            print("🔌 Соединение с RabbitMQ закрыто")


# Глобальный экземпляр
rabbitmq = RabbitMQManager()
