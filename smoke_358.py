"""Smoke v0.52.8: расходники в бою куба — набор из слотов зелий фиксируется при входе.

Проверяет:
1. Пустые слоты зелий → снимок набора пустой.
2. Лечебное зелье в potion1 и в инвентаре → снимок содержит слот, id, название и лечение.
3. start_cube_run сохраняет набор; get_cube_run отдаёт его обратно.
4. Смена слотов после входа не меняет набор забега (фиксация до конца захода).
5. Тексты кнопок и сообщений куба есть на ru и en.

Запуск: .venv\\Scripts\\python.exe smoke_358.py
"""
import asyncio
import json
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke358.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

UID = 358001


async def run():
    import config
    import database.db as db
    from utils.localization import STRINGS

    await db.init_db()
    passed = 0
    failed = 0

    def check(name, cond, extra=""):
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"  OK   {name}")
        else:
            failed += 1
            print(f"  FAIL {name} {extra}")

    try:
        print("1. Пустые слоты")
        snap = await db.cube_loadout_snapshot(UID)
        check("без слотов набор пустой", snap == [], str(snap))

        print("2. Лечебное зелье в слоте")
        await db.add_user(UID, "smoke358", "Smoke", "")
        potion_id = await db.add_item(
            name="Тестовая настойка", description="тест", price=10, sell_price=5, rarity=1,
            category="consumable", stock=-1, added_by=0, ap_cost=0, damage=0, heal=20, armor=0)
        await db.add_inventory_item(UID, potion_id, 2)
        await db.set_equipment_slot(UID, "potion1", potion_id)
        snap = await db.cube_loadout_snapshot(UID)
        check("набор содержит potion1", len(snap) == 1 and snap[0]["slot"] == "potion1", str(snap))
        check("в наборе id, название и лечение",
              snap and snap[0]["id"] == potion_id and snap[0]["name"] == "Тестовая настойка"
              and snap[0]["heal"] == 20, str(snap))

        print("3. Набор сохраняется в забеге")
        await db.start_cube_run(UID, ["А00001"] * 30, ["basic"] * 30, 100, snap)
        run = await db.get_cube_run(UID)
        check("забег создан с набором", run is not None and json.loads(run["loadout"]) == snap)

        print("4. Смена слотов после входа не меняет набор")
        await db.set_equipment_slot(UID, "potion1", 0)
        run = await db.get_cube_run(UID)
        check("набор забега не изменился", json.loads(run["loadout"]) == snap)
        check("в слоте теперь пусто", await db.cube_loadout_snapshot(UID) == [])

        print("5. Тексты")
        keys = ("cube.btn.slot", "cube.run.loadout", "cube.run.loadout_none", "cube.run.slot_used",
                "cube.run.slot_hit", "cube.alert.slot_none", "cube.alert.slot_noeffect", "cube.alert.slot_gone")
        ok = all(STRINGS.get(k, {}).get("ru") and STRINGS.get(k, {}).get("en") for k in keys)
        check("все тексты слотов есть на ru и en", ok)
        check("слотовая кнопка форматируется", "x2" in STRINGS["cube.btn.slot"]["ru"].format(name="A", qty=2))
        check("слот вспомогательного оружия не входит в набор (только зелья)",
              all(s["slot"].startswith("potion") for s in snap))
    finally:
        await db.close_db()

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
