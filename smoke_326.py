"""Smoke v0.48.9: снежки не выводят пилота ниже 35 ОД.

Проверяет:
1. При 36 ОД ледяной снежок (сила 4) снимает 1 ОД — до 35, дальше не снимает.
2. При 35 и ниже (34, 35) попадание ОД не снимает; морозный счётчик всё равно растёт.
3. Обычное попадание с большим запасом ОД снимает полную силу (40 → 36).
4. Попадание, которое упирается в порог, снимает до порога (38 → 35).

Запуск: .venv\\Scripts\\python.exe smoke_326.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke326.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

A = 896001
B = 896002


async def run():
    from database.db import (init_db, close_db, add_user, update_user, get_user, get_db,
                             throw_snowball, SNOW_AP_FLOOR)

    await init_db()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    async def give(power):
        conn = await get_db()
        await conn.execute("INSERT INTO snowballs (user_id, power) VALUES (?, ?)", (A, power))
        await conn.commit()

    async def hit(ap_now, power):
        await update_user(B, ap=ap_now)
        await give(power)
        before_frost = int((await get_user(B))["frost_hits"] or 0)
        res = await throw_snowball(A, B, roll=0)
        after = int((await get_user(B))["ap"])
        frost = int((await get_user(B))["frost_hits"] or 0)
        return res, after, frost - before_frost

    try:
        await add_user(A, "snow_a", "Метатель", "")
        await add_user(B, "snow_b", "Цель", "")
        check("порог 35", SNOW_AP_FLOOR == 35)

        res, after, dfrost = await hit(36, 4)
        check("36 ОД ледяной снежок → 35", res["hit"] and after == 35)
        check("снято ровно 1 ОД", res["ap_taken"] == 1)

        res, after, dfrost = await hit(34, 4)
        check("34 ОД не снимаются", after == 34 and res["ap_taken"] == 0)
        check("морозный счётчик растёт и без снятия", dfrost == 1)

        res, after, dfrost = await hit(35, 4)
        check("35 ОД не снимаются", after == 35 and res["ap_taken"] == 0)

        res, after, _ = await hit(40, 4)
        check("40 ОД − сила снежка (4, +1 держателю регалии) = остаток",
              res["power"] in (4, 5) and after == 40 - res["power"] and res["ap_taken"] == res["power"])

        res, after, _ = await hit(38, 4)
        check("38 ОД снимает только до порога 35", after == 35 and res["ap_taken"] == 3)
    finally:
        await close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
