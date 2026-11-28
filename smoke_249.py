"""Smoke v0.43.34: чёрный список сообщений к переводам и передачам предметов.

Проверяет:
1. Получатель заносит пилота в чёрный список: блокировка действует (message_block_applies).
2. Повторное добавление — 'exists', себя добавить нельзя — 'self'.
3. Супер-админ, представитель, МВД (модератор) и командующий (wing_commander) не блокируются:
   add_message_block -> 'exempt', и даже если строка в таблице есть, блокировка не применяется.
4. Снятие из списка возвращает обычную доставку сообщения.
5. Список владельца показывает заблокированных пилотов.
6. Тексты экрана и уведомления есть в ru и en.

Запуск: .venv\\Scripts\\python.exe smoke_249.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke249.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

OWNER = 885001
SENDER = 885002
REP = 885003
MVD = 885004
CMD = 885005
SUPER = 448001


async def run():
    from database.db import (init_db, close_db, add_user, add_user_role,
                             add_message_block, remove_message_block, list_message_blocks,
                             message_block_applies, message_block_exempt)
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
        await add_user(OWNER, "bl_owner", "Владелец", "Один")
        await add_user(SENDER, "bl_sender", "Отправитель", "Два")
        await add_user(REP, "bl_rep", "Представитель", "Три")
        await add_user(MVD, "bl_mvd", "МВД", "Четыре")
        await add_user(CMD, "bl_cmd", "Командующий", "Пять")
        await add_user(SUPER, "bl_super", "Супер", "Админ")
        await add_user_role(REP, "representative")
        await add_user_role(MVD, "moderator")
        await add_user_role(CMD, "wing_commander")

        # 1. Блокировка обычного пилота
        check("обычный пилот: добавлен", await add_message_block(OWNER, SENDER) == 'ok')
        check("блокировка действует для обычного пилота",
              await message_block_applies(OWNER, SENDER))
        check("без блокировки сообщение проходит",
              not await message_block_applies(SENDER, OWNER))

        # 2. Повтор и себя
        check("повтор — exists", await add_message_block(OWNER, SENDER) == 'exists')
        check("себя нельзя — self", await add_message_block(OWNER, OWNER) == 'self')

        # 3. Исключения
        check("представитель защищён", await message_block_exempt(REP))
        check("МВД защищён", await message_block_exempt(MVD))
        check("командующий защищён", await message_block_exempt(CMD))
        check("супер-админ защищён", await message_block_exempt(SUPER))
        check("представителя нельзя занести — exempt",
              await add_message_block(OWNER, REP) == 'exempt')
        check("МВД нельзя занести — exempt", await add_message_block(OWNER, MVD) == 'exempt')
        check("командующего нельзя занести — exempt",
              await add_message_block(OWNER, CMD) == 'exempt')
        check("супер-админа нельзя занести — exempt",
              await add_message_block(OWNER, SUPER) == 'exempt')

        # Даже если строка попала в таблицу в обход проверки — сообщение не блокируется
        import database.db as D
        conn = await D.get_db()
        await conn.execute(
            "INSERT OR IGNORE INTO user_message_blocks (owner_id, blocked_id) VALUES (?, ?)",
            (OWNER, REP))
        await conn.commit()
        check("защищённый пилот не блокируется даже при строке в таблице",
              not await message_block_applies(OWNER, REP))

        # 4. Список владельца
        rows = await list_message_blocks(OWNER)
        ids = [r['blocked_id'] for r in rows]
        check("в списке владельца есть обычный пилот", SENDER in ids)
        check("строка защищённого из обхода видна в списке, но не блокирует",
              REP in ids and not await message_block_applies(OWNER, REP))

        # 5. Снятие
        check("удаление возвращает True", await remove_message_block(OWNER, SENDER))
        check("после снятия сообщение проходит", not await message_block_applies(OWNER, SENDER))
        check("повторное удаление — False", not await remove_message_block(OWNER, SENDER))

        # 6. Тексты
        for key in ("blacklist.menu_btn", "blacklist.title", "blacklist.added",
                    "blacklist.exempt", "blacklist.muted_notice"):
            entry = STRINGS.get(key, {})
            check(f"текст {key} есть в ru и en", bool(entry.get("ru")) and bool(entry.get("en")))
    finally:
        await close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
