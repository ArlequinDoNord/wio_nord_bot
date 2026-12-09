"""Smoke v0.47.1: книга «Разделка рыбы и мяса» и эксклюзивный «Рыбный стейк с грибным соусом».

Проверяет:
1. Книга стоит 250 НМ и содержит эксклюзивный рецепт (кухня 2 уровня).
2. Рецепт: рыбный стейк, соль, 2 грибных целебных порошка, мука, пак дров.
3. Стейк лечит 70 HP и даёт регенерацию 15/10/5 за 3 хода.
4. Постановка книги на шкаф открывает навыки разделки и эксклюзивный рецепт.
5. Клановая библиотека: участник без личной книги разделывает на клановой кухне, чужой — нет.
6. Повтор изучения книги отказывает.

Запуск: .venv\\Scripts\\python.exe smoke_292.py
"""
import asyncio
import json
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke292.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

LEADER, MEMBER, OUTSIDER = 901701, 901702, 901703


async def run():
    import database.db as D
    from bot.handlers.dungeon import regen_amounts
    from utils.cutting import process_cutting
    from utils.crafting import CraftError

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
    await D.ensure_cutting_book()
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
        book = await D.get_item_by_name(D.CUTTING_BOOK_NAME)
        check("книга есть, категория recipes, цена 250",
              book is not None and book["category"] == "recipes" and int(book["price"]) == 250)

        recipes = await D.get_recipe_book_recipes(book["id"])
        check("в книге один эксклюзивный рецепт", [r["name"] for r in recipes] == [D.SAUCE_STAKE_NAME])
        r = recipes[0]
        check("кухня 2 уровня", r["required_expansion"] == "kitchen" and int(r["required_level"]) == 2)
        check("состав стейка",
              json.loads(r["ingredients"]) == [["Рыбный стейк", 1], ["Соль", 1],
                                               ["Грибной целебный порошок", 2], ["Мука", 1], ["Пак дров", 1]])

        stake = await D.get_item_by_name(D.SAUCE_STAKE_NAME)
        check("стейк лечит 70", int(stake["heal"]) == 70)
        check("регенерация 15/10/5", regen_amounts(70, int(stake["regen"]), turns=int(stake["regen_turns"])) == [15, 10, 5])

        for uid, nm in ((LEADER, "Глава"), (MEMBER, "Член"), (OUTSIDER, "Чужой")):
            await D.add_user(uid, f"cut292_{uid}", nm, "")
        await conn.execute("UPDATE users SET ap = 50 WHERE user_id IN (?, ?, ?)", (LEADER, MEMBER, OUTSIDER))
        await conn.execute("UPDATE treasury SET balance = 1000 WHERE id = 1")
        await conn.commit()

        await D.add_inventory_item(LEADER, book["id"], 1)
        await D.set_housing_slot(LEADER, 0, D.BOOKSHELF_EXPANSION)
        ok, _ = await D.place_book_on_shelf(LEADER, book["id"])
        check("книга ставится на шкаф", ok)
        check("навыки разделки открыты", await D.has_processing_skill(LEADER, "fish_cut")
              and await D.has_processing_skill(LEADER, "meat_cut"))
        check("эксклюзивный рецепт открыт", await D.has_user_recipe(LEADER, r["id"]))
        check("повтор постановки отказывает", (await D.place_book_on_shelf(LEADER, book["id"]))[0] is False)

        clan_id = await D.create_clan("clan", "Разделка292", "тест", LEADER)
        await D.add_clan_member(clan_id, LEADER)
        await D.add_clan_member(clan_id, MEMBER)
        await D.set_clan_leader(clan_id, LEADER)

        carp = await D.get_item_by_name("Карась") or None
        if carp is None:
            fid = await D.add_item(name="Карась", description="тест", price=8, sell_price=8, rarity=1,
                                   category="resource", stock=-1, added_by=0)
            await conn.execute("INSERT INTO water_fish (water, item_id, day_weight, night_weight, kind) "
                               "VALUES ('lake', ?, 50, 50, 'fish')", (fid,))
            await conn.commit()
            carp = await D.get_item_by_name("Карась")
        await D.add_inventory_item(MEMBER, carp["id"], 2)

        try:
            await process_cutting(MEMBER, carp["id"], mode="1", clan_id=clan_id)
            check("без клановой книги член без личного рецепта не разделывает", False)
        except CraftError:
            check("без клановой книги член без личного рецепта не разделывает", True)

        await D.add_inventory_item(LEADER, book["id"], 1)
        ok_don, _, _ = await D.donate_recipe_to_clan_library(clan_id, LEADER, book["id"])
        check("глава вносит книгу в клановую библиотеку", ok_don)
        check("клановая книга разделки открыла навык", await D.clan_has_cutting_skill(clan_id, "fish_cut"))

        out = await process_cutting(MEMBER, carp["id"], mode="1", clan_id=clan_id)
        check("член клана разделывает по клановой книге", out["count"] == 1)

        await D.add_inventory_item(OUTSIDER, carp["id"], 1)
        try:
            await process_cutting(OUTSIDER, carp["id"], mode="1", clan_id=clan_id)
            check("чужой пилот без клана и рецепта не разделывает", False)
        except CraftError:
            check("чужой пилот без клана и рецепта не разделывает", True)

        await D.add_inventory_item(MEMBER, book["id"], 1)
        ok2, msg2 = await D.learn_recipe_from_item(MEMBER, book["id"])
        check("без шкафа книгу не изучить", ok2 is False)
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
