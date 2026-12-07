"""Smoke v0.44.15: книжный шкаф и клановая библиотека книг рецептов.

Проверяет:
1. Книга ставится на шкаф из инвентаря: уходит из инвентаря, видна на шкафу с описанием и фото.
2. Без шкафа книгу не поставить; повторная постановка отказывает.
3. Донат в клановую библиотеку: только глава (член клана получает отказ), книга уходит из инвентаря.
4. После доната: рецепты книги в клановой библиотеке (clan_recipes) и навыки переработки для клана.
5. Личный дом без книги на шкафу переработку не открывает, клан — открывает (clan_id).
6. Книга в клановой библиотеке видна карточкой (clan_library_book_cards) с фото.

Запуск: .venv\\Scripts\\python.exe smoke_279.py
"""
import asyncio
import os
import random
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke279.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

LEADER = 900801
MEMBER = 900802
OUTSIDER = 900803


async def run():
    import database.db as D
    from utils.crafting import process_mushrooms, CraftError

    await D.init_db()
    await D.ensure_forest_items()
    await D.ensure_forest_mushrooms()
    await D.ensure_forest_zones()
    await D.ensure_forest_berry_items()
    await D.ensure_forest_berry_pool()
    await D.ensure_winter_forest()
    await D.ensure_processing_recipes()
    await D.ensure_processing_book()
    await D.ensure_bookshelf_item()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        for uid, nm in ((LEADER, "Глава"), (MEMBER, "Член"), (OUTSIDER, "Чужой")):
            await D.add_user(uid, f"s279_{uid}", nm, "")
            conn = await D.get_db()
            await conn.execute("UPDATE users SET ap = 50 WHERE user_id = ?", (uid,))
            await conn.commit()

        clan_id = await D.create_clan("clan", "Тест279", "тест", LEADER)
        await D.add_clan_member(clan_id, LEADER)
        await D.add_clan_member(clan_id, MEMBER)
        await D.set_clan_leader(clan_id, LEADER)

        book = await D.get_item_by_name(D.PROCESSING_BOOK_NAME)
        shelf_item = await D.get_item_by_name(D.BOOKSHELF_ITEM_NAME)
        check("шкаф есть в магазине, категория furniture", shelf_item and shelf_item["category"] == "furniture")

        # 1-2. Шкаф и постановка
        await D.add_inventory_item(LEADER, book["id"], 1)
        ok, _ = await D.place_book_on_shelf(LEADER, book["id"])
        check("без шкафа книгу не поставить", ok is False)

        await D.set_housing_slot(LEADER, 0, D.BOOKSHELF_EXPANSION)
        ok, _ = await D.place_book_on_shelf(LEADER, book["id"])
        check("книга ставится на шкаф", ok)
        check("книга ушла из инвентаря", await D.get_inventory_item(LEADER, book["id"]) is None)
        shelf = await D.list_bookshelf_books(LEADER)
        check("на шкафу одна книга с описанием", len(shelf) == 1 and shelf[0]["description"])
        check("ключ photo_file_id есть у карточки", "photo_file_id" in shelf[0])
        check("рецепт настоя открыт пилоту", await D.has_user_recipe(LEADER, shelf[0]["recipes"] and
                                                                  (await D.get_recipe_book_recipes(book["id"]))[0]["id"]))

        # 3. Донат: только глава
        await D.add_inventory_item(MEMBER, book["id"], 1)
        ok_m, msg_m, _ = await D.donate_recipe_to_clan_library(clan_id, MEMBER, book["id"])
        check("член клана не сдаёт книгу", ok_m is False and "глава" in msg_m)
        check("книга осталась у члена клана", await D.get_inventory_item(MEMBER, book["id"]) is not None)

        ok_l, msg_l, _ = await D.donate_recipe_to_clan_library(clan_id, LEADER, book["id"])
        check("без книги в инвентаре донат не проходит", ok_l is False)

        await D.add_inventory_item(LEADER, book["id"], 1)
        ok_l, msg_l, _ = await D.donate_recipe_to_clan_library(clan_id, LEADER, book["id"])
        check("глава сдаёт книгу", ok_l)
        check("книга ушла из инвентаря главы", await D.get_inventory_item(LEADER, book["id"]) is None)

        # 4. Донат открыл рецепты клану и навыки переработки
        tonic = (await D.get_recipe_book_recipes(book["id"]))[0]
        check("рецепт настоя в клановой библиотеке", await D.has_clan_recipe(clan_id, tonic["id"]))
        check("клановый навык переработки грибов открыт",
              await D.clan_has_processing_skill(clan_id, "edible_mushroom"))

        # 5. Переработка: член клана без личной книги — через клан ок, дома — отказ
        chaga = await D.get_item_by_name("Чага")
        await D.add_inventory_item(MEMBER, chaga["id"], 2)
        try:
            await process_mushrooms(MEMBER, chaga["id"], mode="1", rng=random.Random(3), clan_id=clan_id)
            check("член клана перерабатывает по книге клана", True)
        except CraftError:
            check("член клана перерабатывает по книге клана", False)
        await D.add_inventory_item(MEMBER, chaga["id"], 2)
        try:
            await process_mushrooms(MEMBER, chaga["id"], mode="1", rng=random.Random(3))
            check("дома без своей книги переработки нет", False)
        except CraftError:
            check("дома без своей книги переработки нет", True)

        # 6. Карточка книги в клановой библиотеке
        cards = await D.clan_library_book_cards(clan_id)
        check("книга видна карточкой в библиотеке",
              len(cards) == 1 and cards[0]["name"] == D.PROCESSING_BOOK_NAME and "photo_file_id" in cards[0])

        # 7. Снятие шкафа: книга уходит, уникальный рецепт забывается, базовые навыки остаются
        removed = await D.bookshelf_books_forget(LEADER)
        check("снятие шкафа: книга с шкафа ушла", removed == 1 and await D.list_bookshelf_books(LEADER) == [])
        check("уникальный рецепт книги забыт", await D.has_user_recipe(LEADER, tonic["id"]) is False)
        check("базовые навыки переработки остались", await D.has_processing_skill(LEADER, "edible_mushroom"))
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
