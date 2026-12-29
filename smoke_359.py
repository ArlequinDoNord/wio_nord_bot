"""Smoke v0.52.9: кузнец ледяного куба — заточка оружия.

Проверяет:
1. Заточка ещё не использована: бонуса нет, бесплатная попытка не израсходована.
2. set_sharpen (3 боя, +1) даёт бонус в pilot_combat_stats (урон оружия +1).
3. sharpen_tick уменьшает бои; после последнего боя бонус пропадает.
4. Идеальная заточка — 5 боёв (константа), обычная — 3.
5. Порог «Дружба» (1000) задан в config и тексты кузницы есть на ru и en.

Запуск: .venv\\Scripts\\python.exe smoke_359.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke359.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

UID = 359001


async def run():
    import config
    import database.db as db
    from utils.combat_model import pilot_combat_stats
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
        await db.add_user(UID, "smoke359", "Smoke", "")
        print("1. Заточка не использована")
        s = await db.get_sharpen(UID)
        check("бесплатная попытка свободна", s["free_used"] == 0, str(s))
        check("бонуса нет", await db.sharpen_power(UID) == 0)

        print("2. Заточка даёт урон")
        base = (await pilot_combat_stats(UID))["weapon_damage"]
        await db.set_sharpen(UID, config.CUBE_SHARPEN_BATTLES, config.CUBE_SHARPEN_DMG)
        after = (await pilot_combat_stats(UID))["weapon_damage"]
        check("урон оружия +1 в боевой статистике", after == base + config.CUBE_SHARPEN_DMG, f"{base} -> {after}")
        check("бесплатная попытка использована", (await db.get_sharpen(UID))["free_used"] == 1)

        print("3. Бои уменьшают заточку")
        for _ in range(config.CUBE_SHARPEN_BATTLES):
            await db.sharpen_tick(UID)
        check("после 3 боёв бонус пропал", await db.sharpen_power(UID) == 0)
        check("после 3 боёв боёв не осталось", (await db.get_sharpen(UID))["battles_left"] == 0)
        await db.sharpen_tick(UID)
        check("счётчик не уходит в минус", (await db.get_sharpen(UID))["battles_left"] == 0)

        print("4. Длительность")
        check("обычная заточка — 3 боя", config.CUBE_SHARPEN_BATTLES == 3)
        check("идеальная — 5 боёв", config.CUBE_SHARPEN_BATTLES_IDEAL == 5)
        check("идеальная от «Дружбы» (1000)", config.CUBE_SMITH_TIER_REP == 1000)
        check("материал — жильный кварц", config.CUBE_SHARPEN_MATERIAL_NAME == "Жильный кварц")

        print("5. Тексты")
        keys = ("cube.master.intro", "cube.btn.smith_enter", "cube.smith.greet_low", "cube.smith.greet_high",
                "cube.smith.free_once", "cube.smith.sharp_active", "cube.smith.sharpened",
                "cube.smith.trade_soon", "cube.btn.trade", "cube.btn.sharpen_free", "cube.btn.sharpen_paid",
                "cube.btn.smith_leave", "cube.alert.sharpen_active", "cube.alert.sharpen_need_material",
                "cube.alert.trade_locked")
        check("все тексты кузницы есть на ru и en",
              all(STRINGS.get(k, {}).get("ru") and STRINGS.get(k, {}).get("en") for k in keys))
    finally:
        await db.close_db()

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
