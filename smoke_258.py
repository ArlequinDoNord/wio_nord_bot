"""Smoke v0.43.38: баф «Активный пилот» на грибы, ягоды, озеро, водохранилище и дуэли.

Проверяет:
1. ap_cost_active: с бафом −1 ОД, без бафа базовая цена, минимум 1 ОД.
2. Лес: цена поиска зоны (4 ОД) → 3 ОД с бафом.
3. Озеро: lake_cast_cost (3 ОД) → 2 ОД с бафом, без бафа 3.
4. Водохранилище: кнопка заброса показывает цену пилота (reservoir_keyboard с cast_cost).
5. Дуэль: скидка только у пилота с бафом — у соперника без бафа полная цена.

Сумма отчётов подменяется в модуле базы (report_day_credited_total).

Запуск: .venv\\Scripts\\python.exe smoke_258.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke258.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

ACTIVE = 891001
PLAIN = 891002


async def run():
    import database.db as D
    from config import ACTIVE_PILOT_MIN_TROOPS, FISH_AP_COST, RESERVOIR_AP_COST, DUEL_AP_COST
    from bot.handlers.fishing import lake_cast_cost
    from bot.handlers.dungeon import reservoir_keyboard

    await D.init_db()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    totals = {ACTIVE: ACTIVE_PILOT_MIN_TROOPS, PLAIN: 0}

    async def fake_total(user_id, exclude_id=None, day=None):
        return totals.get(user_id, 0)

    original = D.report_day_credited_total
    D.report_day_credited_total = fake_total
    try:
        await D.add_user(ACTIVE, "bf_active", "Активный", "")
        await D.add_user(PLAIN, "bf_plain", "Обычный", "")
        conn = await D.get_db()
        await conn.execute("UPDATE users SET active_buff_day = ? WHERE user_id = ?",
                           (D.today_report_day(), ACTIVE))
        await conn.commit()

        # 1. Общая функция
        check("с бафом база 4 → 3", await D.ap_cost_active(ACTIVE, 4) == 3)
        check("без бафа база 4 → 4", await D.ap_cost_active(PLAIN, 4) == 4)
        check("минимум 1 ОД: база 1 с бафом = 1", await D.ap_cost_active(ACTIVE, 1) == 1)
        check("база 0 не меняется", await D.ap_cost_active(ACTIVE, 0) == 0)

        # 2. Лес: цена зоны 4 → 3 с бафом
        check("лес 4 с бафом = 3", await D.ap_cost_active(ACTIVE, 4) == 3)

        # 3. Озеро
        check("озеро с бафом = 2", await lake_cast_cost(ACTIVE) == FISH_AP_COST - 1)
        check("озеро без бафа = 3", await lake_cast_cost(PLAIN) == FISH_AP_COST)

        # 4. Водохранилище: кнопка показывает цену пилота
        kb_active = reservoir_keyboard(0, await D.ap_cost_active(ACTIVE, RESERVOIR_AP_COST))
        kb_plain = reservoir_keyboard(0, await D.ap_cost_active(PLAIN, RESERVOIR_AP_COST))
        cast_active = kb_active.inline_keyboard[0][0].text
        cast_plain = kb_plain.inline_keyboard[0][0].text
        check("кнопка заброса с бафом показывает меньшую цену",
              str(RESERVOIR_AP_COST - 1) in cast_active and cast_active != cast_plain)

        # 5. Дуэль: каждый платит свою цену
        check("дуэль: баф у своего пилота — 14 ОД", await D.ap_cost_active(ACTIVE, DUEL_AP_COST) == DUEL_AP_COST - 1)
        check("дуэль: соперник без бафа платит 15 ОД", await D.ap_cost_active(PLAIN, DUEL_AP_COST) == DUEL_AP_COST)
        from bot.handlers.duel import _invite_text
        challenger = {"username": None, "first_name": "Вызов", "callsign": None}
        check("приглашение показывает цену получателя (14 с бафом)",
              "14" in _invite_text({}, challenger, DUEL_AP_COST - 1))
        check("приглашение без бафа — 15", "15" in _invite_text({}, challenger, DUEL_AP_COST))

        # Туристы: лепка снежка на 1 ОД дороже (3 → 4)
        await D.ensure_base_status(PLAIN)
        check("турист платит за лепку 4 ОД", await D.snow_lepka_cost_for(PLAIN) == 4)
    finally:
        D.report_day_credited_total = original
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
