"""Smoke v0.52.2: ледяной куб — забег в базе (пул, попытки, сборка порядка комнат, состояние забега).

Проверяет:
1. Порядок комнат: 30 штук, саб-босс в 17-й, главный босс в 25-й, саб-босс раньше босса.
2. Коды забега: 30 уникальных кодов, типы совпадают с порядком, каждый код из пула.
3. Пул в базе создаётся один раз (повторный вызов ничего не добавляет).
4. Попытки: первый заход бесплатный, дальше нужен ключ, после лимита — отказ.
5. Состояние забега: старт, чтение, обновление полей, завершение.
6. Заглушки врагов для типов комнат выбираются правильно (basic/strong/sub_boss/boss).

Запуск: .venv\\Scripts\\python.exe smoke_352.py
"""
import asyncio
import os
import random
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke352.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

UID = 991352


async def run():
    import config
    import database.db as db
    import utils.cube_run as cr

    await db.init_db()
    await db.add_user(UID, "tester352", "Тест", "")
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
        print("1. Порядок комнат")
        rng = random.Random(352)
        types = cr.build_run_types(rng)
        check("30 комнат", len(types) == config.CUBE_RUN_ROOMS)
        check("саб-босс в 17-й", types[16] == "sub_boss", types[16])
        check("босс в 25-й", types[24] == "boss", types[24])
        check("саб-босс раньше босса", types.index("sub_boss") < types.index("boss"))
        check("главный босс один", types.count("boss") == 1)

        print("2. Коды забега")
        pool = cr.generate_pool(random.Random(352))
        created = await db.ensure_cube_pool(pool)
        check("пул создан (88)", created == 88, str(created))
        again = await db.ensure_cube_pool(pool)
        check("повторно пул не создаётся", again == 0, str(again))
        rows = await db.cube_pool_rows()
        codes = cr.pick_run_codes(types, rows, rng)
        check("30 кодов", len(codes) == 30)
        check("коды уникальны", len(set(codes)) == 30)
        by_code = {r["code"]: r["type"] for r in rows}
        def _cls(kind):
            return "special" if kind in config.CUBE_SPECIAL_KINDS else kind
        check("типы кодов совпадают с порядком", all(_cls(by_code[c]) == t for c, t in zip(codes, types)))

        print("3. Попытки")
        check("без 1000 очков первый заход без ключа — нет ключа", await db.cube_take_attempt(UID) == "no_key")
        await db.add_reputation(UID, config.CUBE_FACTION_KEY, config.CUBE_FREE_KEY_MIN_REP)
        check("с 1000 очков первый заход бесплатный", await db.cube_take_attempt(UID) == "ok")
        check("второй без ключа — нет ключа", await db.cube_take_attempt(UID) == "no_key")
        key = await db.get_item_by_name(config.KNIGHTS_KEY_NAME)
        if key is None:
            await db.ensure_knights_items()
            key = await db.get_item_by_name(config.KNIGHTS_KEY_NAME)
        await db.add_inventory_item(UID, key["id"], config.CUBE_ATTEMPTS_PER_DAY)
        results = [await db.cube_take_attempt(UID) for _ in range(config.CUBE_ATTEMPTS_PER_DAY - 1)]
        check("с ключами до лимита — ok", all(r == "ok" for r in results), str(results))
        check("после лимита — отказ", await db.cube_take_attempt(UID) == "limit")

        print("4. Состояние забега")
        check("забега нет", await db.get_cube_run(UID) is None)
        await db.start_cube_run(UID, codes, types, 100)
        run = await db.get_cube_run(UID)
        check("забег создан, pos = 0", run is not None and run["pos"] == 0)
        check("hp сохранён", run["hp"] == 100)
        await db.update_cube_run(UID, pos=3, hp=77, enemy_key="cube_basic_2", enemy_hp=20)
        run = await db.get_cube_run(UID)
        check("поля обновляются", run["pos"] == 3 and run["hp"] == 77 and run["enemy_key"] == "cube_basic_2")
        await db.end_cube_run(UID)
        check("забег завершён", await db.get_cube_run(UID) is None)

        print("5. Заглушки по типам")
        from database.db import ensure_cube_placeholder_enemies
        await ensure_cube_placeholder_enemies()
        ok = True
        for room_type in ("basic", "strong", "sub_boss", "boss"):
            key_name = cr.enemy_key_for(room_type, random.Random(1))
            row = await db.get_source_enemy_by_key("newyear", key_name, "cube")
            ok = ok and row is not None
        check("заглушка для каждого типа боя есть", ok)
        check("для ловушки и пустой комнаты боя нет", cr.enemy_key_for("trap") is None
              and cr.enemy_key_for("empty") is None)
    finally:
        await db.close_db()

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
