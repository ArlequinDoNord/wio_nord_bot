# -*- coding: utf-8 -*-
"""Ледяной куб — вход и лавка рыцарей «Походный оплот РП» (этап 1, см. PLAN.md).

Кнопка «❄️ Ледяной куб» в городе видна только в окне Новогоднего ивента (для хранителя —
в предпросмотре). Лавка открывается после первой гибели в кубе (db.cube_faction_open).
Покупка за нордмарки, деньги уходят в казну: бальзам и ключ на вход (config.KNIGHTS_*).
"""

import config
import database.db as db
from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from utils.localization import t as _LT

router = Router()


def cube_visible_for(preview: bool) -> bool:
    return db.newyear_event_visible(preview)


async def _paint(cb: CallbackQuery, text: str, kb: InlineKeyboardMarkup) -> None:
    try:
        await cb.message.edit_text(text, reply_markup=kb)
    except Exception:
        await cb.message.answer(text, reply_markup=kb)


def _shop_items() -> tuple:
    return (
        (config.KNIGHTS_BALSAM_NAME, config.KNIGHTS_BALSAM_PRICE),
        (config.KNIGHTS_KEY_NAME, config.KNIGHTS_KEY_PRICE),
        (config.KNIGHTS_PROGRAMMATOR_NAME, config.CUBE_PROGRAMMATOR_PRICE),
    )


def _level_rank(level: str) -> int:
    return [key for _, key in db.REPUTATION_LEVELS].index(level)


async def knights_level(user_id: int) -> str:
    """Уровень репутации рыцарей пилота (очки растут за победы в кубе, не за покупки)."""
    return db.reputation_level(await db.get_reputation(user_id, config.CUBE_FACTION_KEY))


async def buy_knights_item(user_id: int, name: str) -> str:
    """Покупка товара лавки. Возвращает код: ok, closed, tourist, not_active, bad_item,
    no_item, no_money, locked (уровень репутации ниже нужного)."""
    if not db.newyear_event_visible(await db.newyear_preview_for(user_id)):
        return "not_active"
    if await db.user_is_tourist(user_id):
        return "tourist"
    if not await db.cube_faction_open(user_id):
        return "closed"
    price = dict(_shop_items()).get(name)
    if price is None:
        return "bad_item"
    level = await knights_level(user_id)
    needed = config.KNIGHTS_SHOP_LEVELS.get(name, "neutral")
    if _level_rank(level) < _level_rank(needed):
        return "locked"
    item = await db.get_item_by_name(name)
    if not item:
        return "no_item"
    user = await db.get_user(user_id)
    if not user or int(user["nordmarks"] or 0) < price:
        return "no_money"
    await db.transfer_to_treasury(user_id, price, f"Лавка рыцарей: {name}")
    await db.add_inventory_item(user_id, item["id"], 1)
    await db.log_activity(user_id, "cube", f"Лавка рыцарей: куплено «{name}» за {price} НМ")
    return "ok"


async def _entry_markup(user_id: int) -> InlineKeyboardMarkup:
    rows = []
    if await db.cube_faction_open(user_id):
        rows.append([InlineKeyboardButton(text=_LT("cube.btn.shop"), callback_data="cube:shop")])
    rows.append([InlineKeyboardButton(text=_LT("city.back"), callback_data="city:menu")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


@router.callback_query(F.data == "cube:enter")
async def cube_enter_cb(cb: CallbackQuery):
    preview = await db.newyear_preview_for(cb.from_user.id)
    if not cube_visible_for(preview):
        await cb.answer(_LT("cube.alert.not_active"), show_alert=True)
        return
    if await db.user_is_tourist(cb.from_user.id):
        await cb.answer(_LT("cube.alert.tourist"), show_alert=True)
        return
    await cb.answer()
    text = _LT("cube.entry.text")
    if await db.cube_take_entry_intro(cb.from_user.id):
        text = _LT("cube.knights.intro") + "\n\n" + text
    if not await db.cube_faction_open(cb.from_user.id):
        text += "\n\n" + _LT("cube.entry.shop_closed")
    await _paint(cb, text, await _entry_markup(cb.from_user.id))


@router.callback_query(F.data == "cube:shop")
async def cube_shop_cb(cb: CallbackQuery):
    if not cube_visible_for(await db.newyear_preview_for(cb.from_user.id)):
        await cb.answer(_LT("cube.alert.not_active"), show_alert=True)
        return
    if await db.user_is_tourist(cb.from_user.id):
        await cb.answer(_LT("cube.alert.tourist"), show_alert=True)
        return
    if not await db.cube_faction_open(cb.from_user.id):
        await cb.answer(_LT("cube.alert.closed"), show_alert=True)
        return
    await cb.answer()
    await _render_shop(cb)


async def _render_shop(cb: CallbackQuery) -> None:
    user = await db.get_user(cb.from_user.id)
    balance = int(user["nordmarks"] or 0) if user else 0
    level = await knights_level(cb.from_user.id)
    level_name = _LT("rep.level." + level)
    lines = [_LT("cube.shop.head", balance=balance), _LT("cube.shop.intro"),
             _LT("cube.shop.rep", level=level_name), ""]
    rows = []
    for idx, (name, price) in enumerate(_shop_items()):
        item = await db.get_item_by_name(name)
        desc = (item["description"] or "") if item else ""
        needed = config.KNIGHTS_SHOP_LEVELS.get(name, "neutral")
        if _level_rank(level) < _level_rank(needed):
            lines.append(f"🔒 {name}\n" + _LT("cube.shop.locked", level=_LT("rep.level." + needed)))
            rows.append([InlineKeyboardButton(
                text=_LT("cube.btn.locked", name=name), callback_data=f"cube:buy:{idx}")])
            continue
        lines.append(f"{name} — {price} НМ\n{desc}")
        rows.append([InlineKeyboardButton(
            text=_LT("cube.btn.buy", name=name, price=price),
            callback_data=f"cube:buy:{idx}")])
    if await db.newyear_forge_has_access(cb.from_user.id):
        rows.append([InlineKeyboardButton(text=_LT("cube.btn.forge"), callback_data="cube:forge")])
    elif await _has_forge_paper(cb.from_user.id):
        rows.append([InlineKeyboardButton(text=_LT("cube.btn.paper"), callback_data="cube:paper")])
    rows.append([InlineKeyboardButton(text=_LT("cube.btn.back_entry"), callback_data="cube:enter")])
    await _paint(cb, "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=rows))


async def _has_forge_paper(user_id: int) -> bool:
    item = await db.get_item_by_name(config.NEWYEAR_FORGE_PAPER_NAME)
    inv = await db.get_inventory_item(user_id, item["id"]) if item else None
    return bool(inv and int(inv["quantity"] or 0) > 0)


async def _forge_allowed(cb: CallbackQuery) -> bool:
    uid = cb.from_user.id
    if not cube_visible_for(await db.newyear_preview_for(uid)):
        await cb.answer(_LT("cube.alert.not_active"), show_alert=True)
        return False
    if await db.user_is_tourist(uid):
        await cb.answer(_LT("cube.alert.tourist"), show_alert=True)
        return False
    if not await db.newyear_forge_has_access(uid):
        await cb.answer(_LT("cube.alert.forge_no_access"), show_alert=True)
        return False
    return True


@router.callback_query(F.data == "cube:paper")
async def cube_paper_cb(cb: CallbackQuery):
    if not cube_visible_for(await db.newyear_preview_for(cb.from_user.id)):
        await cb.answer(_LT("cube.alert.not_active"), show_alert=True)
        return
    code = await db.newyear_forge_use_paper(cb.from_user.id)
    alerts = {
        "ok": _LT("cube.alert.paper_used"),
        "already": _LT("cube.alert.paper_already"),
        "no_paper": _LT("cube.alert.paper_none"),
    }
    await cb.answer(alerts.get(code, alerts["no_paper"]), show_alert=code != "ok")
    await _render_shop(cb)


async def _render_forge(cb: CallbackQuery) -> None:
    deposits = await db.newyear_forge_deposits(cb.from_user.id)
    lines = [_LT("cube.forge.head"), _LT("cube.forge.intro"), ""]
    rows = []
    for idx, (name, need) in enumerate(config.NEWYEAR_FORGE_NEEDS):
        have = deposits.get(name, 0)
        lines.append(_LT("cube.forge.need_line", name=name, have=have, need=need))
        if have < need:
            rows.append([InlineKeyboardButton(
                text=_LT("cube.btn.forge_deposit", name=name, have=have, need=need),
                callback_data=f"cube:fdep:{idx}")])
    rows.append([InlineKeyboardButton(text=_LT("cube.btn.forge_create"), callback_data="cube:fcreate")])
    rows.append([InlineKeyboardButton(text=_LT("cube.btn.back_shop"), callback_data="cube:shop")])
    await _paint(cb, "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=rows))


@router.callback_query(F.data == "cube:forge")
async def cube_forge_cb(cb: CallbackQuery):
    if not await _forge_allowed(cb):
        return
    await cb.answer()
    await _render_forge(cb)


@router.callback_query(F.data.startswith("cube:fdep:"))
async def cube_forge_deposit_cb(cb: CallbackQuery):
    if not await _forge_allowed(cb):
        return
    try:
        name = config.NEWYEAR_FORGE_NEEDS[int(cb.data.split(":")[2])][0]
    except (ValueError, IndexError):
        await cb.answer(_LT("cube.alert.bad_item"), show_alert=True)
        return
    code = await db.newyear_forge_deposit(cb.from_user.id, name)
    alerts = {
        "ok": _LT("cube.alert.deposit_ok", name=name),
        "full": _LT("cube.alert.deposit_full"),
        "none": _LT("cube.alert.deposit_none"),
        "bad": _LT("cube.alert.bad_item"),
    }
    await cb.answer(alerts.get(code, alerts["bad"]), show_alert=code != "ok")
    await _render_forge(cb)


@router.callback_query(F.data == "cube:fcreate")
async def cube_forge_create_cb(cb: CallbackQuery):
    if not await _forge_allowed(cb):
        return
    code = await db.newyear_forge_create(cb.from_user.id)
    alerts = {
        "ok": _LT("cube.alert.forged"),
        "not_ready": _LT("cube.alert.not_ready"),
        "no_sets": _LT("cube.alert.no_sets"),
        "no_access": _LT("cube.alert.forge_no_access"),
    }
    await cb.answer(alerts.get(code, alerts["not_ready"]), show_alert=code != "ok")
    await _render_forge(cb)


@router.callback_query(F.data.startswith("cube:buy:"))
async def cube_buy_cb(cb: CallbackQuery):
    try:
        idx = int(cb.data.split(":")[2])
        name = _shop_items()[idx][0]
    except (ValueError, IndexError):
        await cb.answer(_LT("cube.alert.bad_item"), show_alert=True)
        return
    code = await buy_knights_item(cb.from_user.id, name)
    alerts = {
        "ok": _LT("cube.alert.bought", name=name),
        "not_active": _LT("cube.alert.not_active"),
        "tourist": _LT("cube.alert.tourist"),
        "closed": _LT("cube.alert.closed"),
        "bad_item": _LT("cube.alert.bad_item"),
        "no_item": _LT("cube.alert.no_item"),
        "no_money": _LT("cube.alert.no_money"),
        "locked": _LT("cube.alert.locked"),
    }
    await cb.answer(alerts.get(code, alerts["bad_item"]), show_alert=code != "ok")
    if code == "ok":
        await _render_shop(cb)
