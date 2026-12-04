"""Smoke v0.44.5: кнопки «Пропустить» и «Отменить создание» в шагах создания.

Проверяет:
1. Клавиатура шага создания: «Пропустить» (create:skip) и «Отменить создание» (create:cancel).
2. create:cancel сбрасывает состояние FSM.
3. create:skip отправляет шагу ответ «-» через диспетчер (шаг получает пропуск).
4. Шаг картинки статуи: необязательный показывает кнопки, обязательный — нет; «-» принимается как пропуск.

Запуск: .venv\\Scripts\\python.exe smoke_267.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke267.db")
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


def _callbacks(markup):
    return [b.callback_data for row in (markup.inline_keyboard if markup else []) for b in row]


async def run():
    from bot.handlers.create_skip import create_step_keyboard
    import bot.handlers.create_skip as CS
    from bot.handlers import park as P

    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    kb = _callbacks(create_step_keyboard())
    check("кнопка «Пропустить»", "create:skip" in kb)
    check("кнопка «Отменить создание»", "create:cancel" in kb)

    class _FakeUser:
        id = 448001

    class _FakeCallback:
        def __init__(self):
            self.from_user = _FakeUser()
            self.message = _Msg()
            self.bot = None
            self.answered = False

        async def answer(self, *a, **k):
            self.answered = True

    class _FakeState:
        def __init__(self):
            self.cleared = False

        async def clear(self):
            self.cleared = True

    cb = _FakeCallback()
    st = _FakeState()
    await CS.create_cancel(cb, st)
    check("отмена сбрасывает состояние", st.cleared)
    check("отмена сообщает пользователю", cb.message.sent and "отменено" in cb.message.sent[0][0])

    got = []

    class _FakeDispatcher:
        async def feed_update(self, bot, update, **kw):
            got.append(update.message.text)

    CS.set_dispatcher(_FakeDispatcher())
    from datetime import datetime
    from aiogram.types import Message as TgMessage, Chat, User
    cb2 = _FakeCallback()
    cb2.message = TgMessage(message_id=1, date=datetime.now(), chat=Chat(id=1, type="private"),
                            from_user=User(id=448001, is_bot=False, first_name="a"), text="шаг")
    await CS.create_skip(cb2)
    check("пропуск отправляет шагу «-»", got == ["-"])
    CS.set_dispatcher(None)

    msg = _Msg()
    await P._ask_statue_image(msg, "dawn")
    check("статуя: необязательный шаг показывает «Пропустить»",
          "create:skip" in _callbacks(msg.sent[0][1]))
    msg2 = _Msg()
    await P._ask_statue_image(msg2, "day", required=True)
    check("статуя: обязательный шаг без «Пропустить»",
          "create:skip" not in _callbacks(msg2.sent[0][1]))

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
