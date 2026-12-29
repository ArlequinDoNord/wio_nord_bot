"""Smoke v0.53.2: переход по кубу — выбор из 4 кнопок, боссы на 17 и 25, сила куба.

Проверяет:
1. Полный путь 1–30: стартовая комната из базового набора, на каждом шаге 4 кнопки, посещённые не повторяются.
2. Перед 17-й все кнопки — саб-босс; перед 25-й — главный босс (одна и та же комната на всех кнопках).
3. Повторы боссов: только после своей комнаты (саб-босс после 17, главный после 25) и только редко.
4. Сила куба: после захода power +1, враги получают +CUBE_POWER_STEP_PCT % HP и урона.
5. Тексты новых экранов есть на ru и en.

Запуск: .venv\\Scripts\\python.exe smoke_362.py
"""
import asyncio
import os
import random
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke362.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

UID = 362001


async def run():
    import config
    import database.db as db
    import utils.cube_run as cr
    from utils.localization import STRINGS

    await db.init_db()
    passed = 0
    failed = 0

    def check(name, cond, extra=""):
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"  OK   {name}")
        else:
            failed += 1
            print(f"  FAIL {name} {extra}")

    try:
        await db.add_user(UID, "smoke362", "Smoke", "")
        pool = cr.generate_pool(random.Random(362))
        await db.ensure_cube_pool(pool)
        rows = await db.cube_pool_rows()

        print("1. Полный путь 1–30")
        rng = random.Random(362)
        start = cr.draw_start(rows, rng)
        path = [start]
        visited = {start["code"]}
        repeats = []
        for room_no in range(2, config.CUBE_RUN_ROOMS + 1):
            options = cr.draw_options(rows, visited, room_no, rng)
            if room_no in (config.CUBE_SUB_BOSS_ROOM, config.CUBE_BOSS_ROOM):
                check(f"перед {room_no}-й все кнопки одинаковые",
                      len({o["code"] for o in options}) == 1 and len(options) == config.CUBE_OPTIONS)
                pick = options[0]
            else:
                fresh = [o for o in options if o["code"] not in visited]
                pick = rng.choice(fresh or options)
                if pick["code"] in visited:
                    repeats.append((room_no, pick["type"]))
            path.append(pick)
            visited.add(pick["code"])
        check("путь 30 комнат", len(path) == config.CUBE_RUN_ROOMS)
        check("17-я комната — саб-босс", path[16]["type"] == "sub_boss", path[16]["type"])
        check("25-я комната — главный босс", path[24]["type"] == "boss", path[24]["type"])
        check("повторов обычных комнат нет", not repeats, str(repeats))

        print("2. Повторы боссов")
        repeat_hits = 0
        trials = 5000
        for _ in range(trials):
            options = cr.draw_options(rows, set(), 10, random.Random())
            if any(o["type"] in ("sub_boss", "boss") for o in options):
                repeat_hits += 1
        check("до 17-й боссы в обычных кнопках не выпадают", repeat_hits == 0, str(repeat_hits))
        repeat_hits = 0
        for _ in range(trials):
            options = cr.draw_options(rows, set(), 20, random.Random())
            if any(o["type"] == "sub_boss" for o in options):
                repeat_hits += 1
        rate = 100.0 * repeat_hits / trials
        check(f"после 17-й повтор саб-босса редкий (≈{config.CUBE_REPEAT_CHANCE}%, получено {rate:.1f}%)",
              rate < config.CUBE_REPEAT_CHANCE * 3 + 1, f"{rate:.2f}")
        boss_hits = 0
        for _ in range(trials):
            options = cr.draw_options(rows, set(), 27, random.Random())
            if any(o["type"] == "boss" for o in options):
                boss_hits += 1
        brate = 100.0 * boss_hits / trials
        check(f"после 25-й повтор главного босса редкий (≈{config.CUBE_REPEAT_CHANCE}%, получено {brate:.1f}%)",
              brate < config.CUBE_REPEAT_CHANCE * 3 + 1, f"{brate:.2f}")

        print("3. Сила куба")
        check("сила куба по умолчанию 0", await db.get_cube_power(UID) == 0)
        power = await db.add_cube_power(UID)
        check("после захода сила 1", power == 1 and await db.get_cube_power(UID) == 1)
        import bot.handlers.cube as cube_mod
        await db.ensure_cube_placeholder_enemies()
        enemy = await cube_mod._cube_enemy("cube_basic_1", UID)
        base = await db.get_source_enemy_by_key("newyear", "cube_basic_1", "cube")
        mult = 1 + config.CUBE_POWER_STEP_PCT / 100.0
        check("HP врага выросло на шаг силы", enemy["hp"] == round(int(base["hp"]) * mult),
              f"{enemy['hp']} vs {base['hp']}")
        check("урон врага вырос на шаг силы", enemy["dmg_max"] == round(int(base["dmg_max"]) * mult))

        print("4. Тексты")
        keys = ("cube.choice.title", "cube.choice.option", "cube.btn.exit_cube", "cube.run.lose_contact",
                "cube.run.power_up", "cube.prog.not_allowed")
        check("тексты переходов на ru и en",
              all(STRINGS.get(k, {}).get("ru") and STRINGS.get(k, {}).get("en") for k in keys))
        check("маска нулевой репутации — шесть звёздочек",
              cr.display_code("А12345", 0) == "******")
        check("маска 1000 очков — два символа",
              cr.display_code("А12345", 1000) == "А1****")
    finally:
        await db.close_db()

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
