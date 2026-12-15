# -*- coding: utf-8 -*-
"""Smoke 306 — казна выкупает у пилотов и еженедельная соль (решения владельца).

1. Выкуп: продажа «Скупщику» платится из казны (treasury), транзакция from_user = TREASURY_ID.
2. Нехватка казны: продажа ужимается по балансу; пустая казна — отказ, предмет остаётся.
3. Соль: склад соли → переработка солевой руды 1 → 3 пачки → излишек на склад;
   если руды нет — госзаказ (smoke_307). Соль не выкладывается плоско.
4. Выкладка идемпотентна в пределах ISO-недели.

Прогон: .\\.venv\\Scripts\\python.exe smoke_306.py
"""
import asyncio
import os
import sys
from datetime import datetime, timedelta
from types import SimpleNamespace

_TEST_DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_test_smoke306.db")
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
        self.photo = None
        self.text = ""
        self.sent = []

    async def answer(self, *a, **kw):
        self.sent.append((a, kw))
        return self

    async def answer_photo(self, *a, **kw):
        self.sent.append((a, kw))
        return self

    async def edit_text(self, *a, **kw):
        self.sent.append((a, kw))
        return self

    async def delete(self):
        return None


class FakeCallback:
    def __init__(self, user_id, data=""):
        self.from_user = SimpleNamespace(id=user_id, username=None, full_name="x")
        self.message = FakeMessage(user_id)
        self.data = data
        self.alerts = []

    async def answer(self, text=None, *a, **kw):
        self.alerts.append((text, kw))
        return True


async def run():
    from database.db import (
        init_db, close_db, get_db, seed_default_items, ensure_mine_items, add_user, add_item,
        get_item_by_name, get_user, add_inventory_item, get_inventory_item, add_treasury,
        get_treasury_balance, add_city_storage, take_city_storage, pay_player_from_treasury,
        run_weekly_restock, TREASURY_ID,
    )
    from config import MINE_SALT_ORE_NAME, SALT_ITEM_NAME
    from bot.handlers.inventory import _sell_item
    from utils.helpers import MOSCOW_TZ

    await init_db()
    try:
        await seed_default_items()
        await ensure_mine_items()
        conn = await get_db()
        U = 1601
        await add_user(U, "seller306", "Скупщик", "")
        res = await add_item("Тест-руда 306", "руда для теста", 40, 10, 1, "resource", -1, U)

        async def set_treasury(v):
            await conn.execute("UPDATE treasury SET balance = ? WHERE id = 1", (v,))
            await conn.commit()

        async def nm(uid):
            return int((await get_user(uid))["nordmarks"] or 0)

        async def inv_qty(uid, item_id):
            row = await get_inventory_item(uid, item_id)
            return int(row["quantity"]) if row else 0

        print("\n1. Выкуп: платит казна")
        await set_treasury(1000)
        await add_inventory_item(U, res, 5)
        n0, t0 = await nm(U), await get_treasury_balance()
        await _sell_item(FakeCallback(U), res, 5)
        check("игрок получил 50 НМ (5 шт. по sell_price 10)", await nm(U) - n0 == 50)
        check("казна списала 50 НМ", t0 - await get_treasury_balance() == 50)
        row = await (await conn.execute(
            "SELECT from_user, to_user, amount, tx_type FROM transactions "
            "WHERE to_user = ? ORDER BY id DESC LIMIT 1", (U,))).fetchone()
        check("транзакция из казны: from_user = TREASURY_ID, 50 НМ, shop_sale",
              row is not None and row["from_user"] == TREASURY_ID and row["amount"] == 50
              and row["tx_type"] == "shop_sale")
        check("предмет продан (0 шт.)", await inv_qty(U, res) == 0)

        print("\n2. Нехватка казны: ужатие и отказ")
        await set_treasury(25)
        await add_inventory_item(U, res, 5)
        n0 = await nm(U)
        cb = FakeCallback(U)
        await _sell_item(cb, res, 5)
        check("казна 25 при цене 10: продано 2 из 5", await nm(U) - n0 == 20)
        check("остались 3 шт. в инвентаре", await inv_qty(U, res) == 3)
        check("казна осталась с 5 НМ", await get_treasury_balance() == 5)
        check("пилот видит причину ужатия (казна)",
              any(a and "казн" in str(a[0]).lower() for a in cb.alerts))

        n0 = await nm(U)
        cb = FakeCallback(U)
        await _sell_item(cb, res, 3)
        check("пустая казна (5 < 10): НМ не выплачены", await nm(U) == n0)
        check("пустая казна: предмет остался (3 шт.)", await inv_qty(U, res) == 3)
        check("пустая казна: сообщение «казна пуста»",
              any(a and "пуста" in str(a[0]).lower() for a in cb.alerts))
        check("пустая казна: баланс не тронут", await get_treasury_balance() == 5)

        ok = await pay_player_from_treasury(U, 100, "shop_sale", "тест: больше баланса")
        check("прямая выплата больше баланса отклонена", ok is False and await get_treasury_balance() == 5)

        print("\n3. Соль: склад, руда 1 к 3, излишек, госзаказ")
        ore = await get_item_by_name(MINE_SALT_ORE_NAME)
        salt = await get_item_by_name(SALT_ITEM_NAME)
        if salt is None:
            await add_item(SALT_ITEM_NAME, "каменная соль для готовки", 17, 8, 1, "consumable", -1, 0)
            salt = await get_item_by_name(SALT_ITEM_NAME)
        check("соль и солевая руда есть в базе", salt is not None and ore is not None)
        salt_id, ore_id = salt["id"], ore["id"]
        await set_treasury(100000)
        MON = datetime(2026, 11, 2, 10, 0, tzinfo=MOSCOW_TZ)

        async def reset(stock):
            await conn.execute(
                "UPDATE items SET stock = ?, is_available = 0, restock_enabled = 1, restock_target = 50 "
                "WHERE id = ?", (stock, salt_id))
            await conn.execute("UPDATE city_storage SET qty = 0")
            await conn.execute("UPDATE market_contracts SET status = 'cancelled' WHERE buyer_id = ? AND status = 'open'",
                               (TREASURY_ID,))
            await conn.commit()

        async def storage_qty(item_id):
            row = await (await conn.execute(
                "SELECT qty FROM city_storage WHERE item_id = ?", (item_id,))).fetchone()
            return int(row["qty"]) if row else 0

        async def stock_of(item_id):
            row = await (await conn.execute("SELECT stock FROM items WHERE id = ?", (item_id,))).fetchone()
            return int(row["stock"])

        async def open_state(item_id):
            row = await (await conn.execute(
                "SELECT COUNT(*) AS n FROM market_contracts WHERE buyer_id = ? AND item_id = ? AND status = 'open'",
                (TREASURY_ID, item_id))).fetchone()
            return int(row["n"])

        await reset(0)
        await add_city_storage(salt_id, 3, "тест 306")
        check("take_city_storage: не больше остатка и не в минус",
              await take_city_storage(salt_id, 5) == 3 and await storage_qty(salt_id) == 0
              and await take_city_storage(salt_id, 1) == 0)

        print("  — неделя 1: склад соли 10, руды нет")
        await reset(0)
        await add_city_storage(salt_id, 10, "тест 306")
        await run_weekly_restock(MON)
        check("соль со склада первой: остаток на витрине 10 (не плоские 50)", await stock_of(salt_id) == 10)
        check("со склада списано 10 (остаток 0)", await storage_qty(salt_id) == 0)
        log = await (await conn.execute(
            "SELECT qty, source FROM city_storage_log WHERE item_id = ? AND source = 'restock_take'",
            (salt_id,))).fetchall()
        check("журнал склада: отрицательная запись restock_take -10",
              any(int(r["qty"]) == -10 for r in log))
        check("руды нет: госзаказ на 40 пачек (14 руды), 2 контракта", await open_state(ore_id) == 2)
        alog = await (await conn.execute(
            "SELECT details FROM admin_logs WHERE action = 'restock' AND target_id = ?", (salt_id,))).fetchall()
        check("admin_logs: строка про склад и госзаказ",
              any("контрактов госзаказа 2" in r["details"] and "со склада соли 10" in r["details"] for r in alog))

        print("  — неделя 2: 1 руда в 3 пачки, излишек 2 на склад")
        await reset(49)
        await add_city_storage(ore_id, 1, "тест 306")
        await run_weekly_restock(MON + timedelta(days=7))
        check("нужна 1 пачка: витрина 49 стала 50", await stock_of(salt_id) == 50)
        check("руда израсходована (0 на складе)", await storage_qty(ore_id) == 0)
        check("излишек 2 пачки ушёл на склад как «Соль»", await storage_qty(salt_id) == 2)
        check("излишек записан в журнал (restock_surplus)", bool(await (await conn.execute(
            "SELECT 1 FROM city_storage_log WHERE item_id = ? AND source = 'restock_surplus'",
            (salt_id,))).fetchone()))
        check("госзаказ не нужен", await open_state(ore_id) == 0)

        print("  — неделя 3: руды 17 покрывает 50 пачек")
        await reset(0)
        await add_city_storage(ore_id, 17, "тест 306")
        await run_weekly_restock(MON + timedelta(days=14))
        check("17 руды дают 51 пачку: витрина 50", await stock_of(salt_id) == 50)
        check("излишек 1 пачка на склад", await storage_qty(salt_id) == 1)
        check("руда вся израсходована", await storage_qty(ore_id) == 0)

        print("  — идемпотентность недели")
        again = await run_weekly_restock(MON + timedelta(hours=5))
        check("повторный цикл той же недели ничего не делает", again == [])
        check("витрина не выросла", await stock_of(salt_id) == 50)
    finally:
        await close_db()


if __name__ == "__main__":
    asyncio.run(run())
    print(f"\n{passed} passed, {failed} failed")
    sys.exit(1 if failed else 0)
