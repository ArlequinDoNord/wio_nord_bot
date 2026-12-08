"""Smoke v0.46.0: ОД за статус карьеры — +10 к максимуму и к дневному порогу восстановления за ступень.

Проверяет:
1. Новый пилот (Рекрут) — максимум 150, бонус 0.
2. Ступени: Пилот 2 класса +10, Пилот 1 класса +20, Ветеран +30, Мастер-пилот +40, Ас +50 (макс. 200).
3. Бонус берётся по высшей ступени; отзыв высшей возвращает предыдущую.
4. Турист, Хранитель и Легионер — бонус не дают.
5. Дневной порог восстановления расходников растёт на тот же бонус (Ас: 200 вместо 150).
6. sync_career_ap_max пересчитывает всех пилотов разом.

Запуск: .venv\\Scripts\\python.exe smoke_286.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke286.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

U = 901401


async def run():
    import config
    import database.db as D

    await D.init_db()
    await D.ensure_base_statuses()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    async def status_id(tag):
        return (await D.get_status_by_tag(tag))["id"]

    async def ap_max():
        conn = await D.get_db()
        row = await (await conn.execute("SELECT ap_max FROM users WHERE user_id = ?", (U,))).fetchone()
        return int(row["ap_max"])

    try:
        await D.add_user(U, "ap286", "Пилот", "")
        check("рекрут: максимум 150", await ap_max() == config.AP_MAX == 150)
        check("рекрут: бонус 0", await D.career_ap_bonus(U) == 0)

        steps = [("pilot2", 160), ("pilot1", 170), ("veteran", 180), ("master_pilot", 190), ("ace", 200)]
        for tag, expected in steps:
            await D.grant_status(U, await status_id(tag))
            check(f"ступень {tag}: максимум {expected}", await ap_max() == expected)

        await D.revoke_status(U, await status_id("ace"))
        check("отзыв Аса: возвращается Мастер-пилот (190)", await ap_max() == 190)

        await D.grant_status(U, await status_id("keeper"))
        check("хранитель не даёт бонуса", await ap_max() == 190)

        await D.grant_status(U, await status_id("legioner"))
        check("легионер не даёт бонуса", await ap_max() == 190)

        await D.add_user(U + 1, "ap286b", "Турист", "")
        await D.grant_status(U + 1, await status_id("tourist"))
        check("турист: бонус 0", await D.career_ap_bonus(U + 1) == 0)

        await D.revoke_status(U, await status_id("master_pilot"))
        await D.revoke_status(U, await status_id("veteran"))
        await D.revoke_status(U, await status_id("pilot1"))
        await D.revoke_status(U, await status_id("pilot2"))
        check("без ступеней: 150", await ap_max() == 150)
        await D.grant_status(U, await status_id("ace"))
        check("снова Ас: 200", await ap_max() == 200)

        # Дневной порог восстановления расходников растёт вместе с бонусом.
        energy = await D.get_item_by_name("Тестовый энергетик")
        if not energy:
            item_id = await D.add_item(name="Тестовый энергетик", description="тест", price=50, sell_price=25,
                                       rarity=1, category="consumable", stock=-1, added_by=0, ap_cost=50)
            await D.update_item(item_id, is_available=1)
            energy = await D.get_item(item_id)
        await D.add_inventory_item(U, energy["id"], 5)
        conn = await D.get_db()
        await conn.execute("UPDATE users SET ap = 10, ap_restored_today = 160, ap_restored_day = ? WHERE user_id = ?",
                           (D.today_report_day(), U))
        await conn.commit()
        ok, msg = await D.process_item_use(U, energy["id"])
        check("Ас: 160 восстановлено сегодня — ещё можно (порог 200)", ok is True)

        await D.revoke_status(U, await status_id("ace"))
        await D.grant_status(U, await status_id("pilot2"))
        await conn.execute("UPDATE users SET ap = 10, ap_restored_today = 160, ap_restored_day = ? WHERE user_id = ?",
                           (D.today_report_day(), U))
        await conn.commit()
        ok2, msg2 = await D.process_item_use(U, energy["id"])
        check("Пилот 2 класса: порог 160 — уже исчерпан", ok2 is False)

        await conn.execute("UPDATE users SET ap_max = 1 WHERE user_id = ?", (U,))
        await conn.commit()
        synced = await D.sync_career_ap_max()
        check("sync: пересчитывает всех пилотов", synced >= 2 and await ap_max() == 160)
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
