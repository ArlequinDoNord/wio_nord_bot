"""Smoke v0.49.1: слоты зелий только для боевых расходников (энергетик — вне боя).

Проверяет:
1. item_is_battle_consumable: лечение, антидот и напиток — да; энергетик и шашка — нет.
2. item_fits_slot: энергетик не встаёт в potion1/potion2; зелье и антидот встают.
3. get_equipment_slot_items (боевая клавиатура): энергетик, попавший в слот, не показывается;
   зелье в слоте остаётся; шашка в слоте smoke не затронута.
4. ensure_battle_potion_slots: старый энергетик в слоте снимается, предмет остаётся
   в инвентаре, зелье в соседнем слоте не трогается; повторный запуск ничего не меняет.
5. Текст отказа заведён в обоих языках.

Запуск: .venv\\Scripts\\python.exe smoke_332.py
"""
import asyncio
import os
import sys
from types import SimpleNamespace

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke332.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    from database.db import (
        init_db, close_db, seed_default_items, seed_dungeon, ensure_dungeon_shop_items,
        add_user, get_item_by_name, get_inventory_item, add_inventory_item,
        set_equipment_slot, get_equipment, item_fits_slot, item_is_battle_consumable,
        get_equipment_slot_items, ensure_battle_potion_slots,
    )
    from utils.localization import STRINGS

    await init_db()
    await seed_default_items()
    await seed_dungeon()
    await ensure_dungeon_shop_items()

    uid = 999832
    await add_user(uid, "slotter", "Тест", "")

    passed = 0
    failed = 0

    def check(name, cond, extra=""):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name} {extra}")

    energy = await get_item_by_name("Энергетик")
    potion = await get_item_by_name("Малая настойка здоровья")
    antidote = await get_item_by_name("Антидот")
    smoke = await get_item_by_name("Дымовая шашка")
    vodka = await get_item_by_name("Водка")
    check("предметы найдены", all([energy, potion, antidote, smoke]))
    if not all([energy, potion, antidote, smoke]):
        await close_db()
        sys.exit(1)

    # ── 1. Хелпер ──
    check("энергетик — не боевой расходник", not item_is_battle_consumable(energy))
    check("зелье — боевой расходник", item_is_battle_consumable(potion))
    check("антидот — боевой расходник", item_is_battle_consumable(antidote))
    check("шашка — не боевой расходник в слотах зелий", not item_is_battle_consumable(smoke))
    if vodka and vodka["drink_effect"]:
        check("напиток с drink_effect — боевой", item_is_battle_consumable(vodka))

    # ── 2. item_fits_slot ──
    check("энергетик не встаёт в potion1", not item_fits_slot(energy, "potion1"))
    check("энергетик не встаёт в potion2", not item_fits_slot(energy, "potion2"))
    check("зелье встаёт в potion1", item_fits_slot(potion, "potion1"))
    check("антидот встаёт в potion2", item_fits_slot(antidote, "potion2"))
    check("шашка встаёт только в smoke",
          item_fits_slot(smoke, "smoke") and not item_fits_slot(smoke, "potion1"))

    # ── 3. Боевые слоты ──
    await add_inventory_item(uid, energy["id"], 2)
    await add_inventory_item(uid, potion["id"], 2)
    await add_inventory_item(uid, smoke["id"], 1)
    await set_equipment_slot(uid, "potion1", energy["id"])
    await set_equipment_slot(uid, "potion2", potion["id"])
    await set_equipment_slot(uid, "smoke", smoke["id"])
    slots = await get_equipment_slot_items(uid, include_smoke=True)
    slot_ids = {s: row["id"] for s, row in slots}
    check("энергетик в слоте не показывается в бою", "potion1" not in slot_ids, str(slot_ids))
    check("зелье в слоте показывается в бою", slot_ids.get("potion2") == potion["id"])
    check("шашка в слоте smoke не затронута", slot_ids.get("smoke") == smoke["id"])

    # ── 4. Миграция ──
    cleaned = await ensure_battle_potion_slots()
    eq = await get_equipment(uid)
    check("миграция нашла пользователя с энергетиком", cleaned >= 1, f"cleaned={cleaned}")
    check("энергетик снят из potion1", "potion1" not in eq, str(eq))
    check("зелье в potion2 осталось", eq.get("potion2") == potion["id"])
    check("шашка в smoke осталась", eq.get("smoke") == smoke["id"])
    inv_energy = await get_inventory_item(uid, energy["id"])
    check("энергетик остался в инвентаре", inv_energy and inv_energy["quantity"] == 2)
    again = await ensure_battle_potion_slots()
    check("повторный запуск ничего не меняет", again == 0, f"again={again}")
    eq2 = await get_equipment(uid)
    check("после повторного запуска слоты те же", eq2 == eq, str(eq2))

    # ── 5. Тексты ──
    check("текст отказа есть в ru",
          STRINGS["inv.slot.not_battle"]["ru"].startswith("❌"))
    check("текст отказа есть в en",
          STRINGS["inv.slot.not_battle"]["en"].startswith("❌"))

    await close_db()
    print(f"\nSmoke 332: {passed} passed, {failed} failed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    try:
        asyncio.run(run())
    except SystemExit:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        from database.db import close_db
        asyncio.run(close_db())
        print(f"SMOKE ERROR: {e!r}")
        sys.exit(1)
