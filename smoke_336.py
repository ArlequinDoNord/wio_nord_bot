"""Smoke v0.50.2: Ледяной куб, первый этап — учёт гибели и фракция «Рыцари Покрова».

Проверяет:
1. До гибели фракция закрыта (cube_faction_open == False).
2. Первая гибель возвращает True (рыцарь пишет пилоту), фракция открывается.
3. Повторные гибели возвращают False и не ломают открытие.
4. Тексты сообщения рыцаря есть в ru и en и различаются.
5. Репутация фракции считается по общим порогам (add_reputation / reputation_level).
6. У другого пилота фракция по-прежнему закрыта.

Запуск: .venv\\Scripts\\python.exe smoke_336.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke336.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))

UID = 991336
UID2 = 991337


async def run():
    import config
    import database.db as db
    from utils.localization import STRINGS, use_lang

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

    check("до гибели фракция закрыта", await db.cube_faction_open(UID) is False)
    check("первая гибель → рыцарь пишет", await db.cube_on_death(UID) is True)
    check("после первой гибели фракция открыта", await db.cube_faction_open(UID) is True)
    check("вторая гибель → без повтора", await db.cube_on_death(UID) is False)
    check("третья гибель → без повтора", await db.cube_on_death(UID) is False)
    check("фракция остаётся открытой", await db.cube_faction_open(UID) is True)

    ru = STRINGS["cube.knights.intro"]["ru"]
    en = STRINGS["cube.knights.intro"]["en"]
    check("текст рыцаря есть в ru", bool(ru.strip()))
    check("текст рыцаря есть в en", bool(en.strip()))
    check("ru и en различаются", ru != en)

    res = await db.add_reputation(UID, config.CUBE_FACTION_KEY, 60)
    check("репутация фракции растёт", res["points"] == 60)
    check("60 очков → уровень «friendly»", res["level"] == "friendly", str(res))

    check("другой пилот: фракция закрыта", await db.cube_faction_open(UID2) is False)
    use_lang("ru")

    await db.close_db()
    print(f"\nSmoke 336: {passed} passed, {failed} failed")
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
