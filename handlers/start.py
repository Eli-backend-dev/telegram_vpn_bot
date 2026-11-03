from aiogram import Router, F
from aiogram.filters import CommandStart
from aiogram.types import Message, CallbackQuery
from sqlalchemy.ext.asyncio import AsyncSession

from keyboards import get_main_keyboard
from database.queries import add_or_update_user
from handlers.language import MESSAGES, get_text

start_router = Router()

# 2. Хэндлер на команду /start (отправляет НОВОЕ сообщение)
@start_router.message(CommandStart())
async def cmd_start(message: Message, session: AsyncSession):
  await add_or_update_user(
      session=session,
      telegram_id=message.from_user.id,
      first_name=message.from_user.first_name
  )

  text = get_text("main_menu")
  
  await message.answer(text, parse_mode="HTML", reply_markup=get_main_keyboard())


# 3. Хэндлер на кнопку «Назад» (РЕДАКТИРУЕТ текущее сообщение)
@start_router.callback_query(F.data == "back_to_main")
async def process_back_to_main(callback: CallbackQuery):
    text = get_text("main_menu")
    await callback.message.edit_text(text, parse_mode="HTML", reply_markup=get_main_keyboard())
    await callback.answer()



