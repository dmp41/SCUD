import logging
import asyncio
from aiohttp import web
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.redis import RedisStorage, Redis
from config_data.config import Config, load_config
from database.database import DataBase
from handlers import owner_user_handlers, payments, admin_handlers, user_handlers_3

# Инициализируем логгер
logger = logging.getLogger(__name__)

# Настраиваем Webhook URL
WEBHOOK_HOST = 'https://a239-37-59-30-211.ngrok-free.app'  # Use your public URL
WEBHOOK_PATH = f'/{load_config().tg_bot.token}'  # You can change the path if you like
WEBHOOK_URL = f'{WEBHOOK_HOST}{WEBHOOK_PATH}'

# Функция конфигурирования и запуска бота
async def on_startup(bot: Bot):
    logger.info("Setting webhook")
    # Устанавливаем webhook
    await bot.set_webhook(WEBHOOK_URL)
    await DataBase.create_pool()

async def on_shutdown(bot: Bot):
    logger.info("Deleting webhook")
    # Удаляем webhook при завершении работы
    await bot.delete_webhook()

async def handle_webhook(request: web.Request, bot: Bot, dp: Dispatcher):
    update = await request.json()
    # Обработка обновлений от Telegram
    await dp.feed_webhook_update(bot, update)
    return web.Response()

def main():
    # Конфигурируем логирование
    logging.basicConfig(
        level=logging.INFO,
        format='%(filename)s:%(lineno)d #%(levelname)-8s '
               '[%(asctime)s] - %(name)s - %(message)s')

    logger.info('Starting bot')

    # Загружаем конфиг в переменную config
    config: Config = load_config()

    redis = Redis(host='localhost', port=6379, db=1)

    # Инициализируем объект хранилища
    storage = RedisStorage(redis=redis)

    # Инициализируем бот и диспетчер
    bot = Bot(
        token=config.tg_bot.token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML)
    )
    dp = Dispatcher(storage=storage)

    # Регистриуем роутеры
    logger.info('Подключаем роутеры')
    dp.include_router(user_handlers_3.router)
    dp.include_router(admin_handlers.router)
    dp.include_router(payments.router)

    # Создаем aiohttp приложение для webhook
    app = web.Application()
    app.router.add_post(WEBHOOK_PATH, lambda request: handle_webhook(request, bot, dp))

    # Добавляем функции старта и завершения
    app.on_startup.append(lambda _: on_startup(bot))
    app.on_shutdown.append(lambda _: on_shutdown(bot))

    # Запуск webhook сервера
    logger.info(f"Starting webhook server at {WEBHOOK_URL}")
    web.run_app(app, host='0.0.0.0', port=8443)

if __name__ == '__main__':
    main()
