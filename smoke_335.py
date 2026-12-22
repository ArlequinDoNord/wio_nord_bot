"""Smoke v0.50.1: С„РµР№РµСЂРІРµСЂРє РЅР° РіР»Р°РІРЅРѕР№ РєР°СЂС‚РёРЅРєРµ РіРѕСЂРѕРґР° Рё РїСЂРёРѕСЂРёС‚РµС‚ РіРѕСЂРѕРґСЃРєРёС… РєР°СЂС‚РёРЅРѕРє.

РџСЂРѕРІРµСЂСЏРµС‚:
1. Р¤РµР№РµСЂРІРµСЂРє СЃРѕС…СЂР°РЅСЏРµС‚СЃСЏ, С‡РёС‚Р°РµС‚СЃСЏ Рё РѕС‡РёС‰Р°РµС‚СЃСЏ (set/get_city_fireworks).
2. РћРєРЅРѕ: РґРѕ 31.12 23:59 РњРЎРљ РЅРµ РёРґС‘С‚; РІРЅСѓС‚СЂРё С‚СЂС‘С… С‡Р°СЃРѕРІ вЂ” РёРґС‘С‚; РїРѕСЃР»Рµ вЂ” РЅРµС‚.
3. _city_photo: С„РµР№РµСЂРІРµСЂРє РІ РѕРєРЅРµ вЂ” РІС‹С€Рµ РЅРѕРІРѕРіРѕРґРЅРµР№ РіРѕСЂРѕРґСЃРєРѕР№ РєР°СЂС‚РёРЅРєРё Рё РїСЂР°Р·РґРЅРёРєР° РљСЂСѓРіРѕРІРѕСЂРѕС‚Р°.
4. Р’РЅРµ РѕРєРЅР° С„РµР№РµСЂРІРµСЂРє РЅРµ РїРѕРєР°Р·С‹РІР°РµС‚СЃСЏ; РЅРѕРІРѕРіРѕРґРЅСЏСЏ РіРѕСЂРѕРґСЃРєР°СЏ РєР°СЂС‚РёРЅРєР° РїРѕРєР°Р·С‹РІР°РµС‚СЃСЏ РІРѕ РІСЂРµРјСЏ РёРІРµРЅС‚Р°.

Р—Р°РїСѓСЃРє: .venv\\Scripts\\python.exe smoke_335.py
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
    check("С„РµР№РµСЂРІРµСЂРє Р·Р°РїРёСЃР°РЅ", await db.get_city_fireworks() == "FW_FID")
    await db.set_city_fireworks(None)
    check("С„РµР№РµСЂРІРµСЂРє РѕС‡РёС‰РµРЅ", await db.get_city_fireworks() is None)

    orig_fw = config.FIREWORKS_START
    orig_hours = config.FIREWORKS_DURATION_HOURS
    orig_ny_start = config.NEWYEAR_EVENT_START
    orig_ny_end = config.NEWYEAR_EVENT_END
    orig_fire_visible = db.fire_event_visible
    try:
        config.FIREWORKS_START = (2099, 12, 31, 23, 59)
        config.FIREWORKS_DURATION_HOURS = 3
        check("РґРѕ 31.12 23:59 РѕРєРЅРѕ РЅРµ РёРґС‘С‚", db.fireworks_active() is False)

        config.FIREWORKS_START = (2020, 1, 1, 0, 0)
        config.FIREWORKS_DURATION_HOURS = 1000000
        check("РІРЅСѓС‚СЂРё РѕРєРЅР° С„РµР№РµСЂРІРµСЂРє РёРґС‘С‚", db.fireworks_active() is True)

        config.FIREWORKS_START = (2020, 1, 1, 0, 0)
        config.FIREWORKS_DURATION_HOURS = 0
        check("РїРѕСЃР»Рµ РѕРєРЅР° С„РµР№РµСЂРІРµСЂРє РЅРµ РёРґС‘С‚", db.fireworks_active() is False)

        await db.set_city_newyear_photo("NY_CITY")
        config.NEWYEAR_EVENT_START = (2020, 1, 1, 0, 0)
        config.NEWYEAR_EVENT_END = (2099, 1, 11, 0, 0)
        db.fire_event_visible = lambda: True
        await db.set_city_fireworks("FW_FID")

        config.FIREWORKS_START = (2020, 1, 1, 0, 0)
        config.FIREWORKS_DURATION_HOURS = 1000000
        check("С„РµР№РµСЂРІРµСЂРє РІ РѕРєРЅРµ вЂ” РІС‹С€Рµ РЅРѕРІРѕРіРѕРґРЅРµР№ Рё РїСЂР°Р·РґРЅРёС‡РЅРѕР№",
              await st._city_photo() == "FW_FID")

        config.FIREWORKS_START = (2099, 12, 31, 23, 59)
        config.FIREWORKS_DURATION_HOURS = 3
        check("РІРЅРµ РѕРєРЅР° вЂ” РЅРѕРІРѕРіРѕРґРЅСЏСЏ РіРѕСЂРѕРґСЃРєР°СЏ РєР°СЂС‚РёРЅРєР°",
              await st._city_photo() == "NY_CITY")

        config.NEWYEAR_EVENT_START = (2099, 12, 31, 23, 0)
        config.NEWYEAR_EVENT_END = (2100, 1, 11, 0, 0)
        db.fire_event_visible = lambda: False
        check("РёРІРµРЅС‚ Рё РїСЂР°Р·РґРЅРёРє РЅРµ РёРґСѓС‚ вЂ” РѕР±С‹С‡РЅР°СЏ РєР°СЂС‚РёРЅРєР° РђСЂРєС…РѕР»СЊРјР°",
              not isinstance(await st._city_photo(), str))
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
