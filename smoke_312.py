# -*- coding: utf-8 -*-
"""Smoke 312 — атомарность лимита магазина и единственная продажа лота с рынка.

Правила (решение владельца, «закрыть гонку полностью»):
1. Проверка лимита магазина и запись покупки идут под общим локом с передачей и рынком:
   параллельные покупки не превышают items.shop_limit.
2. Лот с рынка забирается один раз (claim_item_offer): двое покупателей не получат один лот,
   продавец получает деньги один раз, остальные получают «уже продан» и деньги не списываются.
3. Лот, снятый продавцом параллельно с покупкой, не дублируется (предмет уходит одному).
4. Передача не зависает (лок не реентерабелен) — проверяем таймаутом 10 с.

Прогон: .\\.venv\\Scripts\\python.exe smoke_312.py
"""
import asyncio
import os
import sys
from types import SimpleNamespace

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke312.db")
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
        self.answers = []

    async def answer(self, *a, **kw):
        if a:
            self.answers.append(str(a[0]))
        return True


def _all_texts(cb):
    return " ".join([str(a[0]) for a in cb.message.sent if a] + cb.answers)


async def _gather_t(*coros):
    """Параллельный запуск с таймаутом: зависание или исключение внутри = None."""
    try:
        res = await asyncio.wait_for(asyncio.gather(*coros, return_exceptions=True), 10)
    except asyncio.TimeoutError:
        return None
    errors = [r for r in res if isinstance(r, BaseException)]
    for e in errors:
        print(f"  ! исключение в параллельном вызове: {e!r}")
    return None if errors else res


async def run():
    from database import db as dbm
    from database.db import (init_db, close_db, add_user, add_item, update_item,
                             add_inventory_item, get_inventory_item, shop_limit_status,
                             transfer_inventory_units, place_item_offer, get_item_offer,
                             add_nordmarks, get_user, get_item, get_sale_tax_percent,
                             shop_price_for, inventory_limit_lock, claim_item_offer)
    from bot.handlers.shop import item_buy, _buy_item_impl, _cancel_offer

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

    # Кулдаун (20 мин) отсекал бы все, кроме первой покупки в тесте — отключаем на время смоука.
    dbm.SHOP_BUY_COOLDOWN_MINUTES = 0

    P = 9993121
    M1, M2, M3, M4, M5 = 9993131, 9993132, 9993133, 9993134, 9993135
    M6, M7, M8, M9 = 9993136, 9993137, 9993138, 9993139
    S, S2, T1, T2 = 9993140, 9993141, 9993142, 9993143
    users = (P, M1, M2, M3, M4, M5, M6, M7, M8, M9, S, S2, T1, T2)
    for uid in users:
        await add_user(uid, f"u{uid}", f"u{uid}", "Тестов")

    async def money(uid):
        return (await get_user(uid))["nordmarks"]

    async def units(uid, item):
        r = await get_inventory_item(uid, item)
        return (r["quantity"], r["shop_qty"]) if r else (0, 0)

    async def new_item(name, limit=0, stock=-1):
        iid = await add_item(name=name, description="", price=5, sell_price=2,
                             rarity=1, category="consumable", stock=stock, added_by=0)
        await update_item(iid, shop_limit=limit, is_available=1)
        return iid

    try:
        limited = await new_item("__smoke312_limited__", limit=5, stock=100)
        ware = await new_item("__smoke312_ware__")
        lim2 = await new_item("__smoke312_lim2__", limit=5)
        lim3 = await new_item("__smoke312_lim3__", limit=5)
        ware3 = await new_item("__smoke312_ware3__")
        ware2 = await new_item("__smoke312_ware2__")
        free_t = await new_item("__smoke312_free_t__")

        print("\na) Лимит 5, 8 параллельных покупок по 1 шт. у одного игрока")
        await add_nordmarks(P, 1000, "smoke_312", "тест")
        p_start = await money(P)
        unit = await shop_price_for(P, 5, "consumable")
        stock_before = (await get_item(limited))["stock"]
        cbs = [FakeCallback(P, f"buy:{limited}") for _ in range(8)]
        res = await _gather_t(*[_buy_item_impl(cb, limited, 1) for cb in cbs])
        check("без зависания", res is not None)
        wins = sum(1 for cb in cbs if "Куплено" in _all_texts(cb))
        refused = sum(1 for cb in cbs if "Лимит на руках" in _all_texts(cb))
        check("успешных ответов ровно 5", wins == 5)
        check("отказов по лимиту 3", refused == 3)
        check("shop_qty == 5", (await units(P, limited))[1] == 5)
        check("на руках 5 шт.", (await units(P, limited))[0] == 5)
        check("деньги списаны ровно за 5 покупок", p_start - await money(P) == 5 * unit)
        check("склад уменьшился ровно на 5",
              (await get_item(limited))["stock"] == stock_before - 5)

        print("\nb) Рынок: лот из 1 шт., 5 покупателей одновременно")
        await add_nordmarks(S, 0, "smoke_312", "тест")
        s_start = await money(S)
        tax = await get_sale_tax_percent()
        price = 300
        seller_pay = price - int(price * tax / 100)
        offer = await place_item_offer(S, ware, price, qty=1, shop_qty=0)
        buyers = [M1, M2, M3, M4, M5]
        for m in buyers:
            await add_nordmarks(m, 1000, "smoke_312", "тест")
        starts = {m: await money(m) for m in buyers}
        cbs = [FakeCallback(m, f"itembuy:{offer}") for m in buyers]
        res = await _gather_t(*[item_buy(cb) for cb in cbs])
        check("без зависания", res is not None)
        winners = [m for m in buyers if (await units(m, ware))[0] == 1]
        check("предмет получил ровно один покупатель", len(winners) == 1)
        check("лот удалён с витрины", await get_item_offer(offer) is None)
        check("продавец получил выплату один раз",
              await money(S) - s_start == seller_pay)
        losers = [m for m in buyers if m not in winners]
        check("остальные четверо получили «уже продан»",
              all("уже продан" in _all_texts(cb) for cb, m in zip(cbs, buyers) if m in losers))
        loser_money = [await money(m) == starts[m] for m in losers]
        check("у проигравших деньги не изменились", all(loser_money))
        winner_money = [await money(m) == starts[m] - price for m in winners]
        check("победитель заплатил цену лота", all(winner_money))

        print("\nc1) Рынок + лимит: покупатель уже на лимите 5/5, два лота одновременно")
        await add_inventory_item(M6, lim2, 5, from_shop=True)
        o1 = await place_item_offer(S, lim2, 100, qty=1, shop_qty=1)
        o2 = await place_item_offer(S, lim2, 100, qty=1, shop_qty=1)
        await add_nordmarks(M6, 1000, "smoke_312", "тест")
        m6_start = await money(M6)
        cbs = [FakeCallback(M6, f"itembuy:{o1}"), FakeCallback(M6, f"itembuy:{o2}")]
        res = await _gather_t(item_buy(cbs[0]), item_buy(cbs[1]))
        check("без зависания", res is not None)
        check("деньги покупателя не изменились", await money(M6) == m6_start)
        check("оба лота остались на витрине",
              await get_item_offer(o1) is not None and await get_item_offer(o2) is not None)
        check("у покупателя по-прежнему 5 купленных", (await units(M6, lim2))[1] == 5)

        print("\nc2) Рынок + лимит: покупатель на 4/5, два лота по 1 купленной шт.")
        await add_inventory_item(M7, lim2, 4, from_shop=True)
        o3 = await place_item_offer(S, lim2, 100, qty=1, shop_qty=1)
        o4 = await place_item_offer(S, lim2, 100, qty=1, shop_qty=1)
        await add_nordmarks(M7, 1000, "smoke_312", "тест")
        m7_start = await money(M7)
        res = await _gather_t(item_buy(FakeCallback(M7, f"itembuy:{o3}")),
                              item_buy(FakeCallback(M7, f"itembuy:{o4}")))
        check("без зависания", res is not None)
        check("у покупателя ровно 5 купленных (не 6)", (await units(M7, lim2))[1] == 5)
        check("купил ровно один лот (1 шт.)", (await units(M7, lim2))[0] == 5)
        check("списана ровно одна цена", m7_start - await money(M7) == 100)

        print("\nc3) Магазин и рынок одновременно у покупателя на 4/5 (разные пути)")
        await add_inventory_item(M8, lim3, 4, from_shop=True)
        o5 = await place_item_offer(S, lim3, 100, qty=1, shop_qty=1)
        await add_nordmarks(M8, 1000, "smoke_312", "тест")
        m8_start = await money(M8)
        cb_shop = FakeCallback(M8, f"buy:{lim3}")
        cb_market = FakeCallback(M8, f"itembuy:{o5}")
        res = await _gather_t(_buy_item_impl(cb_shop, lim3, 1), item_buy(cb_market))
        check("без зависания", res is not None)
        check("на руках ровно 5 (не 6)", (await units(M8, lim3))[0] == 5)
        check("купленных ровно 5", (await units(M8, lim3))[1] == 5)
        wins = sum(1 for cb in (cb_shop, cb_market) if "Куплено" in _all_texts(cb))
        check("успешна ровно одна из двух покупок", wins == 1)
        check("списан ровно один платёж", m8_start - await money(M8) in (100, unit))

        print("\nd) Регрессия: передача и покупки параллельно — без зависания, лок свободен")
        await add_inventory_item(T1, free_t, 3)
        await add_inventory_item(T1, ware2, 3)
        o6 = await place_item_offer(S, ware2, 150, qty=1, shop_qty=0)
        await add_nordmarks(M9, 1000, "smoke_312", "тест")
        res = await _gather_t(
            transfer_inventory_units(T1, T2, free_t, 1),
            transfer_inventory_units(T1, T2, ware2, 1),
            _buy_item_impl(FakeCallback(M9, f"buy:{free_t}"), free_t, 1),
            item_buy(FakeCallback(M9, f"itembuy:{o6}")),
        )
        check("без зависания (таймаут 10 с не сработал)", res is not None)
        check("передачи прошли", res is not None and res[0] == (True, "") and res[1] == (True, ""))
        check("получатель T2 получил 2 шт.", (await units(T2, free_t))[0] == 1
              and (await units(T2, ware2))[0] == 1)
        check("лок свободен после параллельной работы", not inventory_limit_lock().locked())

        print("\ne) Снятие лота продавцом параллельно с покупкой: предмет не дублируется")
        o7 = await place_item_offer(S2, ware3, 150, qty=1, shop_qty=0)
        await add_nordmarks(M9, 1000, "smoke_312", "тест")
        m9_start = await money(M9)
        res = await _gather_t(
            item_buy(FakeCallback(M9, f"itembuy:{o7}")),
            _cancel_offer(FakeCallback(S2, f"offercancel:item:{o7}"), "item", o7),
        )
        check("без зависания", res is not None)
        total = (await units(M9, ware3))[0] + (await units(S2, ware3))[0]
        check("предмет ровно у одного (не 0 и не 2)", total == 1)
        if (await units(M9, ware3))[0] == 1:
            check("покупатель заплатил", m9_start - await money(M9) == 150)
        else:
            check("покупатель не заплатил (лот вернулся продавцу)", await money(M9) == m9_start)
        check("claim повторно невозможен", await claim_item_offer(o7) is False)
    finally:
        await close_db()
    print(f"\nИТОГО: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
