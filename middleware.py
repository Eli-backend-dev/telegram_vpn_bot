# пишется класс-обработчик, который определяет логику: что сделать до выполнения хэндлера и что делать после.

# 1. Проброс сессии Базы Данных (чтобы не открывать DB вручную в каждом хэндлере).
# 2. Проверку / авторегистрацию пользователя в БД.
# 3. Защиту от флуда

import time
from typing import Callable, Dict, Any, Awaitable
from aiogram import BaseMiddleware
from aiogram.types import TelegramObject, User, Message, CallbackQuery
import redis.asyncio as aioredis
from sqlalchemy.ext.asyncio import async_sessionmaker


class AntiFloodMiddleware(BaseMiddleware):
    """Тихий Anti-Flood: сбрасывает частые сообщения и клики по кнопкам"""
    def __init__(self, redis: aioredis, limit_seconds: int = 1):
        self.redis = redis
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
            
            # Проверяем наличие ключа через безопасный метод exists
            exists = await self.redis.exists(key)
            if exists:
                if isinstance(event, CallbackQuery):
                    await event.answer() # Тихо гасим крутящийся значок на кнопке
                return

            # Устанавливаем блокировку с помощью setex без конфликтующих флагов
            await self.redis.setex(key, self.limit, "1")

        return await handler(event, data)
                

        return await handler(event, data)



class DbSessionMiddleware(BaseMiddleware):
    """Передаёт асинхронную сессию SQLAlchemy в data['session']"""
    def __init__(self, session_pool: async_sessionmaker):
        self.session_pool = session_pool

    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        async with self.session_pool() as session:
            data["session"] = session
            return await handler(event, data)