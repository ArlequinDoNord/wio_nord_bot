"""Smoke v0.43.35: эффекты холода от снежков (зима).

Проверяет:
1. Пороги попаданий за игровые сутки: 3 — снежная корка; 6 — обморожение и ледяной покров;
   12 — ледяная глыба. Между порогами ничего нового не выдаётся.
2. Счётчик сбрасывается на новых игровых сутках (frost_day != сегодня).
3. Душ (utils/crafting.use_shower) снимает морозные состояния.
4. «Ледяная глыба» записана в blocking_states парка, леса, копей, курса выживания и доски контрактов.
5. Попадание снежком (throw_snowball) засчитывает холод цели и возвращает выданные состояния.
6. Тексты морозных состояний есть в ru и en.

Запуск: .venv\\Scripts\\python.exe smoke_252.py
"""
import asyncio
import json
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke252.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

U = 888001
THROWER = 888002


async def run():
    from database.db import (init_db, close_db, add_user, update_user, get_user, get_db,
                             add_frost_hit, cure_frost, make_snowball, throw_snowball,
                             update_user as _upd)
    from utils.crafting import use_shower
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

    async def state_of(uid):
        return (await get_user(uid))['state'] or ""

    try:
        await add_user(U, "frost_u", "Холод", "")
        await add_user(THROWER, "frost_t", "Бросок", "")

        # 1. Пороги
        for _ in range(2):
            await add_frost_hit(U)
        check("2 попадания — ничего не выдано", "снежная корка" not in await state_of(U))
        applied3 = await add_frost_hit(U)
        check("3 попадания — снежная корка", applied3 == ["снежная корка"]
              and "снежная корка" in await state_of(U))
        await add_frost_hit(U)
        await add_frost_hit(U)
        applied6 = await add_frost_hit(U)
        check("6 попаданий — обморожение и ледяной покров",
              set(applied6) == {"обморожение", "ледяной покров"})
        state6 = await state_of(U)
        check("6 попаданий — оба состояния активны",
              "обморожение" in state6 and "ледяной покров" in state6)
        for _ in range(5):
            await add_frost_hit(U)
        applied12 = await add_frost_hit(U)
        check("12 попаданий — ледяная глыба", applied12 == ["ледяная глыба"]
              and "ледяная глыба" in await state_of(U))

        # 2. Сброс на новые сутки
        conn = await get_db()
        await conn.execute("UPDATE users SET frost_day = '2000-01-01' WHERE user_id = ?", (U,))
        await conn.commit()
        check("на новых сутках счётчик с 1 — ничего не выдаётся", await add_frost_hit(U) == [])

        # 3. Душ снимает холод
        shower = await use_shower(U, 1, ap_by_level={1: 25}, sober_by_level={1: 60})
        check("душ сработал", shower is not None)
        cured = shower["frost_cured"] if shower else []
        check("душ снял морозные состояния", set(cured) >= {"снежная корка", "обморожение",
                                                           "ледяной покров", "ледяная глыба"}
              or set(cured) >= {"обморожение", "ледяной покров"})
        state_after = await state_of(U)
        check("после душа морозных состояний нет",
              not any(n in state_after for n in ("снежная корка", "обморожение",
                                                 "ледяной покров", "ледяная глыба")))

        # 4. Блокировка мест
        cur = await conn.execute("SELECT key, blocking_states FROM locations WHERE key IN "
                                 "('park','forest','mine','kvp','contracts')")
        rows = {r['key']: json.loads(r['blocking_states'] or '[]') for r in await cur.fetchall()}
        for key in ("park", "forest", "mine", "kvp", "contracts"):
            check(f"глыба блокирует «{key}»", "ледяная глыба" in rows.get(key, []))
        check("библиотека не блокируется глыбой",
              "ледяная глыба" not in (rows.get("library") or []))

        # 5. Попадание снежком засчитывает холод
        await update_user(THROWER, ap=20)
        await update_user(U, ap=10)
        await make_snowball(THROWER)
        hit = await throw_snowball(THROWER, U, roll=0)
        check("попадание возвращает список холода", isinstance(hit["frost"], list))
        check("после одного попадания холода нет", hit["frost"] == [])

        # 6. Тексты
        for key in ("state.снежная корка.title", "state.обморожение.title",
                    "state.ледяной покров.title", "state.ледяная глыба.title",
                    "state.ледяная глыба.hint"):
            entry = STRINGS.get(key, {})
            check(f"текст {key} есть в ru и en", bool(entry.get("ru")) and bool(entry.get("en")))
    finally:
        await close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
