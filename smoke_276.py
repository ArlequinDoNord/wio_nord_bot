"""Smoke v0.44.12: переработка ягод по аналогии с грибами, эссенция ягод реже.

Проверяет:
1. Сырые ягоды из инвентаря попадают в список переработки, грибы туда не попадают.
2. Съедобная ягода («Клюква») перерабатывается в ягодный порошок (2–3 шт. за ягоду), ОД списываются.
3. Режим «все»: все ягоды вида перерабатываются за один раз.
4. Ядовитая ягода («Паслён») даёт ядовитый ягодный порошок.
5. Шанс эссенции ягод вдвое ниже грибного: Боярышник 4%, Бересклет 8% (грибы — 8% и 17%).
6. Незнакомая ягода получает параметры по редкости.

Запуск: .venv\\Scripts\\python.exe smoke_276.py
"""
import asyncio
import os
import random
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke276.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

U = 900501


async def run():
    import database.db as D
    from utils.crafting import (process_berries, get_user_raw_berries, berry_powder_spec,
                                mushroom_powder_spec, BERRY_HEAL_POWDER_NAME,
                                BERRY_POISON_POWDER_NAME)

    await D.init_db()
    await D.ensure_forest_items()
    await D.ensure_forest_mushrooms()
    await D.ensure_forest_zones()
    await D.ensure_forest_berry_items()
    await D.ensure_forest_berry_pool()
    await D.ensure_winter_forest()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        await D.add_user(U, "berries", "Тест", "")
        conn = await D.get_db()
        await conn.execute("UPDATE users SET ap = 50 WHERE user_id = ?", (U,))
        await conn.commit()
        await D.learn_processing_skill(U, "edible_berry")
        await D.learn_processing_skill(U, "toxic_berry")

        klyukva = await D.get_item_by_name("Клюква")
        paslen = await D.get_item_by_name("Паслён сладко-горький")
        mushroom = await D.get_item_by_name("Чага")
        await D.add_inventory_item(U, klyukva["id"], 3)
        await D.add_inventory_item(U, paslen["id"], 1)
        await D.add_inventory_item(U, mushroom["id"], 2)

        raw = await get_user_raw_berries(U)
        names = {b["name"] for b in raw}
        check("клюква и паслён в списке ягод", {"Клюква", "Паслён сладко-горький"} <= names)
        check("чага (гриб) не попала в список ягод", "Чага" not in names)

        powder_before = await D.get_inventory_item(U, (await D.get_item_by_name(BERRY_HEAL_POWDER_NAME))["id"])
        before_q = powder_before["quantity"] if powder_before else 0
        out = await process_berries(U, klyukva["id"], mode="all", rng=random.Random(1))
        check("режим «все»: обработаны все 3 клюквы", out["processed_count"] == 3)
        pwd = await D.get_inventory_item(U, (await D.get_item_by_name(BERRY_HEAL_POWDER_NAME))["id"])
        gained = pwd["quantity"] - before_q
        check("порошка получено в диапазоне 6–9 (3 клюквы по 2–3)", 6 <= gained <= 9)
        check("клюква полностью израсходована", not any(
            b["name"] == "Клюква" for b in await get_user_raw_berries(U)))

        out2 = await process_berries(U, paslen["id"], mode="1", rng=random.Random(2))
        check("паслён даёт ядовитый ягодный порошок",
              out2["powder_name"] == BERRY_POISON_POWDER_NAME)
        check("паслён: 1 ягода = 1 ОД", out2["ap_spent"] == 1)

        ap_after = int((await D.get_user(U))["ap"])
        check("ОД списаны: 3 + 1 = 4 из 50", ap_after == 46)

        check("боярышник: эссенция 4%", berry_powder_spec("Боярышник", 3, "edible")["essence_chance"] == 4)
        check("бересклет: эссенция 8%", berry_powder_spec("Бересклет бородавчатый", 4, "toxic")["essence_chance"] == 8)
        check("грибная эссенция не тронута: дрожалка 8%",
              mushroom_powder_spec("Дрожалка оранжевая", 3, "edible")["essence_chance"] == 8)
        unknown = berry_powder_spec("Неизвестная ягода", 4, "edible")
        check("незнакомая ягода 4 редкости — эссенция 8%", unknown["essence_chance"] == 8)
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
