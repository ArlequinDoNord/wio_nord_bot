"""Smoke v0.53.7: лут врагов ледяного куба (utils/cube_loot.py + засев предметов).

Проверяет:
1. Общий лут падает со всех врагов кроме барса; шанс по группам (базовые 10%, сильные 15%, боссы 20%).
2. Барс не даёт лута.
3. Уникальный предмет (сфера) помечен once=True; остальные — нет.
4. Все выдаваемые предметы есть в базе после засева (ensure-функции).
5. Однократная выдача: cube_unique_claimed/cube_unique_mark работают.

Запуск: .venv\\Scripts\\python.exe smoke_367.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke367.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

UID = 367001


class _Always:
    def random(self):
        return 0.0


class _Never:
    def random(self):
        return 0.999999


async def run():
    import database.db as db
    from utils import cube_loot as cl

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
        print("1. Общий лут по группам")
        basic = {n for n, _, _ in cl.roll_loot("cube_basic_1", _Always()) if n in
                 ("Морозная пыль севера", "Странная нить", "Обрывок страницы")}
        check("базовый: общий лут при 0.0 падает весь", len(basic) == 3, str(basic))
        none_common = [n for n, _, _ in cl.roll_loot("cube_strong_1", _Never())]
        check("при 0.999 ничего не падает", none_common == [], str(none_common))
        check("общий лут по группам: 10/15/20",
              dict(cl.COMMON_LOOT)["Странная нить"] == {"basic": 10, "strong": 15, "boss": 20})

        print("2. Барс без лута")
        check("барс: пустой список", cl.roll_loot("cube_bars", _Always()) == [])

        print("3. Однократные предметы")
        boss = cl.ENEMY_LOOT["cube_boss"]
        sphere = [e for e in boss if e[0] == "Загадочная сфера непонятной природы"]
        check("сфера у босса с once=True", sphere and sphere[0][3] is True)
        check("ключ у босса без once", [e for e in boss if e[0] == "Ключ ледяного куба"][0][3] is False)

        print("4. Засев предметов")
        await db.ensure_knights_items()
        await db.ensure_mine_items()
        await db.ensure_cube_items()
        await db.ensure_newyear_outfit_items()
        await db.ensure_cube_loot_items()
        missing = []
        for name in sorted(cl.all_loot_names()):
            if not await db.get_item_by_name(name):
                missing.append(name)
        check("все выдаваемые предметы есть в базе", not missing, str(missing))
        igla = await db.get_item_by_name("Игла признания")
        check("игла — экипировка слота вспомогательного оружия",
              igla and igla["category"] == "equipment" and igla["equip_slot"] == "weapon_aux")

        print("5. Однократная выдача")
        await db.add_user(UID, "smoke367", "Smoke", "")
        check("сфера ещё не выдана", not await db.cube_unique_claimed(UID, "Загадочная сфера непонятной природы"))
        await db.cube_unique_mark(UID, "Загадочная сфера непонятной природы")
        check("после отметки — выдана", await db.cube_unique_claimed(UID, "Загадочная сфера непонятной природы"))
        await db.cube_unique_mark(UID, "Загадочная сфера непонятной природы")
        check("повторная отметка не ломает", await db.cube_unique_claimed(UID, "Загадочная сфера непонятной природы"))
    finally:
        await db.close_db()

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
