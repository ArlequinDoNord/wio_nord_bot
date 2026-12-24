# -*- coding: utf-8 -*-
"""Ледяной куб: правила забега (A5, см. PLAN.md). Чистая логика без БД и Telegram.

- пул из 88 комнат с уникальными кодами (первый символ — случайная буква, без связи с типом);
- маска кода по очкам репутации «Рыцарей Покрова» (300 / 1000 / 3000 / 5000 открывают символы);
- программатор: заряд после обычных комнат, ввод двух последних цифр;
- главный босс открывается случайно только после победы над саб-боссом в заходе;
- полянка со снежной костяникой: умиротворение и сбор костяники.
"""

import random

import config


def generate_pool(rng: random.Random = None) -> list:
    """Пул комнат: [{'code': 'А12345', 'type': 'basic'}, ...], коды уникальны."""
    rng = rng or random.SystemRandom()
    types = []
    for room_type, count in config.CUBE_POOL_COUNTS.items():
        types.extend([room_type] * count)
    rng.shuffle(types)
    used = set()
    pool = []
    for room_type in types:
        while True:
            code = rng.choice(config.CUBE_CODE_LETTERS) + "".join(
                rng.choice("0123456789") for _ in range(config.CUBE_CODE_LENGTH - 1))
            if code not in used:
                used.add(code)
                break
        pool.append({"code": code, "type": room_type})
    return pool


def reveal_count(reputation_points: int) -> int:
    """Сколько символов кода видно при таком количестве очков рыцарей (0 — номер не виден)."""
    shown = 0
    for points, count in config.CUBE_CODE_REVEAL:
        if reputation_points >= points:
            shown = count
    return shown


def masked_code(code: str, reputation_points: int):
    """Код с маской для пилота или None, если номер ещё не виден."""
    shown = reveal_count(reputation_points)
    if shown == 0:
        return None
    return code[:shown] + "*" * (len(code) - shown)


def find_room(pool: list, code: str):
    """Комната по полному коду (для программатора — после ввода всех символов)."""
    for room in pool:
        if room["code"] == code:
            return room
    return None


def programmator_ready(normal_rooms_since_charge: int) -> bool:
    """Программатор заряжен после стольких обычных комнат подряд."""
    return normal_rooms_since_charge >= config.CUBE_PROGRAMMATOR_CHARGE_ROOMS


def boss_allowed(room_type: str, sub_boss_defeated: bool) -> bool:
    """Главный босс — только после победы над саб-боссом в этом заходе."""
    if room_type != "boss":
        return True
    return sub_boss_defeated


def glade_rest_effect() -> dict:
    """Эффект «умиротворения» на полянке: минус максимум здоровья и плюс броня на весь забег."""
    return {"max_hp_delta": -config.CUBE_GLADE_HP_COST, "armor_delta": config.CUBE_GLADE_ARMOR}


def glade_berries(rng: random.Random = None) -> int:
    """Сколько горстей костяники собрано на полянке (1–3)."""
    rng = rng or random.SystemRandom()
    return rng.randint(config.CUBE_GLADE_BERRIES_MIN, config.CUBE_GLADE_BERRIES_MAX)
