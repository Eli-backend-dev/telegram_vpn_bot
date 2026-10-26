from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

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
                InlineKeyboardButton(text="Моя подписка", callback_data="profile")
            ],
            [
                InlineKeyboardButton(text="English", callback_data="language")
            ]
           
            
        ]
    )
    return keyboard


TARIFFS = {
    "tariff_1m": {"title": "1 месяц — 150 руб.", "days": 30},
    "tariff_3m": {"title": "3 месяца — 400 руб.", "days": 90},
    "tariff_1y": {"title": "1 год — 1200 руб.", "days": 365},
}

def get_tariffs_keyboard() -> InlineKeyboardMarkup:
    """Генерирует клавиатуру с тарифами на основе словаря TARIFFS"""
    buttons = []
    
    # Создаем кнопку для каждого тарифа из словаря

    for code, info in TARIFFS.items():
        buttons.append([
            InlineKeyboardButton(text=info["title"], callback_data=code)
        ])

    buttons.append([
        InlineKeyboardButton(text="⬅️ Назад в меню", callback_data="back_to_main")
    ])
    
    return InlineKeyboardMarkup(inline_keyboard=buttons)



def get_back_keyboard(callback_data: str = "back_to_main") -> InlineKeyboardMarkup:
    """Универсальная клавиатура с одной кнопкой 'Назад'"""
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="⬅️ Назад", callback_data=callback_data)]
        ]
    )
