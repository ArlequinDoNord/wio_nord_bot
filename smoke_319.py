# -*- coding: utf-8 -*-
"""Smoke 319 — журнал крафта (craft_log) и суточный снимок экономики (economy_snapshot).

Проверяем:
- log_craft пишет строку с рецептом, количеством, ОД и станцией;
- take_economy_snapshot пишет одну строку за игровые сутки и обновляет её (upsert);
- craft_log входит в очищаемые журналы, economy_snapshot не чистится.

Прогон: .\\.venv\\Scripts\\python.exe smoke_319.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke319.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    from database.db import (init_db, close_db, add_user, get_db, log_craft,
                             take_economy_snapshot, today_report_day, PRUNABLE_LOG_TABLES)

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
        U = 9992319
        await add_user(U, "craft319", "Повар", "Тест")

        print("\n1. Журнал крафта")
        recipe = {"id": 7, "name": "Энергетик", "result_item_name": "Энергетик",
                  "ap_cost": 15, "required_expansion": "kitchen"}
        await log_craft(U, recipe, 1)
        conn = await get_db()
        row = await (await conn.execute(
            "SELECT * FROM craft_log WHERE user_id = ?", (U,))).fetchone()
        check("строка записана", row is not None)
        check("рецепт и результат", row is not None and row["recipe_name"] == "Энергетик"
              and row["result_item_name"] == "Энергетик" and row["result_qty"] == 1)
        check("ОД и станция", row is not None and row["ap_cost"] == 15 and row["station"] == "kitchen")

        print("\n2. Суточный снимок экономики")
        check("снимок за сутки записан", await take_economy_snapshot())
        await take_economy_snapshot()
        day = today_report_day()
        cnt = (await (await conn.execute(
            "SELECT COUNT(*) AS c FROM economy_snapshot WHERE day = ?", (day,))).fetchone())["c"]
        check("повторный снимок не дублирует строку за сутки", cnt == 1)
        snap = await (await conn.execute(
            "SELECT * FROM economy_snapshot WHERE day = ?", (day,))).fetchone()
        check("снимок содержит баланс казны и игроков",
              snap is not None and snap["players"] >= 1 and snap["players_nm"] is not None)

        print("\n3. Очистка журналов")
        check("craft_log в очищаемых журналах", "craft_log" in PRUNABLE_LOG_TABLES)
        check("economy_snapshot не в очищаемых журналах", "economy_snapshot" not in PRUNABLE_LOG_TABLES)
    finally:
        await close_db()

    print(f"\nИТОГО: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
