"""Smoke v0.50.6: Ледяной куб — кнопка входа, лавка рыцарей, покупка за НМ.

Проверяет:
1. Покупка до первой гибели: код closed (фракция закрыта).
2. После первой гибели: бальзам покупается за 30 НМ, предмет в инвентаре, НМ списаны.
3. Ключ за 50 НМ покупается; при нехватке НМ — no_money, предмет не выдаётся.
4. Вне окна ивента — not_active.
5. Неизвестный товар — bad_item.
6. Кнопка «❄️ Ледяной куб» в городе появляется только при cube_visible=True.

Запуск: .venv\\Scripts\\python.exe smoke_339.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke339.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))

UID = 991339


async def run():
    import config
    import database.db as db
    from bot.handlers import cube
    from keyboards.keyboards import city_keyboard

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

    await db.add_user(UID, "tester339", "Тест", "")
    await db.ensure_knights_items()
    conn = await db.get_db()
    await conn.execute("UPDATE users SET nordmarks = 100 WHERE user_id = ?", (UID,))
    await conn.commit()

    orig_start = config.NEWYEAR_EVENT_START
    orig_end = config.NEWYEAR_EVENT_END
    orig_en = config.NEWYEAR_EVENT_ENABLED
    try:
        config.NEWYEAR_EVENT_ENABLED = True
        config.NEWYEAR_EVENT_START = (2020, 1, 1, 0, 0)
        config.NEWYEAR_EVENT_END = (2099, 1, 11, 0, 0)

        check("до первой гибели — closed",
              await cube.buy_knights_item(UID, config.KNIGHTS_BALSAM_NAME) == "closed")

        await db.cube_on_death(UID)
        treasury_before = await db.get_treasury_balance()
        code = await cube.buy_knights_item(UID, config.KNIGHTS_BALSAM_NAME)
        check("после гибели бальзам куплен", code == "ok", code)
        user = await db.get_user(UID)
        check("списано 30 НМ (100 → 70)", int(user["nordmarks"]) == 70)
        balm = await db.get_item_by_name(config.KNIGHTS_BALSAM_NAME)
        inv = await db.get_inventory_item(UID, balm["id"])
        check("бальзам в инвентаре", inv is not None and int(inv["quantity"]) == 1)

        code = await cube.buy_knights_item(UID, config.KNIGHTS_KEY_NAME)
        check("ключ закрыт, пока репутация ниже «Дружелюбие»", code == "locked", code)
        await db.add_reputation(UID, config.CUBE_FACTION_KEY, 20)
        code = await cube.buy_knights_item(UID, config.KNIGHTS_KEY_NAME)
        check("ключ куплен за 50 НМ (70 → 20)", code == "ok", code)
        user = await db.get_user(UID)
        check("баланс 20 НМ", int(user["nordmarks"]) == 20)
        check("казна получила 80 НМ (30 + 50)",
              await db.get_treasury_balance() == treasury_before + 80)

        code = await cube.buy_knights_item(UID, config.KNIGHTS_KEY_NAME)
        check("нехватка НМ — no_money", code == "no_money", code)
        key = await db.get_item_by_name(config.KNIGHTS_KEY_NAME)
        inv = await db.get_inventory_item(UID, key["id"])
        check("без денег ключ не выдан повторно", inv is not None and int(inv["quantity"]) == 1)

        check("неизвестный товар — bad_item",
              await cube.buy_knights_item(UID, "Чужой товар") == "bad_item")

        config.NEWYEAR_EVENT_START = (2099, 12, 31, 23, 0)
        config.NEWYEAR_EVENT_END = (2100, 1, 11, 0, 0)
        check("вне окна — not_active",
              await cube.buy_knights_item(UID, config.KNIGHTS_BALSAM_NAME) == "not_active")
    finally:
        config.NEWYEAR_EVENT_START = orig_start
        config.NEWYEAR_EVENT_END = orig_end
        config.NEWYEAR_EVENT_ENABLED = orig_en

    def has_cube(markup):
        return any(b.callback_data == "cube:enter" for row in markup.inline_keyboard for b in row)

    check("кнопка куба в городе при cube_visible=True", has_cube(city_keyboard(cube_visible=True)))
    check("кнопки куба нет при cube_visible=False", not has_cube(city_keyboard(cube_visible=False)))

    await db.close_db()
    print(f"\nSmoke 339: {passed} passed, {failed} failed")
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
