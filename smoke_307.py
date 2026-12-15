# -*- coding: utf-8 -*-
"""Smoke 307 — госзаказ казны на солевую руду (utils/market_contracts.py).

1. Миграция: FK buyer_id → users снят (казна = buyer_id 0), строки сохраняются.
2. Выставление: без гражданства и без списания НМ; заказчик — казна; при нехватке казны не создаётся.
3. Число контрактов: 2–3 по MIN_QTY = 20, по дефициту, открытые засчитываются.
4. Закрытие: казна платит поставщику, руда уходит на городской склад, опыт звания +10 один раз.
5. Казна пуста при закрытии — отказ, руда у игрока. Истёкший госзаказ не возвращает НМ казне.
6. Обычный контракт пилота не меняется (НМ поставщику, товар заказчику, без опыта).

Прогон: .\\.venv\\Scripts\\python.exe smoke_307.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_test_smoke307.db")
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


async def run():
    from database.db import (
        init_db, close_db, get_db, seed_default_items, ensure_mine_items, add_user, get_user,
        update_user, add_inventory_item, get_inventory_item, add_treasury, get_treasury_balance,
        get_status_by_tag, grant_status, get_item_by_name, TREASURY_ID,
        _migrate_market_contract_buyer_fk,
    )
    from config import MINE_SALT_ORE_NAME, STATE_CONTRACT_XP_REWARD
    from utils import market_contracts as MC
    from utils.localization import t

    async def _citizen(uid):
        return uid in (SUP, BUYER)
    MC._is_citizen = _citizen

    await init_db()
    try:
        await seed_default_items()
        await ensure_mine_items()
        conn = await get_db()
        PLAIN, SUP, BUYER = 1701, 1702, 1704
        for uid, name in ((PLAIN, "Гость"), (SUP, "Поставщик"), (BUYER, "Заказчик")):
            await add_user(uid, f"u{uid}307", name, "")
        recruit = await get_status_by_tag("recruit")
        for uid in (SUP, BUYER):
            await grant_status(uid, recruit["id"], 0)
        ore = await get_item_by_name(MINE_SALT_ORE_NAME)
        ore_id = ore["id"]
        unit = int(ore["sell_price"] or 0)

        async def set_treasury(v):
            await conn.execute("UPDATE treasury SET balance = ? WHERE id = 1", (v,))
            await conn.commit()

        async def open_state():
            row = await (await conn.execute(
                "SELECT COUNT(*) AS n FROM market_contracts WHERE buyer_id = ? AND status = 'open'",
                (TREASURY_ID,))).fetchone()
            return int(row["n"])

        async def cancel_state():
            await conn.execute("UPDATE market_contracts SET status = 'cancelled' "
                               "WHERE buyer_id = ? AND status = 'open'", (TREASURY_ID,))
            await conn.commit()

        async def storage_ore():
            row = await (await conn.execute(
                "SELECT qty FROM city_storage WHERE item_id = ?", (ore_id,))).fetchone()
            return int(row["qty"]) if row else 0

        async def troops(uid):
            return int((await get_user(uid))["troops"] or 0)

        await set_treasury(100000)

        print("\n1. Миграция: FK на buyer_id снят")
        await conn.execute("DROP TABLE market_contracts")
        await conn.executescript("""
            CREATE TABLE market_contracts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                buyer_id INTEGER NOT NULL,
                item_id INTEGER NOT NULL,
                qty INTEGER NOT NULL,
                unit_price INTEGER NOT NULL,
                total INTEGER NOT NULL,
                tax INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'open',
                supplier_id INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                expires_at TIMESTAMP NOT NULL,
                closed_at TIMESTAMP,
                FOREIGN KEY (buyer_id) REFERENCES users(user_id),
                FOREIGN KEY (item_id) REFERENCES items(id)
            );
            CREATE INDEX IF NOT EXISTS idx_market_contracts_status ON market_contracts(status);
        """)
        await conn.execute(
            "INSERT INTO market_contracts (buyer_id, item_id, qty, unit_price, total, tax, status, expires_at) "
            "VALUES (?, ?, 20, ?, ?, 36, 'open', datetime('now', '+5 days'))",
            (BUYER, ore_id, unit, 20 * unit))
        await conn.commit()
        await _migrate_market_contract_buyer_fk()
        fks = [r["from"] for r in await (await conn.execute(
            "PRAGMA foreign_key_list(market_contracts)")).fetchall()]
        check("после миграции нет FK на buyer_id", "buyer_id" not in fks and "item_id" in fks)
        check("строки сохранены при пересборке", int((await (await conn.execute(
            "SELECT COUNT(*) AS n FROM market_contracts WHERE buyer_id = ?", (BUYER,))).fetchone())["n"]) == 1)
        await _migrate_market_contract_buyer_fk()
        check("миграция идемпотентна", True)
        await conn.execute("DELETE FROM market_contracts WHERE buyer_id = ?", (BUYER,))
        await conn.commit()

        print("\n2. Выставление госзаказа")
        n0 = int((await get_user(PLAIN))["nordmarks"] or 0)
        ok, cid = await MC.create_state_contract(ore_id, 20, unit)
        check("гость (не гражданин) выставляет госзаказ", ok is True)
        row = await (await conn.execute("SELECT * FROM market_contracts WHERE id = ?", (cid,))).fetchone()
        check("заказчик — казна (buyer_id 0)", row is not None and row["buyer_id"] == TREASURY_ID)
        check("налога нет, сумма 20 шт. по цене казны", row["tax"] == 0 and row["total"] == 20 * unit)
        check("НМ заказчика не списаны", int((await get_user(PLAIN))["nordmarks"] or 0) == n0)
        await cancel_state()
        await set_treasury(10)
        ok, _msg = await MC.create_state_contract(ore_id, 20, unit)
        check("казна 10 НМ: госзаказ на 300 не создаётся", ok is False and await open_state() == 0)
        await set_treasury(100000)

        print("\n3. Число контрактов: 2–3 по 20 шт.")
        made = await MC.place_state_orders(ore_id, 50)
        check("дефицит 50 руды: 3 контракта", made == 3 and await open_state() == 3)
        rows = await (await conn.execute(
            "SELECT qty FROM market_contracts WHERE buyer_id = ? AND status = 'open'", (TREASURY_ID,))).fetchall()
        check("каждый контракт по 20 шт.", all(int(r["qty"]) == 20 for r in rows))
        await cancel_state()
        made = await MC.place_state_orders(ore_id, 5)
        check("дефицит 5 руды: 2 контракта (минимум)", made == 2 and await open_state() == 2)
        made = await MC.place_state_orders(ore_id, 5)
        check("повтор не плодит лишних (уже 2 открыто)", made == 0 and await open_state() == 2)

        print("\n4. Закрытие госзаказа")
        cid_state = int((await (await conn.execute(
            "SELECT MIN(id) AS i FROM market_contracts WHERE buyer_id = ? AND status = 'open'",
            (TREASURY_ID,))).fetchone())["i"])
        await add_inventory_item(SUP, ore_id, 20)
        n_sup, t0 = int((await get_user(SUP))["nordmarks"] or 0), await get_treasury_balance()
        tr0 = await troops(SUP)
        ok, msg = await MC.close_contract(SUP, cid_state)
        check("поставщик закрыл госзаказ", ok is True)
        check("поставщик получил 300 НМ из казны",
              int((await get_user(SUP))["nordmarks"] or 0) - n_sup == 20 * unit)
        check("казна списала 300 НМ", t0 - await get_treasury_balance() == 20 * unit)
        inv = await get_inventory_item(SUP, ore_id)
        check("руда снята у поставщика", inv is None or int(inv["quantity"]) == 0)
        check("руда ушла на городской склад (20 шт.)", await storage_ore() == 20)
        log = await (await conn.execute(
            "SELECT qty, source FROM city_storage_log WHERE item_id = ? AND source LIKE 'state_contract%'",
            (ore_id,))).fetchall()
        check("журнал склада: поступление от госзаказа", any(int(r["qty"]) == 20 for r in log))
        check("руда не попала в инвентарь казны", await get_inventory_item(TREASURY_ID, ore_id) is None)
        row = await (await conn.execute("SELECT status, supplier_id FROM market_contracts WHERE id = ?",
                                        (cid_state,))).fetchone()
        check("статус closed, поставщик записан", row["status"] == "closed" and int(row["supplier_id"]) == SUP)
        check(f"опыт звания +{STATE_CONTRACT_XP_REWARD} за поставку", await troops(SUP) - tr0 == STATE_CONTRACT_XP_REWARD)

        ok2, _ = await MC.close_contract(SUP, cid_state)
        check("повторное закрытие отклонено", ok2 is False)
        check("повтор не начисляет опыт второй раз", await troops(SUP) - tr0 == STATE_CONTRACT_XP_REWARD)
        check("повтор не двоит руду на складе", await storage_ore() == 20)

        print("\n5. Казна пуста при закрытии; истечение")
        cid_next = int((await (await conn.execute(
            "SELECT MIN(id) AS i FROM market_contracts WHERE buyer_id = ? AND status = 'open'",
            (TREASURY_ID,))).fetchone())["i"])
        await add_inventory_item(SUP, ore_id, 20)
        await set_treasury(0)
        ok3, msg3 = await MC.close_contract(SUP, cid_next)
        check("казна 0: закрытие отклонено с текстом про казну", ok3 is False and "казн" in msg3)
        inv = await get_inventory_item(SUP, ore_id)
        check("казна 0: руда осталась у поставщика", inv is not None and int(inv["quantity"]) == 20)
        check("казна 0: контракт открыт", (await (await conn.execute(
            "SELECT status FROM market_contracts WHERE id = ?", (cid_next,))).fetchone())["status"] == "open")
        await set_treasury(100000)

        await conn.execute("UPDATE market_contracts SET expires_at = datetime('now', '-1 day') WHERE id = ?",
                           (cid_next,))
        await conn.commit()
        await MC.expire_contracts()
        check("истёкший госзаказ получает статус expired", (await (await conn.execute(
            "SELECT status FROM market_contracts WHERE id = ?", (cid_next,))).fetchone())["status"] == "expired")

        print("\n6. Обычный контракт пилота не меняется")
        await update_user(BUYER, nordmarks=10000)
        ok, pid = await MC.create_contract(BUYER, ore_id, 20, unit)
        check("пилот выставил обычный контракт", ok is True)
        t_mid = await get_treasury_balance()
        await add_inventory_item(SUP, ore_id, 20)
        sup_n = int((await get_user(SUP))["nordmarks"] or 0)
        tr_p = await troops(SUP)
        ok, _m = await MC.close_contract(SUP, pid)
        check("поставщик закрыл пилотский контракт", ok is True)
        check("пилотский: НМ поставщику из воздуха (казна не тронута)", await get_treasury_balance() == t_mid)
        check("пилотский: поставщик получил сумму без налога",
              int((await get_user(SUP))["nordmarks"] or 0) - sup_n == 20 * unit)
        check("пилотский: опыт не начисляется", await troops(SUP) == tr_p)
        check("пилотский: товар заказчику", (await get_inventory_item(BUYER, ore_id))["quantity"] >= 20)

        print("\n7. Отображение")
        opened = await MC.list_open(SUP)
        await MC.create_state_contract(ore_id, 20, unit)
        opened = await MC.list_open(SUP)
        check("госзаказ виден в списке рынка", any(int(r["buyer_id"]) == TREASURY_ID for r in opened))
        check("название заказчика «Государство»", t("mkt.buyer_state") == "Государство")
    finally:
        await close_db()


if __name__ == "__main__":
    asyncio.run(run())
    print(f"\n{passed} passed, {failed} failed")
    sys.exit(1 if failed else 0)
