"""Smoke v0.52.4 (обновлён v0.53.2): программатор куба — полный код, заряд и правила прыжка.

Проверяет:
1. valid_code: правильный код принимается, неправильный (длина, буква, цифры) отклоняется.
2. Заряд: программатор готов после CUBE_PROGRAMMATOR_CHARGE_ROOMS обычных комнат.
3. Прыжок: боссы недоступны, спец-комнаты — один раз, полянка и озеро — два раза, обычные — без ограничений.
4. Цель прыжка находится по полному коду (find_room).
5. Перед 17-й и 25-й прыжок не выполняется (это проверяет обработчик; здесь — константы комнат).

Запуск: .venv\\Scripts\\python.exe smoke_354.py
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

    print("1. Формат кода")
    check("правильный код", cr.valid_code("А12345"))
    check("строчная буква тоже", cr.valid_code("а12345"))
    check("короткий", not cr.valid_code("А1234"))
    check("длинный", not cr.valid_code("А123456"))
    check("буква вместо цифр", not cr.valid_code("А12Б45"))
    check("латиница в начале", not cr.valid_code("A12345"))
    check("пусто", not cr.valid_code(""))

    print("2. Заряд программатора")
    need = config.CUBE_PROGRAMMATOR_CHARGE_ROOMS
    check("до заряда — не готов", not cr.programmator_ready(need - 1))
    check("после заряда — готов", cr.programmator_ready(need))

    print("3. Правила прыжка")
    check("главный босс недоступен", not cr.jump_allowed("boss", 0))
    check("саб-босс недоступен", not cr.jump_allowed("sub_boss", 0))
    check("обычная комната — без ограничений", cr.jump_allowed("basic", 0) and cr.jump_allowed("basic", 3))
    check("спец-комната — один раз", cr.jump_allowed("forge", 0) and not cr.jump_allowed("forge", 1))
    check("полянка — два раза", cr.jump_allowed("glade", 1) and not cr.jump_allowed("glade", 2))
    check("озеро — два раза", cr.jump_allowed("lake", 1) and not cr.jump_allowed("lake", 2))

    print("4. Поиск цели по полному коду")
    pool = cr.generate_pool(random.Random(354))
    check("полный код найден", cr.find_room(pool, pool[3]["code"]) is pool[3])
    check("неизвестный код — None", cr.find_room(pool, "Я00000") is None)

    print("5. Номера боссов")
    check("саб-босс в 17-й", config.CUBE_SUB_BOSS_ROOM == 17)
    check("главный босс в 25-й", config.CUBE_BOSS_ROOM == 25)

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if run() else 0)
