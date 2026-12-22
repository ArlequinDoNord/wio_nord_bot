"""Smoke v0.50.4: репутация артели перестаёт расти за распил после порога «Товарищество».

Проверяет:
1. ARTEL_REP_CAP = 300 и совпадает с порогом уровня «Товарищество».
2. Очки до порога начисляются (add_reputation), переход через порог разрешён.
3. Текст «очки уже не начисляются» есть в ru и en.
4. Обработчик распила использует ARTEL_REP_CAP (проверка по исходнику).

Запуск: .venv\\Scripts\\python.exe smoke_337.py
"""
import asyncio
import inspect
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke337.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))

UID = 991337


async def run():
    import database.db as db
    from utils.localization import STRINGS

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

    check("ARTEL_REP_CAP == 300", db.ARTEL_REP_CAP == 300)
    check("порог совпадает с «Товариществом»", db.reputation_level(db.ARTEL_REP_CAP) == "comrade")
    check("299 ещё ниже капа", db.reputation_level(db.ARTEL_REP_CAP - 1) == "friendly")

    res = await db.add_reputation(UID, "artel", 298)
    check("до порога очки начисляются", res["points"] == 298)
    res = await db.add_reputation(UID, "artel", db.ARTEL_REP_PER_LOG * 2)
    check("переход через порог разрешён", res["points"] == 302 and res["level"] == "comrade")
    check("после порога очков выше капа", await db.get_reputation(UID, "artel") >= db.ARTEL_REP_CAP)

    check("текст «очки уже не начисляются» ru", bool(STRINGS["rep.gain_capped"]["ru"].strip()))
    check("текст «очки уже не начисляются» en", bool(STRINGS["rep.gain_capped"]["en"].strip()))

    from bot.handlers import logging_site
    src = inspect.getsource(logging_site)
    check("распил использует ARTEL_REP_CAP", "ARTEL_REP_CAP" in src and "rep.gain_capped" in src)

    await db.close_db()
    print(f"\nSmoke 337: {passed} passed, {failed} failed")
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
