from rich import traceback
traceback.install()

import asyncio, redis, os
from aiogram import Bot, Dispatcher
from dotenv import load_dotenv
from apscheduler.schedulers.asyncio import AsyncIOScheduler



from database.postgres import async_session, engine
from database.redis import redis_client

from handlers.start import start_router
from handlers.demo import demo_router
from handlers.subscription import subscription_router
from handlers.referral import referral_router
from handlers.my_podpiska import profile_router
from handlers.support import support_router

from middleware import AntiFloodMiddleware, DbSessionMiddleware
from services.checker import check_expired_subscriptions




from middleware import MaintenanceMiddleware




load_dotenv()


async def main():
    bot = Bot(token=os.getenv("BOT_TOKEN"))
    dp = Dispatcher()

   
    # 1. Защита от флуда на внешнем уровне (outer)
    dp.update.middleware(AntiFloodMiddleware(redis=redis_client, limit_seconds=1))

    # 2. Сессия БД на внутреннем уровне (inner)
    dp.message.outer_middleware(DbSessionMiddleware(midd_async_session=async_session))
    dp.callback_query.outer_middleware(DbSessionMiddleware(midd_async_session=async_session))



    dp.message.outer_middleware(MaintenanceMiddleware())
    dp.callback_query.outer_middleware(MaintenanceMiddleware())

    

    dp.include_routers(start_router, subscription_router, demo_router, referral_router, profile_router, support_router )

    scheduler = AsyncIOScheduler(timezone="Europe/Moscow")
    scheduler.add_job(check_expired_subscriptions, "interval", seconds=60)
    
    # 3. Запускаем планировщик
    scheduler.start()
   
    try:
        await dp.start_polling(bot)
    finally:
        await redis_client.close()
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(main())