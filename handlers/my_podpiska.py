from aiogram import F, Router
from aiogram.types import CallbackQuery, Message
from sqlalchemy.ext.asyncio import AsyncSession


from database.queries import get_active_subscription
from keyboards import get_back_keyboard  
from handlers.language import get_text

profile_router = Router()


@profile_router.callback_query(F.data == "profile")
async def show_profile_callback(callback: CallbackQuery, session: AsyncSession):
  sub = await get_active_subscription(
    session=session,
    user_id=callback.from_user.id
  )

  

  if sub and sub.is_active:
    # Форматируем дату окончания 
    expires_formatted = sub.expires_at.strftime("%d.%m.%Y в %H:%M")
    text = get_text(
            "profile_active", 
            lang="ru", 
            tariff=sub.tariff, 
            expires_formatted=expires_formatted
        )
    
  else:
    text = get_text("profile_inactive", lang="ru")

  await callback.message.edit_text(
      text, parse_mode="Markdown", reply_markup=get_back_keyboard()
  )
  await callback.answer()