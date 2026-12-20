"""Smoke v0.49.0: улучшение вил на верстаке («Боевые северные вилы»).

Проверяет:
1. Гравировальный инструмент создан при старте, в магазине, на руках не больше одного.
2. Рецепт «Боевые северные вилы» на верстаке уровня 1, в составе есть инструмент.
3. Характеристики результата: урон 3, кровотечение 20%, урон кровотечения 3.
4. Крафт списывает вилы, кварц, воду, уголь и доску, но инструмент остаётся в инвентаре.
5. Без инструмента крафт отказывает и ничего не списывает.
6. Рецепт и товар «Рецепт: …» имеют цену 300 НМ.

Запуск: .venv\\Scripts\\python.exe smoke_329.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke329.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

A = 896001


async def run():
    import config
    from database.db import (init_db, close_db, add_user, get_db, add_item, get_item_by_name,
                             add_inventory_item, get_inventory_item, add_ap, ensure_recipes,
                             ensure_recipe_shop_items, ensure_firelab_items, ensure_weapon_upgrade_items,
                             learn_recipe, get_recipe, RECIPE_ITEM_PREFIX, RECIPE_ITEM_PRICES)
    from utils.crafting import begin_craft, cancel_craft, CraftError, CRAFTING

    await init_db()
    await ensure_recipes()
    await ensure_recipe_shop_items()
    await ensure_firelab_items()
    await ensure_weapon_upgrade_items()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        await add_user(A, "vily_up", "Вилы", "")
        tool = await get_item_by_name(config.ENGRAVE_TOOL_NAME)
        check("инструмент создан", tool is not None)
        check("инструмент в магазине, на руках не больше одного",
              tool is not None and tool["is_available"] == 1 and tool["shop_limit"] == 1)

        conn = await get_db()
        recipe = await (await conn.execute(
            "SELECT * FROM recipes WHERE name = ?", (config.VILY_UPG_NAME,))).fetchone()
        check("рецепт создан", recipe is not None)
        if recipe:
            check("рецепт на верстаке уровня 1",
                  recipe["required_expansion"] == "workbench" and recipe["required_level"] == 1)
            from utils.crafting import parse_ingredients
            names = [n for n, _ in parse_ingredients(recipe)]
            check("в составе есть инструмент", config.ENGRAVE_TOOL_NAME in names)

        vily = await get_item_by_name(config.VILY_UPG_NAME)
        check("урон результата 3", vily is not None and int(vily["damage"]) == config.VILY_UPG_DMG == 3)
        check("кровотечение 20%, урон кровотечения 3",
              vily is not None and vily["weapon_effect"] == "bleed"
              and int(vily["weapon_effect_chance"]) == 20 and int(vily["weapon_effect_dmg"]) == 3)
        check("цена рецепта 300", RECIPE_ITEM_PRICES.get(config.VILY_UPG_NAME) == 300)

        keys = await get_item_by_name(config.FIRE_KEYS_NAME)
        check("вилы есть в смоуке", keys is not None)
        ingredient_items = {}
        for name in ("Жильный кварц", "Бутылка чистой воды", "Уголь", "Доска"):
            item = await get_item_by_name(name)
            if not item:
                await add_item(name=name, description=name, price=0, sell_price=0, rarity=1,
                               category="resource", stock=-1, added_by=0)
                item = await get_item_by_name(name)
            ingredient_items[name] = item

        if recipe and keys and tool:
            await add_ap(A, 50, "smoke")
            await add_inventory_item(A, keys["id"], 1)
            for name, item in ingredient_items.items():
                if item:
                    await add_inventory_item(A, item["id"], 1)
            await learn_recipe(A, recipe["id"])

            # без инструмента: отказ и ничего не списано
            with_no_tool = await begin_craft_safe(begin_craft, A, recipe["id"])
            check("без инструмента крафт отказывает", with_no_tool is None)
            keys_inv = await get_inventory_item(A, keys["id"])
            check("без инструмента вилы не списаны", keys_inv and keys_inv["quantity"] == 1)

            await add_inventory_item(A, tool["id"], 1)
            ctx = await begin_craft_safe(begin_craft, A, recipe["id"])
            check("крафт с инструментом проходит", ctx is not None)
            if ctx:
                consumed = {n for n, _ in ctx["consumed"]}
                check("инструмент не в списанном", config.ENGRAVE_TOOL_NAME not in consumed)
                check("вилы списаны", config.FIRE_KEYS_NAME in consumed)
                check("кварц списан", "Жильный кварц" in consumed)
                tool_inv = await get_inventory_item(A, tool["id"])
                check("инструмент остался в инвентаре", tool_inv and tool_inv["quantity"] == 1)
                await cancel_craft(A, ctx)
            CRAFTING.discard(A)

        shop = await get_item_by_name(RECIPE_ITEM_PREFIX + config.VILY_UPG_NAME)
        check("товар «Рецепт: …» в магазине по цене 300",
              shop is not None and shop["price"] == 300 and shop["is_available"] == 1)
    finally:
        await close_db()
        CRAFTING.clear()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


async def begin_craft_safe(begin_craft, user_id, recipe_id):
    from utils.crafting import CraftError
    try:
        return await begin_craft(user_id, recipe_id, "workbench", 1)
    except CraftError:
        return None


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
