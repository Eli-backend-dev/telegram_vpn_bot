from aiogram import Router, F
from aiogram.types import Message, CallbackQuery

from services.referral_service import count_invited_friends, save_invited_user
from database.postgres import async_session_engine  # Используем готовую фабрику сессий

referral_router = Router()

# 1. Обработка старта с реферальным кодом (/start ref_12345)
@referral_router.message(F.text.startswith("/start ref_"))
async def cmd_start_with_ref(message: Message):
    try:
        # Достаем ID пригласившего из текста команды
        referrer_id = int(message.text.split("_")[1])
        referred_id = message.from_user.id
        
        # Исправлено: открываем сессию через async_session
        async with async_session_engine() as session:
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
async def show_referrals_callback(callback: CallbackQuery):
    user_id = callback.from_user.id
    
    # Исправлено: используем переменную async_session вместо async_sessionmaker
    async with async_session_engine() as session:
        invited_count = await count_invited_friends(session, user_id)
    
    bot_username = (await callback.bot.get_me()).username
    ref_link = f"https://t.me/{bot_username}?start=ref_{user_id}"
    
    text = (
        f"👥 **Ваша реферальная программа:**\n\n"
        f"Приглашено друзей: **{invited_count}**\n\n"
        f"🔗 Ваша ссылка для приглашений:\n`{ref_link}`"
    )
    
    await callback.message.edit_text(text, parse_mode="Markdown")
    await callback.answer()
    