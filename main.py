import asyncio, redis, os
from aiogram import Bot, Dispatcher
from dotenv import load_dotenv
from sqlalchemy.ext.asyncio import create_async_engine
import redis.asyncio as aioredis
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from apscheduler.schedulers.asyncio import AsyncIOScheduler



from database.run_db import init_db
from handlers.start import start_router
from handlers.demo import demo_router
from middleware import AntiFloodMiddleware, DbSessionMiddleware
from database.models import Base
from handlers.subscription import subscription_router
from services.checker import check_expired_subscriptions
from handlers.referral import referral_router



DB_USER = os.getenv("DB_USER")
DB_PASSWORD = os.getenv("DB_PASSWORD")
DB_HOST = os.getenv("DB_HOST")
DB_PORT = os.getenv("DB_PORT")
DB_NAME = os.getenv("DB_NAME")
DATABASE_URL = f"postgresql+asyncpg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"



load_dotenv()

bot = Bot(token=os.getenv("BOT_TOKEN"))
dp = Dispatcher()


async def main():
    bot = Bot(token=os.getenv("BOT_TOKEN"))
    dp = Dispatcher()

    await init_db()
    engine = create_async_engine(DATABASE_URL, echo=True)
    async_session = async_sessionmaker(engine, expire_on_commit=False)
    redis_client = aioredis.Redis(
        host="localhost",
        port=6379,
        db=0,
        decode_responses=True
    )


    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

   
    # 1. Защита от флуда на внешнем уровне (outer)
    dp.update.middleware(AntiFloodMiddleware(redis=redis_client, limit_seconds=1))

    # 2. Сессия БД на внутреннем уровне (inner)
    dp.message.middleware(DbSessionMiddleware(session_pool=async_session))
    dp.callback_query.middleware(DbSessionMiddleware(session_pool=async_session))

    

    dp.include_routers(start_router, subscription_router, demo_router, referral_router )

    scheduler = AsyncIOScheduler(timezone="Europe/Moscow")
    scheduler.add_job(check_expired_subscriptions, "interval", seconds=60)
    
    # 3. Запускаем планировщик
    scheduler.start()
   
    try:
        await dp.start_polling(bot)
    finally:
        await redis.close()
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(main())