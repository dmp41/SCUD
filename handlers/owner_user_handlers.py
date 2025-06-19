import json

from aiogram.filters import BaseFilter, StateFilter, Command, CommandStart
from aiogram.types import CallbackQuery, Message
from aiogram import Router, F, Bot, types
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import default_state, State, StatesGroup
from config_data.config import load_config, Config
from keyboards.keyboard_utils import main_menu_keyboard, send_ph_namber, cancel, main_menu_keyboard_1
from lexicon.lexicon import user_menu, pay
from database.add_drop_user import add_user, drop_user
from database.serveses import check_user, check_admin, check_admin_lock, quantity_users_lock, user_delete_number_dell
import phonenumbers
#import redis
import redis.asyncio as redis

from serves.check_owner import IsOwner

# Создаем Router
router: Router = Router()
config: Config = load_config()
bot = Bot(token=config.tg_bot.token)


# Определяем состояния
class FSMFillForm(StatesGroup):
    fill_lc_number = State()  # Ожидание номера устройства
    fill_us_number = State()  # Ожидание номера пользователя



# Кнопка "Отмена"
#@router.callback_query(F.data == "cancel")
async def cancel_handler(callback: CallbackQuery, state: FSMContext):
    await state.clear()  # Очищаем состояние
    await callback.message.answer(
        text='Нажмите "ПОКАЗАТЬ МЕНЮ" если хотите продолжить.',
        reply_markup=send_ph_namber()
    )


# Обработка отправленного контакта
@router.message(IsOwner(), F.text == "user")
async def menu_handler(message: Message, state: FSMContext):

    await state.update_data(ad_number= '+79134067993')
    await message.answer(
        text='Выберите действие',
        reply_markup=main_menu_keyboard(*user_menu)
    )



# Кнопка "Добавить пользователя" или "Удалить пользователя"
@router.callback_query(IsOwner(), F.data.in_(['Добавить пользователя', 'Удалить пользователя']))
async def us_ph_handler(callback: CallbackQuery, state: FSMContext):
    await state.update_data(add_or_drop=callback.data)
    await callback.message.edit_text(
        text='Введите номер телефона УСТРОЙСТВА, пример: +79998886655',
        reply_markup=cancel()
    )
    await state.set_state(FSMFillForm.fill_lc_number)


# Ввод номера устройства
@router.message(IsOwner(), StateFilter(FSMFillForm.fill_lc_number))
async def lc_ph_handler(message: Message, state: FSMContext):
    try:
        # Проверка номера телефона
        phone_number = phonenumbers.parse(message.text, None)
        if phonenumbers.is_valid_number(phone_number):
            await state.update_data(lc_number=message.text)
            #exist_lock = await check_lock(message.text)
            user_data = await state.get_data()
            number = await quantity_users_lock(user_data['lc_number'])
            await state.update_data(number=number)

            await message.answer(
                text='Спасибо! Теперь введите номер телефона ПОЛЬЗОВАТЕЛЯ, пример: +79998886655'
            )
            await state.set_state(FSMFillForm.fill_us_number)

        else:
            await message.answer('Некорректный номер телефона! Попробуйте снова.')
    except phonenumbers.phonenumberutil.NumberParseException:
        await message.answer('Ошибка: Введите корректный номер телефона, пример: +79998886655.')




#@router.message(IsOwner(), StateFilter(FSMFillForm.fill_us_number))
async def add_or_drop_handler(message: Message, state: FSMContext):
    try:
        # Проверка номера телефона
        phone_number = phonenumbers.parse(message.text, None)
        if phonenumbers.is_valid_number(phone_number):
            await state.update_data(us_number=message.text)
            user_data = await state.get_data()
            r = json.dumps(user_data)
            r1 = redis.Redis(decode_responses=True)
            await r1.set('user_data', r)
            exist_user = await check_user(user_data['lc_number'], user_data['us_number'])

            if user_data['add_or_drop'] == 'Добавить пользователя':
                if exist_user:
                    await message.answer('ПОЛЬЗОВАТЕЛЬ уже существует!Чтобы начать заново нажмите "ПОКАЗАТЬ МЕНЮ"'
                                     , reply_markup=send_ph_namber())
                else:
                    await add_user(user_data)

            else:
                if not exist_user:
                    await message.answer('Пользователя не существует на устройстве!'
                                         'Чтобы начать заново нажмите "ПОКАЗАТЬ МЕНЮ"', reply_markup=send_ph_namber())
                else:
                    await drop_user(user_data['us_number'], user_data['lc_number'])
            await state.clear()
        else:
            await message.answer('Некорректный номер телефона! Попробуйте снова.')
    except phonenumbers.phonenumberutil.NumberParseException:
        await message.answer('Ошибка: Введите корректный номер телефона, пример: +79998886655.')

#@router.message(StateFilter(FSMFillForm.fill_us_number))
async def add_or_drop_handler(message: Message, state: FSMContext):
    try:
        phone_number = phonenumbers.parse(message.text, None)
        if not phonenumbers.is_valid_number(phone_number):
            raise ValueError  # Вызываем исключение вручную для упрощения обработки

        await state.update_data(us_number=message.text)
        user_data = await state.get_data()
        exist_user = await check_user(user_data['lc_number'], user_data['us_number'])
        #await write_red(user_data, 'user_data')

        if user_data['add_or_drop'] == 'Добавить пользователя':
            if exist_user:
                await message.answer('ПОЛЬЗОВАТЕЛЬ уже существует!')
                await message.answer(text='Выберите действие',
                    reply_markup=main_menu_keyboard_1(*user_menu))
            else:

                await user_delete_number_dell(user_data['lc_number'], user_data['number'])
                await add_user(user_data)
        else:
            if not exist_user:
                await message.answer('Пользователя не существует на устройстве!'
                                     'Чтобы начать заново нажмите "ПОКАЗАТЬ МЕНЮ"',
                                     reply_markup=send_ph_namber())
            else:
                await drop_user(user_data['us_number'], user_data['lc_number'])
        await state.clear()
    except (phonenumbers.phonenumberutil.NumberParseException, ValueError):
        await message.answer('Ошибка: Введите корректный номер телефона, пример: +79998886655.'
                             , reply_markup=cancel())
