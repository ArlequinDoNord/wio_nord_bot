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
    )


def _level_rank(level: str) -> int:
    return [key for _, key in db.REPUTATION_LEVELS].index(level)


async def knights_standing(user_id: int) -> tuple[str, int]:
    """Уровень репутации рыцарей пилота и скидка лавки по этому уровню (%)."""
    level = db.reputation_level(await db.get_reputation(user_id, config.CUBE_FACTION_KEY))
    return level, int(config.KNIGHTS_DISCOUNT_PCT.get(level, 0))


def _item_price(base: int, discount: int) -> int:
    return base * (100 - discount) // 100


async def buy_knights_item(user_id: int, name: str) -> str:
    """Покупка товара лавки. Возвращает код: ok, closed, tourist, not_active, bad_item,
    no_item, no_money, locked (уровень репутации ниже нужного)."""
    if not db.newyear_event_visible(await db.newyear_preview_for(user_id)):
        return "not_active"
    if await db.user_is_tourist(user_id):
        return "tourist"
    if not await db.cube_faction_open(user_id):
        return "closed"
    base = dict(_shop_items()).get(name)
    if base is None:
        return "bad_item"
    level, discount = await knights_standing(user_id)
    needed = config.KNIGHTS_SHOP_LEVELS.get(name, "neutral")
    if _level_rank(level) < _level_rank(needed):
        return "locked"
    price = _item_price(base, discount)
    item = await db.get_item_by_name(name)
    if not item:
        return "no_item"
    user = await db.get_user(user_id)
    if not user or int(user["nordmarks"] or 0) < price:
        return "no_money"
    await db.transfer_to_treasury(user_id, price, f"Лавка рыцарей: {name}")
    await db.add_inventory_item(user_id, item["id"], 1)
    await db.add_reputation(user_id, config.CUBE_FACTION_KEY, price * config.KNIGHTS_REP_PER_NM)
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
    level, discount = await knights_standing(cb.from_user.id)
    level_name = _LT("rep.level." + level)
    lines = [_LT("cube.shop.head", balance=balance), _LT("cube.shop.intro"),
             _LT("cube.shop.rep", level=level_name), ""]
    rows = []
    for idx, (name, base) in enumerate(_shop_items()):
        item = await db.get_item_by_name(name)
        desc = (item["description"] or "") if item else ""
        needed = config.KNIGHTS_SHOP_LEVELS.get(name, "neutral")
        if _level_rank(level) < _level_rank(needed):
            lines.append(f"🔒 {name}\n" + _LT("cube.shop.locked", level=_LT("rep.level." + needed)))
            rows.append([InlineKeyboardButton(
                text=_LT("cube.btn.locked", name=name), callback_data=f"cube:buy:{idx}")])
            continue
        price = _item_price(base, discount)
        if discount:
            lines.append(f"{name} — {price} НМ (скидка {discount}%)\n{desc}")
        else:
            lines.append(f"{name} — {price} НМ\n{desc}")
        rows.append([InlineKeyboardButton(
            text=_LT("cube.btn.buy", name=name, price=price),
            callback_data=f"cube:buy:{idx}")])
    rows.append([InlineKeyboardButton(text=_LT("cube.btn.back_entry"), callback_data="cube:enter")])
    await _paint(cb, "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=rows))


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
