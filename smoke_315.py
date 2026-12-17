# -*- coding: utf-8 -*-
"""Smoke 315 — журнал передач предметов (item_transfers).

Что проверяем:
1. Передача A -> B (3 шт., из них 3 купленных) пишет одну строку: qty, from/to, shop_units, source.
2. Отказ передачи (получатель у лимита магазинного товара) строк не пишет.
3. Покупка с рынка пишет строку source=market_buy (продавец -> покупатель).
4. Снятие с рынка пишет строку source=market_cancel (продавец -> продавец).
5. list_item_transfers(user_id=B) возвращает передачу и покупку, свежие первыми, с названием предмета.
6. Сбой записи лога не ломает перевод: перемещение проходит, исключения наружу нет.

Прогон: .\\.venv\\Scripts\\python.exe smoke_315.py
"""
import asyncio
import os
import sys
from types import SimpleNamespace

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke315.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


class FakeMessage:
    def __init__(self, user_id=1):
        self.text = ""
        self.photo = None
        self.from_user = SimpleNamespace(id=user_id, username=f"u{user_id}",
                                         full_name=f"User {user_id}", first_name=f"U{user_id}")
        self.chat = SimpleNamespace(id=user_id)
        self.sent = []

    async def answer(self, *a, **kw):
        self.sent.append((a, kw))

    async def edit_text(self, *a, **kw):
        self.sent.append((a, kw))


class FakeCallback:
    def __init__(self, user_id, data=""):
        self.from_user = SimpleNamespace(id=user_id, username=f"u{user_id}",
                                         full_name=f"User {user_id}")
        self.message = FakeMessage(user_id=user_id)
        self.data = data

    async def answer(self, *a, **kw):
        return True


async def run():
    from database.db import (init_db, close_db, add_user, add_item, update_item,
                             add_inventory_item, remove_inventory_item, get_inventory_item,
                             shop_units_leaving, transfer_inventory_units, place_item_offer,
                             get_item_offer, add_nordmarks, get_db, list_item_transfers)
    from bot.handlers.shop import item_buy, _cancel_offer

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

    async def transfers_for(uid=None):
        conn = await get_db()
        if uid is None:
            cur = await conn.execute("SELECT * FROM item_transfers ORDER BY id")
        else:
            cur = await conn.execute(
                "SELECT * FROM item_transfers WHERE from_user = ? OR to_user = ? ORDER BY id",
                (uid, uid))
        return [dict(r) for r in await cur.fetchall()]

    A, B, S, M, C = 9995151, 9995152, 9995153, 9995154, 9995155
    for uid, nm in ((A, "sendera315"), (B, "recvb315"), (S, "sell315"), (M, "buyerm315"), (C, "recvc315")):
        await add_user(uid, nm, nm, "Тестов")

    try:
        limited = await add_item(name="__smoke315_limited__", description="", price=5, sell_price=2,
                                 rarity=1, category="consumable", stock=-1, added_by=0)
        await update_item(limited, shop_limit=5)

        print("\n1. Передача A -> B: 3 купленных шт. -> одна строка")
        await add_inventory_item(A, limited, 5, from_shop=True)
        ok, txt = await transfer_inventory_units(A, B, limited, 3)
        check("передача прошла", ok and txt == "")
        rows = await transfers_for()
        check("ровно одна строка в журнале", len(rows) == 1)
        r = rows[0] if rows else {}
        check("from_user = A", r.get("from_user") == A)
        check("to_user = B", r.get("to_user") == B)
        check("item_id верный", r.get("item_id") == limited)
        check("qty = 3", r.get("qty") == 3)
        check("shop_units = 3", r.get("shop_units") == 3)
        check("source = transfer", r.get("source") == "transfer")

        print("\n2. Отказ: у B уже 5 купленных (лимит 5), передача 1 шт. от A")
        await add_inventory_item(B, limited, 2, from_shop=True)
        ok, txt = await transfer_inventory_units(A, B, limited, 1)
        check("передача отказана", not ok and "превышен лимит" in txt)
        check("отказ не написал строку (осталась 1)", len(await transfers_for()) == 1)

        print("\n3. Покупка с рынка: S выставляет 3 купленных, M покупает")
        await add_inventory_item(S, limited, 3, from_shop=True)
        inv = await get_inventory_item(S, limited)
        purchased = shop_units_leaving(inv["quantity"], inv["shop_qty"], 3)
        await remove_inventory_item(S, limited, 3)
        offer_id = await place_item_offer(S, limited, 300, qty=3, shop_qty=purchased)
        await add_nordmarks(M, 1000, "smoke_315", "тест")
        await item_buy(FakeCallback(M, f"itembuy:{offer_id}"))
        check("лот снят с витрины", await get_item_offer(offer_id) is None)
        rows = await transfers_for(M)
        buy = [x for x in rows if x["source"] == "market_buy"]
        check("строка market_buy записана", len(buy) == 1)
        if buy:
            check("market_buy: S -> M, qty 3, shop_units 3",
                  buy[0]["from_user"] == S and buy[0]["to_user"] == M
                  and buy[0]["qty"] == 3 and buy[0]["shop_units"] == 3)

        print("\n4. Снятие с рынка: S выставляет 1 добытую и снимает")
        await add_inventory_item(S, limited, 1)
        inv = await get_inventory_item(S, limited)
        purchased = shop_units_leaving(inv["quantity"], inv["shop_qty"], 1)
        await remove_inventory_item(S, limited, 1)
        offer2 = await place_item_offer(S, limited, 100, qty=1, shop_qty=purchased)
        await _cancel_offer(FakeCallback(S, f"offercancel:item:{offer2}"), "item", offer2)
        cancel = [x for x in await transfers_for(S) if x["source"] == "market_cancel"]
        check("строка market_cancel записана", len(cancel) == 1)
        if cancel:
            check("market_cancel: S -> S, qty 1, shop_units 0",
                  cancel[0]["from_user"] == S and cancel[0]["to_user"] == S
                  and cancel[0]["qty"] == 1 and cancel[0]["shop_units"] == 0)

        print("\n5. list_item_transfers(user_id=B): передача B и покупка M в выборке B нет")
        lst_b = await list_item_transfers(user_id=B)
        check("для B есть передача", any(x["source"] == "transfer" for x in lst_b))
        check("у всех строк B участвует", all(B in (x["from_user"], x["to_user"]) for x in lst_b))
        check("названия предметов подтянуты", all(x["item_name"] == "__smoke315_limited__" for x in lst_b))
        lst_m = await list_item_transfers(user_id=M)
        check("для M одна строка market_buy", len(lst_m) == 1 and lst_m[0]["source"] == "market_buy")
        lst_all = await list_item_transfers(limit=2)
        check("без user_id и с limit=2: две самые свежие", len(lst_all) == 2
              and lst_all[0]["id"] > lst_all[1]["id"])

        print("\n6. Сбой записи лога не ломает перевод")
        conn = await get_db()
        await conn.execute("ALTER TABLE item_transfers RENAME TO item_transfers_off")
        await conn.commit()
        try:
            await add_inventory_item(A, limited, 2)
            ok, txt = await transfer_inventory_units(A, C, limited, 2)
            check("перевод прошёл при сбое лога", ok and txt == "")
            rc = await get_inventory_item(C, limited)
            check("получатель C получил 2 шт.", rc is not None and rc["quantity"] == 2)
        finally:
            await conn.execute("ALTER TABLE item_transfers_off RENAME TO item_transfers")
            await conn.commit()
        check("журнал восстановлен, строк = 3 (transfer + market_buy + cancel)",
              len(await transfers_for()) == 3)
    finally:
        await close_db()
    print(f"\nИТОГО: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
