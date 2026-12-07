"""Smoke v0.44.10: предметы пожертвований (пламенная руда, гриб, ягоды) добываются только во время события.

Проверяет:
1. Вне окна события пламенная руда не выпадает (tree_collect_allowed → False).
2. Во время события — выпадает, пока не набран лимит пожертвования.
3. Обычная руда (не пожертвование) не зависит от события.

Запуск: .venv\\Scripts\\python.exe smoke_272.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke272.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

U = 900201


async def run():
    import config
    import database.db as D

    await D.init_db()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    real = D.fire_event_active
    try:
        await D.add_user(U, "fire_test", "Тест", "")
        name = config.FIRE_ORE_NAME

        D.fire_event_active = lambda: False
        check("вне события: пламенная руда не добывается", await D.tree_collect_allowed(U, name) is False)

        D.fire_event_active = lambda: True
        check("в событии: пламенная руда добывается", await D.tree_collect_allowed(U, name) is True)

        check("обычная руда не зависит от события",
              await D.tree_collect_allowed(U, config.MINE_ORE_NAME) is True)
        D.fire_event_active = lambda: False
        check("обычная руда и вне события доступна",
              await D.tree_collect_allowed(U, config.MINE_ORE_NAME) is True)
    finally:
        D.fire_event_active = real
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
