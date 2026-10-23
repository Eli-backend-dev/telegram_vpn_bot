from aiogram.types import CallbackQuery
from aiogram import F, Router
from sqlalchemy.ext.asyncio import AsyncSession

from keyboards import get_tariffs_keyboard, get_main_keyboard, get_back_keyboard


subscription_router = Router()

@subscription_router.callback_query(F.data == "buy_vpn")
async def process_buy_vpn(callback: CallbackQuery):
    # Обязательно гасим «часики» загрузки на кнопке
    await callback.answer()
    
    # Отправляем пользователю ответ или список тарифов
    await callback.message.edit_text(
        "💳 Выберите подходящий тариф для оформления подписки:",
        reply_markup=get_tariffs_keyboard()
    )

