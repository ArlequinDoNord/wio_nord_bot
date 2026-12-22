# -*- coding: utf-8 -*-
"""Админ-менеджер Новогоднего ивента «Ледяной куб» (ТЗ — PLAN.md, пакет «Новый год»).

Что здесь:
- переключатель «смотреть как пилот» для хранителя (can_manage_admins): по умолчанию
  хранитель видит праздничные картинки до старта ивента, переключатель выключает это;
- картинка общего вида города и картинки ларька репутации (день/вечер).
Картинки локаций и комнат куба — отдельными разделами (следующий шаг).
"""

import database.db as db
from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton

from keyboards.keyboards import cancel_keyboard
from utils.permissions import has_permission

router = Router()

CITY_KEY = "city"
CITY_LABEL = "🏙 Общий вид города"


class NewYearPhotosAdmin(StatesGroup):
    wait_photo = State()


def _escape(text: str | None) -> str:
    return (text or "").replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


async def _require_locations(cb_or_msg) -> bool:
    uid = cb_or_msg.from_user.id
    return await has_permission(uid, "can_manage_locations")


async def _require_admins(cb_or_msg) -> bool:
    uid = cb_or_msg.from_user.id
    return await has_permission(uid, "can_manage_admins")


def _mark(ok: bool) -> str:
    return "✅" if ok else "▫️"


async def _has_photo(key: str) -> bool:
    if key == CITY_KEY:
        return bool(await db.get_city_newyear_photo())
    return bool(await db.get_newyear_shop_photo(key))


async def _menu_screen(source) -> None:
    uid = source.from_user.id
    as_pilot = await db.get_newyear_as_pilot(uid)
    is_admin = await has_permission(uid, "can_manage_admins")
    rows = []
    lines = ["❄️ <b>Новогодний ивент «Ледяной куб»</b>", ""]
    lines.append("Окно: с 31.12 23:00 МСК по 10.01 включительно (для всех пилотов).")
    lines.append(f"Сейчас идёт: {'да' if db.newyear_event_active() else 'нет'}.")
    lines.append("")
    if is_admin:
        mode = "как пилот (предпросмотр выключен)" if as_pilot else "хранитель (предпросмотр включён)"
        lines.append(f"Ваш вид: {mode}.")
        rows.append([InlineKeyboardButton(
            text="👁 Смотреть как пилот: " + ("да" if as_pilot else "нет"),
            callback_data="newyear:toggle")])
    rows.append([InlineKeyboardButton(
        text=f"{_mark(await _has_photo(CITY_KEY))} {CITY_LABEL}",
        callback_data=f"newyear:set:{CITY_KEY}")])
    for key in NEWYEAR_SHOP_KEYS:
        rows.append([InlineKeyboardButton(
            text=f"{_mark(await _has_photo(key))} {db.NEWYEAR_SHOP_LABELS[key]}",
            callback_data=f"newyear:set:{key}")])
    lines.append("Картинки локаций и комнат куба — в редакторе локаций (следующий шаг).")
    rows.append([InlineKeyboardButton(text="🔙 В админ-панель", callback_data="admin:menu")])
    kb = InlineKeyboardMarkup(inline_keyboard=rows)
    text = "\n".join(lines)
    if getattr(source, "message", None) is not None and hasattr(source, "data"):
        try:
            await source.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
            return
        except Exception:
            pass
        await source.message.answer(text, reply_markup=kb, parse_mode="HTML")
    else:
        await source.answer(text, reply_markup=kb, parse_mode="HTML")


@router.callback_query(F.data == "newyear:menu")
async def newyear_menu_cb(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    if not await _require_locations(cb):
        return
    await state.clear()
    await _menu_screen(cb)


@router.callback_query(F.data == "newyear:toggle")
async def newyear_toggle_cb(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    if not await _require_admins(cb):
        return
    uid = cb.from_user.id
    await db.set_newyear_as_pilot(uid, not await db.get_newyear_as_pilot(uid))
    await _menu_screen(cb)


@router.callback_query(F.data.startswith("newyear:set:"))
async def newyear_pick_cb(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    if not await _require_locations(cb):
        return
    key = cb.data.split(":")[2]
    if key != CITY_KEY and key not in db.NEWYEAR_SHOP_KEYS:
        await cb.message.answer("❌ Неизвестная точка Нового года.")
        return
    await state.update_data(newyear=key)
    await state.set_state(NewYearPhotosAdmin.wait_photo)
    label = CITY_LABEL if key == CITY_KEY else db.NEWYEAR_SHOP_LABELS[key]
    current = await _has_photo(key)
    await cb.message.answer(
        f"🖼 Картинка «{label}»\n"
        f"Сейчас: {'есть' if current else 'нет'}.\n\n"
        "Отправь фото — станет картинкой этой точки для всех пилотов.\n"
        "«-» — убрать картинку.",
        reply_markup=cancel_keyboard())


@router.message(NewYearPhotosAdmin.wait_photo)
async def newyear_photo_save(message: Message, state: FSMContext):
    if not await _require_locations(message):
        await state.clear()
        return
    data = await state.get_data()
    key = data.get("newyear")
    if key != CITY_KEY and key not in db.NEWYEAR_SHOP_KEYS:
        await state.clear()
        await message.answer("❌ Точка Нового года не распознана. Открой заново: "
                             "админ → Новогодний ивент.")
        return
    label = CITY_LABEL if key == CITY_KEY else db.NEWYEAR_SHOP_LABELS[key]
    file_id = message.photo[-1].file_id if message.photo else None
    text_in = (message.text or "").strip()
    if file_id is None and text_in != "-":
        await state.clear()
        await message.answer("❌ Нужно фото (или «-» чтобы убрать). Открой заново: "
                             "админ → Новогодний ивент.")
        return
    if key == CITY_KEY:
        await db.set_city_newyear_photo(file_id)
    else:
        await db.set_newyear_shop_photo(key, file_id)
    await state.clear()
    await message.answer(f"✅ Картинка «{label}» {'сохранена' if file_id else 'удалена'} (глобально).")
    await _menu_screen(message)
