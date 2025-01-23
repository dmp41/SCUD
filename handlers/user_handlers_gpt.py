import json
from handlers.admin_handlers import IsAdmin, admin_ids
from aiogram.filters import BaseFilter, StateFilter, Command, CommandStart
from aiogram.types import CallbackQuery, Message
from aiogram import Router, F, Bot, types
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import default_state, State, StatesGroup
from config_data.config import load_config, Config
from keyboards.keyboard_utils import main_menu_keyboard, send_ph_namber, cancel
from lexicon.lexicon import user_menu, pay
from database.add_drop_user import add_user, drop_user
from database.serveses import check_user, check_admin, check_lock, check_admin_lock, quantity_users_lock
import phonenumbers
#import redis
import redis.asyncio as redis

# Создаем Router
router: Router = Router()
config: Config = load_config()
bot = Bot(token=config.tg_bot.token)


# Определяем состояния
class FSMFillForm(StatesGroup):
    fill_lc_number = State()  # Ожидание номера устройства
    fill_us_number = State()  # Ожидание номера пользователя


# Команда /start
@router.message(CommandStart(), StateFilter(default_state))
async def admin_check_handler(message: Message):
    await message.answer(
        text='Нажмите на кнопку "ПОКАЗАТЬ МЕНЮ" в самом низу, '
             'для подтверждения статуса администратора!',
        reply_markup=send_ph_namber()
    )


# Кнопка "Отмена"
@router.callback_query(F.data == "cancel")
async def cancel_handler(callback: CallbackQuery, state: FSMContext):
    await state.clear()  # Очищаем состояние
    await callback.message.answer(
        text='Нажмите "ПОКАЗАТЬ МЕНЮ" если хотите продолжить.',
        reply_markup=send_ph_namber()
    )


# Обработка отправленного контакта
@router.message(F.contact, StateFilter(default_state))
async def menu_handler(message: Message, state: FSMContext):
    contact = message.contact.phone_number
    exist_admin = await check_admin(contact)

    # Удаляем сообщение с контактом
    await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id)

    if exist_admin:
        await state.update_data(ad_number=contact)
        await message.answer(
            text='Выберите действие',
            reply_markup=main_menu_keyboard(*user_menu)
        )
    else:
        await message.answer('Вас нет в списке администраторов!')


# Кнопка "Добавить пользователя" или "Удалить пользователя"
@router.callback_query(F.data.in_(['Добавить пользователя', 'Удалить пользователя']))
async def us_ph_handler(callback: CallbackQuery, state: FSMContext):
    await state.update_data(add_or_drop=callback.data)
    await callback.message.edit_text(
        text='Введите номер телефона УСТРОЙСТВА, пример: +79998886655',
        reply_markup=cancel()
    )
    await state.set_state(FSMFillForm.fill_lc_number)


# Ввод номера устройства
@router.message(StateFilter(FSMFillForm.fill_lc_number))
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
            admin_lock = await check_admin_lock(message.text, user_data['ad_number'])
            if admin_lock:
                await message.answer(
                    text='Спасибо! Теперь введите номер телефона ПОЛЬЗОВАТЕЛЯ, пример: +79998886655'
                )
                await state.set_state(FSMFillForm.fill_us_number)
            else:
                await message.answer('Нет доступа к УСТРОЙСТВУ с данным номером! Чтобы начать заново нажмите "ПОКАЗАТЬ МЕНЮ"'
                                     , reply_markup=send_ph_namber() )
                await state.clear()
        else:
            await message.answer('Некорректный номер телефона! Попробуйте снова.')
    except phonenumbers.phonenumberutil.NumberParseException:
        await message.answer('Ошибка: Введите корректный номер телефона, пример: +79998886655.')


# Ввод номера пользователя
#@router.message(IsAdmin(admin_ids), StateFilter(FSMFillForm.fill_us_number))
async def add_or_drop_handler(message: Message, state: FSMContext):
    try:
        # Проверка номера телефона
        phone_number = phonenumbers.parse(message.text, None)
        if phonenumbers.is_valid_number(phone_number):
            await state.update_data(us_number=message.text)
            user_data = await state.get_data()

            exist_user = await check_user(user_data['lc_number'], user_data['us_number'])

            if user_data['add_or_drop'] == 'Добавить пользователя':
                if exist_user:
                    await message.answer('ПОЛЬЗОВАТЕЛЬ уже существует!')
                else:
                    await add_user(user_data)
                    await message.answer('Спасибо! ПОЛЬЗОВАТЕЛЬ успешно добавлен.')
            else:
                if exist_user:
                    await drop_user(user_data['us_number'], user_data['lc_number'])
                    await message.answer('Спасибо! Поль успешно удален.')
                else:
                    await message.answer('Пользователя не существует на устройстве!')

            await state.clear()
        else:
            await message.answer('Некорректный номер телефона! Попробуйте снова.')
    except phonenumbers.phonenumberutil.NumberParseException:
        await message.answer('Ошибка: Введите корректный номер телефона, пример: +79998886655.')


@router.message(StateFilter(FSMFillForm.fill_us_number))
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
                    await message.answer('Перейти к оплате'
                                         , reply_markup=main_menu_keyboard(*pay))

            else:
                if not exist_user:
                    await message.answer('Пользователя не существует на устройстве!'
                                         'Чтобы начать заново нажмите "ПОКАЗАТЬ МЕНЮ"', reply_markup=send_ph_namber())
                else:
                    await message.answer('Перейти к оплате'
                                         , reply_markup=main_menu_keyboard(*pay))
            await state.clear()
        else:
            await message.answer('Некорректный номер телефона! Попробуйте снова.')
    except phonenumbers.phonenumberutil.NumberParseException:
        await message.answer('Ошибка: Введите корректный номер телефона, пример: +79998886655.')

