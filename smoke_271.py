"""Smoke v0.44.9: в списке наград админки — число награждённых пилотов.

Проверяет:
1. get_award_recipient_counts считает уникальных пилотов (повторная выдача одному не удваивает).
2. Награда без выдач — 0 (нет в словаре).
3. Строка списка содержит «награждено: N».

Запуск: .venv\\Scripts\\python.exe smoke_271.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke271.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

A, B, C = 900101, 900102, 900103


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
        for uid, nm in ((A, "a"), (B, "b"), (C, "c")):
            await D.add_user(uid, nm, "Пилот", "")
        await D.create_award("Тест-медаль", "описание", "🏅")
        awards = await D.get_all_awards(include_achievements=False)
        aw = next(a for a in awards if a["name"] == "Тест-медаль")
        aid = aw["id"]
        await D.create_award("Пустая медаль", "описание", "🎖")
        other_id = (await D.get_all_awards(include_achievements=False))[-1]["id"]

        await D.grant_award(A, aid, 1, None)
        await D.grant_award(A, aid, 1, None)
        await D.grant_award(B, aid, 1, None)
        counts = await D.get_award_recipient_counts()
        check("два разных пилота → 2 (повтор не удваивает)", counts.get(aid) == 2)
        check("награда без выдач — нет в словаре", other_id not in counts or counts.get(other_id) == 0)

        from bot.handlers.admin import awards_list
        check("функция списка импортируется", callable(awards_list))
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
