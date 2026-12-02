"""Smoke v0.43.39: баф «Активный пилот» — выдаётся на следующие игровые сутки.

Проверяет:
1. Условие выполнено в сутках D (50 очков) → баф выдаётся на сутки D+1, а не на сутки D.
2. Условие 49 очков → бафа нет.
3. Баф действует только на выданные сутки: вчерашний баф сегодня не работает.
4. Баф на сутки D+1 действует: лепка снежка, рубка и добыча дешевле на 1 ОД.
5. Минимум 1 ОД сохраняется.

Сумма отчётов подменяется в модуле базы (report_day_credited_total).

Запуск: .venv\\Scripts\\python.exe smoke_257.py
"""
import asyncio
import os
import sys
from datetime import datetime, timedelta

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke257.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

U = 890001


async def run():
    import database.db as D
    from config import ACTIVE_PILOT_MIN_TROOPS

    await D.init_db()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    today = D.today_report_day()
    yesterday = (datetime.strptime(today, "%Y-%m-%d") - timedelta(days=1)).strftime("%Y-%m-%d")
    totals = {}

    async def fake_total(user_id, exclude_id=None, day=None):
        return totals.get(day or today, 0)

    original = D.report_day_credited_total
    D.report_day_credited_total = fake_total
    try:
        await D.add_user(U, "active_u", "Активный", "")
        await D.update_user(U, ap=50)
        conn = await D.get_db()

        # 1. Условие вчера → баф сегодня
        totals[yesterday] = ACTIVE_PILOT_MIN_TROOPS
        check("условие 50 вчера выдаёт баф", await D.grant_active_buff(U, yesterday))
        check("баф выдан на сегодня (следующие сутки)", await D.is_active_pilot(U))

        # 2. Условие 49 очков → бафа нет
        await conn.execute("UPDATE users SET active_buff_day = NULL WHERE user_id = ?", (U,))
        await conn.commit()
        totals[yesterday] = ACTIVE_PILOT_MIN_TROOPS - 1
        check("49 очков — бафа нет", not await D.grant_active_buff(U, yesterday))
        check("без выдачи бафа нет", not await D.is_active_pilot(U))

        # 3. Баф, выданный на вчера, сегодня не работает
        await conn.execute("UPDATE users SET active_buff_day = ? WHERE user_id = ?", (yesterday, U))
        await conn.commit()
        check("вчерашний баф сегодня не работает", not await D.is_active_pilot(U))

        # 4. Действие: баф на сегодня (выдан вчерашним условием)
        await conn.execute("UPDATE users SET active_buff_day = ? WHERE user_id = ?", (today, U))
        await conn.commit()
        check("добыча 12 с бафом = 11", await D.gather_ap_cost(U, "mining", 12) == 11)
        check("лепка с бафом = 2 ОД", await D.snow_lepka_cost_for(U) == 2)

        # 5. Минимум 1 ОД
        check("база 1 с бафом остаётся 1", await D.gather_ap_cost(U, "mining", 1) == 1)

        # 6. Условие сегодня → подсказка на завтра
        totals[today] = ACTIVE_PILOT_MIN_TROOPS
        check("условие сегодня — баф завтра", await D.buff_pending_tomorrow(U))
        totals[today] = 0
        check("без очков сегодня — подсказки на завтра нет", not await D.buff_pending_tomorrow(U))
    finally:
        D.report_day_credited_total = original
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
