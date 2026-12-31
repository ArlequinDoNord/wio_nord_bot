# -*- coding: utf-8 -*-
"""Новогодняя лотерея (A4, см. PLAN.md): билеты за 35 НМ, номера по порядку.

Кнопка «🎟 Новогодняя лотерея» в городе видна пилотам в окне ивента (хранителю — в предпросмотре).
Деньги за билеты уходят в казну, призы розыгрыша (10.01, run_lottery_draw) выплачиваются из неё.
"""

import logging

import config
import database.db as db
from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from utils.localization import t as _LT

router = Router()
logger = logging.getLogger(__name__)

_SHOW_LAST = 20


async def run_lottery_draw(bot) -> list:
    """Проводит розыгрыш один раз: призы выплачиваются из казны, победителям уходит сообщение.
    Повторный вызов — пусто. Приз, который казна не смогла выплатить, в логе (ключ не теряется)."""
    from utils.notify import notify_user_t
    if await db.lottery_draw_done():
        return []
    winners = await db.lottery_draw()
    for number, uid, prize in winners:
        paid = await db.pay_player_from_treasury(uid, prize, "lottery_prize", f"Лотерея: билет №{number}")
        if not paid:
            logger.error(f"Лотерея: казна не выплатила приз {prize} НМ (билет №{number}, пилот {uid})")
            continue
        try:
            await notify_user_t(bot, uid, "lottery.notify.win", number=number, prize=prize)
        except Exception:
            pass
    return winners


async def lottery_visible_for(user_id: int) -> bool:
    if not db.newyear_event_visible(await db.newyear_preview_for(user_id)):
        return False
    return not await db.user_is_tourist(user_id)


async def _menu_text(user_id: int) -> str:
    user = await db.get_user(user_id)
    balance = int(user["nordmarks"] or 0) if user else 0
    numbers = await db.lottery_user_numbers(user_id)
    if numbers:
        shown = numbers[-_SHOW_LAST:]
        mine = _LT("lottery.numbers.list", count=len(numbers), numbers=", ".join(map(str, shown)))
    else:
        mine = _LT("lottery.numbers.none")
    return "\n\n".join([
        _LT("lottery.menu.head", balance=balance, price=config.LOTTERY_TICKET_PRICE),
        mine,
    ])


def _menu_markup() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=_LT("lottery.btn.buy1", price=config.LOTTERY_TICKET_PRICE),
                              callback_data="lottery:buy:1")],
        [InlineKeyboardButton(text=_LT("lottery.btn.buy5", qty=5,
                                       price=config.LOTTERY_TICKET_PRICE * 5),
                              callback_data="lottery:buy:5")],
        [InlineKeyboardButton(text=_LT("city.back"), callback_data="city:menu")],
    ])


async def _paint(cb: CallbackQuery, text: str, kb: InlineKeyboardMarkup) -> None:
    try:
        await cb.message.edit_text(text, reply_markup=kb)
    except Exception:
        await cb.message.answer(text, reply_markup=kb)


@router.callback_query(F.data == "lottery:menu")
async def lottery_menu_cb(cb: CallbackQuery):
    if not await lottery_visible_for(cb.from_user.id):
        await cb.answer(_LT("lottery.alert.not_active"), show_alert=True)
        return
    await cb.answer()
    await _paint(cb, await _menu_text(cb.from_user.id), _menu_markup())


@router.callback_query(F.data.startswith("lottery:buy:"))
async def lottery_buy_cb(cb: CallbackQuery):
    if not await lottery_visible_for(cb.from_user.id):
        await cb.answer(_LT("lottery.alert.not_active"), show_alert=True)
        return
    try:
        qty = int(cb.data.split(":")[2])
    except (ValueError, IndexError):
        qty = 0
    code, numbers = await db.lottery_buy(cb.from_user.id, qty)
    if code == "no_money":
        await cb.answer(_LT("lottery.alert.no_money"), show_alert=True)
        return
    if code != "ok":
        await cb.answer(_LT("lottery.alert.bad_qty"), show_alert=True)
        return
    await cb.answer(_LT("lottery.alert.bought", numbers=", ".join(map(str, numbers))), show_alert=True)
    await _paint(cb, await _menu_text(cb.from_user.id), _menu_markup())
