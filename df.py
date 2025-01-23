import aiohttp
import asyncio


API_URL = "https://smsc.ru/sys/send.php"
LOGIN = "dmt2"  # Ваш логин в СМС-центре
PASSWORD = "Dv213141"  # Ваш пароль или MD5-хэш пароля
SENDER = "SKD-servis"  # Имя отправителя (если подключено)
API_KEY ="b8fk1z-a1A6m6X7a8V8m2K3z4W7d7W757"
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
async def main_send_sms(ph_lock, ):
    phone = "79016154674"  # Номер получателя
    text = "Привет! Это тестовое сообщение через СМС-центр."
    await send_sms(phone, text)

# Запуск события
if __name__ == "__main__":
    asyncio.run(main_send_sms())