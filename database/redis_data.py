import redis.asyncio as redis
import json


async def write_red(velue, key): # Принимаем на входе телефон админа
    '''  Запись номера администратора '''
    r = json.dumps(velue)
    r1 = redis.Redis(decode_responses=True)
    await r1.set(key, r)

async def get_red(key):
    '''  Получение номера администратора '''
    r = redis.Redis(decode_responses=True)
    r1 = await r.get(key)
    velue = json.loads(r1)
    return velue