"""Smoke v0.56.1: оплот рыцарей открывается и после прохода куба, не только после гибели.

Проверяет:
1. Новый пилот: оплота нет.
2. cube_open_faction открывает оплот без учёта гибели (deaths остаётся 0).
3. Потом гибель не считается первой (магистр уже открыт) и не ломает флаг.
4. Проход куба вызывает открытие оплота (_cube_finish_run содержит cube_open_faction).

Запуск: .venv\\Scripts\\python.exe smoke_374.py
"""
import asyncio
import inspect
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke374.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

UID = 374001


async def run():
    import database.db as db
    from bot.handlers import cube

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
        await db.add_user(UID, "smoke374", "Smoke", "")

        print("1. Новый пилот")
        check("оплота нет", await db.cube_faction_open(UID) is False)

        print("2. Открытие без гибели")
        await db.cube_open_faction(UID)
        check("оплот открыт", await db.cube_faction_open(UID) is True)
        conn = await db.get_db()
        cur = await conn.execute("SELECT deaths FROM cube_progress WHERE user_id = ?", (UID,))
        check("гибелей 0", int((await cur.fetchone())["deaths"]) == 0)

        print("3. Гибель после открытия")
        first = await db.cube_on_death(UID)
        check("гибель не первая", first is False)
        check("оплот остаётся открыт", await db.cube_faction_open(UID) is True)

        print("4. Проход куба открывает оплот")
        check("_cube_finish_run вызывает cube_open_faction",
              "cube_open_faction" in inspect.getsource(cube._cube_finish_run))
    finally:
        await db.close_db()

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
