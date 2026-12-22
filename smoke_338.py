"""Smoke v0.50.5: лавка рыцарей — бальзам и ключ Ледяного куба.

Проверяет:
1. Бальзам создан: цена 30 НМ, cure_frostbite=1, battle_dodge_pct=3, расходник в бою.
2. Ключ создан: цена 50 НМ, в бою не расходник.
3. Оба предмета создаются скрытыми (is_available=0).
4. Повторный запуск ничего не дублирует и не меняет созданные предметы.
5. Правка админа (is_available=1) переживает повторный запуск.
6. Текст бафф-уворота есть в ru и en; в бою учитывается привязка к врагу (по исходнику).

Запуск: .venv\\Scripts\\python.exe smoke_338.py
"""
import asyncio
import inspect
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke338.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


async def run():
    import config
    import database.db as db
    from utils.localization import STRINGS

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

    await db.ensure_knights_items()
    conn = await db.get_db()

    cur = await conn.execute("SELECT * FROM items WHERE name = ?", (config.KNIGHTS_BALSAM_NAME,))
    bal = await cur.fetchone()
    check("бальзам создан", bal is not None)
    check("бальзам 30 НМ", bal and bal["price"] == 30)
    check("бальзам снимает обморожение", bal and bal["cure_frostbite"] == 1)
    check("бальзам уворот +3%", bal and bal["battle_dodge_pct"] == 3)
    check("бальзам — расходник в бою", bal is not None and db.item_is_battle_consumable(bal))
    check("бальзам скрыт", bal and bal["is_available"] == 0)

    cur = await conn.execute("SELECT * FROM items WHERE name = ?", (config.KNIGHTS_KEY_NAME,))
    key = await cur.fetchone()
    check("ключ создан", key is not None)
    check("ключ 50 НМ", key and key["price"] == 50)
    check("ключ не расходник в бою", key is not None and not db.item_is_battle_consumable(key))
    check("ключ скрыт", key and key["is_available"] == 0)

    again = await db.ensure_knights_items()
    check("повторный запуск ничего не добавляет", again is False)
    cur = await conn.execute("SELECT COUNT(*) AS c FROM items WHERE name IN (?, ?)",
                             (config.KNIGHTS_BALSAM_NAME, config.KNIGHTS_KEY_NAME))
    check("дублей нет", (await cur.fetchone())["c"] == 2)

    await db.update_item(bal["id"], is_available=1)
    await db.ensure_knights_items()
    cur = await conn.execute("SELECT is_available FROM items WHERE id = ?", (bal["id"],))
    check("правка админа (открыть) переживает запуск", (await cur.fetchone())["is_available"] == 1)

    check("текст бафф-уворота ru", bool(STRINGS["dungeon.use.dodge_buff"]["ru"].strip()))
    check("текст бафф-уворота en", bool(STRINGS["dungeon.use.dodge_buff"]["en"].strip()))

    from bot.handlers import dungeon
    src = inspect.getsource(dungeon)
    check("бой учитывает бафф по врагу", "battle_dodge" in src and "bd_bonus" in src)

    await db.close_db()
    print(f"\nSmoke 338: {passed} passed, {failed} failed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    try:
        asyncio.run(run())
    except SystemExit:
        raise
    except Exception as e:
        import traceback
        traceback.print_exc()
        from database.db import close_db
        asyncio.run(close_db())
        print(f"SMOKE ERROR: {e!r}")
        sys.exit(1)
