"""Железная копи: ресурсная локация (v0.31.0).

Пилот входит в копь (локация city «Железная копи», вход с «Пилота 2 класса»)
и бьёт породу («⛏ Добыть руду»): 15 ОД за попытку, результат через 7–15 секунд.
Без кирки копать нельзя. Шанс находки — база 30% плюс надбавка за ступень кирки
(базовая кирка ранг 1 → +5%, итого 65%), не выше MINE_CHANCE_CAP.

Врагов в копи пока один — Летучая мышь. Как в сборе грибов, её встреча
бросается ПЕРЕД находкой руды и заменяет её (мышь прерывает добычу): свой шанс
(MINE_BAT_CHANCE) плюс гарантия не реже, чем раз в MINE_BAT_PITY_TARGET попыток.
Победа над мышью — редкий самоцвет (не больше одного за бой), поражение —
−MINE_BAT_SEED['loss_ap'] ОД, после чего можно вернуться к добыче.
"""

import asyncio
import json
import os
import random

from aiogram import Router, F
from aiogram.types import CallbackQuery, FSInputFile
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from database.db import (
    get_user, remove_ap, get_active_run, add_inventory_item,
    get_item, get_item_by_name, get_inventory_item,
    get_source_enemy_by_key, get_source_enemy_drops, roll_enemy_drops,
    enemy_encounter_hit,
    get_mine_bat_attempts, set_mine_bat_attempts, reset_mine_bat_counter,
    remove_ap_or_floor, user_is_tourist, log_activity, log_combat_fight,
    get_location_by_key, location_photo_for_tod, location_mine_level_photo,
    bump_achievement, get_achievement_bonus,
    get_equipment_slot_items, remove_inventory_item, clear_equipment_slot,
)
from utils.helpers import (
    resolve_image_seasonal, season_key, time_of_day_key, plural_nordmark,
)
from utils import onhit, enemy_dots
from utils import battle_potions as bp
from utils.mine_progress import l2_ore_left, add_l2_ore
from config import (
    MINE_AP_COST, MINE_BASE_CHANCE, MINE_PICKAXE_BONUS_BY_RANK, MINE_CHANCE_CAP,
    MINE_ORE_WEIGHTS_BY_RANK, MINE_COAL_NAME,
    MINE_RESULT_DELAY, MINE_PICKAXE_NAME, MINE_ORE_NAME, MINE_GEM_CAP,
    MINE_BAT_KEY, MINE_BAT_SPOT, MINE_BAT_SEED,
    MINE_WORM_KEY, MINE_WORM_SPOT, MINE_WORM_SEED, MINE_WORM_CHANCE,
    MINE_PICKAXE2_NAME,
)

router = Router()

MINE_HOME_PHOTO = "city/mine"
MINE_LEVEL_PHOTO = "city/mine_level"
MINE_BAT_EMOJI = "🦇"
MINE_WORM_EMOJI = "🪱"

# Пользователи, чья добыча ещё не завершена (защита от повторного клика).
MINE_CASTING = set()

# Отслеживаемое сообщение окна копи: user_id -> (chat_id, message_id).
MINE_MSG: dict = {}

# Токен текущего окна копи: уход в другое меню инвалидирует старые кнопки.
MINE_TOKEN: dict = {}

# Активные бои с Летучей мышью: user_id -> {token, player_hp, bat_hp, round, ...}.
MINE_BATTLE: dict = {}


def _new_token() -> str:
    return str(random.randint(100000, 999999))


async def deactivate_mine(user_id: int):
    """Инвалидация окна копи при уходе в другое меню (магазин, город и т.п.)."""
    MINE_TOKEN.pop(user_id, None)
    MINE_MSG.pop(user_id, None)
    MINE_CASTING.discard(user_id)
    MINE_BATTLE.pop(user_id, None)
    onhit.unregister(user_id)


def _callback_token(data: str) -> str:
    """Токен окна копи из callback_data (последний числовой сегмент)."""
    for part in reversed(data.split(":")[1:]):
        if part.isdigit():
            return part
    return ""


async def _mine_ok(callback) -> bool:
    """Step-guard: callback должен приходить из текущего окна копи."""
    token = _callback_token(callback.data)
    if MINE_TOKEN.get(callback.from_user.id) != token:
        try:
            await log_activity(callback.from_user.id, "stale_button", "копи: устаревшее окно")
        except Exception:
            pass
        from utils.localization import t as _tmine
        await callback.answer(_tmine("mine.stale"), show_alert=True)
        return False
    return True


def _mine_path() -> str:
    """Картинка копи: сезонный локальный файл с фолбэками."""
    path = resolve_image_seasonal(MINE_HOME_PHOTO)
    if not os.path.isfile(path):
        path = resolve_image_seasonal("city/forest")
    if not os.path.isfile(path):
        path = resolve_image_seasonal("city/park")
    return path


async def _mine_media() -> tuple:
    """Картинка входа в копь: (photo_id, media_path).

    Берём фото локации из админ-редактора (season_photos → photo_<tod>), а без
    него — локальный сезонный файл. Как у опушки леса: картинка задаётся админом.
    """
    loc = await get_location_by_key("mine")
    if loc:
        photo_id = location_photo_for_tod(loc, season_key(), time_of_day_key())
        if photo_id:
            return photo_id, None
    return None, _mine_path()


def _level_path(level: int = 1) -> str:
    """Картинка уровня шахт: сезонный локальный файл; у 2–3 уровня фолбэк — 1 уровень."""
    name = MINE_LEVEL_PHOTO if level == 1 else f"city/mine_level{level}"
    path = resolve_image_seasonal(name)
    if not os.path.isfile(path):
        path = _level_path(1) if level > 1 else _mine_path()
    return path


async def _level_media(level: int = 1) -> tuple:
    """Картинка уровня шахт (1–3): (photo_id, media_path).

    Своя картинка из админ-редактора локации (как опушка у леса), иначе —
    локальный сезонный файл уровня, иначе картинка входа.
    """
    loc = await get_location_by_key("mine")
    if loc:
        photo_id = location_mine_level_photo(loc, level)
        if photo_id:
            return photo_id, None
    return None, _level_path(level)


async def _paint(callback, *, text: str = None, media_path: str = None, photo_id: str = None, kb=None):
    """Единая отрисовка окна копи в одном сообщении на игрока."""
    bot = callback.message.bot
    chat_id = callback.message.chat.id
    user_id = callback.from_user.id
    entry = MINE_MSG.get(user_id)
    target_id = entry[1] if entry and entry[0] == chat_id else None

    if target_id is not None:
        try:
            if media_path or photo_id:
                from aiogram.types import InputMediaPhoto
                await bot.edit_message_media(
                    chat_id, target_id,
                    media=InputMediaPhoto(media=photo_id or FSInputFile(media_path), caption=text),
                    reply_markup=kb,
                )
            else:
                await bot.edit_message_text(chat_id, target_id, text=text, reply_markup=kb)
            return
        except Exception:
            pass

    if target_id is not None and target_id != callback.message.message_id:
        try:
            await bot.delete_message(chat_id, target_id)
        except Exception:
            pass
    if media_path or photo_id:
        sent = await bot.send_photo(chat_id, photo_id or FSInputFile(media_path), caption=text, reply_markup=kb)
    else:
        sent = await bot.send_message(chat_id, text, reply_markup=kb)
    MINE_MSG[user_id] = (chat_id, sent.message_id)


async def _mine_paint(callback, *, text: str, kb=None):
    """Отрисовка окна копи на фоне её картинки."""
    photo_id, media_path = await _mine_media()
    await _paint(callback, text=text, photo_id=photo_id, media_path=media_path, kb=kb)


async def _level_paint(callback, *, text: str, kb=None, level: int = 1):
    """Отрисовка окна уровня шахт (место добычи руды)."""
    photo_id, media_path = await _level_media(level)
    await _paint(callback, text=text, photo_id=photo_id, media_path=media_path, kb=kb)


async def _enemy_paint(callback, *, text: str, kb=None, image=None, level: int = 1):
    """Отрисовка боя на фото врага; без него — на картинке уровня.

    image — file_id (фото, загруженное ботом) или локальный путь к файлу.
    """
    if image:
        if os.path.isfile(image):
            await _paint(callback, text=text, media_path=image, kb=kb)
        else:
            await _paint(callback, text=text, photo_id=image, kb=kb)
        return
    await _level_paint(callback, text=text, kb=kb, level=level)


# ───────── чистые функции (тестируются в smoke) ─────────

def _ore_rank(pickaxe_rank: int) -> int:
    return min(max(1, int(pickaxe_rank or 1)), len(MINE_ORE_WEIGHTS_BY_RANK))


def mine_ore_chance(pickaxe_rank: int) -> int:
    """Шанс успешной добычи руды, %: база + надбавка по рангу кирки.

    Надбавка по таблице MINE_PICKAXE_BONUS_BY_RANK (ранг выше таблицы — последнее
    значение). Итог не выше MINE_CHANCE_CAP. Бонусов достижений к шансу нет.
    """
    bonus_table = MINE_PICKAXE_BONUS_BY_RANK
    pick_bonus = bonus_table[min(_ore_rank(pickaxe_rank), len(bonus_table)) - 1]
    return min(MINE_CHANCE_CAP, MINE_BASE_CHANCE + pick_bonus)


def mine_bag_comp(pickaxe_rank: int) -> dict:
    """Состав мешка копи: руды по весам ранга, остальное — «none». Сумма = GATHER_BAG_SIZE."""
    from config import GATHER_BAG_SIZE
    weights = MINE_ORE_WEIGHTS_BY_RANK[_ore_rank(pickaxe_rank)]
    comp = dict(weights)
    comp["none"] = GATHER_BAG_SIZE - sum(weights.values())
    return comp


async def _mine_card(user_id: int, comp: dict, source: str = "mine") -> str:
    """Исход обычной попытки копи из персонального мешка: название руды или 'none'.
    source — отдельный мешок: "mine" для первого уровня, "mine2" для второго."""
    from database.db import draw_gather_card
    return await draw_gather_card(user_id, source, comp)


def cap_gem_drops(picked: list, cap: int = MINE_GEM_CAP) -> list:
    """Ограничивает число выпавших самоцветов кэпом (по умолчанию один за бой).

    Дропы врага бросаются независимо, поэтому могут сработать несколько сразу.
    Если выпало больше cap — оставляем случайные cap.
    """
    picked = list(picked or [])
    if cap <= 0:
        return []
    if len(picked) <= cap:
        return picked
    return random.sample(picked, cap)


async def _pickaxe_for(user_id: int):
    """Лучшая кирка игрока (по рангу = редкости, из инвентаря) или None."""
    best = None
    for name in (MINE_PICKAXE2_NAME, MINE_PICKAXE_NAME):
        item = await get_item_by_name(name)
        if not item:
            continue
        inv = await get_inventory_item(user_id, item['id'])
        if not inv or inv['quantity'] < 1:
            continue
        if best is None or (item['rarity'] or 1) > (best['rarity'] or 1):
            best = item
    return best


async def _bat():
    """Строка врага Летучей мыши из БД (или None)."""
    return await get_source_enemy_by_key("mine", MINE_BAT_KEY, spot=MINE_BAT_SPOT)


async def _worm():
    """Строка врага Червя из БД (или None). Червь — только на втором уровне."""
    return await get_source_enemy_by_key("mine", MINE_WORM_KEY, spot=MINE_WORM_SPOT)


def _bat_fallback() -> dict:
    """Параметры мыши из конфига — если строки в БД ещё нет (до сида)."""
    return dict(MINE_BAT_SEED)


def _bat_emoji(enemy: dict | None) -> str:
    return MINE_BAT_EMOJI


def _enemy_seed(kind: str) -> dict:
    return MINE_WORM_SEED if kind == "worm" else MINE_BAT_SEED


def _bkey(battle: dict | None, name: str) -> str:
    """Ключ текста боя по виду врага: battle.mine.bat.* или battle.mine.worm.*."""
    return f"battle.mine.{(battle or {}).get('kind') or 'bat'}.{name}"


def _hp_bar(hp: int, hp_max: int) -> str:
    hp = max(0, int(hp))
    hp_max = max(1, int(hp_max))
    filled = round(10 * hp / hp_max)
    return "█" * filled + "░" * (10 - filled)


def _enter_markup(token: str):
    """Меню входа в копь: спуск на 1-й уровень и выход в город."""
    from utils.localization import t as _tb
    rows = [
        [InlineKeyboardButton(text=_tb("mine.btn.level1"), callback_data=f"mine:level:{token}")],
        [InlineKeyboardButton(text=_tb("city.back"), callback_data="city:menu")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _level_markup(token: str):
    """Меню 1-го уровня шахт: добыча, спуск глубже, выход из шахты."""
    from utils.localization import t as _tb
    rows = [
        [InlineKeyboardButton(text=_tb("mine.btn.dig"), callback_data=f"mine:dig:{token}")],
        [InlineKeyboardButton(text=_tb("mine.btn.deeper"), callback_data=f"mine:deeper:{token}")],
        [InlineKeyboardButton(text=_tb("mine.btn.exit"), callback_data=f"mine:menu:{token}")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _result_markup(token: str):
    from utils.localization import t as _tb
    rows = [
        [InlineKeyboardButton(text=_tb("mine.btn.dig_again"), callback_data=f"mine:dig:{token}")],
        [InlineKeyboardButton(text=_tb("mine.btn.exit"), callback_data=f"mine:menu:{token}")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _battle_markup(token: str, potions: list = ()):
    from utils.localization import t as _tb
    rows = [
        [InlineKeyboardButton(text=_tb("mine.btn.hit"), callback_data=f"mine:battle:hit:{token}")],
    ]
    for slot, row in potions:
        rows.append([InlineKeyboardButton(
            text=f"🧪 {row['name']} ×{row['quantity']}",
            callback_data=f"mine:battle:potion:{slot}:{token}")])
    rows.append([InlineKeyboardButton(text=_tb("mine.btn.flee"), callback_data=f"mine:battle:flee:{token}")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def _ap_line(user_id: int) -> str:
    """Строка остатка ОД для окна копи (аналог ОД в лесу)."""
    fresh = await get_user(user_id) or {}
    ap = fresh.get('ap', 0) or 0
    ap_max = fresh.get('ap_max', ap) or ap
    from utils.localization import t as _tp
    line = _tp("mine.ap_line", ap=ap, ap_max=ap_max)
    from database.db import gather_ap_cost
    ap_cost = await gather_ap_cost(user_id, "mining", MINE_AP_COST)
    if ap < ap_cost:
        line += _tp("mine.ap_short", cost=ap_cost)
    else:
        line += _tp("mine.ap_ok")
    return line


async def mine_menu_cb(callback: CallbackQuery):
    """Вход в Железную копи (location:enter:mine)."""
    await callback.answer()

    from utils.localization import t as _tmine
    if await user_is_tourist(callback.from_user.id):
        await callback.message.answer(_tmine("mine.tourist"))
        return

    if await get_active_run(callback.from_user.id):
        await callback.message.answer(_tmine("mine.in_dungeon"))
        return

    token = _new_token()
    MINE_TOKEN[callback.from_user.id] = token

    pickaxe = await _pickaxe_for(callback.from_user.id)
    if pickaxe:
        hint = _tmine("mine.hint.has_pickaxe", name=pickaxe['name'])
    else:
        hint = _tmine("mine.hint.no_pickaxe")

    caption = _tmine("mine.entrance", hint=hint)
    await _mine_paint(callback, text=caption, kb=_enter_markup(token))


@router.callback_query(F.data.regexp(r"^mine:menu:\d+$"))
async def mine_menu_again(callback: CallbackQuery):
    if not await _mine_ok(callback):
        return
    await mine_menu_cb(callback)


@router.callback_query(F.data.regexp(r"^mine:level:\d+$"))
async def mine_level_cb(callback: CallbackQuery):
    """1-й уровень шахт: место добычи руды (своя картинка, кнопки добычи/спуска)."""
    if not await _mine_ok(callback):
        return
    await callback.answer()
    user_id = callback.from_user.id

    from utils.localization import t as _tl1
    pickaxe = await _pickaxe_for(user_id)
    if pickaxe:
        rank = pickaxe['rarity'] or 1
        chance = mine_ore_chance(rank)
        pickaxe_line = _tl1("mine.level.pickaxe_has", name=pickaxe['name'], rank=rank, chance=chance)
        dig_line = _tl1("mine.level.dig_hint")
    else:
        pickaxe_line = _tl1("mine.level.pickaxe_none")
        dig_line = _tl1("mine.level.no_pickaxe_hint")

    from database.db import gather_ap_cost
    ap_cost = await gather_ap_cost(user_id, "mining", MINE_AP_COST)
    caption = _tl1("mine.level.screen", pickaxe_line=pickaxe_line, dig_line=dig_line,
                   cost=ap_cost, lo=MINE_RESULT_DELAY[0], hi=MINE_RESULT_DELAY[1],
                   ap_line=await _ap_line(user_id))
    from utils.mine_progress import get_ore_total
    from config import MINE_LEVEL2_ORE_TARGET
    caption += "\n\n" + _tl1("mine.progress", cur=await get_ore_total(), target=MINE_LEVEL2_ORE_TARGET)
    await _level_paint(callback, text=caption,
                       kb=_level_markup(MINE_TOKEN.get(user_id, "")))


def mine_l2_comp() -> dict:
    """Состав мешка второго уровня: руды по весам, остальное — пустая попытка (сумма = размер мешка)."""
    from config import GATHER_BAG_SIZE, MINE_L2_ORE_WEIGHTS
    comp = dict(MINE_L2_ORE_WEIGHTS)
    comp["none"] = GATHER_BAG_SIZE - sum(MINE_L2_ORE_WEIGHTS.values())
    return comp


def _l2_markup(token: str, left: int):
    """Меню второго уровня: копать, наверх, спуск ниже (закрыт порогом руды), в город."""
    from utils.localization import t as _tb
    if left > 0:
        down_text = _tb("mine.l2.btn_down_locked", left=left)
    else:
        down_text = _tb("mine.l2.btn_down")
    rows = [
        [InlineKeyboardButton(text=_tb("mine.l2.btn_dig"), callback_data=f"mine:dig2:{token}")],
        [InlineKeyboardButton(text=down_text, callback_data=f"mine:l3:{token}")],
        [InlineKeyboardButton(text=_tb("mine.l2.btn_up"), callback_data=f"mine:level:{token}")],
        [InlineKeyboardButton(text=_tb("mine.l2.btn_city"), callback_data="city:menu")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def _l2_kb(token: str):
    return _l2_markup(token, await l2_ore_left())


async def _battle_kb(battle: dict | None, token: str):
    """Кнопки после боя: на втором уровне — меню второго, иначе — меню первого."""
    if (battle or {}).get('level') == 2:
        return await _l2_kb(token)
    return _result_markup(token)


@router.callback_query(F.data.regexp(r"^mine:deeper:\d+$"))
async def mine_deeper(callback: CallbackQuery):
    """Спуск на 2-й уровень шахт: открыт, когда набрано MINE_LEVEL2_ORE_TARGET руды."""
    if not await _mine_ok(callback):
        return
    await callback.answer()
    user_id = callback.from_user.id
    from utils.localization import t as _tl2
    from utils.mine_progress import is_level2_open
    if not await is_level2_open():
        await callback.answer(_tl2("mine.l2.locked"), show_alert=True)
        return
    from database.db import gather_ap_cost
    from config import MINE_L2_AP_COST
    ap_cost = await gather_ap_cost(user_id, "mining", MINE_L2_AP_COST)
    caption = _tl2("mine.l2.screen", cost=ap_cost, ap_line=await _ap_line(user_id))
    await _level_paint(callback, text=caption, kb=await _l2_kb(MINE_TOKEN.get(user_id, "")), level=2)


@router.callback_query(F.data.regexp(r"^mine:l3:\d+$"))
async def mine_l3(callback: CallbackQuery):
    """Спуск на третий уровень: закрыт порогом руды второго уровня, сам уровень ещё не обустроен."""
    if not await _mine_ok(callback):
        return
    from utils.localization import t as _tl3
    from utils.mine_progress import get_l2_ore_total
    left = await l2_ore_left()
    if left > 0:
        from config import MINE_L3_ORE_TARGET
        await callback.answer(
            _tl3("mine.l3.locked", target=MINE_L3_ORE_TARGET,
                 mined=await get_l2_ore_total(), left=left),
            show_alert=True)
        return
    await callback.answer(_tl3("mine.l3.stub"), show_alert=True)


@router.callback_query(F.data.regexp(r"^mine:dig2:\d+$"))
async def mine_dig2(callback: CallbackQuery):
    """Добыча на 2-м уровне: своя цена (14 ОД с учётом скидок), мешок второго уровня с пустыми попытками."""
    if not await _mine_ok(callback):
        return
    user_id = callback.from_user.id
    from utils.localization import t as _tl2
    if await user_is_tourist(user_id):
        await callback.answer(_tl2("mine.alert.tourist"), show_alert=True)
        return
    if user_id in MINE_CASTING:
        await callback.answer(_tl2("mine.alert.busy"), show_alert=True)
        return
    MINE_CASTING.add(user_id)
    try:
        from utils.mine_progress import is_level2_open
        if not await is_level2_open():
            await callback.answer(_tl2("mine.l2.locked"), show_alert=True)
            return
        if await get_active_run(user_id):
            await callback.answer(_tl2("mine.alert.in_dungeon"), show_alert=True)
            return
        if not await get_user(user_id):
            await callback.answer("Сначала нажми /start", show_alert=True)
            return
        pickaxe = await _pickaxe_for(user_id)
        if not pickaxe:
            await _level_paint(callback, text=_tl2("mine.no_pickaxe"),
                               kb=await _l2_kb(MINE_TOKEN.get(user_id, "")), level=2)
            return

        from database.db import gather_ap_cost
        from config import MINE_L2_AP_COST
        ap_cost = await gather_ap_cost(user_id, "mining", MINE_L2_AP_COST)
        if (pickaxe['rarity'] or 1) >= 2:
            ap_cost = max(1, ap_cost - 1)
        if not await remove_ap(user_id, ap_cost, reason="добыча руды (2 уровень)"):
            await _level_paint(callback, text=_tl2("mine.no_ap", cost=ap_cost),
                               kb=await _l2_kb(MINE_TOKEN.get(user_id, "")), level=2)
            return
        from database.db import consume_arm_hurt
        await consume_arm_hurt(user_id)

        delay = random.randint(*MINE_RESULT_DELAY)
        await _level_paint(callback, text=_tl2("mine.swing", delay=delay), kb=None, level=2)
        await log_activity(user_id, "mine", f"Добыча руды, 2 уровень ({ap_cost} ОД)")
        await asyncio.sleep(delay)

        # ── встреча с Червём (только второй уровень): бросок ПЕРЕД находкой, как у мыши ──
        worm = await _worm() or dict(MINE_WORM_SEED)
        if worm.get('enabled', 1) and random.random() * 100 < float(worm.get('chance') or MINE_WORM_CHANCE):
            await _start_battle(callback, user_id, worm, kind="worm", level=2)
            return

        head = _tl2("mine.l2.head")
        ap_block = f"\n\n{await _ap_line(user_id)}"
        card = await _mine_card(user_id, mine_l2_comp(), source="mine2")
        if card != "none":
            ore = await get_item_by_name(card)
            if ore:
                await add_inventory_item(user_id, ore['id'], 1)
                await bump_achievement(user_id, "mining", 1)
                await add_l2_ore(1)
                await log_activity(user_id, "mine", f"Добыл «{ore['name']}» (2 уровень)")
                sell_line = (f"\nКазна выкупает руду по {ore['sell_price']} "
                             f"{plural_nordmark(ore['sell_price'])} за кусок." if ore['sell_price'] > 0 else "")
                text = _tl2("mine.ore_found", head=head, name=ore['name'], sell_line=sell_line) + ap_block
            else:
                text = _tl2("mine.item_lost", head=head) + ap_block
        else:
            text = _tl2("mine.empty", head=head) + ap_block
        await _level_paint(callback, text=text, kb=await _l2_kb(MINE_TOKEN.get(user_id, "")), level=2)
    finally:
        MINE_CASTING.discard(user_id)


@router.callback_query(F.data.regexp(r"^mine:dig:\d+$"))
async def mine_dig(callback: CallbackQuery):
    if not await _mine_ok(callback):
        return
    user_id = callback.from_user.id

    if await user_is_tourist(user_id):
        from utils.localization import t as _ta
        await callback.answer(_ta("mine.alert.tourist"), show_alert=True)
        return
    if user_id in MINE_CASTING:
        from utils.localization import t as _ta
        await callback.answer(_ta("mine.alert.busy"), show_alert=True)
        return

    # Лок ставим сразу, до первого await: иначе двойной тап проходит дважды.
    MINE_CASTING.add(user_id)
    try:
        if await get_active_run(user_id):
            from utils.localization import t as _ta
            await callback.answer(_ta("mine.alert.in_dungeon"), show_alert=True)
            return

        user = await get_user(user_id)
        if not user:
            await callback.answer("Сначала нажми /start", show_alert=True)
            return

        from utils.localization import t as _tmine
        pickaxe = await _pickaxe_for(user_id)
        if not pickaxe:
            await _level_paint(
                callback,
                text=_tmine("mine.no_pickaxe"),
                kb=_level_markup(MINE_TOKEN.get(user_id, "")),
            )
            return

        from database.db import gather_ap_cost
        ap_cost = await gather_ap_cost(user_id, "mining", MINE_AP_COST)
        if not await remove_ap(user_id, ap_cost, reason="добыча руды"):
            await _level_paint(
                callback,
                text=_tmine("mine.no_ap", cost=ap_cost),
                kb=_level_markup(MINE_TOKEN.get(user_id, "")),
            )
            return
        from database.db import consume_arm_hurt
        await consume_arm_hurt(user_id)

        delay = random.randint(*MINE_RESULT_DELAY)
        await _level_paint(
            callback,
            text=_tmine("mine.swing", delay=delay),
            kb=None,
        )
        await log_activity(user_id, "mine", f"Добыча руды: удар киркой ({ap_cost} ОД)")
        await asyncio.sleep(delay)

        # ── встреча с Летучей мышью: бросок ПЕРЕД находкой (как грибы/рыбалка) ──
        bat = await _bat()
        encountered = False
        attempts = 0
        if bat and bat.get('enabled', 1):
            attempts = await get_mine_bat_attempts(user_id)
            chance = float(bat.get('chance') or 0)
            pity = int(bat.get('pity_target') or 0)
            if enemy_encounter_hit(chance, random.random() * 100, attempts, pity):
                encountered = True

        if encountered:
            await reset_mine_bat_counter(user_id)
            await _start_battle(callback, user_id, bat)
            return

        # Мышь не встретилась — счётчик гарантии растёт (если враг включён).
        if bat and bat.get('enabled', 1):
            await set_mine_bat_attempts(user_id, attempts + 1)

        # ── находка руды ──
        rank = pickaxe['rarity'] or 1
        chance = mine_ore_chance(rank)
        head = "⛏ ЖЕЛЕЗНАЯ КОПЬ"
        ap_block = f"\n\n{await _ap_line(user_id)}"
        result_kb = _result_markup(MINE_TOKEN.get(user_id, ""))
        from config import FIRE_ORE_NAME, FIRE_ORE_CHANCE
        from database.db import tree_collect_allowed, tree_record_collect
        flame = None
        if (await tree_collect_allowed(user_id, FIRE_ORE_NAME)
                and random.random() * 100 < FIRE_ORE_CHANCE):
            flame = await get_item_by_name(FIRE_ORE_NAME)
        from utils.localization import t as _tmd
        from config import ACTIVITY_XP_MINE_ORE, ACTIVITY_XP_MINE_ORE_SENIOR
        from utils.activity_xp import activity_xp_line
        if flame:
            await add_inventory_item(user_id, flame['id'], 1)
            await tree_record_collect(user_id, FIRE_ORE_NAME)
            await log_activity(user_id, "mine", f"Добыл «{flame['name']}»")
            xp = await activity_xp_line(user_id, ACTIVITY_XP_MINE_ORE, senior_amount=ACTIVITY_XP_MINE_ORE_SENIOR)
            text = _tmd("mine.flame_found", head=head, name=flame['name']) + ap_block + xp
        elif (card := await _mine_card(user_id, mine_bag_comp(rank))) != "none":
            ore = await get_item_by_name(card)
            if ore:
                await add_inventory_item(user_id, ore['id'], 1)
                await bump_achievement(user_id, "mining", 1)
                await log_activity(user_id, "mine", f"Добыл «{ore['name']}»")
                from utils.mine_progress import add_ore, start_announce
                if await add_ore(1):
                    start_announce(callback.bot)
                sell_line = ""
                if ore['sell_price'] > 0:
                    sell_line = (f"\nКазна выкупает руду по {ore['sell_price']} "
                                 f"{plural_nordmark(ore['sell_price'])} за кусок.")
                xp = await activity_xp_line(user_id, ACTIVITY_XP_MINE_ORE, senior_amount=ACTIVITY_XP_MINE_ORE_SENIOR)
                text = _tmd("mine.ore_found", head=head, name=ore['name'],
                            sell_line=sell_line) + ap_block + xp
            else:
                text = _tmd("mine.item_lost", head=head) + ap_block
        else:
            text = _tmd("mine.empty", head=head) + ap_block
        await _level_paint(callback, text=text, kb=result_kb)
    finally:
        MINE_CASTING.discard(user_id)


async def _start_battle(callback: CallbackQuery, user_id: int, bat: dict,
                        kind: str = "bat", level: int = 1):
    """Начало мини-боя: с Летучей мышью (уровень 1) или с Червём (уровень 2)."""
    from utils.combat_model import pilot_combat_stats
    seed = _enemy_seed(kind)
    bat = bat or dict(seed)
    stats = await pilot_combat_stats(user_id)
    player_hp = stats['hp_max']
    token = MINE_TOKEN.get(user_id, "")
    bat_hp = int(bat.get('hp') or seed['hp'])
    MINE_BATTLE[user_id] = {
        "token": token,
        "kind": kind,
        "level": level,
        "player_hp": player_hp,
        "player_hp_max": player_hp,
        "bat_hp": bat_hp,
        "bat_hp_max": bat_hp,
        "player_hp_start": player_hp,
        "bat_hp_start": bat_hp,
        "dealt": 0,
        "taken": 0,
        "bat_name": bat.get('name') or seed['name'],
        "emoji": MINE_WORM_EMOJI if kind == "worm" else MINE_BAT_EMOJI,
        "dodge": float(bat.get('dodge') or 0),
        "armor": int(bat.get('armor') or 0),
        "dmg_min": int(bat.get('dmg_min') or seed['dmg_min']),
        "dmg_max": int(bat.get('dmg_max') or seed['dmg_max']),
        "loss_ap": int(bat.get('loss_ap') or seed['loss_ap']),
        "on_hit_effects": onhit.parse_on_hit_effects(bat.get('on_hit_effects')),
        "bat": bat,
        "round": 1,
    }
    onhit.register(user_id, MINE_BATTLE[user_id])
    await _show_battle(callback)


async def _log_mine_fight(user_id, battle: dict, outcome: str, loot: str | None = None):
    await log_combat_fight(
        user_id=user_id, source="mine", outcome=outcome,
        enemy_key=battle.get('kind') or "bat", enemy_name=battle.get('bat_name'),
        rounds=int(battle.get('round') or 0),
        pilot_hp_start=battle.get('player_hp_start'),
        pilot_hp_end=max(0, int(battle.get('player_hp') or 0)),
        enemy_hp_start=battle.get('bat_hp_start'),
        enemy_hp_end=max(0, int(battle.get('bat_hp') or 0)),
        dmg_dealt=battle.get('dealt', 0), dmg_taken=battle.get('taken', 0),
        loot=loot)


async def _show_battle(callback: CallbackQuery, prefix: str = ""):
    battle = MINE_BATTLE.get(callback.from_user.id)
    if not battle:
        await mine_menu_cb(callback)
        return
    player_hp = battle['player_hp']
    bat_hp = battle['bat_hp']
    bat_hp_max = battle.get('bat_hp_max') or battle['bat_hp']
    bat_name = battle.get('bat_name') or "Летучая мышь"
    emoji = battle.get('emoji') or MINE_BAT_EMOJI
    worm = battle.get('kind') == "worm"
    effects_line = onhit.active_line(battle)
    effects_line = f"\n{effects_line}" if effects_line else ""
    from utils.localization import t as _ts
    appears = _ts("mine.worm_appears") if worm else _ts("mine.bat_appears")
    hp_label = _ts("battle.hp.worm") if worm else _ts("battle.hp.bat")
    text = (
        f"{prefix}{emoji} {bat_name.upper()}\n\n"
        + appears
        + f"{emoji} {hp_label} {_hp_bar(bat_hp, bat_hp_max)} {max(0, bat_hp)}/{bat_hp_max}\n"
        + f"🧑 {_ts('battle.hp.you')} {_hp_bar(player_hp, battle['player_hp_max'])} "
        + f"{max(0, player_hp)}/{battle['player_hp_max']}{effects_line}\n\n"
        + _ts("battle.round_note", round=battle['round'])
    )
    potions = await get_equipment_slot_items(callback.from_user.id)
    await _enemy_paint(callback, text=text, kb=_battle_markup(battle['token'], potions),
                       image=(battle.get('bat') or {}).get('image'),
                       level=battle.get('level') or 1)


async def _battle_loot(user_id: int, battle: dict) -> list:
    """Лут за победу над мышью: самоцветы с кэпом MINE_GEM_CAP."""
    drops = await get_source_enemy_drops("mine", (battle.get('bat') or {}).get('id'))
    if not drops:
        return []
    picked = roll_enemy_drops(drops)
    return cap_gem_drops(picked, MINE_GEM_CAP)


@router.callback_query(F.data.regexp(r"^mine:battle:hit:\d+$"))
async def mine_battle_hit(callback: CallbackQuery):
    if not await _mine_ok(callback):
        return
    user_id = callback.from_user.id
    battle = MINE_BATTLE.get(user_id)
    if not battle:
        from utils.localization import t as _tx
        await _level_paint(
            callback,
            text=_tx("mine.bat_expired"),
            kb=_level_markup(MINE_TOKEN.get(user_id, "")),
        )
        return
    await callback.answer()
    emoji = battle.get('emoji') or MINE_BAT_EMOJI
    bat_img = (battle.get('bat') or {}).get('image')

    # DoT (яд/кровотечение, единая система v0.38.0): тикает в начале хода игрока.
    dot_dmg, dot_lines = onhit.tick_dots(battle)
    dot_note = "".join(f"{line}\n\n" for line in dot_lines)
    if dot_dmg:
        hp_before_dot = battle['player_hp']
        battle['player_hp'] = max(0, battle['player_hp'] - dot_dmg)
        battle['taken'] = battle.get('taken', 0) + hp_before_dot - battle['player_hp']
        if battle['player_hp'] <= 0:
            MINE_BATTLE.pop(user_id, None)
            onhit.unregister(user_id)
            removed = await remove_ap_or_floor(user_id, int(battle.get('loss_ap') or MINE_BAT_SEED['loss_ap']))
            await log_activity(user_id, "mine", f"Проиграл: {battle.get('bat_name') or 'враг'} (−{removed} ОД)")
            await _log_mine_fight(user_id, battle, "death")
            from utils.localization import t as _td
            text = (
                _td(_bkey(battle, "title"), emoji=emoji) + "\n\n"
                + f"{dot_note}"
                + _td(_bkey(battle, "defeat"), removed=removed)
            )
            await _enemy_paint(callback, text=text,
                               kb=await _battle_kb(battle, MINE_TOKEN.get(user_id, "")),
                               image=bat_img, level=battle.get('level') or 1)
            return

    # Твой удар: свой урон/крит, мышь может увернуться, броня поглощает часть.
    from utils.combat_model import pilot_combat_stats, roll_pilot_damage, roll_enemy_damage
    stats = await pilot_combat_stats(user_id, onhit.battle_state_keys(battle))
    res = roll_pilot_damage(stats, {
        'dodge': battle.get('dodge') or 0,
        'armor': battle.get('armor') or 0,
    })
    player_hit = res['damage']
    hp_before_hit = battle['bat_hp']
    battle['bat_hp'] -= player_hit
    battle['dealt'] = battle.get('dealt', 0) + hp_before_hit - max(0, battle['bat_hp'])
    from utils.localization import t as _tm
    if res['dodged']:
        hit_line = _tm(_bkey(battle, "miss"))
    else:
        extra = ""
        if res['armor_blocked']:
            extra += _tm(_bkey(battle, "armor"), amount=res['armor_blocked'])
        if res['crit']:
            extra += _tm("battle.crit_short")
        hit_line = _tm(_bkey(battle, "hit"), dmg=player_hit, extra=extra)

    # Яд из «Бутылочки» (удар попал) и DoT врага — до проверки победы.
    if not res['dodged']:
        hit_line += await enemy_dots.roll_bottle_poison(user_id, battle)
    hit_line += enemy_dots.tick_enemy_dots(battle, 'bat_hp')

    if battle['bat_hp'] <= 0:
        MINE_BATTLE.pop(user_id, None)
        onhit.unregister(user_id)
        await bump_achievement(user_id, "monsters", 1)
        await log_activity(user_id, "mine", f"Победил: {battle.get('bat_name') or 'враг'} в копи")
        loot = await _battle_loot(user_id, battle)
        got = []
        for entry in loot:
            item = await get_item(int(entry.get('item_id'))) if entry.get('item_id') else None
            if not item:
                continue
            await add_inventory_item(user_id, item['id'], int(entry.get('qty') or 1))
            await log_activity(user_id, "mine", f"Добыча: {item['name']}")
            got.append(item['name'])
        await _log_mine_fight(user_id, battle, "win", loot=json.dumps(got, ensure_ascii=False))
        if got:
            loot_list = "\n".join(f"• «{name}»" for name in got)
            result_line = _tm(_bkey(battle, "loot"), loot=loot_list)
        else:
            result_line = _tm(_bkey(battle, "loot_none"))
        from utils.activity_xp import beast_xp_line
        xp = await beast_xp_line(user_id, "bat")
        text = (
            _tm(_bkey(battle, "title"), emoji=emoji) + "\n\n"
            f"{dot_note}{hit_line}"
            + _tm(_bkey(battle, "down"))
            + f"{result_line}" + xp
        )
        await _enemy_paint(callback, text=text,
                           kb=await _battle_kb(battle, MINE_TOKEN.get(user_id, "")),
                           image=bat_img, level=battle.get('level') or 1)
        return

    # Ответный удар мыши.
    eres = roll_enemy_damage(stats, {
        'dmg_min': battle.get('dmg_min') or MINE_BAT_SEED['dmg_min'],
        'dmg_max': battle.get('dmg_max') or MINE_BAT_SEED['dmg_max'],
        'on_hit_effects': battle.get('on_hit_effects') or [],
    })
    bat_hit = eres['damage']
    if eres['dodged']:
        counter_line = _tm(_bkey(battle, "dodged"))
        bat_hit = 0
    else:
        extra = ""
        if eres['armor_blocked']:
            extra += _tm("battle.armor_absorbed_short", amount=eres['armor_blocked'])
        if eres['crit']:
            extra += _tm("battle.crit_short")
        counter_line = _tm(_bkey(battle, "counter"), dmg=bat_hit, extra=extra)
    hp_before_counter = battle['player_hp']
    battle['player_hp'] -= bat_hit
    battle['taken'] = battle.get('taken', 0) + hp_before_counter - max(0, battle['player_hp'])
    lifesteal_line = ""
    if not eres['dodged'] and bat_hit > 0 and battle.get('bat_hp', 0) > 0:
        ls_eff = onhit.roll_lifesteal(battle.get('on_hit_effects') or [])
        if ls_eff:
            new_bhp, healed, ls_txt = onhit.apply_lifesteal_to_attacker(
                battle.get('bat_hp', 0),
                battle.get('bat_hp_max') or battle.get('bat_hp') or 1,
                bat_hit,
                ls_eff,
            )
            if healed > 0:
                battle['bat_hp'] = new_bhp
                lifesteal_line = f"{ls_txt}\n\n"
    if battle['player_hp'] <= 0:
        MINE_BATTLE.pop(user_id, None)
        onhit.unregister(user_id)
        removed = await remove_ap_or_floor(user_id, int(battle.get('loss_ap') or MINE_BAT_SEED['loss_ap']))
        await log_activity(user_id, "mine", f"Проиграл: {battle.get('bat_name') or 'враг'} (−{removed} ОД)")
        await _log_mine_fight(user_id, battle, "death")
        text = (
            _tm(_bkey(battle, "title"), emoji=emoji) + "\n\n"
            f"{dot_note}{hit_line}{counter_line}"
            + _tm(_bkey(battle, "defeat"), removed=removed)
        )
        await _enemy_paint(callback, text=text,
                           kb=await _battle_kb(battle, MINE_TOKEN.get(user_id, "")),
                           image=bat_img, level=battle.get('level') or 1)
        return

    # Эффекты при ударе (v0.38.0): единая система — on_hit_effects мыши.
    proc_line = ""
    if not eres['dodged']:
        procs = onhit.roll_procs(battle.get('on_hit_effects') or [])
        if procs:
            proc_lines = onhit.apply_procs(user_id, battle, procs,
                                           enemy_name=battle.get('bat_name') or "Мышь")
            proc_line = "".join(f"{line}\n\n" for line in proc_lines)

    # Спад срочных эффектов (оглушение/ослепление и т.д.) в конце хода.
    round_note = "".join(f"{line}\n\n" for line in onhit.end_round(battle))

    battle['round'] += 1
    await _show_battle(callback, prefix=f"{dot_note}{hit_line}{counter_line}{lifesteal_line}{proc_line}{round_note}")


@router.callback_query(F.data.regexp(r"^mine:battle:potion(ok)?:potion[12]:\d+$"))
async def mine_battle_potion(callback: CallbackQuery):
    """Зелье в бою с мышью/червём: тратит ход (враг отвечает), ОД не тратит."""
    if not await _mine_ok(callback):
        return
    user_id = callback.from_user.id
    battle = MINE_BATTLE.get(user_id)
    if not battle:
        from utils.localization import t as _tx
        await _level_paint(callback, text=_tx("mine.bat_expired"),
                           kb=_level_markup(MINE_TOKEN.get(user_id, "")))
        return
    from utils.localization import t as _tp
    parts = callback.data.split(":")
    confirmed = parts[2] == "potionok"
    slot, token = parts[3], parts[4]
    row = next((r for s, r in await get_equipment_slot_items(user_id) if s == slot), None)
    if not row:
        await callback.answer(_tp("dungeon.slot.empty"), show_alert=True)
        return
    heal = int(row['heal'] or 0)
    if heal <= 0:
        await callback.answer(_tp("cube.alert.slot_noeffect"), show_alert=True)
        return
    if not confirmed and not bp.can_heal(heal, battle['player_hp'], battle['player_hp_max']):
        await callback.answer()
        await callback.message.answer(
            _tp("potion.run.full_warn", name=row['name']),
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(
                text=_tp("potion.btn.confirm"), callback_data=f"mine:battle:potionok:{slot}:{token}")]]))
        return
    if not await remove_inventory_item(user_id, row['id'], 1):
        await callback.answer(_tp("dungeon.use.fail"), show_alert=True)
        return
    inv_after = await get_inventory_item(user_id, row['id'])
    if not inv_after or (inv_after['quantity'] or 0) <= 0:
        await clear_equipment_slot(user_id, slot)
    await callback.answer()

    healed = bp.heal_amount(heal, battle['player_hp'], battle['player_hp_max'])
    battle['player_hp'] += healed
    ap_gain = await bp.grant_water_ap(user_id, row['name'])
    potion_line = _tp("potion.used", name=row['name'], heal=healed)
    if ap_gain:
        potion_line += _tp("potion.used.ap", ap=ap_gain)
    potion_line += "\n\n"
    emoji = battle.get('emoji') or MINE_BAT_EMOJI
    bat_img = (battle.get('bat') or {}).get('image')

    dot_dmg, dot_lines = onhit.tick_dots(battle)
    dot_note = "".join(f"{line}\n\n" for line in dot_lines)
    if dot_dmg:
        hp_before_dot = battle['player_hp']
        battle['player_hp'] = max(0, battle['player_hp'] - dot_dmg)
        battle['taken'] = battle.get('taken', 0) + hp_before_dot - battle['player_hp']

    from utils.combat_model import pilot_combat_stats, roll_enemy_damage
    from utils.localization import t as _tm
    stats = await pilot_combat_stats(user_id, onhit.battle_state_keys(battle))
    eres = roll_enemy_damage(stats, {
        'dmg_min': battle.get('dmg_min') or MINE_BAT_SEED['dmg_min'],
        'dmg_max': battle.get('dmg_max') or MINE_BAT_SEED['dmg_max'],
        'on_hit_effects': battle.get('on_hit_effects') or [],
    })
    bat_hit = 0 if eres['dodged'] else eres['damage']
    if eres['dodged']:
        counter_line = _tm(_bkey(battle, "dodged"))
    else:
        extra = ""
        if eres['armor_blocked']:
            extra += _tm("battle.armor_absorbed_short", amount=eres['armor_blocked'])
        if eres['crit']:
            extra += _tm("battle.crit_short")
        counter_line = _tm(_bkey(battle, "counter"), dmg=bat_hit, extra=extra)
    hp_before_counter = battle['player_hp']
    battle['player_hp'] -= bat_hit
    battle['taken'] = battle.get('taken', 0) + hp_before_counter - max(0, battle['player_hp'])

    if battle['player_hp'] <= 0:
        MINE_BATTLE.pop(user_id, None)
        onhit.unregister(user_id)
        removed = await remove_ap_or_floor(user_id, int(battle.get('loss_ap') or MINE_BAT_SEED['loss_ap']))
        await log_activity(user_id, "mine", f"Проиграл: {battle.get('bat_name') or 'враг'} (−{removed} ОД)")
        await _log_mine_fight(user_id, battle, "death")
        text = (
            _tm(_bkey(battle, "title"), emoji=emoji) + "\n\n"
            f"{potion_line}{dot_note}{counter_line}"
            + _tm(_bkey(battle, "defeat"), removed=removed)
        )
        await _enemy_paint(callback, text=text,
                           kb=await _battle_kb(battle, MINE_TOKEN.get(user_id, "")),
                           image=bat_img, level=battle.get('level') or 1)
        return

    proc_line = ""
    if not eres['dodged']:
        procs = onhit.roll_procs(battle.get('on_hit_effects') or [])
        if procs:
            proc_lines = onhit.apply_procs(user_id, battle, procs,
                                           enemy_name=battle.get('bat_name') or "Мышь")
            proc_line = "".join(f"{line}\n\n" for line in proc_lines)
    round_note = "".join(f"{line}\n\n" for line in onhit.end_round(battle))

    battle['round'] += 1
    await _show_battle(callback, prefix=f"{potion_line}{dot_note}{counter_line}\n\n{proc_line}{round_note}")


@router.callback_query(F.data.regexp(r"^mine:battle:flee:\d+$"))
async def mine_battle_flee(callback: CallbackQuery):
    if not await _mine_ok(callback):
        return
    user_id = callback.from_user.id
    battle = MINE_BATTLE.pop(user_id, None)
    onhit.unregister(user_id)
    await callback.answer()
    if battle:
        await log_activity(user_id, "mine", f"Сбежал из боя: {battle.get('bat_name') or 'враг'}")
        await _log_mine_fight(user_id, battle, "flee")
    from utils.localization import t as _tf
    await _level_paint(
        callback,
        text=_tf(_bkey(battle, "flee")),
        kb=await _battle_kb(battle, MINE_TOKEN.get(user_id, "")),
        level=(battle or {}).get('level') or 1,
    )
