"""Снежки (зима): лепка за ОД, бросок по пилоту из последних заходивших в бота.

Попадание: шанс зависит от уворота цели, точности лепящего и снеговиков
(см. db.throw_snowball). Удачный бросок снимает ОД у цели по силе снежка, засчитывает
прогресс достижения «Снежки» и пишется в общий чат. Промах — только лепившему.
Крепость цели принимает попадания без урона; снеговики дают бонусы к броскам и уворту.
Вкладка «Снежная оборона» показывает картинку по состоянию площадки (файлы
assets/img/snow/defense_<состояние>.jpg), бонусы и статистику бросков.
"""
import os
import time

from aiogram import Router, F
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile

from config import SNOW_TARGET_DAYS
from database.db import (snow_season_started, make_snowball, snowball_count, snow_level,
                         snow_ap_drop, snow_targets, throw_snowball, get_user,
                         get_snow_defense, snow_defense_state, snow_lepka_cost,
                         build_snow_fort, build_snowman, snow_stats, snow_is_icy,
                         get_snow_defense_photos, snow_lepka_cost_for,
                         SNOW_FORT_COST, SNOW_FORT_ABSORB, SNOWMAN_COST, SNOWMAN_MAX,
                         SNOWMAN_ATTACK_PCT, SNOWMAN_DODGE_PCT,
                         is_snow_regalia_holder, SNOW_REGALIA_NAME)
from utils.helpers import pick_by_gender
from utils.localization import t
from utils.notify import notify

router = Router()

SNOW_DEFENSE_DIR = "assets/img/snow"


def _name(user) -> str:
    from bot.handlers.profile import _pilot_name
    return _pilot_name(user)


async def announce_regalia(bot, change) -> None:
    """Объявление в общий чат, когда регалия переходит к новому держателю."""
    if not change or not change.get("changed"):
        return
    holder = await get_user(change["holder"])
    if holder:
        await notify(bot, t("snow.regalia_new", regalia=SNOW_REGALIA_NAME, name=_name(holder)))


def _not_season_guard_text():
    return t("snow.not_season")


async def _icy_unlocked(user_id: int) -> bool:
    """Ледяной снежок открыт на 4 уровне «Снежков» (сила 4 ОД)."""
    return snow_is_icy(snow_ap_drop(await snow_level(user_id)))


def _menu_markup(icy: bool = False) -> InlineKeyboardMarkup:
    make_key, throw_key = ("snow.btn_make_icy", "snow.btn_throw_icy") if icy else ("snow.btn_make", "snow.btn_throw")
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(make_key), callback_data="snow:make")],
        [InlineKeyboardButton(text=t(throw_key), callback_data="snow:throw")],
        [InlineKeyboardButton(text=t("snow.btn_def"), callback_data="snow:def")],
        [InlineKeyboardButton(text=t("snow.btn_rating"), callback_data="snow:rating")],
        [InlineKeyboardButton(text=t("city.back"), callback_data="city:menu")],
    ])


def _after_make_markup(icy: bool = False) -> InlineKeyboardMarkup:
    make_key, throw_key = ("snow.btn_make_icy", "snow.btn_throw_icy") if icy else ("snow.btn_make_again", "snow.btn_throw")
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t(make_key), callback_data="snow:make")],
        [InlineKeyboardButton(text=t(throw_key), callback_data="snow:throw")],
        [InlineKeyboardButton(text=t("city.back"), callback_data="snow:menu")],
    ])


@router.callback_query(F.data == "snow:menu")
async def snow_menu(callback: CallbackQuery):
    await callback.answer()
    if not snow_season_started():
        await callback.message.answer(_not_season_guard_text())
        return
    uid = callback.from_user.id
    count = await snowball_count(uid)
    power = snow_ap_drop(await snow_level(uid))
    text = t("snow.menu", count=count, power=power, ap=await snow_lepka_cost_for(uid))
    if await is_snow_regalia_holder(uid):
        text += "\n\n" + t("snow.regalia_you", regalia=SNOW_REGALIA_NAME)
    await callback.message.answer(text, reply_markup=_menu_markup(await _icy_unlocked(uid)))


@router.callback_query(F.data == "snow:make")
async def snow_make(callback: CallbackQuery):
    await callback.answer()
    if not snow_season_started():
        await callback.message.answer(_not_season_guard_text())
        return
    ok, res = await make_snowball(callback.from_user.id)
    if not ok:
        await callback.message.answer(t(f"snow.{res}"))
        return
    key = "snow.made_icy" if snow_is_icy(res) else "snow.made"
    await callback.message.answer(t(key, power=res),
                                  reply_markup=_after_make_markup(await _icy_unlocked(callback.from_user.id)))


@router.callback_query(F.data == "snow:throw")
async def snow_throw_list(callback: CallbackQuery):
    await callback.answer()
    if not snow_season_started():
        await callback.message.answer(_not_season_guard_text())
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
        await callback.message.answer(_not_season_guard_text())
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
    await announce_regalia(callback.bot, result.get("regalia"))

    target_name = _name(target)
    if not result["hit"]:
        await callback.message.answer(
            t("snow.miss_self", target=target_name, chance=result["chance"]))
        await _throw_followup(callback.message, uid, target_id, target_name)
        return

    thrower = await get_user(uid)
    gender = thrower['gender'] if thrower and 'gender' in thrower.keys() else None
    verb_key = pick_by_gender(gender, "snow.verb_hit_m", "snow.verb_hit_f")
    thrower_name = _name(thrower) if thrower else "—"
    if result["absorbed"]:
        if result["chat_fort"]:
            await notify(callback.bot, t("snow.chat_fort", thrower=thrower_name,
                                         verb=t(verb_key), target=target_name))
        await callback.message.answer(t("snow.hit_fort_self", target=target_name))
        if result["fort_destroyed"]:
            await callback.message.answer(t("snow.fort_destroyed_self", target=target_name))
    else:
        target_now = await get_user(target_id)
        left_ap = int((target_now['ap'] or 0) if target_now else 0)
        chat_key = "snow.chat_hit_icy" if snow_is_icy(result["power"]) else "snow.chat_hit"
        if result["chat_hit"]:
            await notify(callback.bot, t(chat_key, thrower=thrower_name,
                                         verb=t(verb_key), target=target_name, ap=result["ap_taken"]))
        await callback.message.answer(t("snow.hit_self", target=target_name,
                                        ap=result["ap_taken"], left=left_ap))
    if result["new_level"]:
        await callback.message.answer(t("snow.level_up", name=result["new_level"]))
    await _throw_followup(callback.message, uid, target_id, target_name)


async def _throw_followup(message, uid: int, target_id: int, target_name: str):
    """После броска: сколько снежков осталось и что делать дальше."""
    left = await snowball_count(uid)
    rows = []
    if left > 0:
        rows.append([InlineKeyboardButton(text=t("snow.btn_again", target=target_name),
                                          callback_data=f"snow:pick:{target_id}")])
        rows.append([InlineKeyboardButton(text=t("snow.btn_other_target"), callback_data="snow:throw")])
    rows.append([InlineKeyboardButton(text=t("city.back"), callback_data="snow:menu")])
    await message.answer(t("snow.left", count=left),
                         reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))


def _defense_photo_path(state: str):
    path = os.path.join(SNOW_DEFENSE_DIR, f"defense_{state}.jpg")
    return path if os.path.isfile(path) else None


async def _defense_text(uid: int) -> str:
    defense = await get_snow_defense(uid)
    stats = await snow_stats(uid)
    count = await snowball_count(uid)
    state_title = t(f"snow.state.{snow_defense_state(defense)}")
    return t("snow.def_text",
             state=state_title,
             snowmen=defense["snowmen"], snowmen_max=SNOWMAN_MAX,
             fort="✅" if defense["fort"] else "—",
             absorb=defense["fort_absorb"],
             absorb_max=defense["fort_absorb"] if defense["fort"] else SNOW_FORT_ABSORB,
             atk=SNOWMAN_ATTACK_PCT * defense["snowmen"],
             dodge=SNOWMAN_DODGE_PCT * defense["snowmen"],
             ap=await snow_lepka_cost_for(uid),
             count=count,
             hits=stats["hits"], misses=stats["misses"])


def _defense_markup(defense: dict) -> InlineKeyboardMarkup:
    rows = []
    if not defense["fort"]:
        rows.append([InlineKeyboardButton(text=t("snow.btn_fort", cost=SNOW_FORT_COST),
                                          callback_data="snow:fort_build")])
    if defense["snowmen"] < SNOWMAN_MAX:
        rows.append([InlineKeyboardButton(text=t("snow.btn_snowman", cost=SNOWMAN_COST),
                                          callback_data="snow:snowman_build")])
    rows.append([InlineKeyboardButton(text=t("city.back"), callback_data="snow:menu")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def _show_defense(message, uid: int):
    defense = await get_snow_defense(uid)
    text = await _defense_text(uid)
    markup = _defense_markup(defense)
    state = snow_defense_state(defense)
    file_id = (await get_snow_defense_photos()).get(state)
    if file_id:
        await message.answer_photo(file_id, caption=text, reply_markup=markup)
        return
    path = _defense_photo_path(state)
    if path:
        await message.answer_photo(FSInputFile(path), caption=text, reply_markup=markup)
    else:
        await message.answer(text, reply_markup=markup)


@router.callback_query(F.data == "snow:def")
async def snow_defense_view(callback: CallbackQuery):
    await callback.answer()
    if not snow_season_started():
        await callback.message.answer(_not_season_guard_text())
        return
    await _show_defense(callback.message, callback.from_user.id)


async def _rating_screen(uid: int, page: int):
    """Рейтинг снежных баталий: страница участников, место и очки пилота, правила начисления."""
    import math
    from database.db import (snow_rating_count, snow_rating_page, snow_rating_place,
                             SNOW_RATING_HIT, SNOW_RATING_AP, SNOW_RATING_FORT, SNOW_RATING_PAGE)
    total = await snow_rating_count()
    pages = max(1, math.ceil(total / SNOW_RATING_PAGE))
    page = min(max(0, page), pages - 1)
    rows = await snow_rating_page(page)
    place, points = await snow_rating_place(uid)
    lines = [t("snow.rating.title"), ""]
    if not rows:
        lines.append(t("snow.rating.empty"))
    for i, u in enumerate(rows, start=page * SNOW_RATING_PAGE + 1):
        line = t("snow.rating.line", place=i, name=_name(u), points=u["points"])
        lines.append(line + " ❄️" if i == 1 else line)
    lines.append("")
    lines.append(t("snow.rating.you", place=place, points=points) if place else t("snow.rating.you_none"))
    if pages > 1:
        lines.append(t("snow.rating.page", page=page + 1, pages=pages))
    lines.append(t("snow.rating.rules", hit=SNOW_RATING_HIT, ap=SNOW_RATING_AP, fort=SNOW_RATING_FORT))
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="◀️", callback_data=f"snow:rating:{page - 1}"))
    if page < pages - 1:
        nav.append(InlineKeyboardButton(text="▶️", callback_data=f"snow:rating:{page + 1}"))
    rows_kb = []
    if nav:
        rows_kb.append(nav)
    rows_kb.append([InlineKeyboardButton(text=t("snow.rating.btn_refresh"),
                                         callback_data=f"snow:rating:{page}")])
    rows_kb.append([InlineKeyboardButton(text=t("city.back"), callback_data="snow:menu")])
    return "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=rows_kb)


@router.callback_query(F.data.regexp(r"^snow:rating(:\d+)?$"))
async def snow_rating_view(callback: CallbackQuery):
    await callback.answer()
    parts = callback.data.split(":")
    page = int(parts[2]) if len(parts) == 3 else 0
    text, kb = await _rating_screen(callback.from_user.id, page)
    await callback.message.answer(text, reply_markup=kb)


@router.callback_query(F.data == "snow:fort_build")
async def snow_fort_build(callback: CallbackQuery):
    uid = callback.from_user.id
    ok, code = await build_snow_fort(uid)
    absorb = (await get_snow_defense(uid))["fort_absorb"] if ok else 0
    text = t("snow.fort_done", absorb=absorb) if ok else t(f"snow.{code}")
    await callback.answer(text, show_alert=not ok)
    if ok:
        await _show_defense(callback.message, uid)


@router.callback_query(F.data == "snow:snowman_build")
async def snow_snowman_build(callback: CallbackQuery):
    uid = callback.from_user.id
    ok, code = await build_snowman(uid)
    await callback.answer(t(f"snow.{'snowman_done' if ok else code}"), show_alert=not ok)
    if ok:
        await _show_defense(callback.message, uid)
