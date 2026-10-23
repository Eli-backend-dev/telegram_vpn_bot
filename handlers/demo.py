from aiogram import F, Router
from aiogram.types import CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from database.models import User
from services.sub_logic import add_subscription_and_time, check_user_has_tariff

demo_router = Router()

@demo_router.callback_query(F.data == "get_demo")
async def process_get_demo(callback: CallbackQuery, session: AsyncSession):
    telegram_id = callback.from_user.id

    result = await session.execute(select(User).where(User.telegram_id == telegram_id))
    user = result.scalars().first()

    if not user:
        await callback.answer("❌ Сначала запустите бота командой /start", show_alert=True)
        return

    # 2. Проверяем через сервис: брал ли он уже демо раньше
    already_used = await check_user_has_tariff(session, user.id, "demo")
    if already_used:
        await callback.answer("❌ Вы уже использовали бесплатный демо-период!", show_alert=True)
        return

    # 3. Выдаем демо на 1 день (24 часа) через универсальный сервис
    expires_at = await add_subscription_and_time(
        session=session,
        user_id=user.id,
        tariff_name="demo",
        days=1
    )
    formatted_date = expires_at.strftime('%d.%m.%Y %H:%M')
    
    await callback.message.edit_text(
        text=(
            "🎉 **Демо-доступ успешно активирован!**\n\n"
            f"⏳ Он действует до: <code>{formatted_date}</code>\n\n"
            "🔗 Ваша ссылка для подключения к VPN:\n"
            "<code>vless://your-vpn-key-example-here</code>\n\n"
            "Скопируйте её и вставьте в ваш VPN-клиент (v2rayNG, Streisand и др.)."
        ),
        parse_mode="HTML"
    )
    await callback.answer()