from aiogram.filters import BaseFilter
from aiogram.types import  Message
from config_data.config import load_config, Config


_config = load_config()
_owner_ids = _config.tg_bot.owner_ids

class IsOwner(BaseFilter):
    async def __call__(self, message: Message) -> bool:
        return message.from_user.id in _owner_ids
