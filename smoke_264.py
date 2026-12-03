"""Smoke v0.44.2: сезонные пулы грибов и ягод леса, сезонные картинки опушки/прогалины/
лесозаготовки, червь в списке врагов копи.

Проверяет:
1. Червь виден в списке врагов копи (spot=None), хотя живёт на spot=deep.
2. Пул грибов: сезонный список берётся вместо общего, если он есть; иначе — общий.
3. Пул ягод: то же правило (get_berry_pool_now).
4. Режим правки сезона (get/set_forest_edit_season) и значения по умолчанию.
5. Сезонные картинки опушки, прогалины и лесозаготовки (kind glade/clearing/logging).

Запуск: .venv\\Scripts\\python.exe smoke_264.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke264.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    import database.db as D

    await D.init_db()
    await D.ensure_mine_enemies()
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

    real_season = D._season_now
    try:
        mine_all = await D.get_source_enemies("mine", spot=None)
        keys = {r["key"] for r in mine_all}
        check("червь виден в списке врагов копи", "worm" in keys and "bat" in keys)

        D._season_now = lambda: "summer"
        all_glade = await D.get_forest_mushroom_pool("glade")
        check("общий пул грибов опушки не пуст", len(all_glade) > 0)
        pick = all_glade[0]["mushroom_id"]

        await D.add_forest_mushroom_to_zone("glade", pick, 60, season="winter")
        D._season_now = lambda: "winter"
        winter = await D.get_forest_mushroom_pool("glade")
        check("зима: берётся только сезонный список",
              [r["mushroom_id"] for r in winter] == [pick])
        D._season_now = lambda: "summer"
        summer = await D.get_forest_mushroom_pool("glade")
        check("лето: нет своего списка — общий",
              len(summer) == len(all_glade))

        await D.remove_forest_mushroom_from_zone("glade", pick, season="winter")
        D._season_now = lambda: "winter"
        check("зима без своего списка — грибов нет (общий зимой не берётся)",
              len(await D.get_forest_mushroom_pool("glade")) == 0)
        D._season_now = lambda: "autumn"
        check("осень без своего списка — общий",
              len(await D.get_forest_mushroom_pool("glade")) == len(all_glade))
        D._season_now = lambda: "winter"

        cand_winter = await D.get_forest_zone_candidates("glade", "winter")
        check("кандидаты для зимнего списка — все грибы каталога", len(cand_winter) >= len(all_glade))
        check("общий пул сохранил строки", len(await D.get_forest_zone_pool("glade")) == len(all_glade))

        await D.set_forest_edit_season("winter")
        check("режим правки: зима", await D.get_forest_edit_season() == "winter")
        await D.set_forest_edit_season("bogus")
        check("неверный сезон сбрасывается в общий", await D.get_forest_edit_season() == "all")

        item = await D.get_item_by_name("Горсть малины")
        if item:
            await D.add_berry_to_zone("glade", item["id"], 9, season="winter")
            D._season_now = lambda: "winter"
            winter_berries = await D.get_berry_pool_now("glade")
            check("ягоды зимой: только сезонный список",
                  [r["item_id"] for r in winter_berries] == [item["id"]])
            D._season_now = lambda: "summer"
            summer_berries = await D.get_berry_pool_now("glade")
            check("ягоды летом: общий список (не пуст)", len(summer_berries) >= 1)
            check("общий список ягод сохранён",
                  len(await D.get_berry_pool("glade")) == len(summer_berries))

        for kind in ("glade", "clearing", "logging"):
            await D.update_season_photo("winter", "day", f"{kind}_FID", kind)
            slots = await D.get_season_photos(kind)
            check(f"слот сезона для вида {kind} сохраняется",
                  (slots.get("winter") or {}).get("day") == f"{kind}_FID")
            await D.update_season_photo("winter", "day", None, kind)
    finally:
        D._season_now = real_season
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
