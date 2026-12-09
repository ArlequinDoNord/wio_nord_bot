"""Smoke v0.47.2: кнопка «Измельчить» (понижение расходника на один уровень) и шанс водорослей 8%.

Проверяет:
1. В список измельчения попадают только предметы из CONVERT_DOWN, с количеством в инвентаре.
2. Изысканный слайс → 2 дольки; дольки → 4 кубика; рыбное филе → 4 ломтика.
3. Кубики (нижний уровень) не измельчаются.
4. Шанс водорослей в мешке наживки = 8.

Запуск: .venv\\Scripts\\python.exe smoke_295.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke295.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

U = 902001


async def run():
    import config
    import database.db as D
    from utils import cutting as C
    from utils.crafting import CraftError

    await D.init_db()
    await D.ensure_forest_items()
    await D.ensure_forest_mushrooms()
    await D.ensure_forest_zones()
    await D.ensure_forest_berry_items()
    await D.ensure_forest_berry_pool()
    await D.ensure_winter_forest()
    await D.ensure_water_fish()
    await D.ensure_cutting_items()
    await D.ensure_cutting_recipes()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        await D.add_user(U, "grind295", "Повар", "")
        slice_ = await D.get_item_by_name("Изысканные грибные слайсы")
        dolka = await D.get_item_by_name("Грибные дольки")
        kub = await D.get_item_by_name("Грибные кубики")
        fillet = await D.get_item_by_name("Рыбное филе")
        await D.add_inventory_item(U, slice_["id"], 1)
        await D.add_inventory_item(U, dolka["id"], 2)
        await D.add_inventory_item(U, kub["id"], 5)
        await D.add_inventory_item(U, fillet["id"], 1)

        cands = {c["name"]: int(c["quantity"]) for c in await C.grind_candidates(U)}
        check("в списке слайс, дольки, филе", {"Изысканные грибные слайсы", "Грибные дольки", "Рыбное филе"} <= set(cands))
        check("кубики не измельчаются", "Грибные кубики" not in cands)

        out = await C.convert_down(U, slice_["id"], 1)
        check("слайс → 2 дольки", out["count"] == 2 and out["result"] == "Грибные дольки")
        out = await C.convert_down(U, dolka["id"], 3)
        check("3 дольки → 12 кубиков", out["count"] == 12 and out["result"] == "Грибные кубики")
        out = await C.convert_down(U, fillet["id"], 1)
        check("рыбное филе → 4 ломтика", out["count"] == 4 and out["result"] == "Рыбные ломтики")
        try:
            await C.convert_down(U, kub["id"], 1)
            check("кубики не измельчаются", False)
        except CraftError:
            check("кубики не измельчаются", True)

        check("шанс водорослей в наживке 8%", config.FISH_BAIT_SEAWEED_CHANCE == 8)
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
