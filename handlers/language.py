MESSAGES = {
    "ru": {
        # Тексты главного меню
        "main_menu": (
            "👋 Добро пожаловать в наш VPN-сервис 🛡️\n\n"
            "Здесь вы можете быстро и безопасно подключить высокоскоростной VPN.\n\n"
            "Выберите нужное действие в меню ниже:"
        ),
        
        # Текст для активной подписки
        "profile_active": (
            "✅ Статус подписки: **Активна**\n"
            "📦 Тариф: `{tariff}`\n"
            "⏳ Действует до: **{expires_formatted}**"
        ),
        
        # Текст для неактивной подписки
        "profile_inactive": (
            "❌ Статус подписки: **Не активна**\n"
            "У вас пока нет активных подписок. Выберите тариф в меню ниже 👇"
        ),
    }
}

def get_text(key: str, lang: str = "ru", **kwargs) -> str:
    text = MESSAGES.get(lang, MESSAGES["ru"]).get(key, f"Missing text: {key}")
    if kwargs:
        return text.format(**kwargs)
    return text



