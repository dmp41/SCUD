from database.database import DataBase


async def add_admin(ad_number, ad_name, lc_number, lc_adress):
    ''' Добавление администратора и замка'''

    await DataBase.execute('INSERT INTO admins(ph_number, ad_name) VALUES($1, $2)', ad_number, ad_name, execute=True)

    await DataBase.execute('INSERT INTO locks(ph_number, adress) VALUES($1, $2)', lc_number, lc_adress, execute=True)

    await DataBase.execute('INSERT INTO admins_locks(lc_number, ad_number) VALUES($1, $2)',
                           lc_number, ad_number, execute=True)


async def deactiv_admin(ad_number):
    ''' Добавление администратора и замка'''

    await DataBase.execute('UPDATE admins SET activ = 1 where name = $1', ad_number, execute=True)

