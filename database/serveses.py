from database.database import DataBase


async def quantity_users_lock(lock) -> str: #Принимаем на входе lock_id
    ''' Вычисление порядкового номера для СМС регистрации (number) '''

    user_number = await DataBase.execute \
            (
            '''SELECT number FROM user_delete_number 
                WHERE lc_number = $1 LIMIT 1''',
            lock,
            fetchval=True) # Проверяем наличие освободившихся номеров

    if user_number:
        #await DataBase.execute('''DELETE FROM user_delete_number WHERE lc_number = $1 and number = $2 ''',
                               #lock, user_number, execute=True)
        return user_number
    users_quantity = await DataBase.execute\
        ('''SELECT COUNT(*) FROM users 
            WHERE lc_number = $1''',
        lock, fetchval=True) #Вычисляе кол-во users

    return str(int(users_quantity) + 2).zfill(3)  #Возвращаем номер user для регистрации по СМС


async def user_delete_number_dell(ls_number, number):
    us_nb = await DataBase.execute('''SELECT COUNT(*) FROM user_delete_number 
            WHERE lc_number = $1''',ls_number, fetchval=True)
    if us_nb:
        await DataBase.execute('''DELETE FROM user_delete_number WHERE lc_number = $1 and number = $2 ''',
        ls_number, number, execute=True)


async def check_admin(ph_admin: str) -> bool: # Принимаем на входе телефоны админа
    ''' Проверка активности администратора '''
    count_admin = await DataBase.execute\
        (f'''SELECT COUNT(*) FROM admins        
         WHERE ph_number = $1 and activ = 0 ''', ph_admin, fetchval=True)
    return count_admin


async def check_admin_lock(ph_lock: str, ph_admin: str) -> bool: # Принимаем на входе телефоны админа и замка
    ''' Проверка прав администратора для устройства'''
    count_admin = await DataBase.execute\
        (f'''SELECT COUNT(*) FROM admins_locks        
         WHERE lc_number = $1 and ad_number = $2 ''', ph_lock, ph_admin, fetchval=True)
    return count_admin

async def check_user(ph_lock: str, ph_user: str) -> bool: # Принимаем на входе телефоны пользователя и замка
    ''' Проверка наличия пользователя'''
    count_user = await DataBase.execute\
        (f'''SELECT COUNT(*) FROM users        
         WHERE lc_number = $1 and ph_number = $2 ''', ph_lock, ph_user, fetchval=True)
    return count_user

async def show_users_add() -> list:
    ''' Вывод пользователей для добавления'''
    no_activ_user = await DataBase.execute\
        ('''SELECT * FROM users WHERE activ is Null ''', fetch=True)

    return no_activ_user


async def activ_users():  # Принимаем на входе телефоны админа и замка
    ''' Вывод не активированных пользователей и их активация'''

    await DataBase.execute \
        ('''UPDATE users SET activ = 1 where activ is Null ''', execute=True)

#async def show_users_dell() -> list:
 #   ''' Вывод пользователей для удаления'''
  #  dell_user = await DataBase.execute\
   #     ('''SELECT * FROM user_delete_number ''', fetch=True)

    #return dell_user

async def show_users_dell() -> list:
    ''' Вывод пользователей для удаления'''
    dell_user = await DataBase.execute\
        ('''SELECT lc_number, number FROM users where activ = 2 ''', fetch=True)
    await DataBase.execute \
        ('''UPDATE users SET activ = 3 where activ = 2 ''', execute=True)
    return dell_user

async def dell_users():
    ''' Удаление пользователей'''
    await DataBase.execute('''DELETE FROM users where activ = 3 ''', execute=True)


async def count_admin_locks(ph_admin: str) -> list: # Принимаем на входе телефон админа
    ''' Проверка прав администратора для устройств'''
    count_lc = await DataBase.execute\
        (f'''SELECT lc_number FROM admins_locks        
         WHERE ad_number = $1 ''', ph_admin, fetch=True)
    return [record["lc_number"] for record in count_lc]