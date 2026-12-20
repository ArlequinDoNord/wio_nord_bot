"""Smoke v0.49.2: земельный налог клан-холла.

Проверяет:
1. Ставки по типу здания (house 150, manor 350, castle 1000); стройка и клан без здания — 0.
2. Оплата за месяц: только глава, списание с личных НМ, поступление в казну, повтор — «уже оплачено».
3. Суточный прогон: нехватка НМ даёт +1 месяц долга; в том же месяце повторно не начисляется.
4. Блокировка расширений: по одному слоту на каждый неоплаченный месяц (по порядку слотов).
5. Замок: при долге от 3 месяцев вход закрыт (только для castle).
6. Погашение долга: списание долга с главы, долг обнуляется; без денег — отказ.
7. Освобождение клана (CLAN_LAND_TAX_EXEMPT_IDS): ставка 0, оплата отказ, прогон не трогает.
8. Тексты клановых налогов заведены в ru и en.

Запуск: .venv\\Scripts\\python.exe smoke_333.py
"""
import asyncio
import os
import sys
from datetime import datetime

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke333.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    import config
    from database.db import (
        init_db, close_db, add_user, get_db, get_user, create_clan,
        get_treasury_balance, clan_land_tax_rate, get_clan_building,
        pay_clan_land_tax, pay_clan_land_debt, run_clan_land_tax,
        get_clan_blocked_expansion_slots, get_clan_castle_lock,
    )
    from utils.helpers import MOSCOW_TZ
    from utils.localization import STRINGS

    await init_db()
    month = datetime.now(MOSCOW_TZ).strftime("%Y-%m")

    leader = 999833
    poor = 999834
    await add_user(leader, "taxlead", "Глава", "")
    await add_user(poor, "taxpoor", "Бедный", "")

    passed = 0
    failed = 0

    def check(name, cond, extra=""):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name} {extra}")

    async def set_building(clan_id, btype, status="built", unpaid=0, last_check=None):
        conn = await get_db()
        await conn.execute(
            "INSERT OR REPLACE INTO clan_buildings (clan_id, building_type, status, "
            "land_tax_unpaid, land_tax_last_check) VALUES (?, ?, ?, ?, ?)",
            (clan_id, btype, status, unpaid, last_check))
        await conn.commit()

    async def set_leader(clan_id, uid):
        conn = await get_db()
        await conn.execute("UPDATE clans SET leader_id = ? WHERE id = ?", (uid, clan_id))
        await conn.commit()

    async def set_nords(uid, amount):
        conn = await get_db()
        await conn.execute("UPDATE users SET nordmarks = ? WHERE user_id = ?", (amount, uid))
        await conn.commit()

    async def add_expansion(clan_id, slot, etype):
        conn = await get_db()
        await conn.execute(
            "INSERT INTO clan_expansions (clan_id, slot_index, expansion_type, expansion_level) "
            "VALUES (?, ?, ?, 1)", (clan_id, slot, etype))
        await conn.commit()

    clan = await create_clan("clan", "Тест-налог", "", leader)
    await set_leader(clan, leader)

    # ── 1. Ставки ──
    await set_building(clan, "house", "built")
    b = await get_clan_building(clan)
    check("ставка house = 150", clan_land_tax_rate(b, clan) == 150)
    await set_building(clan, "manor", "upgrading")
    b = await get_clan_building(clan)
    check("ставка manor = 350 (во время улучшения)", clan_land_tax_rate(b, clan) == 350)
    await set_building(clan, "castle", "built")
    b = await get_clan_building(clan)
    check("ставка castle = 1000", clan_land_tax_rate(b, clan) == 1000)
    await set_building(clan, "castle", "funding")
    b = await get_clan_building(clan)
    check("стройка — ставка 0", clan_land_tax_rate(b, clan) == 0)
    check("без здания — ставка 0", clan_land_tax_rate(None, clan) == 0)

    # ── 2. Оплата за месяц ──
    await set_building(clan, "house", "built", unpaid=0, last_check=None)
    await set_nords(poor, 1000)
    await set_nords(leader, 1000)
    treasury_before = await get_treasury_balance()
    ok, code, _ = await pay_clan_land_tax(clan, poor)
    check("не глава не платит", not ok and code == "not_leader", code)
    ok, code, amount = await pay_clan_land_tax(clan, leader)
    check("глава оплачивает месяц", ok and code == "ok" and amount == 150, f"{ok} {code} {amount}")
    check("деньги с личных НМ главы", (await get_user(leader))['nordmarks'] == 850)
    check("деньги поступили в казну", await get_treasury_balance() == treasury_before + 150)
    ok, code, _ = await pay_clan_land_tax(clan, leader)
    check("повтор — уже оплачено", not ok and code == "paid", code)

    # ── 3. Суточный прогон ──
    await set_building(clan, "house", "built", unpaid=0, last_check=None)
    await set_nords(leader, 0)
    missed = await run_clan_land_tax()
    row = [m for m in missed if m[0] == clan]
    check("без денег прогон даёт долг 1 мес.", row and row[0][2] == 1, str(missed))
    b = await get_clan_building(clan)
    check("в БД unpaid = 1, last_check = текущий месяц",
          b['land_tax_unpaid'] == 1 and b['land_tax_last_check'] == month)
    again = [m for m in await run_clan_land_tax() if m[0] == clan]
    check("в том же месяце повторно не начисляется", again == [], str(again))
    b = await get_clan_building(clan)
    check("долг не растёт повторно", b['land_tax_unpaid'] == 1)

    # ── 4. Блокировка расширений ──
    await add_expansion(clan, 1, "kitchen")
    await add_expansion(clan, 2, "workbench")
    check("1 неоплаченный месяц блокирует слот 1",
          await get_clan_blocked_expansion_slots(clan) == {1})
    await set_building(clan, "house", "built", unpaid=2, last_check=month)
    check("2 месяца блокируют слоты 1 и 2",
          await get_clan_blocked_expansion_slots(clan) == {1, 2})
    await set_building(clan, "house", "built", unpaid=0, last_check=month)
    check("без долга блокировок нет", await get_clan_blocked_expansion_slots(clan) == set())

    # ── 5. Замок ──
    await set_building(clan, "castle", "built", unpaid=2, last_check=month)
    check("castle с 2 месяцами — вход открыт", not await get_clan_castle_lock(clan))
    await set_building(clan, "castle", "built", unpaid=3, last_check=month)
    check("castle с 3 месяцами — вход закрыт", await get_clan_castle_lock(clan))
    await set_building(clan, "house", "built", unpaid=3, last_check=month)
    check("house с 3 месяцами — замка нет, вход не закрыт", not await get_clan_castle_lock(clan))

    # ── 6. Погашение долга ──
    await set_building(clan, "castle", "built", unpaid=3, last_check=month)
    await set_nords(leader, 5000)
    treasury_before = await get_treasury_balance()
    ok, code, amount = await pay_clan_land_debt(clan, leader)
    check("долг castle 3 мес. = 3000", ok and amount == 3000, f"{ok} {code} {amount}")
    check("долг обнулён", (await get_clan_building(clan))['land_tax_unpaid'] == 0)
    check("замок снова открыт", not await get_clan_castle_lock(clan))
    check("деньги долга в казне", await get_treasury_balance() == treasury_before + 3000)
    await set_building(clan, "castle", "built", unpaid=3, last_check=month)
    await set_nords(leader, 100)
    ok, code, amount = await pay_clan_land_debt(clan, leader)
    check("без денег долг не гасится", not ok and code == "no_money" and amount == 3000, code)
    ok, code, _ = await pay_clan_land_debt(clan, poor)
    check("долг гасит только глава", not ok and code == "not_leader", code)

    # ── 7. Освобождение ──
    saved = config.CLAN_LAND_TAX_EXEMPT_IDS
    config.CLAN_LAND_TAX_EXEMPT_IDS = (clan,)
    try:
        await set_building(clan, "castle", "built", unpaid=0, last_check=None)
        b = await get_clan_building(clan)
        check("освобождённый клан — ставка 0", clan_land_tax_rate(b, clan) == 0)
        ok, code, _ = await pay_clan_land_tax(clan, leader)
        check("освобождённый клан не платит", not ok and code == "exempt", code)
        check("прогон не начисляет освобождённому", not [m for m in await run_clan_land_tax() if m[0] == clan])
    finally:
        config.CLAN_LAND_TAX_EXEMPT_IDS = saved

    # ── 8. Тексты ──
    keys = [k for k in STRINGS if k.startswith("clan.tax.")]
    check("тексты налога заведены", len(keys) >= 20, str(len(keys)))
    bad = [k for k in keys if not (STRINGS[k].get("ru") and STRINGS[k].get("en"))]
    check("у всех текстов есть ru и en", not bad, str(bad))

    await close_db()
    print(f"\nSmoke 333: {passed} passed, {failed} failed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    try:
        asyncio.run(run())
    except SystemExit:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        from database.db import close_db
        asyncio.run(close_db())
        print(f"SMOKE ERROR: {e!r}")
        sys.exit(1)
