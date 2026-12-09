"""Smoke v0.46.2: рецепты кухни и лечение жареных блюд не откатываются при повторном засеве.

Проверяет:
1. Каждое жареное блюдо, пирог, настойка, энергетик и «Сварить яд» содержат «Пак дров» по сиду.
2. «Сварить яд»: вода 1, ядовитый грибной порошок 3, ядовитая грибная эссенция 1, пак дров 1.
3. Повторный ensure_recipes и синхронизация не меняют состав (засев идемпотентен).
4. Лечение жареных ломтиков (рыбных и мясных) по базовой таблице; снятые жареные блюда не засеваются.

Запуск: .venv\\Scripts\\python.exe smoke_288.py
"""
import asyncio
import json
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke288.db")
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
    await D.ensure_life_items()
    await D.ensure_dungeon_reservoir_items()
    await D.ensure_life_items()
    await D.ensure_cooked_base_dishes()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    async def ings(name):
        conn = await D.get_db()
        row = await (await conn.execute("SELECT ingredients FROM recipes WHERE name = ?", (name,))).fetchone()
        return json.loads(row["ingredients"]) if row else None

    async def heal(name):
        conn = await D.get_db()
        row = await (await conn.execute("SELECT heal FROM items WHERE name = ?", (name,))).fetchone()
        return int(row["heal"]) if row else None

    try:
        firewood_recipes = [r["name"] for r in D.RECIPES_DEF
                            if r["exp"] == "kitchen" and (
                                r["result"].startswith(("Жареный", "Жареная", "Жареное", "Жареные"))
                                or r["name"] in ("Рыбный пирог", "Малая настойка здоровья",
                                                 "Улучшенная настойка здоровья", "Энергетик",
                                                 "Сварить яд", "Предания предков", "Тыквенный пирог",
                                                 "Леденец из ягод"))]
        for name in firewood_recipes:
            i = await ings(name)
            check(f"{name}: пак дров один раз", i is not None and sum(1 for x in i if x[0] == "Пак дров") == 1)

        check("яд: состав по сиду", await ings("Сварить яд") == [
            ["Бутылка чистой воды", 1], ["Ядовитый грибной порошок", 3],
            ["Ядовитая грибная эссенция", 1], ["Пак дров", 1]])

        before = {n: await ings(n) for n in firewood_recipes}
        await D.ensure_recipes()
        await D.ensure_recipes()
        after = {n: await ings(n) for n in firewood_recipes}
        check("повторный засев не меняет состав рецептов", before == after)

        check("рыбные ломтики: лечение 20", await heal("Жареные рыбные ломтики") == 20)
        check("мясные ломтики: лечение 20", await heal("Жареные мясные ломтики") == 20)
        check("снятый сиг не засеян", await heal("Жареный сиг") is None)
        check("снятый опёнок не засеян", await heal("Жареный опёнок") is None)
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
