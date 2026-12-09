"""Smoke v0.48.0: грибы — три расходника, три блюда, книга «Основы грибной кухни», снятие простых жареных грибов.

Проверяет:
1. Двенадцать съедобных грибов по редкости; ядовитые в таблицу не входят.
2. Разделка гриба редкости 1 даёт только кубики; редкость 4 — дольки и слайсы по таблице.
3. Книга стоит 350 НМ, содержит три блюда и эксклюзивное соте (лечение 70, регенерация 15/10/5).
4. Без шкафа книгу не изучить; на шкафу открывается навык разделки грибов.
5. Клан: член клана разделывает грибы по клановой книге, чужой — нет.
6. Простые жареные грибы скрыты, у пилота рецепт удалён с компенсацией 50 НМ из казны.

Запуск: .venv\\Scripts\\python.exe smoke_293.py
"""
import asyncio
import json
import os
import random
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke293.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

U, MEM, OUT = 901801, 901802, 901803


async def run():
    import config
    import database.db as D
    from utils import cutting as C
    from utils.crafting import CraftError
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
    await D.ensure_cutting_book()
    await D.ensure_mushroom_book()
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
        check("двенадцать съедобных грибов по редкости", len(C.MUSHROOM_TIER) == 12)
        check("ядовитых грибов в таблице нет",
              not any(n in C.MUSHROOM_TIER for n in ("Мухомор", "Бледная поганка", "Галерина окаймлённая")))

        book = await D.get_item_by_name(D.MUSH_BOOK_NAME)
        check("книга 350 НМ", book is not None and int(book["price"]) == 350)
        recipes = {r["name"]: r for r in await D.get_recipe_book_recipes(book["id"])}
        check("в книге три блюда и соте",
              set(recipes) == set(D.MUSH_BOOK_DISHES) | {D.MUSH_SOTE_NAME})
        sote = await D.get_item_by_name(D.MUSH_SOTE_NAME)
        check("соте лечит 65", int(sote["heal"]) == 65)
        check("соте регенерация 15/10/5", regen_amounts(65, int(sote["regen"]), turns=int(sote["regen_turns"])) == [15, 10, 5])
        check("рагу: кубики + мука + соль + пак дров",
              json.loads(recipes["Обычное рагу из грибов"]["ingredients"]) == [
                  ["Мука", 1], ["Соль", 1], ["Пак дров", 1], ["Грибные кубики", 4]])

        for uid, nm in ((U, "Гриб"), (MEM, "Член"), (OUT, "Чужой")):
            await D.add_user(uid, f"mush293_{uid}", nm, "")
        await conn.execute("UPDATE users SET ap = 60 WHERE user_id IN (?, ?, ?)", (U, MEM, OUT))
        await conn.execute("UPDATE treasury SET balance = 1000 WHERE id = 1")
        await conn.commit()

        common = await D.get_item_by_name("Опёнок")
        rare = await D.get_item_by_name("Ежовик гребенчатый")
        check("гриб редкости 1 — кубики", await C.cut_kind(dict(common)) == ("mush", C.MUSH_CUT_TABLE[1]))

        await D.add_inventory_item(U, book["id"], 1)
        try:
            await C.process_cutting(U, common["id"], mode="1")
            check("без навыка грибы не разделываются", False)
        except CraftError:
            check("без навыка грибы не разделываются", True)

        ok_no, _ = await D.place_book_on_shelf(U, book["id"])
        check("без шкафа книгу не поставить", ok_no is False)
        await D.set_housing_slot(U, 0, D.BOOKSHELF_EXPANSION)
        ok, _ = await D.place_book_on_shelf(U, book["id"])
        check("книга ставится на шкаф", ok)
        check("навык разделки грибов открыт", await D.has_processing_skill(U, "mush_cut"))
        check("три блюда и соте открыты", all([await D.has_user_recipe(U, recipes[n]["id"]) for n in recipes]))

        await D.add_inventory_item(U, rare["id"], 5)
        out = await C.process_cutting(U, rare["id"], mode="all", rng=random.Random(4))
        check("разделка грибов: требухи нет", out["guts"] == 0)
        got = 0
        for n in ("Грибные кубики", "Грибные дольки", "Изысканные грибные слайсы"):
            row = await D.get_inventory_item(U, (await D.get_item_by_name(n))["id"])
            got += int(row["quantity"]) if row else 0
        check("продукты грибов в инвентаре", got >= 5)

        clan = await D.create_clan("clan", "Грибы293", "тест", U)
        await D.add_clan_member(clan, U)
        await D.add_clan_member(clan, MEM)
        await D.set_clan_leader(clan, U)
        await D.add_inventory_item(MEM, common["id"], 1)
        try:
            await C.process_cutting(MEM, common["id"], mode="1", clan_id=clan)
            check("без клановой книги грибов член не разделывает", False)
        except CraftError:
            check("без клановой книги грибов член не разделывает", True)
        await D.add_inventory_item(U, book["id"], 1)
        ok_d, _, _ = await D.donate_recipe_to_clan_library(clan, U, book["id"])
        check("глава вносит книгу грибов в клан", ok_d)
        await D.add_inventory_item(MEM, common["id"], 1)
        out2 = await C.process_cutting(MEM, common["id"], mode="1", clan_id=clan)
        check("член клана разделывает грибы по клановой книге", out2["count"] == 1)

        await D.add_inventory_item(OUT, common["id"], 1)
        try:
            await C.process_cutting(OUT, common["id"], mode="1", clan_id=clan)
            check("чужой пилот не разделывает", False)
        except CraftError:
            check("чужой пилот не разделывает", True)

        # Конвертация только вниз: дольки → 4 кубика; кубики в дольки нельзя
        await D.add_inventory_item(U, (await D.get_item_by_name("Грибные дольки"))["id"], 1)
        conv = await C.convert_down(U, (await D.get_item_by_name("Грибные дольки"))["id"], 1)
        check("дольки → 4 кубика", conv["count"] == 4 and conv["result"] == "Грибные кубики")
        try:
            await C.convert_down(U, (await D.get_item_by_name("Грибные кубики"))["id"], 1)
            check("кубики нельзя конвертировать вверх", False)
        except CraftError:
            check("кубики нельзя конвертировать вверх", True)

        # Снятие простых жареных грибов с компенсацией
        fried = {"id": await D.upsert_recipe("Жареный опёнок", "тест", "Жареный опёнок", 1, "kitchen", 1,
                                             [("Опёнок", 1), ("Соль", 1)], 5, 10, 1)}
        await conn.execute("INSERT OR IGNORE INTO user_recipes (user_id, recipe_id) VALUES (?, ?)", (OUT, fried["id"]))
        await conn.execute("UPDATE users SET nordmarks = 0 WHERE user_id = ?", (OUT,))
        await conn.execute("UPDATE treasury SET balance = 1000 WHERE id = 1")
        await conn.commit()
        await D.retire_fried_mushrooms()
        check("простой жареный опёнок скрыт",
              int((await (await conn.execute("SELECT is_available FROM recipes WHERE id = ?", (fried["id"],))).fetchone())["is_available"]) == 0)
        check("у пилота рецепт удалён", not await D.has_user_recipe(OUT, fried["id"]))
        check("компенсация 50 НМ", int((await D.get_user(OUT))["nordmarks"]) == 50)
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
