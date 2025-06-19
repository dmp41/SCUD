import asyncio
import logging
from database.database import DataBase
from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.fsm.storage.redis import RedisStorage, Redis
from config_data.config import Config, load_config
from handlers import owner_user_handlers, payments, admin_handlers, user_handlers_3, user_handlers_free

# Инициализируем логгер
logger = logging.getLogger(__name__)

# Функция конфигурирования и запуска бота
async def main():
    # Конфигурируем логирование
    logging.basicConfig(
        level=logging.INFO,
        format='%(filename)s:%(lineno)d #%(levelname)-8s '
               '[%(asctime)s] - %(name)s - %(message)s')

    # Выводим в консоль информацию о начале запуска бота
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

    # Инициализируем другие объекты (пул соединений с БД, кеш и т.п.)

    # Регистриуем роутеры
    logger.info('Подключаем роутеры')
    dp.include_router(owner_user_handlers.router)
    dp.include_router(user_handlers_free.router)
    dp.include_router(admin_handlers.router)
  #  dp.include_router(test_access.router)
    dp.include_router(payments.router)


    # Пропускаем накопившиеся апдейты и запускаем polling
    await DataBase.create_pool()
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)
 #   await start_check_user()


if __name__ == '__main__':

    asyncio.run(main())
