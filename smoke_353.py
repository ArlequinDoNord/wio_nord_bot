"""Smoke v0.52.3: снежная костяника — ресурсы полянки куба и её переработка.

Проверяет:
1. Ресурсы созданы: костяника, мерцающий костяной порошок, потусторонняя эссенция; вне магазина (is_available = 0).
2. Повторный вызов ничего не создаёт.
3. Переработка костяники даёт мерцающий костяной порошок (ягодная спецификация).
4. Костяника попадает в список сырых ягод пилота для кухни.
5. Шанс эссенции на полянке: при броске ниже порога — есть, выше — нет.
6. Текст сбора костяники и эссенции есть в STRINGS (ru и en).

Запуск: .venv\\Scripts\\python.exe smoke_353.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke353.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

UID = 991353


class _FixedRng:
    def __init__(self, value):
        self.value = value

    def random(self):
        return self.value


async def run():
    import config
    import database.db as db
    import utils.cube_run as cr
    from utils import crafting
    from utils.localization import STRINGS

    await db.init_db()
    await db.add_user(UID, "tester353", "Тест", "")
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

    try:
        print("1. Ресурсы созданы")
        created = await db.ensure_cube_items()
        check("создано 3 предмета", created == 3, str(created))
        again = await db.ensure_cube_items()
        check("повторно ничего не создаётся", again == 0, str(again))
        names = (config.CUBE_CRANBERRY_NAME, config.CUBE_CRANBERRY_POWDER_NAME, config.CUBE_OTHERWORLD_ESSENCE_NAME)
        hidden = True
        for name in names:
            item = await db.get_item_by_name(name)
            if not item or int(item["is_available"] or 0) != 0:
                hidden = False
        check("все ресурсы скрыты от магазина", hidden)

        print("2. Переработка")
        spec = crafting.berry_powder_spec(config.CUBE_CRANBERRY_NAME)
        check("костяника перерабатывается в мерцающий костяной порошок",
              spec["powder"] == config.CUBE_CRANBERRY_POWDER_NAME)
        check("порошок 1–2 штуки", spec["min"] == 1 and spec["max"] == 2)

        print("3. Сырые ягоды пилота")
        item = await db.get_item_by_name(config.CUBE_CRANBERRY_NAME)
        await db.add_inventory_item(UID, item["id"], 2)
        raw = await crafting.get_user_raw_berries(UID)
        found = [r for r in raw if r["name"] == config.CUBE_CRANBERRY_NAME]
        check("костяника есть в списке ягод", len(found) == 1 and found[0]["quantity"] == 2)

        print("4. Шанс эссенции на полянке")
        check("бросок ниже порога — эссенция", cr.glade_essence_found(_FixedRng(0.0)))
        check("бросок выше порога — нет эссенции", not cr.glade_essence_found(_FixedRng(0.99)))

        print("5. Тексты")
        for key in ("cube.run.glade_essence", "cube.run.glade_berries_done"):
            entry = STRINGS.get(key, {})
            check(f"{key} на ru и en", bool(entry.get("ru")) and bool(entry.get("en")))
    finally:
        await db.close_db()

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
