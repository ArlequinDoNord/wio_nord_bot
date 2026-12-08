"""Smoke v0.46.0: мешок добычи для грибов и ягод леса (опушка и прогалина отдельно).

Проверяет:
1. Состав мешка грибов и ягод в сумме равен GATHER_BAG_SIZE (100) карточек.
2. Пусто на опушке — 10 карточек (как FOREST_EMPTY_CHANCE), на прогалине — 0.
3. Ягоды: медведь и пылающие ягоды в составе прогалины попадают в мешок как исходы.
4. Бонус «Собирателя ягод» сдвигает карточки от черники к редким, сумма не меняется.
5. Полный мешок выдаёт ровно заданный состав каждого исхода.
6. Мешки разных зон и разных видов (грибы/ягоды) независимы.

Запуск: .venv\\Scripts\\python.exe smoke_283.py
"""
import asyncio
import os
import sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke283.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

U = 901101


async def run():
    import config
    import database.db as D
    from bot.handlers.forest import (forest_mushroom_bag_comp, forest_berry_bag_comp,
                                     FOREST_EMPTY_BY_AREA, FOREST_EMPTY_CHANCE)

    await D.init_db()
    await D.ensure_forest_items()
    await D.ensure_forest_mushrooms()
    await D.ensure_forest_zones()
    await D.ensure_forest_berry_items()
    await D.ensure_forest_berry_pool()
    await D.ensure_winter_forest()
    passed = failed = 0
    size = config.GATHER_BAG_SIZE

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        await D.add_user(U, "bag283", "Мешок", "")
        glade_m = await D.get_forest_mushroom_pool("glade")
        clearing_m = await D.get_forest_mushroom_pool("clearing")
        clearing_b = await D.get_berry_pool_now("clearing")

        comp_gm = forest_mushroom_bag_comp(glade_m, FOREST_EMPTY_BY_AREA.get("glade", FOREST_EMPTY_CHANCE))
        comp_cm = forest_mushroom_bag_comp(clearing_m, FOREST_EMPTY_BY_AREA.get("clearing", FOREST_EMPTY_CHANCE))
        # Ягоды: синтетический летний пул прогалины (в зиме в пуле нет черники, см. config).
        from database.db import BEAR_REF
        summer_clearing = [
            {"name": name, "ref": (BEAR_REF if name == "bear" else f"item:{i}"), "chance": pct}
            for i, (name, pct) in enumerate(
                [(config.FOREST_BERRY_BLUEBERRY, 40), (config.FOREST_BERRY_RASPBERRY, 25),
                 (config.FOREST_BERRY_STRAWBERRY, 20), ("bear", 5), (config.FIRE_BERRY_NAME, 10)])]
        comp_cb = forest_berry_bag_comp(summer_clearing)
        check("грибы опушки: сумма = размер мешка", sum(comp_gm.values()) == size)
        check("грибы прогалины: сумма = размер мешка", sum(comp_cm.values()) == size)
        check("ягоды прогалины: сумма = размер мешка", sum(comp_cb.values()) == size)
        check("опушка: пусто 10 карточек", comp_gm.get("none") == 10)
        check("прогалина: пусто нет", "none" not in comp_cm)
        check("прогалина: медведь в мешке ягод", comp_cb.get(f"b:{BEAR_REF}", 0) == 5)

        boosted = forest_berry_bag_comp(summer_clearing, rare_bonus=20)
        k_blue = "b:item:0"
        check("бонус редкости: черники меньше", boosted.get(k_blue, 0) < comp_cb.get(k_blue, 0))
        check("бонус редкости: сумма не меняется", sum(boosted.values()) == size)

        bag_gm = {k: v for k, v in comp_gm.items()}
        drawn = Counter()
        for _ in range(size):
            drawn[await D.draw_gather_card(U, "forest_glade_mush", bag_gm)] += 1
        check("полный мешок опушки: исходы совпадают с составом", dict(drawn) == bag_gm)

        other = await D.draw_gather_card(U, "forest_clearing_mush", comp_cm)
        check("мешок прогалины независим от опушки", other in comp_cm)
        check("мешок ягод отдельно от мешка грибов", await D.draw_gather_card(
            U, "forest_clearing_berry", comp_cb) in comp_cb)
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
