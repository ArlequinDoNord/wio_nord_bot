"""Smoke v0.43.38: баф «Активный пилот» — скидка 1 ОД на активности, требующие ОД.

Проверяет:
1. Порог: за сутки 50 очков и больше — баф есть; 49 — нет (сумма та же, что в выплате).
2. Скидка в добыче (gather_ap_cost): 12 ОД → 11 с бафом, 12 без бафа.
3. Минимум 1 ОД: базовая 1 ОД с бафом остаётся 1.
4. Лепка снежка: 3 ОД → 2 с бафом; при полном комплекте снеговиков 2 → 1; минимум 1.
5. Баф не копится между сутками: без отчётов за сутки скидки нет.

Сумма отчётов подменяется в модуле базы (report_day_credited_total), чтобы не строить отчёты в тесте.

Запуск: .venv\\Scripts\\python.exe smoke_257.py
"""
import asyncio
import os
import sys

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

    original = D.report_day_credited_total
    state = {"total": 0}

    async def fake_total(user_id, exclude_id=None, day=None):
        return state["total"]

    D.report_day_credited_total = fake_total
    try:
        await D.add_user(U, "active_u", "Активный", "")
        await D.update_user(U, ap=50)

        # 1. Порог
        state["total"] = ACTIVE_PILOT_MIN_TROOPS
        check("порог 50 — баф есть", await D.is_active_pilot(U))
        state["total"] = ACTIVE_PILOT_MIN_TROOPS - 1
        check("49 — бафа нет", not await D.is_active_pilot(U))

        # 2. Скидка в добыче
        state["total"] = ACTIVE_PILOT_MIN_TROOPS
        check("добыча 12 с бафом = 11", await D.gather_ap_cost(U, "mining", 12) == 11)
        state["total"] = 0
        check("добыча 12 без бафа = 12", await D.gather_ap_cost(U, "mining", 12) == 12)

        # 3. Минимум 1 ОД
        state["total"] = ACTIVE_PILOT_MIN_TROOPS
        check("база 1 с бафом остаётся 1", await D.gather_ap_cost(U, "mining", 1) == 1)

        # 4. Лепка снежка
        state["total"] = ACTIVE_PILOT_MIN_TROOPS
        check("лепка с бафом 2 ОД", await D.snow_lepka_cost_for(U) == 2)
        ok, _p = await D.make_snowball(U)
        check("лепка списывает 2 ОД с бафом", ok and (await D.get_user(U))["ap"] == 48)
        state["total"] = 0
        check("лепка без бафа 3 ОД", await D.snow_lepka_cost_for(U) == 3)

        conn = await D.get_db()
        await conn.execute("INSERT OR REPLACE INTO snow_defense (user_id, snowmen, fort, fort_absorb) "
                           "VALUES (?, 2, 0, 0)", (U,))
        await conn.commit()
        state["total"] = ACTIVE_PILOT_MIN_TROOPS
        check("полный комплект + баф = 1 ОД", await D.snow_lepka_cost_for(U) == 1)
        state["total"] = 0
        check("полный комплект без бафа = 2 ОД", await D.snow_lepka_cost_for(U) == 2)

        # 5. Баф не копится
        await conn.execute("INSERT OR REPLACE INTO snow_defense (user_id, snowmen, fort, fort_absorb) "
                           "VALUES (?, 0, 0, 0)", (U,))
        await conn.commit()
        check("без отчётов за сутки скидки нет", not await D.is_active_pilot(U))
    finally:
        D.report_day_credited_total = original
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
