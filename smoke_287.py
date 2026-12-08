"""Smoke v0.46.1: снежки — объявления в общий чат только по первому результату на цели.

Правило (решение владельца 2026-12-08):
- Первое попадание в крепость цели — объявление «начал атаку на…»; дальше попадания в крепость
  в чат не выводятся, пока крепость не падёт.
- После падения крепости (или если крепости не было) — первое результативное попадание в пилота
  (ОД сняты) объявляется; дальше попадания в того же пилота в чат не выводятся.
- Смена цели начинает правило заново (в том числе промахом по новой цели).
- Промах в чат не выводится.

Запуск: .venv\\Scripts\\python.exe smoke_287.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke287.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

A, B, C, D = 901501, 901502, 901503, 901504


async def run():
    import database.db as DB

    await DB.init_db()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        for uid, nm in ((A, "Метатель"), (B, "Цель-А"), (C, "Цель-Б"), (D, "Цель-В")):
            await DB.add_user(uid, f"snow287_{uid}", nm, "")
        conn = await DB.get_db()
        await conn.execute("UPDATE users SET ap = 500 WHERE user_id = ?", (A,))
        await conn.commit()

        async def throw(target, roll):
            await DB.make_snowball(A)
            return await DB.throw_snowball(A, target, roll=roll)

        # 1. Цель B без крепости: первый результат объявляется, дальше — нет.
        r1 = await throw(B, 0)
        check("B: первое попадание в пилота объявляется", r1["hit"] and r1["chat_hit"] and not r1["chat_fort"])
        r2 = await throw(B, 0)
        check("B: второе попадание в того же пилота не объявляется", r2["hit"] and not r2["chat_hit"])
        r3 = await throw(B, 99.9)
        check("B: промах не объявляется", not r3["hit"] and not r3["chat_hit"] and not r3["chat_fort"])

        # 2. Цель C с крепостью (2 принятия): попадания в крепость объявляются один раз.
        await conn.execute("INSERT OR REPLACE INTO snow_defense (user_id, snowmen, fort, fort_absorb) "
                           "VALUES (?, 0, 1, 2)", (C,))
        await conn.commit()
        c1 = await throw(C, 0)
        check("C: первое попадание в крепость — «начал атаку»", c1["absorbed"] and c1["chat_fort"])
        check("C: при первом попадании в крепость пилот не объявлен", not c1["chat_hit"])
        c2 = await throw(C, 0)
        check("C: второе попадание в крепость (она падает) — не объявляется",
              c2["absorbed"] and c2["fort_destroyed"] and not c2["chat_fort"])
        c3 = await throw(C, 0)
        check("C: после падения крепости первый результат по пилоту объявляется",
              c3["hit"] and not c3["absorbed"] and c3["chat_hit"])
        c4 = await throw(C, 0)
        check("C: следующие попадания в пилота не объявляются", c4["hit"] and not c4["chat_hit"])

        # 3. Смена цели назад на B: правило начинается заново.
        b4 = await throw(B, 0)
        check("смена цели на B: объявление снова", b4["hit"] and b4["chat_hit"])

        # 4. Промах по новой цели D тоже меняет фокус: возврат на B объявляется снова.
        await throw(D, 99.9)
        b5 = await throw(B, 0)
        check("промах по D, затем B: объявление на B снова", b5["hit"] and b5["chat_hit"])

        # 5. Цель с крепостью, на которую смена цели: крепость объявляется заново.
        await conn.execute("INSERT OR REPLACE INTO snow_defense (user_id, snowmen, fort, fort_absorb) "
                           "VALUES (?, 0, 1, 3)", (D,))
        await conn.commit()
        d1 = await throw(D, 0)
        check("D: крепость объявляется при первом попадании", d1["chat_fort"])
        d2 = await throw(D, 0)
        check("D: вторая попытка в крепость не объявляется", d2["absorbed"] and not d2["chat_fort"])
    finally:
        await DB.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
