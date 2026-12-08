"""Smoke v0.46.0: разделка рыбы и мяса на кухне (требуха, ломтики, филе, изысканное филе).

Проверяет:
1. Рыба редкости 1 даёт только ломтики; редкости 2 — филе 45% / изысканное 5%; редкости 3 — 25% / 45%.
2. Мясо кабана и змеи: филе 3%, изысканное 0%; моллюска и медведя — 40% / 5%.
3. Разделка без рецепта отказывает, ОД не списываются.
4. После изучения рецепта разделка даёт требуху на каждую рыбу (рыбную) и ломтики 2–4 или филе.
5. Филе → 4 ломтика, изысканное филе → 7 ломтиков (одна сторона).
6. Медведь: один бросок — мясо 30%, шкура 50%, остальное пусто.
7. Водоросли не разделываются.

Запуск: .venv\\Scripts\\python.exe smoke_285.py
"""
import asyncio
import os
import random
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke285.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

U = 901301


async def run():
    import config
    import database.db as D
    from utils import cutting as C
    from utils.crafting import CraftError
    from bot.handlers.forest import roll_bear_loot

    await D.init_db()
    await D.ensure_forest_items()
    await D.ensure_forest_mushrooms()
    await D.ensure_forest_zones()
    await D.ensure_forest_berry_items()
    await D.ensure_forest_berry_pool()
    await D.ensure_winter_forest()
    await D.ensure_water_fish()
    await D.ensure_cutting_items()
    await D.ensure_cutting_recipes()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        check("таблица рыбы: редкость 1 — только ломтики",
              C.FISH_CUT_TABLE[1] == {"fillet": 0, "exquisite": 0})
        check("таблица рыбы: редкость 2 — 45/5", C.FISH_CUT_TABLE[2] == {"fillet": 45, "exquisite": 5})
        check("таблица рыбы: редкость 3 — 25/45", C.FISH_CUT_TABLE[3] == {"fillet": 25, "exquisite": 45})
        check("таблица рыбы: редкость 4 (форель) — 25 обычное / 75 изысканное",
              C.FISH_CUT_TABLE[4] == {"fillet": 25, "exquisite": 75})
        check("мясо кабана: филе 3, изысканное 0", C.MEAT_CUT_TABLE["boar"] == {"fillet": 3, "exquisite": 0})
        check("мясо моллюска и медведя: 40/5",
              C.MEAT_CUT_TABLE["mollusk"] == {"fillet": 40, "exquisite": 5}
              and C.MEAT_CUT_TABLE["bear"] == {"fillet": 40, "exquisite": 5})

        check("исход по таблице: 0 → ломтики", C.roll_cut({"fillet": 0, "exquisite": 0}, random.Random(1)) == "slices")

        await D.add_user(U, "cut285", "Повар", "")
        conn = await D.get_db()
        await conn.execute("UPDATE users SET ap = 50 WHERE user_id = ?", (U,))
        await conn.commit()

        if not await D.get_item_by_name("Карась"):
            fish_id = await D.add_item(name="Карась", description="Тест", price=8, sell_price=8, rarity=1,
                                       category="resource", stock=-1, added_by=0)
            await conn.execute(
                "INSERT INTO water_fish (water, item_id, day_weight, night_weight, kind) "
                "VALUES ('lake', ?, 50, 50, 'fish')", (fish_id,))
            await conn.commit()
        carp = await D.get_item_by_name("Карась")
        check("карась — рыба (разделывается)", await D.is_water_fish_name("Карась"))
        check("водоросли не рыба", not await D.is_water_fish_name("Кусочек водорослей"))

        await D.add_inventory_item(U, carp["id"], 2)
        try:
            await C.process_cutting(U, carp["id"], mode="all")
            check("без рецепта разделка отказывает", False)
        except CraftError:
            check("без рецепта разделка отказывает", True)
        check("ОД не списаны при отказе", int((await D.get_user(U))["ap"]) == 50)

        recipe = await D.get_item_by_name("Рецепт: Разделка рыбы")
        await D.add_inventory_item(U, recipe["id"], 1)
        ok, _ = await D.learn_recipe_from_item(U, recipe["id"])
        check("рецепт разделки изучается", ok)
        check("рецепт разделки не открывает книгу переработки",
              not await D.processing_book_learned(U))

        out = await C.process_cutting(U, carp["id"], mode="all", rng=random.Random(5))
        check("разделка 2 рыб: требуха 2", out["guts"] == 2)
        check("разделка рыбы редкости 1: филе нет", out["fillet"] == 0 and out["exquisite"] == 0)
        check("разделка рыбы редкости 1: ломтики 4–8", 4 <= out["slices"] <= 8)
        check("рыбные ломтики в инвентаре", int((await D.get_inventory_item(
            U, (await D.get_item_by_name("Рыбные ломтики"))["id"]))["quantity"]) == out["slices"])
        check("рыбная требуха в инвентаре", int((await D.get_inventory_item(
            U, (await D.get_item_by_name("Рыбная требуха"))["id"]))["quantity"]) == 2)

        fillet = await D.get_item_by_name("Рыбное филе")
        await D.add_inventory_item(U, fillet["id"], 1)
        conv = await C.convert_fillet_to_slices(U, fillet["id"], 1)
        check("филе → 4 ломтика", conv["slices"] == 4)

        exq = await D.get_item_by_name("Изысканное рыбное филе")
        await D.add_inventory_item(U, exq["id"], 1)
        conv2 = await C.convert_fillet_to_slices(U, exq["id"], 1)
        check("изысканное филе → 7 ломтиков", conv2["slices"] == 7)

        try:
            await C.convert_fillet_to_slices(U, carp["id"], 1)
            check("рыба не конвертируется как филе", False)
        except CraftError:
            check("рыба не конвертируется как филе", True)

        bear = [roll_bear_loot(r) for r in range(100)]
        check("медведь: мясо 30 карточек", bear.count(config.FOREST_BEAR_MEAT_NAME) == 30)
        check("медведь: шкура 50 карточек", bear.count(config.FOREST_BEAR_SKIN_NAME) == 50)
        check("медведь: пусто 20 карточек", bear.count("") == 20)

        seaweed = await D.get_item_by_name("Кусочек водорослей")
        if seaweed:
            await D.add_inventory_item(U, seaweed["id"], 1)
            try:
                await C.process_cutting(U, seaweed["id"], mode="1")
                check("водоросли не разделываются", False)
            except CraftError:
                check("водоросли не разделываются", True)
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
