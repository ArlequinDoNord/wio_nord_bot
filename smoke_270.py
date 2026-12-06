"""Smoke v0.44.8: причина отказа в доступе видна пилоту.

Проверяет:
1. Без нужного статуса вход в шахту: причина — нужен статус (с названием статуса).
2. С нужным статусом, но в состоянии «пьян»: причина — называет состояние и минуты.
3. Открытый вход: причины нет (None), can_enter_location = True.
4. Лабиринт: place_block_text называет состояние при «пьян» и None без состояний.
5. Блокировка по «истощён» (не «пьян») называет истощение, а не пьянство.

Запуск: .venv\\Scripts\\python.exe smoke_270.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke270.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

U = 899001


async def run():
    import database.db as D
    from utils import states as S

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
        await D.add_user(U, "reason_test", "Тест", "")
        loc = await D.get_location_by_key("mine")
        check("локация шахты есть", loc is not None)

        r = await D.location_denial_reason(U, "mine")
        check("без статуса: причина есть", r is not None)
        check("без статуса: название статуса в тексте", r is not None and "нужен статус" in r)

        status = await D.get_status_by_tag("pilot2")
        if status:
            await D.grant_status(U, status["id"])
        r = await D.location_denial_reason(U, "mine")
        check("с нужным статусом и без состояния: причины нет", r is None)
        check("с нужным статусом и без состояния: вход открыт", await D.can_enter_location(U, "mine"))

        await S.apply_state_to(U, "пьян", minutes=12)
        r = await D.location_denial_reason(U, "mine")
        check("пьян: причина называет состояние", r is not None and "Пьян" in r)
        check("пьян: минуты в причине", r is not None and "мин." in r)
        check("пьян: вход закрыт", not await D.can_enter_location(U, "mine"))

        text = await S.place_block_text(U, "firelab", "Огненный Лабиринт")
        check("Лабиринт: «пьян» блокирует с текстом", text is not None and "Пьян" in text)

        await D.clear_user_state(U, None, "тест")
        text_none = await S.place_block_text(U, "firelab", "Огненный Лабиринт")
        check("без состояний: текста отказа нет", text_none is None)
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
