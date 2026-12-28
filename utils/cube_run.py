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
    """Пул комнат: [{'code': 'А12345', 'type': 'basic'}, ...], коды уникальны.

    Спец-комнаты в пуле — по одной каждого вида из CUBE_SPECIAL_KINDS (тип = вид).
    """
    rng = rng or random.SystemRandom()
    types = []
    for room_type, count in config.CUBE_POOL_COUNTS.items():
        if room_type == "special":
            kinds = list(config.CUBE_SPECIAL_KINDS)
            rng.shuffle(kinds)
            types.extend(kinds[:count])
            continue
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


def pick_run_codes(types: list, pool: list, rng: random.Random = None, exclude=()) -> list:
    """Коды комнат для заданного порядка типов. Одна комната в заходе не повторяется, пока хватает пула."""
    rng = rng or random.SystemRandom()
    by_type = {}
    for room in pool:
        by_type.setdefault(room["type"], []).append(room["code"])
    for codes in by_type.values():
        rng.shuffle(codes)
    used = set(exclude)
    result = []
    for room_type in types:
        if room_type == "special":
            kinds = config.CUBE_SPECIAL_KINDS
        else:
            kinds = (room_type,)
        candidates = [c for kind in kinds for c in by_type.get(kind, []) if c not in used]
        if not candidates:
            candidates = [c for kind in kinds for c in by_type.get(kind, [])]
        if not candidates:
            raise ValueError(f"в пуле нет комнат типа {room_type}")
        if room_type == "special":
            code = rng.choice(candidates)
            used.add(code)
            result.append(code)
            continue
        code = candidates[0]
        used.add(code)
        result.append(code)
    return result


def _by_reputation(table, reputation_points: int) -> int:
    value = table[0][1]
    for points, amount in table:
        if reputation_points >= points:
            value = amount
    return value


def buff_rooms_for(reputation_points: int) -> int:
    """Сколько комнат действует бафф спец-комнаты: растёт с очками рыцарей."""
    return _by_reputation(config.CUBE_BUFF_ROOMS_BY_REP, reputation_points)


def buff_strength_bonus_for(reputation_points: int) -> int:
    """Прибавка силы баффа спец-комнаты к базовому значению, по очкам рыцарей."""
    return _by_reputation(config.CUBE_BUFF_STRENGTH_BY_REP, reputation_points)


def secret_code_ok(text: str) -> bool:
    """Код кодовой двери: ровно CUBE_SECRET_CODE_LENGTH символов. Сам код пока не задан — тогда всегда нет."""
    text = (text or "").strip()
    if len(text) != config.CUBE_SECRET_CODE_LENGTH or not text.isalnum():
        return False
    return config.CUBE_SECRET_CODE is not None and text.upper() == str(config.CUBE_SECRET_CODE).upper()


def valid_code(text: str) -> bool:
    """Код введён в правильном формате: буква из алфавита кода и цифры."""
    text = (text or "").strip().upper()
    if len(text) != config.CUBE_CODE_LENGTH:
        return False
    return text[0] in config.CUBE_CODE_LETTERS and text[1:].isdigit()


def build_tail_types(from_index: int, sub_boss_defeated: bool, rng: random.Random = None) -> list:
    """Типы комнат после прыжка по программатору (индексы from_index+1 .. конец захода).

    Саб-босс — в 17-й комнате, если его ещё не побеждали; главный босс — в 25-й, и только после победы
    над саб-боссом. Остальное — случайно по весам фаз (без саб-босса и босса).
    """
    rng = rng or random.SystemRandom()
    types = []
    for index in range(from_index + 1, config.CUBE_RUN_ROOMS):
        pos = index + 1
        if pos == 17 and not sub_boss_defeated:
            types.append("sub_boss")
            continue
        if pos == 25 and sub_boss_defeated:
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


def replan_tail(codes: list, types: list, index: int, pool: list, sub_boss_defeated: bool,
                rng: random.Random = None) -> tuple:
    """Перестраивает хвост забега после комнаты index: новые типы и коды, без повторов с уже пройденными."""
    tail_types = build_tail_types(index, sub_boss_defeated, rng)
    head_codes = codes[:index + 1]
    head_types = types[:index + 1]
    tail_codes = pick_run_codes(tail_types, pool, rng, exclude=head_codes)
    return head_codes + tail_codes, head_types + tail_types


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
    if room_type == "bars":
        return "cube_bars"
    return None


def lake_catch(rng: random.Random = None):
    """Результат заброса на озеро куба: название рыбы или None (пусто).

    Сначала суперредкая (CUBE_LAKE_SUPER_CHANCE %), затем обычный улов (CUBE_LAKE_CHANCE %),
    внутри улова — градации по весам NEWYEAR_FISH_TIER_WEIGHTS.
    """
    rng = rng or random.SystemRandom()
    roll = rng.random() * 100.0
    if roll < config.CUBE_LAKE_SUPER_CHANCE:
        return config.NEWYEAR_FISH_SUPER
    if roll < config.CUBE_LAKE_SUPER_CHANCE + config.CUBE_LAKE_CHANCE:
        return rng.choices(config.NEWYEAR_FISH_NAMES, weights=config.NEWYEAR_FISH_TIER_WEIGHTS, k=1)[0]
    return None


def glade_essence_found(rng: random.Random = None) -> bool:
    """Потусторонняя эссенция при сборе костяники: супер-редкий шанс (CUBE_ESSENCE_CHANCE %)."""
    rng = rng or random.SystemRandom()
    return rng.random() * 100.0 < config.CUBE_ESSENCE_CHANCE


def glade_berries(rng: random.Random = None) -> int:
    """Сколько горстей костяники собрано на полянке (1–3)."""
    rng = rng or random.SystemRandom()
    return rng.randint(config.CUBE_GLADE_BERRIES_MIN, config.CUBE_GLADE_BERRIES_MAX)
