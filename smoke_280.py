"""Smoke v0.45.1: опушка леса — только базовые грибы и ягоды, без ядовитого.

Проверяет:
1. Свежая база: на опушке нет ядовитых грибов (летом и зимой), зимой только Трутовик и Зимний опёнок.
2. Свежая база: на опушке зимой только Брусника; ядовитые ягоды — только на прогалине.
3. Прогалина не урезана: там есть ядовитые грибы и ягоды.
4. Миграция для уже засеянной базы: ядовитое с опушки убирается, прогалина не меняется, повтор не трогает.

Запуск: .venv\\Scripts\\python.exe smoke_280.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke280.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    import database.db as D

    await D.init_db()
    await D.ensure_forest_items()
    await D.ensure_forest_mushrooms()
    await D.ensure_forest_zones()
    await D.ensure_forest_berry_items()
    await D.ensure_forest_berry_pool()
    await D.ensure_winter_forest()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    async def names(area, season, toxic=None):
        conn = await D.get_db()
        sql = ("SELECT i.name, fm.kind FROM forest_zone_pool p "
               "JOIN forest_mushrooms fm ON fm.id = p.mushroom_id JOIN items i ON i.id = fm.item_id "
               "WHERE p.area = ? AND p.season = ?")
        rows = await (await conn.execute(sql, (area, season))).fetchall()
        return {r["name"] for r in rows if toxic is None or (r["kind"] == "toxic") == toxic}

    async def berry_names(area, season):
        conn = await D.get_db()
        rows = await (await conn.execute(
            "SELECT i.name, i.id FROM forest_berry_zone z JOIN items i ON i.id = z.item_id "
            "WHERE z.area = ? AND z.season = ?", (area, season))).fetchall()
        return {r["name"] for r in rows}

    try:
        glade_summer_toxic = await names("glade", "all", toxic=True)
        check("свежая база: летом на опушке нет ядовитых грибов", glade_summer_toxic == set())
        glade_winter = await names("glade", "winter")
        check("свежая база: зимой на опушке только Трутовик и Зимний опёнок",
              glade_winter == {"Трутовик берёзовый", "Зимний опёнок"})
        check("свежая база: на опушке ядовитых зимних грибов нет",
              await names("glade", "winter", toxic=True) == set())
        check("свежая база: зимние ягоды на опушке только Брусника",
              await berry_names("glade", "winter") == {"Брусника"})
        clearing_berries = await berry_names("clearing", "winter")
        check("прогалина: ядовитые зимние ягоды есть",
              {"Паслён сладко-горький", "Бересклет бородавчатый"} <= clearing_berries)
        check("прогалина: зимние грибы полный спектр",
              await names("clearing", "winter", toxic=True) != set())

        # 4. Миграция для уже засеянной базы
        conn = await D.get_db()
        await conn.execute("DELETE FROM settings WHERE key = 'glade_basic_only_v1'")
        await conn.commit()
        poison = await (await conn.execute(
            "SELECT id FROM forest_mushrooms WHERE kind = 'toxic' LIMIT 1")).fetchone()
        await conn.execute(
            "INSERT OR IGNORE INTO forest_zone_pool (area, season, mushroom_id, chance) "
            "VALUES ('glade', 'all', ?, 5)", (poison["id"],))
        await conn.execute(
            "INSERT OR IGNORE INTO forest_berry_zone (area, season, ref, item_id, chance) "
            "SELECT 'glade', 'winter', 'x', id, 9 FROM items WHERE name = 'Бересклет бородавчатый'")
        await conn.commit()
        clearing_before = await names("clearing", "all")
        await D.ensure_glade_basic_only()
        check("миграция: ядовитый гриб снят с опушки летом", await names("glade", "all", toxic=True) == set())
        check("миграция: ягода Бересклет снята с опушки зимой",
              "Бересклет бородавчатый" not in await berry_names("glade", "winter"))
        check("миграция: прогалина не изменилась", await names("clearing", "all") == clearing_before)
        check("миграция: Брусника на опушке осталась", "Брусника" in await berry_names("glade", "winter"))
        await conn.execute(
            "INSERT OR IGNORE INTO forest_zone_pool (area, season, mushroom_id, chance) "
            "VALUES ('glade', 'all', ?, 5)", (poison["id"],))
        await conn.commit()
        await D.ensure_glade_basic_only()
        check("повторный запуск миграции ничего не трогает (флаг)",
              await names("glade", "all", toxic=True) != set())
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
