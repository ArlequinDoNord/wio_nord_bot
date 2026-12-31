"""Smoke v0.54.1: розыгрыш новогодней лотереи (призы, исключение победителей, однократность).

Проверяет:
1. Расписание: LOTTERY_DRAW_AT_MSK = 10.01.2027 12:00 МСК, призы 1500/1000/500.
2. run_lottery_draw: три разных победителя, призы по порядку, номера проданы этим пилотам,
   призы списаны из казны и зачислены победителям, уведомления отправлены, повторный запуск ничего не делает.
3. Победители записаны в lottery_winners; выигравший пилот не участвует в следующем розыгрыше.

Запуск: .venv\\Scripts\\python.exe smoke_370.py
"""
import asyncio
import os
import random
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke370.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

USERS = (370001, 370002, 370003, 370004)


class _Bot:
    def __init__(self):
        self.sent = []

    async def send_message(self, chat_id, text, **kw):
        self.sent.append((chat_id, text))


async def run():
    import config
    import database.db as db
    from bot.handlers import lottery as lot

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
        print("1. Расписание и призы")
        check("розыгрыш 10.01.2027 12:00 МСК", tuple(config.LOTTERY_DRAW_AT_MSK) == (2027, 1, 10, 12, 0))
        check("призы 1500/1000/500", tuple(config.LOTTERY_PRIZES) == (1500, 1000, 500))

        for i, uid in enumerate(USERS, 1):
            await db.add_user(uid, f"smoke370_{i}", "Smoke", "")
            await db.add_nordmarks(uid, 1000, "test", "smoke370")
        for uid in USERS[:3]:
            await db.lottery_buy(uid, 2)
        await db.lottery_buy(USERS[3], 1)
        conn = await db.get_db()
        cur = await conn.execute("SELECT number, user_id FROM lottery_tickets")
        sold = {int(r["number"]): int(r["user_id"]) for r in await cur.fetchall()}

        print("2. Боевой розыгрыш с выплатами")
        check("розыгрыш ещё не проводился", await db.lottery_draw_done() is False)
        before = {u: int((await db.get_user(u))["nordmarks"]) for u in USERS}
        bot = _Bot()
        await db.add_treasury(5000, "smoke370")
        treasury_before = await db.get_treasury_balance()
        winners = await lot.run_lottery_draw(bot)
        check("призы списаны из казны", await db.get_treasury_balance() == treasury_before - 3000)
        check("три выигрыша", len(winners) == 3, f"winners={winners}")
        check("призы по порядку", [p for _, _, p in winners] == [1500, 1000, 500], str(winners))
        check("номера проданы победителям", all(sold.get(n) == u for n, u, _ in winners), str(winners))
        uids = [u for _, u, _ in winners]
        check("победители разные", len(set(uids)) == 3)
        after = {u: int((await db.get_user(u))["nordmarks"]) for u in USERS}
        check("баланс победителей вырос на приз", all(after[u] == before[u] + p for _, u, p in winners))
        check("проигравший баланс не менялся", all(after[u] == before[u] for u in USERS if u not in uids))
        check("уведомления отправлены победителям", len(bot.sent) == 3, f"sent={len(bot.sent)}")
        check("розыгрыш отмечен проведённым", await db.lottery_draw_done() is True)
        again = await lot.run_lottery_draw(bot)
        check("повторный запуск ничего не делает", again == [] and len(bot.sent) == 3)

        print("3. Исключение победителей из следующего розыгрыша")
        second = await db.lottery_draw(prizes=(500, 500), rng=random.Random(5))
        second_uids = [u for _, u, _ in second]
        check("ни один победитель не выигрывает повторно",
              not set(second_uids) & set(uids), f"second={second}")
        left = [u for u in USERS if u not in uids]
        check("во втором розыгрыше только оставшийся пилот",
              second_uids == left[:1], f"second={second} left={left}")
    finally:
        await db.close_db()

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
