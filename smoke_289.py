"""Smoke v0.46.3: лечение жареных блюд и видимость рецептов переработки, разделки и книги.

Проверяет:
1. Жареные рыбные ломтики, у которых лечение сбито, после синхронизации возвращаются к 20.
2. Жареные мясные ломтики после засева имеют лечение 20.
3. Рецепты переработки (4) и разделки (2) после старта доступны в магазине, даже если были скрыты.
4. Книга рецептов переработки остаётся доступной (не гасится проверкой рецептов).
5. Старый рецепт «Пожарить …» по-прежнему скрыт (его рецепта нет в recipes).

Запуск: .venv\\Scripts\\python.exe smoke_289.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke289.db")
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
    await D.ensure_mollusk_items()
    await D.ensure_life_items()
    await D.ensure_dungeon_reservoir_items()
    await D.ensure_processing_recipes()
    await D.ensure_processing_book()
    await D.ensure_cutting_recipes()
    await D.ensure_cooked_base_dishes()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    async def row(name):
        conn = await D.get_db()
        return await (await conn.execute("SELECT * FROM items WHERE name = ?", (name,))).fetchone()

    try:
        conn = await D.get_db()
        lomtiki = "Жареные рыбные ломтики"
        await conn.execute("UPDATE items SET heal = 140 WHERE name = ?", (lomtiki,))
        await conn.commit()
        await D.ensure_cooked_base_dishes()
        check("ломтики: лечение после синхронизации 20", int((await row(lomtiki))["heal"]) == 20)

        check("мясные ломтики: лечение 20", int((await row("Жареные мясные ломтики"))["heal"]) == 20)

        for skill in ("Рецепт: Переработка съедобных грибов", "Рецепт: Переработка ядовитых ягод",
                      "Рецепт: Разделка рыбы", "Рецепт: Разделка мяса"):
            await conn.execute("UPDATE items SET is_available = 0 WHERE name = ?", (skill,))
        await conn.commit()
        await D.ensure_recipe_shop_items()
        for skill in ("Рецепт: Переработка съедобных грибов", "Рецепт: Переработка ядовитых ягод",
                      "Рецепт: Разделка рыбы", "Рецепт: Разделка мяса"):
            check(f"видим после старта: {skill}", int((await row(skill))["is_available"]) == 1)

        book = await D.get_item_by_name(D.PROCESSING_BOOK_NAME)
        check("книга переработки доступна", book is not None and int(book["is_available"]) == 1)

        old = await row("Рецепт: Пожарить форель")
        check("старый «Пожарить форель» скрыт", old is None or int(old["is_available"]) == 0)
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
