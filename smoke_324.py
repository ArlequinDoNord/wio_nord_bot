"""Smoke v0.48.9: репутация артели — уровни, пределы, экран профиля.

Проверяет:
1. Уровни по очкам (v0.50.3): ненависть от −500, вражда от −300, недоверие от −150,
   подозрительность от −50 (до 0), нейтральный 0..49, дружелюбие от 50, товарищество от 300,
   дружба от 1000, поклонение от 3000, превознесение от 5000.
2. Очки не опускаются ниже −500; начисление меняет уровень и возвращает old_level.
3. Старт пилота — 0 очков, нейтральный уровень; reputation_next указывает на следующий порог.
4. Вкладка «Репутация» в профиле: кнопка есть, текст показывает уровень и очки.
5. Тексты уровней и вкладки есть в ru и en.

Запуск: .venv\\Scripts\\python.exe smoke_324.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke324.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

A = 894001


async def run():
    from database.db import (init_db, close_db, add_user, get_reputation, add_reputation,
                             reputation_level, reputation_next, ARTEL_REP_PER_LOG)
    from keyboards.keyboards import profile_keyboard
    from bot.handlers.profile import build_reputation_tab
    from utils.localization import STRINGS

    await init_db()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        await add_user(A, "rep_a", "Репутация", "")

        check("−50 — враждебный", reputation_level(-50) == "hostile")
        check("−1 — враждебный", reputation_level(-1) == "hostile")
        check("0 — нейтральный", reputation_level(0) == "neutral")
        check("49 — нейтральный", reputation_level(49) == "neutral")
        check("50 — дружелюбие", reputation_level(50) == "friendly")
        check("299 — дружелюбие", reputation_level(299) == "friendly")
        check("300 — товарищество", reputation_level(300) == "comrade")
        check("999 — товарищество", reputation_level(999) == "comrade")
        check("1000 — дружба", reputation_level(1000) == "friendship")
        check("2999 — дружба", reputation_level(2999) == "friendship")
        check("3000 — поклонение", reputation_level(3000) == "worship")
        check("4999 — поклонение", reputation_level(4999) == "worship")
        check("5000 — превознесение", reputation_level(5000) == "exalted")
        check("−51 — недоверие (ниже подозрительности)", reputation_level(-51) == "distrust")
        check("−149 — недоверие", reputation_level(-149) == "distrust")
        check("−150 — недоверие", reputation_level(-150) == "distrust")
        check("−151 — вражда", reputation_level(-151) == "enmity")
        check("−299 — вражда", reputation_level(-299) == "enmity")
        check("−300 — вражда", reputation_level(-300) == "enmity")
        check("−500 — ненависть", reputation_level(-500) == "hatred")

        check("старт — 0 очков", await get_reputation(A, "artel") == 0)
        check("старт — нейтральный", reputation_level(await get_reputation(A, "artel")) == "neutral")
        check("до дружелюбия 50", reputation_next(0) == ("friendly", 50))
        check("на максимуме следующего нет", reputation_next(5000) is None)
        check("до дружбы 1000", reputation_next(300) == ("friendship", 1000))

        res = await add_reputation(A, "artel", ARTEL_REP_PER_LOG * 10)
        check("+20 очков за 10 брёвен", res["points"] == 20 and res["level"] == "neutral")

        res = await add_reputation(A, "artel", -200)
        check("20−200 = −180 → вражда", res["points"] == -180 and res["level"] == "enmity"
              and res["old_level"] == "neutral")

        res = await add_reputation(A, "artel", -400)
        check("очки не ниже −500", res["points"] == -500)
        check("уровень ненависть", res["level"] == "hatred" and res["old_level"] == "enmity")

        res = await add_reputation(A, "artel", 500)
        check("от −500 до 0 — нейтральный", res["points"] == 0 and res["level"] == "neutral"
              and res["old_level"] == "hatred")

        await add_reputation(A, "artel", 300)
        check("300 очков — товарищество", await get_reputation(A, "artel") == 300)

        text, kb = await build_reputation_tab(A)
        check("вкладка показывает очки", "(300)" in text)
        check("вкладка показывает уровень", STRINGS["rep.level.comrade"]["ru"] in text)
        check("вкладка показывает следующий порог", STRINGS["rep.level.friendship"]["ru"] in text)
        check("вкладка ведёт в профиль",
              kb.inline_keyboard[0][0].callback_data == "profile:open")

        kb_profile = profile_keyboard()
        cbs = [b.callback_data for row in kb_profile.inline_keyboard for b in row]
        check("кнопка «Репутация» в профиле", "profile:reputation" in cbs)

        for key in ("profile.reputation", "rep.title", "rep.faction.artel", "rep.level.hostile",
                    "rep.level.neutral", "rep.level.friendly", "rep.level.comrade", "rep.level.exalted",
                    "rep.next", "rep.max", "rep.gain"):
            entry = STRINGS.get(key, {})
            check(f"текст {key} есть в ru и en", bool(entry.get("ru")) and bool(entry.get("en")))
    finally:
        await close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
