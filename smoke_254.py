"""Smoke v0.43.36: картинка озера по сезонам и времени суток.

Проверяет:
1. Слоты озера записываются и выбираются по сезону и времени суток (по МСК).
2. Фолбэк внутри сезона и «пусто» в сезоне без слотов.
3. Слоты озера не смешиваются со слотами города (вид картинки — отдельный).
4. _lake_media: при слоте отдаёт file_id, без слота — локальный файл озера.
5. Очистка слота убирает его.

Запуск: .venv\\Scripts\\python.exe smoke_254.py
"""
import asyncio
import os
import sys
from datetime import datetime

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke254.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    from database.db import (init_db, close_db, update_season_photo, get_season_photos,
                             season_photo_now, update_city_season_photo, city_season_photo_now)
    from utils.helpers import MOSCOW_TZ
    from bot.handlers.fishing import _lake_media, _lake_path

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
        check("без слотов озера — None", await season_photo_now("lake", winter_day) is None)
        check("без слотов — медиа озера локальный файл",
              (await _lake_media()).get("media_path") == _lake_path())

        await update_season_photo("winter", "day", "LAKE_WIN_DAY", "lake")
        check("зима днём — слот озера", await season_photo_now("lake", winter_day) == "LAKE_WIN_DAY")
        check("зима ночью — фолбэк на дневной слот",
              await season_photo_now("lake", winter_night) == "LAKE_WIN_DAY")
        check("лето без слотов — None", await season_photo_now("lake", summer_night) is None)

        await update_season_photo("summer", "night", "LAKE_SUM_NIGHT", "lake")
        check("лето ночью — свой слот", await season_photo_now("lake", summer_night) == "LAKE_SUM_NIGHT")

        check("город не видит слоты озера",
              await city_season_photo_now(winter_day) is None)
        await update_city_season_photo("winter", "day", "CITY_WIN_DAY")
        check("город видит свой слот", await city_season_photo_now(winter_day) == "CITY_WIN_DAY")
        check("озеро не видит слот города",
              await season_photo_now("lake", winter_day) == "LAKE_WIN_DAY")
        check("в настройках озера лежат только слоты озера",
              set((await get_season_photos("lake")).keys()) == {"winter", "summer"})

        expected = await season_photo_now("lake")
        media = await _lake_media()
        if expected:
            check("_lake_media со слотом — тот же file_id, что выбран слотом",
                  media.get("photo_id") == expected and "media_path" not in media)
        else:
            check("_lake_media без слота на сейчас — локальный файл",
                  media.get("media_path") == _lake_path())

        await update_season_photo("winter", "day", None, "lake")
        check("очистка слота озера", "winter" not in await get_season_photos("lake"))
        check("очистка озера не трогает город",
              (await get_season_photos("city")).get("winter", {}).get("day") == "CITY_WIN_DAY")
    finally:
        await close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
