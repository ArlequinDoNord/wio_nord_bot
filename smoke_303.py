"""Smoke 303: рецепты книг в магазине (v0.48.x).

Правило: книга даёт несколько рецептов, обычные из них продаются отдельно (товар «Рецепт: …»),
уникальный рецепт книги отдельно не продаётся. Разделка грибов — отдельный товар рецепта.

Проверяет:
1. Обычные рецепты грибной книги (Обычное рагу, Грибное жаркое, Грибное карпачо) продаются.
2. Уникальное «Грибное соте с дикими ягодами» отдельно не продаётся.
3. Товар «Рецепт: Разделка грибов» создан, доступен, стоит 100 НМ и открывает навык mush_cut.

Запуск: .venv\\Scripts\\python.exe smoke_303.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke303.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    from database.db import (
        init_db, close_db, get_item_by_name, ensure_recipes, ensure_recipe_shop_items,
        ensure_cutting_recipes, ensure_mushroom_book, ensure_life_items, ensure_forest_items,
        CUT_RECIPE_SKILLS, RECIPE_ITEM_PREFIX,
    )

    await init_db()
    await ensure_life_items()
    await ensure_forest_items()
    await ensure_recipes()
    await ensure_recipe_shop_items()
    await ensure_mushroom_book()
    await ensure_cutting_recipes()

    passed = 0
    failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"  ok   {name}")
        else:
            failed += 1
            print(f"  FAIL {name}")

    print("Обычные рецепты книги продаются:")
    for name in ("Обычное рагу из грибов", "Грибное жаркое", "Грибное карпачо"):
        item = await get_item_by_name(RECIPE_ITEM_PREFIX + name)
        check(f"«{name}» — товар доступен", bool(item) and item["is_available"] == 1)

    print("\nУникальный рецепт книги не продаётся отдельно:")
    sote = await get_item_by_name(RECIPE_ITEM_PREFIX + "Грибное соте с дикими ягодами")
    check("«Грибное соте с дикими ягодами» — товара нет или он скрыт",
          sote is None or sote["is_available"] == 0)

    print("\nРазделка грибов — отдельный товар:")
    cut = await get_item_by_name(RECIPE_ITEM_PREFIX + "Разделка грибов")
    check("товар «Рецепт: Разделка грибов» создан", bool(cut))
    check("доступен и стоит 100 НМ", bool(cut) and cut["is_available"] == 1 and cut["price"] == 100)
    check("открывает навык mush_cut", CUT_RECIPE_SKILLS.get("Рецепт: Разделка грибов") == ("mush_cut", 100))

    await close_db()
    print(f"\nИТОГО: {passed} ok, {failed} FAIL")
    for suffix in ("", "-wal", "-shm"):
        try:
            os.remove(_TEST_DB + suffix)
        except OSError:
            pass
    return 1 if failed else 0


if __name__ == "__main__":
    _code = 0
    try:
        _code = asyncio.run(run()) or 0
    except Exception:
        import traceback
        traceback.print_exc()
        _code = 1
    finally:
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(_code)
