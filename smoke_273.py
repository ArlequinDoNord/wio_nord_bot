"""Smoke v0.44.10: зимой активности в лесу дороже на 1 ОД.

Проверяет:
1. Зимой цена поиска в лесу = цена зоны + FOREST_WINTER_AP_SURCHARGE.
2. Летом цена не меняется.
3. Цена зоны берётся из зоны (ap_cost), при пустом — FOREST_AP_COST.

Запуск: .venv\\Scripts\\python.exe smoke_273.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke273.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

U = 900301


async def run():
    import config
    import database.db as D
    from bot.handlers import forest as F

    await D.init_db()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    real_season = F.season_key
    try:
        await D.add_user(U, "winter_forest", "Тест", "")
        zone = {"ap_cost": 4}

        F.season_key = lambda now=None: "winter"
        winter = await F._forest_ap(U, zone)
        check("зимой: цена зоны + 1", winter == 4 + config.FOREST_WINTER_AP_SURCHARGE)

        F.season_key = lambda now=None: "summer"
        summer = await F._forest_ap(U, zone)
        check("летом: цена зоны без надбавки", summer == 4)

        F.season_key = lambda now=None: "winter"
        check("пустая цена зоны — базовая FOREST_AP_COST + 1",
              await F._forest_ap(U, {}) == config.FOREST_AP_COST + config.FOREST_WINTER_AP_SURCHARGE)
    finally:
        F.season_key = real_season
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
