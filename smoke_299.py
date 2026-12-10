"""Smoke 299: атомарность списаний и добавлений (аудит P1).

Проверяет:
1. Параллельные add_inventory_item по одному предмету не падают и дают точную сумму.
2. remove_ap с нехваткой ОД возвращает False и баланс не меняет.
3. remove_inventory_item с нехваткой возвращает False и количество не меняет.
4. remove_ap на точную сумму обнуляет баланс без отрицательных значений.

Запуск: .venv\\Scripts\\python.exe smoke_299.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke299.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    from database.db import (
        init_db, close_db, add_user, get_item_by_name, add_inventory_item,
        get_inventory_item, remove_inventory_item, remove_ap, get_user,
        ensure_dungeon_reservoir_items,
    )

    await init_db()
    await ensure_dungeon_reservoir_items()

    passed = 0
    failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"  ok   {name}")
        else:
            failed += 1
            print(f"  FAIL {name}")

    item = await get_item_by_name("Мерцающий сом")
    uid = 299001
    await add_user(uid, "a299", "Атом", "")

    print("Параллельные добавления:")
    results = await asyncio.gather(
        *[add_inventory_item(uid, item["id"], 1) for _ in range(20)],
        return_exceptions=True)
    errors = [r for r in results if isinstance(r, Exception)]
    check("20 параллельных добавлений без ошибок", not errors)
    inv = await get_inventory_item(uid, item["id"])
    check("количество ровно 20", bool(inv) and int(inv["quantity"]) == 20)

    print("\nНехватка при списании инвентаря:")
    check("списать 25 при 20 — отказ", await remove_inventory_item(uid, item["id"], 25) is False)
    inv = await get_inventory_item(uid, item["id"])
    check("количество не изменилось", bool(inv) and int(inv["quantity"]) == 20)

    print("\nОД:")
    await conn_set_ap(uid, 5)
    before = int((await get_user(uid))["ap"])
    check("списать больше ОД — отказ", await remove_ap(uid, before + 10) is False)
    check("баланс ОД не изменился", int((await get_user(uid))["ap"]) == before)
    check("точная сумма списывается", await remove_ap(uid, before) is True)
    check("баланс обнулён, не ниже нуля", int((await get_user(uid))["ap"]) == 0)

    print("\nРазделка без частичного списания:")
    from database.db import consume_cuttable
    uid3 = 299003
    await add_user(uid3, "c299", "Резак", "")
    await add_inventory_item(uid3, item["id"], 2)
    check("нехватка для разделки — отказ", await consume_cuttable(uid3, item["id"], 3) is False)
    check("при отказе инвентарь не тронут",
          int((await get_inventory_item(uid3, item["id"]))["quantity"]) == 2)
    check("хватает — списание проходит", await consume_cuttable(uid3, item["id"], 2) is True)
    check("после списания предмета нет", await get_inventory_item(uid3, item["id"]) is None)

    await close_db()
    print(f"\nИТОГО: {passed} ok, {failed} FAIL")
    for suffix in ("", "-wal", "-shm"):
        try:
            os.remove(_TEST_DB + suffix)
        except OSError:
            pass
    return 1 if failed else 0


async def conn_set_ap(uid: int, value: int):
    from database.db import get_db
    conn = await get_db()
    await conn.execute("UPDATE users SET ap = ? WHERE user_id = ?", (value, uid))
    await conn.commit()


if __name__ == "__main__":
    _code = 0
    try:
        _code = asyncio.run(run()) or 0
    except Exception:
        import traceback
        traceback.print_exc()
        _code = 1
    finally:
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(_code)
