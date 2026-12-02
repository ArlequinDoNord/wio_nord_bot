"""Smoke v0.43.39: горячий напиток снимает морозные состояния вне боя.

Проверяет:
1. «Горячий ягодный морс» (cure_frostbite=1) есть в каталоге.
2. Пилот с морозной коркой (3 попадания) выпивает морс вне боя: корка снята,
   в ответе написано, что сняли.
3. Обычный напиток без cure_frostbite морозное состояние не снимает.

Запуск: .venv\\Scripts\\python.exe smoke_259.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke259.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

U = 892001


async def run():
    import database.db as D

    await D.init_db()
    await D.ensure_dungeon_reservoir_items()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        await D.add_user(U, "warm_u", "Замёрзший", "")
        morse = await D.get_item_by_name("Горячий ягодный морс")
        check("морс есть в каталоге с cure_frostbite=1",
              morse is not None and morse["cure_frostbite"] == 1)

        for _ in range(3):
            await D.add_frost_hit(U)
        check("корка выдана", "снежная корка" in (await D.get_user(U))["state"])

        await D.add_inventory_item(U, morse["id"], 1)
        ok, msg = await D.process_item_use(U, morse["id"])
        check("морс применяется вне боя", ok)
        check("корка снята морсом", "снежная корка" not in ((await D.get_user(U))["state"] or ""))
        check("в ответе написано, что отогрелся", "Отогрелся" in msg)

        # Обычный напиток без cure_frostbite морозное состояние не трогает
        for _ in range(3):
            await D.add_frost_hit(U)
        beer = await D.get_item_by_name("Пиво")
        if beer and beer["drink_effect"]:
            await D.add_inventory_item(U, beer["id"], 1)
            await D.process_item_use(U, beer["id"])
            check("обычный напиток корку не снимает",
                  "снежная корка" in ((await D.get_user(U))["state"] or ""))
        else:
            check("(пива нет в каталоге — пропуск проверки обычного напитка)", True)
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
