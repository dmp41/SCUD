from database.database import DataBase
from database.serveses import quantity_users_lock, check_admin_lock



async def add_user(kwargs):
    ''' Добавление пользователя'''

    await DataBase.execute('INSERT INTO users(ph_number, number, ad_number, lc_number) VALUES($1, $2, $3, $4)',
                           kwargs['us_number'],
                           kwargs['number'],
                           kwargs['ad_number'],
                           kwargs['lc_number'],
                            execute=True)


async def drop_user(user_ph, lock_ph):
    ''' Удаление пользователя'''
    number = await DataBase.execute('''SELECT number FROM users         
         WHERE ph_number = $1 and lc_number = $2 ''', user_ph, lock_ph, fetchval=True)
    #await DataBase.execute('''DELETE FROM users WHERE ph_number = $1 and lc_number = $2 ''',
                           #user_ph, lock_ph, execute=True)
    await DataBase.execute \
        ('''UPDATE users SET activ = 2 WHERE ph_number = $1 and lc_number = $2 ''', user_ph, lock_ph, execute=True)
    await DataBase.execute('INSERT INTO user_delete_number(number, lc_number) VALUES($1, $2)',
                           number, lock_ph, execute=True)

