"""Smoke v0.53.0: добыча льда в пустой комнате куба (ледяной коридор).

Проверяет:
1. Константы: 2 попытки, 15 ОД за попытку, шанс 30%.
2. mine_success: при ролле ниже 30 — удача, выше — неудача (детерминированный rng).
3. Попытка тратит ОД: remove_ap списывает 15; без ОД списания нет.
4. Счётчик попыток сохраняется в cube_runs (mine_left) и начинается с 2.
5. Тексты добычи есть на ru и en; кнопка смитy использует свой ключ (не cube.btn.forge кузни ордена).

Запуск: .venv\\Scripts\\python.exe smoke_360.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke360.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

UID = 360001


class _Roll:
    def __init__(self, value):
        self.value = value

    def random(self):
        return self.value


async def run():
    import config
    import database.db as db
    import utils.cube_run as cr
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
        print("1. Константы")
        check("2 попытки на пустую комнату", config.CUBE_MINE_ATTEMPTS == 2)
        check("15 ОД за попытку", config.CUBE_MINE_AP == 15)
        check("шанс 30%", config.CUBE_MINE_CHANCE == 30)

        print("2. Бросок")
        check("ролл 0.10 — удача", cr.mine_success(_Roll(0.10)) is True)
        check("ролл 0.29 — удача", cr.mine_success(_Roll(0.29)) is True)
        check("ролл 0.50 — неудача", cr.mine_success(_Roll(0.50)) is False)

        print("3. Списание ОД")
        await db.add_user(UID, "smoke360", "Smoke", "")
        conn = await db.get_db()
        await conn.execute("UPDATE users SET ap = 20 WHERE user_id = ?", (UID,))
        await conn.commit()
        check("с 20 ОД попытка проходит", await db.remove_ap(UID, config.CUBE_MINE_AP, "тест") is True)
        check("после списания 5 ОД", int((await db.get_user(UID))["ap"]) == 5)
        check("без ОД попытка не проходит", await db.remove_ap(UID, config.CUBE_MINE_AP, "тест") is False)

        print("4. Счётчик в забеге")
        await db.start_cube_run(UID, ["А00001"] * 30, ["empty"] * 30, 100, [])
        await db.update_cube_run(UID, enemy_key="mine", mine_left=config.CUBE_MINE_ATTEMPTS)
        run_row = await db.get_cube_run(UID)
        check("счётчик попыток = 2", int(run_row["mine_left"]) == 2)
        await db.update_cube_run(UID, mine_left=1)
        check("после первой попытки остаётся 1", int((await db.get_cube_run(UID))["mine_left"]) == 1)

        print("5. Тексты и ключи")
        keys = ("cube.btn.mine", "cube.run.mine", "cube.mine.got", "cube.mine.fail", "cube.alert.mine_done",
                "cube.alert.mine_no_item", "cube.alert.mine_no_ap", "cube.btn.smith_enter")
        check("все тексты добычи есть на ru и en",
              all(STRINGS.get(k, {}).get("ru") and STRINGS.get(k, {}).get("en") for k in keys))
        check("кнопка кузницы мастера не совпадает с кнопкой кузни ордена",
              STRINGS["cube.btn.smith_enter"]["ru"] != STRINGS["cube.btn.forge"]["ru"])
        check("предмет льда задан в конфиге", config.NEWYEAR_ICE_NAME == "Железный лёд")
    finally:
        await db.close_db()

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
