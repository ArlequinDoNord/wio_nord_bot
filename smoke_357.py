"""Smoke v0.52.7: враги ледяного куба сильнее врагов Огненного Круговорота.

Проверяет (статы берутся из config.FIRELAB_* — эталон Огненного Круговорота):
1. Имена утверждены владельцем: три базовых, три сильных, Крампус, Торвальд Снелинд.
2. Каждый базовый куба сильнее каждого врага Огненного Круговорота по HP (не ниже максимума огненного), урону и броне.
3. Сильный куба крепче любого базового куба по HP.
4. Саб-босс крепче огненного босса по HP, главный босс — крепче саб-босса.
5. Мастер: имя и звание заданы в config («Кузнец-Отшельник», «Хальвар Исенгар»), текст есть на ru и en.
6. Враги в базе появляются с утверждёнными именами и статами (ensure_cube_placeholder_enemies).

Запуск: .venv\\Scripts\\python.exe smoke_357.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke357.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

FIRE_BASIC = [
    # (HP, урон макс, броня)  — Пугало, Дитя Яблони, Ворон, Хуб
    (25, 5, 1),
    (27, 4, 0),
    (16, 4, 0),
    (24, 4, 0),
]
FIRE_BOSS = (60, 7, 2)  # Мощный Мистер Огненная Тыква


async def run():
    import config
    import database.db as db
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
        print("1. Имена утверждены")
        names = {key: name for key, name, *_ in db.CUBE_PLACEHOLDER_ENEMIES}
        check("базовые — три утверждённых имени",
              [names["cube_basic_1"], names["cube_basic_2"], names["cube_basic_3"]] ==
              ["Осколок Четвёртого Отражения", "Ледяной Сквозняк", "Хрустальный Лисоволк"])
        check("сильные — три утверждённых имени",
              [names["cube_strong_1"], names["cube_strong_2"], names["cube_strong_3"]] ==
              ["Сбившийся Хронометр", "Пленник Погонипа", "Йольский Кот"])
        check("саб-босс — Крампус", names["cube_sub_boss"] == "Крампус, Сборщик Долгов Севера")
        check("главный босс — Торвальд Снелинд", "Торвальд Снелинд" in names["cube_boss"])

        stats = {row[0]: row[2:] for row in db.CUBE_PLACEHOLDER_ENEMIES}
        basics = [stats["cube_basic_1"], stats["cube_basic_2"], stats["cube_basic_3"]]
        strongs = [stats["cube_strong_1"], stats["cube_strong_2"], stats["cube_strong_3"]]
        # (HP, урон мин, урон макс, броня, уклонение)

        print("2. Базовые сильнее огненных")
        ok_hp = all(b[0] >= 1.2 * max(f[0] for f in FIRE_BASIC) for b in basics)
        ok_dmg = all(b[2] > max(f[1] for f in FIRE_BASIC) for b in basics)
        ok_armor = all(b[3] >= max(f[2] for f in FIRE_BASIC) for b in basics)
        check("HP базовых не ниже 1.2× максимума огненных", ok_hp, str([b[0] for b in basics]))
        check("урон базовых выше максимума огненных", ok_dmg, str([b[2] for b in basics]))
        check("броня базовых не ниже огненных", ok_armor, str([b[3] for b in basics]))

        print("3. Сильные крепче базовых")
        check("каждый сильный крепче каждого базового по HP",
              min(s[0] for s in strongs) > max(b[0] for b in basics))
        check("урон сильных выше базовых", min(s[2] for s in strongs) > max(b[2] for b in basics))

        print("4. Боссы")
        check("саб-босс крепче огненного босса", stats["cube_sub_boss"][0] > FIRE_BOSS[0])
        check("главный босс крепче саб-босса", stats["cube_boss"][0] > stats["cube_sub_boss"][0])
        check("главный босс по урону выше огненного", stats["cube_boss"][2] > FIRE_BOSS[1])

        print("5. Мастер")
        check("звание мастера в config", config.CUBE_MASTER_TITLE == "Кузнец-Отшельник")
        check("имя мастера в config", config.CUBE_MASTER_NAME == "Хальвар Исенгар")
        entry = STRINGS.get("cube.run.master", {})
        check("текст мастера на ru и en", bool(entry.get("ru")) and bool(entry.get("en")))

        print("6. Враги в базе")
        await db.ensure_cube_placeholder_enemies()
        row = await db.get_source_enemy_by_key("newyear", "cube_boss", "cube")
        check("главный босс в базе с утверждённым именем",
              row is not None and "Торвальд Снелинд" in row["name"] and int(row["hp"]) == stats["cube_boss"][0])
        row = await db.get_source_enemy_by_key("newyear", "cube_basic_2", "cube")
        check("базовый 2 в базе: статы обновлены", row is not None and int(row["dodge"]) == 18)
        check("враги скрыты (enabled = 0)", row is not None and int(row["enabled"]) == 0)
    finally:
        await db.close_db()

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
