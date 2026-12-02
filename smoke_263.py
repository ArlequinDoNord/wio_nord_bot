"""Smoke v0.44.0: второй уровень копи — червь, кирка второго ранга, картинки уровней 1–3,
счётчик руды второго уровня, кнопки меню второго уровня, вкладка руды в хранилище.

Проверяет:
1. Червь засеян на втором уровне (spot=deep): hp 44, броня 2, потеря 20 ОД, яд и оглушение.
2. Кирка второго ранга: редкость 2, цена 450 / продажа 225, категория mining.
3. _pickaxe_for отдаёт лучшую кирку из инвентаря (ранг 2 при наличии обеих).
4. Картинки уровней 1, 2, 3 задаются и читаются раздельно.
5. Счётчик руды второго уровня и порог третьего уровня (6000).
6. Кнопки меню второго уровня: «Копать», «Спуститься ниже» (закрыта), «Наверх», «В город».
7. Вкладка «Руда из шахты» считает руды обоих уровней.
8. Тексты червя и кнопок второго уровня есть в ru и en.

Запуск: .venv\\Scripts\\python.exe smoke_263.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke263.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

U = 896001


async def run():
    import database.db as D
    from config import (MINE_PICKAXE2_NAME, MINE_PICKAXE_NAME, MINE_WORM_SPOT,
                        MINE_L3_ORE_TARGET, MINE_ALL_ORE_NAMES)
    from bot.handlers.mine import _pickaxe_for, _l2_markup, _bkey
    from utils.localization import STRINGS
    from utils.mine_progress import add_l2_ore, l2_ore_left, get_l2_ore_total

    await D.init_db()
    await D.ensure_mine_items()
    await D.ensure_mine_enemies()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        worm = await D.get_source_enemy_by_key("mine", "worm", spot=MINE_WORM_SPOT)
        check("червь засеян (mine, spot=deep)", worm is not None)
        if worm:
            check("червь: 44 HP", worm["hp"] == 44)
            check("червь: урон 6–14", worm["dmg_min"] == 6 and worm["dmg_max"] == 14)
            check("червь: броня 2", worm["armor"] == 2)
            check("червь: потеря 20 ОД", worm["loss_ap"] == 20)
            effects = worm["on_hit_effects"] or ""
            check("червь: оглушение и яд в эффектах", "state" in effects and "poison" in effects)

        p2 = await D.get_item_by_name(MINE_PICKAXE2_NAME)
        check("кирка второго ранга есть", p2 is not None)
        if p2:
            check("кирка 2: редкость 2", p2["rarity"] == 2)
            check("кирка 2: цена 450, продажа 225", p2["price"] == 450 and p2["sell_price"] == 225)
            check("кирка 2: категория mining", p2["category"] == "mining")

        await D.add_user(U, "mine_pick", "Шахтёр", "")
        p1 = await D.get_item_by_name(MINE_PICKAXE_NAME)
        check("без кирок — None", await _pickaxe_for(U) is None)
        await D.add_inventory_item(U, p1["id"], 1)
        best = await _pickaxe_for(U)
        check("только «Кирка» → ранг 1", best and best["rarity"] == 1)
        await D.add_inventory_item(U, p2["id"], 1)
        best = await _pickaxe_for(U)
        check("обе кирки → ранг 2", best and best["rarity"] == 2)

        loc = await D.get_location_by_key("mine")
        check("локация шахт есть", loc is not None)
        if loc:
            lid = loc["id"]
            await D.update_location_mine_level_photo(lid, "L1_FID", 1)
            await D.update_location_mine_level_photo(lid, "L2_FID", 2)
            await D.update_location_mine_level_photo(lid, "L3_FID", 3)
            fresh = await D.get_location_by_key("mine")
            check("картинка уровня 1", D.location_mine_level_photo(fresh, 1) == "L1_FID")
            check("картинка уровня 2", D.location_mine_level_photo(fresh, 2) == "L2_FID")
            check("картинка уровня 3", D.location_mine_level_photo(fresh, 3) == "L3_FID")
            await D.update_location_mine_level_photo(lid, None, 2)
            fresh = await D.get_location_by_key("mine")
            check("очистка уровня 2 не трогает уровень 1",
                  D.location_mine_level_photo(fresh, 2) is None
                  and D.location_mine_level_photo(fresh, 1) == "L1_FID")
            await D.update_location_mine_level_photo(lid, None, 1)
            await D.update_location_mine_level_photo(lid, None, 3)

        check("счётчик второго уровня стартует с 0", await get_l2_ore_total() == 0)
        await add_l2_ore(5)
        check("счётчик руды второго уровня растёт", await get_l2_ore_total() == 5)
        check("до третьего уровня осталось 6000 − 5",
              await l2_ore_left() == MINE_L3_ORE_TARGET - 5)

        locked = _l2_markup("777", left=3)
        cbs = [b.callback_data for row in locked.inline_keyboard for b in row]
        texts = [b.text for row in locked.inline_keyboard for b in row]
        check("второй уровень: кнопка «Копать»", "mine:dig2:777" in cbs)
        check("второй уровень: «Спуститься ниже» ведёт на mine:l3", "mine:l3:777" in cbs)
        check("второй уровень: «Наверх» на первый", "mine:level:777" in cbs)
        check("второй уровень: «В город»", "city:menu" in cbs)
        check("закрытая кнопка показывает остаток", any("3" in t and "ещё" in t for t in texts))
        check("второй уровень без «Выхода» в шахту", "mine:menu:777" not in cbs)

        open_kb = _l2_markup("777", left=0)
        open_texts = [b.text for row in open_kb.inline_keyboard for b in row]
        check("открытая кнопка без счётчика", any("Спуститься ниже" in t and "ещё" not in t
                                                  for t in open_texts))

        cats = await D.count_items_by_category()
        check("вкладка руды считает все руды обоих уровней",
              cats.get("mine_ore") == len(MINE_ALL_ORE_NAMES))
        check("в списке руд шесть руд второго уровня", len(MINE_ALL_ORE_NAMES) == 11)

        check("bkey червя", _bkey({"kind": "worm"}, "hit") == "battle.mine.worm.hit")
        check("bkey мыши по умолчанию", _bkey(None, "hit") == "battle.mine.bat.hit")

        keys = [k for k in STRINGS if k.startswith("mine.l2.") or k.startswith("mine.l3.")
                or k.startswith("battle.mine.worm.") or k in ("mine.worm_appears", "battle.hp.worm")]
        missing = [k for k in keys if not (STRINGS[k].get("ru") and STRINGS[k].get("en"))]
        check(f"тексты ru/en есть для {len(keys)} ключей", not missing and len(keys) >= 20)
        if missing:
            print("  missing:", missing)
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
