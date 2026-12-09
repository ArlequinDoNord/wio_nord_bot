"""Smoke v0.45.2: жареные блюда — пак дров в рецепте, лечение +15%, цена продажи +10 НМ.

Проверяет:
1. Рецепт «Жареные рыбные ломтики» после миграции требует пак дров (1 шт.), соль и ломтики сохраняет.
2. Лечение жареных ломтиков выросло на 15% (round), цена продажи +10 НМ.
3. Пироги и настойки миграцией не затронуты (рецепт «Рыбный пирог» без пака дров).
4. Повторный запуск миграции ничего не меняет (флаг fried_firewood_v1).

Запуск: .venv\\Scripts\\python.exe smoke_281.py
"""
import asyncio
import json
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke281.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    import config
    import database.db as D

    await D.init_db()
    await D.ensure_forest_items()
    await D.ensure_forest_mushrooms()
    await D.ensure_forest_zones()
    await D.ensure_forest_berry_items()
    await D.ensure_forest_berry_pool()
    await D.ensure_winter_forest()
    await D.ensure_recipes()
    await D.ensure_cooked_base_dishes()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    async def recipe(name):
        conn = await D.get_db()
        return await (await conn.execute("SELECT * FROM recipes WHERE result_item_name = ?", (name,))).fetchone()

    try:
        fried = await D.get_item_by_name("Жареные рыбные ломтики")
        fried_recipe = await recipe("Жареные рыбные ломтики")
        if not fried or not fried_recipe:
            check("жареные ломтики засеяны", False)
        else:
            heal_before = int(fried["heal"] or 0)
            sell_before = int(fried["sell_price"] or 0)
            conn = await D.get_db()
            await conn.execute("DELETE FROM settings WHERE key = 'fried_firewood_v1'")
            await conn.commit()
            fish_before = json.loads((await recipe("Рыбный пирог"))["ingredients"])

            await D.ensure_fried_firewood_v1()

            fried_after = await D.get_item_by_name("Жареные рыбные ломтики")
            ings = json.loads((await recipe("Жареные рыбные ломтики"))["ingredients"])
            names = {i[0]: i[1] for i in ings}
            check("рецепт: пак дров 1 шт.", names.get(config.LOGGING_FIREWOOD_NAME) == 1)
            check("рецепт: соль и ломтики сохранены", "Соль" in names and "Рыбные ломтики" in names)
            check("лечение +15%", int(fried_after["heal"]) == round(heal_before * 1.15))
            check("цена продажи +10 НМ", int(fried_after["sell_price"]) == sell_before + 10)
            check("пирог не меняется миграцией жарки (пак дров из сида)",
                  json.loads((await recipe("Рыбный пирог"))["ingredients"]) == fish_before)

            heal_mid = int(fried_after["heal"])
            sell_mid = int(fried_after["sell_price"])
            await D.ensure_fried_firewood_v1()
            again = await D.get_item_by_name("Жареные рыбные ломтики")
            again_ings = json.loads((await recipe("Жареные рыбные ломтики"))["ingredients"])
            check("повтор: лечение не растёт второй раз", int(again["heal"]) == heal_mid)
            check("повтор: цена не растёт второй раз", int(again["sell_price"]) == sell_mid)
            check("повтор: пак дров не дублируется",
                  sum(1 for i in again_ings if i[0] == config.LOGGING_FIREWOOD_NAME) == 1)
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
