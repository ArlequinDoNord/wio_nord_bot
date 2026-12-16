# -*- coding: utf-8 -*-
"""Smoke 311 — флаг «куплено в магазине» переходит с предметом при передаче и продаже на рынке.

Правила (решение владельца):
1. Передача игроку и покупка с рынка переносят купленные в магазине единицы получателю
   (inventory.shop_qty), добытые — без флага.
2. Если получатель превысил бы items.shop_limit, передача/покупка отказывается с текстом
   «У получателя превышен лимит магазинного товара: X из Y». Ничего не списывается и
   деньги не берутся.
3. Лимит 0 — без ограничения.

Прогон: .\\.venv\\Scripts\\python.exe smoke_311.py
"""
import asyncio
import os
import sys
from types import SimpleNamespace

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke311.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


class FakeMessage:
    def __init__(self, text="", user_id=1):
        self.text = text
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


class FakeState:
    def __init__(self, data=None):
        self._state = None
        self._data = dict(data or {})

    async def get_state(self):
        return self._state

    async def set_state(self, s):
        self._state = s

    async def get_data(self):
        return dict(self._data)

    async def update_data(self, **kw):
        self._data.update({k: v for k, v in kw.items() if v is not None})

    async def clear(self):
        self._data.clear()
        self._state = None


def _texts(msg):
    return " ".join(str(a[0]) for a in msg.sent if a)


async def run():
    from database.db import (init_db, close_db, add_user, add_item, update_item,
                             add_inventory_item, remove_inventory_item, get_inventory_item,
                             shop_limit_status, shop_units_leaving, transfer_inventory_units,
                             place_item_offer, get_item_offer, add_nordmarks, get_user)
    from bot.handlers.inventory import inv_transfer_message
    from bot.handlers.shop import item_buy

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

    A, B, C, H, S, M, M2 = 9993111, 9993112, 9993113, 9993114, 9993115, 9993116, 9993117
    for uid, nm in ((A, "sendera311"), (B, "recva311"), (C, "recvc311"), (H, "harv311"),
                    (S, "sell311"), (M, "buyerm311"), (M2, "buyerm2311")):
        await add_user(uid, nm, nm, "Тестов")

    try:
        limited = await add_item(name="__smoke311_limited__", description="", price=5, sell_price=2,
                                 rarity=1, category="consumable", stock=-1, added_by=0)
        await update_item(limited, shop_limit=5)
        free = await add_item(name="__smoke311_free__", description="", price=5, sell_price=2,
                              rarity=1, category="consumable", stock=-1, added_by=0)
        await update_item(free, shop_limit=0)

        async def row(uid, item):
            r = await get_inventory_item(uid, item)
            return (r["quantity"], r["shop_qty"]) if r else (0, 0)

        print("\n1. Передача купленного: A купил 5 (лимит 5), передаёт 3 игроку B")
        await add_inventory_item(A, limited, 5, from_shop=True)
        check("A: 5 шт., все купленные", await row(A, limited) == (5, 5))
        ok, txt = await transfer_inventory_units(A, B, limited, 3)
        check("передача 3 прошла", ok and txt == "")
        check("B получил 3, все с флагом", await row(B, limited) == (3, 3))
        check("A: 2 шт., купленных 2 (триггер)", await row(A, limited) == (2, 2))

        print("\n2. Отказ: B (3 из 5) не вмещает ещё 3, A докупил до 5 и пробует через экран передачи")
        await add_inventory_item(A, limited, 3, from_shop=True)
        check("A докупил: 5 из 5", await row(A, limited) == (5, 5))
        before_money = (await get_user(A))["nordmarks"]
        st = FakeState({"item_id": limited, "item_name": "__smoke311_limited__",
                        "amount": 3, "target_id": B})
        msg = FakeMessage(text="", user_id=A)
        await inv_transfer_message(msg, st)
        check("отказ содержит «6 из 5»", "превышен лимит магазинного товара: 6 из 5" in _texts(msg))
        check("A не потерял 3 шт. (5, 5)", await row(A, limited) == (5, 5))
        check("B не изменился (3, 3)", await row(B, limited) == (3, 3))
        check("деньги не изменились", (await get_user(A))["nordmarks"] == before_money)
        check("состояние FSM сброшено", st._state is None)

        print("\n3. Передача в пределах лимита: A -> C, 2 шт.")
        ok, txt = await transfer_inventory_units(A, C, limited, 2)
        check("передача 2 прошла", ok)
        check("C получил 2, с флагом", await row(C, limited) == (2, 2))
        check("A: 3 шт., купленных 3", await row(A, limited) == (3, 3))

        print("\n4. Добытое передаётся без флага и не трогает лимит")
        await add_inventory_item(H, limited, 4)
        ok, _ = await transfer_inventory_units(H, B, limited, 4)
        check("добытые 4 переданы", ok)
        check("B: 7 шт., купленных по-прежнему 3", await row(B, limited) == (7, 3))
        check("лимит B: 3 из 5", await shop_limit_status(B, limited) == (3, 5))

        print("\n5. Лимит 0 — без ограничения")
        await add_inventory_item(A, free, 5, from_shop=True)
        ok, txt = await transfer_inventory_units(A, B, free, 5)
        check("передача 5 без лимита прошла", ok and txt == "")
        check("B получил 5 купленных (без лимита)", await row(B, free) == (5, 5))

        print("\n6. Самопередача — no-op, флаг сохраняется")
        ok, _ = await transfer_inventory_units(B, B, limited, 2)
        check("самопередача ok", ok)
        check("B не потерял флаг (7, 3)", await row(B, limited) == (7, 3))

        print("\n7. Рынок: S выставляет 3 купленных (флаг переходит в лот)")
        await add_inventory_item(S, limited, 3, from_shop=True)
        inv = await get_inventory_item(S, limited)
        purchased = shop_units_leaving(inv["quantity"], inv["shop_qty"], 3)
        check("доля купленных в лоте = 3", purchased == 3)
        await remove_inventory_item(S, limited, 3)
        offer_id = await place_item_offer(S, limited, 300, qty=3, shop_qty=purchased)
        offer = await get_item_offer(offer_id)
        check("в лоте shop_qty = 3", offer["shop_qty"] == 3)
        check("у S ничего не осталось", await row(S, limited) == (0, 0))

        print("\n8. Покупатель M (3 из 5) не может купить лот на 3 купленных")
        await add_inventory_item(M, limited, 3, from_shop=True)
        await add_nordmarks(M, 1000, "smoke_311", "тест")
        m_money = (await get_user(M))["nordmarks"]
        s_money = (await get_user(S))["nordmarks"]
        cb = FakeCallback(M, f"itembuy:{offer_id}")
        await item_buy(cb)
        check("отказ содержит «6 из 5»", "превышен лимит магазинного товара: 6 из 5" in _texts(cb.message))
        check("деньги покупателя не списаны", (await get_user(M))["nordmarks"] == m_money)
        check("деньги продавцу не начислены", (await get_user(S))["nordmarks"] == s_money)
        check("лот остался на витрине", await get_item_offer(offer_id) is not None)
        check("у M без изменений (3, 3)", await row(M, limited) == (3, 3))

        print("\n9. Покупатель M2 без купленных берёт лот — флаг переходит")
        await add_nordmarks(M2, 1000, "smoke_311", "тест")
        cb2 = FakeCallback(M2, f"itembuy:{offer_id}")
        await item_buy(cb2)
        check("M2 получил 3 шт., все купленные", await row(M2, limited) == (3, 3))
        check("лот снят с витрины", await get_item_offer(offer_id) is None)
        check("продавцу начислено", (await get_user(S))["nordmarks"] > s_money)

        print("\n10. Лот без купленных (добытые) не добавляет флаг")
        await add_inventory_item(S, limited, 2)
        inv = await get_inventory_item(S, limited)
        purchased = shop_units_leaving(inv["quantity"], inv["shop_qty"], 2)
        await remove_inventory_item(S, limited, 2)
        offer2 = await place_item_offer(S, limited, 200, qty=2, shop_qty=purchased)
        check("лот из добытых: shop_qty = 0", (await get_item_offer(offer2))["shop_qty"] == 0)
        await item_buy(FakeCallback(M2, f"itembuy:{offer2}"))
        check("M2 получил 2 добытых, купленные не выросли (3, 3) -> (5, 3)",
              await row(M2, limited) == (5, 3))
    finally:
        await close_db()
    print(f"\nИТОГО: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
