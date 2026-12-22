"""Smoke v0.50.7: названия предметов в журналах (city_storage_log, item_transfers).

Проверяет:
1. Поступление на склад пишет item_name.
2. Снятие со склада пишет item_name.
3. Запись передачи (log_item_transfer) пишет item_name.
4. Повторный запуск миграции дозаполняет item_name у старых строк без имени.

Запуск: .venv\\Scripts\\python.exe smoke_340.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke340.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    import config
    import database.db as db

    await db.init_db()
    passed = 0
    failed = 0

    def check(name, cond, extra=""):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name} {extra}")

    await db.ensure_knights_items()
    item = await db.get_item_by_name(config.KNIGHTS_BALSAM_NAME)
    conn = await db.get_db()

    await db.add_city_storage(item["id"], 3, "smoke_in")
    cur = await conn.execute("SELECT item_name FROM city_storage_log WHERE source = 'smoke_in' ORDER BY id DESC LIMIT 1")
    row = await cur.fetchone()
    check("поступление на склад: item_name", row is not None and row["item_name"] == config.KNIGHTS_BALSAM_NAME)

    taken = await db.take_city_storage(item["id"], 1, "smoke_out")
    cur = await conn.execute("SELECT item_name FROM city_storage_log WHERE source = 'smoke_out' ORDER BY id DESC LIMIT 1")
    row = await cur.fetchone()
    check("снятие со склада: item_name", taken == 1 and row is not None and row["item_name"] == config.KNIGHTS_BALSAM_NAME)

    await db.log_item_transfer(1, 2, item["id"], 1, 0, "smoke_transfer")
    cur = await conn.execute("SELECT item_name FROM item_transfers WHERE source = 'smoke_transfer' ORDER BY id DESC LIMIT 1")
    row = await cur.fetchone()
    check("передача: item_name", row is not None and row["item_name"] == config.KNIGHTS_BALSAM_NAME)

    await conn.execute("UPDATE item_transfers SET item_name = NULL WHERE source = 'smoke_transfer'")
    await conn.execute("UPDATE city_storage_log SET item_name = NULL WHERE source = 'smoke_in'")
    await conn.commit()
    await db.init_db()
    cur = await conn.execute("SELECT item_name FROM item_transfers WHERE source = 'smoke_transfer'")
    row = await cur.fetchone()
    check("миграция дозаполняет старую передачу", row is not None and row["item_name"] == config.KNIGHTS_BALSAM_NAME)
    cur = await conn.execute("SELECT item_name FROM city_storage_log WHERE source = 'smoke_in'")
    row = await cur.fetchone()
    check("миграция дозаполняет старую запись склада", row is not None and row["item_name"] == config.KNIGHTS_BALSAM_NAME)

    await db.close_db()
    print(f"\nSmoke 340: {passed} passed, {failed} failed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    try:
        asyncio.run(run())
    except SystemExit:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        from database.db import close_db
        asyncio.run(close_db())
        print(f"SMOKE ERROR: {e!r}")
        sys.exit(1)
