import redis.asyncio as redis
import json

async def write_admin(ph_admin: str): # Принимаем на входе телефон админа
    '''  Запись номера администратора '''
    r = json.dumps(ph_admin)
    r1 = redis.Redis(decode_responses=True)
    await r1.set('admin_number', r)

async def get_admin():
    '''  Получение номера администратора '''
    r = redis.Redis(decode_responses=True)
    r1 = await r.get('admin_number')
    admin = json.loads(r1)
    return admin

async def write_user_data(user_data: str): # Принимаем на входе словарь
    '''  Запись номера администратора '''
    r = json.dumps(user_data)
    r1 = redis.Redis(decode_responses=True)
    await r1.set('user_data', r)

async def get_user_data():
    '''  Получение номера администратора '''
    r = redis.Redis(decode_responses=True)
    r1 = await r.get('user_data')
    user_data = json.loads(r1)
    return user_data