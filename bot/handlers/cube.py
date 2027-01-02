# -*- coding: utf-8 -*-
"""Ледяной куб — вход и лавка рыцарей «Походный оплот РП» (этап 1, см. PLAN.md).

Кнопка «❄️ Ледяной куб» в городе видна только в окне Новогоднего ивента (для хранителя —
в предпросмотре). Лавка открывается после первой гибели в кубе (db.cube_faction_open).
Покупка за нордмарки, деньги уходят в казну: бальзам и ключ на вход (config.KNIGHTS_*).
"""

import json
import os
import random

import config
import database.db as db
from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import (CallbackQuery, FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton,
                           InputMediaPhoto, Message)

import utils.cube_run as cr
import utils.onhit as onhit
from utils import battle_potions as bp
from utils.combat_model import pilot_combat_stats, roll_enemy_damage, roll_pilot_damage
from utils.helpers import resolve_image
from utils.localization import t as _LT

router = Router()

CAPTION_LIMIT = 1024


def cube_visible_for(preview: bool) -> bool:
    return db.newyear_event_visible(preview)


async def _paint(cb: CallbackQuery, text: str, kb: InlineKeyboardMarkup,
                 photo_id: str = None, media_path: str = None) -> None:
    """Окно куба: текст или фото с подписью. Правит сообщение на месте, если тип совпадает
    (текст↔текст, фото↔фото); иначе шлёт новое сообщение и убирает старое."""
    msg = cb.message
    has_photo = bool(getattr(msg, "photo", None))
    want_photo = bool(photo_id or media_path)
    media = photo_id or (FSInputFile(media_path) if media_path else None)
    caption = text if len(text) <= CAPTION_LIMIT else text[:CAPTION_LIMIT - 1] + "…"
    try:
        if want_photo and has_photo:
            await msg.edit_media(InputMediaPhoto(media=media, caption=caption), reply_markup=kb)
            return
        if not want_photo and not has_photo:
            await msg.edit_text(text, reply_markup=kb)
            return
    except Exception:
        pass
    if want_photo:
        try:
            await msg.answer_photo(media, caption=caption, reply_markup=kb)
        except Exception:
            await msg.answer(text, reply_markup=kb)
    else:
        await msg.answer(text, reply_markup=kb)
    try:
        await msg.delete()
    except Exception:
        pass


async def _paint_scene(cb: CallbackQuery, kind: str, text: str, kb: InlineKeyboardMarkup) -> None:
    """Экран входа или лавки с картинкой, если админ её задал (иначе — обычный текст)."""
    photo = await db.cube_photo_now(kind, await db.newyear_preview_for(cb.from_user.id))
    if not photo or len(text) > 1024:
        await _paint(cb, text, kb)
        return
    if cb.message.photo:
        try:
            await cb.message.edit_media(InputMediaPhoto(media=photo, caption=text), reply_markup=kb)
            return
        except Exception:
            pass
    await cb.message.answer_photo(photo, caption=text, reply_markup=kb)


def _shop_items() -> tuple:
    return (
        (config.KNIGHTS_BALSAM_NAME, config.KNIGHTS_BALSAM_PRICE),
        (config.KNIGHTS_KEY_NAME, config.KNIGHTS_KEY_PRICE),
        (config.KNIGHTS_PROGRAMMATOR_NAME, config.CUBE_PROGRAMMATOR_PRICE),
        (config.OMS_FLASK_NAME, config.OMS_FLASK_PRICE),
    ) + tuple(config.PRECEPTOR_SHOP_PRICES)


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
    if await db.get_cube_run(user_id):
        rows.append([InlineKeyboardButton(text=_LT("cube.btn.enter_run"), callback_data="cube:room")])
    else:
        rows.append([InlineKeyboardButton(text=_LT("cube.btn.enter_run"), callback_data="cube:run")])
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
    await _paint_scene(cb, "cube_entry", text, await _entry_markup(cb.from_user.id))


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
    await _paint_scene(cb, "cube_shop", "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=rows))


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


CUBE_ENEMY_TYPES = ("basic", "strong", "sub_boss", "boss", "bars")
CUBE_NORMAL_TYPES = ("basic", "strong", "trap", "empty")
CUBE_DONE = "done"
CUBE_GLADE = "glade"
CUBE_MASTER = "master"
CUBE_MINE = "mine"


async def _cube_guard(cb: CallbackQuery) -> bool:
    uid = cb.from_user.id
    if not cube_visible_for(await db.newyear_preview_for(uid)):
        await cb.answer(_LT("cube.alert.not_active"), show_alert=True)
        return False
    if await db.user_is_tourist(uid):
        await cb.answer(_LT("cube.alert.tourist"), show_alert=True)
        return False
    return True


async def _cube_stats(uid: int, run: dict) -> dict:
    stats = await pilot_combat_stats(uid)
    stats["armor"] = int(stats.get("armor") or 0) + int(run["armor_bonus"])
    stats["hp_max"] = int(stats["hp_max"]) + int(run["hp_max_delta"])
    if int(run.get("forge_left") or 0) > 0:
        stats["weapon_damage"] = int(stats.get("weapon_damage") or 0) + int(run["forge_dmg"])
    return stats


async def _cube_enemy(key: str, uid: int) -> dict | None:
    row = await db.get_source_enemy_by_key("newyear", key, "cube")
    if not row:
        return None
    enemy = dict(row)
    mult = 1 + int(await db.get_cube_power(uid)) * config.CUBE_POWER_STEP_PCT / 100.0
    if mult > 1:
        enemy["hp"] = round(int(enemy["hp"]) * mult)
        enemy["dmg_min"] = round(int(enemy["dmg_min"]) * mult)
        enemy["dmg_max"] = round(int(enemy["dmg_max"]) * mult)
    return enemy


async def _cube_show_entry(cb: CallbackQuery, text: str = None) -> None:
    body = _LT("cube.entry.text") if text is None else text
    await _paint(cb, body, await _entry_markup(cb.from_user.id))


async def _cube_lose(cb: CallbackQuery, uid: int) -> None:
    await db.end_cube_run(uid)
    first = await db.cube_on_death(uid)
    text = _LT("cube.run.lost")
    if first:
        text += "\n\n" + _LT("cube.knights.intro")
    await _cube_show_entry(cb, text)


async def _cube_room_view(cb: CallbackQuery, uid: int, run: dict, notes: list = None) -> None:
    notes = list(notes or [])
    codes = json.loads(run["codes"])
    types = json.loads(run["types"])
    pos = int(run["pos"])
    room_type = types[pos]
    if run["enemy_key"] is None:
        if room_type in CUBE_ENEMY_TYPES:
            key = cr.enemy_key_for(room_type)
            enemy = await _cube_enemy(key, uid)
            ehp = int(enemy["hp"]) if enemy else 1
            await db.update_cube_run(uid, enemy_key=key, enemy_hp=ehp, frost_left=0, enemy_round=0)
            run["enemy_key"], run["enemy_hp"] = key, ehp
            run["frost_left"], run["enemy_round"] = 0, 0
            notes.append(_LT("cube.run.enemy_appears", enemy=enemy["name"] if enemy else key, ehp=ehp))
        elif room_type == "trap":
            hp = max(0, int(run["hp"]) - config.CUBE_TRAP_DMG)
            await db.update_cube_run(uid, hp=hp, enemy_key=CUBE_DONE)
            run["hp"], run["enemy_key"] = hp, CUBE_DONE
            notes.append(_LT("cube.run.trap", dmg=config.CUBE_TRAP_DMG))
        elif room_type == "glade":
            await db.update_cube_run(uid, enemy_key=CUBE_GLADE)
            run["enemy_key"] = CUBE_GLADE
        elif room_type in ("forge", "tree", "cave"):
            fields = {"enemy_key": CUBE_DONE}
            rep = await db.get_reputation(uid, config.CUBE_FACTION_KEY)
            # +1: выход из этой комнаты тоже уменьшает счётчик, а действовать должно на N следующих
            rooms = cr.buff_rooms_for(rep)
            bonus = cr.buff_strength_bonus_for(rep)
            if room_type == "forge":
                fields["forge_left"] = rooms + 1
                fields["forge_dmg"] = config.CUBE_FORGE_DMG + bonus
                notes.append(_LT("cube.run.forge", dmg=fields["forge_dmg"], rooms=rooms))
            elif room_type == "tree":
                fields["tree_left"] = rooms + 1
                fields["tree_regen"] = config.CUBE_TREE_REGEN + bonus
                notes.append(_LT("cube.run.tree", regen=fields["tree_regen"], rooms=rooms))
            else:
                fields["cave_left"] = rooms + 1
                fields["cave_dodge"] = config.CUBE_CAVE_DODGE_DOWN + bonus
                notes.append(_LT("cube.run.cave", dodge=fields["cave_dodge"], rooms=rooms))
                fields["enemy_key"] = CUBE_MINE
                fields["mine_left"] = config.CUBE_CAVE_MINE_ATTEMPTS
            await db.update_cube_run(uid, **fields)
            run.update(fields)
        elif room_type == "secret":
            await db.update_cube_run(uid, enemy_key="secret")
            run["enemy_key"] = "secret"
        elif room_type == "lake":
            await db.update_cube_run(uid, enemy_key="lake")
            run["enemy_key"] = "lake"
        elif room_type == "master":
            await db.update_cube_run(uid, enemy_key=CUBE_MASTER)
            run["enemy_key"] = CUBE_MASTER
        elif room_type in config.CUBE_SPECIAL_KINDS:
            await db.update_cube_run(uid, enemy_key=CUBE_DONE)
            run["enemy_key"] = CUBE_DONE
            notes.append(_LT("cube.run.stub"))
        elif room_type == "empty":
            await db.update_cube_run(uid, enemy_key=CUBE_MINE, mine_left=config.CUBE_MINE_ATTEMPTS)
            run["enemy_key"], run["mine_left"] = CUBE_MINE, config.CUBE_MINE_ATTEMPTS
        else:
            await db.update_cube_run(uid, enemy_key=CUBE_DONE)
            run["enemy_key"] = CUBE_DONE
            notes.append(_LT("cube.run.empty"))
    stats = await _cube_stats(uid, run)
    if int(run["hp"]) <= 0:
        await _cube_lose(cb, uid)
        return
    if (run["enemy_key"] or "").startswith("cube_") and int(run["enemy_hp"]) > 0:
        await _cube_battle_view(cb, uid, run, notes)
        return
    rep = await db.get_reputation(uid, config.CUBE_FACTION_KEY)
    shown = cr.masked_code(codes[pos], rep) or _LT("cube.run.code_hidden")
    head = _LT("cube.run.room", num=pos + 1, total=config.CUBE_RUN_ROOMS, code=shown,
               hp=int(run["hp"]), hp_max=stats["hp_max"], armor=stats["armor"])
    text = "\n".join([head, ""] + notes) if notes else head
    rows = []
    phase_key = run["enemy_key"]
    if phase_key == CUBE_GLADE:
        text += "\n" + _LT("cube.run.glade")
        if not run["glade_used"]:
            rows.append([InlineKeyboardButton(text=_LT("cube.btn.glade_rest"), callback_data="cube:glade:rest"),
                         InlineKeyboardButton(text=_LT("cube.btn.glade_berries"),
                                              callback_data="cube:glade:berries")])
    elif phase_key == "lake":
        text += "\n" + _LT("cube.run.lake", cost=await _lake_cost(uid))
        rows.append([InlineKeyboardButton(text=_LT("cube.btn.lake", cost=await _lake_cost(uid)),
                                          callback_data="cube:lake")])
        if not int(run.get("water_used") or 0):
            rows.append([InlineKeyboardButton(text=_LT("cube.btn.water", heal=config.CUBE_WATER_HEAL,
                                                       ap=config.CUBE_WATER_AP), callback_data="cube:water")])
        if not int(run.get("flask_filled") or 0) and await _has_oms_flask(uid):
            rows.append([InlineKeyboardButton(text=_LT("cube.btn.fill_flask"), callback_data="cube:flask")])
        rows.append([InlineKeyboardButton(text=_LT("cube.btn.next"), callback_data="cube:next")])
    elif phase_key == "secret":
        text += "\n" + _LT("cube.run.secret")
        rows.append([InlineKeyboardButton(text=_LT("cube.btn.secret"), callback_data="cube:secret")])
        rows.append([InlineKeyboardButton(text=_LT("cube.btn.next"), callback_data="cube:next")])
    elif phase_key == CUBE_MINE:
        key = "cube.run.cave_mine" if room_type == "cave" else "cube.run.mine"
        text += "\n" + _LT(key, left=int(run["mine_left"]), ap=config.CUBE_MINE_AP,
                           chance=config.CUBE_MINE_CHANCE)
        if int(run["mine_left"]) > 0:
            rows.append([InlineKeyboardButton(text=_LT("cube.btn.mine", ap=config.CUBE_MINE_AP),
                                              callback_data="cube:mine")])
        rows.append([InlineKeyboardButton(text=_LT("cube.btn.next"), callback_data="cube:next")])
    elif phase_key == CUBE_MASTER:
        text = "\n".join([text, "", _LT("cube.master.intro", title=config.CUBE_MASTER_TITLE,
                                        name=config.CUBE_MASTER_NAME)])
        rows.append([InlineKeyboardButton(text=_LT("cube.btn.smith_enter"), callback_data="cube:smith")])
        rows.append([InlineKeyboardButton(text=_LT("cube.btn.next"), callback_data="cube:next")])
    else:
        if int(run["pos"]) + 1 >= config.CUBE_RUN_ROOMS:
            text += "\n" + _LT("cube.run.final_room")
            rows.append([InlineKeyboardButton(text=_LT("cube.btn.move_outpost"), callback_data="cube:next")])
        else:
            rows.append([InlineKeyboardButton(text=_LT("cube.btn.next"), callback_data="cube:next")])
    rows += await _cube_slot_rows(uid, run)
    rows.append([InlineKeyboardButton(text=_LT("cube.btn.leave"), callback_data="cube:leave")])
    await _paint(cb, text, InlineKeyboardMarkup(inline_keyboard=rows))


async def _cube_slot_rows(uid: int, run: dict) -> list:
    rows = []
    for item in json.loads(run.get("loadout") or "[]"):
        inv = await db.get_inventory_item(uid, item["id"])
        qty = int(inv["quantity"]) if inv else 0
        if qty > 0:
            rows.append([InlineKeyboardButton(text=_LT("cube.btn.slot", name=item["name"], qty=qty),
                                              callback_data=f"cube:slot:{item['slot']}")])
    return rows


def _cube_hp_bar(hp: int, hp_max: int) -> str:
    hp = max(0, int(hp))
    hp_max = max(1, int(hp_max))
    filled = round(10 * hp / hp_max)
    return "█" * filled + "░" * (10 - filled)


def _frost_store(run: dict) -> dict:
    """Боевой store onhit для пилота: обморожение из cube_runs.frost_left."""
    left = int(run.get("frost_left") or 0)
    return {"on_hit": {"frostbite": {"rounds_left": left}} if left > 0 else {}}


def _frost_mult(run: dict) -> float:
    return onhit.heal_multiplier(_frost_store(run))


def _frost_heal(amount: int, mult: float) -> int:
    """Лечение с учётом обморожения (×0.5); любое положительное лечение — не меньше 1."""
    if amount <= 0:
        return 0
    return max(1, round(amount * mult))


def _frost_tick(run: dict) -> list:
    """Спад обморожения в конце хода (onhit.end_round). Обновляет run['frost_left'], возвращает фразы."""
    store = _frost_store(run)
    lines = onhit.end_round(store)
    left = (store.get("on_hit") or {}).get("frostbite")
    run["frost_left"] = int(left["rounds_left"]) if isinstance(left, dict) else 0
    return lines


def _frost_proc(enemy: dict, run: dict, hit: dict) -> list:
    """Обморожение от попавшего удара врага (шанс и ходы — из on_hit_effects врага)."""
    if hit.get("dodged"):
        return []
    effects = onhit.parse_on_hit_effects(enemy.get("on_hit_effects"))
    proc = next((p for p in onhit.roll_procs(effects) if p["kind"] == "frostbite"), None)
    if not proc:
        return []
    run["frost_left"] = int(proc["rounds"])
    return [_LT("battle.on_hit.frostbite", enemy=enemy["name"], rounds=proc["rounds"])]


def _cube_enemy_media(enemy: dict) -> tuple:
    """(photo_id, media_path) врага: image (file_id), иначе локальный файл photo_key, иначе без фото."""
    if enemy.get("image"):
        return enemy["image"], None
    if enemy.get("photo_key"):
        path = resolve_image(enemy["photo_key"])
        if os.path.isfile(path):
            return None, path
    return None, None


def _cube_battle_text(run: dict, enemy: dict, stats: dict, notes: list) -> str:
    ehp = max(0, int(run["enemy_hp"]))
    ehp_max = max(1, int(enemy["hp"]))
    hp = max(0, int(run["hp"]))
    hp_max = int(stats["hp_max"])
    lines = [
        _LT("cube.battle.title", name_up=str(enemy["name"]).upper()),
        _LT("cube.battle.head", num=int(run["pos"]) + 1, total=config.CUBE_RUN_ROOMS),
        "",
        _LT("cube.battle.stats", dmg_min=int(enemy.get("dmg_min") or 0), dmg_max=int(enemy.get("dmg_max") or 0),
            armor=int(enemy.get("armor") or 0), dodge=int(enemy.get("dodge") or 0)),
        "",
        _LT("cube.battle.enemy_hp", bar=_cube_hp_bar(ehp, ehp_max), hp=ehp, hp_max=ehp_max),
        _LT("cube.battle.you_hp", bar=_cube_hp_bar(hp, hp_max), hp=hp, hp_max=hp_max,
            armor=int(stats["armor"])),
    ]
    if int(run.get("enemy_bleed") or 0) > 0:
        lines.append(_LT("cube.battle.enemy_bleed", dmg=config.CUBE_BLEED_DMG, turns=int(run["enemy_bleed"])))
    effects = onhit.active_line(_frost_store(run))
    if effects:
        lines.append(f"🧑 {effects}")
    lines += ["", _LT("cube.battle.round", round=int(run.get("enemy_round") or 0) + 1)]
    if notes:
        lines += ["", *notes]
    return "\n".join(lines)


async def _cube_battle_markup(uid: int, run: dict) -> InlineKeyboardMarkup:
    rows = [[InlineKeyboardButton(text=_LT("cube.btn.fight"), callback_data="cube:fight")]]
    rows += await _cube_slot_rows(uid, run)
    rows.append([InlineKeyboardButton(text=_LT("cube.btn.flee"), callback_data="cube:flee")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def _cube_battle_view(cb: CallbackQuery, uid: int, run: dict, notes: list = None) -> None:
    """Экран боя с врагом куба: фото врага с подписью-экраном боя (или текст без фото)."""
    enemy = await _cube_enemy(run["enemy_key"], uid) or {
        "name": run["enemy_key"], "hp": run["enemy_hp"], "dmg_min": 0, "dmg_max": 0, "armor": 0, "dodge": 0}
    stats = await _cube_stats(uid, run)
    photo_id, media_path = _cube_enemy_media(enemy)
    await _paint(cb, _cube_battle_text(run, enemy, stats, list(notes or [])),
                 await _cube_battle_markup(uid, run), photo_id=photo_id, media_path=media_path)


@router.callback_query(F.data == "cube:run")
async def cube_run_start_cb(cb: CallbackQuery):
    if not await _cube_guard(cb):
        return
    uid = cb.from_user.id
    run = await db.get_cube_run(uid)
    if run:
        await cb.answer(_LT("cube.alert.run_busy"))
        await _cube_room_view(cb, uid, run)
        return
    result = await db.cube_take_attempt(uid)
    if result == "limit":
        await cb.answer(_LT("cube.alert.attempts_out"), show_alert=True)
        return
    if result == "no_key":
        await cb.answer(_LT("cube.alert.no_key"), show_alert=True)
        return
    pool = await db.cube_pool_rows()
    if not pool:
        await db.ensure_cube_pool(cr.generate_pool())
        pool = await db.cube_pool_rows()
    first = cr.draw_start(pool)
    stats = await pilot_combat_stats(uid)
    loadout = await db.cube_loadout_snapshot(uid)
    await db.start_cube_run(uid, [first["code"]], [first["type"]], int(stats["hp_max"]), loadout)
    await cb.answer()
    run = await db.get_cube_run(uid)
    notes = [_LT("cube.run.enter_intro", total=config.CUBE_RUN_ROOMS)]
    if loadout:
        notes.append(_LT("cube.run.loadout", items=", ".join(item["name"] for item in loadout)))
    else:
        notes.append(_LT("cube.run.loadout_none"))
    await _cube_room_view(cb, uid, run, notes=notes)


@router.callback_query(F.data == "cube:room")
async def cube_room_cb(cb: CallbackQuery):
    if not await _cube_guard(cb):
        return
    uid = cb.from_user.id
    run = await db.get_cube_run(uid)
    if not run:
        await cb.answer(_LT("cube.alert.no_run"), show_alert=True)
        return
    await cb.answer()
    await _cube_room_view(cb, uid, run)


@router.callback_query(F.data == "cube:fight")
async def cube_fight_cb(cb: CallbackQuery):
    if not await _cube_guard(cb):
        return
    uid = cb.from_user.id
    run = await db.get_cube_run(uid)
    if not run or not (run["enemy_key"] or "").startswith("cube_") or int(run["enemy_hp"]) <= 0:
        await cb.answer(_LT("cube.alert.no_run"), show_alert=True)
        return
    enemy = await _cube_enemy(run["enemy_key"], uid)
    if not enemy:
        await cb.answer(_LT("cube.alert.no_run"), show_alert=True)
        return
    await cb.answer()
    await _cube_round(cb, uid, run, enemy)


async def _cube_round(cb: CallbackQuery, uid: int, run: dict, enemy: dict, bonus_dmg: int = 0,
                      notes: list = None) -> None:
    notes = list(notes or [])
    stats = await _cube_stats(uid, run)
    if int(run.get("cave_left") or 0) > 0:
        enemy["dodge"] = max(0, int(enemy.get("dodge") or 0) - int(run["cave_dodge"]))
    pilot = roll_pilot_damage(stats, enemy)
    if bonus_dmg and not pilot["dodged"]:
        pilot["damage"] += bonus_dmg
    ehp = max(0, int(run["enemy_hp"]) - pilot["damage"])
    if pilot["dodged"]:
        notes.append(_LT("cube.run.enemy_dodged"))
    ally = {}
    bleed_left = int(run.get("enemy_bleed") or 0)
    if bleed_left > 0 and ehp > 0:
        ehp = max(0, ehp - config.CUBE_BLEED_DMG)
        bleed_left -= 1
        notes.append(_LT("cube.run.bleed_tick", dmg=config.CUBE_BLEED_DMG))
    if int(run.get("bars_left") or 0) > 0 and ehp > 0:
        atk = int(run.get("bars_atk") or 0) + 1
        nxt = int(run.get("bars_next") or 0) or cr.bars_interval()
        if atk >= nxt:
            ehp = max(0, ehp - config.CUBE_BARS_DMG)
            notes.append(_LT("cube.run.bars_hit", dmg=config.CUBE_BARS_DMG))
            if cr.bars_bleed():
                bleed_left = config.CUBE_BARS_BLEED_TURNS
                notes.append(_LT("cube.run.bars_bleed", turns=config.CUBE_BARS_BLEED_TURNS,
                                 dmg=config.CUBE_BLEED_DMG))
            atk, nxt = 0, cr.bars_interval()
        ally["bars_atk"], ally["bars_next"] = atk, nxt
    ally["enemy_bleed"] = bleed_left
    hp = int(run["hp"])
    shock_next = 0
    if ehp > 0:
        shock_cur = int(run.get("shock_left") or 0)
        shock_down = int((config.CUBE_SHOCK_ENEMIES.get(run["enemy_key"]) or {}).get("dodge_down", 0))
        enemy_stats = stats if shock_cur <= 0 else {
            **stats, "dodge": max(0, int(stats.get("dodge") or 0) - shock_down)}
        hit = roll_enemy_damage(enemy_stats, enemy)
        hp = max(0, hp - hit["damage"])
        if not pilot["dodged"]:
            notes.append(_LT("cube.run.round", dmg=pilot["damage"], edmg=hit["damage"]))
        if hit["dodged"]:
            notes.append(_LT("cube.run.dodged"))
        shock_next = max(0, shock_cur - 1)
        shock = config.CUBE_SHOCK_ENEMIES.get(run["enemy_key"])
        if shock and not hit["dodged"] and random.randint(1, 100) <= shock["chance"]:
            hp = max(0, hp - shock["bonus_dmg"])
            shock_next = shock["rounds"]
            notes.append(_LT("cube.run.shock_proc", enemy=enemy["name"], dmg=shock["bonus_dmg"],
                             dodge=shock["dodge_down"], rounds=shock["rounds"]))
        notes += _frost_tick(run)
        notes += _frost_proc(enemy, run, hit)
        if int(run.get("tree_left") or 0) > 0 and hp > 0:
            hp = min(int(stats["hp_max"]), hp + _frost_heal(int(run["tree_regen"]), _frost_mult(run)))
    else:
        rep = config.KNIGHTS_REP_BY_GROUP.get(run["enemy_key"], 0)
        if rep:
            notes.append(_LT("cube.run.won", enemy=enemy["name"], rep=rep))
            await db.add_reputation(uid, config.CUBE_FACTION_KEY, rep)
        else:
            notes.append(_LT("cube.run.won_plain", enemy=enemy["name"]))
        await db.sharpen_tick(uid)
    if hp <= 0:
        await db.sharpen_tick(uid)
    fields = {"hp": hp, "enemy_hp": ehp, "frost_left": int(run.get("frost_left") or 0),
              "shock_left": shock_next, **ally}
    if ehp > 0:
        fields["enemy_round"] = int(run.get("enemy_round") or 0) + 1
    if ehp <= 0:
        fields["enemy_key"] = CUBE_DONE
        fields["enemy_bleed"] = 0
        fields["frost_left"] = 0
        fields["shock_left"] = 0
        from utils import cube_loot
        got = []
        for name, qty, once in cube_loot.roll_loot(run["enemy_key"]):
            if once and await db.cube_unique_claimed(uid, name):
                continue
            item = await db.get_item_by_name(name)
            if not item:
                continue
            await db.add_inventory_item(uid, item["id"], qty)
            if once:
                await db.cube_unique_mark(uid, name)
            got.append(name)
        if got:
            notes.append(_LT("cube.run.loot_got", items=", ".join(f"«{n}»" for n in got)))
        room_type = json.loads(run["types"])[int(run["pos"])]
        if room_type == "sub_boss":
            fields["sub_boss_defeated"] = 1
        elif room_type == "boss":
            notes.append(_LT("cube.run.lose_contact"))
        elif room_type == "bars":
            fields["bars_left"] = config.CUBE_BARS_ROOMS
            fields["bars_cd"] = 0
            notes.append(_LT("cube.run.bars_joined", rooms=config.CUBE_BARS_ROOMS,
                             heal=config.CUBE_BARS_HEAL, every=config.CUBE_BARS_HEAL_EVERY))
    await db.update_cube_run(uid, **fields)
    run.update(fields)
    await _cube_room_view(cb, uid, run, notes=notes)


@router.callback_query(F.data.startswith("cube:slot:"))
async def cube_slot_cb(cb: CallbackQuery):
    await _cube_slot_flow(cb, confirmed=False)


@router.callback_query(F.data.startswith("cube:slotok:"))
async def cube_slot_ok_cb(cb: CallbackQuery):
    await _cube_slot_flow(cb, confirmed=True)


async def _cube_slot_flow(cb: CallbackQuery, confirmed: bool):
    if not await _cube_guard(cb):
        return
    uid = cb.from_user.id
    run = await db.get_cube_run(uid)
    if not run:
        await cb.answer(_LT("cube.alert.no_run"), show_alert=True)
        return
    slot = cb.data.split(":")[2]
    item = next((i for i in json.loads(run["loadout"] or "[]") if i["slot"] == slot), None)
    if not item:
        await cb.answer(_LT("cube.alert.slot_none"), show_alert=True)
        return
    if item["slot"] == "firework":
        fighting = (run["enemy_key"] or "").startswith("cube_") and int(run["enemy_hp"]) > 0
        enemy = await _cube_enemy(run["enemy_key"], uid) if fighting else None
        if not enemy:
            await cb.answer(_LT("cube.alert.firework_no_fight"), show_alert=True)
            return
        if not await db.remove_inventory_item(uid, item["id"], 1):
            await cb.answer(_LT("cube.alert.slot_gone"), show_alert=True)
            return
        await cb.answer()
        await _cube_round(cb, uid, run, enemy, bonus_dmg=int(item["dmg"]),
                          notes=[_LT("cube.run.firework", name=item["name"], dmg=item["dmg"])])
        return
    if int(item["heal"]) <= 0:
        await cb.answer(_LT("cube.alert.slot_noeffect"), show_alert=True)
        return
    stats = await _cube_stats(uid, run)
    if not confirmed and not bp.can_heal(int(item["heal"]), int(run["hp"]), int(stats["hp_max"])):
        await cb.answer()
        await cb.message.answer(
            _LT("potion.run.full_warn", name=item["name"]),
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(
                text=_LT("potion.btn.confirm"), callback_data=f"cube:slotok:{slot}")]]))
        return
    if not await db.remove_inventory_item(uid, item["id"], 1):
        await cb.answer(_LT("cube.alert.slot_gone"), show_alert=True)
        return
    await cb.answer()
    cured = bool(item.get("cure_frostbite")) and int(run.get("frost_left") or 0) > 0
    if cured:
        run["frost_left"] = 0
    hp = int(run["hp"]) + _frost_heal(bp.heal_amount(int(item["heal"]), int(run["hp"]), int(stats["hp_max"])),
                                      _frost_mult(run))
    await bp.grant_water_ap(uid, item["name"])
    notes = [_LT("cube.run.slot_used", name=item["name"], heal=item["heal"])]
    if cured:
        notes.append(_LT("cube.run.frost_cured"))
    fighting = (run["enemy_key"] or "").startswith("cube_") and int(run["enemy_hp"]) > 0
    enemy = await _cube_enemy(run["enemy_key"], uid) if fighting else None
    if enemy:
        hit = roll_enemy_damage(stats, enemy)
        hp = max(0, hp - hit["damage"])
        notes.append(_LT("cube.run.slot_hit", dmg=hit["damage"]))
        notes += _frost_tick(run)
        notes += _frost_proc(enemy, run, hit)
    if hp <= 0:
        await _cube_lose(cb, uid)
        return
    fields = {"hp": hp, "frost_left": int(run.get("frost_left") or 0)}
    if enemy:
        fields["enemy_round"] = int(run.get("enemy_round") or 0) + 1
    await db.update_cube_run(uid, **fields)
    run.update(fields)
    await _cube_room_view(cb, uid, run, notes=notes)


async def _smith_screen(cb: CallbackQuery, uid: int, notes: list = None) -> None:
    rep = await db.get_reputation(uid, config.CUBE_FACTION_KEY)
    high = rep >= config.CUBE_SMITH_TIER_REP
    greet = _LT("cube.smith.greet_high" if high else "cube.smith.greet_low",
                title=config.CUBE_MASTER_TITLE, name=config.CUBE_MASTER_NAME)
    sharp = await db.get_sharpen(uid)
    lines = [greet]
    if not sharp["free_used"]:
        lines.append(_LT("cube.smith.free_once"))
    if sharp["battles_left"] > 0:
        lines.append(_LT("cube.smith.sharp_active", battles=sharp["battles_left"]))
    lines.extend(notes or [])
    rows = []
    if high:
        rows.append([InlineKeyboardButton(text=_LT("cube.btn.trade"), callback_data="cube:trade")])
    label = "cube.btn.sharpen_paid" if sharp["free_used"] else "cube.btn.sharpen_free"
    rows.append([InlineKeyboardButton(text=_LT(label, material=config.CUBE_SHARPEN_MATERIAL_NAME),
                                      callback_data="cube:sharpen")])
    rows.append([InlineKeyboardButton(text=_LT("cube.btn.smith_leave"), callback_data="cube:room")])
    await _paint(cb, "\n\n".join(lines), InlineKeyboardMarkup(inline_keyboard=rows))


@router.callback_query(F.data == "cube:mine")
async def cube_mine_cb(cb: CallbackQuery):
    if not await _cube_guard(cb):
        return
    uid = cb.from_user.id
    run = await db.get_cube_run(uid)
    if not run or run["enemy_key"] != CUBE_MINE or int(run["mine_left"]) <= 0:
        await cb.answer(_LT("cube.alert.mine_done"), show_alert=True)
        return
    ice = await db.get_item_by_name(config.NEWYEAR_ICE_NAME)
    if not ice:
        await cb.answer(_LT("cube.alert.mine_no_item"), show_alert=True)
        return
    if not await db.remove_ap(uid, config.CUBE_MINE_AP, "Ледяной куб: добыча льда"):
        await cb.answer(_LT("cube.alert.mine_no_ap", ap=config.CUBE_MINE_AP), show_alert=True)
        return
    await cb.answer()
    notes = []
    if cr.mine_success():
        item = ice
        if json.loads(run["types"])[int(run["pos"])] == "cave" and cr.cave_crystal():
            item = await db.get_item_by_name(config.CUBE_CRYSTAL_NAME) or ice
        await db.add_inventory_item(uid, item["id"], 1)
        notes.append(_LT("cube.mine.got_named", name=item["name"]))
    else:
        notes.append(_LT("cube.mine.fail"))
    fields = {"mine_left": int(run["mine_left"]) - 1}
    if fields["mine_left"] == 0:
        fields["enemy_key"] = CUBE_DONE
    await db.update_cube_run(uid, **fields)
    run.update(fields)
    await _cube_room_view(cb, uid, run, notes=notes)


@router.callback_query(F.data == "cube:smith")
async def cube_smith_cb(cb: CallbackQuery):
    if not await _cube_guard(cb):
        return
    uid = cb.from_user.id
    run = await db.get_cube_run(uid)
    if not run or run["enemy_key"] != CUBE_MASTER:
        await cb.answer(_LT("cube.alert.no_run"), show_alert=True)
        return
    await cb.answer()
    await _smith_screen(cb, uid)


@router.callback_query(F.data == "cube:trade")
async def cube_trade_cb(cb: CallbackQuery):
    if not await _cube_guard(cb):
        return
    rep = await db.get_reputation(cb.from_user.id, config.CUBE_FACTION_KEY)
    if rep < config.CUBE_SMITH_TIER_REP:
        await cb.answer(_LT("cube.alert.trade_locked"), show_alert=True)
        return
    await cb.answer(_LT("cube.smith.trade_soon"), show_alert=True)


@router.callback_query(F.data == "cube:sharpen")
async def cube_sharpen_cb(cb: CallbackQuery):
    if not await _cube_guard(cb):
        return
    uid = cb.from_user.id
    run = await db.get_cube_run(uid)
    if not run or run["enemy_key"] != CUBE_MASTER:
        await cb.answer(_LT("cube.alert.no_run"), show_alert=True)
        return
    sharp = await db.get_sharpen(uid)
    if sharp["battles_left"] > 0:
        await cb.answer(_LT("cube.alert.sharpen_active"), show_alert=True)
        return
    if sharp["free_used"]:
        material = await db.get_item_by_name(config.CUBE_SHARPEN_MATERIAL_NAME)
        inv = await db.get_inventory_item(uid, material["id"]) if material else None
        if not inv or int(inv["quantity"]) < 1:
            await cb.answer(_LT("cube.alert.sharpen_need_material"), show_alert=True)
            return
        await db.remove_inventory_item(uid, material["id"], 1)
    rep = await db.get_reputation(uid, config.CUBE_FACTION_KEY)
    battles = config.CUBE_SHARPEN_BATTLES_IDEAL if rep >= config.CUBE_SMITH_TIER_REP else config.CUBE_SHARPEN_BATTLES
    await db.set_sharpen(uid, battles, config.CUBE_SHARPEN_DMG)
    await cb.answer()
    await _smith_screen(cb, uid, notes=[_LT("cube.smith.sharpened", dmg=config.CUBE_SHARPEN_DMG, battles=battles)])


@router.callback_query(F.data == "cube:next")
async def cube_next_cb(cb: CallbackQuery):
    if not await _cube_guard(cb):
        return
    uid = cb.from_user.id
    run = await db.get_cube_run(uid)
    if not run or (run["enemy_key"] or "").startswith("cube_") and int(run["enemy_hp"]) > 0:
        await cb.answer(_LT("cube.alert.no_run"), show_alert=True)
        return
    await cb.answer()
    if int(run["pos"]) + 1 >= config.CUBE_RUN_ROOMS:
        await _cube_finish_run(cb, uid)
        return
    await _cube_show_choices(cb, uid, run)


async def _cube_show_choices(cb: CallbackQuery, uid: int, run: dict) -> None:
    if (run.get("choices") or "[]") == "[]":
        pool = await db.cube_pool_rows()
        path = json.loads(run["codes"])
        visited = {c: path.count(c) for c in set(path)}
        options = cr.draw_options(pool, visited, int(run["pos"]) + 2)
        await db.update_cube_run(uid, choices=json.dumps(options))
        run["choices"] = json.dumps(options)
    options = json.loads(run["choices"])
    rep = await db.get_reputation(uid, config.CUBE_FACTION_KEY)
    number = int(run["pos"]) + 2
    rows = []
    for idx, option in enumerate(options):
        rows.append([InlineKeyboardButton(
            text=_LT("cube.choice.option", num=number, code=cr.display_code(option["code"], rep)),
            callback_data=f"cube:pick:{idx}")])
    if int(run["normal_since_charge"]) >= config.CUBE_PROGRAMMATOR_CHARGE_ROOMS and await _has_programmator(uid):
        rows.append([InlineKeyboardButton(text=_LT("cube.btn.programmator"), callback_data="cube:prog")])
    rows.append([InlineKeyboardButton(text=_LT("cube.btn.leave"), callback_data="cube:leave")])
    await _paint(cb, _LT("cube.choice.title", num=number, total=config.CUBE_RUN_ROOMS),
                 InlineKeyboardMarkup(inline_keyboard=rows))


async def _cube_advance(uid: int, run: dict, code: str, room_type: str, jump: bool = False) -> tuple:
    """Переход в следующую комнату: дописывает путь захода, двигает счётчики. Возвращает (run, notes)."""
    pos = int(run["pos"])
    codes = json.loads(run["codes"])
    types = json.loads(run["types"])
    normal_left = types[pos] in CUBE_NORMAL_TYPES
    codes.append(code)
    types.append(room_type)
    fields = {"pos": pos + 1, "enemy_key": None, "enemy_hp": 0, "choices": "[]",
              "codes": json.dumps(codes), "types": json.dumps(types)}
    if jump:
        fields["normal_since_charge"] = 0
    elif normal_left:
        fields["normal_since_charge"] = int(run["normal_since_charge"]) + 1
    for column in ("forge_left", "tree_left", "cave_left"):
        if int(run.get(column) or 0) > 0:
            fields[column] = int(run[column]) - 1
    notes = []
    if int(run.get("bars_left") or 0) > 0:
        fields["bars_left"] = int(run["bars_left"]) - 1
        fields["bars_cd"] = int(run["bars_cd"]) + 1
        if fields["bars_cd"] >= config.CUBE_BARS_HEAL_EVERY:
            fields["bars_cd"] = 0
            run.update(fields)
            stats = await _cube_stats(uid, run)
            fields["hp"] = min(int(stats["hp_max"]), int(run["hp"]) + config.CUBE_BARS_HEAL)
            notes.append(_LT("cube.run.bars_heal", heal=config.CUBE_BARS_HEAL))
        if fields["bars_left"] == 0:
            notes.append(_LT("cube.run.bars_gone"))
    await db.update_cube_run(uid, **fields)
    run.update(fields)
    return run, notes


async def _cube_finish_run(cb: CallbackQuery, uid: int) -> None:
    power = await db.add_cube_power(uid)
    await db.end_cube_run(uid)
    await db.cube_open_faction(uid)
    text = _LT("cube.run.victory", total=config.CUBE_RUN_ROOMS) + "\n\n" + _LT("cube.run.power_up", power=power)
    await _cube_show_entry(cb, text)


@router.callback_query(F.data.startswith("cube:pick:"))
async def cube_pick_cb(cb: CallbackQuery):
    if not await _cube_guard(cb):
        return
    uid = cb.from_user.id
    run = await db.get_cube_run(uid)
    if not run or (run["enemy_key"] or "").startswith("cube_") and int(run["enemy_hp"]) > 0:
        await cb.answer(_LT("cube.alert.no_run"), show_alert=True)
        return
    options = json.loads(run.get("choices") or "[]")
    try:
        option = options[int(cb.data.split(":")[2])]
    except (ValueError, IndexError):
        await cb.answer(_LT("cube.alert.no_run"), show_alert=True)
        return
    await cb.answer()
    run, notes = await _cube_advance(uid, run, option["code"], option["type"])
    await _cube_room_view(cb, uid, run, notes=notes)


class CubeProgrammator(StatesGroup):
    code = State()


async def _has_programmator(uid: int) -> bool:
    item = await db.get_item_by_name(config.KNIGHTS_PROGRAMMATOR_NAME)
    inv = await db.get_inventory_item(uid, item["id"]) if item else None
    return bool(inv and int(inv["quantity"] or 0) > 0)


@router.callback_query(F.data == "cube:prog")
async def cube_prog_cb(cb: CallbackQuery, state: FSMContext):
    if not await _cube_guard(cb):
        return
    uid = cb.from_user.id
    run = await db.get_cube_run(uid)
    if not run:
        await cb.answer(_LT("cube.alert.no_run"), show_alert=True)
        return
    if not await _has_programmator(uid):
        await cb.answer(_LT("cube.alert.no_programmator"), show_alert=True)
        return
    if int(run["normal_since_charge"]) < config.CUBE_PROGRAMMATOR_CHARGE_ROOMS:
        await cb.answer(_LT("cube.alert.not_charged"), show_alert=True)
        return
    await state.set_state(CubeProgrammator.code)
    await cb.answer()
    await cb.message.answer(_LT("cube.prog.prompt"))


@router.message(CubeProgrammator.code)
async def cube_prog_input(message: Message, state: FSMContext):
    uid = message.from_user.id
    await state.clear()
    text = (message.text or "").strip().upper()
    run = await db.get_cube_run(uid)
    if not run or int(run["normal_since_charge"]) < config.CUBE_PROGRAMMATOR_CHARGE_ROOMS \
            or not await _has_programmator(uid):
        await message.answer(_LT("cube.alert.no_run"))
        return
    if not cr.valid_code(text):
        await message.answer(_LT("cube.prog.invalid"))
        return
    pool = await db.cube_pool_rows()
    codes = json.loads(run["codes"])
    next_no = int(run["pos"]) + 2
    forced = {config.CUBE_SUB_BOSS_ROOM: "sub_boss", config.CUBE_BOSS_ROOM: "boss"}
    enter_kb = InlineKeyboardMarkup(inline_keyboard=[[
        InlineKeyboardButton(text=_LT("cube.btn.enter_room"), callback_data="cube:room")]])
    if next_no in forced:
        boss = next(r for r in pool if r["type"] == forced[next_no])
        await _cube_advance(uid, run, boss["code"], boss["type"], jump=True)
        await message.answer(_LT("cube.prog.pull"), reply_markup=enter_kb)
        return
    target = cr.find_room(pool, text)
    if target is None:
        await message.answer(_LT("cube.prog.not_found"))
        return
    if not cr.jump_allowed(target["type"], codes.count(target["code"]), next_no):
        await message.answer(_LT("cube.prog.not_allowed"))
        return
    await _cube_advance(uid, run, target["code"], target["type"], jump=True)
    await message.answer(
        _LT("cube.prog.done", code=target["code"]),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text=_LT("cube.btn.enter_room"), callback_data="cube:room")]]))


class CubeSecret(StatesGroup):
    code = State()


@router.callback_query(F.data == "cube:secret")
async def cube_secret_cb(cb: CallbackQuery):
    if not await _cube_guard(cb):
        return
    uid = cb.from_user.id
    run = await db.get_cube_run(uid)
    if not run or run["enemy_key"] != "secret":
        await cb.answer(_LT("cube.alert.no_run"), show_alert=True)
        return
    await cb.answer()
    await _cube_room_view(cb, uid, run, notes=[_LT("cube.run.secret_look")])


async def _has_oms_flask(user_id: int) -> bool:
    item = await db.get_item_by_name(config.OMS_FLASK_NAME)
    inv = await db.get_inventory_item(user_id, item["id"]) if item else None
    return bool(inv and int(inv["quantity"] or 0) > 0)


@router.callback_query(F.data == "cube:flask")
async def cube_flask_cb(cb: CallbackQuery):
    if not await _cube_guard(cb):
        return
    uid = cb.from_user.id
    run = await db.get_cube_run(uid)
    if not run or run["enemy_key"] != "lake":
        await cb.answer(_LT("cube.alert.no_run"), show_alert=True)
        return
    if int(run.get("flask_filled") or 0):
        await cb.answer(_LT("cube.alert.flask_done"), show_alert=True)
        return
    empty = await db.get_item_by_name(config.OMS_FLASK_NAME)
    water = await db.get_item_by_name(config.OMS_WATER_FLASK_NAME)
    if not empty or not water or not await _has_oms_flask(uid):
        await cb.answer(_LT("cube.alert.flask_none"), show_alert=True)
        return
    if not await db.remove_inventory_item(uid, empty["id"], 1):
        await cb.answer(_LT("cube.alert.flask_none"), show_alert=True)
        return
    await db.add_inventory_item(uid, water["id"], 1)
    await db.update_cube_run(uid, flask_filled=1)
    run["flask_filled"] = 1
    await cb.answer()
    await _cube_room_view(cb, uid, run, notes=[_LT("cube.run.flask_done", name=water["name"])])


@router.callback_query(F.data == "cube:water")
async def cube_water_cb(cb: CallbackQuery):
    if not await _cube_guard(cb):
        return
    uid = cb.from_user.id
    run = await db.get_cube_run(uid)
    if not run or run["enemy_key"] != "lake":
        await cb.answer(_LT("cube.alert.no_run"), show_alert=True)
        return
    if int(run.get("water_used") or 0):
        await cb.answer(_LT("cube.alert.water_used"), show_alert=True)
        return
    stats = await _cube_stats(uid, run)
    gain, ap = bp.water_restore(int(run["hp"]), int(stats["hp_max"]))
    hp = int(run["hp"]) + gain
    await db.add_ap(uid, ap, "Ледяной куб: кристально чистая вода")
    fields = {"hp": hp, "water_used": 1}
    await db.update_cube_run(uid, **fields)
    run.update(fields)
    await cb.answer()
    await _cube_room_view(cb, uid, run, notes=[_LT("cube.run.water_done", heal=config.CUBE_WATER_HEAL,
                                                   ap=config.CUBE_WATER_AP)])


@router.message(CubeSecret.code)
async def cube_secret_input(message: Message, state: FSMContext):
    uid = message.from_user.id
    await state.clear()
    run = await db.get_cube_run(uid)
    if not run or run["enemy_key"] != "secret":
        await message.answer(_LT("cube.alert.no_run"))
        return
    if not cr.secret_code_ok(message.text or ""):
        await message.answer(_LT("cube.secret.bad"))
        return
    await db.update_cube_run(uid, enemy_key=CUBE_DONE)
    await message.answer(
        _LT("cube.secret.ok"),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text=_LT("cube.btn.enter_room"), callback_data="cube:room")]]))


async def _lake_cost(user_id: int) -> int:
    return await db.resource_ap_cost(user_id, config.FISH_AP_COST)


@router.callback_query(F.data == "cube:lake")
async def cube_lake_cb(cb: CallbackQuery):
    if not await _cube_guard(cb):
        return
    uid = cb.from_user.id
    run = await db.get_cube_run(uid)
    if not run or run["enemy_key"] != "lake":
        await cb.answer(_LT("cube.alert.no_run"), show_alert=True)
        return
    if not await db.remove_ap(uid, await _lake_cost(uid), "cube_lake"):
        await cb.answer(_LT("cube.alert.no_ap"), show_alert=True)
        return
    await cb.answer()
    notes = []
    name = cr.lake_catch()
    if name:
        item = await db.get_item_by_name(name)
        if item:
            await db.add_inventory_item(uid, item["id"], 1)
        notes.append(_LT("cube.run.lake_catch", fish=name))
    else:
        notes.append(_LT("cube.run.lake_miss"))
    await _cube_room_view(cb, uid, run, notes=notes)


@router.callback_query(F.data == "cube:flee")
async def cube_flee_cb(cb: CallbackQuery):
    if not await _cube_guard(cb):
        return
    await cb.answer()
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=_LT("cube.btn.flee_confirm"), callback_data="cube:leave")],
        [InlineKeyboardButton(text=_LT("cube.btn.flee_cancel"), callback_data="cube:room")],
    ])
    await _paint(cb, _LT("cube.flee.warn"), kb)


@router.callback_query(F.data == "cube:leave")
async def cube_leave_cb(cb: CallbackQuery):
    if not await _cube_guard(cb):
        return
    uid = cb.from_user.id
    await db.end_cube_run(uid)
    await cb.answer()
    await _cube_show_entry(cb, _LT("cube.run.left"))


@router.callback_query(F.data.in_({"cube:glade:rest", "cube:glade:berries"}))
async def cube_glade_cb(cb: CallbackQuery):
    if not await _cube_guard(cb):
        return
    uid = cb.from_user.id
    run = await db.get_cube_run(uid)
    if not run or run["enemy_key"] != CUBE_GLADE or run["glade_used"]:
        await cb.answer(_LT("cube.alert.glade_used"), show_alert=True)
        return
    if cb.data == "cube:glade:berries" and not await db.remove_ap(
            uid, config.CUBE_GLADE_BERRIES_AP, "Ледяной куб: сбор костяники"):
        await cb.answer(_LT("cube.alert.berries_no_ap", ap=config.CUBE_GLADE_BERRIES_AP), show_alert=True)
        return
    await cb.answer()
    notes = []
    fields = {"enemy_key": CUBE_DONE, "glade_used": 1}
    if cb.data == "cube:glade:rest":
        effect = cr.glade_rest_effect()
        fields["hp_max_delta"] = int(run["hp_max_delta"]) + effect["max_hp_delta"]
        fields["armor_bonus"] = int(run["armor_bonus"]) + effect["armor_delta"]
        run.update(fields)
        stats = await _cube_stats(uid, run)
        fields["hp"] = min(int(run["hp"]), int(stats["hp_max"]))
        notes.append(_LT("cube.run.glade_rest_done", hp=-effect["max_hp_delta"], armor=effect["armor_delta"]))
    else:
        n = cr.glade_berries()
        berry = await db.get_item_by_name(config.CUBE_CRANBERRY_NAME)
        if berry:
            await db.add_inventory_item(uid, berry["id"], n)
        notes.append(_LT("cube.run.glade_berries_done", n=n))
        if cr.glade_essence_found():
            essence = await db.get_item_by_name(config.CUBE_OTHERWORLD_ESSENCE_NAME)
            if essence:
                await db.add_inventory_item(uid, essence["id"], 1)
                notes.append(_LT("cube.run.glade_essence"))
    await db.update_cube_run(uid, **fields)
    run.update(fields)
    await _cube_room_view(cb, uid, run, notes=notes)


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
