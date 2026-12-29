"""Smoke v0.53.1: заточка кузнеца тикает на всех боях; слот вспомогательного оружия в кубе.

Проверяет:
1. log_combat_fight уменьшает заточку (лес, подземелье, шахта и т.д. пишут итог через неё).
2. Дуэльный финиш (_finish_battle) тикает заточку обоих участников — проверяем через sharpen_tick в модуле.
3. Лаборатория: тикает в _sharpen_tick_session (функция есть и вызывается из _player_death).
4. Снимок набора куба: фейерверк из weapon_aux попадает в набор с уроном NEWYEAR_FIREWORK_DMG.
5. Тексты фейерверка есть на ru и en.

Запуск: .venv\\Scripts\\python.exe smoke_361.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke361.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

UID = 361001
UID2 = 361002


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
        await db.add_user(UID, "smoke361", "Smoke", "")
        await db.add_user(UID2, "smoke361b", "Smoke", "")

        print("1. Заточка тикает на бое (log_combat_fight)")
        await db.set_sharpen(UID, 3, config.CUBE_SHARPEN_DMG)
        await db.log_combat_fight(user_id=UID, source="forest", outcome="win")
        check("после боя в лесу осталось 2", (await db.get_sharpen(UID))["battles_left"] == 2)
        await db.log_combat_fight(user_id=UID, source="fire_lab", outcome="death")
        check("после второго боя осталось 1", (await db.get_sharpen(UID))["battles_left"] == 1)

        print("2. Дуэль")
        import bot.handlers.duel as duel_mod
        import inspect
        src = inspect.getsource(duel_mod._finish_battle)
        check("_finish_battle тикает оба профиля", "sharpen_tick(duel['challenger_id'])" in src
              and "sharpen_tick(duel['opponent_id'])" in src)
        await db.set_sharpen(UID2, 2, config.CUBE_SHARPEN_DMG)
        await db.sharpen_tick(UID2)
        check("тик дуэли уменьшает счётчик", (await db.get_sharpen(UID2))["battles_left"] == 1)

        print("3. Лаборатория")
        import bot.handlers.fire_event as fire_mod
        check("есть хелпер тика сессии лаборатории", callable(getattr(fire_mod, "_sharpen_tick_session", None)))
        src = inspect.getsource(fire_mod._player_death)
        check("смерть в лаборатории тикает заточку", "_sharpen_tick_session(session_id)" in src)

        print("4. Фейерверк в наборе куба")
        firework = await db.add_item(
            name=config.NEWYEAR_FIREWORK_NAME, description="тест", price=10, sell_price=5, rarity=1,
            category="consumable", stock=-1, added_by=0, ap_cost=0, damage=0, heal=0, armor=0)
        await db.add_inventory_item(UID, firework, 2)
        await db.set_equipment_slot(UID, "weapon_aux", firework)
        snap = await db.cube_loadout_snapshot(UID)
        fw = [s for s in snap if s["slot"] == "firework"]
        check("фейерверк попал в набор", len(fw) == 1, str(snap))
        check("урон фейерверка — NEWYEAR_FIREWORK_DMG",
              fw and fw[0]["dmg"] == config.NEWYEAR_FIREWORK_DMG)

        print("5. Тексты")
        keys = ("cube.run.firework", "cube.alert.firework_no_fight")
        check("тексты фейерверка на ru и en",
              all(STRINGS.get(k, {}).get("ru") and STRINGS.get(k, {}).get("en") for k in keys))
    finally:
        await db.close_db()

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
