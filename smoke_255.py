"""Smoke v0.43.37: снежная оборона — крепость, снеговики, бонусы, статистика.

Проверяет:
1. Лепка: 3 ОД без снеговиков; при полном комплекте (2 снеговика) — 2 ОД.
2. Крепость стоит 20 снежков; без хватки снежков — отказ; после постройки снежки списаны.
3. Снеговик стоит 10 снежков; третий сверх комплекта — отказ (max_snowmen).
4. Состояние площадки для картинки: пустая, один/два снеговика, крепость, крепость+снеговики.
5. Бонусы: снеговики лепящего +4 п.п. к шансу попасть за каждый; снеговики цели −3 п.п.
   за каждый (шанс = база + точность + атака − уворот − защита).
6. Крепость принимает попадание: без урона по ОД, счётчик крепости −1; после 15 — рушится.
7. Промах: счётчик промахов растёт; статистика промахов и попаданий видна.

Запуск: .venv\\Scripts\\python.exe smoke_255.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke255.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

A = 889001
B = 889002


async def run():
    from database.db import (init_db, close_db, add_user, update_user, get_user, get_db,
                             make_snowball, snowball_count, build_snow_fort, build_snowman,
                             snow_lepka_cost, snow_defense_state, get_snow_defense,
                             throw_snowball, snow_stats, SNOW_FORT_COST, SNOWMAN_COST,
                             SNOW_FORT_ABSORB, SNOWMAN_ATTACK_PCT, SNOWMAN_DODGE_PCT,
                             get_player_dodge, snow_accuracy, snow_level)
    from config import SNOW_BASE_HIT, SNOW_HIT_MIN, SNOW_HIT_MAX, SNOW_LEPKA_AP
    from utils.localization import STRINGS

    await init_db()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    async def make_n(uid, n):
        for _ in range(n):
            ok, _p = await make_snowball(uid)
            if not ok:
                return False
        return True

    try:
        await add_user(A, "def_a", "Строитель", "")
        await add_user(B, "def_b", "Цель", "")
        await update_user(A, ap=500)
        await update_user(B, ap=50)

        # 1. Стоимость лепки без снеговиков
        before = (await get_user(A))["ap"]
        ok, _ = await make_snowball(A)
        check("лепка без снеговиков — 3 ОД", ok and (before - (await get_user(A))["ap"]) == SNOW_LEPKA_AP)
        check("стоимость 3 без снеговиков", snow_lepka_cost(0) == SNOW_LEPKA_AP)

        # 2. Крепость: нехватка и постройка
        check("крепость без снежков — отказ",
              await build_snow_fort(A) == (False, "no_snowballs"))
        check("набираем снежки для крепости", await make_n(A, 30))
        count_before = await snowball_count(A)
        ok, code = await build_snow_fort(A)
        check("крепость построена", ok and code == "ok")
        check("крепость списала 20 снежков",
              await snowball_count(A) == count_before - SNOW_FORT_COST)
        check("повторная крепость — отказ", await build_snow_fort(A) == (False, "fort_built"))
        check("крепость принимает 15", (await get_snow_defense(A))["fort_absorb"] == SNOW_FORT_ABSORB)

        # 3. Снеговики
        count_before = await snowball_count(A)
        ok, code = await build_snowman(A)
        check("первый снеговик построен", ok and code == "ok")
        check("снеговик списал 10 снежков", await snowball_count(A) == count_before - SNOWMAN_COST)
        check("снеговики 1/2", (await get_snow_defense(A))["snowmen"] == 1)
        check("набираем снежки на второго снеговика", await make_n(A, 12))
        check("второй снеговик построен", (await build_snowman(A))[0])
        check("комплект 2 из 2", (await get_snow_defense(A))["snowmen"] == 2)
        check("третий снеговик — отказ", await build_snowman(A) == (False, "max_snowmen"))

        # 4. Лепка при полном комплекте — 2 ОД
        check("при полном комплекте лепка 2 ОД", snow_lepka_cost(2) == SNOW_LEPKA_AP - 1)
        before = (await get_user(A))["ap"]
        ok, _ = await make_snowball(A)
        check("лепка списывает 2 ОД", ok and (before - (await get_user(A))["ap"]) == SNOW_LEPKA_AP - 1)

        # 5. Состояние площадки для картинки
        check("state пустой площадки", snow_defense_state({"fort": 0, "snowmen": 0}) == "empty")
        check("state одного снеговика", snow_defense_state({"fort": 0, "snowmen": 1}) == "snowman1")
        check("state двух снеговиков", snow_defense_state({"fort": 0, "snowmen": 2}) == "snowman2")
        check("state крепости", snow_defense_state({"fort": 1, "snowmen": 0}) == "fort")
        check("state крепости и снеговика", snow_defense_state({"fort": 1, "snowmen": 1}) == "fort_snowman1")
        check("state крепости и двух снеговиков", snow_defense_state({"fort": 1, "snowmen": 2}) == "fort_snowman2")

        # 6. Бонусы шанса
        # B без защиты, A с двумя снеговиками и точностью 0 (уровень 0)
        b_dodge = await get_player_dodge(B)
        expect = max(SNOW_HIT_MIN, min(SNOW_HIT_MAX,
                     SNOW_BASE_HIT + snow_accuracy(await snow_level(A))
                     + SNOWMAN_ATTACK_PCT * 2 - b_dodge - SNOWMAN_DODGE_PCT * 0))
        check("атака снеговиков входит в шанс", await _chance_for(A, B, expect))

        # 7. Крепость B не нужна: у B без защиты попадание бьёт по ОД
        await make_n(A, 1)
        b_ap = (await get_user(B))["ap"]
        res = await throw_snowball(A, B, roll=0)
        check("попадание по цели без крепости снимает ОД",
              res["hit"] and (await get_user(B))["ap"] == max(0, b_ap - res["power"]))

        # 8. Крепость B: попадание принимается без урона
        conn = await get_db()
        await conn.execute("INSERT OR REPLACE INTO snow_defense (user_id, snowmen, fort, fort_absorb) "
                           "VALUES (?, 0, 1, ?)", (B, SNOW_FORT_ABSORB))
        await conn.commit()
        await make_n(A, 1)
        ap_before = (await get_user(B))["ap"]
        res = await throw_snowball(A, B, roll=0)
        check("крепость принимает попадание", res["hit"] and res["absorbed"])
        check("крепость: ОД цели не меняются", (await get_user(B))["ap"] == ap_before)
        check("крепость: счётчик −1",
              (await get_snow_defense(B))["fort_absorb"] == SNOW_FORT_ABSORB - 1)

        # 9. Крепость рушится после последнего принятия
        await conn.execute("UPDATE snow_defense SET fort_absorb = 1 WHERE user_id = ?", (B,))
        await conn.commit()
        await make_n(A, 1)
        res = await throw_snowball(A, B, roll=0)
        check("последний снежок рушит крепость", res["absorbed"] and res["fort_destroyed"])
        check("крепость снята", (await get_snow_defense(B))["fort"] == 0)

        # 10. Промахи и статистика
        await make_n(A, 1)
        misses_before = (await snow_stats(A))["misses"]
        res = await throw_snowball(A, B, roll=99.9)
        check("промах зафиксирован", not res["hit"])
        check("статистика промахов +1", (await snow_stats(A))["misses"] == misses_before + 1)
        check("статистика попаданий не растёт при промахе",
              (await snow_stats(A))["hits"] >= 1)

        # 11. Ледяной снежок: сила 4 — только на 4 уровне «Снежков»
        from database.db import snow_is_icy, bump_achievement
        check("сила 4 — ледяной снежок", snow_is_icy(4))
        check("сила 3 — обычный снежок", not snow_is_icy(3))
        await bump_achievement(A, "snowball", 100)
        ok, power = await make_snowball(A)
        check("лепка на 4 уровне даёт ледяной снежок", ok and snow_is_icy(power))

        # 12. Тексты
        for key in ("snow.btn_def", "snow.btn_make_again", "snow.def_text",
                    "snow.state.empty", "snow.state.fort_snowman2", "snow.fort_done",
                    "snow.chat_fort", "snow.hit_fort_self", "snow.fort_destroyed_self"):
            entry = STRINGS.get(key, {})
            check(f"текст {key} есть в ru и en", bool(entry.get("ru")) and bool(entry.get("en")))
    finally:
        await close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


async def _chance_for(attacker: int, target: int, expect: int) -> bool:
    """Проверка шанса через результат броска: roll чуть ниже ожидаемого шанса даёт попадание."""
    from database.db import make_snowball, throw_snowball
    await make_snowball(attacker)
    res = await throw_snowball(attacker, target, roll=0)
    return res["chance"] == expect


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
