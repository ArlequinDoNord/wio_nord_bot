# -*- coding: utf-8 -*-
"""Smoke 305 — после сохранения в «Хранилище» админ возвращается на карточку товара.

1. Правка значения (edit_item_value) → экран с карточкой (edit_item:<id>, storage:purge:<id>),
   итог сверху, состояние сброшено.
2. Тумблер рынка (field:market_ok) правит меню «Что изменить?» → карточка, без «голого» сообщения.
3. «Назад» в меню «Что изменить?» ведёт к карточке (storage:item:<id>).
4. Сохранение без item_id в состоянии → «Товар не найден» с кнопкой в Хранилище.
5. Несуществующий товар → карточка-заглушка с кнопкой в Хранилище.
6. Возврат в магазин (storage_restock_amount) → итог и карточка с остатком.
"""
import asyncio
import os
import sys
from types import SimpleNamespace

_TEST_DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_test_smoke305.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class FakeMessage:
    def __init__(self, text="", user_id=1):
        self.text = text
        self.photo = None
        self.from_user = SimpleNamespace(id=user_id, username=f"u{user_id}",
                                         full_name=f"User {user_id}")
        self.chat = SimpleNamespace(id=user_id)
        self.sent = []

    async def answer(self, *a, **kw):
        self.sent.append((a, kw))

    async def answer_photo(self, *a, **kw):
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
    def __init__(self):
        self._state = None
        self._data = {}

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
    return " ".join(str(a[0]) for a, _kw in msg.sent if a)


def _kb_callbacks(msg):
    out = []
    for _a, kw in msg.sent:
        markup = kw.get("reply_markup")
        if markup:
            for row in markup.inline_keyboard:
                out.extend(b.callback_data or "" for b in row)
    return out


async def run():
    from database.db import init_db, close_db, add_item, get_item, get_db
    from bot.handlers import admin as adm

    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"  OK  {name}")
        else:
            failed += 1
            print(f"  FAIL: {name}")

    import database.db as dbmod
    real_sources = dbmod.get_item_sources

    async def _no_sources(_item_id):
        return []

    dbmod.get_item_sources = _no_sources
    await init_db()
    try:
        ADMIN = 9993050
        conn = await get_db()
        await conn.execute("INSERT INTO user_roles (telegram_id, role) VALUES (?, 'super_admin')",
                           (ADMIN,))
        await conn.commit()

        item_id = await add_item(name="__smoke305_item__", description="", price=10,
                                 sell_price=5, rarity=1, category="special", stock=5,
                                 added_by=0)

        print("\n1. Правка значения -> карточка товара")
        st = FakeState()
        await st.set_state(adm.AdminEditItem.value)
        await st.update_data(item_id=item_id, field="price")
        msg = FakeMessage(text="777", user_id=ADMIN)
        await adm.edit_item_value(msg, st)
        check("цена записана", (await get_item(item_id))["price"] == 777)
        cbs = _kb_callbacks(msg)
        check("итог сохранения показан", "✅ Изменения сохранены." in _texts(msg))
        check("карточка: кнопка редактирования", f"edit_item:{item_id}" in cbs)
        check("карточка: кнопка удаления", f"storage:purge:{item_id}" in cbs)
        check("карточка: кнопка к категориям", "storage:cats" in cbs)
        check("карточка: кнопка в Хранилище", "admin:storage" in cbs)
        check("карточка показывает новую цену", "Цена: 777" in _texts(msg))
        check("состояние сброшено после карточки", st._state is None and not st._data)

        print("\n2. Тумблер рынка - карточка вместо голого сообщения")
        st = FakeState()
        await st.set_state(adm.AdminEditItem.field)
        await st.update_data(item_id=item_id)
        cb = FakeCallback(ADMIN, "field:market_ok")
        await adm.edit_item_field_market_toggle(cb, st)
        check("рынок переключён", (await get_item(item_id))["market_ok"] == 1)
        cbs = _kb_callbacks(cb.message)
        check("карточка с edit_item в экране рынка", f"edit_item:{item_id}" in cbs)
        check("итог рынка показан", "🏪 Рынок → можно продавать" in _texts(cb.message))
        check("состояние сброшено", st._state is None)

        print("\n3. «Назад» в меню «Что изменить?» - карточка")
        cb = FakeCallback(ADMIN, f"edit_item:{item_id}")
        await adm.edit_item_pick(cb, FakeState())
        check("назад ведёт на storage:item:<id>", f"storage:item:{item_id}" in _kb_callbacks(cb.message))
        check("старого shop_admin:edit назад нет", "shop_admin:edit" not in _kb_callbacks(cb.message))

        print("\n4. Нет item_id в состоянии - «Товар не найден» с кнопкой")
        cb = FakeCallback(ADMIN, "field:market_ok")
        await adm.edit_item_field_market_toggle(cb, FakeState())
        check("сообщение «Товар не найден»", "Товар не найден" in _texts(cb.message))
        check("кнопка в Хранилище", "admin:storage" in _kb_callbacks(cb.message))

        print("\n5. Несуществующий товар - заглушка карточки с кнопкой")
        msg = FakeMessage(text="x", user_id=ADMIN)
        await adm.render_item_card(msg, 999999, edit=False)
        check("текст «Предмет не найден»", "Предмет не найден" in _texts(msg))
        check("кнопка в Хранилище", _kb_callbacks(msg) == ["admin:storage"])

        print("\n6. Экран storage:item (обёртка) содержит карточку")
        cb = FakeCallback(ADMIN, f"storage:item:{item_id}")
        await adm.storage_item(cb, FakeState())
        check("обёртка правит экран карточкой", f"edit_item:{item_id}" in _kb_callbacks(cb.message))

        print("\n7. Возврат в магазин - итог и карточка с остатком")
        await conn.execute("UPDATE items SET is_available = 0, stock = 0 WHERE id = ?", (item_id,))
        await conn.commit()
        st = FakeState()
        await st.set_state(adm.AdminStorageRestock.amount)
        await st.update_data(storage_item_id=item_id)
        msg = FakeMessage(text="12", user_id=ADMIN)
        await adm.storage_restock_amount(msg, st)
        check("остаток 12 записан", (await get_item(item_id))["stock"] == 12)
        check("итог возврата показан", "возвращён в магазин" in _texts(msg))
        check("карточка после возврата", f"edit_item:{item_id}" in _kb_callbacks(msg))
        check("состояние сброшено", st._state is None)
    finally:
        dbmod.get_item_sources = real_sources
        await close_db()

    print(f"\nИТОГО: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
