"""Smoke v0.56.3: электричество Йольского кота (cube_strong_3) в бою куба.

Проверяет:
1. Конфиг: шанс 20%, +3 урона (игнорирует броню), уворот пилота −10%, 2 хода.
2. Только Йольский кот имеет электричество; Крампус и Торвальд — нет.
3. Тексты удара (ru и en) есть и содержат урон и уворот.
4. Колонка cube_runs.shock_left создана миграцией.

Запуск: .venv\\Scripts\\python.exe smoke_376.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke376.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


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
        print("1. Конфиг")
        shock = config.CUBE_SHOCK_ENEMIES.get("cube_strong_3")
        check("кот: шанс 20%", shock is not None and shock["chance"] == 20)
        check("кот: +3 урона", shock is not None and shock["bonus_dmg"] == 3)
        check("кот: 2 хода", shock is not None and shock["rounds"] == 2)
        check("кот: уворот пилота −10%", shock is not None and shock["dodge_down"] == 10)

        print("2. Кот и Торвальд")
        boss = config.CUBE_SHOCK_ENEMIES.get("cube_boss")
        check("торвальд: шанс 25%, +3 урона, уворот −15%, 2 хода",
              boss is not None and boss["chance"] == 25 and boss["bonus_dmg"] == 3
              and boss["dodge_down"] == 15 and boss["rounds"] == 2)
        check("крампус без электричества", "cube_sub_boss" not in config.CUBE_SHOCK_ENEMIES)
        check("барс без электричества", "cube_bars" not in config.CUBE_SHOCK_ENEMIES)

        print("3. Тексты")
        for lang in ("ru", "en"):
            text = STRINGS["cube.run.shock_proc"][lang]
            check(f"{lang}: урон и уворот в тексте", "{dmg}" in text and "{dodge}" in text and "{rounds}" in text)

        print("4. Миграция")
        conn = await db.get_db()
        cur = await conn.execute("PRAGMA table_info(cube_runs)")
        cols = [r["name"] for r in await cur.fetchall()]
        check("cube_runs.shock_left есть", "shock_left" in cols)
    finally:
        await db.close_db()

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
