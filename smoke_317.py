"""Smoke 317: выдача награды/достижения — «Отмена» в выборе пилота.

Проверяет (состояние FSM и callback-цели кнопок, без вызовов Telegram):
a) «Отмена» на первом экране выбора пилота (получателей ещё нет) ведёт в меню наград
   (admin:awards), а не в общее админ-меню (admin:menu). То же на пагинации пикера.
b) Выбран пилот A → «Выбрать ещё одного» → «Отмена»: возврат к списку получателей
   (aw:grant_back), список A сохранён, действие «Выбрать награду» (aw:grant_next) доступно,
   и оно открывает выбор награды/достижения с тем же списком.
c) Несколько выбранных (A, B) → добавление третьего → «Отмена»: список из двух на месте,
   отмена не сбрасывает FSM, после неё пикер добавления снова ведёт в aw:grant_back.

Запуск: .venv\\Scripts\\python.exe smoke_317.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke317.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448317"

sys.path.insert(0, os.path.dirname(__file__))

ADMIN = 448317
PILOT_A = 317001
PILOT_B = 317002
PILOT_C = 317003


class _Msg:
    def __init__(self):
        self.sent = []

    async def answer(self, text=None, reply_markup=None, **kw):
        self.sent.append((text, reply_markup))

    async def edit_text(self, text=None, reply_markup=None, **kw):
        self.sent.append((text, reply_markup))

    async def edit_reply_markup(self, reply_markup=None, **kw):
        raise RuntimeError("smoke: сообщение не редактируем, уходим в answer()")


class _Cb:
    def __init__(self, data, user_id=ADMIN):
        self.data = data
        self.from_user = type("U", (), {"id": user_id})()
        self.message = _Msg()

    async def answer(self, *a, **kw):
        return True


class _State:
    def __init__(self):
        self.data = {}
        self.state = None

    async def get_data(self):
        return dict(self.data)

    async def update_data(self, **kw):
        self.data.update(kw)

    async def set_state(self, s):
        self.state = s

    async def clear(self):
        self.data.clear()
        self.state = None


def _callbacks(markup):
    return [b.callback_data for row in markup.inline_keyboard for b in row]


def _cancel_of(markup):
    for row in markup.inline_keyboard:
        for b in row:
            if "Отмена" in b.text:
                return b.callback_data
    return None


def _last_markup(cb):
    for text, markup in reversed(cb.message.sent):
        if markup is not None:
            return markup
    return None


async def run():
    from database.db import init_db, close_db, add_user
    from bot.handlers import admin as A

    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"  OK  {name}")
        else:
            failed += 1
            print(f"  FAIL: {name}")

    await init_db()
    try:
        await add_user(ADMIN, "admin317", "Админ", "")
        await add_user(PILOT_A, "pilot_a", "Альфа", "")
        await add_user(PILOT_B, "pilot_b", "Бета", "")
        await add_user(PILOT_C, "pilot_c", "Гамма", "")

        print("\na) Первый экран выбора пилота")
        st = _State()
        cb = _Cb("aw:grant")
        await A.award_grant_target(cb, st)
        picker = _last_markup(cb)
        check("выбор пилота открыт", picker is not None)
        check("«Отмена» → меню наград (admin:awards)", _cancel_of(picker) == "admin:awards")
        check("«Отмена» не ведёт в общее меню", _cancel_of(picker) != "admin:menu")
        check("получателей ещё нет", st.data.get("targets") == [])

        cb_pg = _Cb(f"pickuser:awgrant:page:1")
        await A.pickuser_cb(cb_pg, st)
        check("пагинация без получателей: «Отмена» → admin:awards",
              _cancel_of(_last_markup(cb_pg)) == "admin:awards")

        print("\nb) Один выбранный пилот → «Выбрать ещё одного» → «Отмена»")
        await A.pickuser_cb(_Cb(f"pickuser:awgrant:{PILOT_A}"), st)
        ids = [t["id"] for t in st.data.get("targets") or []]
        check("пилот A добавлен", ids == [PILOT_A])

        cb_add = _Cb("aw:grant_add")
        await A.award_grant_add_more(cb_add, st)
        check("добавление: «Отмена» → aw:grant_back (не admin:menu)",
              _cancel_of(_last_markup(cb_add)) == "aw:grant_back")

        cb_back = _Cb("aw:grant_back")
        await A.award_grant_back(cb_back, st)
        ids = [t["id"] for t in st.data.get("targets") or []]
        check("после отмены список сохранён: [A]", ids == [PILOT_A])
        back_markup = _last_markup(cb_back)
        back_cbs = _callbacks(back_markup)
        check("после отмены: «Выбрать награду» доступна (aw:grant_next)", "aw:grant_next" in back_cbs)
        check("после отмены: «Выбрать ещё одного» доступна", "aw:grant_add" in back_cbs)
        check("после отмены: «Отмена» → admin:awards", _cancel_of(back_markup) == "admin:awards")
        check("текст списка содержит A",
              "Альфа" in (cb_back.message.sent[-1][0] or ""))

        cb_next = _Cb("aw:grant_next")
        await A.award_grant_next(cb_next, st)
        kind_cbs = _callbacks(_last_markup(cb_next))
        check("«Выбрать награду» открывает выбор награды/достижения",
              "aw_kind:reg" in kind_cbs and "aw_kind:ach" in kind_cbs)
        check("список получателей не изменился после перехода", st.data.get("targets") and
              [t["id"] for t in st.data["targets"]] == [PILOT_A])

        print("\nc) Два выбранных (A, B) → третий → «Отмена»")
        st2 = _State()
        await A.award_grant_target(_Cb("aw:grant"), st2)
        await A.pickuser_cb(_Cb(f"pickuser:awgrant:{PILOT_A}"), st2)
        await A.pickuser_cb(_Cb(f"pickuser:awgrant:{PILOT_B}"), st2)
        check("выбрано двое", [t["id"] for t in st2.data["targets"]] == [PILOT_A, PILOT_B])

        cb_add2 = _Cb("aw:grant_add")
        await A.award_grant_add_more(cb_add2, st2)
        cb_pg2 = _Cb("pickuser:awgrant:page:1")
        await A.pickuser_cb(cb_pg2, st2)
        check("пагинация при выбранных: «Отмена» → aw:grant_back",
              _cancel_of(_last_markup(cb_pg2)) == "aw:grant_back")

        cb_back2 = _Cb("aw:grant_back")
        await A.award_grant_back(cb_back2, st2)
        check("отмена третьего: список из двух на месте",
              [t["id"] for t in st2.data["targets"]] == [PILOT_A, PILOT_B])
        check("кнопка «Выбрать награду» со списком из двух",
              "aw:grant_next" in _callbacks(_last_markup(cb_back2)))
        check("после отмены не выбран лишний пилот",
              PILOT_C not in [t["id"] for t in st2.data["targets"]])

        print(f"\nPASSED: {passed}   FAILED: {failed}")
        return failed == 0
    finally:
        await close_db()


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
