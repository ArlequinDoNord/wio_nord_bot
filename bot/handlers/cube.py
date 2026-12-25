# -*- coding: utf-8 -*-
"""Ледяной куб — вход и лавка рыцарей «Походный оплот РП» (этап 1, см. PLAN.md).

Кнопка «❄️ Ледяной куб» в городе видна только в окне Новогоднего ивента (для хранителя —
в предпросмотре). Лавка открывается после первой гибели в кубе (db.cube_faction_open).
Покупка за нордмарки, деньги уходят в казну: бальзам и ключ на вход (config.KNIGHTS_*).
"""

import json
import random

import config
import database.db as db
from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton, Message

import utils.cube_run as cr
from utils.combat_model import pilot_combat_stats, roll_enemy_damage, roll_pilot_damage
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


CUBE_ENEMY_TYPES = ("basic", "strong", "sub_boss", "boss", "bars")
CUBE_NORMAL_TYPES = ("basic", "strong", "trap", "empty")
CUBE_DONE = "done"
CUBE_GLADE = "glade"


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


async def _cube_enemy(key: str) -> dict | None:
    row = await db.get_source_enemy_by_key("newyear", key, "cube")
    return dict(row) if row else None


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
            enemy = await _cube_enemy(key)
            ehp = int(enemy["hp"]) if enemy else 1
            await db.update_cube_run(uid, enemy_key=key, enemy_hp=ehp)
            run["enemy_key"], run["enemy_hp"] = key, ehp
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
            await db.update_cube_run(uid, **fields)
            run.update(fields)
        elif room_type == "secret":
            await db.update_cube_run(uid, enemy_key="secret")
            run["enemy_key"] = "secret"
        elif room_type == "lake":
            await db.update_cube_run(uid, enemy_key="lake")
            run["enemy_key"] = "lake"
        elif room_type in config.CUBE_SPECIAL_KINDS:
            await db.update_cube_run(uid, enemy_key=CUBE_DONE)
            run["enemy_key"] = CUBE_DONE
            notes.append(_LT("cube.run.stub"))
        else:
            await db.update_cube_run(uid, enemy_key=CUBE_DONE)
            run["enemy_key"] = CUBE_DONE
            notes.append(_LT("cube.run.empty"))
    stats = await _cube_stats(uid, run)
    if int(run["hp"]) <= 0:
        await _cube_lose(cb, uid)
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
        rows.append([InlineKeyboardButton(text=_LT("cube.btn.next"), callback_data="cube:next")])
    elif phase_key == "secret":
        text += "\n" + _LT("cube.run.secret")
        rows.append([InlineKeyboardButton(text=_LT("cube.btn.secret"), callback_data="cube:secret")])
        rows.append([InlineKeyboardButton(text=_LT("cube.btn.next"), callback_data="cube:next")])
    elif phase_key and phase_key.startswith("cube_") and int(run["enemy_hp"]) > 0:
        rows.append([InlineKeyboardButton(text=_LT("cube.btn.fight"), callback_data="cube:fight")])
    else:
        rows.append([InlineKeyboardButton(text=_LT("cube.btn.next"), callback_data="cube:next")])
        if int(run["normal_since_charge"]) >= config.CUBE_PROGRAMMATOR_CHARGE_ROOMS and await _has_programmator(uid):
            rows.append([InlineKeyboardButton(text=_LT("cube.btn.programmator"), callback_data="cube:prog")])
    rows.append([InlineKeyboardButton(text=_LT("cube.btn.leave"), callback_data="cube:leave")])
    await _paint(cb, text, InlineKeyboardMarkup(inline_keyboard=rows))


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
    types = cr.build_run_types()
    codes = cr.pick_run_codes(types, pool)
    stats = await pilot_combat_stats(uid)
    await db.start_cube_run(uid, codes, types, int(stats["hp_max"]))
    await cb.answer()
    run = await db.get_cube_run(uid)
    await _cube_room_view(cb, uid, run, notes=[_LT("cube.run.enter_intro", total=config.CUBE_RUN_ROOMS)])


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
    enemy = await _cube_enemy(run["enemy_key"])
    if not enemy:
        await cb.answer(_LT("cube.alert.no_run"), show_alert=True)
        return
    await cb.answer()
    stats = await _cube_stats(uid, run)
    notes = []
    if int(run.get("cave_left") or 0) > 0:
        enemy["dodge"] = max(0, int(enemy.get("dodge") or 0) - int(run["cave_dodge"]))
    pilot = roll_pilot_damage(stats, enemy)
    ehp = max(0, int(run["enemy_hp"]) - pilot["damage"])
    if pilot["dodged"]:
        notes.append(_LT("cube.run.enemy_dodged"))
    hp = int(run["hp"])
    if ehp > 0:
        hit = roll_enemy_damage(stats, enemy)
        hp = max(0, hp - hit["damage"])
        if not pilot["dodged"]:
            notes.append(_LT("cube.run.round", dmg=pilot["damage"], edmg=hit["damage"]))
        if hit["dodged"]:
            notes.append(_LT("cube.run.dodged"))
        if int(run.get("tree_left") or 0) > 0 and hp > 0:
            hp = min(int(stats["hp_max"]), hp + int(run["tree_regen"]))
    else:
        notes.append(_LT("cube.run.won", enemy=enemy["name"], rep=config.KNIGHTS_REP_PER_ENEMY))
        await db.add_reputation(uid, config.CUBE_FACTION_KEY, config.KNIGHTS_REP_PER_ENEMY)
    fields = {"hp": hp, "enemy_hp": ehp}
    if ehp <= 0:
        fields["enemy_key"] = CUBE_DONE
        room_type = json.loads(run["types"])[int(run["pos"])]
        if room_type == "sub_boss":
            fields["sub_boss_defeated"] = 1
        elif room_type == "bars":
            fields["bars_left"] = config.CUBE_BARS_ROOMS
            fields["bars_cd"] = 0
            notes.append(_LT("cube.run.bars_joined", rooms=config.CUBE_BARS_ROOMS,
                             heal=config.CUBE_BARS_HEAL, every=config.CUBE_BARS_HEAL_EVERY))
    await db.update_cube_run(uid, **fields)
    run.update(fields)
    await _cube_room_view(cb, uid, run, notes=notes)


@router.callback_query(F.data == "cube:next")
async def cube_next_cb(cb: CallbackQuery):
    if not await _cube_guard(cb):
        return
    uid = cb.from_user.id
    run = await db.get_cube_run(uid)
    if not run or (run["enemy_key"] or "").startswith("cube_") and int(run["enemy_hp"]) > 0:
        await cb.answer(_LT("cube.alert.no_run"), show_alert=True)
        return
    types = json.loads(run["types"])
    pos = int(run["pos"])
    fields = {"pos": pos + 1, "enemy_key": None, "enemy_hp": 0}
    if types[pos] in CUBE_NORMAL_TYPES:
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
    await cb.answer()
    if pos + 1 >= config.CUBE_RUN_ROOMS:
        await db.end_cube_run(uid)
        await _cube_show_entry(cb, _LT("cube.run.victory", total=config.CUBE_RUN_ROOMS))
        return
    await db.update_cube_run(uid, **fields)
    run.update(fields)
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
    target = cr.find_room(pool, text)
    if target is None:
        await message.answer(_LT("cube.prog.not_found"))
        return
    if target["type"] == "boss":
        await message.answer(_LT("cube.prog.boss"))
        return
    codes = json.loads(run["codes"])
    types = json.loads(run["types"])
    index = int(run["pos"])
    codes[index], types[index] = target["code"], target["type"]
    new_codes, new_types = cr.replan_tail(codes, types, index, pool, bool(run["sub_boss_defeated"]))
    await db.update_cube_run(uid, codes=json.dumps(new_codes), types=json.dumps(new_types),
                             enemy_key=None, enemy_hp=0, normal_since_charge=0)
    await message.answer(
        _LT("cube.prog.done", code=target["code"]),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[[
            InlineKeyboardButton(text=_LT("cube.btn.enter_room"), callback_data="cube:room")]]))


class CubeSecret(StatesGroup):
    code = State()


@router.callback_query(F.data == "cube:secret")
async def cube_secret_cb(cb: CallbackQuery, state: FSMContext):
    if not await _cube_guard(cb):
        return
    run = await db.get_cube_run(cb.from_user.id)
    if not run or run["enemy_key"] != "secret":
        await cb.answer(_LT("cube.alert.no_run"), show_alert=True)
        return
    await state.set_state(CubeSecret.code)
    await cb.answer()
    await cb.message.answer(_LT("cube.secret.prompt", n=config.CUBE_SECRET_CODE_LENGTH))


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
    if random.random() * 100.0 < config.CUBE_LAKE_CHANCE:
        name = random.choice(config.NEWYEAR_FISH_NAMES)
        item = await db.get_item_by_name(name)
        if item:
            await db.add_inventory_item(uid, item["id"], 1)
        notes.append(_LT("cube.run.lake_catch", fish=name))
    else:
        notes.append(_LT("cube.run.lake_miss"))
    await _cube_room_view(cb, uid, run, notes=notes)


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
