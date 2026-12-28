"""Smoke v0.52.6: снежный барс и озеро — спец-комнаты куба.

Проверяет:
1. Барс: заглушка врага cube_bars создана (40 HP, урон 4) и выключена; enemy_key_for('bars') = cube_bars.
2. Барс: срок 8 комнат, лечение 10 HP каждые 3 комнаты (константы).
3. Озеро: цена заброса берётся из FISH_AP_COST через resource_ap_cost; шанс — константа в %.
4. Озеро: заглушечные рыбы из NEWYEAR_FISH_NAMES есть в базе и скрыты.
5. Тексты барса и озера есть в STRINGS на ru и en.

Запуск: .venv\\Scripts\\python.exe smoke_356.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke356.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


async def run():
    import config
    import database.db as db
    import utils.cube_run as cr
    from utils.localization import STRINGS

    await db.init_db()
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
        print("1. Барс — заглушка врага")
        await db.ensure_cube_placeholder_enemies()
        row = await db.get_source_enemy_by_key("newyear", "cube_bars", "cube")
        check("заглушка cube_bars создана", row is not None)
        check("HP 40, урон 4", row is not None and int(row["hp"]) == 40
              and int(row["dmg_min"]) == 4 and int(row["dmg_max"]) == 4)
        check("выключена (enabled = 0)", row is not None and int(row["enabled"]) == 0)
        check("тип «bars» ведёт к заглушке", cr.enemy_key_for("bars") == "cube_bars")

        print("2. Барс — срок и лечение")
        check("срок 8 комнат", config.CUBE_BARS_ROOMS == 8)
        check("лечит 10 HP каждые 3 комнаты", config.CUBE_BARS_HEAL == 10 and config.CUBE_BARS_HEAL_EVERY == 3)

        print("3. Озеро — цена и шанс")
        check("цена заброса задана", config.FISH_AP_COST > 0)
        cost = await db.resource_ap_cost(999356, config.FISH_AP_COST)
        check("resource_ap_cost возвращает положительную цену", cost > 0, str(cost))
        check("шанс озера в процентах 0–100", 0 < config.CUBE_LAKE_CHANCE <= 100)

        print("4. Рыбы озера")
        import random
        import utils.cube_run as cr_lake
        ok = True
        seen = {}
        rng = random.Random(356)
        for _ in range(20000):
            got = cr_lake.lake_catch(rng)
            seen[got] = seen.get(got, 0) + 1
        check("суперредкая встречается около 1%", 0.5 <= seen.get(config.NEWYEAR_FISH_SUPER, 0) / 200 <= 2.0,
              str(seen.get(config.NEWYEAR_FISH_SUPER)))
        check("обычный улов около 50%",
              0.45 <= sum(v for k, v in seen.items() if k in config.NEWYEAR_FISH_NAMES) / 20000 <= 0.55)
        check("все три градации выпадают", all(seen.get(n, 0) > 0 for n in config.NEWYEAR_FISH_NAMES))
        check("обычная рыба чаще редкой",
              seen.get(config.NEWYEAR_FISH_NAMES[0], 0) > seen.get(config.NEWYEAR_FISH_NAMES[2], 0))
        for old, new in config.NEWYEAR_FISH_RENAMES.items():
            check(f"переименование «{old}» → «{new}» задано", new in config.NEWYEAR_FISH_NAMES)
        for name in list(config.NEWYEAR_FISH_NAMES) + [config.NEWYEAR_FISH_SUPER]:
            item = await db.get_item_by_name(name)
            if item is None:
                await db.ensure_newyear_event_items()
                item = await db.get_item_by_name(name)
            ok = ok and item is not None and int(item["is_available"] or 0) == 0
        check("рыбы созданы и скрыты", ok)

        print("5. Тексты")
        for key in ("cube.run.bars_joined", "cube.run.lake", "cube.run.lake_catch", "cube.btn.lake"):
            entry = STRINGS.get(key, {})
            check(f"{key} на ru и en", bool(entry.get("ru")) and bool(entry.get("en")))
    finally:
        await db.close_db()

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
