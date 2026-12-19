"""Smoke v0.44.3: ледяной снежок — надписи кнопок и урон по ОД.

Проверяет:
1. У пилота на 4 уровне «Снежков» кнопки называют ледяной снежок (ru/en), у пилота на 1 уровне — обычный.
2. Удачный бросок снежком силы 4 снимает у цели 4 ОД.
3. ОД не опускаются ниже 35 (v0.48.9, SNOW_AP_FLOOR).
4. Крепость цели принимает попадание: ОД не снимаются.
5. Промах: ОД не снимаются.

Запуск: .venv\\Scripts\\python.exe smoke_265.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke265.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

A = 897001   # бросающий, 4 уровень
B = 897002   # цель
C = 897003   # бросающий, 1 уровень


async def run():
    import database.db as D
    from bot.handlers.snow import _menu_markup, _after_make_markup, _icy_unlocked
    from utils.localization import STRINGS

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
        for uid, nm in ((A, "a"), (B, "b"), (C, "c")):
            await D.add_user(uid, nm, "Пилот", "")
        await D.bump_achievement(A, "snowball", 100)
        await D.bump_achievement(C, "snowball", 1)

        check("4 уровень: ледяной открыт", await _icy_unlocked(A))
        check("1 уровень: ледяной закрыт", not await _icy_unlocked(C))

        texts_a = [b.text for row in _menu_markup(await _icy_unlocked(A)).inline_keyboard for b in row]
        texts_c = [b.text for row in _menu_markup(await _icy_unlocked(C)).inline_keyboard for b in row]
        check("меню 4 ур.: «Слепить ледяной снежок»", any("Слепить ледяной снежок" in t for t in texts_a))
        check("меню 4 ур.: «Кинуть ледяной снежок»", any("Кинуть ледяной снежок" in t for t in texts_a))
        check("меню 1 ур.: обычные надписи", any("Кинуть снежок" in t for t in texts_c)
              and not any("ледяной" in t for t in texts_c))
        after_a = [b.text for row in _after_make_markup(True).inline_keyboard for b in row]
        check("после лепки 4 ур.: «Кинуть ледяной снежок»", any("Кинуть ледяной снежок" in t for t in after_a))
        for key in ("snow.btn_make_icy", "snow.btn_throw_icy"):
            check(f"тексты {key} есть в ru и en",
                  STRINGS[key].get("ru") and STRINGS[key].get("en"))

        conn = await D.get_db()

        async def give_icy(uid):
            await conn.execute("INSERT INTO snowballs (user_id, power) VALUES (?, 4)", (uid,))
            await conn.commit()

        async def set_ap(uid, ap):
            await conn.execute("UPDATE users SET ap = ? WHERE user_id = ?", (ap, uid))
            await conn.commit()

        async def ap_of(uid):
            return int((await (await conn.execute("SELECT ap FROM users WHERE user_id = ?", (uid,))).fetchone())["ap"])

        await set_ap(B, 50)
        await give_icy(A)
        res = await D.throw_snowball(A, B, roll=0)
        check("попадание снимает 4 ОД", res["hit"] and res["ap_taken"] == 4 and await ap_of(B) == 46)

        await set_ap(B, 36)
        await give_icy(A)
        res = await D.throw_snowball(A, B, roll=0)
        check("ОД не уходят ниже 35", res["hit"] and await ap_of(B) == 35 and res["ap_taken"] == 1)

        await set_ap(B, 34)
        await give_icy(A)
        res = await D.throw_snowball(A, B, roll=0)
        check("ниже 35 ОД не снимаются", res["hit"] and await ap_of(B) == 34 and res["ap_taken"] == 0)

        await set_ap(B, 50)
        await conn.execute("INSERT OR REPLACE INTO snow_defense (user_id, snowmen, fort, fort_absorb) "
                           "VALUES (?, 0, 1, 15)", (B,))
        await conn.commit()
        await give_icy(A)
        res = await D.throw_snowball(A, B, roll=0)
        check("крепость блокирует урон ОД", res["absorbed"] and await ap_of(B) == 50)

        await conn.execute("UPDATE snow_defense SET fort = 0, fort_absorb = 0 WHERE user_id = ?", (B,))
        await conn.commit()
        await set_ap(B, 50)
        await give_icy(A)
        res = await D.throw_snowball(A, B, roll=100)
        check("промах не снимает ОД", not res["hit"] and await ap_of(B) == 50)

        from utils.localization import t as _t
        check("личное сообщение показывает остаток ОД цели",
              "осталось 6 ОД" in _t("snow.hit_self", target="X", ap=4, left=6))
        check("сообщение в чат без остатка ОД",
              "осталось" not in _t("snow.chat_hit", thrower="A", verb="попала", target="X", ap=4))
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
