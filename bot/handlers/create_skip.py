"""Кнопки шагов создания: «⏭ Пропустить» и «❌ Отменить создание».

Вместо ввода «-» на шаге, который можно пропустить, пилот (админ) нажимает кнопку.
«Пропустить» повторно отправляет шагу тот же ответ, что и «-»: шаг сам решает,
что значит пропуск (пустое описание, без картинки и т.п.). «Отменить» сбрасывает
сценарий создания.
"""

from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, Update

router = Router()
_DISPATCHER = None


def set_dispatcher(dp) -> None:
    """Запоминаем диспетчер при старте: нужен, чтобы повторно отправить шагу ответ «-»."""
    global _DISPATCHER
    _DISPATCHER = dp


def create_step_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⏭ Пропустить", callback_data="create:skip")],
        [InlineKeyboardButton(text="❌ Отменить создание", callback_data="create:cancel")],
    ])


@router.callback_query(F.data == "create:skip")
async def create_skip(callback: CallbackQuery):
    await callback.answer()
    if _DISPATCHER is None or callback.message is None:
        return
    fake = callback.message.model_copy(update={
        "text": "-", "caption": None, "photo": None, "from_user": callback.from_user,
    })
    await _DISPATCHER.feed_update(callback.bot, Update(update_id=0, message=fake))


@router.callback_query(F.data == "create:cancel")
async def create_cancel(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.clear()
    await callback.message.answer("❌ Создание отменено.")
