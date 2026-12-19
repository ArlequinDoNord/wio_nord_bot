"""Smoke 304: разделы магазина «Рецепты» и минимальная цена продажи свитков (v0.48.x).

Проверяет:
1. shop_recipe_group: крафт / готовка / книга / None по именам.
2. После ensure_* у каждого «Рецепт: …» (созданного засевом) sell_price >= RECIPE_SCRAP_PRICE,
   цена покупки не меняется; старый sell_price=0 подтягивается на следующем старте.
3. Старый callback shopcat:recipes открывает подменю (Свитки / Книги), а не список.
4. Подменю «Свитки рецептов» ведёт в Крафт и Готовку.

Запуск: .venv\\Scripts\\python.exe smoke_304.py
"""
import asyncio
import os
import sys
from types import SimpleNamespace

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke304.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


class FakeMessage:
    def __init__(self):
        self.sent = []

    async def answer(self, *a, **kw):
        self.sent.append(("answer", a, kw))


class FakeCallback:
    def __init__(self, user_id, data=""):
        self.from_user = SimpleNamespace(id=user_id)
        self.message = FakeMessage()
        self.data = data

    async def answer(self, text=None, *a, **kw):
        return None


async def run():
    from config import RECIPE_SCRAP_PRICE
    from database.db import (
        init_db, close_db, get_item_by_name, get_db, add_user, ensure_recipes, ensure_recipe_shop_items,
        ensure_cutting_recipes, ensure_processing_recipes, ensure_life_items, ensure_forest_items,
        shop_recipe_group, PROCESSING_RECIPE_SKILLS, CUT_RECIPE_SKILLS, RECIPES_DEF, RECIPE_ITEM_PREFIX, RECIPE_REWARD_ONLY,
        ensure_mushroom_book,
    )
    from bot.handlers import shop as sh

    await init_db()
    await ensure_life_items()
    await ensure_forest_items()
    await ensure_recipes()
    await ensure_recipe_shop_items()
    await ensure_cutting_recipes()
    await ensure_processing_recipes()
    await ensure_mushroom_book()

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

    print("Классификатор разделов:")
    check("Разделка грибов → craft", shop_recipe_group(RECIPE_ITEM_PREFIX + "Разделка грибов") == "craft")
    check("Сварить яд → craft", shop_recipe_group(RECIPE_ITEM_PREFIX + "Сварить яд") == "craft")
    check("Энергетик → craft", shop_recipe_group(RECIPE_ITEM_PREFIX + "Энергетик") == "craft")
    check("Рыбный пирог → cook", shop_recipe_group(RECIPE_ITEM_PREFIX + "Рыбный пирог") == "cook")
    check("Малая настойка здоровья → cook",
          shop_recipe_group(RECIPE_ITEM_PREFIX + "Малая настойка здоровья") == "cook")
    check("Книга рецептов → book",
          shop_recipe_group("Книга рецептов: Основы грибной кухни Том 1") == "book")
    check("неизвестный «Рецепт: …» → scroll_other",
          shop_recipe_group(RECIPE_ITEM_PREFIX + "Неизвестный свиток") == "scroll_other")
    check("не рецепт → None", shop_recipe_group("Хлеб") is None)

    print("\nМинимальная цена продажи свитков:")
    created = []
    for r in RECIPES_DEF:
        if r["name"] not in RECIPE_REWARD_ONLY:
            created.append(RECIPE_ITEM_PREFIX + r["name"])
    created += list(PROCESSING_RECIPE_SKILLS) + list(CUT_RECIPE_SKILLS)
    conn = await get_db()
    prices = {}
    for name in created:
        row = await get_item_by_name(name)
        check(f"«{name}» создан", row is not None)
        if row:
            prices[name] = row["price"]
            await conn.execute("UPDATE items SET sell_price = 0 WHERE name = ?", (name,))
    await conn.commit()

    await ensure_recipe_shop_items()
    await ensure_cutting_recipes()
    await ensure_processing_recipes()

    for name in created:
        row = await get_item_by_name(name)
        if not row:
            continue
        check(f"«{name}» sell_price >= {RECIPE_SCRAP_PRICE} после старта",
              row["sell_price"] >= RECIPE_SCRAP_PRICE)
        check(f"«{name}» цена покупки не изменилась", row["price"] == prices.get(name))

    print("\nСтарый callback shopcat:recipes → подменю:")
    uid = 990304
    await add_user(uid, "pilot304", "Пилот", "")
    captured = {}

    async def fake_edit(message, text, markup):
        captured["text"] = text
        captured["markup"] = markup

    sh.edit_or_replace = fake_edit
    await sh.shop_category(FakeCallback(uid, "shopcat:recipes"))
    cbs = [b.callback_data for row in captured.get("markup").inline_keyboard for b in row] if captured.get("markup") else []
    check("shopcat:recipes открывает подменю со Свитками", "shopcat:recipes_scrolls" in cbs)
    check("shopcat:recipes открывает подменю с Книгами", "shopcat:recipes_books" in cbs)
    check("в подменю нет прямого списка предметов", not any(c.startswith("shopitem:") for c in cbs))

    print("\nПодменю «Свитки рецептов»:")
    await sh.shop_category(FakeCallback(uid, "shopcat:recipes_scrolls"))
    cbs = [b.callback_data for row in captured.get("markup").inline_keyboard for b in row] if captured.get("markup") else []
    check("ведёт в Крафт", "shopcat:recipes_craft" in cbs)
    check("ведёт в Готовку", "shopcat:recipes_cook" in cbs)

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
