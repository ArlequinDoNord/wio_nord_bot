"""Smoke v0.43.37: запрет позывного «Админ-панель».

Проверяет:
1. Запрещённый позывной ловится в любом написании: с регистром, пробелами, дефисом и смайликом.
2. Обычные позывные (в том числе со словом «админ» в другой форме) не запрещены.
3. Список запрещённых содержит только «админпанель» (ограничение точечное, не на все «админ»).

Запуск: .venv\\Scripts\\python.exe smoke_256.py
"""
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

sys.path.insert(0, os.path.dirname(__file__))


def run():
    from bot.handlers.profile import callsign_forbidden, FORBIDDEN_CALLSIGNS

    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    for name in ("👑 Админ-панель", "Админ-панель", "админ панель", "АДМИН ПАНЕЛЬ",
                 "Админпанель", "админ-панель 👑"):
        check(f"запрещён: «{name}»", callsign_forbidden(name))

    for name in ("Стрелок", "Админ", "Ас", "администратор", "Панель приборов", "Simargl1"):
        check(f"разрешён: «{name}»", not callsign_forbidden(name))

    check("список запрещённых — только «админпанель»", FORBIDDEN_CALLSIGNS == ("админпанель",))

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    sys.exit(0 if run() else 1)
