"""Smoke v0.53.9: игла признания — расходник слота weapon_aux в бою (подземелье и куб).

Проверяет:
1. Игла в weapon_aux определяется как расходник с уроном NEWYEAR_IGLA_DMG (3), фейерверк — с уроном 5.
2. Заряд иглы списывается; при нуле слот пустой.
3. Снимок набора куба (cube_loadout_snapshot) берёт иглу с уроном 3, слот firework.
4. Посторонний предмет в weapon_aux расходником не считается.

Запуск: .venv\\Scripts\\python.exe smoke_369.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke369.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

UID = 369001


async def run():
    import config
    import database.db as db
    from bot.handlers import dungeon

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
        await db.add_user(UID, "smoke369", "Smoke", "")
        await db.ensure_mine_items()
        await db.ensure_cube_loot_items()
        await db.ensure_newyear_outfit_items()

        print("1. Расходники weapon_aux")
        check("игла с уроном 3", config.NEWYEAR_AUX_CONSUMABLES.get(config.NEWYEAR_IGLA_NAME) == 3)
        check("фейерверк с уроном 5", config.NEWYEAR_AUX_CONSUMABLES.get(config.NEWYEAR_FIREWORK_NAME) == 5)

        igla = await db.get_item_by_name(config.NEWYEAR_IGLA_NAME)
        check("игла есть в базе", igla is not None)
        await db.add_inventory_item(UID, igla["id"], 2)
        await db.set_equipment_slot(UID, "weapon_aux", igla["id"])

        slot = await dungeon._firework_slot(UID)
        check("игла видна как расходник", slot is not None and slot["name"] == config.NEWYEAR_IGLA_NAME, str(slot))
        check("урон иглы 3", slot is not None and slot["dmg"] == 3)
        check("заряды 2", slot is not None and slot["quantity"] == 2)

        print("2. Списание заряда")
        check("заряд списан", await dungeon._take_firework(UID) is True)
        slot = await dungeon._firework_slot(UID)
        check("осталось 1", slot is not None and slot["quantity"] == 1)
        await dungeon._take_firework(UID)
        check("после последнего заряда слот пуст", await dungeon._firework_slot(UID) is None)
        check("без заряда списать нельзя", await dungeon._take_firework(UID) is False)

        print("3. Снимок набора куба")
        await db.add_inventory_item(UID, igla["id"], 1)
        await db.set_equipment_slot(UID, "weapon_aux", igla["id"])
        loadout = await db.cube_loadout_snapshot(UID)
        aux = [i for i in loadout if i["slot"] == "firework"]
        check("игла попала в набор куба", len(aux) == 1 and aux[0]["name"] == config.NEWYEAR_IGLA_NAME, str(loadout))
        check("урон в наборе 3", aux and aux[0]["dmg"] == 3)

        print("4. Посторонний предмет")
        ore = await db.get_item_by_name("Железная руда")
        check("руда есть в базе", ore is not None)
        await db.add_inventory_item(UID, ore["id"], 1)
        await db.set_equipment_slot(UID, "weapon_aux", ore["id"])
        check("руда в weapon_aux не расходник", await dungeon._firework_slot(UID) is None)
    finally:
        await db.close_db()

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
