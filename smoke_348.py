"""Smoke v0.51.6: кузня ордена (A2) — бумага, открытие кузни, внесение ингредиентов, создание.

Проверяет:
1. Бумага выдаётся один раз, когда у пилота оба полных комплекта (через хук add_inventory_item).
2. Использование бумаги: она пропадает, кузня открывается; повторное использование — already.
3. Без бумаги кузня не открывается (no_paper).
4. Внесение ингредиентов: из инвентаря, не больше нужного, без лишних (none, full).
5. Создание: при неполных ингредиентах — not_ready; при полных — ok, элементы обоих комплектов
   расходуются, выдаются пять элементов супер-комплекта и глефа, внесённое очищается.
6. Вторая попытка создания — not_ready (внесённого больше нет).

Запуск: .venv\\Scripts\\python.exe smoke_348.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke348.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))

UID = 991348
OTHER = 991349


async def run():
    import config
    import database.db as db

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

    await db.ensure_newyear_outfit_items()
    await db.ensure_newyear_forge_items()
    await db.add_user(UID, "tester348", "Тест", "")
    await db.add_user(OTHER, "other348", "Тест2", "")

    async def qty(uid, name):
        item = await db.get_item_by_name(name)
        inv = await db.get_inventory_item(uid, item["id"]) if item else None
        return int(inv["quantity"] or 0) if inv else 0

    async def give(uid, name, n=1):
        item = await db.get_item_by_name(name)
        await db.add_inventory_item(uid, item["id"], n)

    async def paper_count(uid):
        return await qty(uid, config.NEWYEAR_FORGE_PAPER_NAME)

    precept = list(config.NEWYEAR_PRECEPTOR_SET)
    senesch = list(config.NEWYEAR_SENESCHAL_SET)

    for name in precept[:-1] + senesch[:-1]:
        await give(UID, name)
    check("без полных комплектов бумаги нет", await paper_count(UID) == 0)
    await give(UID, precept[-1])
    check("почти полные комплекты — бумаги ещё нет", await paper_count(UID) == 0)
    await give(UID, senesch[-1])
    check("оба полных комплекта — бумага выдана", await paper_count(UID) == 1)
    check("повторная проверка бумагу не дублирует", await db.newyear_forge_paper_check(UID) is False)
    check("бумага выдана один раз", await paper_count(UID) == 1)

    check("без доступа кузня закрыта", await db.newyear_forge_has_access(UID) is False)
    check("бумагу другого пилота использовать нельзя", await db.newyear_forge_use_paper(OTHER) == "no_paper")
    check("использование бумаги открывает кузню", await db.newyear_forge_use_paper(UID) == "ok")
    from bot.handlers import cube
    check("бумага пропала при использовании", await paper_count(UID) == 0)
    check("кнопка бумаги в лавке не нужна (нет бумаги)", await cube._has_forge_paper(UID) is False)
    check("доступ открыт", await db.newyear_forge_has_access(UID) is True)
    check("повторно — already", await db.newyear_forge_use_paper(UID) == "already")

    check("внести ингредиент без запаса — none",
          await db.newyear_forge_deposit(UID, config.NEWYEAR_ICE_NAME) == "none")
    check("чужой ингредиент — bad", await db.newyear_forge_deposit(UID, "Сахар") == "bad")
    await give(UID, config.NEWYEAR_ICE_NAME, 4)
    check("внесено 4 льда", await db.newyear_forge_deposit(UID, config.NEWYEAR_ICE_NAME) == "ok")
    check("из инвентаря ушло", await qty(UID, config.NEWYEAR_ICE_NAME) == 0)
    check("в кузне 4 льда", (await db.newyear_forge_deposits(UID)).get(config.NEWYEAR_ICE_NAME) == 4)
    await give(UID, config.NEWYEAR_ICE_NAME, 10)
    check("добрали до нужного — ok", await db.newyear_forge_deposit(UID, config.NEWYEAR_ICE_NAME) == "ok")
    check("сверх нужного не вносится — full", await db.newyear_forge_deposit(UID, config.NEWYEAR_ICE_NAME) == "full")
    check("лишний лёд остался в инвентаре", await qty(UID, config.NEWYEAR_ICE_NAME) == 8)

    check("создание без дропа босса — not_ready", await db.newyear_forge_create(UID) == "not_ready")
    await give(UID, config.NEWYEAR_BOSS_DROP_NAME, 6)
    check("дроп внесён", await db.newyear_forge_deposit(UID, config.NEWYEAR_BOSS_DROP_NAME) == "ok")

    check("создание — ok", await db.newyear_forge_create(UID) == "ok")
    for name in precept + senesch:
        check(f"элемент «{name}» израсходован", await qty(UID, name) == 0)
    for spec in config.NEWYEAR_SUPER_SET_ITEMS:
        check(f"выдан «{spec['name']}»", await qty(UID, spec["name"]) == 1)
    check("выдана глефа", await qty(UID, config.NEWYEAR_SUPER_GLAIVE_NAME) == 1)
    check("внесённое очищено", await db.newyear_forge_deposits(UID) == {})
    check("вторая попытка — not_ready", await db.newyear_forge_create(UID) == "not_ready")

    check("без доступа создание — no_access", await db.newyear_forge_create(OTHER) == "no_access")

    await db.close_db()
    print(f"Smoke 348: {passed} passed, {failed} failed")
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
