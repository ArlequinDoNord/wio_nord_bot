"""Smoke v0.44.11: зимние грибы и ягоды, ингредиенты переработки, пометка «нет картинки» в хранилище.

Проверяет:
1. Сид зимних грибов, ягод и ингредиентов идемпотентен (повторный запуск не дублирует).
2. Зимние грибы и ягоды есть в зимних пулах на опушке и прогалине, а в летнем пуле (all) их нет.
3. Переработка: ядовитые зимние грибы дают ядовитую грибную эссенцию, съедобные — обычную.
4. Ингредиенты переработки ягод и ядовитой грибной эссенции созданы.
5. Пометка 🖼❌ на кнопке хранилища для предмета без картинки, без пометки — для предмета с картинкой.

Запуск: .venv\\Scripts\\python.exe smoke_275.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke275.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))


async def _scalar(conn, sql, params=()):
    row = await (await conn.execute(sql, params)).fetchone()
    return next(iter(row.values())) if row else None


async def run():
    import database.db as D
    from utils.crafting import mushroom_powder_spec, MUSHROOM_POISON_ESSENCE_NAME, MUSHROOM_ESSENCE_NAME
    from bot.handlers.admin import storage_markup

    await D.init_db()
    await D.ensure_forest_items()
    await D.ensure_forest_mushrooms()
    await D.ensure_forest_zones()
    await D.ensure_forest_berry_items()
    await D.ensure_forest_berry_pool()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        await D.ensure_winter_forest()
        await D.ensure_winter_forest()
        conn = await D.get_db()
        n = await _scalar(conn, "SELECT COUNT(*) FROM items WHERE name = 'Чага'")
        check("«Чага» создана ровно один раз", n == 1)

        chaga = await D.get_item_by_name("Чага")
        check("Чага: цена 52, казна 9", chaga and chaga["price"] == 52 and chaga["sell_price"] == 9)
        check("Чага: редкость 2, лечение 8", chaga and chaga["rarity"] == 2 and chaga["heal"] == 8)

        f_chaga = await _scalar(conn, "SELECT id FROM forest_mushrooms WHERE item_id = ?", (chaga["id"],))
        winter_rows = await _scalar(
            conn, "SELECT COUNT(*) FROM forest_zone_pool WHERE mushroom_id = ? AND season = 'winter'", (f_chaga,))
        check("Чага только в зимнем пуле прогалины (на опушке не базовая)", winter_rows == 1)
        summer_rows = await _scalar(
            conn, "SELECT COUNT(*) FROM forest_zone_pool WHERE mushroom_id = ? AND season = 'all'", (f_chaga,))
        check("Чага не попала в летний пул", summer_rows == 0)

        berry = await D.get_item_by_name("Брусника")
        check("Брусника создана", berry is not None)
        b_winter = await _scalar(
            conn, "SELECT COUNT(*) FROM forest_berry_zone WHERE item_id = ? AND season = 'winter'", (berry["id"],))
        b_summer = await _scalar(
            conn, "SELECT COUNT(*) FROM forest_berry_zone WHERE item_id = ? AND season = 'all'", (berry["id"],))
        check("Брусника в зимних пулах обеих зон", b_winter == 2)
        check("Брусника не попала в летний пул", b_summer == 0)

        check("ядовитая галерина → ядовитая грибная эссенция",
              mushroom_powder_spec("Галерина окаймлённая", 4, "toxic")["essence"] == MUSHROOM_POISON_ESSENCE_NAME)
        chaga_spec = mushroom_powder_spec("Чага", 2, "edible")
        check("съедобная чага → обычная грибная эссенция (0%)",
              chaga_spec["essence_chance"] == 0 and chaga_spec.get("essence", MUSHROOM_ESSENCE_NAME) == MUSHROOM_ESSENCE_NAME)
        check("Дрожалка: эссенция 8%", mushroom_powder_spec("Дрожалка оранжевая", 3, "edible")["essence_chance"] == 8)

        for nm in ("Ягодный порошок", "Ягодная эссенция", "Ядовитый ягодный порошок",
                   "Ядовитая ягодная эссенция", "Ядовитая грибная эссенция"):
            check(f"ингредиент «{nm}» создан", await D.get_item_by_name(nm) is not None)

        no_photo = await D.items_without_photo_ids()
        check("у предмета без картинки есть метка", chaga["id"] in no_photo)
        await conn.execute("UPDATE items SET photo_file_id = 'FID' WHERE id = ?", (chaga["id"],))
        await conn.commit()
        no_photo2 = await D.items_without_photo_ids()
        check("после загрузки картинки метка снята", chaga["id"] not in no_photo2)

        items = [{"id": berry["id"], "name": "Брусника", "stock": -1, "is_available": 1,
                  "market_ok": 0, "loot_only": 0},
                 {"id": chaga["id"], "name": "Чага", "stock": -1, "is_available": 1,
                  "market_ok": 0, "loot_only": 0}]
        markup = storage_markup(items, 0, "all", no_photo={berry["id"]})
        texts = [b.text for row in markup.inline_keyboard for b in row]
        check("кнопка без картинки помечена 🖼❌", any("Брусника" in t and "🖼❌" in t for t in texts))
        check("кнопка с картинкой без пометки", any("Чага" in t and "🖼❌" not in t for t in texts))
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
