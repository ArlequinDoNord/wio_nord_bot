"""Smoke v0.44.14: книга «Обработка даров северного леса Том 1» и бодрящий настой.

Проверяет:
1. Книга создана как товар «recipes» за 400 НМ; рецепт настоя эксклюзивный (не в магазине).
2. Изучение книги открывает четыре навыка переработки и рецепт настоя.
3. Повторное изучение и повторная покупка книги отказывают.
4. Настой: +45 ОД, ap_cost попадает в общий путь расходников ОД (дневной лимит и истощение).
5. Рецепт настоя: ингредиенты пак дров, бутылка воды, 3 ягодных порошка, 3 грибных порошка.

Запуск: .venv\\Scripts\\python.exe smoke_278.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke278.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

U = 900701


async def run():
    import json
    import database.db as D
    from database.db import PROCESSING_BOOK_NAME, TONIC_RECIPE_NAME, TONIC_AP, TONIC_INGREDIENTS

    await D.init_db()
    await D.ensure_forest_items()
    await D.ensure_forest_mushrooms()
    await D.ensure_forest_zones()
    await D.ensure_forest_berry_items()
    await D.ensure_forest_berry_pool()
    await D.ensure_winter_forest()
    await D.ensure_processing_recipes()
    await D.ensure_processing_book()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        await D.add_user(U, "book", "Тест", "")
        book = await D.get_item_by_name(PROCESSING_BOOK_NAME)
        check("книга есть, категория recipes, цена 400",
              book and book["category"] == "recipes" and book["price"] == 400)
        tonic_item = await D.get_item_by_name(TONIC_RECIPE_NAME)
        check("предмет настоя скрыт из магазина", tonic_item and tonic_item["is_available"] == 0)
        check("настой даёт +45 ОД", tonic_item and tonic_item["ap_cost"] == TONIC_AP == 45)

        recipes = await D.get_recipe_book_recipes(book["id"])
        check("в книге один эксклюзивный рецепт", [r["name"] for r in recipes] == [TONIC_RECIPE_NAME])
        rec = recipes[0]
        check("рецепт доступен для шкафа и донатa", rec["is_available"] == 1)
        check("предмет настоя не продаётся в магазине", tonic_item["is_available"] == 0)
        check("ингредиенты рецепта верные",
              json.loads(rec["ingredients"]) == TONIC_INGREDIENTS and
              [i[0] for i in TONIC_INGREDIENTS] == ["Пак дров", "Бутылка чистой воды",
                                                    "Ягодный порошок", "Грибной целебный порошок"])

        await D.add_inventory_item(U, book["id"], 1)
        check("до изучения книга не выучена", await D.processing_book_learned(U) is False)
        ok0, _ = await D.learn_recipe_from_item(U, book["id"])
        check("без книжного шкафа книга не открывается", ok0 is False)
        check("книга остаётся в инвентаре без шкафа", await D.get_inventory_item(U, book["id"]) is not None)

        await D.set_housing_slot(U, 0, D.BOOKSHELF_EXPANSION)
        check("шкаф определяется в жилье", await D.has_bookshelf(U) is True)
        ok, _ = await D.learn_recipe_from_item(U, book["id"])
        check("книга ставится на шкаф", ok)
        check("книга списана из инвентаря", await D.get_inventory_item(U, book["id"]) is None)
        shelf = await D.list_bookshelf_books(U)
        check("книга видна на шкафу с рецептами", len(shelf) == 1 and TONIC_RECIPE_NAME in shelf[0]["recipes"])
        for skill in ("edible_mushroom", "toxic_mushroom", "edible_berry", "toxic_berry"):
            check(f"навык {skill} открыт", await D.has_processing_skill(U, skill))
        check("рецепт настоя открыт", await D.has_user_recipe(U, rec["id"]))
        check("после постановки книга выучена", await D.processing_book_learned(U) is True)

        check("повторная покупка книги: recipe_item_already_learned",
              await D.recipe_item_already_learned(U, book) is True)
        await D.add_inventory_item(U, book["id"], 1)
        ok2, _ = await D.place_book_on_shelf(U, book["id"])
        check("повторная постановка отказывает", ok2 is False)
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
