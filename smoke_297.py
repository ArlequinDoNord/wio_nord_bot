"""Smoke 297: разделка сырой рыбы из инвентаря (add_fish_catch kind='fish' кладёт рыбу в инвентарь).

Проверяет:
1. Рыба, добавленная через add_fish_catch, попадает в список разделки с количеством и в инвентарь.
2. Разделка 2 из 3 списывает 2, в инвентаре остаётся 1 со сроком годности.
3. «Всё» списывает оставшуюся рыбу, инвентарь пуст.
4. Инвентарь и добавленная рыба складываются в одну стопку и разделываются вместе.
5. Без навыка разделки рыба не трогается.

Запуск: .venv\\Scripts\\python.exe smoke_297.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke297.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    from database.db import (
        init_db, close_db, add_user, get_item_by_name, add_inventory_item,
        add_fish_catch, get_inventory_item, learn_processing_skill,
        ensure_dungeon_reservoir_items, ensure_water_fish, get_cuttable_qty,
    )
    from utils.cutting import cut_candidates, process_cutting
    from utils.crafting import CraftError

    await init_db()
    await ensure_dungeon_reservoir_items()
    await ensure_water_fish()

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

    fish = await get_item_by_name("Мерцающий сом")
    check("рыба водохранилища засеяна", fish is not None)
    uid = 297001
    await add_user(uid, "c297", "Разделщик", "")
    await learn_processing_skill(uid, "fish_cut")
    for _ in range(3):
        await add_fish_catch(uid, fish["id"], weight=2, kind="fish")

    print("\nСырая рыба из add_fish_catch — в инвентаре:")
    cands = await cut_candidates(uid, "fish")
    check("рыба в списке разделки с количеством 3",
          any(c["id"] == fish["id"] and int(c["quantity"]) == 3 for c in cands))
    inv = await get_inventory_item(uid, fish["id"])
    check("в инвентаре 3 штуки с сроком годности",
          inv is not None and int(inv["quantity"]) == 3 and inv["expires_at"] is not None)
    check("доступно к разделке 3", await get_cuttable_qty(uid, fish["id"]) == 3)

    print("\nРазделка 2 из 3:")
    out = await process_cutting(uid, fish["id"], mode="2")
    check("разделано 2", out["count"] == 2)
    inv = await get_inventory_item(uid, fish["id"])
    check("в инвентаре остался 1", inv is not None and int(inv["quantity"]) == 1)
    check("у остатка сохранён срок годности",
          inv is not None and inv["expires_at"] is not None)

    print("\nВсё оставшееся:")
    out2 = await process_cutting(uid, fish["id"], mode="all")
    check("разделано 1", out2["count"] == 1)
    check("инвентарь рыбы пуст", await get_inventory_item(uid, fish["id"]) is None)
    check("список разделки пуст", not [c for c in await cut_candidates(uid, "fish")
                                       if c["id"] == fish["id"]])

    print("\nИнвентарь и добавленная рыба вместе:")
    await add_fish_catch(uid, fish["id"], weight=2, kind="fish")
    await add_inventory_item(uid, fish["id"], 2)
    check("доступно 3 (1 добавлен + 2 в инвентаре)", await get_cuttable_qty(uid, fish["id"]) == 3)
    await process_cutting(uid, fish["id"], mode="all")
    check("инвентарь очищен", await get_inventory_item(uid, fish["id"]) is None)

    print("\nБез навыка разделки:")
    uid2 = 297002
    await add_user(uid2, "c297b", "Без навыка", "")
    await add_fish_catch(uid2, fish["id"], weight=2, kind="fish")
    try:
        await process_cutting(uid2, fish["id"], mode="1")
        refused = False
    except CraftError:
        refused = True
    check("без навыка разделка отказана", refused)
    inv2 = await get_inventory_item(uid2, fish["id"])
    check("рыба без навыка не списана",
          inv2 is not None and int(inv2["quantity"]) == 1)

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
