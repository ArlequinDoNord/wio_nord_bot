"""Smoke v0.52.4: программатор куба — ввод полного кода, прыжок и хвост забега (utils/cube_run.py).

Проверяет:
1. valid_code: правильный код принимается, неправильный (длина, буква, цифры) отклоняется.
2. build_tail_types: без победы над саб-боссом главный босс в хвосте не появляется; саб-босс в 17-й, если его не побеждали.
3. После победы над саб-боссом босс в 25-й (если хвост до неё доходит).
4. replan_tail: голова забега (до прыжка) не меняется, коды в хвосте не повторяются.
5. Цель прыжка: find_room по полному коду; босса в хвост по прыжку не ставим.
6. Заряд: программатор готов после CUBE_PROGRAMMATOR_CHARGE_ROOMS обычных комнат.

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

    print("2. Хвост без саб-босса")
    rng = random.Random(354)
    tail = cr.build_tail_types(4, False, rng)
    pos_types = {i + 6: t for i, t in enumerate(tail)}
    check("саб-босс в 17-й, пока не побеждён", pos_types.get(17) == "sub_boss", str(pos_types.get(17)))
    check("босса в хвосте нет без победы над саб-боссом", "boss" not in tail)

    print("3. Хвост после победы над саб-боссом")
    tail = cr.build_tail_types(4, True, random.Random(354))
    pos_types = {i + 6: t for i, t in enumerate(tail)}
    check("саб-босса в 17-й нет после победы", pos_types.get(17) != "sub_boss")
    check("босс в 25-й после победы", pos_types.get(25) == "boss", str(pos_types.get(25)))

    print("4. replan_tail")
    pool = cr.generate_pool(random.Random(354))
    types = cr.build_run_types(random.Random(354))
    codes = cr.pick_run_codes(types, pool, random.Random(354))
    index = 9
    new_codes, new_types = cr.replan_tail(codes, types, index, pool, False, random.Random(7))
    check("длина забега сохранена", len(new_codes) == config.CUBE_RUN_ROOMS and len(new_types) == config.CUBE_RUN_ROOMS)
    check("голова без изменений", new_codes[:index + 1] == codes[:index + 1] and new_types[:index + 1] == types[:index + 1])
    check("коды в хвосте уникальны", len(set(new_codes)) == len(new_codes))

    print("5. Поиск цели прыжка")
    check("полный код найден", cr.find_room(pool, pool[3]["code"]) is pool[3])
    boss = next(r for r in pool if r["type"] == "boss")
    check("босс находится по коду, но прыжок на него запрещён в обработчике", cr.find_room(pool, boss["code"]) is boss)

    print("6. Заряд программатора")
    need = config.CUBE_PROGRAMMATOR_CHARGE_ROOMS
    check("до заряда — не готов", not cr.programmator_ready(need - 1))
    check("после заряда — готов", cr.programmator_ready(need))

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if run() else 0)
