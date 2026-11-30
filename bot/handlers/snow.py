"""Снежки (зима): лепка за ОД, бросок по пилоту из последних заходивших в бота.

Попадание: шанс зависит от уворота цели и точности лепящего (см. db.throw_snowball).
Удачный бросок снимает ОД у цели по силе снежка, засчитывает прогресс достижения
«Снежки» и пишется в общий чат. Промах — только лепившему.
"""
import time

from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton

from config import SNOW_LEPKA_AP, SNOW_TARGET_DAYS
from database.db import (snow_season_started, make_snowball, snowball_count, snow_level,
                         snow_ap_drop, snow_targets, throw_snowball, get_user)
from utils.helpers import pick_by_gender
from utils.localization import t
from utils.notify import notify

router = Router()


def _name(user) -> str:
    from bot.handlers.profile import _pilot_name
    return _pilot_name(user)


@router.callback_query(F.data == "snow:menu")
async def snow_menu(callback: CallbackQuery):
    await callback.answer()
    if not snow_season_started():
        await callback.message.answer(t("snow.not_season"))
        return
    uid = callback.from_user.id
    count = await snowball_count(uid)
    power = snow_ap_drop(await snow_level(uid))
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t("snow.btn_make"), callback_data="snow:make")],
        [InlineKeyboardButton(text=t("snow.btn_throw"), callback_data="snow:throw")],
        [InlineKeyboardButton(text=t("city.back"), callback_data="city:menu")],
    ])
    await callback.message.answer(
        t("snow.menu", count=count, power=power, ap=SNOW_LEPKA_AP), reply_markup=markup)


@router.callback_query(F.data == "snow:make")
async def snow_make(callback: CallbackQuery):
    await callback.answer()
    if not snow_season_started():
        await callback.message.answer(t("snow.not_season"))
        return
    ok, res = await make_snowball(callback.from_user.id)
    if not ok:
        await callback.message.answer(t(f"snow.{res}"))
        return
    await callback.message.answer(t("snow.made", power=res))


@router.callback_query(F.data == "snow:throw")
async def snow_throw_list(callback: CallbackQuery):
    await callback.answer()
    if not snow_season_started():
        await callback.message.answer(t("snow.not_season"))
        return
    uid = callback.from_user.id
    if await snowball_count(uid) <= 0:
        await callback.message.answer(t("snow.no_snowballs"))
        return
    targets = await snow_targets(uid)
    if not targets:
        await callback.message.answer(t("snow.no_targets", days=SNOW_TARGET_DAYS))
        return
    rows = [[InlineKeyboardButton(text=f"🎯 {_name(u)}", callback_data=f"snow:pick:{u['user_id']}")]
            for u in targets]
    rows.append([InlineKeyboardButton(text=t("city.back"), callback_data="snow:menu")])
    await callback.message.answer(
        t("snow.pick_title", days=SNOW_TARGET_DAYS),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))


@router.callback_query(F.data.startswith("snow:pick:"))
async def snow_pick(callback: CallbackQuery):
    await callback.answer()
    if not snow_season_started():
        await callback.message.answer(t("snow.not_season"))
        return
    uid = callback.from_user.id
    target_id = int(callback.data.split(":")[2])
    target = await get_user(target_id)
    cutoff = time.time() - SNOW_TARGET_DAYS * 86400
    if not target or target_id == uid or (target['last_active'] or 0) < cutoff:
        await callback.message.answer(t("snow.target_gone"))
        return

    result = await throw_snowball(uid, target_id)
    if result is None:
        await callback.message.answer(t("snow.no_snowballs"))
        return

    target_name = _name(target)
    if not result["hit"]:
        await callback.message.answer(
            t("snow.miss_self", target=target_name, chance=result["chance"]))
        return

    thrower = await get_user(uid)
    gender = thrower['gender'] if thrower and 'gender' in thrower.keys() else None
    verb_key = pick_by_gender(gender, "snow.verb_hit_m", "snow.verb_hit_f")
    await notify(callback.bot, t("snow.chat_hit", thrower=_name(thrower) if thrower else "—",
                                 verb=t(verb_key), target=target_name, ap=result["ap_taken"]))
    await callback.message.answer(t("snow.hit_self", target=target_name, ap=result["ap_taken"]))
    if result["new_level"]:
        await callback.message.answer(t("snow.level_up", name=result["new_level"]))
