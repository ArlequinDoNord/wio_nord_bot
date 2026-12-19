"""Smoke v0.48.9: задание мастеров артели и баф похлёбки.

Проверяет:
1. Задание закрыто, пока репутация артели ниже «Дружелюбия» (50); сдача отказывает («locked»).
2. С 50 очков задание открыто; без ингредиентов сдача отказывает («short»).
3. Сдача списывает 20 грибных кубиков, 3 бутылки воды и соль, выдаёт свиток рецепта, ставит флаг;
   свиток учится из инвентаря, не продаётся и не передаётся.
4. Повторная сдача — «done».
5. Съеденная похлёбка ставит баф на 10 попыток; рубка деревьев −2 ОД, на руду баф не действует.
6. Каждая попытка рубки уменьшает счётчик баффа; на 0 баф снят.
7. Блюдо и рецепт созданы при старте, тексты задания есть в ru и en.

Запуск: .venv\\Scripts\\python.exe smoke_325.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke325.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

A = 895001


async def run():
    from config import ARTEL_QUEST_COST, ARTEL_SOUP_NAME, ARTEL_SOUP_ATTEMPTS, ARTEL_SOUP_AP_BONUS
    from database.db import (init_db, close_db, add_user, get_db, add_item, get_item_by_name,
                             add_inventory_item, get_inventory_item, add_reputation,
                             artel_quest_state, turn_in_artel_quest, process_item_use,
                             gather_ap_cost, gather_buff_left, consume_gather_buff,
                             ensure_recipes, ensure_recipe_shop_items, ensure_cooked_base_dishes,
                             get_user)
    from config import LOGGING_AP_COST
    from utils.localization import STRINGS

    await init_db()
    await ensure_recipes()
    await ensure_recipe_shop_items()
    await ensure_cooked_base_dishes()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        await add_user(A, "artel_q", "Квест", "")
        check("блюдо создано при старте", await get_item_by_name(ARTEL_SOUP_NAME) is not None)

        conn = await get_db()
        recipe = await (await conn.execute(
            "SELECT id FROM recipes WHERE name = ?", (ARTEL_SOUP_NAME,))).fetchone()
        check("рецепт похлёбки создан", recipe is not None)
        from database.db import RECIPE_ITEM_PREFIX, UNTRANSFERABLE_ITEMS, learn_recipe_from_item
        scroll_name = RECIPE_ITEM_PREFIX + ARTEL_SOUP_NAME
        scroll = await get_item_by_name(scroll_name)
        check("свиток создан и не продаётся в магазине",
              scroll is not None and scroll["is_available"] == 0 and scroll["sell_price"] == 0)
        check("свиток нельзя передать", scroll_name in UNTRANSFERABLE_ITEMS)
        from database.db import donate_to_clan_storage
        check("свиток нельзя внести на склад клана",
              await donate_to_clan_storage(1, A, scroll["id"], 1) is False)

        for name, _qty in ARTEL_QUEST_COST:
            if await get_item_by_name(name) is None:
                await add_item(name=name, description="тест", price=10, sell_price=5, rarity=1,
                               category="resource", stock=-1, added_by=0, ap_cost=0, damage=0,
                               heal=0, market_ok=1)

        check("без репутации задание закрыто", (await artel_quest_state(A))["open"] is False)
        check("сдача до репутации — locked", await turn_in_artel_quest(A) == (False, "locked"))

        await add_reputation(A, "artel", 50)
        check("с 50 очков задание открыто", (await artel_quest_state(A))["open"] is True)
        check("без ингредиентов — short", await turn_in_artel_quest(A) == (False, "short"))

        for name, qty in ARTEL_QUEST_COST:
            item = await get_item_by_name(name)
            await add_inventory_item(A, item["id"], qty)
        check("с ингредиентами сдача проходит", await turn_in_artel_quest(A) == (True, "ok"))

        left = {}
        for name, _qty in ARTEL_QUEST_COST:
            item = await get_item_by_name(name)
            inv = await get_inventory_item(A, item["id"])
            left[name] = int(inv["quantity"]) if inv else 0
        check("ингредиенты списаны", all(v == 0 for v in left.values()))
        scroll_inv = await get_inventory_item(A, scroll["id"])
        check("свиток выдан в инвентарь", scroll_inv is not None and scroll_inv["quantity"] == 1)
        known = await (await conn.execute(
            "SELECT 1 FROM user_recipes WHERE user_id = ? AND recipe_id = ?", (A, recipe["id"]))).fetchone()
        check("до использования свитка рецепт не выучен", known is None)
        ok_learn, _ = await learn_recipe_from_item(A, scroll["id"])
        known = await (await conn.execute(
            "SELECT 1 FROM user_recipes WHERE user_id = ? AND recipe_id = ?", (A, recipe["id"]))).fetchone()
        check("свиток учит рецепт из инвентаря", ok_learn and known is not None)
        check("флаг задания выставлен", (await artel_quest_state(A))["done"] is True)
        check("повторная сдача — done", await turn_in_artel_quest(A) == (False, "done"))

        soup = await get_item_by_name(ARTEL_SOUP_NAME)
        await add_inventory_item(A, soup["id"], 1)
        ok, msg = await process_item_use(A, soup["id"])
        check("похлёбка съедена", ok)
        check("баф на 10 попыток", await gather_buff_left(A) == ARTEL_SOUP_ATTEMPTS)
        check("похлёбка списана", (await get_inventory_item(A, soup["id"])) is None
              or (await get_inventory_item(A, soup["id"]))["quantity"] == 0)

        base = LOGGING_AP_COST
        check("рубка −2 ОД под баффом",
              await gather_ap_cost(A, "logging", base) == max(1, base - ARTEL_SOUP_AP_BONUS))
        check("баф не влияет на руду", await gather_ap_cost(A, "mining", base) == max(1, base))

        await consume_gather_buff(A)
        check("попытка уменьшает баф", await gather_buff_left(A) == ARTEL_SOUP_ATTEMPTS - 1)
        for _ in range(ARTEL_SOUP_ATTEMPTS - 1):
            await consume_gather_buff(A)
        check("баф снят на 0", await gather_buff_left(A) == 0)
        check("после баффа цена прежняя", await gather_ap_cost(A, "logging", base) == base)

        from database.db import (get_location_by_key, location_artel_photo, update_location_artel_photo)
        forest = await get_location_by_key("forest")
        check("локация «Лес» есть", forest is not None)
        if forest:
            await update_location_artel_photo(forest["id"], "ARTEL_TEST_FILE")
            check("картинка мастера сохраняется",
                  location_artel_photo(await get_location_by_key("forest")) == "ARTEL_TEST_FILE")
            await update_location_artel_photo(forest["id"], None)
            check("очистка возвращает фон", location_artel_photo(await get_location_by_key("forest")) is None)

        for key in ("logging.artel.button", "logging.artel.screen", "logging.artel.locked",
                    "logging.artel.done", "logging.artel.already", "logging.artel.short",
                    "logging.artel.btn_turn", "logging.artel.btn_back", "logging.artel.buff_line",
                    "logging.artel.line", "logging.artel.intro", "logging.artel.btn_accept",
                    "logging.artel.btn_decline"):
            entry = STRINGS.get(key, {})
            check(f"текст {key} есть в ru и en", bool(entry.get("ru")) and bool(entry.get("en")))
    finally:
        await close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
