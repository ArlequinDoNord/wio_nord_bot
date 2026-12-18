# -*- coding: utf-8 -*-
"""Smoke 318 — ушиб руки после отскока топора: +ARM_HURT_AP ОД на следующие ARM_HURT_ATTEMPTS
попыток рубки дерева и добычи руды.

Правила (решение владельца):
- отскок топора в плечо ставит счётчик на ARM_HURT_ATTEMPTS попыток;
- каждая состоявшаяся попытка рубки или руды уменьшает счётчик;
- пока счётчик > 0, стоимость попытки +ARM_HURT_AP ОД (рубка и руда);
- счётчик не уходит ниже нуля; показ цены счётчик не меняет.

Прогон: .\\.venv\\Scripts\\python.exe smoke_318.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke318.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    from database.db import (init_db, close_db, add_user, bump_achievement,
                             gather_ap_cost, set_arm_hurt, consume_arm_hurt,
                             arm_hurt_left)
    from config import LOGGING_AP_COST, MINE_AP_COST, ARM_HURT_ATTEMPTS, ARM_HURT_AP

    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"  OK  {name}")
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        await init_db()
        U = 9992318
        await add_user(U, "arm318", "Рука", "Тест")

        print("\n1. Без ушиба — базовая цена")
        check("рубка 12", await gather_ap_cost(U, "logging", LOGGING_AP_COST) == 12)
        check("руда 12", await gather_ap_cost(U, "mining", MINE_AP_COST) == 12)
        check("счётчик 0", await arm_hurt_left(U) == 0)

        print("\n2. Отскок топора ставит счётчик")
        await set_arm_hurt(U, ARM_HURT_ATTEMPTS)
        check("счётчик = 3", await arm_hurt_left(U) == ARM_HURT_ATTEMPTS)
        check("рубка дороже на 3 (15)",
              await gather_ap_cost(U, "logging", LOGGING_AP_COST) == 12 + ARM_HURT_AP)
        check("руда дороже на 3 (15)",
              await gather_ap_cost(U, "mining", MINE_AP_COST) == 12 + ARM_HURT_AP)
        check("показ цены счётчик не меняет",
              await arm_hurt_left(U) == ARM_HURT_ATTEMPTS)

        print("\n3. Каждая состоявшаяся попытка уменьшает счётчик")
        await consume_arm_hurt(U)
        check("после 1 попытки осталось 2", await arm_hurt_left(U) == 2)
        check("всё ещё дороже", await gather_ap_cost(U, "mining", MINE_AP_COST) == 12 + ARM_HURT_AP)
        await consume_arm_hurt(U)
        await consume_arm_hurt(U)
        check("после 3 попыток счётчик 0", await arm_hurt_left(U) == 0)
        check("цена вернулась к 12", await gather_ap_cost(U, "logging", LOGGING_AP_COST) == 12)

        print("\n4. Счётчик не уходит ниже нуля")
        await consume_arm_hurt(U)
        check("лишнее списание даёт 0", await arm_hurt_left(U) == 0)

        print("\n5. Сочетание с достижением: бонус складывается с надбавкой")
        await bump_achievement(U, "logging", 50)
        await set_arm_hurt(U, 2)
        check("уровень 2 (−1) + ушиб (+3) = 14",
              await gather_ap_cost(U, "logging", LOGGING_AP_COST) == 14)

        print("\n6. Минимум 1 ОД сохраняется")
        check("база 1 − 1 (уровень) + 3 (ушиб) = 3", await gather_ap_cost(U, "logging", 1) == 3)
    finally:
        await close_db()

    print(f"\nИТОГО: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
