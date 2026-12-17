# -*- coding: utf-8 -*-
"""Smoke 316 — журналы: сбои записи, хранение activity_log 60 дней, клановые вклады,
продажи (sale_log), листинг на рынке (market_list), журнал боёв (combat_log).

(a) log_activity при сбое записи пишет ошибку в лог и не пробрасывает исключение.
(b) prune_activity_log(ACTIVITY_LOG_RETENTION_DAYS=60): запись старше 60 суток удаляется,
    запись 59 суток остаётся.
(c) log_clan_donate пишет строку transactions: tx_type='clan_donate', amount=0, to_user пусто.
(d) log_sale пишет продажу скупщика (total, tax) и рыбного скупщика (source='fish_scalper').
(e) place_item_lot пишет activity 'market_list' (имя, количество, цена, id лота).
(f) log_combat_fight пишет строку; при отсутствии таблицы не бросает исключение.

Прогон: .\\.venv\\Scripts\\python.exe smoke_316.py
"""
import asyncio
import logging
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke316.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


class _ErrorCollector(logging.Handler):
    def __init__(self):
        super().__init__(level=logging.ERROR)
        self.records = []

    def emit(self, record):
        self.records.append(record)


async def run():
    from config import ACTIVITY_LOG_RETENTION_DAYS
    from database.db import (init_db, close_db, get_db, add_user, add_item,
                             add_inventory_item, log_activity, prune_activity_log,
                             log_clan_donate, log_sale, place_item_lot, log_combat_fight)

    await init_db()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"  OK  {name}")
        else:
            failed += 1
            print(f"  FAIL: {name}")

    async def scalar(sql, params=()):
        conn = await get_db()
        cur = await conn.execute(sql, params)
        row = await cur.fetchone()
        return list(dict(row).values())[0] if row else None

    async def rename(src, dst):
        conn = await get_db()
        await conn.execute(f"ALTER TABLE {src} RENAME TO {dst}")
        await conn.commit()

    U = 9993160
    await add_user(U, "u9993160", "u9993160", "Тестов")
    ware = await add_item(name="__smoke316_ware__", description="", price=5, sell_price=50,
                          rarity=1, category="resource", stock=-1, added_by=0)
    fish = await add_item(name="__smoke316_fish__", description="", price=5, sell_price=80,
                          rarity=1, category="fishing", stock=-1, added_by=0)
    collector = _ErrorCollector()
    dblog = logging.getLogger("database.db")
    dblog.addHandler(collector)

    try:
        print("(a) log_activity: сбой записи логируется, исключение не поднимается")
        await rename("activity_log", "activity_log_off")
        try:
            res_a = await log_activity(U, "smoke316_fail", "x")
            raised_a = False
        except Exception:
            res_a, raised_a = None, True
        finally:
            await rename("activity_log_off", "activity_log")
        check("log_activity не бросает исключение", not raised_a)
        check("log_activity возвращает None", res_a is None)
        check("сбой записан в лог (ERROR)",
              any("activity_log" in r.getMessage() for r in collector.records))

        print("(b) хранение activity_log: 60 суток")
        check("ACTIVITY_LOG_RETENTION_DAYS == 60", ACTIVITY_LOG_RETENTION_DAYS == 60)
        conn = await get_db()
        await conn.execute(
            "INSERT INTO activity_log (user_id, action, details, created_at) "
            "VALUES (?, 'smoke316_old61', 'x', datetime('now', '-61 days'))", (U,))
        await conn.execute(
            "INSERT INTO activity_log (user_id, action, details, created_at) "
            "VALUES (?, 'smoke316_keep59', 'x', datetime('now', '-59 days'))", (U,))
        await conn.commit()
        pruned = await prune_activity_log(days=ACTIVITY_LOG_RETENTION_DAYS)
        check("запись 61 сутки удалена",
              await scalar("SELECT COUNT(*) FROM activity_log WHERE action='smoke316_old61'") == 0)
        check("запись 59 суток осталась",
              await scalar("SELECT COUNT(*) FROM activity_log WHERE action='smoke316_keep59'") == 1)
        check("prune вернул количество удалённых", pruned >= 1)

        print("(c) клановый вклад пишет transactions")
        await log_clan_donate(U, 7, "Тестовый клан", ware, 3)
        row_c = await scalar(
            "SELECT tx_type FROM transactions WHERE from_user=? AND tx_type='clan_donate' "
            "ORDER BY id DESC LIMIT 1", (U,))
        check("tx_type = clan_donate", row_c == "clan_donate")
        check("to_user пустой, amount = 0",
              await scalar("SELECT to_user IS NULL AND amount = 0 FROM transactions "
                           "WHERE from_user=? AND tx_type='clan_donate' ORDER BY id DESC LIMIT 1",
                           (U,)) == 1)
        desc_c = await scalar("SELECT description FROM transactions WHERE from_user=? AND "
                              "tx_type='clan_donate' ORDER BY id DESC LIMIT 1", (U,))
        check("описание содержит клан, предмет и количество",
              "Тестовый клан" in (desc_c or "") and "__smoke316_ware__" in (desc_c or "")
              and "x3" in (desc_c or ""))

        print("(d) sale_log: скупщик и рыбный скупщик")
        await log_sale(U, ware, 2, 50, 100, None, "scalper", tax=5)
        await log_sale(U, fish, 1, 80, 80, "fish", "fish_scalper")
        check("скупщик: total = 100",
              await scalar("SELECT total FROM sale_log WHERE user_id=? AND source='scalper'", (U,)) == 100)
        check("скупщик: tax = 5 (передан явно)",
              await scalar("SELECT tax FROM sale_log WHERE user_id=? AND source='scalper'", (U,)) == 5)
        check("скупщик: qty и unit_price записаны",
              await scalar("SELECT qty*1000+unit_price FROM sale_log WHERE user_id=? "
                           "AND source='scalper'", (U,)) == 2050)
        check("рыба: source = fish_scalper",
              await scalar("SELECT COUNT(*) FROM sale_log WHERE user_id=? AND source='fish_scalper' "
                           "AND bucket='fish' AND total=80", (U,)) == 1)

        print("(e) place_item_lot пишет market_list")
        await add_inventory_item(U, ware, 2)
        ok_e = await place_item_lot(U, ware, 1, 120)
        check("выкладка прошла", ok_e is True)
        details_e = await scalar("SELECT details FROM activity_log WHERE user_id=? "
                                 "AND action='market_list' ORDER BY id DESC LIMIT 1", (U,))
        check("activity market_list записана", details_e is not None)
        check("details: имя, количество, цена, id лота",
              "__smoke316_ware__" in (details_e or "") and "×1" in (details_e or "")
              and "120" in (details_e or "") and "лот #" in (details_e or ""))

        print("(f) combat_log: запись и отсутствие таблицы")
        before_f = await scalar("SELECT COUNT(*) FROM combat_log WHERE user_id=?", (U,))
        await log_combat_fight(user_id=U, source="smoke316", outcome="win", enemy_key="1",
                               enemy_name="Тест", rounds=2, pilot_hp_start=10, pilot_hp_end=7,
                               enemy_hp_start=5, enemy_hp_end=0, dmg_dealt=5, dmg_taken=3,
                               loot="[]")
        after_f = await scalar("SELECT COUNT(*) FROM combat_log WHERE user_id=?", (U,))
        check("строка combat_log записана", after_f == before_f + 1)
        check("значения колонок сохранены",
              await scalar("SELECT pilot_hp_end || ',' || dmg_dealt || ',' || loot FROM combat_log "
                           "WHERE user_id=? AND source='smoke316' ORDER BY id DESC LIMIT 1",
                           (U,)) == "7,5,[]")
        await rename("combat_log", "combat_log_off")
        try:
            raised_f = False
            try:
                await log_combat_fight(user_id=U, source="smoke316", outcome="death")
            except Exception:
                raised_f = True
        finally:
            await rename("combat_log_off", "combat_log")
        check("без таблицы combat_log не бросает исключение", not raised_f)
        check("сбой combat_log записан в лог",
              any("combat_log" in r.getMessage() for r in collector.records))
    finally:
        dblog.removeHandler(collector)
        await close_db()
    print(f"\nИТОГО: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
