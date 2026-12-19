"""Smoke v0.48.9: рейтинг снежных баталий.

Проверяет:
1. Попадание без списания ОД даёт 1 очко; попадание со списанием ОД — 1 + 2 = 3.
2. Попадание по крепости (не разрушившее) — 1 очко; разрушившее — 1 + 4 = 5.
3. Промах очков не даёт.
4. Попадание, которое не списало ОД (порог 35), даёт 1 очко.
5. Место пилота и порядок по очкам; страницы рейтинга; экран показывает свои очки.
6. Тексты экрана есть в ru и en.

Запуск: .venv\\Scripts\\python.exe smoke_328.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke328.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

A = 898001
B = 898002
C = 898003


async def run():
    from database.db import (init_db, close_db, add_user, update_user, get_db, throw_snowball,
                             snow_rating_place, snow_rating_page, snow_rating_count, SNOW_RATING_PAGE)
    from bot.handlers.snow import _rating_screen
    from utils.localization import STRINGS

    await init_db()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    async def give(uid, power):
        conn = await get_db()
        await conn.execute("INSERT INTO snowballs (user_id, power) VALUES (?, ?)", (uid, power))
        await conn.commit()

    async def points(uid):
        return (await snow_rating_place(uid))[1]

    try:
        await add_user(A, "rate_a", "Метатель", "")
        await add_user(B, "rate_b", "Цель", "")
        await add_user(C, "rate_c", "Третий", "")
        await update_user(B, ap=50)

        await give(A, 1)
        res = await throw_snowball(A, B, roll=0)
        check("попадание со списанием ОД — 3 очка", res["rating_gain"] == 3 and await points(A) == 3)

        await update_user(B, ap=34)
        await give(A, 1)
        res = await throw_snowball(A, B, roll=0)
        check("попадание без списания ОД — 1 очко", res["rating_gain"] == 1 and await points(A) == 4)

        conn = await get_db()
        await conn.execute("INSERT OR REPLACE INTO snow_defense (user_id, snowmen, fort, fort_absorb, fort_icy) "
                           "VALUES (?, 0, 1, 2, 0)", (B,))
        await conn.commit()
        await give(A, 1)
        res = await throw_snowball(A, B, roll=0)
        check("попадание по крепости без разрушения — 1 очко",
              res["absorbed"] and not res["fort_destroyed"] and res["rating_gain"] == 1)
        await give(A, 1)
        res = await throw_snowball(A, B, roll=0)
        check("разрушение крепости — 1 + 4 = 5 очков",
              res["fort_destroyed"] and res["rating_gain"] == 5 and await points(A) == 4 + 1 + 5)

        before = await points(A)
        await give(A, 1)
        res = await throw_snowball(A, B, roll=99.9)
        check("промах очков не даёт", not res["hit"] and await points(A) == before)

        await add_user(9999, "rate_z", "Пусто", "")
        check("без очков места нет", (await snow_rating_place(9999))[0] is None)

        await conn.execute("INSERT OR REPLACE INTO snow_rating (user_id, points) VALUES (?, 5)", (C,))
        await conn.commit()
        place_a, pts_a = await snow_rating_place(A)
        place_c, _ = await snow_rating_place(C)
        check("A выше C (очков больше)", place_a == 1 and place_c == 2 and pts_a > 5)

        page0 = await snow_rating_page(0)
        check("на странице порядок по убыванию",
              [r["user_id"] for r in page0][:2] == [A, C])
        check("участников без нулей — 2", await snow_rating_count() == 2)
        check("страница пустая за пределом", await snow_rating_page(1) == [])

        text, kb = await _rating_screen(A, 0)
        check("экран показывает место пилота", f"Твоё место: 1" in text)
        check("экран содержит правила", "Очки:" in text)
        check("экран с обновлением", any(b.callback_data == "snow:rating:0"
                                         for row in kb.inline_keyboard for b in row))
        text_none, _ = await _rating_screen(9999, 0)
        check("экран без очков говорит «не в рейтинге»", "не в рейтинге" in text_none)

        check("SNOW_RATING_PAGE задан", SNOW_RATING_PAGE >= 5)
        for key in ("snow.btn_rating", "snow.rating.title", "snow.rating.line", "snow.rating.empty",
                    "snow.rating.you", "snow.rating.you_none", "snow.rating.page",
                    "snow.rating.rules", "snow.rating.btn_refresh"):
            entry = STRINGS.get(key, {})
            check(f"текст {key} есть в ru и en", bool(entry.get("ru")) and bool(entry.get("en")))
    finally:
        await close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
