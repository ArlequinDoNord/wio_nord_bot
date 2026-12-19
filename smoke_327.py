"""Smoke v0.48.9: «ледяной покров» — +1 ОД к ресурсным активностям.

Проверяет:
1. С «ледяным покровом» рубка деревьев, шахта, рыбалка и сбор в лесу дороже на 1 ОД.
2. Без состояния цены прежние.
3. Баф похлёбки (−2 ОД на рубку) складывается с надбавкой.
4. Другие морозные состояния (снежная корка, обморожение) цену не меняют.

Запуск: .venv\\Scripts\\python.exe smoke_327.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke327.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

A = 897001


async def run():
    from config import (ICE_COAT_RESOURCE_AP, LOGGING_AP_COST, MINE_AP_COST, FISH_AP_COST,
                        ARTEL_SOUP_AP_BONUS)
    from database.db import (init_db, close_db, add_user, set_user_state, remove_user_state,
                             gather_ap_cost, resource_ap_cost, ice_coat_ap_extra, get_db)
    from bot.handlers.forest import _forest_ap

    await init_db()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        await add_user(A, "ice_a", "Покров", "")
        check("надбавка 1 ОД", ICE_COAT_RESOURCE_AP == 1)

        log_base = await gather_ap_cost(A, "logging", LOGGING_AP_COST)
        mine_base = await gather_ap_cost(A, "mining", MINE_AP_COST)
        fish_base = await resource_ap_cost(A, FISH_AP_COST)
        forest_base = await _forest_ap(A, {"ap_cost": 2})

        check("без состояния надбавки нет", await ice_coat_ap_extra(A) == 0)

        await set_user_state(A, "ледяной покров", 60, reason="тест")
        check("состояние даёт надбавку", await ice_coat_ap_extra(A) == 1)
        check("рубка +1 ОД", await gather_ap_cost(A, "logging", LOGGING_AP_COST) == log_base + 1)
        check("шахта +1 ОД", await gather_ap_cost(A, "mining", MINE_AP_COST) == mine_base + 1)
        check("рыбалка +1 ОД", await resource_ap_cost(A, FISH_AP_COST) == fish_base + 1)
        check("сбор в лесу +1 ОД", await _forest_ap(A, {"ap_cost": 2}) == forest_base + 1)

        await set_user_state(A, "ледяной покров", 60, reason="тест")
        check("повторное наложение не копит", await ice_coat_ap_extra(A) == 1)

        await remove_user_state(A, "ледяной покров", reason="тест")
        await set_user_state(A, "снежная корка", 60, reason="тест")
        await set_user_state(A, "обморожение", 60, reason="тест")
        check("корка и обморожение цену не меняют",
              await gather_ap_cost(A, "logging", LOGGING_AP_COST) == log_base
              and await resource_ap_cost(A, FISH_AP_COST) == fish_base)

        await set_user_state(A, "ледяной покров", 60, reason="тест")
        conn = await get_db()
        await conn.execute("UPDATE users SET gather_buff_left = 5 WHERE user_id = ?", (A,))
        await conn.commit()
        check("баф похлёбки складывается с надбавкой",
              await gather_ap_cost(A, "logging", LOGGING_AP_COST)
              == max(1, LOGGING_AP_COST - ARTEL_SOUP_AP_BONUS) + 1)
        check("баф не трогает шахту", await gather_ap_cost(A, "mining", MINE_AP_COST) == mine_base + 1)
    finally:
        await close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
