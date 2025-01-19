from aiogram.filters import BaseFilter, StateFilter, Command, CommandStart
from aiogram.types import CallbackQuery, Message
from config_data.config import load_config, Config
from aiogram import Router, F, Bot, types
from database.add_drop_user import add_user, drop_user
from database.serveses import check_user, check_admin, check_lock
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import default_state, State, StatesGroup
from keyboards.keyboard_utils import main_menu_keyboard, send_ph_namber, cancel
from lexicon.lexicon import user_menu
import redis.asyncio as redis
import phonenumbers

router: Router = Router()

config: Config = load_config()
bot = Bot(token=config.tg_bot.token)

class FSMFillForm(StatesGroup):
    # Создаем экземпляры класса State, последовательно
    # перечисляя возможные состояния, в которых будет находиться
    # бот в разные моменты взаимодейтсвия с пользователем
    fill_lc_number = State()  # Состояние ожидания ввода тел. пользователя
    fill_us_number = State()  # Состояние ожидания ввода тел. устройства


@router.message((CommandStart()), StateFilter(default_state))
async def admin_check_handler(message: Message):
        await message.answer(text='Нажмите на кнопку "ПОКАЗАТЬ МЕНЮ" в самом низу,'
                                  ' для подтверждения статуса администратора!',
                             reply_markup=send_ph_namber())

@router.callback_query(F.data == "cancel")
async def cancel_handler(callback: CallbackQuery, state: FSMContext):
    await state.clear()  # Очищаем состояние
    await callback.message.answer(
        text='Если хотите продолжить, нажмите на кнопку "ПОКАЗАТЬ МЕНЮ" в самом низу.')

@router.message(F.contact, StateFilter(default_state))
async def menu_handler(message: Message, state: FSMContext):

    contact = message.contact.phone_number
    exist_admin = await check_admin(contact)
    await bot.delete_message(chat_id=message.chat.id, message_id=message.message_id)
    if exist_admin:
        await state.update_data(ad_number=contact)
        await message.answer(text='Выберите действие',
                    reply_markup=main_menu_keyboard(*user_menu))
    else:
        await message.answer('Вас нет в списке администраторов!')


# Этот хэндлер будет срабатывать, если нажата кнопка "Добавить пользователя"
# и переводить в состояние ожидания ввода номера пользователя
@router.callback_query(F.data.in_(['Добавить пользователя', 'Удалить пользователя']), StateFilter(default_state))
async def us_ph_handler(callback: CallbackQuery, state: FSMContext):
    await state.update_data(add_or_drop=callback.data)
    await callback.message.edit_text(text='Введите номер телефона устройства, пример: +79998886655',
                                     reply_markup=cancel())

    await state.set_state(FSMFillForm.fill_lc_number)



# Этот хэндлер будет срабатывать, если введен корректный номер пользователя
# и переводить в состояние ожидания ввода номера устройства
@router.message(StateFilter(FSMFillForm.fill_lc_number),
                lambda x: phonenumbers.is_valid_number(phonenumbers.parse(x.text, None)))
async def lc_ph_handler(message: Message, state: FSMContext):
    await state.update_data(lc_number=message.text)
    exist_lock = await check_lock(message.text)
    if exist_lock:
        await message.answer('Спасибо! Теперь введите номер телефона пользователя, пример: +79998886655' )

        await state.set_state(FSMFillForm.fill_us_number)
    else:
        await message.answer('Нет устройства с данным номером!')
        await state.clear()


# Этот хэндлер будет срабатывать, если введен корректный номер устройтва
@router.message(StateFilter(FSMFillForm.fill_us_number),
                lambda x: phonenumbers.is_valid_number(phonenumbers.parse(x.text, None)))
async def add_or_drop_handler(message: Message, state: FSMContext):
    await state.update_data(us_number=message.text)
    user_data = await state.get_data()
    exist_user = await check_user(user_data['lc_number'], user_data['us_number'])
    if user_data['add_or_drop'] == 'Добавить пользователя':
        if exist_user:
            await message.answer('Пользователь уже существует!')
        else:
            #print(user_data)
            await add_user(user_data)
            await message.answer('Спасибо! Пользователь успешно добавлен.')
    else:
        if exist_user:
            await drop_user(user_data['us_number'], user_data['lc_number'])
            await message.answer('Спасибо! Пользователь успешно удален.')
        else:
            await message.answer('Пользователя не существует на устройстве!')
    await state.clear()












