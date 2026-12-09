"""Smoke v0.47.0 (шаг 1): шесть базовых блюд из расходников переработки.

Проверяет:
1. Шесть рецептов есть на кухне 1 уровня с нужными ОД и временем (10/20/30 с, ОД 5/8/10).
2. Рыбные блюда: соль, пак дров, мука и расходник; мясные: соль, пак дров и расходник (без муки).
3. Лечение предметов совпадает с COOKED_BASE_DISHES: 20/55/120 и 20/45/100.
4. У каждого блюда есть предмет «Рецепт: …» в магазине (доступен, категория recipes).
5. Повторный запуск ensure_cooked_base_dishes ничего не меняет.

Запуск: .venv\\Scripts\\python.exe smoke_290.py
"""
import asyncio
import json
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke290.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))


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

    async def recipe(name):
        return await (await conn.execute("SELECT * FROM recipes WHERE name = ?", (name,))).fetchone()

    async def heal(name):
        row = await (await conn.execute("SELECT heal FROM items WHERE name = ?", (name,))).fetchone()
        return int(row["heal"]) if row else None

    expected = {
        "Жареные рыбные ломтики": (5, 10, ["Соль", "Пак дров", "Мука", "Рыбные ломтики"], 20),
        "Рыбный стейк": (8, 20, ["Соль", "Пак дров", "Мука", "Рыбное филе"], 55),
        "Изысканный рыбный стейк": (10, 30, ["Соль", "Пак дров", "Мука", "Изысканное рыбное филе"], 120),
        "Жареные мясные ломтики": (5, 10, ["Соль", "Пак дров", "Мясные ломтики"], 20),
        "Мясной стейк": (8, 20, ["Соль", "Пак дров", "Мясное филе"], 45),
        "Изысканный мясной стейк": (10, 30, ["Соль", "Пак дров", "Изысканное мясное филе"], 100),
    }

    try:
        for name, (ap, time, parts, hp) in expected.items():
            r = await recipe(name)
            check(f"{name}: рецепт есть", r is not None)
            if not r:
                continue
            check(f"{name}: кухня 1 уровня", r["required_expansion"] == "kitchen" and int(r["required_level"]) == 1)
            check(f"{name}: ОД {ap}", int(r["ap_cost"]) == ap)
            check(f"{name}: время {time} с", int(r["production_time"]) == time)
            got = [x[0] for x in json.loads(r["ingredients"])]
            check(f"{name}: состав", got == parts)
            check(f"{name}: без муки у мясных", "Мука" not in got or not name.startswith(("Мясной", "Изысканный мясной", "Жареные мясные")))
            check(f"{name}: лечение {hp}", await heal(name) == hp)
            shop = await D.get_item_by_name("Рецепт: " + name)
            check(f"{name}: предмет «Рецепт» в магазине", shop is not None and int(shop["is_available"]) == 1
                  and shop["category"] == "recipes")

        before = {n: await heal(n) for n in expected}
        await D.ensure_cooked_base_dishes()
        after = {n: await heal(n) for n in expected}
        check("повтор синхронизации ничего не меняет", before == after)
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
