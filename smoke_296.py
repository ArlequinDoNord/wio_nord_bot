"""Smoke v0.47.2: журнал поступлений на городской склад.

Проверяет:
1. Каждое поступление пишет строку журнала с количеством и источником.
2. Сумма журнала по предмету равна остатку на складе (city_storage.qty).
3. Нулевое или отрицательное поступление ничего не пишет.
4. get_city_storage_log отдаёт записи по предмету, новые сверху.

Запуск: .venv\\Scripts\\python.exe smoke_296.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke296.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    import database.db as D

    await D.init_db()
    await D.ensure_forest_items()
    await D.ensure_forest_mushrooms()
    await D.ensure_forest_zones()
    await D.ensure_forest_berry_items()
    await D.ensure_forest_berry_pool()
    await D.ensure_winter_forest()
    await D.ensure_mine_items()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        ore = await D.get_item_by_name("Солевая руда")
        await D.add_city_storage(ore["id"], 5)
        await D.add_city_storage(ore["id"], 3, source="sale_treasury")
        await D.add_city_storage(ore["id"], 0)
        await D.add_city_storage(ore["id"], -2)

        log = await D.get_city_storage_log(ore["id"])
        check("два поступления в журнале", len(log) == 2)
        check("новые сверху", int(log[0]["qty"]) == 3 and log[0]["source"] == "sale_treasury")
        check("источник по умолчанию — sale", log[1]["source"] == "sale")
        conn = await D.get_db()
        row = await (await conn.execute("SELECT qty FROM city_storage WHERE item_id = ?", (ore["id"],))).fetchone()
        check("сумма журнала равна остатку", sum(int(r["qty"]) for r in log) == int(row["qty"]) == 8)
        check("журнал по всем предметам тоже пишет", len(await D.get_city_storage_log()) == 2)
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
