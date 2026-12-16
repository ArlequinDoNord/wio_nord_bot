# -*- coding: utf-8 -*-
"""Smoke 309 — таблица занятых ролей в «Управление ролями» и снятие по нажатию.

1. Экран показывает таблицу: роль — игрок для каждой занятой роли.
2. На каждую снимаемую роль есть кнопка rolrev:{uid}:{role}.
3. Нажатие на роль открывает подтверждение; «Да» снимает роль из user_roles и перерисовывает экран без неё; «Отмена» ничего не меняет.
4. Роль «Хранитель» (super_admin) не снимается из таблицы.

Прогон: .\\.venv\\Scripts\\python.exe smoke_309.py
"""
import asyncio
import os
import sys
from types import SimpleNamespace

_TEST_DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_test_smoke309.db")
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
    def __init__(self):
        self.sent = []
        self.edited = []

    async def answer(self, text=None, *a, **kw):
        self.sent.append((text, kw))
        return self

    async def edit_text(self, text=None, *a, **kw):
        self.edited.append((text, kw))
        return self


class FakeBot:
    async def send_message(self, *a, **kw):
        return None


class FakeCallback:
    def __init__(self, user_id, data):
        self.from_user = SimpleNamespace(id=user_id, username=None, full_name="x")
        self.message = FakeMessage()
        self.data = data
        self.bot = FakeBot()
        self.alerts = []

    async def answer(self, text=None, show_alert=False, *a, **kw):
        self.alerts.append((text, show_alert))
        return True


class FakeState:
    async def set_state(self, *a, **kw):
        return None

    async def clear(self):
        return None


def _buttons(markup):
    return [b.callback_data for row in markup.inline_keyboard for b in row]


async def run():
    from database.db import init_db, close_db, get_db, add_user, get_user_db_roles
    from bot.handlers.admin import _roles_overview, roles_revoke_ask, roles_revoke_confirmed

    await init_db()
    try:
        conn = await get_db()
        ADMIN, U1, U2 = 1901, 1902, 1903
        await add_user(ADMIN, "admin309", "Хранитель", "")
        await add_user(U1, "pilot309a", "Иван", "")
        await add_user(U2, "pilot309b", "Пётр", "")
        await conn.execute("INSERT INTO user_roles (telegram_id, role) VALUES (?, 'super_admin')", (ADMIN,))
        await conn.execute("INSERT INTO user_roles (telegram_id, role) VALUES (?, 'journalist')", (U1,))
        await conn.execute("INSERT INTO user_roles (telegram_id, role) VALUES (?, 'moderator')", (U2,))
        await conn.commit()

        print("\n1. Таблица занятых ролей")
        text, markup = await _roles_overview(ADMIN)
        check("в тексте есть заголовок таблицы", "УПРАВЛЕНИЕ РОЛЯМИ" in text)
        from utils.permissions import role_label
        check("в таблице есть Иван с ролью журналиста",
              f"• {role_label('journalist')} — Иван" in text)
        check("в таблице есть Пётр", "Пётр" in text)
        btns = _buttons(markup)
        check("кнопка снятия для Ивана", f"rolrev:{U1}:journalist" in btns)
        check("кнопка снятия для Петра", f"rolrev:{U2}:moderator" in btns)
        check("«Хранитель» без кнопки снятия", not any(b.endswith(":super_admin") for b in btns))
        check("есть кнопка выдачи пилоту", "rolrev:pick" in btns)

        print("\n2. Снятие: сначала подтверждение, потом действие")
        cb = FakeCallback(ADMIN, f"rolrev:{U1}:journalist")
        await roles_revoke_ask(cb, FakeState())
        check("до подтверждения роль на месте", "journalist" in await get_user_db_roles(U1))
        check("показан экран подтверждения с «Да»",
              bool(cb.message.edited) and f"roldo:{U1}:journalist" in _buttons(cb.message.edited[-1][1]["reply_markup"]))
        check("на экране подтверждения есть «Отмена»",
              "rolrev:list" in _buttons(cb.message.edited[-1][1]["reply_markup"]))

        cb_no = FakeCallback(ADMIN, "rolrev:list")
        await roles_revoke_ask(cb_no, FakeState())
        check("«Отмена» не снимает роль", "journalist" in await get_user_db_roles(U1))

        cb_ok = FakeCallback(ADMIN, f"roldo:{U1}:journalist")
        await roles_revoke_confirmed(cb_ok, FakeState())
        check("после «Да» роль журналиста у Ивана снята", "journalist" not in await get_user_db_roles(U1))
        check("роль Петра не тронута", "moderator" in await get_user_db_roles(U2))
        check("пилот получил подтверждение", any(a[0] and a[0].startswith("✅") for a in cb_ok.alerts))
        check("экран перерисован без снятой роли",
              bool(cb_ok.message.edited) and f"rolrev:{U1}:journalist" not in _buttons(cb_ok.message.edited[-1][1]["reply_markup"]))

        print("\n3. Защита «Хранителя»")
        cb2 = FakeCallback(ADMIN, f"rolrev:{ADMIN}:super_admin")
        await roles_revoke_ask(cb2, FakeState())
        cb3 = FakeCallback(ADMIN, f"roldo:{ADMIN}:super_admin")
        await roles_revoke_confirmed(cb3, FakeState())
        check("«Хранитель» не снят", "super_admin" in await get_user_db_roles(ADMIN))
        check("пилот видит отказ", any(a[1] for a in cb3.alerts))
    finally:
        await close_db()


if __name__ == "__main__":
    asyncio.run(run())
    print(f"\nИТОГ: {passed} passed, {failed} failed")
    sys.exit(1 if failed else 0)
