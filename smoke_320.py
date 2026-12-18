# -*- coding: utf-8 -*-
"""Smoke 320 — яд на оружии (weapon_poison): нанесение, счётчик боёв, обновление.

Проверяем:
- apply_weapon_poison сохраняет шанс, урон и 10 боёв;
- повторное нанесение обновляет счётчик, а не складывает;
- каждый завершённый бой (log_combat_fight) списывает один бой с экипированного оружия;
- бой без экипированного оружия счётчик не трогает;
- после исчерпания яд неактивен (get_weapon_poison -> None).

Прогон: .\\.venv\\Scripts\\python.exe smoke_320.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke320.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    from database.db import (init_db, close_db, add_user, add_item, add_inventory_item,
                             set_equipment_slot, apply_weapon_poison, get_weapon_poison,
                             log_combat_fight, clear_equipment_slot)
    from config import WEAPON_POISON_CHANCE, WEAPON_POISON_DMG, WEAPON_POISON_FIGHTS

    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"  OK  {name}")
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        await init_db()
        U = 9992320
        await add_user(U, "poison320", "Отравитель", "Тест")
        weapon_id = await add_item(
            name="Нож для яда 320", description="", price=50, sell_price=25,
            rarity=1, category="weapon", stock=-1, added_by=1, damage=4)
        await add_inventory_item(U, weapon_id, 1)
        await set_equipment_slot(U, "weapon", weapon_id)

        print("\n1. Нанесение яда")
        await apply_weapon_poison(U, weapon_id, WEAPON_POISON_CHANCE,
                                  WEAPON_POISON_DMG, WEAPON_POISON_FIGHTS)
        p = await get_weapon_poison(U, weapon_id)
        check("яд активен", p is not None)
        check("шанс, урон и 5 боёв", p is not None and p["chance"] == 40
              and p["dmg"] == 3 and p["fights_left"] == 5)

        print("\n2. Бои списывают счётчик")
        await log_combat_fight(user_id=U, source="forest", outcome="win")
        await log_combat_fight(user_id=U, source="dungeon", outcome="death")
        p = await get_weapon_poison(U, weapon_id)
        check("два боя списали 2", p is not None and p["fights_left"] == 3)

        print("\n3. Повторное нанесение обновляет, а не складывает")
        await apply_weapon_poison(U, weapon_id, WEAPON_POISON_CHANCE,
                                  WEAPON_POISON_DMG, WEAPON_POISON_FIGHTS)
        p = await get_weapon_poison(U, weapon_id)
        check("счётчик снова 5", p is not None and p["fights_left"] == 5)

        print("\n4. Исчерпание")
        for _ in range(5):
            await log_combat_fight(user_id=U, source="mine", outcome="win")
        check("после 5 боёв яд неактивен", await get_weapon_poison(U, weapon_id) is None)

        print("\n5. Без экипированного оружия")
        await apply_weapon_poison(U, weapon_id, WEAPON_POISON_CHANCE,
                                  WEAPON_POISON_DMG, WEAPON_POISON_FIGHTS)
        await clear_equipment_slot(U, "weapon")
        await log_combat_fight(user_id=U, source="forest", outcome="win")
        p = await get_weapon_poison(U, weapon_id)
        check("бой без оружия не списывает", p is not None and p["fights_left"] == 5)
    finally:
        await close_db()

    print(f"\nИТОГО: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
