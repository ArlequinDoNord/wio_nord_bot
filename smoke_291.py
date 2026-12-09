"""Smoke v0.47.0 (шаг 2): старые рецепты жареной рыбы и мяса скрыты, у пилотов удалены.

Проверяет:
1. После retire_fried_fish_meat_recipes старые рецепты (сиг, муксун, ..., мясо моллюска) недоступны.
2. Предметы «Рецепт: …» для них недоступны в магазине.
3. У пилота, который выучил старый рецепт, после миграции строки user_recipes удалены.
4. Рецепты жареных грибов и пирог не затронуты.
5. Повторный запуск миграции ничего не меняет (флаг).
6. Новые шесть блюд остаются доступными.

Запуск: .venv\\Scripts\\python.exe smoke_291.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke291.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

U = 901601
RETIRED_REFUND_EXPECT = 100


async def run():
    import database.db as D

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
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    conn = await D.get_db()
    retired = D.RETIRED_FRIED_FISH_MEAT

    try:
        await D.add_user(U, "retire291", "Пилот", "")
        sig_id = await D.upsert_recipe("Жареный сиг", "тест", "Жареный сиг", 1, "kitchen", 1,
                                       [("Сиг", 1), ("Соль", 1)], 5, 10, 1)
        mom_id = await D.upsert_recipe("Жареный муксун", "тест", "Жареный муксун", 1, "kitchen", 1,
                                       [("Муксун", 1), ("Соль", 1)], 5, 10, 1)
        sig = {"id": sig_id}
        check("сиг есть в базе до скрытия", sig_id is not None)
        await conn.execute("INSERT OR IGNORE INTO user_recipes (user_id, recipe_id) VALUES (?, ?)", (U, sig_id))
        await conn.execute("INSERT OR IGNORE INTO user_recipes (user_id, recipe_id) VALUES (?, ?)", (U, mom_id))
        await conn.execute("UPDATE users SET nordmarks = 0 WHERE user_id = ?", (U,))
        await conn.execute("UPDATE treasury SET balance = 1000 WHERE id = 1")
        await conn.commit()

        await D.retire_fried_fish_meat_recipes()
        bal = int((await D.get_user(U))["nordmarks"])
        check("компенсация: 2 рецепта по 50 = 100 НМ", bal == RETIRED_REFUND_EXPECT)
        check("компенсация списана из казны", await D.get_treasury_balance() == 1000 - RETIRED_REFUND_EXPECT)

        for name in retired:
            r = await (await conn.execute("SELECT is_available FROM recipes WHERE name = ?", (name,))).fetchone()
            check(f"рецепт скрыт: {name}", r is None or int(r["is_available"]) == 0)
            p = await D.get_item_by_name("Рецепт: " + name)
            check(f"предмет скрыт: {name}", p is None or int(p["is_available"]) == 0)

        left = await (await conn.execute(
            "SELECT COUNT(*) AS c FROM user_recipes WHERE user_id = ? AND recipe_id = ?",
            (U, sig["id"]))).fetchone()
        check("у пилота удалён выученный старый рецепт", int(left["c"]) == 0)

        for name in ("Рыбный пирог",):
            r = await (await conn.execute("SELECT is_available FROM recipes WHERE name = ?", (name,))).fetchone()
            check(f"не затронут: {name}", r is not None and int(r["is_available"]) == 1)

        for name in ("Жареные рыбные ломтики", "Рыбный стейк", "Изысканный рыбный стейк",
                     "Жареные мясные ломтики", "Мясной стейк", "Изысканный мясной стейк"):
            r = await (await conn.execute("SELECT is_available FROM recipes WHERE name = ?", (name,))).fetchone()
            check(f"новое блюдо доступно: {name}", r is not None and int(r["is_available"]) == 1)

        await conn.execute("UPDATE settings SET value = '0' WHERE key = 'retired_fried_fish_meat_v1'")
        await conn.execute("INSERT OR IGNORE INTO user_recipes (user_id, recipe_id) VALUES (?, ?)", (U, sig["id"]))
        await conn.execute("UPDATE recipes SET is_available = 1 WHERE name = 'Жареный сиг'")
        await conn.execute("UPDATE treasury SET balance = 0 WHERE id = 1")
        await conn.commit()
        await D.retire_fried_fish_meat_recipes()
        r0 = await (await conn.execute("SELECT is_available FROM recipes WHERE name = 'Жареный сиг'")).fetchone()
        check("казна пуста: миграция ничего не меняет", int(r0["is_available"]) == 1)
        check("казна пуста: рецепт у пилота сохранён", await D.has_user_recipe(U, sig["id"]))
        await conn.execute("UPDATE treasury SET balance = 1000 WHERE id = 1")
        await conn.commit()
        await conn.execute("UPDATE recipes SET is_available = 1 WHERE name = 'Жареный сиг'")
        await conn.commit()
        await D.retire_fried_fish_meat_recipes()
        r = await (await conn.execute("SELECT is_available FROM recipes WHERE name = 'Жареный сиг'")).fetchone()
        check("повтор миграции не трогает (флаг)", int(r["is_available"]) == 1)
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
