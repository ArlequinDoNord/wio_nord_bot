"""Smoke v0.51.0: подарок новогоднего ивента «🎁 Забрать подарок» (A1).

Проверяет:
1. Предметы подарка создаются скрытыми (is_available = 0); повторный вызов ничего не добавляет.
2. Вне окна ивента кнопка подарка не видна (gift_visible_for → False).
3. В окне: кнопка видна до получения; claim_newyear_gift выдаёт все позиции из config.NEWYEAR_GIFT_ITEMS.
4. Повторный claim → None, кнопка больше не видна, количества в инвентаре не растут.
5. Клавиатура города: кнопка «newyear:gift» только при gift_visible=True (ru и en).

Запуск: .venv\\Scripts\\python.exe smoke_342.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke342.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))

UID = 991342


async def run():
    import config
    import database.db as db
    from bot.handlers import newyear
    from keyboards.keyboards import city_keyboard
    from utils.localization import use_lang, t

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

    def has_gift(kb):
        return any(btn.callback_data == "newyear:gift" for row in kb.inline_keyboard for btn in row)

    await db.add_user(UID, "tester342", "Тест", "")
    await db.ensure_knights_items()
    check("первый запуск создаёт предметы подарка", await db.ensure_newyear_gift_items() is True)
    check("повторный запуск ничего не добавляет", await db.ensure_newyear_gift_items() is False)

    conn = await db.get_db()
    for name, _qty in config.NEWYEAR_GIFT_ITEMS:
        item = await db.get_item_by_name(name)
        check(f"предмет «{name}» есть", item is not None)
        if item:
            check(f"предмет «{name}» скрыт до ивента", int(item["is_available"] or 0) == 0)

    orig_start = config.NEWYEAR_EVENT_START
    orig_end = config.NEWYEAR_EVENT_END
    try:
        config.NEWYEAR_EVENT_START = (2099, 1, 1, 0, 0)
        config.NEWYEAR_EVENT_END = (2099, 1, 11, 0, 0)
        check("вне окна подарок не виден", await newyear.gift_visible_for(UID) is False)

        config.NEWYEAR_EVENT_START = (2020, 1, 1, 0, 0)
        config.NEWYEAR_EVENT_END = (2099, 1, 11, 0, 0)
        check("в окне подарок виден", await newyear.gift_visible_for(UID) is True)
        check("клавиатура с подарком при gift_visible=True", has_gift(city_keyboard(gift_visible=True)))
        check("клавиатура без подарка при gift_visible=False", not has_gift(city_keyboard(gift_visible=False)))

        given = await db.claim_newyear_gift(UID)
        check("первый claim выдаёт подарок", given == list(config.NEWYEAR_GIFT_ITEMS), f"got={given}")
        for name, qty in config.NEWYEAR_GIFT_ITEMS:
            item = await db.get_item_by_name(name)
            cur = await conn.execute(
                "SELECT quantity FROM inventory WHERE user_id = ? AND item_id = ?", (UID, item["id"]))
            row = await cur.fetchone()
            check(f"«{name}» x{qty} в инвентаре", row is not None and int(row["quantity"]) == qty,
                  f"row={dict(row) if row else None}")

        again = await db.claim_newyear_gift(UID)
        check("повторный claim → None", again is None)
        check("после получения подарок не виден", await newyear.gift_visible_for(UID) is False)
        cur = await conn.execute("SELECT SUM(quantity) AS s FROM inventory WHERE user_id = ?", (UID,))
        total_after = int((await cur.fetchone())["s"] or 0)
        check("повторный claim не добавил предметов", total_after == sum(q for _n, q in config.NEWYEAR_GIFT_ITEMS),
              f"total={total_after}")

        use_lang("en")
        check("английский текст кнопки", t("newyear.gift.btn") == "🎁 Claim gift")
        check("английский текст подарка", "New Year gift received" in t("newyear.gift.done", items="x"))
        use_lang("ru")
        check("русский текст кнопки", t("newyear.gift.btn") == "🎁 Забрать подарок")
    finally:
        config.NEWYEAR_EVENT_START = orig_start
        config.NEWYEAR_EVENT_END = orig_end

    print(f"Smoke 342: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    failed = asyncio.run(run())
    try:
        import database.db as _db
        asyncio.run(_db.close_db())
    except Exception:
        pass
    sys.exit(1 if failed else 0)
