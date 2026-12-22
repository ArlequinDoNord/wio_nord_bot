"""Smoke v0.50.1: фейерверк на главной картинке города и приоритет городских картинок.

Проверяет:
1. Фейерверк сохраняется, читается и очищается (set/get_city_fireworks).
2. Окно: до 31.12 23:59 МСК не идёт; внутри трёх часов — идёт; после — нет.
3. _city_photo: фейерверк в окне — выше новогодней городской картинки и праздника Круговорота.
4. Вне окна фейерверк не показывается; новогодняя городская картинка показывается во время ивента.

Запуск: .venv\\Scripts\\python.exe smoke_335.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke335.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    import config
    import database.db as db
    from bot.handlers import start as st

    await db.init_db()
    passed = 0
    failed = 0

    def check(name, cond, extra=""):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name} {extra}")

    await db.set_city_fireworks("FW_FID")
    check("фейерверк-фото записан", await db.get_city_fireworks() == ("photo", "FW_FID"))
    await db.set_city_fireworks("GIF_FID", kind="animation")
    check("фейерверк-гифка записана", await db.get_city_fireworks() == ("animation", "GIF_FID"))
    await db.set_city_fireworks(None)
    check("фейерверк очищен", await db.get_city_fireworks() is None)

    orig_fw = config.FIREWORKS_START
    orig_hours = config.FIREWORKS_DURATION_HOURS
    orig_ny_start = config.NEWYEAR_EVENT_START
    orig_ny_end = config.NEWYEAR_EVENT_END
    orig_fire_visible = db.fire_event_visible
    try:
        config.FIREWORKS_START = (2099, 12, 31, 23, 59)
        config.FIREWORKS_DURATION_HOURS = 3
        check("до 31.12 23:59 окно не идёт", db.fireworks_active() is False)

        config.FIREWORKS_START = (2020, 1, 1, 0, 0)
        config.FIREWORKS_DURATION_HOURS = 1000000
        check("внутри окна фейерверк идёт", db.fireworks_active() is True)

        config.FIREWORKS_START = (2020, 1, 1, 0, 0)
        config.FIREWORKS_DURATION_HOURS = 0
        check("после окна фейерверк не идёт", db.fireworks_active() is False)

        await db.set_city_newyear_photo("NY_CITY")
        config.NEWYEAR_EVENT_START = (2020, 1, 1, 0, 0)
        config.NEWYEAR_EVENT_END = (2099, 1, 11, 0, 0)
        db.fire_event_visible = lambda: True
        await db.set_city_fireworks("FW_FID")

        config.FIREWORKS_START = (2020, 1, 1, 0, 0)
        config.FIREWORKS_DURATION_HOURS = 1000000
        check("фейерверк в окне — выше новогодней и праздничной",
              await st._city_photo() == "FW_FID")

        config.FIREWORKS_START = (2099, 12, 31, 23, 59)
        config.FIREWORKS_DURATION_HOURS = 3
        check("вне окна — новогодняя городская картинка",
              await st._city_photo() == "NY_CITY")

        config.NEWYEAR_EVENT_START = (2099, 12, 31, 23, 0)
        config.NEWYEAR_EVENT_END = (2100, 1, 11, 0, 0)
        db.fire_event_visible = lambda: False
        check("ивент и праздник не идут — обычная картинка Аркхольма",
              not isinstance(await st._city_photo(), str))

        await db.set_city_fireworks("GIF_FID", kind="animation")
        config.FIREWORKS_START = (2020, 1, 1, 0, 0)
        config.FIREWORKS_DURATION_HOURS = 1000000
        check("гифка в окне — тип animation", await st._city_media() == ("animation", "GIF_FID"))

        config.FIREWORKS_START = (2020, 1, 1, 0, 0)
        config.FIREWORKS_DURATION_HOURS = 0
        config.NEWYEAR_EVENT_START = (2020, 1, 1, 0, 0)
        config.NEWYEAR_EVENT_END = (2099, 1, 11, 0, 0)
        check("после окна гифка уходит — праздничная картинка возвращается",
              await st._city_media() == ("photo", "NY_CITY"))
    finally:
        config.FIREWORKS_START = orig_fw
        config.FIREWORKS_DURATION_HOURS = orig_hours
        config.NEWYEAR_EVENT_START = orig_ny_start
        config.NEWYEAR_EVENT_END = orig_ny_end
        db.fire_event_visible = orig_fire_visible
        await db.set_city_newyear_photo(None)
        await db.set_city_fireworks(None)

    await db.close_db()
    print(f"\nSmoke 335: {passed} passed, {failed} failed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    try:
        asyncio.run(run())
    except SystemExit:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        from database.db import close_db
        asyncio.run(close_db())
        print(f"SMOKE ERROR: {e!r}")
        sys.exit(1)
