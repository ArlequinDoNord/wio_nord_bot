"""Smoke v0.56.2: одноразовый компенсационный ключ куба.

Проверяет:
1. Пилот, заходивший в куб без гибели и прохода (оплот закрыт), получает один ключ.
2. Пилот с открытым оплотом (intro_seen = 1) ключ не получает.
3. Пилот, не заходивший в куб, ключ не получает.
4. Повторный запуск ничего не выдаёт (ключ настройки cube_key_compensation_v1).

Запуск: .venv\\Scripts\\python.exe smoke_375.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke375.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

LOCKED, OPENED, NOCUBE = 375001, 375002, 375003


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
            print(f"  OK   {name}")
        else:
            failed += 1
            print(f"  FAIL {name} {extra}")

    async def key_count(uid):
        key = await db.get_item_by_name(config.KNIGHTS_KEY_NAME)
        inv = await db.get_inventory_item(uid, key["id"])
        return int(inv["quantity"]) if inv else 0

    try:
        await db.ensure_knights_items()
        for uid in (LOCKED, OPENED, NOCUBE):
            await db.add_user(uid, f"smoke375_{uid}", "Smoke", "")
        conn = await db.get_db()
        for uid in (LOCKED, OPENED):
            await conn.execute("INSERT INTO cube_daily (user_id, day, attempts, free_used) VALUES (?, ?, 1, 0)",
                               (uid, db._cube_day()))
        await conn.commit()
        await db.cube_open_faction(OPENED)

        print("1. Выдача")
        users = await db.grant_cube_compensation_keys()
        check("выдано пилоту с закрытым оплотом", LOCKED in users, str(users))
        check("не выдано пилоту с открытым оплотом", OPENED not in users)
        check("не выдано пилоту без захода", NOCUBE not in users)
        check("ключ у закрытого пилота — 1", await key_count(LOCKED) == 1)
        check("у открытого ключа нет", await key_count(OPENED) == 0)
        check("у пилота без захода ключа нет", await key_count(NOCUBE) == 0)

        print("2. Повтор")
        check("повторный запуск пуст", await db.grant_cube_compensation_keys() == [])
        check("ключ не задвоен", await key_count(LOCKED) == 1)
    finally:
        await db.close_db()

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
