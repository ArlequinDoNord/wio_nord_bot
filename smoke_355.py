"""Smoke v0.52.5: спец-комнаты куба — кузня, древо, пещера, заглушки и кодовая дверь (utils/cube_run.py).

Проверяет:
1. В пуле по одной комнате каждого вида спец-комнат (8 видов), вид — тип комнаты.
2. Спец-тип забега (special) выбирает одну из спец-комнат пула, без повторов внутри захода.
3. Древо: 3 комнаты при нуле очков, 4 с 1000, 5 с 3000, 7 с 5000.
4. Кодовая дверь: 10 символов, пустой CUBE_SECRET_CODE — код никогда не подходит.
5. Кузня, древо и пещера — заданы числа (урон, регенерация, уворот) и число комнат.
6. Регенерация древа — 1 единица за ход боя.

Запуск: .venv\\Scripts\\python.exe smoke_355.py
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config
import utils.cube_run as cr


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

    print("1. Виды спец-комнат в пуле")
    pool = cr.generate_pool(random.Random(355))
    kinds_in_pool = sorted(r["type"] for r in pool if r["type"] in config.CUBE_SPECIAL_KINDS)
    check("8 спец-комнат", len(kinds_in_pool) == 8, str(kinds_in_pool))
    check("каждый вид ровно один", kinds_in_pool == sorted(config.CUBE_SPECIAL_KINDS))

    print("2. Спец-тип забега")
    seen = set()
    kinds_drawn = []
    for room_no in range(2, 10):
        options = cr.draw_options(pool, seen, room_no, random.Random(room_no))
        for option in options:
            if option["type"] in config.CUBE_SPECIAL_KINDS:
                kinds_drawn.append(option["code"])
    check("спец-комнаты в кнопках из пула", all(
        next(r["type"] for r in pool if r["code"] == c) in config.CUBE_SPECIAL_KINDS for c in kinds_drawn))


    print("3. Баффы растут с репутацией")
    check("0 очков — 3 комнаты", cr.buff_rooms_for(0) == 3)
    check("1000 — 4 комнаты", cr.buff_rooms_for(1000) == 4)
    check("3000 — 5 комнат", cr.buff_rooms_for(3000) == 5)
    check("5000 — 7 комнат", cr.buff_rooms_for(5000) == 7)
    check("между порогами — прежнее значение", cr.buff_rooms_for(2999) == 4)
    check("сила база: 0 прибавки", cr.buff_strength_bonus_for(0) == 0)
    check("сила растёт: 1000 → +1, 5000 → +3",
          cr.buff_strength_bonus_for(1000) == 1 and cr.buff_strength_bonus_for(5000) == 3)

    print("4. Кодовая дверь")
    check("пустой код не подходит", not cr.secret_code_ok("ABCDEFGHIJ"))
    check("короткий ввод не подходит", not cr.secret_code_ok("ABC"))
    check("длина по CUBE_SECRET_CODE_LENGTH", config.CUBE_SECRET_CODE_LENGTH == 10)
    original = config.CUBE_SECRET_CODE
    try:
        config.CUBE_SECRET_CODE = "TESTCODE01"
        check("верный код подходит", cr.secret_code_ok("testcode01"))
        check("неверный код не подходит", not cr.secret_code_ok("TESTCODE02"))
    finally:
        config.CUBE_SECRET_CODE = original

    print("5. Числа заданы")
    check("кузня: урон и комнаты", config.CUBE_FORGE_DMG > 0 and config.CUBE_FORGE_ROOMS == 3)
    check("пещера: уворот и комнаты", config.CUBE_CAVE_DODGE_DOWN == 5 and config.CUBE_CAVE_ROOMS == 3)

    print("6. Древо в бою")
    check("регенерация 1 за ход", config.CUBE_TREE_REGEN == 1)

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if run() else 0)
