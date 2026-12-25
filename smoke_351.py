"""Smoke v0.52.1: заглушки врагов ледяного куба (ensure_cube_placeholder_enemies).

Проверяет:
1. Создаётся 8 врагов: 3 базовых, 3 сильных, саб-босс, главный босс (ключи cube_*).
2. Все заглушки скрыты (enabled = 0), игроку не видны.
3. Повторный вызов ничего не создаёт (идемпотентно).
4. Враги лежат в источнике newyear со spot = 'cube', HP возрастает по группам.

Запуск: .venv\\Scripts\\python.exe smoke_351.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke351.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


async def run():
    import database.db as db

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
        print("1. Создание заглушек")
        added = await db.ensure_cube_placeholder_enemies()
        check("создано 9 врагов", added == 9, str(added))
        keys = [k for k, *_ in db.CUBE_PLACEHOLDER_ENEMIES]
        rows = {}
        for key in keys:
            rows[key] = await db.get_source_enemy_by_key("newyear", key, "cube")
        check("все ключи найдены", all(rows[k] is not None for k in keys))
        check("состав: 3 базовых, 3 сильных, саб-босс, босс, барс",
              [k.split("_")[1] for k in keys] == ["basic"] * 3 + ["strong"] * 3 + ["sub", "boss", "bars"])

        print("2. Скрытость")
        check("все заглушки выключены (enabled = 0)",
              all(rows[k] is not None and int(rows[k]["enabled"]) == 0 for k in keys))

        print("3. Идемпотентность")
        again = await db.ensure_cube_placeholder_enemies()
        check("повторный вызов ничего не создаёт", again == 0, str(again))

        print("4. Источник и HP")
        check("spot = cube", all(rows[k]["spot"] == "cube" for k in keys))
        basic_hp = [rows[k]["hp"] for k in keys[:3]]
        strong_hp = [rows[k]["hp"] for k in keys[3:6]]
        check("HP базовых растёт", basic_hp == sorted(basic_hp) and len(set(basic_hp)) == 3, str(basic_hp))
        check("сильные крепче базовых", min(strong_hp) > max(basic_hp), f"{strong_hp} vs {basic_hp}")
        check("босс крепче саб-босса", rows["cube_boss"]["hp"] > rows["cube_sub_boss"]["hp"])
    finally:
        await db.close_db()

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
