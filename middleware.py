# склад 

# 1. Проброс сессии Базы Данных (чтобы не открывать DB вручную в каждом хэндлере).
# 2. Проверку / авторегистрацию пользователя в БД.
# 3. Защиту от флуда


from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, User, Message, CallbackQuery


# redis
class AntiFloodMiddleware(BaseMiddleware):
    """Тихий Anti-Flood: сбрасывает частые сообщения и клики по кнопкам за 1 запрос к Redis"""
    def __init__(self, redis_client = None, redis=None, limit_seconds: int = 1):
        # Если передали redis (из main.py), используем его, иначе берём redis_client
        self.redis = redis if redis is not None else redis_client
        self.limit = int(limit_seconds)

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        user: User = data.get("event_from_user")

        if user:
            key = f"flood:{user.id}"
            
            # Атомарно пытаемся установить ключ. 
            # Если ключа не было, set вернет True (или значение), и мы пропустим дальше.
            # Если ключ уже есть (флаг nx=True), set вернет None, значит — флуд!
            is_new = await self.redis.set(key, "1", ex=self.limit, nx=True)
            
            if not is_new:
                if isinstance(event, CallbackQuery):
                    await event.answer()  # Тихо гасим крутящийся значок на кнопке
                return  # Прерываем обработку (сообщение/клик сбрасываются)

        return await handler(event, data)


# postgres
class DbSessionMiddleware(BaseMiddleware):

  def __init__(self, midd_async_session):
    self.midd_async_session = midd_async_session # Внутри него уже зашит и адрес, и логика

  async def __call__(
      self,
      handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
      event: TelegramObject,
      data: Dict[str, Any],
  ) -> Any:
    async with self.midd_async_session() as session:
      data["session"] = session
      return await handler(event, data)



from typing import Any, Awaitable, Callable, Dict
from aiogram import BaseMiddleware
from aiogram.types import Message, TelegramObject
from config import ADMIN_IDS


class MaintenanceMiddleware(BaseMiddleware):

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any],
    ) -> Any:
        # Проверяем, есть ли пользователь в объекте события
        user = data.get("event_from_user")

        if user and user.id not in ADMIN_IDS:
            # Если событие — обычное сообщение, можно вежливо ответить
            if isinstance(event, Message):
                await event.answer(
                    "🔧 Бот находится на техническом обслуживании. Доступ ограничен."
                )
            # Прерываем дальше обработку цепи handlers для чужих пользователей
            return

        # Если пользователь — админ/разработчик, пропускаем дальше
        return await handler(event, data)