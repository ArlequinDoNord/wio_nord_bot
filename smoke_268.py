"""Smoke v0.44.6: юзернейм и имя обновляются при смене в Telegram.

Проверяет:
1. Смена юзернейма, имени и фамилии попадает в users.
2. Тот же набор значений не меняет запись.
3. Пустой юзернейм сохраняется как пустая строка.

Запуск: .venv\\Scripts\\python.exe smoke_268.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke268.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

U = 898001


async def run():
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

    try:
        await D.add_user(U, "old_name", "Иван", "Петров")
        await D.sync_user_identity(U, "new_name", "Иван", "Петров")
        row = await D.get_user(U)
        check("юзернейм обновился", row["username"] == "new_name")

        await D.sync_user_identity(U, "new_name", "Иван", "Петров")
        row = await D.get_user(U)
        check("без изменений — значения те же", row["username"] == "new_name" and row["first_name"] == "Иван")

        await D.sync_user_identity(U, None, "Иван", "Сидоров")
        row = await D.get_user(U)
        check("пустой юзернейм и новая фамилия", row["username"] == "" and row["last_name"] == "Сидоров")
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
