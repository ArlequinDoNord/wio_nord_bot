"""Smoke v0.49.0: заказ мастеров артели — «Топор Мастера Лесоруба».

Проверяет:
1. Топор создан при старте, не продаётся и не в магазине.
2. Заказ закрыт ниже «Товарищества» (300), открыт с 300 очков.
3. Сдача без материалов — «short»; с материалами списывает 2 кварца, 2 угля, 2 руды и 1 пак дров,
   выдаёт топор и ставит флаг; повторная сдача — «done».
4. Топор даёт −1 ОД на рубку деревьев (logging), на руду не действует.
5. Тексты заказа есть в ru и en.

Запуск: .venv\\Scripts\\python.exe smoke_330.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke330.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

A = 897001


async def run():
    import config
    from database.db import (init_db, close_db, add_user, add_item, get_item_by_name,
                             add_inventory_item, get_inventory_item, add_reputation,
                             axe_quest_state, turn_in_axe_quest, ensure_weapon_upgrade_items,
                             gather_ap_cost, ensure_recipes, ensure_recipe_shop_items)
    from utils.localization import STRINGS

    await init_db()
    await ensure_recipes()
    await ensure_recipe_shop_items()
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
        await add_user(A, "axe_q", "Топор", "")
        axe = await get_item_by_name(config.AXE_MASTER_NAME)
        check("топор создан при старте", axe is not None)
        check("топор не в магазине и не продаётся",
              axe is not None and axe["is_available"] == 0 and int(axe["sell_price"] or 0) == 0)
        from database.db import UNTRANSFERABLE_ITEMS
        check("топор нельзя передать", config.AXE_MASTER_NAME in UNTRANSFERABLE_ITEMS)

        check("ниже товарищества заказ закрыт", (await axe_quest_state(A))["open"] is False)
        check("сдача ниже товарищества — locked", await turn_in_axe_quest(A) == (False, "locked"))
        await add_reputation(A, "artel", config.AXE_QUEST_REP_MIN - 1)
        check("299 очков — закрыт", (await axe_quest_state(A))["open"] is False)
        await add_reputation(A, "artel", 1)
        check("300 очков — открыт", (await axe_quest_state(A))["open"] is True)

        check("без материалов — short", await turn_in_axe_quest(A) == (False, "short"))

        base_before = await gather_ap_cost(A, "logging", 10)
        base_ore = await gather_ap_cost(A, "mining", 12)

        for name, qty in config.AXE_QUEST_COST:
            item = await get_item_by_name(name)
            if not item:
                await add_item(name=name, description=name, price=0, sell_price=0, rarity=1,
                               category="resource", stock=-1, added_by=0)
                item = await get_item_by_name(name)
            await add_inventory_item(A, item["id"], qty)

        check("с материалами сдача проходит", await turn_in_axe_quest(A) == (True, "ok"))
        left = []
        for name, qty in config.AXE_QUEST_COST:
            item = await get_item_by_name(name)
            inv = await get_inventory_item(A, item["id"])
            left.append(int(inv["quantity"]) if inv else 0)
        check("материалы списаны полностью", all(v == 0 for v in left))
        axe_inv = await get_inventory_item(A, axe["id"])
        check("топор в инвентаре", axe_inv is not None and int(axe_inv["quantity"]) == 1)
        check("флаг заказа выставлен", (await axe_quest_state(A))["done"] is True)
        check("повторная сдача — done", await turn_in_axe_quest(A) == (False, "done"))

        base_after = await gather_ap_cost(A, "logging", 10)
        check("рубка с топором −1 ОД", base_after == base_before - config.AXE_MASTER_AP_BONUS)
        check("руда не меняется топором", await gather_ap_cost(A, "mining", 12) == base_ore)

        for key in ("logging.axe.button", "logging.axe.intro", "logging.axe.screen", "logging.axe.locked",
                    "logging.axe.already", "logging.axe.short", "logging.axe.done", "logging.axe.no_item"):
            check(f"текст {key} ru/en",
                  key in STRINGS and "ru" in STRINGS[key] and "en" in STRINGS[key])
    finally:
        await close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
