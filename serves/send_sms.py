import aiohttp
import asyncio
from config_data.config import load_config, Config

config: Config = load_config()

API_URL = "https://smsc.ru/sys/send.php"
LOGIN = config.ap.login_sms  # Ваш логин в СМС-центре
PASSWORD = config.ap.password_sms  # Ваш пароль или MD5-хэш пароля
SENDER = "SKD-servis"  # Имя отправителя (если подключено)

async def send_sms(phone_number: str, message: str):
    """
    Отправляет SMS через СМС-центр
    :param phone_number: Номер телефона получателя (например, "79991234567")
    :param message: Текст сообщения
    :return: Ответ API СМС-центра
    """
    async with aiohttp.ClientSession() as session:
        params = {
            #"apikey": API_KEY,
            "login": LOGIN,
            "psw": PASSWORD,
            "phones": phone_number,
            "mes": message,
            #"sender": SENDER,
            "fmt": 3  # Формат ответа: JSON
        }
        try:
            async with session.get(API_URL, params=params) as response:
                response_data = await response.json()
                if "error_code" in response_data:
                    print(f"Ошибка отправки: {response_data['error_code']} - {response_data['error']}")
                else:
                    print(f"SMS успешно отправлено! ID сообщения: {response_data.get('id')}")
                return response_data
        except Exception as e:
            print(f"Произошла ошибка при отправке SMS: {e}")

# Асинхронный запуск
async def add_send_sms(lc_namber, us_number, number):
    #phone = "+79016154674"  # Номер получателя
    text = f"1234#TEL00{us_number}#{number}#"
    await send_sms(lc_namber, text)

async def dell_send_sms(lc_namber, us_number):
    #phone = "+79016154674"  # Номер получателя
    text = f"1234#DEL00{us_number}#"
    await send_sms(lc_namber, text)

# Запуск события
#if __name__ == "__main__":
 #   asyncio.run(main_send_sms())