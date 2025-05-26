from database.database import DataBase


async def add_admin(ad_number, ad_name, lc_number, lc_adress):
    ''' Добавление администратора и замка'''
    if not await DataBase.execute('''SELECT COUNT(*) FROM admins 
                WHERE ph_number = $1''',ad_number, fetchval=True):
       await DataBase.execute('INSERT INTO admins(ph_number, ad_name, activ) VALUES($1, $2, $3)', ad_number, ad_name, 0, execute=True)
    if not await DataBase.execute('''SELECT COUNT(*) FROM locks 
                    WHERE ph_number = $1''', lc_number, fetchval=True):
       await DataBase.execute('INSERT INTO locks(ph_number, adress) VALUES($1, $2)', lc_number, lc_adress, execute=True)

    await DataBase.execute('INSERT INTO admins_locks(lc_number, ad_number) VALUES($1, $2)',
                           lc_number, ad_number, execute=True)


async def deactiv_admin(ad_number):
    ''' Деактивация администратора '''

    await DataBase.execute('UPDATE admins SET activ = 1 where ph_number = $1', ad_number, execute=True)

