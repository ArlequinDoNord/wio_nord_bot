"""Smoke v0.44.7: выдача награды нескольким пилотам из админки.

Проверяет:
1. Пилоты добавляются в список получателей, повтор не дублируется.
2. На экране списка есть «➕ Выбрать ещё одного» и «🎖 Выбрать награду».
3. Список без получателей не даёт кнопку «🎖 Выбрать награду».

Запуск: .venv\\Scripts\\python.exe smoke_269.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke269.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))


class _Msg:
    def __init__(self):
        self.sent = []

    async def answer(self, text, reply_markup=None, **kw):
        self.sent.append((text, reply_markup))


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


def _callbacks(markup):
    return [b.callback_data for row in markup.inline_keyboard for b in row]


async def run():
    from bot.handlers import admin as A

    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    st = _State()
    msg = _Msg()
    await A._grant_add_target(msg, st, {"user_id": 1, "first_name": "Иван"})
    await A._grant_add_target(msg, st, {"user_id": 2, "first_name": "Пётр"})
    await A._grant_add_target(msg, st, {"user_id": 1, "first_name": "Иван"})
    targets = st.data.get("targets") or []
    check("два уникальных получателя", [t["id"] for t in targets] == [1, 2])

    cbs = _callbacks(msg.sent[-1][1])
    check("кнопка «Выбрать ещё одного»", "aw:grant_add" in cbs)
    check("кнопка «Выбрать награду» при получателях", "aw:grant_next" in cbs)

    msg2 = _Msg()
    await A._grant_targets_screen(msg2, [])
    check("пустой список — без «Выбрать награду»", "aw:grant_next" not in _callbacks(msg2.sent[0][1]))

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
