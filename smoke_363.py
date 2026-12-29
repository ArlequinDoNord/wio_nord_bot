"""Smoke v0.53.3: правила спец-комнат куба — открытие после саб-босса, древо дважды, вода, дверь, оплот.

Проверяет:
1. До 17-й полянка, барс и кодовая дверь в кнопках не выпадают.
2. После 17-й они выпадают.
3. Программатор: полянка, барс и дверь закрыты до 17-й, открыты после.
4. Древо, полянка, озеро — два посещения; остальные спец-комнаты — одно.
5. Тексты воды, осмотра двери, финальной комнаты и перемещения в оплот есть на ru и en.

Запуск: .venv\\Scripts\\python.exe smoke_363.py
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config
import utils.cube_run as cr
from utils.localization import STRINGS

LATE_ONLY = ("glade", "bars", "secret")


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

    pool = cr.generate_pool(random.Random(363))
    rng = random.Random(363)

    print("1. До 17-й поздние спец-комнаты не выпадают")
    early = set()
    for _ in range(2000):
        for o in cr.draw_options(pool, {}, 10, rng):
            early.add(o["type"])
    check("полянка/барс/дверь до 17-й не выпадают", not (set(LATE_ONLY) & early), str(early & set(LATE_ONLY)))

    print("2. После 17-й выпадают")
    late = set()
    for _ in range(2000):
        for o in cr.draw_options(pool, {}, 20, rng):
            late.add(o["type"])
    check("после 17-й полянка/барс/дверь появляются", set(LATE_ONLY) <= late, str(late & set(LATE_ONLY)))

    print("3. Программатор")
    check("полянка до 17-й закрыта", not cr.jump_allowed("glade", 0, 10))
    check("барс до 17-й закрыт", not cr.jump_allowed("bars", 0, 17))
    check("дверь до 17-й закрыта", not cr.jump_allowed("secret", 0, 5))
    check("полянка после 17-й открыта", cr.jump_allowed("glade", 0, 18))
    check("барс после 17-й открыт", cr.jump_allowed("bars", 0, 18))

    print("4. Посещения")
    check("древо два раза", cr.jump_allowed("tree", 1, 20) and not cr.jump_allowed("tree", 2, 20))
    check("озеро два раза", cr.jump_allowed("lake", 1) and not cr.jump_allowed("lake", 2))
    check("кузница (спец) один раз", cr.jump_allowed("forge", 0) and not cr.jump_allowed("forge", 1))

    print("5. Тексты")
    keys = ("cube.btn.water", "cube.run.water_done", "cube.run.secret_look", "cube.run.final_room",
            "cube.btn.move_outpost", "cube.prog.pull", "cube.alert.water_used")
    check("тексты на ru и en", all(STRINGS.get(k, {}).get("ru") and STRINGS.get(k, {}).get("en") for k in keys))
    check("вода даёт 40 HP и 10 ОД", config.CUBE_WATER_HEAL == 40 and config.CUBE_WATER_AP == 10)

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if run() else 0)
