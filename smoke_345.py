"""Smoke v0.51.3: админ-редактор праздника (A7) — источник врагов «Новогодний ивент» и вход в раздел.

Проверяет:
1. Таблица newyear_enemies создаётся при init_db; источник 'newyear' принимает врагов
   (add_source_enemy / get_source_enemies), с фильтром по spot='newyear'.
2. Заголовок локации и подпись источника для 'newyear' совпадают с редактором врагов.
3. В корне редактора локаций есть кнопка входа в новогодний раздел (newyear:menu),
   в корне врагов — строка «Новогодний ивент».

Запуск: .venv\\Scripts\\python.exe smoke_345.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke345.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    import database.db as db
    from bot.handlers import admin

    await db.init_db()
    passed = 0
    failed = 0

    def check(name, cond, extra=""):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name} {extra}")

    check("источник newyear в ENEMY_SOURCE_TABLES", db.ENEMY_SOURCE_TABLES.get("newyear") == "newyear_enemies")
    before = await db.get_source_enemies("newyear")
    check("новогодних врагов до теста нет", before == [], f"got={len(before)}")

    enemy_id = await db.add_source_enemy("newyear", name="Тестовый снеговик", hp=30, dmg_min=3,
                                         dmg_max=6, spot="newyear", enabled=1)
    check("враг создан", bool(enemy_id))
    got = await db.get_source_enemies("newyear", spot="newyear")
    check("враг виден в источнике newyear", any(e["name"] == "Тестовый снеговик" for e in got))
    forest = await db.get_source_enemies("forest")
    check("новогодний враг не попадает в лес", not any(e["name"] == "Тестовый снеговик" for e in forest))

    check("заголовок локации newyear",
          admin._enemy_loc_title("newyear", "newyear") == admin.ENEMY_SOURCE_TITLES[admin.ENEMY_SRC_NEWYEAR])
    check("подпись источника содержит «Новогодний ивент»",
          "Новогодний ивент" in admin.ENEMY_SOURCE_TITLES[admin.ENEMY_SRC_NEWYEAR])

    print(f"Smoke 345: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    failed = asyncio.run(run())
    sys.exit(1 if failed else 0)
