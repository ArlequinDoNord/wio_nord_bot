# -*- coding: utf-8 -*-
"""Smoke 321 — DoT врага от яда «Бутылочки» (utils/enemy_dots.py) для леса и шахты.

Проверяем:
- удар попал и яд активен (шанс 100) — яд ложится на врага в battle['enemy_dots'];
- без яда на оружии ничего не накладывается;
- тик снимает HP врага и учитывается в dealt;
- обычный враг может погибнуть от яда (HP уходит в 0);
- неубиваемый (unkillable) не опускается ниже 1 HP.

Прогон: .\\.venv\\Scripts\\python.exe smoke_321.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke321.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    from database.db import (init_db, close_db, add_user, add_item, add_inventory_item,
                             set_equipment_slot, apply_weapon_poison)
    from utils import enemy_dots
    from config import WEAPON_POISON_FIGHTS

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
        U = 9992321
        await add_user(U, "dots321", "Яд", "Тест")
        weapon_id = await add_item(
            name="Клинок 321", description="", price=50, sell_price=25,
            rarity=1, category="weapon", stock=-1, added_by=1, damage=4)
        await add_inventory_item(U, weapon_id, 1)
        await set_equipment_slot(U, "weapon", weapon_id)

        print("\n1. Без яда — ничего не накладывается")
        b0 = {'enemy_dots': {}, 'bat_hp': 10}
        line = await enemy_dots.roll_bottle_poison(U, b0)
        check("без яда строка пустая и DoT нет", line == "" and not b0['enemy_dots'])

        print("\n2. Яд накладывается на попадании")
        await apply_weapon_poison(U, weapon_id, 100, 3, WEAPON_POISON_FIGHTS)
        b1 = {'enemy_dots': {}, 'bat_hp': 10}
        line = await enemy_dots.roll_bottle_poison(U, b1)
        dot = b1['enemy_dots'].get('poison') or {}
        check("строка лога и DoT poison", bool(line) and dot.get('dmg') == 3)
        check("длительность DoT — 3 хода", dot.get('ticks') == 3)

        print("\n3. Тик снимает HP и учитывается в dealt")
        out = enemy_dots.tick_enemy_dots(b1, 'bat_hp')
        check("HP 10 → 7", b1['bat_hp'] == 7)
        check("dealt += 3", b1.get('dealt') == 3)
        check("строка тика есть", bool(out))

        print("\n4. Обычный враг умирает от яда")
        b2 = {'enemy_dots': {'poison': {'dmg': 3, 'ticks': 2}}, 'bat_hp': 2}
        enemy_dots.tick_enemy_dots(b2, 'bat_hp')
        check("HP 2 → 0 (смерть от яда)", b2['bat_hp'] == 0)

        print("\n5. Неубиваемый не падает ниже 1 HP")
        b3 = {'enemy_dots': {'poison': {'dmg': 3, 'ticks': 2}}, 'boar_hp': 2}
        enemy_dots.tick_enemy_dots(b3, 'boar_hp', unkillable=True)
        check("HP 2 → 1, не ниже", b3['boar_hp'] == 1)
        check("DoT продолжает тикать (ticks 1)", b3['enemy_dots']['poison']['ticks'] == 1)
    finally:
        await close_db()

    print(f"\nИТОГО: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
