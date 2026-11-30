"""Smoke v0.43.35: картинка общего вида города по сезонам и времени суток.

Проверяет:
1. Слот «сезон × время суток» записывается и читается (update_city_season_photo / get_city_season_photos).
2. city_season_photo_now выбирает слот текущего сезона и времени суток (по МСК).
3. Если на время суток слота нет, берётся другой слот того же сезона.
4. В сезоне без слотов возвращается None (обычная картинка Аркхольма).
5. Очистка слота (file_id=None) убирает его, пустой сезон удаляется.
6. Сохранение в settings не ломает другие слоты.

Запуск: .venv\\Scripts\\python.exe smoke_253.py
"""
import asyncio
import os
import sys
from datetime import datetime

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke253.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    from database.db import (init_db, close_db, update_city_season_photo, get_city_season_photos,
                             city_season_photo_now)
    from utils.helpers import MOSCOW_TZ

    await init_db()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    winter_day = datetime(2026, 12, 5, 12, 0, tzinfo=MOSCOW_TZ)
    winter_night = datetime(2026, 12, 5, 23, 0, tzinfo=MOSCOW_TZ)
    summer_night = datetime(2026, 7, 1, 23, 0, tzinfo=MOSCOW_TZ)

    try:
        check("без слотов — None", await city_season_photo_now(winter_day) is None)

        await update_city_season_photo("winter", "day", "WIN_DAY")
        data = await get_city_season_photos()
        check("слот записан", data.get("winter", {}).get("day") == "WIN_DAY")

        check("зима днём — свой слот", await city_season_photo_now(winter_day) == "WIN_DAY")
        check("зима ночью без своего слота — фолбэк на дневной",
              await city_season_photo_now(winter_night) == "WIN_DAY")
        check("лето без слотов — None", await city_season_photo_now(summer_night) is None)

        await update_city_season_photo("summer", "night", "SUM_NIGHT")
        check("лето ночью — свой слот", await city_season_photo_now(summer_night) == "SUM_NIGHT")
        check("зимний слот не утёк в лето", await city_season_photo_now(winter_day) == "WIN_DAY")

        await update_city_season_photo("winter", "night", "WIN_NIGHT")
        check("зима ночью — свой ночной слот после добавления",
              await city_season_photo_now(winter_night) == "WIN_NIGHT")
        data = await get_city_season_photos()
        check("дневной зимний слот сохранился", data.get("winter", {}).get("day") == "WIN_DAY")

        await update_city_season_photo("winter", "day", None)
        await update_city_season_photo("winter", "night", None)
        check("очистка зимы — зимние слоты пустые", "winter" not in await get_city_season_photos())
        check("очистка зимы не трогает лето",
              (await get_city_season_photos()).get("summer", {}).get("night") == "SUM_NIGHT")
        check("после очистки зима днём — None", await city_season_photo_now(winter_day) is None)
    finally:
        await close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
