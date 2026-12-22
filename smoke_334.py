"""Smoke v0.50.0: слоты новогодних картинок и окно Новогоднего ивента.

Проверяет:
1. Колонка locations.newyear_photo создаётся; слот пишется и очищается (update_location_newyear_photo).
2. Окно ивента: до старта (31.12 23:00 МСК) — не идёт; внутри окна — идёт; после окна — нет.
3. Предпросмотр: без предпросмотра до старта картинка не показывается; с предпросмотром — показывается.
4. Приоритет: новогодняя картинка выше праздничной Круговорота и обычного слота.
5. Городская картинка: set/get/clear (settings city_newyear_photo).
6. Предпросмотр не даётся обычному пилоту (newyear_preview_for → False).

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

    locs = await db.get_all_locations() if hasattr(db, "get_all_locations") else []
    loc_id = None
    if locs:
        loc_id = locs[0]["id"]
    else:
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
    orig_days = config.NEWYEAR_EVENT_DURATION_DAYS
    try:
        config.NEWYEAR_EVENT_START = (2099, 12, 31, 23, 0)
        config.NEWYEAR_EVENT_DURATION_DAYS = 7
        check("до старта ивент не идёт", db.newyear_event_active() is False)
        check("до старта без предпросмотра не видно", db.newyear_event_visible(False) is False)
        check("до старта предпросмотр хранителю — видно", db.newyear_event_visible(True) is True)

        config.NEWYEAR_EVENT_START = (2020, 1, 1, 0, 0)
        config.NEWYEAR_EVENT_DURATION_DAYS = 36500
        check("внутри окна ивент идёт", db.newyear_event_active() is True)
        check("внутри окна видно всем", db.newyear_event_visible(False) is True)

        config.NEWYEAR_EVENT_START = (2020, 1, 1, 0, 0)
        config.NEWYEAR_EVENT_DURATION_DAYS = 1
        check("после окна ивент не идёт", db.newyear_event_active() is False)

        config.NEWYEAR_EVENT_ENABLED = False
        config.NEWYEAR_EVENT_START = (2020, 1, 1, 0, 0)
        config.NEWYEAR_EVENT_DURATION_DAYS = 36500
        check("рубильник выключен — ивент не идёт", db.newyear_event_active() is False)
    finally:
        config.NEWYEAR_EVENT_ENABLED = True
        config.NEWYEAR_EVENT_START = orig_start
        config.NEWYEAR_EVENT_DURATION_DAYS = orig_days

    stub = {"newyear_photo": "NY_FILE", "fire_photo": "FIRE_FILE",
            "season_photos": None, "photo_day": "NORMAL_FILE"}
    config.NEWYEAR_EVENT_START = (2099, 12, 31, 23, 0)
    check("до старта обычная картинка (Огненное событие уже прошло)",
          db.location_photo_for_tod(stub, "summer", "day", newyear_preview=False) == "NORMAL_FILE")
    check("предпросмотр — новогодняя картинка приоритетнее",
          db.location_photo_for_tod(stub, "summer", "day", newyear_preview=True) == "NY_FILE")
    config.NEWYEAR_EVENT_START = (2020, 1, 1, 0, 0)
    config.NEWYEAR_EVENT_DURATION_DAYS = 36500
    check("во время ивента — новогодняя картинка",
          db.location_photo_for_tod(stub, "summer", "day") == "NY_FILE")
    config.NEWYEAR_EVENT_START = orig_start
    config.NEWYEAR_EVENT_DURATION_DAYS = orig_days

    await db.set_city_newyear_photo("CITY_NY")
    check("городская картинка записана", await db.get_city_newyear_photo() == "CITY_NY")
    await db.set_city_newyear_photo(None)
    check("городская картинка очищена", await db.get_city_newyear_photo() is None)

    check("обычный пилот не получает предпросмотр",
          await db.newyear_preview_for(999835) is False)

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
