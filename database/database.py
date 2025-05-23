import asyncio
import logging
from typing import Union

import asyncpg
from asyncpg import Connection
from asyncpg.pool import Pool
from config_data.config import Config, load_config

config: Config = load_config()
logger = logging.getLogger(__name__)  # Добавляем логгер
class DataBaseClass:
    def __init__(self):
        self.pool: Union[Pool, None] = None

    async def create_pool(self):
        self.pool = await asyncpg.create_pool(user=config.db.db_user,
                                              password=config.db.db_password,
                                              database=config.db.database,
                                              host=config.db.db_host,
                                              min_size = 1,  # Минимальное количество соединений
                                              max_size = 10,  # Максимальное количество соединений
                                              timeout = 30,  # Таймаут соединения
                                              command_timeout = 60  # Таймаут выполнения запроса
                                             )
        # Запускаем фоновый ping
        self._ping_task = asyncio.create_task(self._keep_alive())

    async def _keep_alive(self):
        """Периодически выполняет простой запрос для поддержания соединения"""
        while True:
            await asyncio.sleep(300)  # Каждые 5 минут
            try:
                if self.pool:
                    async with self.pool.acquire() as conn:
                        await conn.execute("SELECT 1")
            except Exception as e:
                logger.error(f"Keep-alive ping failed: {e}")

    async def execute(self, command: str, *args,
                      fetch: bool = False,
                      fetchval: bool = False,
                      fetchrow: bool = False,
                      execute: bool = False):
        async with self.pool.acquire() as connection:
            connection: Connection
            async with connection.transaction():
                if fetch:
                    result = await connection.fetch(command, *args)
                elif fetchval:
                    result = await connection.fetchval(command, *args)
                elif fetchrow:
                    result = await connection.fetchrow(command, *args)
                elif execute:
                    result = await connection.execute(command, *args)
        return result

    async def close(self):
        if self._ping_task:
            self._ping_task.cancel()
            try:
                await self._ping_task
            except asyncio.CancelledError:
                pass
        if self.pool:
            await self.pool.close()

DataBase = DataBaseClass()