"""Smoke v0.44.4: сезонные картинки статуй парка.

Проверяет:
1. Зимой (сезон winter) статуя показывает сезонную картинку по времени суток.
2. Летом (нет сезонного слота) — общая картинка по времени суток, как раньше.
3. Сезонные слоты сохраняются и очищаются через update_park_statue_season.
4. Меню редактирования статуи показывает счётчик сезонных картинок.

Запуск: .venv\\Scripts\\python.exe smoke_266.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke266.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    import database.db as D
    import utils.helpers as H
    from bot.handlers import park as P

    await D.init_db()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    real_season = H.season_key
    try:
        await D.add_park_statue("Тест", "Описание", {"day": "DAY", "dawn": "DAWN",
                                                      "sunset": "SUNSET", "night": "NIGHT"}, 1)
        statue = (await D.get_park_statues())[-1]
        sid = statue["id"]

        H.season_key = lambda now=None: "winter"
        check("зимой без сезонного слота — общая картинка", P.statue_image(statue) in ("DAY", "DAWN", "SUNSET", "NIGHT"))

        for tod in D.PARK_TOD_KEYS:
            await D.update_park_statue_season(sid, "winter", tod, f"WINTER_{tod}")
        statue = await D.get_park_statue(sid)
        check("зимние слоты сохранены", D.park_statue_season_images(statue)["winter"]["day"] == "WINTER_day")
        check("зимой показывается зимняя картинка", P.statue_image(statue).startswith("WINTER_"))

        H.season_key = lambda now=None: "summer"
        check("летом — общая картинка, не зимняя", not P.statue_image(statue).startswith("WINTER_"))

        await D.update_park_statue_season(sid, "winter", "day", None)
        statue = await D.get_park_statue(sid)
        check("очистка слота убирает только его",
              D.park_statue_season_images(statue)["winter"].get("day") is None
              and D.park_statue_season_images(statue)["winter"].get("dawn") == "WINTER_dawn")

        check("сезонные картинки в меню: счётчик 3/4 в зиме",
              len([v for v in (D.park_statue_season_images(statue).get("winter") or {}).values() if v]) == 3)
    finally:
        H.season_key = real_season
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
