"""Smoke v0.50.0: фракция «Рыцари Покрова» не выводится во вкладке репутации.

Проверяет:
1. Список фракций вкладки репутации — только артель; ключ рыцарей не входит.
2. Очки рыцарей начислены, но во вкладке «Репутация» их нет.

Запуск: .venv\\Scripts\\python.exe smoke_341.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke341.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))

UID = 991341


async def run():
    import config
    import database.db as db
    from bot.handlers.profile import REPUTATION_FACTION_KEYS, build_reputation_tab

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

    check("артель во вкладке репутации", "artel" in REPUTATION_FACTION_KEYS)
    check("рыцари не входят в список вкладки",
          config.CUBE_FACTION_KEY not in REPUTATION_FACTION_KEYS)

    await db.add_reputation(UID, config.CUBE_FACTION_KEY, 100)
    text, _kb = await build_reputation_tab(UID)
    check("очки рыцарей начислены", await db.get_reputation(UID, config.CUBE_FACTION_KEY) == 100)
    check("во вкладке нет строки рыцарей",
          "rep.faction." + config.CUBE_FACTION_KEY not in text and "Рыцар" not in text, text)

    await db.close_db()
    print(f"\nSmoke 341: {passed} passed, {failed} failed")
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
