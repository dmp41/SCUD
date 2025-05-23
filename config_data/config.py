from dataclasses import dataclass
from environs import Env


@dataclass
class DatabaseConfig:
    database: str         # Название базы данных
    db_host: str          # URL-адрес базы данных
    db_user: str          # Username пользователя базы данных
    db_password: str      # Пароль к базе данных


@dataclass
class TgBot:
    token: str            # Токен для доступа к телеграм-боту
    owner_ids: list[int]  # Список id администраторов бота
    token_pay: str        # Tокен для платежей

@dataclass
class AdminPhone:
    number: str            # Номер телефона администратора СКУД
    login_sms: str         # Логин smsc
    password_sms: str          # Пароль smsc

@dataclass
class Config:
   tg_bot: TgBot
   db: DatabaseConfig
   ap: AdminPhone

def load_config(path: str | None = None) -> Config:

    env: Env = Env()
    env.read_env(path)

    return Config(
        tg_bot=TgBot(
            token=env('BOT_TOKEN'),
            owner_ids=list(map(int, env.list('ADMIN_IDS'))),
            token_pay=env('PAYMENTS_TOKEN')
        ),
        db=DatabaseConfig(
            database=env('DATABASE'),
            db_host=env('DB_HOST'),
            db_user=env('DB_USER'),
            db_password=env('DB_PASSWORD')
        ),
        ap=AdminPhone(
            number=env('NUMBER'),
            login_sms=env('LOGIN_SMS'),
            password_sms=env('PASSWORD_SMS')
        )
    )