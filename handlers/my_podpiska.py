from aiogram import F, Router
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession


from database.queries import get_active_subscription
from keyboards import get_back_keyboard  

profile_router = Router()


@profile_router.callback_query(F.data == "profile")
async def show_profile_callback(callback: CallbackQuery, session: AsyncSession):
  sub = await get_active_subscription(
    session=session,
    telegram_id=callback.from_user.id,
    first_name=callback.from_user.first_name,
  )

  

  if sub and sub.is_active:
    # Форматируем дату окончания в красивый вид
    expires_formatted = sub.expires_at.strftime("%d.%m.%Y в %H:%M")
    text = (
        f"👤 **Ваш профиль**\n\n"
        f"🟢 Статус подписки: **Активна**\n"
        f"📦 Тариф: `{sub.tariff}`\n"
        f"⏳ Действует до: **{expires_formatted}**"
    )
  else:
    text = (
        f"👤 **Ваш профиль**\n\n"
        f"🔴 Статус подписки: **Не активна**\n\n"
        f"У вас пока нет активных подписок. Выберите тариф в меню ниже 👇"
    )

  await callback.message.edit_text(
      text, parse_mode="Markdown", reply_markup=get_back_keyboard()
  )
  await callback.answer()