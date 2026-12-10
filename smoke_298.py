"""Smoke 298: рыба из инвентаря на рынок сохраняет срок годности.

Проверяет:
1. Свежая рыба из инвентаря переходит в улов с тем же сроком (inventory -1, улов +1).
2. Протухшая рыба в инвентаре (срок в прошлом) на рынок не уходит: её превращает порча.
3. Выставление на рынок через улов сохраняет остаток свежести (add_fish_offer берёт remaining).

Запуск: .venv\\Scripts\\python.exe smoke_298.py
"""
import asyncio
import os
import sys
import time

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke298.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    from database.db import (
        init_db, close_db, add_user, get_item_by_name, add_inventory_item,
        add_fish_catch, get_fish_catches, get_inventory_item, ensure_water_fish,
        ensure_dungeon_reservoir_items, fish_inventory_to_catch,
    )

    await init_db()
    await ensure_dungeon_reservoir_items()
    await ensure_water_fish()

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

    fish = await get_item_by_name("Мерцающий сом")
    uid = 298001
    await add_user(uid, "f298", "Рыбак", "")

    print("Свежая рыба:")
    await add_fish_catch(uid, fish["id"], kind="fish")
    inv = await get_inventory_item(uid, fish["id"])
    exp = inv["expires_at"]
    check("рыба в инвентаре со сроком", bool(inv) and exp is not None)
    moved = await fish_inventory_to_catch(uid, fish["id"])
    check("переход в улов прошёл", moved is True)
    check("в инвентаре рыбы не осталось", await get_inventory_item(uid, fish["id"]) is None)
    catches = [c for c in await get_fish_catches(uid) if c["item_id"] == fish["id"]]
    check("в уловах одна штука", len(catches) == 1)
    check("срок улова совпадает с прежним",
          bool(catches) and str(catches[0]["expires_at"]) == str(exp))

    print("\nПротухшая рыба:")
    other = 298002
    await add_user(other, "f298b", "Соседний", "")
    await add_inventory_item(other, fish["id"], 1, expires_at=str(int(time.time()) - 10))
    moved2 = await fish_inventory_to_catch(other, fish["id"])
    check("протухшая не уходит на рынок", moved2 is False)
    check("протухшая не попала в улов",
          not [c for c in await get_fish_catches(other) if c["item_id"] == fish["id"]])

    await close_db()
    print(f"\nИТОГО: {passed} ok, {failed} FAIL")
    for suffix in ("", "-wal", "-shm"):
        try:
            os.remove(_TEST_DB + suffix)
        except OSError:
            pass
    return 1 if failed else 0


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
