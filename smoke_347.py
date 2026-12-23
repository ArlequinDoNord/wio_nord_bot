"""Smoke v0.51.5: A9 — репутация рыцарей в лавке куба: уровни товаров, скидки, очки за покупку.

Проверяет:
1. Товар с уровнем выше текущего — код locked, деньги и предмет не трогаются.
2. Покупка по уровню начисляет очки рыцарей (KNIGHTS_REP_PER_NM × заплаченная цена).
3. Скидка по уровню: при «Дружба» бальзам стоит 28 НМ (30 − 5%), при «Превознесение» — 25 НМ (−15%).
4. knights_standing возвращает уровень и скидку; уровни ниже порога скидки не дают.
5. Ключи уровней (rep.level.*) и новые тексты есть в STRINGS.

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
    try:
        config.NEWYEAR_EVENT_ENABLED = True
        config.NEWYEAR_EVENT_START = (2020, 1, 1, 0, 0)
        config.NEWYEAR_EVENT_END = (2099, 1, 11, 0, 0)
        await db.cube_on_death(UID)

        level, disc = await cube.knights_standing(UID)
        check("старт: уровень neutral, скидки нет", level == "neutral" and disc == 0, f"{level} {disc}")
        check("ключ (Дружелюбие) закрыт на нейтральном", await cube.buy_knights_item(UID, config.KNIGHTS_KEY_NAME) == "locked")
        user = await db.get_user(UID)
        check("locked не списывает НМ", int(user["nordmarks"]) == 500)

        check("бальзам (нейтральный) куплен за 30", await cube.buy_knights_item(UID, config.KNIGHTS_BALSAM_NAME) == "ok")
        check("очки +30 за покупку", await db.get_reputation(UID, config.CUBE_FACTION_KEY) == 30)

        await db.add_reputation(UID, config.CUBE_FACTION_KEY, 1020)
        level, disc = await cube.knights_standing(UID)
        check("«Дружба» (1050 очков): скидка 5%", level == "friendship" and disc == 5, f"{level} {disc}")
        check("ключ открыт на «Дружба»", await cube.buy_knights_item(UID, config.KNIGHTS_KEY_NAME) == "ok")
        check("ключ со скидкой 5%: 50 → 47 НМ", int(((await db.get_user(UID))["nordmarks"])) == 500 - 30 - 47)
        check("очки +47 за ключ (1050 → 1097)", await db.get_reputation(UID, config.CUBE_FACTION_KEY) == 1097)

        await db.add_reputation(UID, config.CUBE_FACTION_KEY, 3000 - 1097)
        level, disc = await cube.knights_standing(UID)
        check("«Поклонение»: скидка 10%", level == "worship" and disc == 10, f"{level} {disc}")
        await db.add_reputation(UID, config.CUBE_FACTION_KEY, 5000 - 3000)
        level, disc = await cube.knights_standing(UID)
        check("«Превознесение»: скидка 15%", level == "exalted" and disc == 15, f"{level} {disc}")
        before = int((await db.get_user(UID))["nordmarks"])
        check("бальзам на «Превознесении» стоит 25", await cube.buy_knights_item(UID, config.KNIGHTS_BALSAM_NAME) == "ok")
        check("списано 25 НМ", int((await db.get_user(UID))["nordmarks"]) == before - 25)

        check("скидка не действует ниже «Дружба»", cube._item_price(30, 0) == 30)
        check("цена со скидкой 15%: 30 → 25", cube._item_price(30, 15) == 25)

        config.NEWYEAR_EVENT_START = (2099, 12, 31, 23, 0)
        config.NEWYEAR_EVENT_END = (2100, 1, 11, 0, 0)
        check("вне окна — not_active", await cube.buy_knights_item(UID, config.KNIGHTS_BALSAM_NAME) == "not_active")
    finally:
        config.NEWYEAR_EVENT_START = orig_start
        config.NEWYEAR_EVENT_END = orig_end
        config.NEWYEAR_EVENT_ENABLED = orig_en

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
