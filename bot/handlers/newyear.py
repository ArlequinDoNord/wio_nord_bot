# -*- coding: utf-8 -*-
"""Подарок новогоднего ивента «🎁 Забрать подарок» (A1, см. PLAN.md).

Кнопка на главной площади города: видна пилотам в окне ивента (хранителю — в предпросмотре),
пока подарок не получен. Выдаётся один раз на пилота (таблица newyear_gifts, config.NEWYEAR_GIFT_ITEMS).
После получения кнопка убирается из сообщения города.
"""

import database.db as db
from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup

from utils.localization import t as _LT

router = Router()

GIFT_CALLBACK = "newyear:gift"


async def gift_visible_for(user_id: int) -> bool:
    """Кнопка подарка в городе: окно ивента, пилот, подарок ещё не получен."""
    if not db.newyear_event_visible(await db.newyear_preview_for(user_id)):
        return False
    if await db.user_is_tourist(user_id):
        return False
    return not await db.newyear_gift_claimed(user_id)


def _without_gift_button(markup: InlineKeyboardMarkup | None) -> InlineKeyboardMarkup | None:
    if markup is None:
        return None
    rows = [row for row in markup.inline_keyboard
            if not any(btn.callback_data == GIFT_CALLBACK for btn in row)]
    return InlineKeyboardMarkup(inline_keyboard=rows)


@router.callback_query(F.data == GIFT_CALLBACK)
async def newyear_gift_cb(cb: CallbackQuery):
    uid = cb.from_user.id
    if not db.newyear_event_visible(await db.newyear_preview_for(uid)):
        await cb.answer(_LT("newyear.gift.not_active"), show_alert=True)
        return
    if await db.user_is_tourist(uid):
        await cb.answer(_LT("newyear.gift.tourist"), show_alert=True)
        return
    given = await db.claim_newyear_gift(uid)
    if given is None:
        await cb.answer(_LT("newyear.gift.claimed"), show_alert=True)
        try:
            await cb.message.edit_reply_markup(reply_markup=_without_gift_button(cb.message.reply_markup))
        except Exception:
            pass
        return
    await cb.answer()
    items = "\n".join(f"• {name} ×{qty}" for name, qty in given)
    await cb.message.answer(_LT("newyear.gift.done", items=items))
    try:
        await cb.message.edit_reply_markup(reply_markup=_without_gift_button(cb.message.reply_markup))
    except Exception:
        pass
