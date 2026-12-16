# -*- coding: utf-8 -*-
"""Smoke 313 — гонки рыночных лотов: улов и обычные предметы.

Правила (тот же шаблон, что у лотов обычных предметов в smoke_312):
1. Лот рыбы забирается атомарно (claim_fish_offer) до списания денег; покупка идёт под общим
   локом с покупками и передачами. Два покупателя на один лот: рыбу получает один, продавец
   получает выплату один раз, у проигравшего деньги не меняются.
2. Продавец снимает лот рыбы параллельно с покупкой: рыба уходит ровно одной стороне,
   деньги не дублируются.
3. Выкладка обычного предмета (place_item_lot) параллельно с покупкой лота того же предмета:
   количества сохраняются (инвентарь продавца + лоты + инвентарь покупателя = начало),
   shop_qty не превышает shop_limit.
4. Ни одна параллельная пара не зависает: каждый gather идёт через asyncio.wait_for с таймаутом 10 с
   (_gather_t; зависание даёт None и проваливает проверку «без зависания»).

Прогон: .\\.venv\\Scripts\\python.exe smoke_313.py
"""
import asyncio
import os
import sys
from types import SimpleNamespace

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke313.db")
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
                             add_inventory_item, get_inventory_item, remove_inventory_item,
                             shop_limit_status, place_item_offer, place_item_lot, get_item_offers,
                             get_item_offer, add_fish_offer, get_fish_offer, claim_fish_offer,
                             add_nordmarks, get_user, get_sale_tax_percent,
                             inventory_limit_lock)
    from bot.handlers.shop import fish_buy, item_buy, _cancel_offer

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

    F_S, F1, F2 = 9993301, 9993302, 9993303
    C_S, C_M, C_X = 9993311, 9993312, 9993313
    K_S, K_B = 9993321, 9993322
    users = (F_S, F1, F2, C_S, C_M, K_S, K_B)
    for uid in users:
        await add_user(uid, f"u{uid}", f"u{uid}", "Тестов")

    async def money(uid):
        return (await get_user(uid))["nordmarks"]

    async def qty(uid, item):
        r = await get_inventory_item(uid, item)
        return r["quantity"] if r else 0

    async def new_item(name, category="consumable", limit=0):
        iid = await add_item(name=name, description="", price=5, sell_price=50,
                             rarity=1, category=category, stock=-1, added_by=0)
        await update_item(iid, shop_limit=limit, is_available=1)
        return iid

    try:
        fish = await new_item("__smoke313_fish__", category="fishing")
        ware = await new_item("__smoke313_ware__", limit=5)
        tax = await get_sale_tax_percent()
        price = 200
        seller_pay = price - int(price * tax / 100)

        print("\na) Два покупателя на один лот рыбы")
        lot_a = await add_fish_offer(F_S, fish, 1, price, 3600, base_price=150)
        await add_nordmarks(F1, 1000, "smoke_313", "тест")
        await add_nordmarks(F2, 1000, "smoke_313", "тест")
        s_start = await money(F_S)
        starts = {F1: await money(F1), F2: await money(F2)}
        cbs = [FakeCallback(F1, f"fishbuy:{lot_a}"), FakeCallback(F2, f"fishbuy:{lot_a}")]
        res = await _gather_t(fish_buy(cbs[0]), fish_buy(cbs[1]))
        check("без зависания", res is not None)
        winners = [m for m in (F1, F2) if await qty(m, fish) == 1]
        check("рыбу получил ровно один покупатель", len(winners) == 1)
        check("всего рыбы у покупателей 1", sum([await qty(F1, fish), await qty(F2, fish)]) == 1)
        check("лот удалён с витрины", await get_fish_offer(lot_a) is None)
        check("продавец получил выплату один раз", await money(F_S) - s_start == seller_pay)
        losers = [m for m in (F1, F2) if m not in winners]
        check("проигравший получил «уже продан»",
              all("уже продан" in _all_texts(cb) for cb, m in zip(cbs, (F1, F2)) if m in losers))
        check("у проигравшего деньги не изменились",
              all([await money(m) == starts[m] for m in losers]))
        check("победитель заплатил цену лота",
              all([await money(m) == starts[m] - price for m in winners]))

        print("\nb) Продавец снимает лот рыбы параллельно с покупкой")
        lot_b = await add_fish_offer(K_S, fish, 2, price, 3600, base_price=150)
        await add_nordmarks(K_B, 1000, "smoke_313", "тест")
        k_s_start, k_b_start = await money(K_S), await money(K_B)
        k_s_fish, k_b_fish = await qty(K_S, fish), await qty(K_B, fish)
        res = await _gather_t(
            fish_buy(FakeCallback(K_B, f"fishbuy:{lot_b}")),
            _cancel_offer(FakeCallback(K_S, f"offercancel:fish:{lot_b}"), "fish", lot_b),
        )
        check("без зависания", res is not None)
        bought = await qty(K_B, fish) - k_b_fish
        returned = await qty(K_S, fish) - k_s_fish
        check("рыба ушла ровно одной стороне", bought + returned == 1)
        check("лот удалён с витрины", await get_fish_offer(lot_b) is None)
        if bought == 1:
            check("покупатель заплатил один раз", k_b_start - await money(K_B) == price)
            check("продавец получил выплату один раз", await money(K_S) - k_s_start == seller_pay)
        else:
            check("покупатель не заплатил (лот вернулся продавцу)", await money(K_B) == k_b_start)
            check("продавец не получил выплату", await money(K_S) == k_s_start)
        check("повторный claim невозможен", await claim_fish_offer(lot_b) is False)

        print("\nc) Выкладка предмета параллельно с покупкой лота того же предмета")
        await add_inventory_item(C_S, ware, 4, from_shop=True)
        await remove_inventory_item(C_S, ware, 1)
        lot_c = await place_item_offer(C_S, ware, 120, qty=1, shop_qty=1)
        await add_nordmarks(C_M, 1000, "smoke_313", "тест")
        total_start = 4

        async def total_units():
            on_hand = await qty(C_S, ware) + await qty(C_M, ware)
            on_lots = sum(int(r["qty"] or 0) for r in await get_item_offers() if r["item_id"] == ware)
            return on_hand + on_lots

        check("старт: суммарное количество 4", await total_units() == total_start)
        cb_buy = FakeCallback(C_M, f"itembuy:{lot_c}")
        res = await _gather_t(item_buy(cb_buy), place_item_lot(C_S, ware, 1, 130))
        check("без зависания", res is not None)
        check("покупка прошла", "Куплено" in _all_texts(cb_buy) or await qty(C_M, ware) == 1)
        check("количества сохранены", await total_units() == total_start)
        limits = [await shop_limit_status(uid, ware) for uid in (C_S, C_M)]
        check("у продавца и покупателя shop_qty не превышает лимит",
              all(cur <= lim for cur, lim in limits))
        check("старый лот не остался на витрине", await get_item_offer(lot_c) is None)
        check("лок свободен", not inventory_limit_lock().locked())
        check("выкладка без предмета в инвентаре отказывает",
              await place_item_lot(C_X, ware, 1, 10) is False)
    finally:
        await close_db()
    print(f"\nИТОГО: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
