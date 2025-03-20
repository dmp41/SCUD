
from aiogram import types, Router, F, Bot
from aiogram.types import PreCheckoutQuery, Message, CallbackQuery
from config_data.config import Config, load_config
from database.add_drop_user import add_user, drop_user
from database.redis_data import get_red
from keyboards.keyboard_utils import main_menu_keyboard_1
from lexicon.lexicon import user_menu
from serves.send_sms import add_send_sms, dell_send_sms
router: Router = Router()

config: Config = load_config()


async def buy(message: Message):
    bot = message.bot
    if config.tg_bot.token_pay.split(':')[1] == 'TEST':
        await message.answer("Тестовый платеж!!!")
    user_data = await get_red('user_data')
    PRICE = types.LabeledPrice(label=f"{user_data['add_or_drop']}",
                               amount=10000)
    await bot.send_invoice(chat_id=message.chat.id,
                           title=f"{user_data['add_or_drop']}",
                           description=f"{user_data['add_or_drop']}"
                                       f"{user_data['us_number']}"
                                       f"устройства {user_data['lc_number']}",
                           provider_token=config.tg_bot.token_pay,
                           currency="rub",
                           prices=[PRICE],
                           start_parameter="test-payment",
                           payload="test-invoice-payload")

# pre checkout  (must be answered in 10 seconds)
@router.pre_checkout_query()
async def pre_checkout_query(pre_checkout_query: PreCheckoutQuery, bot: Bot):
    await bot.answer_pre_checkout_query(pre_checkout_query.id, ok=True)


# successful payment
@router.message(F.successful_payment)
async def successful_payment(message: Message):

     user_data = await get_red('user_data')



     if user_data['add_or_drop'] == 'Добавить пользователя':

        await add_user(user_data)
        #await add_send_sms(user_data['lc_number'], user_data['us_number'], user_data['number'])
        await message.answer(
            text='Выберите действие',
            reply_markup=main_menu_keyboard_1(*user_menu))
     else:

        await drop_user(user_data['us_number'], user_data['lc_number'])
        #await dell_send_sms(user_data['lc_number'], user_data['us_number'])
        await message.answer(
            text='Выберите действие',
            reply_markup=main_menu_keyboard_1(*user_menu))




