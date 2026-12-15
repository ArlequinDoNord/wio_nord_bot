# -*- coding: utf-8 -*-
"""Smoke 308 — выкуп улова казной: выплата до списания улова, откат при сбое.

1. Перед списанием улова казна уже заплатила (баланс казны снижен).
2. Если улов не удалось списать, НМ пилота и баланс казны возвращаются к исходным.

Прогон: .\\.venv\\Scripts\\python.exe smoke_308.py
"""
import asyncio
import os
import sys
from types import SimpleNamespace

_TEST_DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_test_smoke308.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

passed = failed = 0


def check(name, cond):
    global passed, failed
    if cond:
        passed += 1
        print(f"  OK  {name}")
    else:
        failed += 1
        print(f"  FAIL: {name}")


class FakeMessage:
    def __init__(self, user_id):
        self.from_user = SimpleNamespace(id=user_id, username=None, full_name="x")
        self.chat = SimpleNamespace(id=user_id)
        self.message_id = 1
        self.sent = []

    async def answer(self, *a, **kw):
        self.sent.append((a, kw))
        return self


class FakeCallback:
    def __init__(self, user_id, data):
        self.from_user = SimpleNamespace(id=user_id, username=None, full_name="x")
        self.message = FakeMessage(user_id)
        self.data = data

    async def answer(self, *a, **kw):
        return True


async def run():
    from database.db import (
        init_db, close_db, get_db, add_user, add_item, get_user, get_treasury_balance,
    )
    from utils.helpers import fish_sell_price
    import bot.handlers.inventory as inv

    await init_db()
    try:
        conn = await get_db()
        U = 1801
        await add_user(U, "fish308", "Рыбак", "")
        fish = await add_item("Тест-рыба 308", "рыба для теста", 40, 10, 1, "resource", -1, U)
        sell = fish_sell_price(10)

        await conn.execute("UPDATE treasury SET balance = 1000 WHERE id = 1")
        await conn.commit()
        nm0 = int((await get_user(U))["nordmarks"] or 0)
        t0 = await get_treasury_balance()

        seen = {}

        async def failing_catch(user_id, item_id, weight):
            seen["treasury_during"] = await get_treasury_balance()
            seen["nm_during"] = int((await get_user(user_id))["nordmarks"] or 0)
            return False

        orig = inv.sell_one_fish_catch
        inv.sell_one_fish_catch = failing_catch
        try:
            cb = FakeCallback(U, f"fish_sell:{fish}:100")
            await inv.fish_sell(cb)
        finally:
            inv.sell_one_fish_catch = orig

        print("\n1. Выплата до списания улова")
        check("до списания казна уже заплатила", seen.get("treasury_during") == t0 - sell)
        check("до списания НМ пилота уже выросли", seen.get("nm_during") == nm0 + sell)

        print("\n2. Откат при сбое списания")
        nm1 = int((await get_user(U))["nordmarks"] or 0)
        t1 = await get_treasury_balance()
        check("НМ пилота возвращены к исходным", nm1 == nm0)
        check("баланс казны возвращён к исходному", t1 == t0)
        check("пилот увидел «улова уже нет»",
              any("уже нет" in str(a[0]) for a, _ in cb.message.sent))
    finally:
        await close_db()


if __name__ == "__main__":
    asyncio.run(run())
    print(f"\nИТОГ: {passed} passed, {failed} failed")
    sys.exit(1 if failed else 0)
