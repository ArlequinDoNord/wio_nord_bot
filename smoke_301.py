"""Smoke 301: корзины суточного лимита казны (v0.48).

Проверяет:
1. Каждый предмет попадает в свою корзину: рыба, мясо, грибы и ягоды, субпродукт, готовое блюдо;
   напиток/яд и прочее — без лимита.
2. Лимиты корзин: рыба 500, мясо 300, субпродукт 300, блюдо 400; грибы — настройка леса (250).
3. Выручка одной корзины не уменьшает другую.
4. Субпродукты разделки упираются в свой лимит (обход лимита закрыт).
5. Новые сутки обнуляют корзину.

Запуск: .venv\\Scripts\\python.exe smoke_301.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke301.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    from database.db import (
        init_db, close_db, add_user, get_item_by_name, get_db,
        ensure_dungeon_reservoir_items, ensure_water_fish, ensure_forest_items,
        ensure_cooked_base_dishes, ensure_cutting_items, ensure_life_items,
        sale_bucket, sale_left, add_sale_amount, sale_amount, ensure_recipes,
    )
    from bot.handlers.inventory import _bucket_cap

    await init_db()
    await ensure_life_items()
    await ensure_dungeon_reservoir_items()
    await ensure_water_fish()
    await ensure_forest_items()
    await ensure_cutting_items()
    await ensure_cooked_base_dishes()
    await ensure_recipes()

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

    async def bucket_of(name):
        it = await get_item_by_name(name)
        return await sale_bucket(it) if it else "NO_ITEM"

    print("Корзины:")
    check("сырая рыба — fish", await bucket_of("Мерцающий сом") == "fish")
    check("сырое мясо — meat", await bucket_of("Мясо кабана") == "meat")
    check("сырой гриб — mush", await bucket_of("Опёнок") == "mush")
    check("ядовитый сырой гриб (Мухомор) — mush", await bucket_of("Мухомор") == "mush")
    check("субпродукт разделки — sub", await bucket_of("Рыбное филе") == "sub")
    check("грибной порошок — sub", await bucket_of("Грибной целебный порошок") == "sub")
    check("готовое блюдо — dish", await bucket_of("Жареные рыбные ломтики") == "dish")
    check("ядовитая бутылочка — без лимита", await bucket_of("Бутылочка с ядом") is None)

    print("\nЛимиты и учёт:")
    uid = 301001
    await add_user(uid, "k301", "Казначей", "")
    check("рыба: полный лимит 500", await sale_left(uid, "fish") == 500)
    check("мясо: полный лимит 300", await sale_left(uid, "meat") == 300)
    check("субпродукт: полный лимит 300", await sale_left(uid, "sub") == 300)
    check("блюдо: полный лимит 400", await sale_left(uid, "dish") == 400)
    check("грибы: полный лимит 250", await sale_left(uid, "mush") == 250)

    await add_sale_amount(uid, "sub", 300)
    check("субпродукт выбран полностью", await sale_left(uid, "sub") == 0)
    check("рыба не затронута", await sale_left(uid, "fish") == 500)
    check("мясо не затронуто", await sale_left(uid, "meat") == 300)
    check("грибы не затронуты", await sale_left(uid, "mush") == 250)

    print("\nОбход закрыт:")
    filet = await get_item_by_name("Рыбное филе")
    cap_qty, cap_note, cap_err = await _bucket_cap(uid, filet, 10, "sub")
    check("субпродукт при полном лимите — отказ", cap_err != "" and cap_qty == 0)
    fresh = 301002
    await add_user(fresh, "k301b", "Новый", "")
    qty, note, err = await _bucket_cap(fresh, filet, 10, "sub")
    check("на свежем счёте 10 филе ужимаются по лимиту 300 НМ (до 5 шт.)",
          qty == 5 and note != "" and err == "")

    print("\nНовые сутки:")
    conn = await get_db()
    await conn.execute("UPDATE sale_daily SET day = '2000-01-01' WHERE user_id = ?", (uid,))
    await conn.commit()
    check("после смены суток субпродукт снова полный", await sale_left(uid, "sub") == 300)
    check("счётчик сбросился", await sale_amount(uid, "sub") == 0)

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
