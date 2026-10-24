from datetime import datetime
from sqlalchemy import select


from database.postgres import async_session_engine  # Ваша фабрика сессий (async_sessionmaker)
from database.models import Subscription

async def check_expired_subscriptions():
    """
    Фоновая задача: проверяет все подписки, у которых истек срок действия,
    и отключает их (is_active = False).
    """
    async with async_session_engine() as session:
        now = datetime.now()
        
        # 1. Ищем все подписки, которые еще активны (is_active = True),
        # но время их окончания (expires_at) уже прошло.
        stmt = select(Subscription).where(
            Subscription.expires_at < now,
            Subscription.is_active == True
        )
        result = await session.execute(stmt)
        expired_subs = result.scalars().all()

        if not expired_subs:
            return  # Если истекших нет — просто выходим

        # 2. Проходим по каждой истекшей подписке и деактивируем её
        for sub in expired_subs:
            sub.is_active = False
            
            # 💡 Здесь в будущем мы вызовем функцию из vpn_service.py, 
            # чтобы заблокировать ключ на самом VPN-сервере (Marzban / 3X-UI)
            # await vpn_service.disable_user_key(sub.user_id)
            
            print(f"⏰ Подписка #{sub.id} (тариф: {sub.tariff}) у пользователя ID {sub.user_id} истекла.")

        # 3. Сохраняем изменения в базе данных PostgreSQL
        await session.commit()