"""Smoke v0.51.1: новогодняя лотерея (A4) и заглушки праздничных предметов (A11).

Проверяет:
1. Заглушки рыбы и елочных игрушек создаются скрытыми; повторный вызов ничего не добавляет.
2. Покупка 1 билета: списывает 35 НМ в казну, номер = LOTTERY_FIRST_NUMBER.
3. Покупка 3 билетов подряд: номера идут по порядку без пропусков и повторов.
4. Без денег — no_money, номера не выдаются, НМ не списываются.
5. Количество вне 1..LOTTERY_MAX_PER_BUY — bad_qty.
6. Розыгрыш выбирает только проданные номера, без повторов.
7. Кнопка лотереи в городе только при lottery_visible=True (ru и en текст).

Запуск: .venv\\Scripts\\python.exe smoke_343.py
"""
import asyncio
import os
import random
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke343.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))

UID = 991343
UID2 = 991344


async def run():
    import config
    import database.db as db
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

    await db.add_user(UID, "tester343", "Тест", "")
    await db.add_user(UID2, "tester343b", "Тест2", "")
    conn = await db.get_db()
    await conn.execute("UPDATE users SET nordmarks = 200 WHERE user_id = ?", (UID,))
    await conn.execute("UPDATE users SET nordmarks = 10 WHERE user_id = ?", (UID2,))
    await conn.commit()

    check("заглушки созданы впервые", await db.ensure_newyear_event_items() is True)
    check("повторно — ничего не добавляет", await db.ensure_newyear_event_items() is False)
    for name in list(config.NEWYEAR_FISH_NAMES) + list(config.NEWYEAR_ORNAMENT_NAMES):
        item = await db.get_item_by_name(name)
        check(f"«{name}» скрыт", item is not None and int(item["is_available"] or 0) == 0)

    code, nums = await db.lottery_buy(UID, 1)
    check("1 билет — ok", code == "ok")
    check("первый номер = LOTTERY_FIRST_NUMBER", nums == [config.LOTTERY_FIRST_NUMBER], f"got={nums}")
    user = await db.get_user(UID)
    check("списано 35 НМ", int(user["nordmarks"]) == 200 - config.LOTTERY_TICKET_PRICE)

    code, nums3 = await db.lottery_buy(UID, 3)
    expected = [config.LOTTERY_FIRST_NUMBER + 1 + i for i in range(3)]
    check("3 билета — по порядку без пропусков", code == "ok" and nums3 == expected, f"got={nums3}")

    code, _ = await db.lottery_buy(UID2, 1)
    check("без денег — no_money", code == "no_money")
    check("НМ не списаны при отказе", int((await db.get_user(UID2))["nordmarks"]) == 10)
    check("номер не выдан при отказе", await db.lottery_user_numbers(UID2) == [])

    check("qty=0 — bad_qty", (await db.lottery_buy(UID, 0))[0] == "bad_qty")
    check("qty больше максимума — bad_qty",
          (await db.lottery_buy(UID, config.LOTTERY_MAX_PER_BUY + 1))[0] == "bad_qty")

    sold = await db.lottery_sold_numbers()
    check("продано 4 номера", len(sold) == 4, f"sold={sold}")
    draw = await db.lottery_draw(prizes=(1500, 1000, 500), rng=random.Random(7))
    picked = [n for n, _, _ in draw]
    check("розыгрыш — только проданные номера", set(picked) <= set(sold))
    check("один пилот с билетами — один выигрыш за розыгрыш", len(draw) == 1, f"draw={draw}")

    orig_visible = db.newyear_event_visible
    try:
        db.newyear_event_visible = lambda preview=False: True
        from bot.handlers import lottery as lot
        check("в окне и не турист — кнопка лотереи в городе видна",
              await lot.lottery_visible_for(UID) is True)
        kb = city_keyboard(lottery_visible=True)
        check("кнопка лотереи в клавиатуре города",
              any(b.callback_data == "lottery:menu" for r in kb.inline_keyboard for b in r))
        check("без флага — кнопки нет",
              not any(b.callback_data == "lottery:menu" for r in city_keyboard().inline_keyboard for b in r))
        use_lang("en")
        check("английский текст кнопки", t("lottery.btn.city") == "🎟 New Year lottery")
        use_lang("ru")
    finally:
        db.newyear_event_visible = orig_visible

    print(f"Smoke 343: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    failed = asyncio.run(run())
    sys.exit(1 if failed else 0)
