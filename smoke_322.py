# -*- coding: utf-8 -*-
"""Smoke 322 — кирка второго ранга даёт −1 ОД на руду (gather_ap_cost, activity 'mining').

Проверяем:
- без кирки второго ранга руда стоит базу (MINE_AP_COST);
- с киркой второго ранга в инвентаре — на 1 ОД дешевле;
- рубка (activity 'logging') кирку не учитывает;
- кирка в инвентаре 0 штук не даёт скидки.

Прогон: .\\.venv\\Scripts\\python.exe smoke_322.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke322.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    from database.db import (init_db, close_db, add_user, get_item_by_name, add_inventory_item,
                             remove_inventory_item, gather_ap_cost)
    import database.db as D
    from config import MINE_PICKAXE2_NAME, MINE_AP_COST, LOGGING_AP_COST

    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"  OK  {name}")
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        await init_db()
        from database.db import ensure_mine_items
        await ensure_mine_items()
        U = 9992322
        await add_user(U, "pick322", "Шахтёр", "Тест")
        pick2 = await get_item_by_name(MINE_PICKAXE2_NAME)

        print("\n1. Без кирки второго ранга")
        check("руда стоит базу", await gather_ap_cost(U, "mining", MINE_AP_COST) == MINE_AP_COST)

        print("\n2. С киркой второго ранга")
        await add_inventory_item(U, pick2["id"], 1)
        check("руда −1 ОД",
              await gather_ap_cost(U, "mining", MINE_AP_COST) == MINE_AP_COST - 1)
        check("рубка не меняется",
              await gather_ap_cost(U, "logging", LOGGING_AP_COST) == LOGGING_AP_COST)

        print("\n3. Кирка израсходована")
        await remove_inventory_item(U, pick2["id"], 1)
        check("скидки нет",
              await gather_ap_cost(U, "mining", MINE_AP_COST) == MINE_AP_COST)
    finally:
        await close_db()

    print(f"\nИТОГО: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
