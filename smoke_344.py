"""Smoke v0.51.2: слот «Штаны» (`pants`) для комплектов новогоднего ивента.

Проверяет:
1. 'pants' входит в ARMOR_SLOTS и EQUIPMENT_SLOT_LABELS с подписью «Штаны».
2. Предмет-штаны (category=equipment, armor>0, equip_slot='pants') подходит в слот 'pants'.
3. Тот же предмет не подходит в слот 'legs' (ботинки) и наоборот.
4. Предмет без брони в 'pants' не подходит.

Запуск: .venv\\Scripts\\python.exe smoke_344.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke344.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    import database.db as db

    await db.init_db()
    passed = 0
    failed = 0

    def check(name, cond, extra=""):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name} {extra}")

    check("pants в ARMOR_SLOTS", "pants" in db.ARMOR_SLOTS)
    check("подпись «Штаны»", db.EQUIPMENT_SLOT_LABELS.get("pants") == "Штаны")

    pants_id = await db.add_item(
        name="Тестовые штаны", description="", price=0, sell_price=0, rarity=2,
        category="equipment", stock=-1, added_by=0, ap_cost=0, damage=0, heal=0, armor=2)
    await db.update_item(pants_id, equip_slot="pants")
    pants = await db.get_item_by_name("Тестовые штаны")
    check("штаны подходят в pants", db.item_fits_slot(pants, "pants") is True)
    check("штаны не подходят в legs", db.item_fits_slot(pants, "legs") is False)

    boots_id = await db.add_item(
        name="Тестовые сапоги", description="", price=0, sell_price=0, rarity=2,
        category="equipment", stock=-1, added_by=0, ap_cost=0, damage=0, heal=0, armor=2)
    await db.update_item(boots_id, equip_slot="legs")
    boots = await db.get_item_by_name("Тестовые сапоги")
    check("ботинки подходят в legs", db.item_fits_slot(boots, "legs") is True)
    check("ботинки не подходят в pants", db.item_fits_slot(boots, "pants") is False)

    bare_id = await db.add_item(
        name="Тестовые штаны без брони", description="", price=0, sell_price=0, rarity=1,
        category="equipment", stock=-1, added_by=0, ap_cost=0, damage=0, heal=0, armor=0)
    await db.update_item(bare_id, equip_slot="pants")
    bare = await db.get_item_by_name("Тестовые штаны без брони")
    check("без брони в pants не подходит", db.item_fits_slot(bare, "pants") is False)

    print(f"Smoke 344: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    failed = asyncio.run(run())
    sys.exit(1 if failed else 0)
