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


RUN_PHASES = (
    # (первая комната, последняя комната, [(тип, вес), ...]) — номера 1-based, как в PLAN.md (A5.1)
    (1, 6, (("basic", 70), ("empty", 30))),
    (7, 12, (("basic", 40), ("strong", 25), ("special", 10), ("trap", 15), ("empty", 10))),
    (13, 16, (("strong", 60), ("special", 20), ("trap", 20))),
    (18, 20, (("strong", 60), ("special", 20), ("trap", 20))),
    (21, 24, (("strong", 60), ("special", 20), ("trap", 20))),
    (26, 30, (("strong", 70), ("special", 30))),
)


def build_run_types(rng: random.Random = None) -> list:
    """Порядок типов комнат в заходе: 30 штук. Саб-босс — в 17-й, главный босс — в 25-й.

    Главный босс всегда идёт после саб-босса, поэтому правило «победа над саб-боссом» выполняется
    по построению. Веса по фазам — предложение (см. PLAN.md, A5.1), владелец уточнит.
    """
    rng = rng or random.SystemRandom()
    types = []
    for pos in range(1, config.CUBE_RUN_ROOMS + 1):
        if pos == 17:
            types.append("sub_boss")
            continue
        if pos == 25:
            types.append("boss")
            continue
        for first, last, weights in RUN_PHASES:
            if first <= pos <= last:
                names = [t for t, _ in weights]
                values = [w for _, w in weights]
                types.append(rng.choices(names, weights=values, k=1)[0])
                break
        else:
            types.append("strong")
    return types


def pick_run_codes(types: list, pool: list, rng: random.Random = None) -> list:
    """Коды комнат для заданного порядка типов. Одна комната в заходе не повторяется, пока хватает пула."""
    rng = rng or random.SystemRandom()
    by_type = {}
    for room in pool:
        by_type.setdefault(room["type"], []).append(room["code"])
    for codes in by_type.values():
        rng.shuffle(codes)
    used = set()
    result = []
    for room_type in types:
        candidates = [c for c in by_type.get(room_type, []) if c not in used]
        if not candidates:
            candidates = by_type.get(room_type, [])
        if not candidates:
            raise ValueError(f"в пуле нет комнат типа {room_type}")
        code = candidates[0]
        used.add(code)
        result.append(code)
    return result


def enemy_key_for(room_type: str, rng: random.Random = None):
    """Ключ заглушки врага для типа комнаты (None — без боя)."""
    rng = rng or random.SystemRandom()
    if room_type == "basic":
        return f"cube_basic_{rng.randint(1, 3)}"
    if room_type == "strong":
        return f"cube_strong_{rng.randint(1, 3)}"
    if room_type == "sub_boss":
        return "cube_sub_boss"
    if room_type == "boss":
        return "cube_boss"
    return None


def glade_berries(rng: random.Random = None) -> int:
    """Сколько горстей костяники собрано на полянке (1–3)."""
    rng = rng or random.SystemRandom()
    return rng.randint(config.CUBE_GLADE_BERRIES_MIN, config.CUBE_GLADE_BERRIES_MAX)
