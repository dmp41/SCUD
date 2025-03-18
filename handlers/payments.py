import json
from aiogram import types, Router, F, Bot
from aiogram.types import PreCheckoutQuery, Message, CallbackQuery
from config_data.config import Config, load_config
from database.add_drop_user import add_user, drop_user
import redis.asyncio as redis

from database.redis_data import get_user_data
from serves.send_sms import add_send_sms, dell_send_sms
router: Router = Router()

config: Config = load_config()

@router.callback_query(F.data == "Оплатить (100руб.)")
async def buy(callback: CallbackQuery, bot: Bot):
    if config.tg_bot.token_pay.split(':')[1] == 'TEST':
        await callback.message.answer("Тестовый платеж!!!")
    # Рассчет стоимости подписки
    PRICE = types.LabeledPrice(label=f"Добавление/удаление пользователя",
                               amount=10000)
    await bot.send_invoice(chat_id=callback.message.chat.id,
                           title="Добавление/удаление пользователя",
                           description=f"Добавление / удаление пользователя устройства",
                           provider_token=config.tg_bot.token_pay,
                           currency="rub",
                           prices=[PRICE],
                           start_parameter="test-payment",
                           payload="test-invoice-payload")

@router.message(F.text == "Далее")
async def buy(message: Message):
    bot = message.bot
    if config.tg_bot.token_pay.split(':')[1] == 'TEST':
        await message.answer("Тестовый платеж!!!")
    # Рассчет стоимости подписки
    PRICE = types.LabeledPrice(label=f"Добавление/удаление пользователя",
                               amount=10000)
    await bot.send_invoice(chat_id=message.chat.id,
                           title="Добавление/удаление пользователя",
                           description=f"Добавление / удаление пользователя устройства",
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

     #r = redis.Redis(decode_responses=True)
     #r1 = await r.get('user_data')
     #user_data = json.loads(r1)
     user_data = await get_user_data()

     if user_data['add_or_drop'] == 'Добавить пользователя':

        await add_user(user_data)
        #await add_send_sms(user_data['lc_number'], user_data['us_number'], user_data['number'])
        await message.answer('Спасибо! ПОЛЬЗОВАТЕЛЬ успешно добавлен.')
     else:

         await drop_user(user_data['us_number'], user_data['lc_number'])
         #await dell_send_sms(user_data['lc_number'], user_data['us_number'])
         await message.answer('Спасибо! ПОЛЬЗОВАТЕЛЬ успешно удален.')

     #await message.answer(f"Платеж на сумму {message.successful_payment.total_amount // 100}"
                         # f" {message.successful_payment.currency} прошел успешно!!!")


