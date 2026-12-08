"""Рыбалка на Озере в парке.

Механика: игрок закидывает удочку (за 3 ОД), наживка списывается сразу,
результат приходит через 7–15 секунд. Шанс улова зависит от удочки (ранг =
редкость предмета) и наживки. В пуле озера: Сиг (часто), Муксун (редкий),
Чир (очень редкий); ночью (19:10–08:00 МСК) дополнительно — Налим.
"""

import asyncio
import os
import random
import time

from aiogram import Router, F
from aiogram.types import CallbackQuery, FSInputFile
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

from database.db import ap_cost_active
from database.db import (
    get_item_by_name, get_inventory_item, remove_inventory_item,
    add_fish_catch, get_user, update_user,
    remove_ap, log_activity, get_active_run,
    get_water_fish_pool, get_water_fish_kind, get_water_fish_photo_by_name, get_award_bonus,
    get_water_junk_map, JUNK_DEFAULT_CHANCES, user_is_tourist,
    bump_achievement, get_achievement_bonus,
)
from utils.helpers import resolve_image, time_of_day_key, plural_nordmark, item_local_photo, fish_weight_tier, fish_sell_price
from config import FISH_AP_COST, FISH_WEIGHTS, FISH_BAIT_SEAWEED_CHANCE, WINTER_ROD_NAME

router = Router()

ROD_NAME = "Удочка из орешника"
WORMS_NAME = "Черви"
SPIDER_LEG_NAME = "Лапка кристального паука"
COMBINED_BAIT_NAME = "Комбинированная наживка"
SEAWEED_NAME = "Кусочек водорослей"
BOOT_NAME = "Старый сапог"
LAKE_PHOTO = "city/lake"

# Пользователи, чей заброс ещё не завершён (защита от повторного клика)
FISHING_CASTING = set()

# Активные на озере: user_id -> время последней рыболовной активности (epoch).
# Нужно для строки «сколько пилотов рыбачат рядом» в окне озера.
FISH_ACTIVE: dict = {}
# Окно «сейчас рыбачит»: активность за последние N минут.
FISH_ACTIVE_WINDOW = 15 * 60


def _mark_fishing_active(user_id: int):
    """Отметить игрока как рыбачащего на озере прямо сейчас."""
    FISH_ACTIVE[user_id] = time.time()


def _prune_fishing_active():
    """Убрать протухшие отметки (озеро открыли давно и ушли)."""
    now = time.time()
    expired = [u for u, t in FISH_ACTIVE.items() if now - t > FISH_ACTIVE_WINDOW]
    for u in expired:
        FISH_ACTIVE.pop(u, None)


def _human_plural(n: int) -> str:
    n10, n100 = n % 10, n % 100
    if n10 == 1 and n100 != 11:
        return "человек"
    if 2 <= n10 <= 4 and not (12 <= n100 <= 14):
        return "человека"
    return "человек"


def fishing_company_line(user_id: int) -> str:
    """Строка «сколько пилотов рыбачит рядом» (без себя)."""
    _prune_fishing_active()
    others = sum(1 for u in FISH_ACTIVE if u != user_id)
    if others <= 0:
        return "🍃 Рядом пока никого — озеро тихое."
    return f"👥 Сейчас рядом с тобой рыбачит {others} {_human_plural(others)}."

# Шанс улова: 50% база + ранг удочки*10 + бонус наживки, максимум 90%
FISHING_BASE_CHANCE = 50
BAIT_BONUS = {WORMS_NAME: 15, SPIDER_LEG_NAME: 25, COMBINED_BAIT_NAME: 30}
ROD_BONUS_PER_RANK = 10
CHANCE_CAP = 90

FISH_EMOJI = {
    "Сиг": "🐟",
    "Муксун": "🐟",
    "Чир": "🌟",
    "Налим": "🐠",
}

# (название рыбы, вес в случайном пуле)
FISH_POOL_DAY = [("Сиг", 65), ("Муксун", 25), ("Чир", 10)]
FISH_POOL_NIGHT = [("Сиг", 63), ("Муксун", 23), ("Чир", 9), ("Налим", 5)]

# Без наживки рыба не клюёт: с дна достаются только мусорные находки.
# Шансы хранятся в БД (water_junk) и правятся админом в редакторе рыбалки;
# константы ниже — стартовые дефолты для пустой таблицы (см. JUNK_DEFAULT_CHANCES).
JUNK_SEAWEED_CHANCE = JUNK_DEFAULT_CHANCES.get(SEAWEED_NAME, 15)
JUNK_BOOT_CHANCE = JUNK_DEFAULT_CHANCES.get(BOOT_NAME, 2)


async def junk_chances(water: str) -> dict:
    """name → шанс % для всех находок водоёма (из БД, в порядке добавления)."""
    m = await get_water_junk_map(water)
    return {name: (row.get("chance") or 0) for name, row in m.items()}


async def junk_hint(water: str) -> str:
    """Строка-подсказка «(название X%, название Y%)» с шансами водоёма."""
    c = await junk_chances(water)
    if not c:
        return "(находок со дна нет)"
    return "(" + ", ".join(f"{name} {chance}%" for name, chance in c.items()) + ")"


async def _pick_junk(water: str):
    """Случайная находка со дна без наживки: None — ничего.
    Шансы берутся из water_junk по водоёму (админ-редактор рыбалки).
    Шансы накапливаются по порядку: r в [0,100) попадает в один из отрезков."""
    c = await junk_chances(water)
    r = random.random() * 100
    acc = 0.0
    for name, chance in c.items():
        ch = max(0, chance or 0)
        if not ch:
            continue
        acc += ch
        if r < acc:
            return name
    return None


async def junk_photo(water: str, name: str):
    """Telegram photo_file_id находки: своя картинка водоёма, иначе картинка предмета
    из «Хранилища» (или None)."""
    m = await get_water_junk_map(water)
    photo = (m.get(name) or {}).get("photo_file_id")
    if photo:
        return photo
    item = await get_item_by_name(name)
    return item["photo_file_id"] if item and item["photo_file_id"] else None


async def lake_cast_cost(user_id: int) -> int:
    """Цена заброса на озеро для пилота: база − баф «Активный пилот»."""
    return await ap_cost_active(user_id, FISH_AP_COST)


def _lake_path() -> str:
    path = resolve_image(LAKE_PHOTO)
    if not os.path.isfile(path):
        path = resolve_image("city/park")
    return path


async def _lake_media() -> dict:
    """Картинка озера для _paint: слот сезона и времени суток (админка) или локальный файл."""
    from database.db import season_photo_now
    fid = await season_photo_now("lake")
    if fid:
        return {"photo_id": fid}
    return {"media_path": _lake_path()}


# Отслеживаемое сообщение окна рыбалки: user_id -> (chat_id, message_id).
# Все отрисовки переиспользуют одно сообщение, чтобы не копились старые
# кнопки «Забросить/Ещё раз», которые можно спамить.
FISH_MSG: dict = {}

# Токен текущего окна рыбалки: user_id -> токен. Каждое свежее открытие
# озера/наживки получает новый токен, который вшивается в callback_data.
# Старые окна (напр. оставшиеся в трее после ухода в магазин) несут старый
# токен и отсекаются в хендлерах — как step-guard в подземелье.
FISH_TOKEN: dict = {}

# Активные рыбалки-окна (ключи без токена) — сбрасывается при уходе в другое меню.


def _new_token() -> str:
    return str(random.randint(100000, 999999))


async def deactivate_fishing(user_id: int):
    """Инвалидация окна рыбалки при уходе в другое меню (магазин, город и т.п.)."""
    FISH_TOKEN.pop(user_id, None)
    FISH_MSG.pop(user_id, None)
    FISHING_CASTING.discard(user_id)
    FISH_ACTIVE.pop(user_id, None)


async def _fish_ok(callback) -> bool:
    """Step-guard: callback должен приходить из текущего окна рыбалки.
    Старые окна (уход в магазин/город и т.п.) несут протухший токен — отсекаем."""
    rest = callback.data[len("fish:"):]
    # cast:TOKEN | bait:TOKEN | lake:TOKEN | bait:set:TOKEN:VAL
    token = rest.split(":")[2] if rest.startswith("bait:set:") else rest.split(":")[1]
    if FISH_TOKEN.get(callback.from_user.id) != token:
        try:
            await log_activity(callback.from_user.id, "stale_button", "рыбалка: устаревшее окно")
        except Exception:
            pass
        await callback.answer(
            "⏳ Это окно рыбалки устарело — открой озеро заново (Парк → Озеро).",
            show_alert=True,
        )
        return False
    return True


async def _paint(callback, *, text: str = None, media_path: str = None, photo_id: str = None, kb=None):
    """Единая отрисовка окна рыбалки в одном сообщении на игрока.

    media_path — локальный файл фото (озеро/рыба); photo_id — Telegram file_id
    (например, фото рыбы из админ-редактора). Настройка только одного из них.
    Если сообщение не удаётся отредактировать (другой тип медиа / удалено),
    создаём новое и запоминаем его, старое — удаляем.
    """
    bot = callback.message.bot
    chat_id = callback.message.chat.id
    user_id = callback.from_user.id
    entry = FISH_MSG.get(user_id)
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

    # Не получилось отредактировать: убираем старую версию и шлём новую.
    if target_id is not None and target_id != callback.message.message_id:
        try:
            await bot.delete_message(chat_id, target_id)
        except Exception:
            pass
    if media_path or photo_id:
        sent = await bot.send_photo(chat_id, photo_id or FSInputFile(media_path), caption=text, reply_markup=kb)
    else:
        sent = await bot.send_message(chat_id, text, reply_markup=kb)
    FISH_MSG[user_id] = (chat_id, sent.message_id)


async def _rod_for(user_id: int):
    """Удочка игрока (предмет + наличие в инвентаре) или None."""
    item = await get_item_by_name(ROD_NAME)
    if not item:
        return None
    inv = await get_inventory_item(user_id, item['id'])
    if not inv or inv['quantity'] < 1:
        return None
    return item


def lake_is_winter(now=None) -> bool:
    """Зимой (декабрь–февраль, по МСК) озеро во льду: рыбачат через лунку."""
    from utils.helpers import season_key
    return season_key(now) == "winter"


def _lake_no_rod_cast_text() -> str:
    from utils.localization import t
    if lake_is_winter():
        return t("fish.lake.no_rod_winter_cast")
    return "❌ У тебя нет удочки. Купи «Удочка из орешника» в магазине (категория «Рыбалка»)."


async def _lake_rod_for(user_id: int, now=None):
    """Удочка для озера: зимой — «Удочка для зимней рыбалки», летом — обычная."""
    name = WINTER_ROD_NAME if lake_is_winter(now) else ROD_NAME
    item = await get_item_by_name(name)
    if not item:
        return None
    inv = await get_inventory_item(user_id, item['id'])
    if not inv or inv['quantity'] < 1:
        return None
    return item


BAIT_BY_CODE = {
    "worms": WORMS_NAME,
    "spider": SPIDER_LEG_NAME,
    "combined": COMBINED_BAIT_NAME,
}


async def _resolve_bait(user_id: int, chosen: str):
    """Подбирает наживку для заброса.

    chosen: '' — авто (сначала черви, затем лапка, затем комбинированная),
    'worms'/'spider'/'combined' (или полное название предмета) — конкретная,
    'none' — без наживки осознанно.
    Возвращает (имя_наживки_или_None, item_id_наживки_или_None).
    """
    chosen = (chosen or "").strip()
    if chosen == "none":
        return None, None
    candidates = []
    if chosen:
        candidates.append(BAIT_BY_CODE.get(chosen, chosen))
    candidates += [n for n in (WORMS_NAME, SPIDER_LEG_NAME, COMBINED_BAIT_NAME) if n not in candidates]
    for name in candidates:
        item = await get_item_by_name(name)
        if not item:
            continue
        inv = await get_inventory_item(user_id, item['id'])
        if inv and inv['quantity'] > 0:
            return name, item['id']
    return None, None


async def _bait_line(user_id: int, chosen: str) -> str:
    """Остаток наживки для следующего заброса (по аналогии со счётчиком ОД)."""
    if (chosen or "").strip() == "none":
        return "🪱 Наживка: выключена"
    counts = []
    total = 0
    for name, label in (
        (WORMS_NAME, "черви"),
        (SPIDER_LEG_NAME, "лапка"),
        (COMBINED_BAIT_NAME, "комби"),
    ):
        qty = 0
        item = await get_item_by_name(name)
        if item:
            inv = await get_inventory_item(user_id, item['id'])
            qty = inv['quantity'] if inv else 0
        total += qty
        counts.append(f"{label} {qty}")
    line = "🪱 Наживка: " + ", ".join(counts)
    if total <= 0:
        line += " — на следующий заброс не хватит («Без наживки»: только мусор)"
    else:
        line += " — ещё есть"
    return line


def _catch_chance(rod, bait_name: str, fishing_bonus: int = 0) -> int:
    """Шанс улова в процентах: база + ранг удочки + наживка + бонус наград."""
    if not rod:
        return 0
    rank = rod['rarity'] or 1
    bonus = ROD_BONUS_PER_RANK * rank
    bait = BAIT_BONUS.get(bait_name, 0)
    return min(CHANCE_CAP, FISHING_BASE_CHANCE + bonus + bait + fishing_bonus)


async def _lake_fish_pool(user_id: int) -> list:
    """Пул рыбы озера [(имя, вес)] для пилота: день/ночь, редкость, достижения."""
    tod = time_of_day_key()
    rarity_pct = await get_achievement_bonus(user_id, "fishing", "rarity_pct")
    can_super_rare = await get_achievement_bonus(user_id, "fishing", "super_rare") > 0
    pool_rows = await get_water_fish_pool("lake")
    pool = []
    if pool_rows:
        for r in pool_rows:
            w = r['night_weight'] if tod == "night" else r['day_weight']
            if w > 0:
                if r['super_rare'] and not can_super_rare:
                    continue
                rank = int(r['rarity'] or 1)
                if rarity_pct and rank > 1:
                    w = max(0.0, w * (1 + (rank - 1) * rarity_pct / 100.0))
                pool.append((r['name'], w))
    if not pool:
        pool = FISH_POOL_NIGHT if tod == "night" else FISH_POOL_DAY
    return pool


async def lake_bait_bag_comp(user_id: int, catch_chance: int) -> dict:
    """Состав мешка наживки: поклёвка (рыба по весам пула), водоросли, пусто — в карточках."""
    from config import GATHER_BAG_SIZE
    from utils.gather_bag import largest_remainder
    scale = GATHER_BAG_SIZE / 100
    pool = await _lake_fish_pool(user_id)
    total = sum(w for _, w in pool)
    parts = {}
    if total > 0:
        for name, w in pool:
            parts[f"f:{name}"] = catch_chance * w / total * scale
    parts["seaweed"] = FISH_BAIT_SEAWEED_CHANCE * scale
    parts["none"] = max(0.0, 100 - catch_chance - FISH_BAIT_SEAWEED_CHANCE) * scale
    return largest_remainder(parts, GATHER_BAG_SIZE)


async def junk_bag_comp(water: str = "lake") -> dict:
    """Состав мешка без наживки: мусор водоёма по своим шансам, остальное — пусто."""
    from config import GATHER_BAG_SIZE
    from utils.gather_bag import largest_remainder
    scale = GATHER_BAG_SIZE / 100
    parts = {}
    for name, chance in (await junk_chances(water)).items():
        if chance and chance > 0:
            parts[f"j:{name}"] = float(chance) * scale
    if sum(parts.values()) > GATHER_BAG_SIZE:
        k = GATHER_BAG_SIZE / sum(parts.values())
        parts = {key: v * k for key, v in parts.items()}
    parts["none"] = GATHER_BAG_SIZE - sum(parts.values())
    return largest_remainder(parts, GATHER_BAG_SIZE)


async def _pick_fish(user_id: int) -> str:
    """Случайная рыба озера по весам из БД (water_fish); ночью — ночной пул.

    Если таблица пуста/не засеяна — откат на константы FISH_POOL_*.

    Достижение «Бывалый» приподнимает шанс вылова редкой рыбы: вес рыбы
    умножается на (1 + (rarity−1) × rarity_pct/100), обычная (rarity 1) не меняется.
    """
    pool = await _lake_fish_pool(user_id)
    total = sum(w for _, w in pool)
    r = random.random() * total
    acc = 0
    for name, weight in pool:
        acc += weight
        if r < acc:
            return name
    return pool[-1][0]


def _roll_fish_weight() -> int:
    """Случайный вес улова (индекс в FISH_WEIGHTS: 1=мелкая..3=большая)."""
    total = sum(t['chance'] for t in FISH_WEIGHTS)
    r = random.random() * total
    acc = 0
    for idx, tier in enumerate(FISH_WEIGHTS, 1):
        acc += tier['chance']
        if r < acc:
            return idx
    return len(FISH_WEIGHTS)


async def _bait_label(user_id: int, chosen: str):
    """Текстовая строка наживки для меню озера."""
    if chosen == "none":
        return "🚫 Без наживки"
    name, item_id = await _resolve_bait(user_id, chosen)
    if not name:
        return "🚫 Наживки нет"
    inv = await get_inventory_item(user_id, item_id)
    qty = inv['quantity'] if inv else 0
    return f"{name} x{qty} (+{BAIT_BONUS[name]}%)"


def _lake_markup(token: str):
    rows = [
        [InlineKeyboardButton(text="🎣 Забросить удочку", callback_data=f"fish:cast:{token}")],
        [InlineKeyboardButton(text="🪱 Наживка", callback_data=f"fish:bait:{token}")],
        [InlineKeyboardButton(text="🔙 В парк", callback_data="park:menu")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _result_markup(token: str):
    rows = [
        [InlineKeyboardButton(text="🎣 Ещё раз", callback_data=f"fish:cast:{token}")],
        [InlineKeyboardButton(text="🔙 В парк", callback_data="park:menu")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


def _wait_markup():
    """Кнопка на экране ожидания улова.

    Само окно «Ты забросил удочку… ждёшь» раньше шло без клавиатуры: если
    результат не приходил (процесс перезапустился — деплой, OOM-kill), в чате
    оставалось сообщение без единой кнопки, и игрок выглядел «зависшим».
    «Проверить» перерисовывает окно заново и денег/ОД не тратит.
    """
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Проверить крючок", callback_data="fish:recover")],
    ])


def _bait_markup(user_id: int, chosen: str, worms_qty: int, spider_qty: int, combined_qty: int = 0,
                 token: str = ""):
    def row(label: str, value: str):
        marked = " ✓" if chosen == value else ""
        return label + marked
    rows = []
    if worms_qty:
        rows.append([InlineKeyboardButton(
            text=row(f"🐛 {WORMS_NAME} x{worms_qty} (+{BAIT_BONUS[WORMS_NAME]}%)", "worms"),
            callback_data=f"fish:bait:set:{token}:worms")])
    if spider_qty:
        rows.append([InlineKeyboardButton(
            text=row(f"🕷 {SPIDER_LEG_NAME} x{spider_qty} (+{BAIT_BONUS[SPIDER_LEG_NAME]}%)", "spider"),
            callback_data=f"fish:bait:set:{token}:spider")])
    if combined_qty:
        rows.append([InlineKeyboardButton(
            text=row(f"🪤 {COMBINED_BAIT_NAME} x{combined_qty} (+{BAIT_BONUS[COMBINED_BAIT_NAME]}%)", "combined"),
            callback_data=f"fish:bait:set:{token}:combined")])
    rows.append([InlineKeyboardButton(
        text=row("🚫 Без наживки", "none"),
        callback_data=f"fish:bait:set:{token}:none")])
    rows.append([InlineKeyboardButton(text="🔙 К озеру", callback_data=f"fish:lake:{token}")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def fishing_lake_menu(callback: CallbackQuery):
    """Меню озера с рыбалкой (вход из парка: park:lake)."""
    await callback.answer()

    # Туристы не рыбачат: прогулка по парку остаётся, озеро — пилотам.
    if await user_is_tourist(callback.from_user.id):
        await callback.message.answer(
            "⛔ Рыбалка — только для пилотов.\n"
            "Прогуляйся по парку: аллея статуй и фонтан в твоём распоряжении 🌳"
        )
        return

    # В подземелье рыбачить нельзя
    if await get_active_run(callback.from_user.id):
        await callback.message.answer(
            "⛔ Ты сейчас проходишь подземелье — рыбачить нельзя.\n"
            "Выйди из подземелья («🚪 Выйти из подземелья»), а потом иди на озеро."
        )
        return

    # Свежее окно рыба gets свой токен: старые окна отсекаются step-guard'ом.
    token = _new_token()
    FISH_TOKEN[callback.from_user.id] = token
    _mark_fishing_active(callback.from_user.id)

    user = await get_user(callback.from_user.id)
    user = user or {}
    chosen = (user.get('fishing_bait') or "").strip()

    rod = await _lake_rod_for(callback.from_user.id)
    if rod:
        rank = rod['rarity'] or 1
        bait_label = await _bait_label(callback.from_user.id, chosen)
        bait_name, _ = await _resolve_bait(callback.from_user.id, chosen)
        chance = _catch_chance(rod, bait_name, (await get_award_bonus(callback.from_user.id))['fishing'])
        rod_line = f"🎣 Удочка: {rod['name']} (ранг {rank}, +{rank * ROD_BONUS_PER_RANK}%)"
        bait_line = f"🪱 Наживка: {bait_label}"
        chance_line = f"⚡ Шанс улова: {chance}%"
        if not bait_name:
            chance_line = (
                f"⚡ Без наживки рыба НЕ клюёт.\n"
                f"Со дна можно выловить только мусор: {await junk_hint('lake')}."
            )
    else:
        from utils.localization import t as _tl
        rod_line = (_tl("fish.lake.no_rod_winter") if lake_is_winter()
                    else "🎣 Удочка: нет — купи «Удочка из орешника» (магазин → Рыбалка)")
        bait_line = "🪱 Наживка: нужна удочка"
        chance_line = ""

    ap = user.get('ap', 0) or 0
    ap_max = user.get('ap_max', ap) or ap
    ap_line = f"⚡ ОД: {ap}/{ap_max}"
    cast_cost = await lake_cast_cost(callback.from_user.id)
    if ap < cast_cost:
        ap_line += f" — не хватит на заброс ({cast_cost} ОД), придёт с новыми сутками"

    from utils.localization import t as _tl2
    head = _tl2("fish.lake.head_winter") if lake_is_winter() else "🌊 ОЗЕРО В ПАРКЕ"  # noqa
    caption = (
        f"{head}\n\n"
        "Зеркальная гладь среди деревьев. Кто тут водится — узнаешь лишь по клёву: "
        "говорят, из глубины порой поднимается редкая рыба. Какая — сюрприз.\n\n"
        f"{rod_line}\n"
        f"{bait_line}\n"
        f"{chance_line}\n\n"
        f"{ap_line}\n\n"
        f"Заброс стоит {cast_cost} ОД, результат через 7–15 секунд.\n\n"
        f"{fishing_company_line(callback.from_user.id)}"
    )
    await _paint(callback, text=caption, **await _lake_media(), kb=_lake_markup(token))


@router.callback_query(F.data.regexp(r"^fish:lake:\d+$"))
async def fish_lake_cb(callback: CallbackQuery):
    if not await _fish_ok(callback):
        return
    await fishing_lake_menu(callback)


@router.callback_query(F.data == "fish:recover")
async def fish_recover_cb(callback: CallbackQuery):
    """Восстановление окна озера, если результат заброса потерялся.

    Токен не проверяем намеренно: окно могло остаться от прошлого процесса
    (после рестарта FISH_TOKEN пуст), а игроку нужен рабочий экран.
    """
    if callback.from_user.id in FISHING_CASTING:
        await callback.answer("🎣 Результат ещё в пути — подожди пару секунд.",
                              show_alert=True)
        return
    await fishing_lake_menu(callback)


@router.callback_query(F.data.regexp(r"^fish:bait:\d+$"))
async def fish_bait_menu(callback: CallbackQuery):
    if not await _fish_ok(callback):
        return
    await callback.answer()
    _mark_fishing_active(callback.from_user.id)
    user = await get_user(callback.from_user.id)
    user = user or {}
    chosen = (user.get('fishing_bait') or "").strip()

    worms = await get_item_by_name(WORMS_NAME)
    spider = await get_item_by_name(SPIDER_LEG_NAME)
    combined = await get_item_by_name(COMBINED_BAIT_NAME)
    worms_qty = 0
    if worms:
        w_inv = await get_inventory_item(callback.from_user.id, worms['id'])
        worms_qty = w_inv['quantity'] if w_inv else 0
    spider_inv = await get_inventory_item(callback.from_user.id, spider['id']) if spider else None
    spider_qty = spider_inv['quantity'] if spider_inv else 0
    combined_inv = await get_inventory_item(callback.from_user.id, combined['id']) if combined else None
    combined_qty = combined_inv['quantity'] if combined_inv else 0

    selected = {
        "worms": WORMS_NAME,
        "spider": SPIDER_LEG_NAME,
        "combined": COMBINED_BAIT_NAME,
        "none": "Без наживки",
        "": "Авто (что есть)",
    }.get(chosen, "")
    text = (
        "🪱 НАЖИВКА\n\n"
        f"Сейчас: {selected or chosen}\n"
        "Наживка расходуется при каждом забросе.\n"
        "«Авто»: сначала черви, затем лапка, затем комбинированная.\n\n"
        f"⚠️ Без наживки рыба не клюёт: со дна только мусор "
        f"{await junk_hint('lake')}."
    )
    await _paint(callback, text=text, **await _lake_media(),
                 kb=_bait_markup(callback.from_user.id, chosen, worms_qty, spider_qty, combined_qty,
                                 token=FISH_TOKEN.get(callback.from_user.id, "")))


@router.callback_query(F.data.regexp(r"^fish:bait:set:\d+:[a-z]+$"))
async def fish_bait_choose(callback: CallbackQuery):
    if not await _fish_ok(callback):
        return
    await callback.answer()
    value = callback.data.split(":", 4)[4]
    await update_user(callback.from_user.id, fishing_bait=value)
    await fishing_lake_menu(callback)


@router.callback_query(F.data.regexp(r"^fish:cast:\d+$"))
async def fish_cast(callback: CallbackQuery):
    if not await _fish_ok(callback):
        return
    user_id = callback.from_user.id
    if await user_is_tourist(user_id):
        await callback.answer("⛔ Рыбалка — только для пилотов.", show_alert=True)
        return
    if user_id in FISHING_CASTING:
        await callback.answer("Ты уже закинул удочку — дождись результата!", show_alert=True)
        return

    # Лок ставим сразу, до первого await: иначе двойной тап проходит
    # проверку дважды и игрок забрасывает удочку многократно подряд.
    FISHING_CASTING.add(user_id)
    try:
        _mark_fishing_active(user_id)

        # В подземелье рыбачить нельзя (старые кнопки озера тоже блокируем)
        if await get_active_run(user_id):
            await callback.answer("⛔ Ты в подземелье — рыбачить нельзя!", show_alert=True)
            return

        user = await get_user(user_id)
        if not user:
            await callback.answer("Сначала нажми /start", show_alert=True)
            return

        rod = await _lake_rod_for(user_id)
        if not rod:
            await _paint(
                callback,
                text=_lake_no_rod_cast_text(),
                **await _lake_media(),
                kb=_lake_markup(FISH_TOKEN.get(user_id, "")),
            )
            return

        cast_cost = await lake_cast_cost(user_id)
        if not await remove_ap(user_id, cast_cost, reason="заброс удочки"):
            await _paint(
                callback,
                text=f"❌ Не хватает ОД: нужно {cast_cost}, доступно меньше. Восстановление — в новые сутки.",
                **await _lake_media(),
                kb=_lake_markup(FISH_TOKEN.get(user_id, "")),
            )
            return

        chosen = (user.get('fishing_bait') or "").strip()
        bait_name, bait_id = await _resolve_bait(user_id, chosen)
        if bait_id is not None:
            await remove_inventory_item(user_id, bait_id, 1)

        delay = random.randint(7, 15)
        bait_part = f" с наживкой «{bait_name}»" if bait_name else " без наживки"
        chance = _catch_chance(rod, bait_name, (await get_award_bonus(user_id))['fishing'])
        # Заброс всегда показываем на картинке озера (базовый ракурс),
        # чтобы результат заметно менял картинку.
        cast_text = (
            f"🎣 Ты забросил удочку{bait_part}...\n"
            f"Результат через {delay} секунд. Наберись терпения!"
        )
        await _paint(callback, text=cast_text, **await _lake_media(), kb=_wait_markup())
        await log_activity(user_id, "fishing",
                           f"Заброс: наживка={'—' if not bait_name else bait_name}, шанс {chance}%")
        await asyncio.sleep(delay)

        # Счётичик ОД после поклёвки (перед решением «Ещё раз»)
        fresh = await get_user(user_id) or {}
        _ap = fresh.get('ap', 0) or 0
        _ap_max = fresh.get('ap_max', _ap) or _ap
        ap_line = f"⚡ ОД: {_ap}/{_ap_max}"
        if _ap < cast_cost:
            ap_line += f" — на следующий заброс не хватит ({cast_cost} ОД)"
        else:
            ap_line += f" — можно забрасывать"
        # Остаток наживки (аналог ОД)
        bait = await _bait_line(user_id, chosen)
        ap_block = f"\n\n{ap_line}\n{bait}"

        if bait_name:
            # С наживкой — рыбалка как раньше.
            from database.db import draw_gather_card
            card = await draw_gather_card(user_id, f"fish_lake_{bait_name}",
                                          await lake_bait_bag_comp(user_id, chance))
            caught = card.startswith("f:")
            if caught:
                fish_name = card[2:]
                fish_item = await get_item_by_name(fish_name)
                if fish_item:
                    weight_idx = _roll_fish_weight()
                    tier = fish_weight_tier(weight_idx)
                    sell = fish_sell_price(fish_item['sell_price'], weight_idx)
                    kind = await get_water_fish_kind("lake", fish_name)
                    await add_fish_catch(user_id, fish_item['id'], weight_idx, kind=kind)
                    await log_activity(user_id, "fishing", f"Поймал «{fish_name}» ({tier['label']})")
                    if kind == "fish":
                        await bump_achievement(user_id, "fishing", 1)
                    text = (
                        f"{FISH_EMOJI.get(fish_name, '🐟')} РЫБАЛКА\n\n"
                        f"Поплавок дёрнулся — поклёвка!\n"
                        f"Ты поймал: «{fish_name}» — {tier['label'].lower()}!\n\n"
                        f"🎒 Улов записан в «Улов».\n"
                        f"Вес влияет на цену: продажа за {sell} {plural_nordmark(sell)}."
                    )
                    from config import ACTIVITY_XP_FISH_CATCH
                    from utils.activity_xp import activity_xp_line
                    text += await activity_xp_line(user_id, ACTIVITY_XP_FISH_CATCH, light=True)
                    wf_photo = await get_water_fish_photo_by_name("lake", fish_name)
                    if wf_photo:
                        await _paint(callback, text=text + ap_block, photo_id=wf_photo, kb=_result_markup(FISH_TOKEN.get(user_id, "")))
                        return
                    local_photo = item_local_photo(fish_name)
                    if local_photo:
                        await _paint(callback, text=text + ap_block, media_path=local_photo, kb=_result_markup(FISH_TOKEN.get(user_id, "")))
                        return
                else:
                    text = "🎣 Рыбалка\n\n🐟 Что-то поймал, но предмет потерялся. Сообщи хранителю."
            else:
                # Промах с наживкой: с небольшим шансом можно вытащить водоросли.
                if card == "seaweed":
                    sea = await get_item_by_name(SEAWEED_NAME)
                    if sea:
                        kind = await get_water_fish_kind("lake", SEAWEED_NAME)
                        await add_fish_catch(user_id, sea['id'], 1, kind=kind or "resource")
                        await log_activity(user_id, "fishing", f"Промах с наживкой, выловил «{SEAWEED_NAME}»")
                        text = (
                            "🎣 РЫБАЛКА\n\n"
                            "Поплавок дёрнулся, ты подсекаешь... и вдруг пусто.\n"
                            f"Зато на крючке что-то зацепилось: «{SEAWEED_NAME}»!\n\n"
                            "🎒 Улов записан в «Улов»."
                        )
                        jphoto = await junk_photo("lake", SEAWEED_NAME)
                        if jphoto:
                            await _paint(callback, text=text + ap_block, photo_id=jphoto,
                                         kb=_result_markup(FISH_TOKEN.get(user_id, "")))
                            return
                        local_photo = item_local_photo(SEAWEED_NAME)
                        if local_photo:
                            await _paint(callback, text=text + ap_block, media_path=local_photo,
                                         kb=_result_markup(FISH_TOKEN.get(user_id, "")))
                            return
                        text += ap_block
                        await _paint(callback, text=text, **await _lake_media(),
                                     kb=_result_markup(FISH_TOKEN.get(user_id, "")))
                        return
                text = (
                    "🎣 РЫБАЛКА\n\n"
                    "Поплавок дёрнулся, ты подсекаешь... и вдруг пусто.\n"
                    "Сорвалось. Но рыба никуда не денется — пробуй ещё!"
                )
        else:
            # Без наживки рыба не клюёт — из дна достаётся только мусор.
            from database.db import draw_gather_card
            junk_card = await draw_gather_card(user_id, "fish_lake_none", await junk_bag_comp("lake"))
            junk_name = junk_card[2:] if junk_card.startswith("j:") else None
            if junk_name:
                junk_item = await get_item_by_name(junk_name)
                if junk_item:
                    await add_fish_catch(user_id, junk_item['id'], 1, kind="resource")
                    await log_activity(user_id, "fishing", f"Выловил «{junk_name}»")
                    sell_line = ""
                    if junk_item['sell_price'] > 0:
                        sell_line = (
                            f"\nПродать можно за {junk_item['sell_price']} "
                            f"{plural_nordmark(junk_item['sell_price'])}."
                        )
                    text = (
                        f"🎣 РЫБАЛКА\n\n"
                        f"Поплавок дёрнулся, ты подсекаешь...\n"
                        f"Из воды появляется: «{junk_name}»!\n\n"
                        f"🎒 Улов записан в «Улов».{sell_line}"
                    )
                    jphoto = await junk_photo("lake", junk_name)
                    if jphoto:
                        await _paint(callback, text=text + ap_block, photo_id=jphoto, kb=_result_markup(FISH_TOKEN.get(user_id, "")))
                        return
                    local_photo = item_local_photo(junk_name)
                    if local_photo:
                        await _paint(callback, text=text + ap_block, media_path=local_photo, kb=_result_markup(FISH_TOKEN.get(user_id, "")))
                        return
                else:
                    text = "🎣 Рыбалка\n\n🐟 Что-то выловил, но предмет потерялся. Сообщи хранителю."
            else:
                text = (
                    "🎣 РЫБАЛКА\n\n"
                    "Поплавок даже не дрогнул. Без наживки рыба не клюёт — "
                    "с дна достаётся только мусор. Попробуй с наживкой!"
                )
        # Счётчик ОД перед следующим забросом
        text += ap_block
        await _paint(callback, text=text, **await _lake_media(),
                     kb=_result_markup(FISH_TOKEN.get(user_id, "")))
    finally:
        FISHING_CASTING.discard(user_id)