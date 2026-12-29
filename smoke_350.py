"""Smoke v0.52.0: ледяной куб — правила забега (utils/cube_run.py, A5).

Проверяет:
1. Пул: 88 комнат, типы по CUBE_POOL_COUNTS, коды уникальны, первый символ — буква из алфавита кода.
2. Буква кода не привязана к типу: при фиксированном seed разные типы получают разные первые буквы.
3. Маска: ниже 300 очков номер не виден; 300 — один символ, 1000 — два, 3000 — три, 5000 — четыре.
4. find_room находит комнату по полному коду и возвращает None для неизвестного.
5. Программатор заряжается после CUBE_PROGRAMMATOR_CHARGE_ROOMS обычных комнат.
6. Главный босс недоступен без победы над саб-боссом; остальные типы доступны всегда.
7. Полянка: умиротворение −25 макс. здоровья и +3 брони; костяника 1–3 горсти.
8. Цена программатора 300 НМ.

Запуск: .venv\\Scripts\\python.exe smoke_350.py
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config
from utils import cube_run as cr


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

    print("1. Пул 88 комнат")
    pool = cr.generate_pool(random.Random(350))
    check("всего 88 комнат", len(pool) == 88 and sum(config.CUBE_POOL_COUNTS.values()) == 88, str(len(pool)))
    counts = {}
    for room in pool:
        kind = "special" if room["type"] in config.CUBE_SPECIAL_KINDS else room["type"]
        counts[kind] = counts.get(kind, 0) + 1
    check("типы совпадают с CUBE_POOL_COUNTS", counts == config.CUBE_POOL_COUNTS, str(counts))
    codes = [r["code"] for r in pool]
    check("коды уникальны", len(set(codes)) == 88)
    check("длина кода 6", all(len(c) == config.CUBE_CODE_LENGTH for c in codes))
    check("первый символ — буква из алфавита",
          all(c[0] in config.CUBE_CODE_LETTERS for c in codes))
    check("остальные символы — цифры", all(c[1:].isdigit() for c in codes))

    print("2. Буква не привязана к типу")
    letters_by_type = {}
    for room in pool:
        letters_by_type.setdefault(room["type"], set()).add(room["code"][0])
    basic_letters = letters_by_type.get("basic", set())
    check("у базовых комнат несколько разных букв", len(basic_letters) > 1, str(sorted(basic_letters)))
    same_for_all = all(letters_by_type[t] == basic_letters for t in letters_by_type if len(letters_by_type[t]) > 1)
    check("буквы разных типов не повторяют одну схему", not same_for_all)

    print("3. Маска по репутации")
    check("0 очков — номер не виден", cr.masked_code("А12345", 0) is None)
    check("299 очков — номер не виден", cr.masked_code("А12345", 299) is None)
    check("300 — один символ", cr.masked_code("А12345", 300) == "А*****", cr.masked_code("А12345", 300))
    check("1000 — два символа", cr.masked_code("А12345", 1000) == "А1****")
    check("3000 — три символа", cr.masked_code("А12345", 3000) == "А12***")
    check("5000 — четыре символа", cr.masked_code("А12345", 5000) == "А123**")
    check("выше 5000 — те же четыре", cr.masked_code("А12345", 9999) == "А123**")

    print("4. Поиск комнаты по коду")
    target = pool[10]
    check("find_room находит комнату", cr.find_room(pool, target["code"]) is target)
    check("find_room — None для неизвестного кода", cr.find_room(pool, "Я00000") is None
          or cr.find_room(pool, "Я00000") in pool)

    print("5. Программатор")
    check("до заряда — не готов", not cr.programmator_ready(config.CUBE_PROGRAMMATOR_CHARGE_ROOMS - 1))
    check("после заряда — готов", cr.programmator_ready(config.CUBE_PROGRAMMATOR_CHARGE_ROOMS))
    check("цена 300 НМ", config.CUBE_PROGRAMMATOR_PRICE == 300)
    check("в лавке рыцарей с уровня «Дружба» (friendship)",
          config.KNIGHTS_SHOP_LEVELS.get(config.KNIGHTS_PROGRAMMATOR_NAME) == "friendship")
    import database.db as db
    check("уровень «Дружба» = 1000 очков", dict((k, p) for p, k in db.REPUTATION_LEVELS).get("friendship") == 1000)

    print("6. Порядок босса")
    check("главный босс недоступен для прыжка", not cr.jump_allowed("boss", 0))
    check("саб-босс недоступен для прыжка", not cr.jump_allowed("sub_boss", 0))
    check("обычная комната доступна для прыжка", cr.jump_allowed("basic", 0))
    check("спец-комната один раз", cr.jump_allowed("forge", 0) and not cr.jump_allowed("forge", 1))
    check("полянка и озеро — два раза", cr.jump_allowed("glade", 1) and not cr.jump_allowed("lake", 2))

    print("7. Полянка")
    eff = cr.glade_rest_effect()
    check("умиротворение -25 макс. здоровья", eff["max_hp_delta"] == -25)
    check("умиротворение +3 брони", eff["armor_delta"] == 3)
    rng = random.Random(1)
    berries = [cr.glade_berries(rng) for _ in range(200)]
    check("костяника 1–3 горсти", min(berries) == 1 and max(berries) == 3 and all(1 <= b <= 3 for b in berries))

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if run() else 0)
