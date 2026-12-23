"""Smoke v0.51.5: A9 — репутация рыцарей в лавке куба.

Проверяет:
1. Оба товара лавки открыты на нейтральном уровне (ключ открыт сразу).
2. Покупка очков рыцарей не даёт: репутация после покупки не меняется.
3. Товар с уровнем выше текущего — код locked, деньги и предмет не трогаются
   (проверка на условном уровне через KNIGHTS_SHOP_LEVELS).
4. Очки за победы в кубе (KNIGHTS_REP_PER_ENEMY через add_reputation) меняют уровень,
   knights_level возвращает его.
5. Скидок нет: цена на любом уровне — базовая.
6. Тексты A9 есть в STRINGS (ru и en).

Запуск: .venv\\Scripts\\python.exe smoke_347.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke347.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))

UID = 991347


async def run():
    import config
    import database.db as db
    from bot.handlers import cube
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

    await db.add_user(UID, "tester347", "Тест", "")
    await db.ensure_knights_items()
    conn = await db.get_db()
    await conn.execute("UPDATE users SET nordmarks = 500 WHERE user_id = ?", (UID,))
    await conn.commit()

    orig_start = config.NEWYEAR_EVENT_START
    orig_end = config.NEWYEAR_EVENT_END
    orig_en = config.NEWYEAR_EVENT_ENABLED
    orig_levels = dict(config.KNIGHTS_SHOP_LEVELS)
    try:
        config.NEWYEAR_EVENT_ENABLED = True
        config.NEWYEAR_EVENT_START = (2020, 1, 1, 0, 0)
        config.NEWYEAR_EVENT_END = (2099, 1, 11, 0, 0)
        from bot.handlers.profile import build_reputation_tab
        text_before, _kb = await build_reputation_tab(UID)
        check("до гибели строки рыцарей в репутации нет", "Рыцари" not in text_before and "Knights" not in text_before)
        await db.cube_on_death(UID)
        text_after, _kb = await build_reputation_tab(UID)
        check("после гибели строка рыцарей в репутации", "Рыцари Покрова" in text_after)
        check("вступление магистра на входе — один раз", await db.cube_take_entry_intro(UID) is True)
        check("повторный вход без вступления", await db.cube_take_entry_intro(UID) is False)

        check("старт: уровень neutral", await cube.knights_level(UID) == "neutral")
        check("ключ открыт на нейтральном", await cube.buy_knights_item(UID, config.KNIGHTS_KEY_NAME) == "ok")
        check("бальзам открыт на нейтральном", await cube.buy_knights_item(UID, config.KNIGHTS_BALSAM_NAME) == "ok")
        user = await db.get_user(UID)
        check("покупки списали 80 НМ (500 → 420)", int(user["nordmarks"]) == 420)
        check("покупка не даёт очков рыцарей", await db.get_reputation(UID, config.CUBE_FACTION_KEY) == 0)

        config.KNIGHTS_SHOP_LEVELS[config.KNIGHTS_KEY_NAME] = "friendly"
        check("товар выше уровня — locked", await cube.buy_knights_item(UID, config.KNIGHTS_KEY_NAME) == "locked")
        user = await db.get_user(UID)
        check("locked не списывает НМ", int(user["nordmarks"]) == 420)
        config.KNIGHTS_SHOP_LEVELS[config.KNIGHTS_KEY_NAME] = "neutral"

        await db.add_reputation(UID, config.CUBE_FACTION_KEY, config.KNIGHTS_REP_PER_ENEMY * 10)
        check("50 очков за 10 побед — «Дружелюбие»", await cube.knights_level(UID) == "friendly")
        check("цена ключа без скидки на «Дружелюбии»", await cube.buy_knights_item(UID, config.KNIGHTS_KEY_NAME) == "ok")
        user = await db.get_user(UID)
        check("ключ стоит 50 НМ (420 → 370)", int(user["nordmarks"]) == 370)

        await db.add_reputation(UID, config.CUBE_FACTION_KEY, 5000)
        check("«Превознесение» — цена без скидки", cube._shop_items()[0][1] == config.KNIGHTS_BALSAM_PRICE)
        check("на «Превознесении» бальзам 30 НМ", await cube.buy_knights_item(UID, config.KNIGHTS_BALSAM_NAME) == "ok")
        user = await db.get_user(UID)
        check("списано 30 НМ (370 → 340)", int(user["nordmarks"]) == 340)

        config.NEWYEAR_EVENT_START = (2099, 12, 31, 23, 0)
        config.NEWYEAR_EVENT_END = (2100, 1, 11, 0, 0)
        check("вне окна — not_active", await cube.buy_knights_item(UID, config.KNIGHTS_BALSAM_NAME) == "not_active")
    finally:
        config.NEWYEAR_EVENT_START = orig_start
        config.NEWYEAR_EVENT_END = orig_end
        config.NEWYEAR_EVENT_ENABLED = orig_en
        config.KNIGHTS_SHOP_LEVELS.clear()
        config.KNIGHTS_SHOP_LEVELS.update(orig_levels)

    from bot.handlers import inventory
    config.NEWYEAR_EVENT_ENABLED = True
    config.NEWYEAR_EVENT_START = (2020, 1, 1, 0, 0)
    config.NEWYEAR_EVENT_END = (2099, 1, 11, 0, 0)
    text_on, _kb = await inventory._equipment_view(UID)
    config.NEWYEAR_EVENT_START = (2099, 12, 31, 23, 0)
    config.NEWYEAR_EVENT_END = (2100, 1, 11, 0, 0)
    text_off, kb_off = await inventory._equipment_view(UID)
    config.NEWYEAR_EVENT_ENABLED = orig_en
    config.NEWYEAR_EVENT_START = orig_start
    config.NEWYEAR_EVENT_END = orig_end
    check("вне ивента: слот «Штаны» не виден", "Штаны" not in text_off)
    check("вне ивента: «Дальнобойное» не виден", "Дальнобойное" not in text_off)
    check("вне ивента: блокировка «Вспомогательное» как раньше",
          "🔒 Вспомогательное: заблокировано" in text_off)
    check("в ивенте: слот «Штаны» виден", "Штаны" in text_on)
    check("в ивенте: «Дальнобойное» виден", "Дальнобойное" in text_on)

    from keyboards.keyboards import city_keyboard
    knights_btn = [b for r in city_keyboard(cube_visible=True).inline_keyboard for b in r
                   if b.callback_data == "cube:enter"]
    check("кнопка главной — «Рыцари Покрова»",
          len(knights_btn) == 1 and knights_btn[0].text == "🛡 Рыцари Покрова", str(knights_btn))

    needed = ("cube.shop.rep", "cube.shop.locked", "cube.btn.locked", "cube.alert.locked")
    check("тексты A9 есть в STRINGS (ru и en)",
          all(k in STRINGS and "ru" in STRINGS[k] and "en" in STRINGS[k] for k in needed))
    check("уровни репутации имеют подписи", all(
        "ru" in STRINGS.get("rep.level." + k, {}) and "en" in STRINGS.get("rep.level." + k, {})
        for _, k in db.REPUTATION_LEVELS))

    await db.close_db()
    print(f"\nSmoke 347: {passed} passed, {failed} failed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    try:
        asyncio.run(run())
    except SystemExit:
        raise
    except Exception:
        import traceback
        traceback.print_exc()
        from database.db import close_db
        try:
            asyncio.run(close_db())
        except Exception:
            pass
        sys.exit(1)
