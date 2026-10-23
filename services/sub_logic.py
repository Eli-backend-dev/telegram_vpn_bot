# этот файл проверяет время подписок 

from datetime import datetime, timedelta
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from database.run_db import async_session  # Ваша фабрика сессий (async_sessionmaker)
from database.models import Subscription



async def add_subscription_and_time(
    session: AsyncSession, 
    user_id: int, 
    tariff_name: str, 
    days: int
) -> datetime:
    now = datetime.now()
    
    result = await session.execute(
        select(func.max(Subscription.expires_at)).where(
            Subscription.user_id == user_id,
            Subscription.is_active == True,
            Subscription.expires_at > now
        )
    )
    latest_expires = result.scalar()
    
    # 2. Если есть активный доступ, прибавляем дни к нему. Иначе — отсчитываем от сейчас.
    start_point = latest_expires if latest_expires and latest_expires > now else now
    new_expires_at = start_point + timedelta(days=days)
    
    # 3. Создаем запись в таблице подписок
    new_sub = Subscription(
        user_id=user_id,
        tariff=tariff_name,
        expires_at=new_expires_at,
        is_active=True
    )
    session.add(new_sub)
    await session.commit()
    
    return new_expires_at




async def check_user_has_tariff(session: AsyncSession, user_id: int, tariff_name: str) -> bool:
    """
    Проверяет, брал ли пользователь конкретный тариф раньше (например, 'demo').
    """
    result = await session.execute(
        select(Subscription).where(
            Subscription.user_id == user_id,
            Subscription.tariff == tariff_name
        )
    )
    return result.scalars().first() is not None





async def get_active_subscription_end(session: AsyncSession, user_id: int) -> datetime | None:
    """
    Возвращает дату окончания самой последней активной подписки пользователя,
    либо None, если активных подписок нет.
    """
    now = datetime.now()
    
    result = await session.execute(
        select(func.max(Subscription.expires_at)).where(
            Subscription.user_id == user_id,
            Subscription.is_active == True,
            Subscription.expires_at > now
        )
    )
    return result.scalar()




