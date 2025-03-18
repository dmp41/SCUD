import json

from database.redis_data import write_red, get_red
from handlers.admin_handlers import IsAdmin, admin_ids
from aiogram.filters import BaseFilter, StateFilter, Command, CommandStart
from aiogram.types import CallbackQuery, Message
from aiogram import Router, F, Bot, types
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import default_state, State, StatesGroup
from config_data.config import load_config, Config
from handlers.payments import buy
from keyboards.keyboard_utils import main_menu_keyboard, send_ph_namber, cancel, main_menu_keyboard_1
from lexicon.lexicon import user_menu, pay
from database.add_drop_user import add_user, drop_user
from database.serveses import check_user, check_admin, check_lock, check_admin_lock, quantity_users_lock, \
    count_admin_locks
import phonenumbers
#import redis
import redis.asyncio as redis

# Создаем Router
router: Router = Router()
config: Config = load_config()
bot = Bot(token=config.tg_bot.token)


# Определяем состояния
class FSMFillForm(StatesGroup):
    #fill_lc_number = State()  # Ожидание номера устройства
    fill_us_number = State()  # Ожидание номера пользователя


# Команда /start
@router.message(CommandStart(), StateFilter(default_state))
async def admin_check_handler(message: Message):
    await message.answer(
        text='Нажмите на кнопку "ПОКАЗАТЬ МЕНЮ" в самом низу, '
             'для подтверждения статуса администратора!',
        reply_markup=send_ph_namber())


# Обработка отправленного контакта
@router.message(F.contact, StateFilter(default_state))
async def menu_handler(message: Message, state: FSMContext):
    contact = message.contact.phone_number
    exist_admin = await check_admin(contact)

    # Удаляем сообщение с контактом
    await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id)

    if exist_admin:
        await write_red(contact, 'admin_number')
        await message.answer(
            text='Выберите действие',
            reply_markup=main_menu_keyboard_1(*user_menu)
        )
    else:
        await message.answer('Вас нет в списке администраторов!')


# Кнопка "Отмена"
@router.callback_query(F.data == "cancel")
async def cancel_handler(callback: CallbackQuery, state: FSMContext):
    await state.clear()  # Очищаем состояние
    await callback.message.edit_text(
        text='Выберите действие',
        reply_markup=main_menu_keyboard_1(*user_menu)
    )

# Кнопка "Добавить пользователя" или "Удалить пользователя"
@router.callback_query(F.data.in_(['Добавить пользователя', 'Удалить пользователя']))
async def us_ph_handler(callback: CallbackQuery, state: FSMContext):
    await state.update_data(add_or_drop=callback.data)
    #user_data = await state.get_data()
    admin = await get_red('admin_number')
    await state.update_data(ad_number=admin)
    exist_admin = await check_admin(admin)

    if exist_admin:
        list_locks = await count_admin_locks(admin)
        await callback.message.edit_text(
                text='Выберите номер УСТРОЙСТВА',
                reply_markup=main_menu_keyboard(*list_locks))
    else:
        await callback.message.answer('Вас нет в списке администраторов!')

# Ввод номера устройства
@router.callback_query(F.data.startswith("+79"))
async def lc_ph_handler(callback: CallbackQuery, state: FSMContext):

    await state.update_data(lc_number=callback.data)

    user_data = await state.get_data()
    number = await quantity_users_lock(user_data['lc_number'])
    await state.update_data(number=number)

    await callback.message.edit_text(
        text='Спасибо! Теперь введите номер телефона ПОЛЬЗОВАТЕЛЯ, пример: +79998886655'
    , reply_markup=cancel())
    await state.set_state(FSMFillForm.fill_us_number)


@router.message(StateFilter(FSMFillForm.fill_us_number))
async def add_or_drop_handler(message: Message, state: FSMContext):
    try:
        phone_number = phonenumbers.parse(message.text, None)
        if not phonenumbers.is_valid_number(phone_number):
            raise ValueError  # Вызываем исключение вручную для упрощения обработки
        await state.update_data(us_number=message.text)
        user_data = await state.get_data()
        await write_red(user_data, 'user_data')
        exist_user = await check_user(user_data['lc_number'], user_data['us_number'])

        if user_data['add_or_drop'] == 'Добавить пользователя':
            if exist_user:
                await message.answer('ПОЛЬЗОВАТЕЛЬ уже существует!'
                                     'Чтобы начать заново нажмите "ПОКАЗАТЬ МЕНЮ"',
                                     reply_markup=send_ph_namber())
            else:
                await buy(message)
        else:
            if not exist_user:
                await message.answer('Пользователя не существует на устройстве!'
                                     'Чтобы начать заново нажмите "ПОКАЗАТЬ МЕНЮ"',
                                     reply_markup=send_ph_namber())
            else:
                await buy(message)
        await state.clear()
    except (phonenumbers.phonenumberutil.NumberParseException, ValueError):
        await message.answer('Ошибка: Введите корректный номер телефона, пример: +79998886655.'
                             , reply_markup=cancel())

