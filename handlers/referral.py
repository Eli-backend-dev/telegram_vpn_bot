from aiogram import Router, F
from aiogram.types import Message, CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from services.referral_service import count_invited_friends, save_invited_user
from keyboards import get_back_keyboard

referral_router = Router()

# 1. Обработка старта с реферальным кодом (/start ref_12345)
@referral_router.message(F.text.startswith("/start ref_"))
async def cmd_start_with_ref(message: Message, session: AsyncSession):
    try:
        # Достаем ID пригласившего из текста команды
        referrer_id = int(message.text.split("_")[1])
        referred_id = message.from_user.id
        
        # Исправлено: открываем сессию через async_session
        
            # Вызываем сервис для регистрации связи
        success = await save_invited_user(session, referrer_id, referred_id)
        if success:
            await message.answer("🎉 Вы зарегистрировались по реферальной ссылке!")
    except (IndexError, ValueError):
        pass
    
    # Дальше идет обычная логика приветствия...
    await message.answer("Добро пожаловать в VPN бот!")


# 2. Обработка нажатия на кнопку "Мои рефералы"
@referral_router.callback_query(F.data == "show_referrals")
async def show_referrals_callback(callback: CallbackQuery, session: AsyncSession):
    user_id = callback.from_user.id
    
    
    invited_count = await count_invited_friends(session, user_id)
    
   # Просто подставляем ваш реальный юзернейм без запроса к API
    bot_username = "your_bot_username"  # Замените на юзернейм вашего бота (без @)
    ref_link = f"https://t.me/{bot_username}?start=ref_{user_id}"
    
    text = (
        f"👥 **Ваша реферальная программа:**\n\n"
        f"Приглашено друзей: **{invited_count}**\n\n"
        f"🔗 Ваша ссылка для приглашений:\n`{ref_link}`"
    )
    
    await callback.message.edit_text(text, parse_mode="Markdown", reply_markup=get_back_keyboard())
    await callback.answer()
    