"""Smoke v0.55.1: оповещение о старте зимнего ивента и текст магистра при первой гибели в кубе.

Проверяет:
1. Текст оповещения в общий чат: начало «С Ночью Перехода, пилоты!», Год Сумеречного Ворона.
2. notify_newyear_start отправляет один раз (ключ settings newyear_start_announced); повтор — False.
3. Если чат не настроен (notify вернул False), ключ не ставится и оповещение уйдёт позже.
4. Текст магистра (cube.knights.intro) есть в ru и en, с именем магистра и строкой про оплот.

Запуск: .venv\\Scripts\\python.exe smoke_371.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke371.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


async def run():
    import database.db as db
    from utils import notify
    from utils.localization import STRINGS

    await db.init_db()
    passed = 0
    failed = 0

    def check(name, cond, extra=""):
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"  OK   {name}")
        else:
            failed += 1
            print(f"  FAIL {name} {extra}")

    calls = []
    real_notify = notify.notify

    async def fake_notify(bot, text, user_id=None):
        calls.append(text)
        return fake_notify.result

    notify.notify = fake_notify
    try:
        print("1. Текст оповещения")
        text = notify.newyear_start_text()
        check("начинается с приветствия", text.startswith("❄️ С Ночью Перехода, пилоты!"))
        check("Год Сумеречного Ворона", "Год Сумеречного Ворона" in text)

        print("2. Однократная отправка")
        fake_notify.result = True
        check("первая отправка — True", await notify.notify_newyear_start(None) is True)
        check("повтор — False", await notify.notify_newyear_start(None) is False)
        check("текст отправлен один раз", len(calls) == 1 and calls[0] == text)

        print("3. Чат не настроен")
        await db.set_setting(notify.NEWYEAR_START_SETTING_KEY, "")
        fake_notify.result = False
        check("без чата — False", await notify.notify_newyear_start(None) is False)
        check("ключ не поставлен", not await db.get_setting(notify.NEWYEAR_START_SETTING_KEY))
        fake_notify.result = True
        check("позже уходит", await notify.notify_newyear_start(None) is True)

        print("4. Текст магистра")
        ru = STRINGS["cube.knights.intro"]["ru"]
        en = STRINGS["cube.knights.intro"]["en"]
        check("ru: магистр назван", "Бернхард Айзенвард" in ru and "Магистр Ордена Рыцарей Покрова" in ru)
        check("ru: строка про оплот", "«Походный оплот РП»" in ru)
        check("en: магистр назван", "Bernhard Eisenward" in en)
        check("en: строка про оплот", "Field Bastion of the Cover" in en)
    finally:
        notify.notify = real_notify
        await db.close_db()

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
