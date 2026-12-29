# -*- coding: utf-8 -*-
"""Ледяной куб: правила забега (A5, см. PLAN.md). Чистая логика без БД и Telegram.

- пул из 88 комнат с уникальными кодами (первый символ — случайная буква, без связи с типом);
- заход: стартовая комната из базового набора, дальше — выбор из CUBE_OPTIONS кнопок;
- кнопки — случайные непосещённые комнаты, тип по весам фазы (ранние комнаты проще);
- 17-я и 25-я комнаты — боссы: все кнопки перед ними ведут в одну и ту же комнату;
- после 17-й и 25-й боссы могут выпасть снова с редким шансом (CUBE_REPEAT_CHANCE %);
- маска кода по очкам репутации «Рыцарей Покрова» (300 / 1000 / 3000 / 5000 открывают символы);
- программатор: заряд после обычных комнат, ввод полного кода (6 символов), прыжок — не в боссов;
- полянка и озеро можно посетить дважды, остальные спец-комнаты — один раз.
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


def display_code(code: str, reputation_points: int) -> str:
    """Код для кнопки выбора: маска, а при нулевой репутации — одни звёздочки."""
    return masked_code(code, reputation_points) or "*" * config.CUBE_CODE_LENGTH


def find_room(pool: list, code: str):
    """Комната по полному коду (для программатора — после ввода всех символов)."""
    for room in pool:
        if room["code"] == code:
            return room
    return None


def programmator_ready(normal_rooms_since_charge: int) -> bool:
    """Программатор заряжен после стольких обычных комнат подряд."""
    return normal_rooms_since_charge >= config.CUBE_PROGRAMMATOR_CHARGE_ROOMS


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

BOSS_TYPES = ("sub_boss", "boss")
KINDS_TWICE = ("glade", "lake", "tree")
AFTER_SUB_BOSS = ("glade", "bars", "secret")


def phase_weights(room_no: int) -> tuple:
    """Веса типов для комнаты с номером room_no (1-based). Саб-босс/босс сюда не попадают."""
    for first, last, weights in RUN_PHASES:
        if first <= room_no <= last:
            return weights
    return (("strong", 1),)


def _weighted_type(room_no: int, rng: random.Random, allowed: tuple = None) -> str:
    weights = [(t, w) for t, w in phase_weights(room_no) if allowed is None or t in allowed]
    names = [t for t, _ in weights]
    values = [w for _, w in weights]
    return rng.choices(names, weights=values, k=1)[0]


def _kinds_for(room_type: str) -> tuple:
    return config.CUBE_SPECIAL_KINDS if room_type == "special" else (room_type,)


def _visit_limit(room_type: str) -> int:
    return 2 if room_type in KINDS_TWICE else 1


def _counts(visited) -> dict:
    """Сколько раз комната уже посещена: dict код→число, либо набор кодов (каждый — один раз)."""
    return dict(visited) if isinstance(visited, dict) else {c: 1 for c in visited}


def _pick_unvisited(pool: list, room_type: str, counts: dict, taken: set, rng: random.Random,
                    late: bool = True):
    kinds = _kinds_for(room_type)
    candidates = [r for r in pool if r["type"] in kinds and r["code"] not in taken
                  and counts.get(r["code"], 0) < _visit_limit(r["type"])
                  and (late or r["type"] not in AFTER_SUB_BOSS)]
    return rng.choice(candidates) if candidates else None


def _boss_room(pool: list, boss_type: str):
    return next((r for r in pool if r["type"] == boss_type), None)


def draw_start(pool: list, rng: random.Random = None) -> dict:
    """Стартовая комната захода: случайная из базового набора (базовый враг или пустая)."""
    rng = rng or random.SystemRandom()
    for _ in range(20):
        room = _pick_unvisited(pool, _weighted_type(1, rng), {}, set(), rng, late=False)
        if room:
            return room
    return next(r for r in pool if r["type"] in ("basic", "empty"))


def draw_options(pool: list, visited: set, room_no: int, rng: random.Random = None) -> list:
    """Варианты кнопок для комнаты room_no: [{'code', 'type'}, ...] длиной CUBE_OPTIONS.

    room_no — номер следующей комнаты (1-based). Перед саб-боссом и главным боссом все кнопки
    ведут в одну и ту же комнату босса. Посещённые комнаты не выпадают.
    """
    rng = rng or random.SystemRandom()
    counts = _counts(visited)
    late = room_no > config.CUBE_SUB_BOSS_ROOM
    forced = {config.CUBE_SUB_BOSS_ROOM: "sub_boss", config.CUBE_BOSS_ROOM: "boss"}
    if room_no in forced:
        room = _boss_room(pool, forced[room_no])
        return [dict(room) for _ in range(config.CUBE_OPTIONS)]
    options = []
    taken = set()
    for _ in range(config.CUBE_OPTIONS):
        room = None
        for _try in range(10):
            room = _pick_unvisited(pool, _weighted_type(room_no, rng), counts, taken, rng, late=late)
            if room:
                break
        if room is None:
            room = next((r for r in pool if r["code"] not in taken and r["type"] not in BOSS_TYPES
                         and counts.get(r["code"], 0) < _visit_limit(r["type"])
                         and (late or r["type"] not in AFTER_SUB_BOSS)), None)
        if room is None:
            break
        options.append(dict(room))
        taken.add(room["code"])
    if room_no > config.CUBE_SUB_BOSS_ROOM and options and rng.random() * 100.0 < config.CUBE_REPEAT_CHANCE:
        options[0] = dict(_boss_room(pool, "sub_boss"))
    if room_no > config.CUBE_BOSS_ROOM and len(options) > 1 and rng.random() * 100.0 < config.CUBE_REPEAT_CHANCE:
        options[1] = dict(_boss_room(pool, "boss"))
    return options


def jump_allowed(room_type: str, visits: int, room_no: int = 99) -> bool:
    """Можно ли прыгнуть в комнату программатором: боссов нельзя, спец-комнаты — по числу посещений.

    Полянка, барс и кодовая дверь открываются только после саб-босса (room_no > 17).
    """
    if room_type in BOSS_TYPES:
        return False
    if room_type in AFTER_SUB_BOSS and room_no <= config.CUBE_SUB_BOSS_ROOM:
        return False
    if room_type in KINDS_TWICE:
        return visits < 2
    if room_type in config.CUBE_SPECIAL_KINDS:
        return visits == 0
    return True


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


def bars_interval(rng: random.Random = None) -> int:
    """Через сколько ходов барс бьёт: 3 или 4 (CUBE_BARS_ATTACK_EVERY)."""
    rng = rng or random.SystemRandom()
    return rng.choice(config.CUBE_BARS_ATTACK_EVERY)


def bars_bleed(rng: random.Random = None) -> bool:
    """Удар барса накладывает кровотечение на врага (CUBE_BARS_BLEED_CHANCE %)."""
    rng = rng or random.SystemRandom()
    return rng.random() * 100.0 < config.CUBE_BARS_BLEED_CHANCE


def cave_crystal(rng: random.Random = None) -> bool:
    """Удачная попытка в пещере даёт кристалл мороза, а не лёд (CUBE_CRYSTAL_CHANCE %)."""
    rng = rng or random.SystemRandom()
    return rng.random() * 100.0 < config.CUBE_CRYSTAL_CHANCE


def mine_success(rng: random.Random = None) -> bool:
    """Удачная попытка добычи льда в пустой комнате (CUBE_MINE_CHANCE %)."""
    rng = rng or random.SystemRandom()
    return rng.random() * 100.0 < config.CUBE_MINE_CHANCE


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
