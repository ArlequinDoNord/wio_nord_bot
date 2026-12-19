"""Smoke v0.43.35: снежки (зима) — ядро механики.

Проверяет:
1. Сезон: до 1 декабря 10:00 МСК механика закрыта, после — открыта.
2. Лепка за SNOW_LEPKA_AP ОД; без ОД — отказ (no_ap); сила снежка = 1 ОД на старте.
3. Цели: только пилоты, заходившие за последние SNOW_TARGET_DAYS суток, без себя.
4. Попадание (roll ниже шанса): цель теряет ОД по силе снежка, прогресс достижения +1.
5. Промах (roll выше шанса): ОД цели не меняются, снежок всё равно потрачен.
6. Пустой запас снежков — None.
7. Уровни достижения «Снежки» (10/25/50/100) дают силу 1..4 и точность; шанс учитывает уворот цели.
8. Тексты снежков есть в ru и en.

Запуск: .venv\\Scripts\\python.exe smoke_251.py
"""
import asyncio
import os
import sys
import time
from datetime import datetime

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke251.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

A = 887001
B = 887002
OLD = 887003


async def run():
    from database.db import (init_db, close_db, add_user, update_user, get_user, get_db,
                             snow_season_started, make_snowball, snowball_count, snow_targets,
                             throw_snowball, snow_level, snow_ap_drop, snow_accuracy,
                             bump_achievement, get_player_dodge)
    from utils.helpers import MOSCOW_TZ
    from utils.localization import STRINGS
    from config import SNOW_LEPKA_AP, SNOW_BASE_HIT, SNOW_HIT_MIN, SNOW_HIT_MAX

    await init_db()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        # 1. Сезон
        check("до сезона закрыто",
              not snow_season_started(datetime(2026, 12, 1, 9, 59, tzinfo=MOSCOW_TZ)))
        check("с 1 декабря 10:00 открыто",
              snow_season_started(datetime(2026, 12, 1, 10, 0, tzinfo=MOSCOW_TZ)))

        await add_user(A, "snow_a", "Метатель", "")
        await add_user(B, "snow_b", "Цель", "")
        await add_user(OLD, "snow_old", "Старый", "")
        now = time.time()
        conn = await get_db()
        await conn.execute("UPDATE users SET last_active = ? WHERE user_id = ?", (now, A))
        await conn.execute("UPDATE users SET last_active = ? WHERE user_id = ?", (now, B))
        await conn.execute("UPDATE users SET last_active = ? WHERE user_id = ?",
                           (now - 40 * 86400, OLD))
        await conn.commit()
        await update_user(A, ap=20)
        await update_user(B, ap=10)

        # 2. Лепка
        ok, power = await make_snowball(A)
        check("лепка за ОД проходит", ok and power == 1)
        check("ОД списаны за лепку", (await get_user(A))['ap'] == 20 - SNOW_LEPKA_AP)
        check("снежок в запасе", await snowball_count(A) == 1)
        await update_user(B, ap=0)
        ok_b, reason_b = await make_snowball(B)
        check("без ОД лепка отказана", not ok_b and reason_b == "no_ap")
        await update_user(B, ap=10)

        # 3. Цели
        targets = [t['user_id'] for t in await snow_targets(A)]
        check("цель — недавний пилот", B in targets)
        check("цель — не себя", A not in targets)
        check("старый пилот вне цели", OLD not in targets)

        # 4. Попадание: roll 0 всегда ниже шанса
        await update_user(B, ap=50)
        b_before = (await get_user(B))['ap']
        res = await throw_snowball(A, B, roll=0)
        check("попадание зафиксировано", res is not None and res["hit"])
        check("цель теряет ОД по силе снежка",
              (await get_user(B))['ap'] == max(0, b_before - res["power"]))
        check("прогресс достижения +1", await snow_level(A) == 0)

        # 5. Промах: roll 99.9 выше любого шанса
        await make_snowball(A)
        b_mid = (await get_user(B))['ap']
        res_miss = await throw_snowball(A, B, roll=99.9)
        check("промах зафиксирован", res_miss is not None and not res_miss["hit"])
        check("при промахе ОД цели не меняются", (await get_user(B))['ap'] == b_mid)
        check("при промахе снежок потрачен", await snowball_count(A) == 0)

        # 6. Пустой запас
        check("без снежков — None", await throw_snowball(A, B, roll=0) is None)

        # 7. Уровни и уворот
        check("уровень 0 — сила 1", snow_ap_drop(0) == 1)
        check("уровень 3 — сила 3", snow_ap_drop(3) == 3)
        check("уровень 9 — сила не выше 4", snow_ap_drop(9) == 4)
        await bump_achievement(A, "snowball", 9)
        check("10 попаданий — уровень 1", await snow_level(A) == 1)
        await bump_achievement(A, "snowball", 40)
        check("50 попаданий — уровень 3", await snow_level(A) == 3)
        check("точность растёт с уровнем", snow_accuracy(3) > snow_accuracy(1))
        await make_snowball(A)
        dodge = await get_player_dodge(B)
        expect = max(SNOW_HIT_MIN, min(SNOW_HIT_MAX, SNOW_BASE_HIT + snow_accuracy(3) - dodge))
        res_lvl = await throw_snowball(A, B, roll=0)
        check("шанс учитывает уровень и уворот цели", res_lvl["chance"] == expect)

        # 8. Тексты
        keys = ("snow.city_btn", "snow.menu", "snow.chat_hit", "snow.hit_self",
                "snow.miss_self", "snow.level_up", "snow.no_ap", "snow.not_season")
        for key in keys:
            entry = STRINGS.get(key, {})
            check(f"текст {key} есть в ru и en", bool(entry.get("ru")) and bool(entry.get("en")))
    finally:
        await close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
