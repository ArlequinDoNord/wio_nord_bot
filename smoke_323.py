"""Smoke v0.48.9: прочность крепости от уровня снежков и ледяная крепость.

Проверяет:
1. Таблица прочности: 1 уровень — 15 (база), 2 — 17, 3 — 19, 4 — 23.
2. Крепость строится из самых старых 20 снежков; прочность — по самому слабому.
3. Ледяная крепость только когда все 20 снежков 4 уровня; состояния ice / ice_snowman1 / ice_snowman2.
4. Обычная крепость (слабый снежок в комплекте) сохраняет вид «fort».
5. Разрушение ледяной крепости снимает признак ледяной.
6. Тексты состояний есть в ru и en.

Запуск: .venv\\Scripts\\python.exe smoke_323.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke323.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

A = 893001
B = 893002
C = 893003
D = 893004


async def run():
    from database.db import (init_db, close_db, add_user, get_db, build_snow_fort, build_snowman,
                             get_snow_defense, snow_defense_state, snow_fort_absorb, throw_snowball,
                             snowball_count, SNOW_FORT_COST, SNOW_FORT_ABSORB)
    from utils.localization import STRINGS

    await init_db()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    async def give(uid, powers):
        conn = await get_db()
        for p in powers:
            await conn.execute("INSERT INTO snowballs (user_id, power) VALUES (?, ?)", (uid, p))
        await conn.commit()

    try:
        for uid, name in ((A, "fa"), (B, "fb"), (C, "fc"), (D, "fd")):
            await add_user(uid, name, "Строитель", "")

        check("1 уровень — 15", snow_fort_absorb(1) == SNOW_FORT_ABSORB == 15)
        check("2 уровень — 17", snow_fort_absorb(2) == 17)
        check("3 уровень — 19", snow_fort_absorb(3) == 19)
        check("4 уровень (ледяная) — 23", snow_fort_absorb(4) == 23)

        await give(A, [2] * SNOW_FORT_COST)
        ok, code = await build_snow_fort(A)
        d = await get_snow_defense(A)
        check("крепость из 2 уровня построена", ok and code == "ok")
        check("прочность 17 у крепости из 2 уровня", d["fort_absorb"] == 17)
        check("крепость из 2 уровня не ледяная", d["fort_icy"] == 0)
        check("вид обычной крепости", snow_defense_state(d) == "fort")

        await give(B, [4] * (SNOW_FORT_COST - 1) + [1])
        ok, _ = await build_snow_fort(B)
        d = await get_snow_defense(B)
        check("слабый снежок в комплекте снижает прочность до 15", ok and d["fort_absorb"] == 15)
        check("слабый снежок — обычная крепость", d["fort_icy"] == 0 and snow_defense_state(d) == "fort")

        await give(C, [4] * (SNOW_FORT_COST + 20))
        ok, _ = await build_snow_fort(C)
        d = await get_snow_defense(C)
        check("ледяная крепость построена", ok and d["fort_absorb"] == 23 and d["fort_icy"] == 1)
        check("вид ледяной крепости", snow_defense_state(d) == "ice")
        await build_snowman(C)
        check("ледяная с одним снеговиком", snow_defense_state(await get_snow_defense(C)) == "ice_snowman1")
        await build_snowman(C)
        check("ледяная с двумя снеговиками", snow_defense_state(await get_snow_defense(C)) == "ice_snowman2")

        conn = await get_db()
        await conn.execute("UPDATE snow_defense SET fort_absorb = 1 WHERE user_id = ?", (C,))
        await conn.commit()
        await give(D, [4])
        res = await throw_snowball(D, C, roll=0)
        check("ледяная крепость рушится", res and res["fort_destroyed"])
        d = await get_snow_defense(C)
        check("после разрушения признак ледяной снят", d["fort"] == 0 and d["fort_icy"] == 0)

        for key in ("snow.state.ice", "snow.state.ice_snowman1", "snow.state.ice_snowman2"):
            entry = STRINGS.get(key, {})
            check(f"текст {key} есть в ru и en", bool(entry.get("ru")) and bool(entry.get("en")))
        check("снежков у A списаны", await snowball_count(A) == 0)
    finally:
        await close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
