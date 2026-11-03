from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder

def get_main_keyboard() -> InlineKeyboardMarkup:
    keyboard = InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="💎 Оформить подписку", callback_data="buy_vpn")
            ],
            [
                InlineKeyboardButton(text="🎁 Демо-доступ (24 часа)", callback_data="get_demo")
            ],
            [
                InlineKeyboardButton(text="👥 Мои рефералы", callback_data="show_referrals")
            ],
            [
                InlineKeyboardButton(text="🌐 Моя подписка", callback_data="profile")
            ],
            [
                InlineKeyboardButton(text="Техническая поддержка", callback_data="tech_support")
            ]
           
            
        ]
    )
    return keyboard




TARIFFSSTARS = {
    "tariff_1m": {"title": "1 месяц", "days": 30, "price": 100},  
    "tariff_3m": {"title": "3 месяца", "days": 90, "price": 250},
    "tariff_1y": {"title": "1 год", "days": 365, "price": 800},
}

TARIFFSCRYPTO = {
    "tariff_1m": {"title": "1 месяц", "days": 30, "price": 2.0},  
    "tariff_3m": {"title": "3 месяца", "days": 90, "price": 5.0},
    "tariff_1y": {"title": "1 год", "days": 365, "price": 15.0},
}



def get_payment_methods_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(text="⭐ Telegram Stars", callback_data="pay_method:stars")
    builder.button(text="🪙 Криптовалюта", callback_data="pay_method:crypto")
    builder.button(text="⬅️ Назад в меню", callback_data="back_to_main")
    builder.adjust(1)
    return builder.as_markup()


def get_stars_tariffs_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for tariff_code, data in TARIFFSSTARS.items():
        builder.button(text=f"⭐ {data['title']} — {data['price']} звезд", callback_data=f"tariff:stars:{tariff_code}")
    builder.button(text="⬅️ К выбору оплаты", callback_data="buy_vpn")
    builder.adjust(1)
    return builder.as_markup()


def get_crypto_tariffs_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for tariff_code, data in TARIFFSCRYPTO.items():
        builder.button(text=f"🪙 {data['title']} — {data['price']} USDT", callback_data=f"tariff:crypto:{tariff_code}")
    builder.button(text="⬅️ К выбору оплаты", callback_data="buy_vpn")
    builder.adjust(1)
    return builder.as_markup()






def get_back_keyboard(callback_data: str = "back_to_main") -> InlineKeyboardMarkup:
    """Универсальная клавиатура с одной кнопкой 'Назад'"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ Назад", callback_data=callback_data)]
        ]
    )


def get_support_keyboard() -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    
    # Кнопка 1: Ссылка на вашу группу/канал
    builder.button(
        text="📢 Наш канал / Группа", 
        url="https://t.me/+6wEIBkfeLZZmYmQy"
    )
    
    builder.button(text="⬅️ Назад в меню", callback_data="back_to_main")

    # Располагаем кнопки друг под другом (по 1 в строке)
    builder.adjust(1)
    
    return builder.as_markup()