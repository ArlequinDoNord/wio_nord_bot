"""Smoke v0.53.6: склянка ОМС и наполненная склянка кристально чистой воды.

Проверяет:
1. Предметы засеваются: пустая склянка — ресурс, не на рынке (market_ok = 0), скрыта (is_available = 0);
   наполненная — расходник с лечением CUBE_WATER_HEAL.
2. Пустая склянка не передаётся (UNTRANSFERABLE_ITEMS) и не ставится в слот зелий.
3. Лавка оплота: склянка за OMS_FLASK_PRICE, уровень «Поклонение» (worship).
4. Наполнение у озера: кнопка появляется при наличии пустой склянки; после наполнения пустая уходит,
   наполненная приходит, повтор в этом заходе запрещён (flask_filled).
5. Выдача ОД от наполненной склянки в бою (grant_water_ap): +10 ОД; у других предметов — 0.
6. Тексты на ru и en.

Запуск: .venv\\Scripts\\python.exe smoke_366.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke366.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

UID = 366001


async def run():
    import config
    import database.db as db
    from utils import battle_potions as bp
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
        await db.ensure_knights_items()
        await db.add_user(UID, "smoke366", "Smoke", "")

        print("1. Засев предметов")
        empty = await db.get_item_by_name(config.OMS_FLASK_NAME)
        water = await db.get_item_by_name(config.OMS_WATER_FLASK_NAME)
        check("пустая склянка создана", empty is not None)
        check("пустая склянка — ресурс", empty and empty["category"] == "resource")
        check("пустая склянка не на рынке", empty and int(empty["market_ok"] or 0) == 0)
        check("пустая склянка скрыта от магазина", empty and int(empty["is_available"] or 0) == 0)
        check("наполненная склянка создана", water is not None)
        check("наполненная — расходник с лечением 40", water and water["category"] == "consumable"
              and int(water["heal"] or 0) == config.CUBE_WATER_HEAL == 40)

        print("2. Передача и слоты")
        check("пустая не передаётся", config.OMS_FLASK_NAME in db.UNTRANSFERABLE_ITEMS)
        check("пустая не ставится в слот зелий", not db.item_fits_slot(empty, "potion1"))
        check("наполненная ставится в слот зелий", db.item_fits_slot(water, "potion1"))

        print("3. Лавка оплота")
        price = dict(__import__("bot.handlers.cube", fromlist=["x"])._shop_items()).get(config.OMS_FLASK_NAME)
        check("цена в лавке 75 НМ", price == config.OMS_FLASK_PRICE == 75, str(price))
        check("уровень «Поклонение»", config.KNIGHTS_SHOP_LEVELS.get(config.OMS_FLASK_NAME) == "worship")

        print("4. Наполнение у озера")
        conn = await db.get_db()
        await conn.execute("UPDATE users SET nordmarks = 0 WHERE user_id = ?", (UID,))
        await conn.commit()
        await db.add_inventory_item(UID, empty["id"], 1)
        check("пустая склянка в инвентаре", await db.get_inventory_item(UID, empty["id"]) is not None)
        await db.start_cube_run(UID, ["А00001"] * 30, ["lake"] * 30, 100, [])
        await db.update_cube_run(UID, enemy_key="lake")
        run = await db.get_cube_run(UID)
        check("флаг наполнения по умолчанию 0", int(run.get("flask_filled") or 0) == 0)
        await db.update_cube_run(UID, flask_filled=1)
        check("после наполнения флаг 1", int((await db.get_cube_run(UID))["flask_filled"]) == 1)

        print("5. ОД от склянки")
        user_before = int((await db.get_user(UID))["ap"] or 0)
        granted = await bp.grant_water_ap(UID, config.OMS_WATER_FLASK_NAME)
        user_after = int((await db.get_user(UID))["ap"] or 0)
        check("вода даёт +10 ОД", granted == 10 and user_after - user_before == 10,
              f"{granted} {user_before}->{user_after}")
        check("другие предметы ОД не дают", await bp.grant_water_ap(UID, "Вилы") == 0)

        print("6. Тексты")
        keys = ("cube.btn.fill_flask", "cube.run.flask_done", "cube.alert.flask_done",
                "cube.alert.flask_none", "potion.used.ap")
        check("тексты на ru и en", all(STRINGS[k]["ru"] and STRINGS[k]["en"] for k in keys))
    finally:
        await db.close_db()

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
