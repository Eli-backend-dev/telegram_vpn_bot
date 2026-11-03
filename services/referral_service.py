# То есть «принести назад» или «перенаправить» к источнику.

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from services.sub_logic import add_subscription_and_time
from database.models import Referral



async def save_invited_user(session: AsyncSession, referrer_id: int, referred_id: int) -> bool:
    """
    Сохраняет связь: кто кого пригласил.
    Возвращает True, если связь успешно записана, и False, если запись невозможна.
    """
    # 1. Защита от накрутки: нельзя пригласить самого себя
    if referrer_id == referred_id:
        return False

    # 2. Проверяем, есть ли уже запись об этом приглашенном пользователе
    existing = await session.execute(
        select(Referral).where(Referral.referred_id == referred_id)
    )
    if existing.scalar_one_or_none():
        return False  # Пользователь уже был кем-то приглашен раньше

    # 3. Создаем новую запись и сохраняем в базе
    new_referral = Referral(referrer_id=referrer_id, referred_id=referred_id)
    session.add(new_referral)
    await session.commit()

    return True



async def add_bonus_to_referrer(session: AsyncSession, referrer_id: int, bonus_days: int = 5) -> None:
    """
    Начисляет бонусные дни пользователю, который пригласил друга.
    Делегирует работу по добавлению времени в sub_service.
    """
    await add_subscription_and_time(
        session=session,
        user_id=referrer_id,
        tariff_name="referral_bonus",
        days=bonus_days
    )




async def count_invited_friends(session: AsyncSession, user_id: int) -> int:
    """
    Считает, сколько всего друзей пригласил конкретный пользователь.
    Возвращает число (например: 0, 3, 5).
    """
    result = await session.execute(
        select(func.count(Referral.id)).where(
            Referral.referrer_id == user_id
        )
    )
    # result.scalar() вернет число (например, 3) или 0, если никто не переходил
    return result.scalar() or 0




