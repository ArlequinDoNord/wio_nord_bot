"""Smoke v0.50.0: Новогодний ивент — слоты картинок, окно дат, переключатель предпросмотра.

Проверяет:
1. Колонка locations.newyear_photo создаётся; слот пишется и очищается.
2. Окно ивента: до старта (31.12 23:00 МСК) — не идёт; внутри — идёт;
   с 11.01 00:00 МСК (конец не включается) — уже нет; рубильник выключен — нет.
3. Предпросмотр хранителя: до старта без предпросмотра не видно; с предпросмотром — видно.
4. Приоритет: новогодняя картинка выше праздничной Круговорота и обычного слота.
5. Городская картинка и картинки ларька (день/вечер): set/get/clear.
6. Переключатель «смотреть как пилот»: отключает предпросмотр у хранителя.
7. Обычный пилот предпросмотра не получает.

Запуск: .venv\\Scripts\\python.exe smoke_334.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke334.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    import config
    import database.db as db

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

    conn = await db.get_db()
    cur = await conn.execute("PRAGMA table_info(locations)")
    cols = [r['name'] for r in await cur.fetchall()]
    check("колонка locations.newyear_photo есть", "newyear_photo" in cols)

    cur = await conn.execute("SELECT id FROM locations LIMIT 1")
    row = await cur.fetchone()
    loc_id = row["id"] if row else None
    check("есть хотя бы одна локация", loc_id is not None)
    if loc_id is not None:
        ok = await db.update_location_newyear_photo(loc_id, "NY_FILE")
        check("слот записывается", ok is True)
        loc = await db.get_location(loc_id)
        check("слот читается из локации", loc["newyear_photo"] == "NY_FILE")
        await db.update_location_newyear_photo(loc_id, None)
        loc = await db.get_location(loc_id)
        check("слот очищается None", loc["newyear_photo"] is None)
    check("несуществующая локация — False", await db.update_location_newyear_photo(999999, "X") is False)

    orig_start = config.NEWYEAR_EVENT_START
    orig_end = config.NEWYEAR_EVENT_END
    try:
        config.NEWYEAR_EVENT_START = (2099, 12, 31, 23, 0)
        config.NEWYEAR_EVENT_END = (2100, 1, 11, 0, 0)
        check("до старта ивент не идёт", db.newyear_event_active() is False)
        check("до старта без предпросмотра не видно", db.newyear_event_visible(False) is False)
        check("до старта предпросмотр хранителю — видно", db.newyear_event_visible(True) is True)

        config.NEWYEAR_EVENT_START = (2020, 1, 1, 0, 0)
        config.NEWYEAR_EVENT_END = (2099, 1, 11, 0, 0)
        check("внутри окна ивент идёт", db.newyear_event_active() is True)
        check("внутри окна видно всем", db.newyear_event_visible(False) is True)

        config.NEWYEAR_EVENT_START = (2020, 1, 1, 0, 0)
        config.NEWYEAR_EVENT_END = (2020, 1, 2, 0, 0)
        check("после окна ивент не идёт", db.newyear_event_active() is False)

        config.NEWYEAR_EVENT_ENABLED = False
        config.NEWYEAR_EVENT_START = (2020, 1, 1, 0, 0)
        config.NEWYEAR_EVENT_END = (2099, 1, 11, 0, 0)
        check("рубильник выключен — ивент не идёт", db.newyear_event_active() is False)
    finally:
        config.NEWYEAR_EVENT_ENABLED = True
        config.NEWYEAR_EVENT_START = orig_start
        config.NEWYEAR_EVENT_END = orig_end

    config.NEWYEAR_EVENT_START = (2099, 12, 31, 23, 0)
    config.NEWYEAR_EVENT_END = (2100, 1, 11, 0, 0)
    stub = {"newyear_photo": "NY_FILE", "fire_photo": "FIRE_FILE",
            "season_photos": None, "photo_day": "NORMAL_FILE"}
    check("до старта обычная картинка (Огненное событие уже прошло)",
          db.location_photo_for_tod(stub, "summer", "day", newyear_preview=False) == "NORMAL_FILE")
    check("предпросмотр — новогодняя картинка приоритетнее",
          db.location_photo_for_tod(stub, "summer", "day", newyear_preview=True) == "NY_FILE")
    config.NEWYEAR_EVENT_START = (2020, 1, 1, 0, 0)
    config.NEWYEAR_EVENT_END = (2099, 1, 11, 0, 0)
    check("во время ивента — новогодняя картинка",
          db.location_photo_for_tod(stub, "summer", "day") == "NY_FILE")
    config.NEWYEAR_EVENT_START = orig_start
    config.NEWYEAR_EVENT_END = orig_end

    await db.set_city_newyear_photo("CITY_NY")
    check("городская картинка записана", await db.get_city_newyear_photo() == "CITY_NY")
    await db.set_city_newyear_photo(None)
    check("городская картинка очищена", await db.get_city_newyear_photo() is None)

    await db.set_newyear_shop_photo("shop_day", "SHOP_D")
    await db.set_newyear_shop_photo("shop_evening", "SHOP_E")
    check("ларёк день записан", await db.get_newyear_shop_photo("shop_day") == "SHOP_D")
    check("ларёк вечер записан", await db.get_newyear_shop_photo("shop_evening") == "SHOP_E")
    await db.set_newyear_shop_photo("shop_day", None)
    check("ларёк день очищен", await db.get_newyear_shop_photo("shop_day") is None)

    check("обычный пилот не получает предпросмотр",
          await db.newyear_preview_for(999835) is False)
    check("переключатель по умолчанию выключен", await db.get_newyear_as_pilot(999835) is False)
    await db.set_newyear_as_pilot(999835, True)
    check("переключатель включается", await db.get_newyear_as_pilot(999835) is True)
    await db.set_newyear_as_pilot(999835, False)
    check("переключатель выключается", await db.get_newyear_as_pilot(999835) is False)

    await db.close_db()
    print(f"\nSmoke 334: {passed} passed, {failed} failed")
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
