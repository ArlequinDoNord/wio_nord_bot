"""Smoke 302: роспуск клана чистит клановую библиотеку (баг аудита v0.47.8).

Проверяет:
1. delete_clan удаляет книги клановой библиотеки (clan_library_books).
2. delete_clan удаляет рецепты клановой библиотеки (clan_recipes).
3. Книги другого клана не затрагиваются.

Запуск: .venv\\Scripts\\python.exe smoke_302.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke302.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    from database.db import (
        init_db, close_db, add_user, create_clan, delete_clan, get_db,
    )

    await init_db()
    passed = 0
    failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"  ok   {name}")
        else:
            failed += 1
            print(f"  FAIL {name}")

    leader_a, leader_b = 302001, 302002
    await add_user(leader_a, "c302a", "Глава А", "")
    await add_user(leader_b, "c302b", "Глава Б", "")
    clan_a = await create_clan("clan", "Клан А", "", leader_a)
    clan_b = await create_clan("clan", "Клан Б", "", leader_b)

    conn = await get_db()
    for clan in (clan_a, clan_b):
        await conn.execute(
            "INSERT INTO clan_library_books (clan_id, book_item_id, added_by, added_at) VALUES (?, ?, ?, ?)",
            (clan, 999001, leader_a, 0))
        await conn.execute(
            "INSERT OR IGNORE INTO clan_recipes (clan_id, recipe_id, donated_by) VALUES (?, ?, ?)",
            (clan, 999002, leader_a))
    await conn.commit()

    await delete_clan(clan_a)

    async def count(table, clan):
        row = await (await conn.execute(
            f"SELECT COUNT(*) AS c FROM {table} WHERE clan_id = ?", (clan,))).fetchone()
        return int(row["c"])

    check("книги распущенного клана удалены", await count("clan_library_books", clan_a) == 0)
    check("рецепты распущенного клана удалены", await count("clan_recipes", clan_a) == 0)
    check("книги другого клана на месте", await count("clan_library_books", clan_b) == 1)

    await close_db()
    print(f"\nИТОГО: {passed} ok, {failed} FAIL")
    for suffix in ("", "-wal", "-shm"):
        try:
            os.remove(_TEST_DB + suffix)
        except OSError:
            pass
    return 1 if failed else 0


if __name__ == "__main__":
    _code = 0
    try:
        _code = asyncio.run(run()) or 0
    except Exception:
        import traceback
        traceback.print_exc()
        _code = 1
    finally:
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(_code)
