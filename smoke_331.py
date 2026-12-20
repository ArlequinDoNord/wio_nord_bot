"""Smoke v0.49.0: «Регалия Снеголепника» — переходящая награда лидера рейтинга снежных баталий.

Проверяет:
1. Без очков регалии нет; первое место с очками берёт регалию.
2. Обгон передаёт регалию; у держателя без очков она остаётся до обгона.
3. Ничья по очкам: выигрывает тот, кто раньше набрал это количество.
4. Понедельник 10:00 МСК: рейтинг обнуляется, держатель остаётся; повторный вызов в тот же день — нет.
5. Держатель: попадание снимает на 1 ОД больше; при попадании в держателя уклонение +3 п.п.
6. Держатель не получает «ледяную глыбу» на 12-м попадании за сутки; остальные получают.

Запуск: .venv\\Scripts\\python.exe smoke_331.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke331.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

A, B, C = 898001, 898002, 898003


async def run():
    import database.db as D
    from database.db import (init_db, close_db, add_user, get_db, get_user, set_user_state,
                             refresh_snow_regalia, snow_regalia_holder, snow_rating_weekly_reset,
                             snow_regalia_daily, throw_snowball, add_frost_hit, _add_snow_rating)

    await init_db()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    async def set_points(uid, pts, reached):
        conn = await get_db()
        await conn.execute(
            "INSERT INTO snow_rating (user_id, points, reached_at) VALUES (?, ?, ?) "
            "ON CONFLICT(user_id) DO UPDATE SET points = excluded.points, reached_at = excluded.reached_at",
            (uid, pts, reached))
        await conn.commit()

    try:
        for uid, name in ((A, "rega_a"), (B, "rega_b"), (C, "rega_c")):
            await add_user(uid, name, name, "")

        check("без очков регалии нет", await snow_regalia_holder() is None)
        check("без очков refresh ничего не меняет", (await refresh_snow_regalia())["changed"] is False)

        await set_points(A, 5, "2026-12-19T09:00:00")
        check("первое место берёт регалию", (await refresh_snow_regalia())["holder"] == A)

        await set_points(B, 6, "2026-12-19T10:00:00")
        r = await refresh_snow_regalia()
        check("обгон передаёт регалию", r["holder"] == B and r["prev"] == A)

        await set_points(C, 6, "2026-12-19T11:00:00")
        check("ничья: раньше набрал — держит", (await refresh_snow_regalia())["holder"] == B)

        await set_points(C, 7, "2026-12-19T12:00:00")
        check("обгон одним очком передаёт", (await refresh_snow_regalia())["holder"] == C)

        conn = await get_db()
        await conn.execute("DELETE FROM snow_rating WHERE user_id = ?", (C,))
        await conn.commit()
        check("держатель без очков сохраняет регалию", (await refresh_snow_regalia())["holder"] == B)

        original_day = D.today_report_day
        try:
            D.today_report_day = lambda: "2026-12-22"
            check("вторник — сброса нет", await snow_rating_weekly_reset() is False)
            D.today_report_day = lambda: "2026-12-21"
            check("понедельник — сброс", await snow_rating_weekly_reset() is True)
            cur = await (await get_db()).execute("SELECT COUNT(*) AS c FROM snow_rating")
            check("после сброса рейтинг пуст", int((await cur.fetchone())["c"]) == 0)
            check("повторный сброс в тот же день — нет", await snow_rating_weekly_reset() is False)
            check("после сброса держатель остаётся", await snow_regalia_holder() == B)
            result = await snow_regalia_daily()
            check("ежедневная проверка без очков ничего не меняет",
                  result["refreshed"]["changed"] is False and result["reset"] is False)
        finally:
            D.today_report_day = original_day

        conn = await get_db()
        for uid in (A, B, C):
            await conn.execute("UPDATE users SET ap = 100 WHERE user_id = ?", (uid,))
        await conn.commit()

        await conn.execute("INSERT INTO snowballs (user_id, power) VALUES (?, ?)", (B, 2))
        await conn.execute("INSERT INTO snowballs (user_id, power) VALUES (?, ?)", (A, 2))
        await conn.commit()
        hit_b = await throw_snowball(B, C, roll=0)
        check("держатель снимает на 1 ОД больше", hit_b["power"] == 3 and hit_b["ap_taken"] == 3)
        check("результат броска несёт итог проверки регалии", "regalia" in hit_b and "changed" in hit_b["regalia"])
        hit_a = await throw_snowball(A, C, roll=0)
        check("не держатель — прежняя сила", hit_a["power"] == 2 and hit_a["ap_taken"] == 2)

        await conn.execute("INSERT INTO snowballs (user_id, power) VALUES (?, ?)", (A, 2))
        await conn.execute("INSERT INTO snowballs (user_id, power) VALUES (?, ?)", (A, 2))
        await conn.commit()
        at_holder = await throw_snowball(A, B, roll=0)
        at_other = await throw_snowball(A, C, roll=0)
        check("в держателя уклонение +3 п.п.", at_other["chance"] - at_holder["chance"] == 3)

        holder = await snow_regalia_holder()
        other = C if holder != C else B
        glyb_holder = []
        for _ in range(12):
            glyb_holder += await add_frost_hit(holder)
        check("держатель не получает ледяную глыбу", "ледяная глыба" not in glyb_holder)
        glyb_other = []
        for _ in range(12):
            glyb_other += await add_frost_hit(other)
        check("остальные получают ледяную глыбу", "ледяная глыба" in glyb_other)
    finally:
        await close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
