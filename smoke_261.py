"""Smoke v0.43.39: зимняя рыбалка через лунку.

Проверяет:
1. Зимой (декабрь–февраль, МСК) озеро во льду; летом — нет.
2. Зимой на озере нужна «Удочка для зимней рыбалки»: обычная удочка не подходит.
3. Без зимней удочки в меню озера и при забросе есть предупреждение «нужна удочка для зимней рыбалки».
4. С зимней удочкой в инвентаре заброс возможен.
5. Летом обычная «Удочка из орешника» работает как раньше.

Запуск: .venv\\Scripts\\python.exe smoke_261.py
"""
import asyncio
import os
import sys
from datetime import datetime

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke261.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

U = 894001


async def run():
    import database.db as D
    from config import WINTER_ROD_NAME
    from utils.helpers import MOSCOW_TZ
    from bot.handlers.fishing import (lake_is_winter, _lake_rod_for, _lake_no_rod_cast_text,
                                      ROD_NAME)
    from utils.localization import STRINGS

    await D.init_db()
    await D.ensure_dungeon_shop_items()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    winter = datetime(2026, 12, 5, 12, 0, tzinfo=MOSCOW_TZ)
    summer = datetime(2026, 7, 1, 12, 0, tzinfo=MOSCOW_TZ)
    try:
        await D.add_user(U, "winter_fish", "Рыбак", "")
        check("зимой озеро во льду", lake_is_winter(winter))
        check("летом озеро открыто", not lake_is_winter(summer))

        winter_rod = await D.get_item_by_name(WINTER_ROD_NAME)
        check("зимняя удочка есть в каталоге", winter_rod is not None)
        if winter_rod:
            await D.add_inventory_item(U, winter_rod["id"], 1)
            check("зимой с зимней удочкой заброс возможен",
                  (await _lake_rod_for(U, winter)) is not None)
        plain = await D.get_item_by_name(ROD_NAME)
        if plain:
            await D.add_user(U + 1, "summer_fish", "Летний", "")
            await D.add_inventory_item(U + 1, plain["id"], 1)
            check("летом обычная удочка работает",
                  (await _lake_rod_for(U + 1, summer)) is not None)
            check("зимой обычная удочка не подходит",
                  (await _lake_rod_for(U + 1, winter)) is None)

        await D.add_user(U + 2, "no_rod", "Без", "")
        check("зимой без удочки — заброса нет", (await _lake_rod_for(U + 2, winter)) is None)
        check("предупреждение о зимней удочке при забросе",
              "Удочка для зимней рыбалки" in _lake_no_rod_cast_text_at(winter))

        for key in ("fish.lake.head_winter", "fish.lake.no_rod_winter", "fish.lake.no_rod_winter_cast"):
            entry = STRINGS.get(key, {})
            check(f"текст {key} есть в ru и en", bool(entry.get("ru")) and bool(entry.get("en")))
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


def _lake_no_rod_cast_text_at(now):
    from bot.handlers import fishing as F
    original = F.lake_is_winter
    F.lake_is_winter = lambda n=None: original(now)
    try:
        return F._lake_no_rod_cast_text()
    finally:
        F.lake_is_winter = original


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
