"""Smoke v0.53.4: единые правила зелий (utils/battle_potions.py).

Проверяет:
1. heal_amount не выходит за hp_max и не бывает отрицательным.
2. can_heal: при полном HP зелье не тратится.
3. water_restore: 40 HP и 10 ОД, как у озера куба.
4. in_dungeon_run: пусто без забега.

Запуск: .venv\\Scripts\\python.exe smoke_364.py
"""
import asyncio
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config
from utils import battle_potions as bp


def run():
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

    print("1. heal_amount")
    check("лечит полностью до max", bp.heal_amount(50, 80, 100) == 20)
    check("не выше max", bp.heal_amount(50, 99, 100) == 1)
    check("0 при полном HP", bp.heal_amount(10, 100, 100) == 0)
    check("0 при heal=0", bp.heal_amount(0, 10, 100) == 0)
    check("не отрицательно", bp.heal_amount(10, 120, 100) == 0)

    print("1a. scaled_heal (как в подземелье)")
    check("без бонусов и множителя", bp.scaled_heal(10, 1.0, 0) == 10)
    check("бонус +25%", bp.scaled_heal(10, 1.0, 25) == round(10 * 1.25))
    check("множитель 0.5, минимум 1", bp.scaled_heal(1, 0.5, 0) == 1)

    print("2. can_heal")
    check("полное HP — не тратим", not bp.can_heal(10, 100, 100))
    check("неполное — тратим", bp.can_heal(10, 50, 100))

    print("3. water_restore")
    hp, ap = bp.water_restore(50, 100)
    check("вода: +40 HP", hp == config.CUBE_WATER_HEAL == 40, str(hp))
    check("вода: +10 ОД", ap == config.CUBE_WATER_AP == 10, str(ap))
    hp2, _ = bp.water_restore(90, 100)
    check("вода не выходит за max", hp2 == 10, str(hp2))

    print("3a. Предупреждение при полном HP (тексты ru/en)")
    from utils.localization import STRINGS
    check("potion.run.full_warn ru/en", all(STRINGS["potion.run.full_warn"][l] for l in ("ru", "en")))
    check("potion.btn.confirm ru/en", all(STRINGS["potion.btn.confirm"][l] for l in ("ru", "en")))

    print("4. in_dungeon_run без забега")
    import database.db as db

    async def _no_run():
        import database.db as d
        await d.init_db() if hasattr(d, "init_db") else None
        return await d.in_dungeon_run(999999991)

    try:
        res = asyncio.run(_no_run())
        check("без забега — False", res is False, str(res))
    except Exception as exc:
        check("in_dungeon_run вызывается", False, repr(exc))
    finally:
        try:
            asyncio.run(db.close_db())
        except Exception:
            pass

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if run() else 0)
