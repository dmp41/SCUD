from aiogram.filters import BaseFilter, StateFilter, Command
from aiogram.types import CallbackQuery, Message
from config_data.config import load_config, Config
from aiogram import Router, F, Bot
#import redis
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import default_state, State, StatesGroup
from keyboards.keyboard_utils import main_menu_keyboard, cancel
from lexicon.lexicon import admin_menu
import redis.asyncio as redis
from database.add_drop_admin import add_admin, deactiv_admin
from database.serveses import activ_users, show_users_add, show_users_dell, dell_users

router: Router = Router()

config: Config = load_config()

admin_ids = config.tg_bot.admin_ids

class IsAdmin(BaseFilter):
    def __init__(self, admin_ids) -> None:
        self.admin_ids = admin_ids

    async def __call__(self, message: Message) -> bool:
        return message.from_user.id in self.admin_ids


class FSMFillForm(StatesGroup):
    # Создаем экземпляры класса State, последовательно
    # перечисляя возможные состояния, в которых будет находиться
    # бот в разные моменты взаимодейтсвия с пользователем
    fill_list = State()  # Состояние ожидания ввода списка тарифов
    #fill_ref_percent = State()  # Состояние ожидания ввода процента реферала



@router.message(IsAdmin(admin_ids), F.text == "admin")
async def admin_handler(message: Message) -> None:

    await message.answer(text='Меню',
                reply_markup=main_menu_keyboard(*admin_menu))


@router.callback_query(F.data.in_(['Добавить администратора', 'Удалить администратора']), StateFilter(default_state))
async def list_tax(callback: CallbackQuery, state: FSMContext):
    await state.update_data(add_or_deact=callback.data)
    if callback.data == 'Добавить администратора':
        await callback.message.edit_text(
            text='Введите данные: тел.админа, имя админа, тел.модуля, адрес',
            reply_markup=cancel()
        )
    else:
        await callback.message.edit_text(
            text='Введите данные: тел.админа',
            reply_markup=cancel()
        )
    await state.set_state(FSMFillForm.fill_list)

# Этот хэндлер будет срабатывать, если
@router.message(StateFilter(FSMFillForm.fill_list))
async def process_name_sent(message: Message, state: FSMContext):
    admin_data = await state.get_data()
    admin_list = message.text.split(',')
    print(admin_list)
    if admin_data['add_or_deact'] == 'Добавить администратора':
        await add_admin(*admin_list)
        await message.answer('Спасибо! Администратор добавлен!')
    else:
        await deactiv_admin(message.text)
        await message.answer('Спасибо! Администратор деактивирован!')
    await state.clear()


@router.message(IsAdmin(admin_ids), F.text == "show_add")
async def admin_handler(message: Message) -> None:
    list_users = await show_users_add()
    if list_users:
        list_users_show = [
            (i["lc_number"], f"fdggdh{i['ph_number']}fgjhdkd{i['number']}")
            for i in list_users
        ]
        text = "\n".join([f"{lc}: {desc}" for lc, desc in list_users_show])
        await message.answer(text=text)
        await activ_users()
    else:
        await message.answer(text='nothing')

@router.message(IsAdmin(admin_ids), F.text == "show_dell")
async def admin_handler(message: Message) -> None:
    list_users = await show_users_dell()
    if list_users:
        list_users_show = [
            (i["lc_number"], f"fgjhdkd{i['number']}")
            for i in list_users
        ]
        text = "\n".join([f"{lc}: {desc}" for lc, desc in list_users_show])
        await message.answer(text=text)
        await dell_users()
    else:
        await message.answer(text='nothing')