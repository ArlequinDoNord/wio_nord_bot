"""Smoke v0.43.39: КГБ — подстановка паспорта из карточки пилота.

Проверяет:
1. Значения из карточки: ФИО (имя и фамилия), звание по troops, должность — роль пилота,
   а без роли — выбранный статус.
2. Пустые поля в карточку не попадают (нет ложных «оставить» для пустых значений).
3. Текст карточки содержит ФИО, позывной, звание и должность.
4. Кнопки ключей «оставить» и карточки есть в ru и en.

Запуск: .venv\\Scripts\\python.exe smoke_260.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke260.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

P = 893001
BARE = 893002


async def run():
    import database.db as D
    from bot.handlers.kgb import _card_defaults, _card_text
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
        await D.add_user(P, "kgb_p", "Иван", "Петров")
        await D.update_user(P, troops=500, callsign="Сокол")
        await D.add_user_role(P, "mvd_helper")

        d = await _card_defaults(P)
        check("ФИО из карточки", d.get("full_name") == "Иван Петров")
        check("звание по войскам", bool(d.get("rank")))
        check("должность — роль пилота", bool(d.get("position")) and d["position"] != "—")

        await D.add_user(BARE, "kgb_b", "", "")
        d2 = await _card_defaults(BARE)
        check("пустое ФИО не попадает в карточку", "full_name" not in d2 or bool(d2.get("full_name")))
        check("пустой пилот: должности из роли нет", "position" not in d2 or d2["position"] != "")

        text = await _card_text(P)
        check("карточка содержит ФИО", "Иван Петров" in text)
        check("карточка содержит позывной", "Сокол" in text)
        check("карточка содержит звание", d["rank"] in text)

        for key in ("kgb.card", "kgb.btn_issue_go", "kgb.btn_profile", "kgb.from_card", "kgb.btn_keep"):
            entry = STRINGS.get(key, {})
            check(f"текст {key} есть в ru и en", bool(entry.get("ru")) and bool(entry.get("en")))
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
