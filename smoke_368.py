"""Smoke v0.53.8: вкладка «❄️ Ледяной куб» в редакторе врагов админки.

Проверяет:
1. Заголовок локации cube в редакторе: «❄️ Ледяной куб» (не «Новогодний ивент»).
2. Враги куба лежат в источнике newyear с локацией cube и видны отдельным списком.
3. Строка «Новогодний ивент» считает только свою локацию (spot='newyear'), куб туда не попадает.
4. В корне редактора есть кнопка «❄️ Ледяной куб» с callback enemy:list:newyear:cube.

Запуск: .venv\\Scripts\\python.exe smoke_368.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke368.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class _Msg:
    def __init__(self):
        self.text = ""
        self.markup = None

    async def edit_text(self, text, reply_markup=None, **kw):
        self.text = text
        self.markup = reply_markup


class _Cb:
    def __init__(self):
        self.message = _Msg()

    async def answer(self, *a, **kw):
        return None


async def run():
    import database.db as db
    from bot.handlers import admin

    await db.init_db()
    passed = 0
    failed = 0

    def check(name, cond, extra=""):
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"  OK   {name}")
        else:
            failed += 1
            print(f"  FAIL {name} {extra}")

    try:
        await db.ensure_cube_placeholder_enemies()

        print("1. Заголовок")
        title = admin._enemy_loc_title(admin.ENEMY_SRC_NEWYEAR, "cube")
        check("заголовок куба", title == "❄️ Ледяной куб", title)
        check("заголовок ивента не изменился", admin._enemy_loc_title(admin.ENEMY_SRC_NEWYEAR, "newyear")
              == admin.ENEMY_SOURCE_TITLES[admin.ENEMY_SRC_NEWYEAR])

        print("2. Враги куба")
        cube = await db.get_source_enemies(admin.ENEMY_SRC_NEWYEAR, spot="cube")
        check("врагов куба 9", len(cube) == 9, str(len(cube)))
        check("ключи врагов куба", {r["key"] for r in cube} >= {"cube_basic_1", "cube_boss", "cube_bars"})

        print("3. Счётчик ивента")
        ivent = await db.get_source_enemies(admin.ENEMY_SRC_NEWYEAR, spot="newyear")
        check("в «Новогоднем ивенте» врагов куба нет", len(ivent) == 0, str(len(ivent)))

        print("4. Корень редактора")
        cb = _Cb()
        await admin._admin_enemies_root(cb)
        cbs = [b.callback_data for row in cb.message.markup.inline_keyboard for b in row]
        check("кнопка куба в корне", "enemy:list:newyear:cube" in cbs)
        check("в тексте строка «Ледяной куб — врагов: 9»", "Ледяной куб — врагов: 9" in cb.message.text,
              cb.message.text[-200:])
    finally:
        await db.close_db()

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
