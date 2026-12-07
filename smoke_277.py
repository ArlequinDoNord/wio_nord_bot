"""Smoke v0.44.13: четыре базовых рецепта переработки грибов и ягод.

Проверяет:
1. Четыре рецепта создаются как товары магазина (категория «recipes») с ценами 100/100/150/150.
2. Без изученного рецепта переработка гриба/ягоды отказывает (CraftError), ОД не списываются.
3. Изучение рецепта использованием предмета: навык открыт, предмет списан, повтор — отказ.
4. Навык открывает только свой тип: съедобный навык не даёт перерабатывать ядовитые.
5. Магазин: изученный рецепт не продаётся повторно (recipe_item_already_learned).

Запуск: .venv\\Scripts\\python.exe smoke_277.py
"""
import asyncio
import os
import random
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke277.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

U = 900601


async def run():
    import database.db as D
    from utils.crafting import process_berries, process_mushrooms, CraftError

    await D.init_db()
    await D.ensure_forest_items()
    await D.ensure_forest_mushrooms()
    await D.ensure_forest_zones()
    await D.ensure_forest_berry_items()
    await D.ensure_forest_berry_pool()
    await D.ensure_winter_forest()
    await D.ensure_processing_recipes()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        await D.add_user(U, "recipes", "Тест", "")
        conn = await D.get_db()
        await conn.execute("UPDATE users SET ap = 50 WHERE user_id = ?", (U,))
        await conn.commit()

        edible = await D.get_item_by_name("Рецепт: Переработка съедобных грибов")
        toxic_b = await D.get_item_by_name("Рецепт: Переработка ядовитых ягод")
        check("рецепты созданы как товары магазина", edible and edible["category"] == "recipes")
        check("цены: съедобный 100, ядовитый ягодный 150",
              edible["price"] == 100 and toxic_b["price"] == 150)

        chaga = await D.get_item_by_name("Чага")
        await D.add_inventory_item(U, chaga["id"], 2)
        try:
            await process_mushrooms(U, chaga["id"], mode="1")
            check("без рецепта гриб не перерабатывается", False)
        except CraftError:
            check("без рецепта гриб не перерабатывается", True)
        check("ОД не списаны при отказе", int((await D.get_user(U))["ap"]) == 50)

        await D.add_inventory_item(U, edible["id"], 1)
        ok, msg = await D.learn_recipe_from_item(U, edible["id"])
        check("рецепт изучается использованием", ok)
        check("предмет-рецепт списан", await D.get_inventory_item(U, edible["id"]) is None)
        check("повторное изучение отказывает", (await D.learn_recipe_from_item(U, edible["id"]))[0] is False)

        out = await process_mushrooms(U, chaga["id"], mode="1", rng=random.Random(3))
        check("съедобный гриб перерабатывается после рецепта", out["processed_count"] == 1)

        berry = await D.get_item_by_name("Клюква")
        await D.add_inventory_item(U, berry["id"], 1)
        try:
            await process_berries(U, berry["id"], mode="1")
            check("съедобный навык не открывает ягоды", False)
        except CraftError:
            check("съедобный навык не открывает ягоды", True)

        toxic_grib = await D.get_item_by_name("Галерина окаймлённая")
        await D.add_inventory_item(U, toxic_grib["id"], 1)
        try:
            await process_mushrooms(U, toxic_grib["id"], mode="1")
            check("съедобный навык не открывает ядовитые грибы", False)
        except CraftError:
            check("съедобный навык не открывает ядовитые грибы", True)

        check("магазин: изученный рецепт не продаётся снова",
              await D.recipe_item_already_learned(U, edible) is True)
        other = await D.get_item_by_name("Рецепт: Переработка ядовитых грибов")
        check("магазин: неизученный рецепт доступен",
              await D.recipe_item_already_learned(U, other) is False)
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
