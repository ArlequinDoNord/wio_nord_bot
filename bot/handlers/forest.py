"""Лес на окраине: опушка и лесная поляна, сбор грибов и кабан.

Механика: пилот входит в лес (локация city «Лес на окраине») и попадает на ОПУШКУ.
Дальше есть две зоны (v0.18.18), у каждой свой пул грибов и свои настройки:

  🌿 Опушка (glade) — «первый уровень». Только четыре первых простых гриба и
     Бледная поганка, кабана нет, поиск 4 ОД. Туристов сюда пускаем.
  🌲 Лесная поляна (clearing) — «второй уровень», доступна кнопкой с опушки.
     Весь пул грибов, кабан и поиск 5 ОД. Туристам закрыта:
     «не местные — легко заблудиться».

Поиск стоит ap_cost ОД зоны (правится админом), результат через 5–10 секунд,
находка — 90%, остальное делят грибы по весам зоны. В зоне с кабаном не чаще
одного раза на boar_every попыток случается мини-бой: за победу — добыча,
за поражение — −loss_ap ОД. Продажа грибов казне ограничена суточным лимитом
выкупа (forest_settings 'sold_daily_limit', счётчик сбрасывается по суткам МСК).
"""

import asyncio
import json
import os
import random

import config

from utils.localization import t as _LT
from aiogram import Router, F
from aiogram.types import CallbackQuery, FSInputFile
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from database.db import (
    get_user, remove_ap, get_active_run, add_inventory_item,
    get_award_bonus, get_item, get_item_by_name,
    get_forest_mushroom_pool, get_forest_zone, get_forest_zones, FOREST_AREAS, resource_ap_cost,
    get_forest_setting,
    get_forest_boar_attempts, set_forest_boar_attempts, reset_forest_boar_counter,
    get_forest_wolf_attempts, set_forest_wolf_attempts, reset_forest_wolf_counter,
    remove_ap_or_floor, user_is_tourist, log_activity, log_combat_fight,
    get_source_enemy_by_key, get_source_enemies, get_source_enemy_drops, roll_enemy_drops,
    enemy_encounter_hit,
    get_location_by_key, location_glade_photo, location_clearing_photo, location_photo_for_tod,
    bump_achievement, get_achievement_bonus,
    get_equipment_slot_items, remove_inventory_item, clear_equipment_slot, get_inventory_item,
)
from utils.helpers import (
    resolve_image, resolve_image_seasonal, season_key, time_of_day_key,
    plural_nordmark, item_local_photo,
)
from utils import onhit, enemy_dots
from utils import battle_potions as bp
from config import (
    FOREST_AP_COST, FOREST_WINTER_AP_SURCHARGE, FOREST_RESULT_DELAY, FOREST_ALLOW_TOURISTS, FOREST_SOLD_DAILY_LIMIT,
    FOREST_BOAR_PITY_TARGET, FOREST_BOAR_HP, FOREST_BOAR_DMG,
    FOREST_BOAR_DODGE, FOREST_BOAR_LOSS_AP, FOREST_BOAR_LOOT,
    FOREST_WHITE_WOLF_AUTOWIN_HP, FOREST_WHITE_WOLF_LOSS_AP,
    FOREST_WHITE_WOLF_SMALL_BLESSING, FOREST_WHITE_WOLF_BIG_BLESSING,
)

router = Router()

# Зона по умолчанию при входе в лес.
FOREST_HOME_AREA = "glade"

# Эмблемы зон для текстов и кнопок.
FOREST_AREA_EMOJI = {"glade": "🌿", "clearing": "🌲"}
FOREST_AREA_NAME = {"glade": "ОПУШКА ЛЕСА", "clearing": "ПРОГАЛИНА"}

# Эмодзи зверя по техническому ключу строки forest_enemies (для текстов боя).
FOREST_BEAST_EMOJI = {"boar": "🐗", "white_wolf": "🐺"}


def _beast_emoji(enemy: dict | None) -> str:
    return FOREST_BEAST_EMOJI.get((enemy or {}).get('key'), "🐗")

# Почему туристам закрыта поляна: не местные, легко заблудиться.
AREA_DENY_TEXT = {
    "clearing": "forest.deny.clearing",
}

# Доля «ничего не нашёл» на 1 попытку. Остальное (100 − эта доля) делят грибы
# по шансам пула: сейчас находка — 90% (решение владельца 2026-09-30).
FOREST_EMPTY_CHANCE = 10

# Пользователи, чей поиск ещё не завершён (защита от повторного клика).
FOREST_CASTING = set()

# Отслеживаемое сообщение окна леса: user_id -> (chat_id, message_id).
FOREST_MSG: dict = {}

# Токен текущего окна леса: уход в другое меню инвалидирует старые кнопки.
FOREST_TOKEN: dict = {}

# Активные бои с кабаном: user_id -> {token, player_hp, boar_hp, round}.
FOREST_BATTLE: dict = {}


def _new_token() -> str:
    return str(random.randint(100000, 999999))


async def deactivate_forest(user_id: int):
    """Инвалидация окна леса при уходе в другое меню (магазин, город и т.п.)."""
    FOREST_TOKEN.pop(user_id, None)
    FOREST_MSG.pop(user_id, None)
    FOREST_CASTING.discard(user_id)
    FOREST_BATTLE.pop(user_id, None)
    onhit.unregister(user_id)


def _callback_token(data: str) -> str:
    """Токен окна леса из callback_data.

    Форматы: forest:area:TOKEN:ЗОНА, forest:cast:TOKEN[:ЗОНА],
    forest:battle:hit:TOKEN, forest:battle:flee:TOKEN.

    Раньше токен брали как последний сегмент — это работало только для
    forest:cast:TOKEN. После разделения леса на зоны (v0.18.18) у «поиска»
    и «перехода» появился хвост с названием зоны, токен перестал быть
    последним, и step-guard рубил живые кнопки («окно устарело»).
    Берём последний сегмент из цифр: команды и зоны — словами.
    """
    for part in reversed(data.split(":")[1:]):
        if part.isdigit():
            return part
    return ""


async def _forest_ok(callback) -> bool:
    """Step-guard: callback должен приходить из текущего окна леса."""
    token = _callback_token(callback.data)
    if FOREST_TOKEN.get(callback.from_user.id) != token:
        try:
            await log_activity(callback.from_user.id, "stale_button", "лес: устаревшее окно")
        except Exception:
            pass
        await callback.answer(
            "⏳ Это окно леса устарело — открой опушку заново (Город → Лес на окраине).",
            show_alert=True,
        )
        return False
    return True


def _glade_path() -> str:
    """Опушка, где собирают грибы. Сезонная картинка (зимой — зимняя)."""
    path = resolve_image_seasonal("city/forest_glade")
    if not os.path.isfile(path):
        path = resolve_image_seasonal("city/forest")
    if not os.path.isfile(path):
        path = resolve_image("city/park")
    return path


def _clearing_path() -> str:
    """Лесная поляна: сезонная картинка входа в лес (зимой — зимняя)."""
    path = resolve_image_seasonal("city/forest")
    if not os.path.isfile(path):
        path = resolve_image_seasonal("city/forest_glade")
    if not os.path.isfile(path):
        path = resolve_image("city/park")
    return path


async def _glade_media() -> tuple:
    """Картинка опушки: (photo_id, media_path).

    Опушка — самостоятельная картинка, задаётся админом отдельной кнопкой
    «🌲 Опушка» в редакторе локации (locations.glade_photo). Фото входа в лес
    сюда намеренно НЕ подставляется: это разные места. Если своей картинки нет —
    локальный сезонный файл assets/img/city/forest_glade_<сезон>_<время>.jpg.
    """
    from database.db import season_photo_now
    photo_id = await season_photo_now("glade")
    if photo_id:
        return photo_id, None
    loc = await get_location_by_key("forest")
    photo_id = location_glade_photo(loc)
    if photo_id:
        return photo_id, None
    return None, _glade_path()


async def _clearing_media() -> tuple:
    """Картинка лесной поляны: (photo_id, media_path).

    Здесь наоборот — берётся фото входа в лес из сезонного редактора локации
    (season_photos → photo_<tod>), а без него локальный сезонный файл.
    """
    from database.db import season_photo_now
    photo_id = await season_photo_now("clearing")
    if photo_id:
        return photo_id, None
    loc = await get_location_by_key("forest")
    if loc:
        photo_id = location_clearing_photo(loc)
        if photo_id:
            return photo_id, None
        photo_id = location_photo_for_tod(loc, season_key(), time_of_day_key())
        if photo_id:
            return photo_id, None
    return None, _clearing_path()


async def _forest_ap(user_id: int, zone: dict) -> int:
    """Цена активности в лесу: цена зоны (с бафом и «ледяным покровом»), зимой — +FOREST_WINTER_AP_SURCHARGE."""
    base = await resource_ap_cost(user_id, int(zone.get("ap_cost") or FOREST_AP_COST))
    return base + (FOREST_WINTER_AP_SURCHARGE if season_key() == "winter" else 0)


async def _area_media(area: str) -> tuple:
    """Картинка зоны леса: опушка — своя, поляна — фото входа в лес."""
    if area == "clearing":
        return await _clearing_media()
    return await _glade_media()


async def _glade_paint(callback, *, text: str, kb=None, area: str = "glade"):
    """Отрисовка окна леса на фоне картинки зоны (фото из админки или локальный файл)."""
    photo_id, media_path = await _area_media(area)
    await _paint(callback, text=text, photo_id=photo_id, media_path=media_path, kb=kb)


async def _boar_paint(callback, *, text: str, kb=None):
    """Отрисовка окна схватки: фото врага из БД, иначе сезонная картинка зверя."""
    battle = FOREST_BATTLE.get(callback.from_user.id) or {}
    boar = battle.get('boar') or {}
    if boar.get('image'):
        await _paint(callback, text=text, photo_id=boar['image'], kb=kb)
        return
    path = resolve_image_seasonal(boar.get('photo_key') or "city/forest_boar")
    if not os.path.isfile(path):
        path = _glade_path()
    await _paint(callback, text=text, media_path=path, kb=kb)


async def _paint(callback, *, text: str = None, media_path: str = None, photo_id: str = None, kb=None):
    """Единая отрисовка окна леса в одном сообщении на игрока."""
    bot = callback.message.bot
    chat_id = callback.message.chat.id
    user_id = callback.from_user.id
    entry = FOREST_MSG.get(user_id)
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
    FOREST_MSG[user_id] = (chat_id, sent.message_id)


# ───────── чистые функции (тестируются в smoke) ─────────

def forest_boar_hit(counter_before: int, roll_1toN: int) -> bool:
    """Встреча ли это с кабаном.

    counter_before — число спокойных попыток подряд с последней встречи;
    roll_1toN — бросок 1..N. Встреча, если подряд было N-1 спокойных попыток
    (гарантия на N-й) либо бросок выпал 1 (шанс 1/N).
    """
    if counter_before >= FOREST_BOAR_PITY_TARGET - 1:
        return True
    return roll_1toN == 1


def roll_boar_loot(r: float, loot_pct: float = 0) -> str:
    """Добыча за победу над кабаном по броску r в [0, 100) (пустая строка — ничего).
    loot_pct — бонус к шансу дропа (достижение «Зверь Севера»).
    """
    acc = 0
    for name, chance in FOREST_BOAR_LOOT:
        sc = chance * (1 + loot_pct / 100.0) if loot_pct else chance
        acc += sc
        if r < acc:
            return name
    return ""


def pick_forest_berry(pool_rows, r: float, rare_bonus: float = 0):
    """Ягода по броску r в [0, 100) по шансам пула в процентах (остаток — пусто).

    rare_bonus — процент от «Собирателя ягод»: шанс редких ягод (всё, кроме черники и
    медведя) растёт на rare_bonus% относительно себя; прибавка берётся у черники, так что
    сумма шансов не меняется. Без черники в пуле (опушка) бонус не действует.
    """
    from database.db import BEAR_REF
    blueberry = next((row for row in pool_rows if row['name'] == config.FOREST_BERRY_BLUEBERRY), None)
    bonus = float(rare_bonus or 0) if blueberry is not None else 0.0
    acc = 0.0
    for row in pool_rows:
        w = float(row['chance'] or 0)
        if row is blueberry:
            w = max(0.0, w - sum(float(x['chance'] or 0) for x in pool_rows
                                 if x['ref'] != BEAR_REF and x is not blueberry) * bonus / 100.0)
        elif row['ref'] != BEAR_REF:
            w += w * bonus / 100.0
        acc += w
        if r < acc:
            return row
    return None


FOREST_EMPTY_BY_AREA = {"clearing": 0}


def pick_forest_mushroom(pool_rows, r: float, rarity_bonus: float = 0, empty_chance: float = FOREST_EMPTY_CHANCE):
    """Гриб по броску r в [0, 100): FOREST_EMPTY_CHANCE % — пусто, остальное —
    шансы пула. Возвращает строку пула или None.

    Шансы пула — это ВЕСА, а не готовые проценты: они нормируются на свою сумму.
    Поэтому «находка» всегда ровно 100 − FOREST_EMPTY_CHANCE (сейчас 90%), а правка
    веса в админке не обрезает хвост пула и не ломает итог. До нормировки сумма
    весов жёстко складывалась с «пусто» в 100, и грибы из конца списка переставали
    выпадать, если админ завышал веса.

    rarity_bonus — процент от достижения «Тихий охотник»: сжимает окно «пусто»
    и раскрывает его на шансы пула.
    """
    eff_empty = max(0.0, float(empty_chance) * (100 - rarity_bonus) / 100)
    if r < eff_empty:
        return None
    total = sum(int(row['chance'] or 0) for row in pool_rows)
    if total <= 0:
        return None
    acc = eff_empty
    for row in pool_rows:
        acc += int(row['chance'] or 0) * (100.0 - eff_empty) / total
        if r < acc:
            return row
    return None


def _largest_remainder(parts: dict, total: int) -> dict:
    from utils.gather_bag import largest_remainder
    return largest_remainder(parts, total)


def forest_mushroom_bag_comp(pool_rows, empty_pct: float, rarity_bonus: float = 0) -> dict:
    """Состав мешка грибов зоны: те же веса, что в pick_forest_mushroom, в карточках."""
    from config import GATHER_BAG_SIZE
    scale = GATHER_BAG_SIZE / 100
    total = sum(int(r['chance'] or 0) for r in pool_rows)
    if total <= 0:
        return {"none": GATHER_BAG_SIZE}
    eff_empty = max(0.0, float(empty_pct) * (100 - rarity_bonus) / 100)
    parts = {"none": eff_empty * scale}
    for r in pool_rows:
        parts[f"m:{r['item_id']}"] = int(r['chance'] or 0) * (100.0 - eff_empty) / total * scale
    return _largest_remainder(parts, GATHER_BAG_SIZE)


def forest_berry_bag_comp(pool_rows, rare_bonus: float = 0) -> dict:
    """Состав мешка ягод зоны: те же веса и бонус «Собирателя», что в pick_forest_berry."""
    from config import GATHER_BAG_SIZE
    from database.db import BEAR_REF
    scale = GATHER_BAG_SIZE / 100
    blueberry = next((r for r in pool_rows if r['name'] == config.FOREST_BERRY_BLUEBERRY), None)
    bonus = float(rare_bonus or 0) if blueberry is not None else 0.0
    parts = {}
    for r in pool_rows:
        w = float(r['chance'] or 0)
        if r is blueberry:
            w = max(0.0, w - sum(float(x['chance'] or 0) for x in pool_rows
                                 if x['ref'] != BEAR_REF and x is not blueberry) * bonus / 100.0)
        elif r['ref'] != BEAR_REF:
            w += w * bonus / 100.0
        parts[f"b:{r['ref']}"] = w * scale
    if sum(parts.values()) > GATHER_BAG_SIZE:
        k = GATHER_BAG_SIZE / sum(parts.values())
        parts = {key: v * k for key, v in parts.items()}
    parts["none"] = GATHER_BAG_SIZE - sum(parts.values())
    return _largest_remainder(parts, GATHER_BAG_SIZE)


# ───────── зоны леса: опушка и лесная поляна ─────────

async def _open_zone_window(callback: CallbackQuery, area: str):
    """Новое окно леса на зоне area (новый токен — старые кнопки устаревают)."""
    await callback.answer()

    if await get_active_run(callback.from_user.id):
        where = _LT("forest.where.glade" if area == FOREST_HOME_AREA else "forest.where.clearing")
        await callback.message.answer(
            _LT("forest.dungeon_block", where=where)
        )
        return

    token = _new_token()
    FOREST_TOKEN[callback.from_user.id] = token
    await _show_area(callback, area)


async def forest_menu_cb(callback: CallbackQuery):
    """Вход из города в лес (location:enter:forest) — открываем опушку."""
    await _open_zone_window(callback, FOREST_HOME_AREA)


async def forest_clearing_back(callback: CallbackQuery):
    """Возврат из Лесозаготовки — на прогалину, откуда туда входили."""
    await _open_zone_window(callback, "clearing")


async def _area_allowed(area: str, user_id: int) -> bool:
    """Может ли игрок зайти в зону (открыта ли она и допущены ли туристы)."""
    zone = await get_forest_zone(area)
    if not zone.get("enabled"):
        return False
    if await user_is_tourist(user_id):
        return bool(zone.get("allow_tourists"))
    return True


async def _show_area(callback: CallbackQuery, area: str, prefix: str = ""):
    """Экран зоны леса: описание, цена поиска, кнопки перехода и поиска."""
    if area not in FOREST_AREAS:
        area = FOREST_HOME_AREA
    token = FOREST_TOKEN.get(callback.from_user.id, "")
    zone = await get_forest_zone(area)
    emoji = FOREST_AREA_EMOJI[area]
    title = (zone.get("title") or FOREST_AREA_NAME[area]).upper()
    ap_cost = await _forest_ap(callback.from_user.id, zone)

    # Зона выключена админом.
    if not zone.get("enabled"):
        text = _LT("forest.zone.head", prefix=prefix, emoji=emoji, title=title,
                   body=_LT("forest.zone.closed"))
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=_LT("forest.btn.to_glade", emoji=FOREST_AREA_EMOJI["glade"]),
                                  callback_data=f"forest:area:{token}:glade")],
            [InlineKeyboardButton(text=_LT("forest.btn.city"), callback_data="city:menu")],
        ])
        await _glade_paint(callback, text=text, kb=kb, area=area)
        return

    # Турист в зоне без туристов.
    if await user_is_tourist(callback.from_user.id) and not zone.get("allow_tourists"):
        text = _LT("forest.zone.head", prefix=prefix, emoji=emoji, title=title,
                   body=_LT(AREA_DENY_TEXT.get(area, "forest.deny.default"))
                   + "\n\n" + _LT("forest.tourist_safe"))
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=_LT("forest.btn.to_glade", emoji=FOREST_AREA_EMOJI["glade"]),
                                  callback_data=f"forest:area:{token}:glade")],
            [InlineKeyboardButton(text=_LT("forest.btn.city"), callback_data="city:menu")],
        ])
        await _glade_paint(callback, text=text, kb=kb, area=area)
        return

    user = await get_user(callback.from_user.id) or {}
    ap = user.get('ap', 0) or 0
    ap_max = user.get('ap_max', ap) or ap
    ap_line = _LT("forest.ap_line", ap=ap, ap_max=ap_max)
    if ap < ap_cost:
        ap_line += _LT("forest.ap_short", cost=ap_cost)

    limit = await _treasury_limit()
    if area == "glade":
        desc = _LT("forest.zone.glade_desc")
    else:
        boar_line = ""
        if zone.get("boar_enabled"):
            boar = await _boar()
            every = int(zone.get("boar_every") or 0) or int((boar or {}).get("pity_target") or 0)
            chance = int(zone.get("boar_chance") or 0) or float((boar or {}).get("chance") or 0)
            parts = []
            if chance:
                parts.append(_LT("forest.zone.boar_chance", chance=f"{chance:g}"))
            if every:
                parts.append(_LT("forest.zone.boar_every", every=every))
            if parts:
                boar_line = _LT("forest.zone.beasts", parts=", ".join(parts))
        desc = _LT("forest.zone.clearing_desc") + (f"\n\n{boar_line}" if boar_line else "")

    text = _LT("forest.zone.head", prefix=prefix, emoji=emoji, title=title,
               body=_LT("forest.zone.screen", desc=desc, ap_line=ap_line,
                        cost=ap_cost, limit=limit))
    await _glade_paint(callback, text=text, kb=await _area_markup(token, area), area=area)


async def _treasury_limit() -> int:
    """Суточный лимит выкупа грибов казной (из настроек леса)."""
    stored = await get_forest_setting("sold_daily_limit", FOREST_SOLD_DAILY_LIMIT)
    try:
        return max(0, int(stored))
    except (TypeError, ValueError):
        return FOREST_SOLD_DAILY_LIMIT


@router.callback_query(F.data.regexp(r"^forest:area:\d+:(glade|clearing)$"))
async def forest_area_switch(callback: CallbackQuery):
    """Переход между зонами леса: опушка ⇄ лесная поляна."""
    await callback.answer()
    if not await _forest_ok(callback):
        return
    area = callback.data.split(":")[3]
    if not await _area_allowed(area, callback.from_user.id):
        zone = await get_forest_zone(area)
        if not zone.get("enabled"):
            await callback.answer(_LT("forest.alert.closed"), show_alert=True)
        else:
            await callback.answer(_LT("forest.alert.tourist"), show_alert=True)
        return
    await _show_area(callback, area)


async def _area_markup(token: str, area: str):
    """Кнопки зоны: поиск грибов, переход в другую зону, город.

    На Лесной поляне (v0.37.0) дополнительно открывается Лесозаготовка —
    вход кнопкой в отдельное окно рубки деревьев.
    """
    rows = [[InlineKeyboardButton(
        text=_LT("forest.btn.cast", emoji=FOREST_AREA_EMOJI[area]),
        callback_data=f"forest:cast:{token}:{area}")],
        [InlineKeyboardButton(
            text=_LT("forest.btn.berry"),
            callback_data=f"forest:berry:{token}:{area}")]]
    other = "clearing" if area == "glade" else "glade"
    if await _zone_open(other):
        rows.append([InlineKeyboardButton(
            text=(f"{FOREST_AREA_EMOJI[other]} "
                  + (_LT("forest.btn.deeper") if other == "clearing" else _LT("forest.btn.to_glade_plain"))),
            callback_data=f"forest:area:{token}:{other}")])
    if area == "clearing":
        rows.append([InlineKeyboardButton(text=_LT("forest.btn.log"),
                                          callback_data="logsite:enter")])
    rows.append([InlineKeyboardButton(text=_LT("forest.btn.city"), callback_data="city:menu")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def _zone_open(area: str) -> bool:
    """Открыта ли зона (и пускает ли туристов, если смотрим для туриста)."""
    zone = await get_forest_zone(area)
    return bool(zone.get("enabled"))


async def _show_glade(callback: CallbackQuery, prefix: str = ""):
    """Совместимость со старыми вызовами: показывает опушку."""
    await _show_area(callback, FOREST_HOME_AREA, prefix)


def _glade_markup(token: str, area: str = "glade"):
    """Кнопки зоны (совместимый вызов без зоны = опушка)."""
    return _simple_markup(token, area)


FOREST_ORIGIN: dict = {}  # user_id -> "berry" | "mushroom": с чего начался бой со зверем


async def _result_markup(token: str, area: str = "glade", user_id: int = None):
    """Кнопки после находки/боя: ягоды, грибы, другая зона, лесозаготовка, город.

    Одинаковый набор после грибов и ягод: раньше после грибов не было ягод и
    перехода в другую зону, и с прогалины кнопки вели только в город.
    """
    return await _area_markup(token, area)


def _simple_markup(token: str, area: str = "glade"):
    emoji = FOREST_AREA_EMOJI.get(area, "🌲")
    rows = [
        [InlineKeyboardButton(text=_LT("forest.btn.again", emoji=emoji), callback_data=f"forest:cast:{token}:{area}")],
    ]
    if area == "clearing":
        rows.append([InlineKeyboardButton(text=_LT("forest.btn.log"),
                                          callback_data="logsite:enter")])
    rows.append([InlineKeyboardButton(text=_LT("forest.btn.city"), callback_data="city:menu")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


# ───────── поиск грибов ─────────

@router.callback_query(F.data.regexp(r"^forest:cast:\d+(?::(glade|clearing))?$"))
async def forest_cast(callback: CallbackQuery):
    if not await _forest_ok(callback):
        return
    user_id = callback.from_user.id
    parts = callback.data.split(":")
    area = parts[3] if len(parts) > 3 and parts[3] in FOREST_AREAS else FOREST_HOME_AREA

    # Туристам опушка открыта (если разрешена админом), поляна — никогда.
    if not await _area_allowed(area, user_id):
        zone = await get_forest_zone(area)
        if not zone.get("enabled"):
            await callback.answer(_LT("forest.alert.closed"), show_alert=True)
        else:
            await callback.answer(_LT("forest.alert.tourist"), show_alert=True)
        await _show_area(callback, area)
        return

    if user_id in FOREST_CASTING:
        await callback.answer(_LT("forest.alert.busy_mush"), show_alert=True)
        return

    FOREST_CASTING.add(user_id)
    try:
        if await get_active_run(user_id):
            await callback.answer(_LT("forest.alert.dungeon"), show_alert=True)
            return

        user = await get_user(user_id)
        if not user:
            await callback.answer(_LT("forest.alert.no_start"), show_alert=True)
            return

        zone = await get_forest_zone(area)
        ap_cost = await _forest_ap(user_id, zone)
        area_emoji = FOREST_AREA_EMOJI[area]
        area_name = (zone.get("title") or FOREST_AREA_NAME[area]).lower()

        if not await remove_ap(user_id, ap_cost, reason=f"поиск грибов ({area_name})"):
            await _show_area(callback, area)
            return

        delay = random.randint(*FOREST_RESULT_DELAY)
        cast_text = _LT("forest.cast.glade" if area == "glade" else "forest.cast.clearing",
                        emoji=area_emoji, delay=delay)
        await _glade_paint(callback, text=cast_text, kb=None, area=area)
        await log_activity(user_id, "forest", f"Поиск грибов: {area_name} ({ap_cost} ОД)")
        await asyncio.sleep(delay)

        # ── встреча со зверем: только в зонах, где звери включены (v0.18.18) ──
        # Кабана разыгрываем первым — по его шансу и счётчику-гарантии. Если не
        # выпал, бросаем остальных зверей леса (волк и т.п.). У волка свой
        # счётчик-гарантия: не реже, чем раз в FOREST_WOLF_PITY_TARGET поисков.
        beast = None
        if zone.get("boar_enabled"):
            boar = await _boar()
            counter_before = await get_forest_boar_attempts(user_id)
            wolf_before = await get_forest_wolf_attempts(user_id)
            if boar:
                # Шанс и гарантия: настройки зоны перекрывают карточку врага, если заданы.
                chance = float(zone.get("boar_chance") or 0) or float(boar.get('chance') or 0)
                pity = int(zone.get("boar_every") or 0) or int(boar.get('pity_target') or 0)
                if enemy_encounter_hit(chance, random.random() * 100, counter_before, pity):
                    beast = boar
            if beast is None:
                beast = await _roll_extra_beast(user_id)
        if beast:
            # У каждого зверя своя гарантия: встретили — обнуляем его счётчик,
            # а счётчик другого зверя двигаем вперёд (тот так и не встретился).
            if beast.get('key') == 'boar':
                await reset_forest_boar_counter(user_id)
                await set_forest_wolf_attempts(user_id, wolf_before + 1)
            else:
                await set_forest_boar_attempts(user_id, counter_before + 1)
                await reset_forest_wolf_counter(user_id)
            FOREST_ORIGIN[user_id] = "mushroom"
            await _forest_beast_fight(callback, user_id, area, beast)
            return

        # Счётчики гарантии растут только там, где звери вообще есть.
        if zone.get("boar_enabled"):
            await set_forest_boar_attempts(user_id, counter_before + 1)
            await set_forest_wolf_attempts(user_id, wolf_before + 1)

        # ── выбор гриба из пула ЗОНЫ ──
        pool = await get_forest_mushroom_pool(area)
        from database.db import tree_collect_allowed, draw_gather_card
        allowed_pool = []
        for _row in pool:
            _it = await get_item(_row['item_id'])
            if _it and (_it['name'] not in config.FIRE_DONATION_ONLY
                        or await tree_collect_allowed(user_id, _it['name'])):
                allowed_pool.append(_row)
        pool = allowed_pool
        rarity_pct = await get_achievement_bonus(user_id, "mushrooms", "rarity_pct")
        comp = forest_mushroom_bag_comp(pool, FOREST_EMPTY_BY_AREA.get(area, FOREST_EMPTY_CHANCE), rarity_pct)
        card = await draw_gather_card(user_id, f"forest_{area}_mush", comp)
        row = next((r for r in pool if card == f"m:{r['item_id']}"), None)
        fresh = await get_user(user_id) or {}
        _ap = fresh.get('ap', 0) or 0
        _ap_max = fresh.get('ap_max', _ap) or _ap
        ap_line = _LT("forest.ap_line", ap=_ap, ap_max=_ap_max)
        if _ap < ap_cost:
            ap_line += _LT("forest.ap_next_short", cost=ap_cost)
        else:
            ap_line += _LT("forest.ap_next_ok")
        ap_block = f"\n\n{ap_line}"
        head = f"{area_emoji} {FOREST_AREA_NAME[area]}"
        result_kb = await _result_markup(FOREST_TOKEN.get(user_id, ""), area, user_id)

        if row is None:
            text = _LT("forest.mush.empty", head=head) + ap_block
            await _glade_paint(callback, text=text, kb=result_kb, area=area)
            return

        item = await get_item(row['item_id'])
        if not item:
            text = _LT("forest.mush.lost", head=head) + ap_block
            await _glade_paint(callback, text=text, kb=result_kb, area=area)
            return

        await add_inventory_item(user_id, item['id'], 1)
        from database.db import tree_record_collect
        await tree_record_collect(user_id, item['name'])
        await log_activity(user_id, "forest", f"Нашёл «{item['name']}» ({area_name})")
        await bump_achievement(user_id, "mushrooms", 1)
        kind_label = _LT("forest.mush.toxic") if (row.get('kind') or 'edible') == "toxic" else "🍄"
        sell_line = ""
        if item['sell_price'] > 0:
            sell_line = _LT("forest.mush.sell", price=item['sell_price'],
                            money=plural_nordmark(item['sell_price']))
        heal_line = ""
        if item['heal'] and item['heal'] > 0:
            heal_line = _LT("forest.mush.heal", heal=item['heal'])
        from config import ACTIVITY_XP_FOREST_FIND
        from utils.activity_xp import activity_xp_line
        xp = await activity_xp_line(user_id, ACTIVITY_XP_FOREST_FIND, light=True)
        text = _LT("forest.mush.found", head=head, kind=kind_label, name=item['name'],
                   heal_line=heal_line, sell_line=sell_line) + ap_block + xp
        if row.get('photo_file_id'):
            await _paint(callback, text=text, photo_id=row['photo_file_id'], kb=result_kb)
            return
        local_photo = item_local_photo(item['name'])
        if local_photo:
            await _paint(callback, text=text, media_path=local_photo, kb=result_kb)
            return
        await _glade_paint(callback, text=text, kb=result_kb, area=area)
    finally:
        FOREST_CASTING.discard(user_id)


async def _forest_beast_fight(callback, user_id: int, area: str, beast: dict) -> None:
    """Начало боя с лесным зверем (кабан, волк, медведь): общая сборка боевого состояния."""
    from utils.combat_model import pilot_combat_stats
    stats = await pilot_combat_stats(user_id)
    player_hp = stats['hp_max']
    token = FOREST_TOKEN.get(user_id, "")
    FOREST_BATTLE[user_id] = {
        "token": token,
        "area": area,
        "player_hp": player_hp,
        "player_hp_max": player_hp,
        "boar_hp": int(beast.get('hp') or FOREST_BOAR_HP),
        "boar_hp_max": int(beast.get('hp') or FOREST_BOAR_HP),
        "player_hp_start": player_hp,
        "boar_hp_start": int(beast.get('hp') or FOREST_BOAR_HP),
        "dealt": 0,
        "taken": 0,
        "boar_name": beast.get('name') or "Дикий кабан",
        "beast_key": beast.get('key') or "boar",
        "is_white_wolf": beast.get('key') == 'white_wolf',
        "emoji": _beast_emoji(beast),
        "dodge": float(beast.get('dodge') or beast.get('dodge_chance') or 0),
        "armor": int(beast.get('armor') or 0),
        "crit_chance": int(beast.get('crit_chance') or 0),
        "crit_mult": float(beast.get('crit_mult') or 1.5),
        "dmg_min": int(beast.get('dmg_min') or FOREST_BOAR_DMG[0]),
        "dmg_max": int(beast.get('dmg_max') or FOREST_BOAR_DMG[1]),
        "loss_ap": int(beast.get('loss_ap') or FOREST_BOAR_LOSS_AP),
        # v0.38.0: эффекты при ударе (кровотечение волка и др.) —
        # единая система: JSON со строки зверя, активные — в on_hit.
        "on_hit_effects": onhit.parse_on_hit_effects(beast.get('on_hit_effects')),
        "boar": beast,
        "round": 1,
    }
    onhit.register(user_id, FOREST_BATTLE[user_id])
    await _show_battle(callback)


async def _berry_markup(token: str, area: str):
    """Кнопки после поиска ягод — тот же набор, что и после грибов (см. _result_markup)."""
    return await _area_markup(token, area)


@router.callback_query(F.data.regexp(r"^forest:berry:\d+:(glade|clearing)$"))
async def forest_berry(callback: CallbackQuery):
    """Поиск ягод: горсть черники/малины/земляники; на прогалине — встреча с медведем.

    Отдельно от грибов: свой исход (FOREST_BERRY_TABLE), та же стоимость ОД зоны.
    """
    if not await _forest_ok(callback):
        return
    user_id = callback.from_user.id
    area = callback.data.split(":")[3]
    if not await _area_allowed(area, user_id):
        await callback.answer(_LT("forest.alert.tourist"), show_alert=True)
        await _show_area(callback, area)
        return
    if user_id in FOREST_CASTING:
        await callback.answer(_LT("forest.alert.busy_any"), show_alert=True)
        return

    FOREST_CASTING.add(user_id)
    try:
        if await get_active_run(user_id):
            await callback.answer(_LT("forest.alert.dungeon"), show_alert=True)
            return
        if not await get_user(user_id):
            await callback.answer(_LT("forest.alert.no_start"), show_alert=True)
            return

        zone = await get_forest_zone(area)
        ap_cost = await _forest_ap(user_id, zone)
        area_name = (zone.get("title") or FOREST_AREA_NAME[area]).lower()
        head = f"{FOREST_AREA_EMOJI[area]} {FOREST_AREA_NAME[area]}"
        if not await remove_ap(user_id, ap_cost, reason=f"поиск ягод ({area_name})"):
            await _show_area(callback, area)
            return

        delay = random.randint(*FOREST_RESULT_DELAY)
        await _glade_paint(
            callback,
            text=_LT("forest.berry.wait", head=head, delay=delay),
            kb=None, area=area)
        await log_activity(user_id, "forest", f"Поиск ягод: {area_name} ({ap_cost} ОД)")
        await asyncio.sleep(delay)

        from database.db import get_berry_pool_now, BEAR_REF, draw_gather_card
        rare_pct = await get_achievement_bonus(user_id, "berries", "rarity_pct")
        berry_pool = await get_berry_pool_now(area)
        card = await draw_gather_card(user_id, f"forest_{area}_berry",
                                      forest_berry_bag_comp(berry_pool, rare_pct))
        row = next((r for r in berry_pool if card == f"b:{r['ref']}"), None)
        outcome = None if row is None else ("bear" if row['ref'] == BEAR_REF else row['name'])

        token = FOREST_TOKEN.get(user_id, "")
        fresh = await get_user(user_id) or {}
        ap_now = int(fresh.get('ap', 0) or 0)
        ap_line = "\n\n" + _LT("forest.ap_line", ap=ap_now, ap_max=int(fresh.get('ap_max', ap_now) or ap_now))

        if outcome == "bear":
            bear = await get_source_enemy_by_key("forest", "bear")
            if bear and bear.get('enabled'):
                FOREST_ORIGIN[user_id] = "berry"
                await _forest_beast_fight(callback, user_id, area, dict(bear))
                return
            # Медведь выключен: исход без встречи — как пустая поляна.
            outcome = None

        if outcome in config.FIRE_DONATION_ONLY:
            from database.db import tree_collect_allowed
            if not await tree_collect_allowed(user_id, outcome):
                outcome = None  # нужное количество уже добыто — не выпадает
        if outcome is None:
            await _glade_paint(
                callback,
                text=_LT("forest.berry.empty", head=head) + ap_line,
                kb=await _berry_markup(token, area), area=area)
            return

        item = await get_item_by_name(outcome)
        if not item:
            await _glade_paint(
                callback,
                text=_LT("forest.berry.lost", head=head) + ap_line,
                kb=await _berry_markup(token, area), area=area)
            return
        await add_inventory_item(user_id, item['id'], 1)
        await bump_achievement(user_id, "berries", 1)
        from database.db import tree_record_collect
        await tree_record_collect(user_id, item['name'])
        await log_activity(user_id, "forest", f"Собрал «{item['name']}» ({area_name})")
        from config import ACTIVITY_XP_FOREST_FIND
        from utils.activity_xp import activity_xp_line
        xp = await activity_xp_line(user_id, ACTIVITY_XP_FOREST_FIND, light=True)
        await _glade_paint(
            callback,
            text=_LT("forest.berry.got", head=head, name=item['name'])
                 + ap_line + xp,
            kb=await _berry_markup(token, area), area=area)
    finally:
        FOREST_CASTING.discard(user_id)


# ───────── бой с кабаном ─────────

def _hp_bar(hp: int, hp_max: int) -> str:
    hp = max(0, int(hp))
    hp_max = max(1, int(hp_max))
    filled = round(10 * hp / hp_max)
    return "█" * filled + "░" * (10 - filled)


def _boar_fallback() -> dict:
    """Параметры кабана из конфига — если строки в БД ещё нет (или враг выключен).

    Нужно, чтобы лес работал и до сида forest_enemies, и если админ выключил
    кабана (enabled=0) — тогда встреча просто не случается."""
    return {
        "id": 0,
        "name": "Дикий кабан",
        "hp": FOREST_BOAR_HP,
        "dmg_min": FOREST_BOAR_DMG[0],
        "dmg_max": FOREST_BOAR_DMG[1],
        "dodge": FOREST_BOAR_DODGE,
        "armor": 0,
        "loss_ap": FOREST_BOAR_LOSS_AP,
        "chance": round(100 / FOREST_BOAR_PITY_TARGET, 2),
        "pity_target": FOREST_BOAR_PITY_TARGET,
        "photo_key": "city/forest_boar",
        "enabled": 1,
    }


async def _boar() -> dict | None:
    """Кабан из БД (админ может править HP/урон/шанс/дропы) или None, если выключен."""
    row = await get_source_enemy_by_key("forest", "boar")
    if not row:
        return _boar_fallback()
    if not row.get('enabled'):
        return None
    return dict(row)


async def _roll_extra_beast(user_id: int = None, exclude_key: str = "boar") -> dict | None:
    """Второй зверь леса (Белый Волк Севера и другие, кроме кабана).

    Бросаем каждого включённого зверя леса отдельно (по его chance из БД):
    первый сработавший — встреча. Кабан сюда не входит: у него своя логика с
    счётчиком-гарантией, которую разыгрываем раньше. У зверя может быть своя
    гарантия (pity_target): Белый Волк обеспечен не реже, чем раз в 36 поисков —
    его счётчик отдельный от кабаньего. Пока на пилоте активно благословение
    волка, сам волк не встречается (ждём окончания суточного баффа).
    """
    from utils.states import get_state_info, is_blessed
    blessed = False
    if user_id:
        try:
            info = await get_state_info(user_id)
            blessed = is_blessed(info['names'])
        except Exception:
            blessed = False
    for row in await get_source_enemies("forest", enabled_only=True):
        if row.get('key') == exclude_key:
            continue
        # Белый Волк Севера не приходит к тому, кто уже под его благословением.
        if blessed and row.get('key') == 'white_wolf':
            continue
        chance = float(row.get('chance') or 0)
        if chance <= 0:
            continue
        pity = int(row.get('pity_target') or 0)
        attempts = await get_forest_wolf_attempts(user_id) if (pity > 0 and user_id) else 0
        if enemy_encounter_hit(chance, random.random() * 100, attempts, pity):
            return dict(row)
    return None


def roll_bear_loot(r: float, loot_pct: float = 0) -> str:
    """Добыча за победу над медведем: один бросок по FOREST_BEAR_LOOT (пустая строка — ничего)."""
    acc = 0
    for name, chance in config.FOREST_BEAR_LOOT:
        sc = chance * (1 + loot_pct / 100.0) if loot_pct else chance
        acc += sc
        if r < acc:
            return name
    return ""


async def _roll_boar_loot_items(boar: dict, user_id: int) -> list:
    """Добыча из кабана: список названий предметов (может быть пустым).

    Каждый дроп бросается независимо, поэтому шкура и клык достижимы,
    а не «затеняются» мясом. Нет дропов в БД — запасной вариант из конфига.
    Медведь — один бросок по таблице: мясо и шкура делят карточки, часть — пусто.
    """
    loot_pct = await get_achievement_bonus(user_id, "hunter", "loot_pct")
    if boar.get('key') == 'bear':
        name = roll_bear_loot(random.random() * 100, loot_pct)
        return [name] if name else []
    if boar.get('id'):
        drops = await get_source_enemy_drops("forest", boar['id'])
        if drops:
            names = []
            for d in roll_enemy_drops(drops, loot_bonus_pct=loot_pct):
                item = await get_item(d.get('item_id'))
                if item:
                    names.append(item['name'])
            return names
    name = roll_boar_loot(random.random() * 100, loot_pct)
    return [name] if name else []


def white_wolf_after_hit(hp: int, damage: int, autowin_hp: int) -> tuple:
    """HP Белого Волка Севера после удара пилота и флаг авто-победы.

    Волка нельзя убить: HP не опускается ниже 1. Если остаток HP <= autowin_hp,
    волк ярится и побеждает следующим ударом (второй элемент кортежа True).
    """
    hp = max(1, int(hp) - int(damage))
    return hp, hp <= int(autowin_hp)


def _battle_markup(token: str, potions: list = ()):
    rows = [
        [InlineKeyboardButton(text=_LT("forest.btn.hit"), callback_data=f"forest:battle:hit:{token}")],
    ]
    for slot, row in potions:
        rows.append([InlineKeyboardButton(
            text=f"🧪 {row['name']} ×{row['quantity']}",
            callback_data=f"forest:battle:potion:{slot}:{token}")])
    rows.append([InlineKeyboardButton(text=_LT("forest.btn.flee"), callback_data=f"forest:battle:flee:{token}")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def _show_battle(callback: CallbackQuery, prefix: str = ""):
    battle = FOREST_BATTLE.get(callback.from_user.id)
    if not battle:
        await _show_area(callback, FOREST_HOME_AREA, prefix=_LT("forest.battle.lost"))
        return
    player_hp = battle['player_hp']
    boar_hp = battle['boar_hp']
    boar_hp_max = battle.get('boar_hp_max') or battle['boar_hp']
    boar_name = battle.get('boar_name') or "Дикий кабан"
    emoji = battle.get('emoji') or "🐗"
    effects_line = onhit.active_line(battle)
    effects_line = f"\n{effects_line}" if effects_line else ""
    text = (
        f"{prefix}{emoji} {boar_name.upper()}\n\n"
        + _LT("forest.battle.intro") + "\n\n"
        + f"{emoji} {_LT('forest.battle.beast_hp')} {_hp_bar(boar_hp, boar_hp_max)} {max(0, boar_hp)}/{boar_hp_max}\n"
        + f"🧑 {_LT('forest.battle.you_hp')} {_hp_bar(player_hp, battle['player_hp_max'])} "
        + f"{max(0, player_hp)}/{battle['player_hp_max']}{effects_line}\n\n"
        + _LT("forest.battle.round", round=battle['round'])
    )
    potions = await get_equipment_slot_items(callback.from_user.id)
    await _boar_paint(callback, text=text,
                 kb=_battle_markup(battle['token'], potions))


async def _log_forest_fight(user_id, battle: dict, outcome: str, loot: str | None = None):
    await log_combat_fight(
        user_id=user_id, source="forest", outcome=outcome,
        enemy_key=battle.get('beast_key') or "boar", enemy_name=battle.get('boar_name'),
        rounds=int(battle.get('round') or 0),
        pilot_hp_start=battle.get('player_hp_start'),
        pilot_hp_end=max(0, int(battle.get('player_hp') or 0)),
        enemy_hp_start=battle.get('boar_hp_start'),
        enemy_hp_end=max(0, int(battle.get('boar_hp') or 0)),
        dmg_dealt=battle.get('dealt', 0), dmg_taken=battle.get('taken', 0),
        loot=loot)


async def _white_wolf_defeat(callback, user_id, battle, *, big: bool, prefix: str = ""):
    """Поражение от Белого Волка Севера: пилот теряет ОД и получает благословение.

    big=True — волк «ярится» при HP <= AUTOWIN и побеждает наверняка
    (Благословение Севера). big=False — обычное поражение по HP пилота или от
    кровотечения (Внимание Севера). Добычи нет, только суточный бафф.
    """
    from utils.states import apply_state_to
    battle_area = battle.get('area') or FOREST_HOME_AREA
    FOREST_BATTLE.pop(user_id, None)
    onhit.unregister(user_id)
    await _log_forest_fight(user_id, battle, "loss" if big else "death")
    removed = await remove_ap_or_floor(
        user_id, int(battle.get('loss_ap') or FOREST_WHITE_WOLF_LOSS_AP))
    emoji = battle.get('emoji') or "🐺"
    if big:
        state_key = FOREST_WHITE_WOLF_BIG_BLESSING
        bless_line = _LT("forest.ww.bless_big")
        log_tail = "Благословение Севера"
    else:
        state_key = FOREST_WHITE_WOLF_SMALL_BLESSING
        bless_line = _LT("forest.ww.bless_small")
        log_tail = "Внимание Севера"
    await apply_state_to(user_id, state_key, caused_by=user_id,
                         reason="Белый Волк Севера")
    await log_activity(user_id, "forest",
                       f"Поражение от Белого Волка Севера (−{removed} ОД), {log_tail}")
    text = (
        _LT("forest.ww.title", emoji=emoji) + "\n\n"
        + prefix
        + _LT("forest.ww.defeat")
        + f"{bless_line}\n\n"
        + _LT("forest.ww.tail", removed=removed)
    )
    await _glade_paint(callback, text=text,
                       kb=await _result_markup(FOREST_TOKEN.get(user_id, ""), battle_area, user_id),
                       area=battle_area)


@router.callback_query(F.data.regexp(r"^forest:battle:hit:\d+$"))
async def forest_battle_hit(callback: CallbackQuery):
    if not await _forest_ok(callback):
        return
    user_id = callback.from_user.id
    battle = FOREST_BATTLE.get(user_id)
    if not battle:
        await _show_area(callback, FOREST_HOME_AREA, prefix=_LT("forest.battle.stale"))
        return
    await callback.answer()
    emoji = battle.get('emoji') or "🐗"
    is_white_wolf = bool(battle.get('is_white_wolf'))

    # DoT (кровотечение волка и др.): тикает в начале хода игрока (наложено
    # зверем на прошлом ходу; живёт до конца боя).
    dot_dmg, dot_lines = onhit.tick_dots(battle)
    dot_note = "".join(f"{line}\n\n" for line in dot_lines)
    if dot_dmg:
        hp_before_dot = battle['player_hp']
        battle['player_hp'] = max(0, battle['player_hp'] - dot_dmg)
        battle['taken'] = battle.get('taken', 0) + hp_before_dot - battle['player_hp']
        if battle['player_hp'] <= 0:
            if is_white_wolf:
                await _white_wolf_defeat(callback, user_id, battle, big=False,
                                         prefix=dot_note)
                return
            battle_area = battle.get('area') or FOREST_HOME_AREA
            FOREST_BATTLE.pop(user_id, None)
            onhit.unregister(user_id)
            await _log_forest_fight(user_id, battle, "death")
            removed = await remove_ap_or_floor(
                user_id, int(battle.get('loss_ap') or FOREST_BOAR_LOSS_AP))
            await log_activity(user_id, "forest", f"Проиграл зверю в лесу (−{removed} ОД)")
            text = (
                _LT("forest.battle.title", emoji=emoji) + "\n\n"
                + dot_note
                + _LT("forest.battle.bled", removed=removed)
            )
            await _glade_paint(callback, text=text,
                         kb=await _result_markup(FOREST_TOKEN.get(user_id, ""), battle_area, user_id),
                         area=battle_area)
            return

    # Ачивка «Эликсиры» lvl4: пассивная регенерация в начале хода игрока.
    ach_regen = await get_achievement_bonus(user_id, "elixir", "regen_hp")
    regen_note = ""
    if ach_regen > 0 and battle['player_hp'] < battle['player_hp_max']:
        heal = min(battle['player_hp_max'] - battle['player_hp'], ach_regen)
        if heal > 0:
            battle['player_hp'] += heal
            regen_note = _LT("forest.regen", heal=heal)

    # Твой удар: считается от ТВОЕГО оружия, наград и состояний.
    # Зверь может увернуться; его броня поглощает часть урона.
    from utils.combat_model import pilot_combat_stats, roll_pilot_damage
    stats = await pilot_combat_stats(user_id, onhit.battle_state_keys(battle))
    enemy = {
        'dodge': battle.get('dodge') or 0,
        'armor': battle.get('armor') or 0,
        'crit_chance': battle.get('crit_chance') or 0,
        'crit_mult': battle.get('crit_mult') or 1.5,
    }
    res = roll_pilot_damage(stats, enemy)
    player_hit = res['damage']
    # Достижение «Зверь Севера»: урон по зверю в лесу прибавляется процентом.
    dmg_forest_pct = await get_achievement_bonus(user_id, "hunter", "dmg_forest")
    if dmg_forest_pct and player_hit > 0:
        player_hit = max(1, round(player_hit * (100 + dmg_forest_pct) / 100))
    prev_boar_hp = battle['boar_hp']
    battle['boar_hp'] -= player_hit
    ww_autowin = False
    if is_white_wolf:
        # Белого Волка Севера нельзя убить: HP не падает ниже 1, а низкий
        # остаток HP означает, что волк ярится и добьёт пилота следующим ударом.
        battle['boar_hp'], ww_autowin = white_wolf_after_hit(
            prev_boar_hp, player_hit, FOREST_WHITE_WOLF_AUTOWIN_HP)
    battle['dealt'] = battle.get('dealt', 0) + max(0, prev_boar_hp - max(0, battle['boar_hp']))
    if res['dodged']:
        hit_line = _LT("forest.hit.dodged")
    else:
        extra = ""
        if res['armor_blocked']:
            extra += _LT("forest.hit.armor", amount=res['armor_blocked'])
        if res['crit']:
            extra += _LT("forest.hit.crit")
        hit_line = _LT("forest.hit.hit", dmg=player_hit, extra=extra)

    # Яд из «Бутылочки» (удар попал) и DoT врага; неубиваемые не падают ниже 1 HP.
    if not res['dodged']:
        hit_line += await enemy_dots.roll_bottle_poison(user_id, battle)
    hit_line += enemy_dots.tick_enemy_dots(battle, 'boar_hp', unkillable=is_white_wolf)
    if is_white_wolf and battle['boar_hp'] <= FOREST_WHITE_WOLF_AUTOWIN_HP:
        ww_autowin = True

    # Белый Волк Севера: доведённый до AUTOWIN HP, он ярится (силы, броня и
    # здоровье словно возвращаются) и добивает пилота следующим ударом.
    if is_white_wolf and ww_autowin:
        beast_name = battle.get('boar_name') or "Белый Волк Севера"
        enrage_note = _LT("forest.ww.enrage", name=beast_name)
        await _white_wolf_defeat(callback, user_id, battle, big=True,
                                 prefix=f"{dot_note}{regen_note}{hit_line}{enrage_note}")
        return

    if battle['boar_hp'] <= 0 and not is_white_wolf:
        battle_area = battle.get('area') or FOREST_HOME_AREA
        FOREST_BATTLE.pop(user_id, None)
        onhit.unregister(user_id)
        await log_activity(user_id, "forest", "Победил зверя в лесу")
        loot_names = await _roll_boar_loot_items(battle.get('boar') or {}, user_id)
        got = []
        for loot in loot_names:
            loot_item = await get_item_by_name(loot)
            if not loot_item:
                continue
            await add_inventory_item(user_id, loot_item['id'], 1)
            await log_activity(user_id, "forest", f"Добыча: {loot}")
            got.append(loot)
        await _log_forest_fight(user_id, battle, "win", loot=json.dumps(got, ensure_ascii=False))
        await bump_achievement(user_id, "hunter", 1)
        if got:
            loot_list = "\n".join(f"• «{name}»" for name in got)
            result_line = _LT("forest.loot.got", loot=loot_list)
        elif loot_names:
            result_line = _LT("forest.loot.lost")
        else:
            result_line = _LT("forest.loot.none")
        from utils.activity_xp import beast_xp_line
        xp = await beast_xp_line(user_id, battle.get('beast_key') or "boar")
        text = (
            _LT("forest.battle.title", emoji=emoji) + "\n\n"
            + f"{dot_note}{regen_note}{hit_line}"
            + _LT("forest.battle.won")
            + result_line + xp
        )
        await _glade_paint(callback, text=text,
                     kb=await _result_markup(FOREST_TOKEN.get(user_id, ""), battle_area, user_id),
                     area=battle_area)
        return

    # Ответный удар зверя: свой диапазон урона, твоя броня поглощает часть.
    from utils.combat_model import roll_enemy_damage
    eres = roll_enemy_damage(stats, {
        'dmg_min': battle.get('dmg_min') or FOREST_BOAR_DMG[0],
        'dmg_max': battle.get('dmg_max') or FOREST_BOAR_DMG[1],
        'crit_chance': battle.get('crit_chance') or 0,
        'crit_mult': battle.get('crit_mult') or 1.5,
        'on_hit_effects': battle.get('on_hit_effects') or [],
    })
    boar_hit = eres['damage']
    if eres['dodged']:
        counter_line = _LT("forest.counter.dodged")
        boar_hit = 0
    else:
        extra = ""
        if eres['armor_blocked']:
            extra += _LT("forest.counter.armor", amount=eres['armor_blocked'])
        if eres['crit']:
            extra += _LT("forest.hit.crit")
        counter_line = _LT("forest.counter.hit", dmg=boar_hit, extra=extra)
    hp_before_counter = battle['player_hp']
    battle['player_hp'] -= boar_hit
    battle['taken'] = battle.get('taken', 0) + hp_before_counter - max(0, battle['player_hp'])
    lifesteal_line = ""
    if not eres['dodged'] and boar_hit > 0 and battle['boar_hp'] > 0:
        ls_eff = onhit.roll_lifesteal(battle.get('on_hit_effects') or [])
        if ls_eff:
            new_bhp, healed, ls_txt = onhit.apply_lifesteal_to_attacker(
                battle.get('boar_hp', 0),
                battle.get('boar_hp_max') or battle.get('boar_hp') or 1,
                boar_hit,
                ls_eff,
            )
            if healed > 0:
                battle['boar_hp'] = new_bhp
                lifesteal_line = f"{ls_txt}\n\n"
    if battle['player_hp'] <= 0:
        if is_white_wolf:
            await _white_wolf_defeat(callback, user_id, battle, big=False,
                                     prefix=f"{dot_note}{regen_note}{hit_line}{counter_line}")
            return
        battle_area = battle.get('area') or FOREST_HOME_AREA
        FOREST_BATTLE.pop(user_id, None)
        onhit.unregister(user_id)
        await _log_forest_fight(user_id, battle, "death")
        removed = await remove_ap_or_floor(user_id, int(battle.get('loss_ap') or FOREST_BOAR_LOSS_AP))
        await log_activity(user_id, "forest", f"Проиграл зверю в лесу (−{removed} ОД)")
        text = (
            _LT("forest.battle.title", emoji=emoji) + "\n\n"
            + f"{dot_note}{regen_note}{hit_line}{counter_line}"
            + _LT("forest.battle.faint")
            + _LT("forest.battle.after", where=_LT("forest.where_loc." + battle_area),
                  removed=removed)
        )
        await _glade_paint(callback, text=text,
                     kb=await _result_markup(FOREST_TOKEN.get(user_id, ""), battle_area, user_id),
                     area=battle_area)
        return

    # Эффекты при ударе (v0.38.0): кровотечение волка и всё, что админ добавит
    # в on_hit_effects зверя — единая система (наложение только если попал).
    proc_line = ""
    if not eres['dodged']:
        procs = onhit.roll_procs(battle.get('on_hit_effects') or [])
        if procs:
            proc_lines = onhit.apply_procs(user_id, battle, procs,
                                           enemy_name=battle.get('boar_name') or "Зверь")
            proc_line = "".join(f"{line}\n\n" for line in proc_lines)

    # Спад срочных эффектов (оглушение/ослепление и т.д.) в конце хода.
    round_note = "".join(f"{line}\n\n" for line in onhit.end_round(battle))

    battle['round'] += 1
    await _show_battle(
        callback,
        prefix=f"{dot_note}{regen_note}{hit_line}{counter_line}{lifesteal_line}{proc_line}{round_note}"
    )


@router.callback_query(F.data.regexp(r"^forest:battle:potion(ok)?:potion[12]:\d+$"))
async def forest_battle_potion(callback: CallbackQuery):
    """Зелье в бою со зверем: тратит ход (зверь отвечает), ОД не тратит."""
    if not await _forest_ok(callback):
        return
    user_id = callback.from_user.id
    battle = FOREST_BATTLE.get(user_id)
    if not battle:
        await _show_area(callback, FOREST_HOME_AREA, prefix=_LT("forest.battle.stale"))
        return
    parts = callback.data.split(":")
    confirmed = parts[2] == "potionok"
    slot, token = parts[3], parts[4]
    row = next((r for s, r in await get_equipment_slot_items(user_id) if s == slot), None)
    if not row:
        await callback.answer(_LT("dungeon.slot.empty"), show_alert=True)
        return
    heal = int(row['heal'] or 0)
    if heal <= 0:
        await callback.answer(_LT("cube.alert.slot_noeffect"), show_alert=True)
        return
    if not confirmed and not bp.can_heal(heal, battle['player_hp'], battle['player_hp_max']):
        await callback.answer()
        await callback.message.answer(
            _LT("potion.run.full_warn", name=row['name']),
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(
                text=_LT("potion.btn.confirm"), callback_data=f"forest:battle:potionok:{slot}:{token}")]]))
        return
    if not await remove_inventory_item(user_id, row['id'], 1):
        await callback.answer(_LT("dungeon.use.fail"), show_alert=True)
        return
    inv_after = await get_inventory_item(user_id, row['id'])
    if not inv_after or (inv_after['quantity'] or 0) <= 0:
        await clear_equipment_slot(user_id, slot)
    await callback.answer()

    healed = bp.heal_amount(heal, battle['player_hp'], battle['player_hp_max'])
    battle['player_hp'] += healed
    ap_gain = await bp.grant_water_ap(user_id, row['name'])
    potion_line = _LT("potion.used", name=row['name'], heal=healed)
    if ap_gain:
        potion_line += _LT("potion.used.ap", ap=ap_gain)
    potion_line += "\n\n"

    dot_dmg, dot_lines = onhit.tick_dots(battle)
    dot_note = "".join(f"{line}\n\n" for line in dot_lines)
    if dot_dmg:
        hp_before_dot = battle['player_hp']
        battle['player_hp'] = max(0, battle['player_hp'] - dot_dmg)
        battle['taken'] = battle.get('taken', 0) + hp_before_dot - battle['player_hp']

    from utils.combat_model import pilot_combat_stats, roll_enemy_damage
    stats = await pilot_combat_stats(user_id, onhit.battle_state_keys(battle))
    eres = roll_enemy_damage(stats, {
        'dmg_min': battle.get('dmg_min') or FOREST_BOAR_DMG[0],
        'dmg_max': battle.get('dmg_max') or FOREST_BOAR_DMG[1],
        'crit_chance': battle.get('crit_chance') or 0,
        'crit_mult': battle.get('crit_mult') or 1.5,
        'on_hit_effects': battle.get('on_hit_effects') or [],
    })
    boar_hit = 0 if eres['dodged'] else eres['damage']
    if eres['dodged']:
        counter_line = _LT("forest.counter.dodged")
    else:
        extra = ""
        if eres['armor_blocked']:
            extra += _LT("forest.counter.armor", amount=eres['armor_blocked'])
        if eres['crit']:
            extra += _LT("forest.hit.crit")
        counter_line = _LT("forest.counter.hit", dmg=boar_hit, extra=extra)
    hp_before_counter = battle['player_hp']
    battle['player_hp'] -= boar_hit
    battle['taken'] = battle.get('taken', 0) + hp_before_counter - max(0, battle['player_hp'])

    emoji = battle.get('emoji') or "🐗"
    if battle['player_hp'] <= 0:
        prefix = f"{potion_line}{dot_note}{counter_line}"
        if battle.get('is_white_wolf'):
            await _white_wolf_defeat(callback, user_id, battle, big=False, prefix=prefix)
            return
        battle_area = battle.get('area') or FOREST_HOME_AREA
        FOREST_BATTLE.pop(user_id, None)
        onhit.unregister(user_id)
        await _log_forest_fight(user_id, battle, "death")
        removed = await remove_ap_or_floor(user_id, int(battle.get('loss_ap') or FOREST_BOAR_LOSS_AP))
        await log_activity(user_id, "forest", f"Проиграл зверю в лесу (−{removed} ОД)")
        text = (
            _LT("forest.battle.title", emoji=emoji) + "\n\n"
            + prefix
            + _LT("forest.battle.faint")
            + _LT("forest.battle.after", where=_LT("forest.where_loc." + battle_area), removed=removed)
        )
        await _glade_paint(callback, text=text,
                     kb=await _result_markup(FOREST_TOKEN.get(user_id, ""), battle_area, user_id),
                     area=battle_area)
        return

    proc_line = ""
    if not eres['dodged']:
        procs = onhit.roll_procs(battle.get('on_hit_effects') or [])
        if procs:
            proc_lines = onhit.apply_procs(user_id, battle, procs,
                                           enemy_name=battle.get('boar_name') or "Зверь")
            proc_line = "".join(f"{line}\n\n" for line in proc_lines)
    round_note = "".join(f"{line}\n\n" for line in onhit.end_round(battle))

    battle['round'] += 1
    await _show_battle(
        callback,
        prefix=f"{potion_line}{dot_note}{counter_line}\n\n{proc_line}{round_note}"
    )


@router.callback_query(F.data.regexp(r"^forest:battle:flee:\d+$"))
async def forest_battle_flee(callback: CallbackQuery):
    if not await _forest_ok(callback):
        return
    user_id = callback.from_user.id
    stale = FOREST_BATTLE.pop(user_id, None)
    onhit.unregister(user_id)
    if not stale:
        await _show_area(callback, FOREST_HOME_AREA, prefix=_LT("forest.battle.stale"))
        return
    flee_area = stale.get('area') or FOREST_HOME_AREA
    await callback.answer()
    await log_activity(user_id, "forest", "Сбежал от зверя в лесу")
    await _log_forest_fight(user_id, stale, "flee")
    await _show_area(
        callback, flee_area,
        prefix=_LT("forest.battle.fled"))