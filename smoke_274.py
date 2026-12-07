"""Smoke v0.44.10: журнал движений инвентаря и кулдаун лимитных покупок.

Проверяет:
1. Журнал: приход (+), списание (−), удаление строки пишутся триггерами с правильным знаком.
2. Журнал фильтруется по пилоту и товару.
3. Кулдаун: после отметки покупки товар недоступен, после истечения срока — доступен.
4. Кулдаун не мешает другому товару того же пилота.
5. Константа: за одну покупку лимитного товара — не больше 5 штук.

Запуск: .venv\\Scripts\\python.exe smoke_274.py
"""
import asyncio
import os
import sys
import time

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke274.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

U = 900401
U2 = 900402


async def run():
    import database.db as D
    from bot.handlers.shop import SHOP_LIMITED_MAX_PER_BUY

    await D.init_db()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        await D.add_user(U, "moves", "Тест", "")
        await D.add_user(U2, "moves2", "Тест", "")
        conn = await D.get_db()
        await conn.execute("INSERT INTO items (name, description, price, sell_price, rarity, category, stock, added_by, ap_cost, damage, heal) "
                           "VALUES ('journal-item-a', '', 1, 1, 1, 'consumable', -1, 0, 0, 0, 0)")
        await conn.execute("INSERT INTO items (name, description, price, sell_price, rarity, category, stock, added_by, ap_cost, damage, heal) "
                           "VALUES ('journal-item-b', '', 1, 1, 1, 'consumable', -1, 0, 0, 0, 0)")
        await conn.commit()
        a = (await D.get_item_by_name("journal-item-a"))["id"]
        b = (await D.get_item_by_name("journal-item-b"))["id"]

        await D.add_inventory_item(U, a, 5, from_shop=True)
        await conn.execute("UPDATE inventory SET quantity = quantity - 2 WHERE user_id = ? AND item_id = ?", (U, a))
        await conn.commit()
        await D.add_inventory_item(U2, a, 1)
        await conn.execute("DELETE FROM inventory WHERE user_id = ? AND item_id = ?", (U, a))
        await conn.commit()

        moves = await D.get_inventory_moves(U)
        deltas = [m["delta"] for m in moves if m["item_id"] == a]
        check("приход +5 записан", deltas[:1] == [5])
        check("списание −2 записано", -2 in deltas)
        check("удаление −3 записано", -3 in deltas)
        check("у второго пилота приход +1 не попал в журнал первого",
              all(m["user_id"] == U for m in moves))

        await D.add_inventory_item(U, b, 1)
        only_a = await D.get_inventory_moves(U, item_id=a)
        check("фильтр по товару", all(m["item_id"] == a for m in only_a) and len(only_a) == 3)

        check("кулдаун до покупки — 0", await D.shop_cooldown_left(U, a) == 0)
        await D.mark_shop_cooldown(U, a)
        left = await D.shop_cooldown_left(U, a)
        check("сразу после покупки — около 20 минут", 19 <= left <= 20)
        check("другой товар того же пилота не заблокирован", await D.shop_cooldown_left(U, b) == 0)

        conn = await D.get_db()
        await conn.execute("UPDATE shop_buy_cooldown SET last_at = ? WHERE user_id = ? AND item_id = ?",
                           (time.time() - 21 * 60, U, a))
        await conn.commit()
        check("через 21 минуту — можно покупать", await D.shop_cooldown_left(U, a) == 0)

        check("за одну покупку не больше 5", SHOP_LIMITED_MAX_PER_BUY == 5)
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
