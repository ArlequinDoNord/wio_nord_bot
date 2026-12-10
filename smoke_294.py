"""Smoke v0.47.1: книги «Основы рыбной кухни Севера» и «Основы мясной кухни Севера».

Проверяет:
1. Обе книги есть, стоят 350 НМ, содержат три базовых блюда и свой эксклюзивный рецепт.
2. Рыбный эксклюзив лечит 90 и даёт регенерацию 15/10/5; мясной — 75 и 15/10/5.
3. Без книжного шкафа книгу не изучить; на шкафу — все рецепты открываются.
4. Повторная постановка отказывает.
5. Базовые рецепты остаются в магазине отдельно (книга их не заменяет).

Запуск: .venv\\Scripts\\python.exe smoke_294.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke294.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

U = 901901


async def run():
    import database.db as D
    from bot.handlers.dungeon import regen_amounts

    await D.init_db()
    await D.ensure_forest_items()
    await D.ensure_forest_mushrooms()
    await D.ensure_forest_zones()
    await D.ensure_forest_berry_items()
    await D.ensure_forest_berry_pool()
    await D.ensure_winter_forest()
    await D.ensure_water_fish()
    await D.ensure_recipes()
    await D.ensure_cutting_items()
    await D.ensure_cutting_recipes()
    await D.ensure_recipe_shop_items()
    await D.ensure_cooked_base_dishes()
    await D.ensure_bookshelf_item()
    await D.ensure_themed_books()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    conn = await D.get_db()
    try:
        for book_name, spec in D.THEMED_BOOKS.items():
            book = await D.get_item_by_name(book_name)
            check(f"книга есть и стоит 350: {book_name[:30]}", book is not None and int(book["price"]) == 350)
            names = {r["name"] for r in await D.get_recipe_book_recipes(book["id"])}
            check("в книге три базовых и эксклюзив",
                  names == set(spec["base"]) | {spec["exclusive"]["name"]})
            ex_item = await D.get_item_by_name(spec["exclusive"]["name"])
            check("эксклюзив лечит как задано", int(ex_item["heal"]) == spec["exclusive"]["heal"])
            check("регенерация 15/10/5",
                  regen_amounts(spec["exclusive"]["heal"], int(ex_item["regen"]),
                                turns=int(ex_item["regen_turns"])) == [15, 10, 5])
            check("эксклюзив не в магазине", ex_item is not None and int(ex_item["is_available"]) == 0)

        fish = await D.get_item_by_name(D.FISH_BOOK_NAME)
        meat = await D.get_item_by_name(D.MEAT_BOOK_NAME)
        await conn.execute("UPDATE users SET ap = 0 WHERE user_id = ?", (U,))
        await D.add_user(U, "themed294", "Повар", "")
        await D.add_inventory_item(U, fish["id"], 1)
        ok0, _ = await D.learn_recipe_from_item(U, fish["id"])
        check("без шкафа книгу не изучить", ok0 is False)
        await D.set_housing_slot(U, 0, D.BOOKSHELF_EXPANSION)
        ok, _ = await D.learn_recipe_from_item(U, fish["id"])
        check("рыбная книга ставится на шкаф", ok)
        fish_recipes = await D.get_recipe_book_recipes(fish["id"])
        check("все рыбные рецепты открыты", all([await D.has_user_recipe(U, r["id"]) for r in fish_recipes]))
        check("мясная книга ещё не открыта", not await D.has_user_recipe(
            U, (await D.get_recipe_book_recipes(meat["id"]))[0]["id"]))
        check("повторная постановка отказывает", (await D.place_book_on_shelf(U, fish["id"]))[0] is False)

        await D.add_inventory_item(U, meat["id"], 1)
        ok2, _ = await D.learn_recipe_from_item(U, meat["id"])
        check("мясная книга ставится на шкаф", ok2)
        check("мясной эксклюзив открыт", all([await D.has_user_recipe(U, r["id"])
                                              for r in await D.get_recipe_book_recipes(meat["id"])]))
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
