from aiogram.types import CallbackQuery
from aiogram import F, Router
from aiogram.types import LabeledPrice, Message
from aiogram.types import PreCheckoutQuery

from keyboards import  get_payment_methods_keyboard, get_stars_tariffs_keyboard, get_crypto_tariffs_keyboard, TARIFFSSTARS, TARIFFSCRYPTO


subscription_router = Router()

@subscription_router.callback_query(F.data == "buy_vpn")
async def process_buy_vpn(callback: CallbackQuery):
    await callback.message.edit_text(
        "💳 **Выберите способ оплаты:**",
        reply_markup=get_payment_methods_keyboard(),
        parse_mode="Markdown"
    )
    await callback.answer()


@subscription_router.callback_query(F.data == "pay_method:stars")
async def show_stars_tariffs(callback: CallbackQuery):
    await callback.message.edit_text(
        "⭐ **Выберите тариф для оплаты Звёздами:**",
        reply_markup=get_stars_tariffs_keyboard(),
        parse_mode="Markdown"
    )
    await callback.answer()


@subscription_router.callback_query(F.data == "pay_method:crypto")
async def show_crypto_tariffs(callback: CallbackQuery):
    await callback.message.edit_text(
        "🪙 **Выберите тариф для оплаты Криптовалютой:**",
        reply_markup=get_crypto_tariffs_keyboard(),
        parse_mode="Markdown"
    )
    await callback.answer()


@subscription_router.callback_query(F.data.startswith("tariff:stars:"))
async def process_stars_payment(callback: CallbackQuery):
    _, _, tariff_code = callback.data.split(":")
    tariff = TARIFFSSTARS.get(tariff_code)
    
    await callback.message.bot.send_invoice(
        chat_id=callback.from_user.id,
        title=f"Fast VPN ({tariff['title']})",
        description=f"Доступ к VPN на {tariff['days']} дней",
        payload=f"sub_stars_{tariff_code}_{callback.from_user.id}", # Уникальный айди заказа
        currency="XTR",  # Обязательно указываем валюту Звёзд
        prices=[LabeledPrice(label=tariff["title"], amount=tariff["price"])]
    )
    await callback.answer()    






@subscription_router.pre_checkout_query()
async def process_pre_checkout_query(pre_checkout_query: PreCheckoutQuery):
    # Обязательно отвечаем True, иначе платеж не пройдет
    await pre_checkout_query.answer(ok=True)    



@subscription_router.message(F.successful_payment)
async def process_successful_payment(message: Message):
    payment_info = message.successful_payment
    payload = payment_info.invoice_payload  # Здесь наш "sub_stars_tariff_1m_123456"
    
    # Разбираем payload, чтобы узнать какой тариф купили
    _, _, tariff_code, user_id = payload.split("_")
    
    # 🚀 Здесь пишем логику выдачи VPN (например, сохраняем в базу данных)
    
    await message.answer(
        "🎉 **Оплата прошла успешно!**\n\n"
        "Ваша подписка на Fast VPN активирована. Нажмите /profile, чтобы получить доступ."
    )    