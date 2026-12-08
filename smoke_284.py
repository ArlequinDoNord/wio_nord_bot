"""Smoke v0.46.0: мешок добычи для рыбалки на озере — отдельный мешок на каждую наживку.

Проверяет:
1. Состав мешка наживки в сумме равен GATHER_BAG_SIZE (100); водоросли — FISH_BAIT_SEAWEED_CHANCE карточек.
2. Поклёвка: карточки рыб суммарно равны шансу поклёвки (округление до целых).
3. Состав мешка без наживки: мусор по шансам водоёма, остальное — пусто; сумма = 100.
4. Мешки разных наживок независимы (исчерпание одного не трогает другой).
5. Полный мешок выдаёт ровно заданный состав каждого исхода.

Запуск: .venv\\Scripts\\python.exe smoke_284.py
"""
import asyncio
import os
import sys
from collections import Counter

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke284.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

U = 901201


async def run():
    import config
    import database.db as D
    from bot.handlers.fishing import lake_bait_bag_comp, junk_bag_comp
    from config import FISH_BAIT_SEAWEED_CHANCE

    await D.init_db()
    await D.ensure_forest_items()
    passed = failed = 0
    size = config.GATHER_BAG_SIZE

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        await D.add_user(U, "fish284", "Рыбак", "")
        chance = 35
        comp_w = await lake_bait_bag_comp(U, chance)
        check("наживка: сумма = размер мешка", sum(comp_w.values()) == size)
        check("наживка: водоросли = шанс промаха с наживкой",
              comp_w.get("seaweed") == FISH_BAIT_SEAWEED_CHANCE)
        fish_cards = sum(v for k, v in comp_w.items() if k.startswith("f:"))
        check("наживка: рыба = шанс поклёвки (±1 из-за округления)", abs(fish_cards - chance) <= 1)
        check("наживка: пусто на промахе есть", comp_w.get("none", 0) > 0)

        comp_j = await junk_bag_comp("lake")
        check("без наживки: сумма = размер мешка", sum(comp_j.values()) == size)
        check("без наживки: только мусор и пусто",
              all(k.startswith("j:") or k == "none" for k in comp_j))

        worms = dict(comp_w)
        spider = dict(comp_w)
        drawn = Counter()
        for _ in range(size):
            drawn[await D.draw_gather_card(U, "fish_lake_Черви", worms)] += 1
        check("полный мешок червей: исходы совпадают с составом", dict(drawn) == worms)

        first = await D.draw_gather_card(U, "fish_lake_Лапка", spider)
        check("мешок лапки не исчерпан расходом червей", first in spider)
        left_worms = await D.draw_gather_card(U, "fish_lake_Черви", worms)
        check("после полного мешка червей новый мешок собран", left_worms in worms)

        drawn_j = Counter()
        for _ in range(size):
            drawn_j[await D.draw_gather_card(U, "fish_lake_none", comp_j)] += 1
        check("полный мешок без наживки: исходы совпадают", dict(drawn_j) == comp_j)

        from bot.handlers.dungeon import reservoir_bait_bag_comp
        comp_r = await reservoir_bait_bag_comp(chance)
        check("водохранилище: сумма = размер мешка", sum(comp_r.values()) == size)
        check("водохранилище: водоросли = шанс промаха с наживкой",
              comp_r.get("seaweed") == FISH_BAIT_SEAWEED_CHANCE)
        check("водохранилище: пусто на промахе есть", comp_r.get("none", 0) > 0)
        comp_rj = await junk_bag_comp("reservoir")
        check("водохранилище без наживки: сумма = размер мешка", sum(comp_rj.values()) == size)
        check("водохранилище: мешок отдельно от озера",
              await D.draw_gather_card(U, "fish_reservoir_Черви", comp_r) in comp_r)
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
