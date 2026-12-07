"""Smoke v0.45.2: пак дров в рецептах кухни и новый состав «Сварить яд».

Проверяет:
1. Каждый рецепт из списка (пироги, настойки, энергетик, леденец) получает пак дров ровно 1 раз.
2. Рецепт «Универсальный бодрящий настой», где пак дров уже есть, не дублирует его.
3. «Сварить яд»: вода 1, ядовитый грибной порошок 3, ядовитая грибная эссенция 1, пак дров 1; мухомора и бледной поганки нет.
4. Повторный запуск миграции ничего не меняет (флаг kitchen_firewood_v2).

Запуск: .venv\\Scripts\\python.exe smoke_282.py
"""
import asyncio
import json
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke282.db")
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

    firewood = config.LOGGING_FIREWOOD_NAME

    async def ings_of(name):
        conn = await D.get_db()
        row = await (await conn.execute("SELECT ingredients FROM recipes WHERE name = ?", (name,))).fetchone()
        return json.loads(row["ingredients"]) if row else None

    try:
        conn = await D.get_db()
        await conn.execute("DELETE FROM settings WHERE key = 'kitchen_firewood_v2'")
        await conn.commit()
        await D.ensure_kitchen_recipes_v2()

        for name in D.KITCHEN_FIREWOOD_V2_NAMES:
            ings = await ings_of(name)
            if ings is None:
                continue
            count = sum(1 for i in ings if i[0] == firewood)
            check(f"{name}: пак дров ровно 1", count == 1)

        universal = await ings_of("Универсальный бодрящий настой")
        check("настой: пак дров не продублирован",
              universal is not None and sum(1 for i in universal if i[0] == firewood) == 1)

        poison = await ings_of("Сварить яд")
        check("яд: состав из 4 позиций",
              poison == [["Бутылка чистой воды", 1], ["Ядовитый грибной порошок", 3],
                         ["Ядовитая грибная эссенция", 1], [firewood, 1]])
        check("яд: мухомора и бледной поганки нет",
              not any(i[0] in ("Мухомор", "Бледная поганка") for i in poison))

        before = await ings_of("Рыбный пирог")
        await D.ensure_kitchen_recipes_v2()
        check("повтор миграции ничего не меняет", await ings_of("Рыбный пирог") == before)
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
