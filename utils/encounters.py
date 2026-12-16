"""Случайные встречи при входе пилота в городскую локацию (скелет).

Срабатывают в location_enter после проверок доступа и до экрана локации, только
вечером и ночью (time_of_day_key: sunset, night), с шансом ENCOUNTER_CHANCE.
Ограничены суточным лимитом и кулдауном (таблица encounters_log).

Фича выключена (config.ENCOUNTERS_ENABLED = False): пока флаг снят, вход в
локацию работает как раньше — ни ролла, ни записи в БД.

Реестр ENCOUNTER_REGISTRY пуст: контент добавляется сюда позже. Успешный ролл
при пустом реестре — no-op (ничего не логируется, локация открывается обычно).

Стоимость для будущего контента (не реализовано): бой тратит AP внутри события;
поражение — часть денег и AP; победа — лут с меньшей ценой в AP; не-боевые
события — небольшая трата AP.

TODO: переключатель ENCOUNTERS_ENABLED в админке (пока — константа в config.py).
"""

import random
from datetime import datetime, timezone

from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from config import (
    ENCOUNTERS_ENABLED, ENCOUNTER_CHANCE, ENCOUNTER_DAILY_CAP, ENCOUNTER_COOLDOWN_MIN,
)
from database.db import count_encounters_today, last_encounter_at, log_encounter
from keyboards.keyboards import COUNTRYSIDE_KEYS
from utils.helpers import time_of_day_key
from utils.localization import t

# Вечер и ночь по МСК. dawn и day — без встреч.
ENCOUNTER_TIME_KEYS = ("sunset", "night")

# Элемент реестра:
#   key    — ключ встречи; текст экрана — "encounter.<key>.text" в utils/localization.py
#   tier   — 'petty' | 'bandit' | 'strong' | 'find' | 'event'
#   weight — вес при выборе (int > 0)
#   group  — 'shadow' (теневой анклав) или None
# Контент сюда добавлять позже. Заглушки не добавлять: пустой реестр — это «ничего не показываем».
ENCOUNTER_REGISTRY = []


def encounter_chance(user_id: int, location_key: str) -> float:
    """Шанс встречи на один вход в локацию. Сейчас — константа; позже может
    зависеть от контекста (например, побеждённых бандитов за месяц)."""
    return ENCOUNTER_CHANCE


def roll_encounter(user_id: int, location_key: str) -> bool:
    return random.random() < encounter_chance(user_id, location_key)


def encounter_time_ok(now: datetime | None = None) -> bool:
    return time_of_day_key(now) in ENCOUNTER_TIME_KEYS


def _cooldown_active(last: str | None) -> bool:
    if not last or ENCOUNTER_COOLDOWN_MIN <= 0:
        return False
    try:
        last_dt = datetime.strptime(str(last)[:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc)
    except ValueError:
        return False
    return (datetime.now(timezone.utc) - last_dt).total_seconds() < ENCOUNTER_COOLDOWN_MIN * 60


def _pick_encounter() -> dict:
    weights = [entry["weight"] for entry in ENCOUNTER_REGISTRY]
    return random.choices(ENCOUNTER_REGISTRY, weights=weights, k=1)[0]


def _encounter_markup(location_key: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t("encounter.continue"),
                              callback_data=f"encounter:continue:{location_key}")],
    ])


async def maybe_start_encounter(callback, location_key: str) -> bool:
    """Точка входа из location_enter.

    True — показан экран встречи: вход в локацию откладывается до её решения.
    False — встречи нет, локация открывается как обычно.
    """
    if not ENCOUNTERS_ENABLED:
        return False
    if location_key in COUNTRYSIDE_KEYS:
        return False
    if not encounter_time_ok():
        return False
    user_id = callback.from_user.id
    if not roll_encounter(user_id, location_key):
        return False
    if not ENCOUNTER_REGISTRY:
        return False
    if await count_encounters_today(user_id) >= ENCOUNTER_DAILY_CAP:
        return False
    if _cooldown_active(await last_encounter_at(user_id)):
        return False
    entry = _pick_encounter()
    await log_encounter(user_id, location_key, entry["key"], "shown")
    await callback.message.answer(
        t(f"encounter.{entry['key']}.text"),
        reply_markup=_encounter_markup(location_key),
    )
    return True
