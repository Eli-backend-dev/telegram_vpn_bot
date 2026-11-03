from aiogram.types import Message, CallbackQuery
from aiogram import F, Router
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

from keyboards import get_support_keyboard 

support_router = Router()

# Пример для текстовой или инлайн-кнопки «Техподдержка»
@support_router.callback_query(F.data == "tech_support")
async def show_support_menu(callback: CallbackQuery):
    text = (
        "🛠 **Техническая поддержка**\n\n"
        "Выберите нужный пункт ниже:\n"
        "• В нашей группе можно пообщаться и почитать новости.\n"
        "• В чате поддержки мы ответим на любые ваши вопросы.\n"
        "[Политика конфиденциальности](https://telegra.ph/Vasha-politika-00-00)\n"
        "[Пользовательское соглашение](https://telegra.ph/Vashe-soglashenie-00-00)"
    
    )
    
    await callback.message.edit_text(
        text, 
        parse_mode="Markdown", 
        reply_markup=get_support_keyboard(),
        disable_web_page_preview=True
       
    )
    await callback.answer()



# ID вашей закрытой группы, куда бот будет пересылать вопросы
ADMIN_CHAT_ID = -5139413668

class SupportState(StatesGroup):
    waiting_for_message = State()

# Когда нажимают кнопку «Написать в поддержку»
@support_router.callback_query(F.data == "contact_support")
async def start_support_chat(callback: CallbackQuery, state: FSMContext):
    await callback.message.edit_text(
        "✍️ Напишите ваш вопрос или опишите проблему следующим сообщением, "
        "и наш бот перешлет его в службу поддержки.",
        reply_markup=None # убираем клавиатуру на время ввода
    )
    await state.set_state(SupportState.waiting_for_message)
    await callback.answer()

# Когда пользователь пишет текст сообщения
@support_router.message(SupportState.waiting_for_message)
async def forward_to_admin(message: Message, state: FSMContext):
    user_id = message.from_user.id
    username = message.from_user.username or "нет юзернейма"
    
    # Пересылаем в ваш рабочий чат
    text_for_admin = (
        f"📩 **Новое обращение в поддержку!**\n\n"
        f"От: @{username} (ID: `{user_id}`)\n"
        f"Сообщение:\n{message.text}"
    )
    
    await message.bot.send_message(ADMIN_CHAT_ID, text_for_admin, parse_mode="Markdown")
    
    # Отвечаем пользователю
    await message.answer("✅ Ваше сообщение отправлено! Мы ответим вам в ближайшее время.")
    
    # Сбрасываем состояние
    await state.clear()    