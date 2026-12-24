"""Smoke v0.51.4: комплекты новогоднего ивента (A2) и дальнобойный слот под фейерверк.

Проверяет:
1. Все предметы NEWYEAR_OUTFIT_ITEMS создаются скрытыми (is_available = 0); повторный вызов ничего не добавляет.
2. Одежда попадает в свой слот (шлем/куртка/перчатки/ботинки/штаны) и не в чужой.
3. Сабля и посох — оружие (category weapon), урон из конфига; посох несёт оглушение (stun 10%, 20).
4. Слот weapon_aux открыт (не в EQUIPMENT_LOCKED_SLOTS), подписан «Вспомогательное оружие»,
   фейерверк подходит в него.
5. Глефа — оружие с уроном 5.

Запуск: .venv\\Scripts\\python.exe smoke_346.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke346.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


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

    check("первый запуск создаёт предметы", await db.ensure_newyear_outfit_items() is True)
    check("повторный запуск ничего не добавляет", await db.ensure_newyear_outfit_items() is False)

    items = {}
    for spec in config.NEWYEAR_OUTFIT_ITEMS:
        item = await db.get_item_by_name(spec["name"])
        items[spec["name"]] = item
        check(f"«{spec['name']}» создан", item is not None)
        if item:
            check(f"«{spec['name']}» скрыт", int(item["is_available"] or 0) == 0)

    armor_slots = {"head", "body", "hands", "legs", "pants"}
    for spec in config.NEWYEAR_OUTFIT_ITEMS:
        item = items.get(spec["name"])
        if not item or spec["slot"] not in armor_slots:
            continue
        check(f"«{spec['name']}» в слоте {spec['slot']}",
              db.item_fits_slot(item, spec["slot"]) is True)
        other = "legs" if spec["slot"] != "legs" else "head"
        check(f"«{spec['name']}» не в слоте {other}", db.item_fits_slot(item, other) is False)

    sabre = items.get("Сабля Ледяного Прецептора")
    check("сабля — оружие", sabre is not None and sabre["category"] == "weapon" and sabre["damage"] == 3)
    staff = items.get("Витой посох Морозного Сенешаля")
    check("посох — урон 4", staff is not None and staff["damage"] == 4)
    check("посох — оглушение 10% (20)",
          staff is not None and staff["weapon_effect"] == "stun"
          and staff["weapon_effect_chance"] == 10 and staff["weapon_effect_dmg"] == 20)
    glaive = items.get("Глефа Первозданного Покрова")
    check("глефа — урон 5", glaive is not None and glaive["damage"] == 5)

    for spec in config.NEWYEAR_SUPER_SET_ITEMS:
        sitem = await db.get_item_by_name(spec["name"])
        check(f"секретный «{spec['name']}» создан и скрыт",
              sitem is not None and int(sitem["is_available"] or 0) == 0)

    uid = 991346
    await db.add_user(uid, "tester346", "Тест", "")
    check("без комплектов секретный не открыт", await db.newyear_super_set_unlocked(uid) is False)
    partial = config.NEWYEAR_PRECEPTOR_SET[:-1]
    for name in partial:
        await db.add_inventory_item(uid, (await db.get_item_by_name(name))["id"], 1)
    check("почти полный комплект не открывает", await db.newyear_super_set_unlocked(uid) is False)
    for name in config.NEWYEAR_PRECEPTOR_SET[-1:] + config.NEWYEAR_SENESCHAL_SET:
        await db.add_inventory_item(uid, (await db.get_item_by_name(name))["id"], 1)
    check("оба полных комплекта открывают секретный", await db.newyear_super_set_unlocked(uid) is True)

    check("слот weapon_aux открыт", "weapon_aux" not in db.EQUIPMENT_LOCKED_SLOTS)
    check("подпись weapon_aux — «Вспомогательное оружие»",
          db.EQUIPMENT_SLOT_LABELS.get("weapon_aux") == "Вспомогательное оружие")
    firework = items.get("Новогодний фейерверк")
    check("фейерверк подходит в weapon_aux",
          firework is not None and db.item_fits_slot(firework, "weapon_aux") is True)
    check("фейерверк не подходит в weapon", firework is not None and db.item_fits_slot(firework, "weapon") is False)

    check("рецепты секретного комплекта: первый запуск добавляет", await db.ensure_newyear_super_recipes() is True)
    check("рецепты: повторный запуск ничего не добавляет", await db.ensure_newyear_super_recipes() is False)
    check("улучшенный посох создан",
          await db.get_item_by_name(config.NEWYEAR_IMPROVED_STAFF_NAME) is not None)
    for result, part_a, part_b, extra in config.NEWYEAR_SUPER_RECIPES:
        conn = await db.get_db()
        cur = await conn.execute("SELECT ingredients, is_available, result_item_name FROM recipes WHERE name = ?",
                                 (result,))
        row = await cur.fetchone()
        check(f"рецепт «{result}» скрыт", row is not None and int(row["is_available"] or 0) == 0)
        if row:
            import json as _json
            ings = _json.loads(row["ingredients"])
            check(f"рецепт «{result}» — три ингредиента", [n for n, _q in ings] == [part_a, part_b, extra])
            check(f"рецепт «{result}» результат", row["result_item_name"] == result)

    print(f"Smoke 346: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    failed = asyncio.run(run())
    sys.exit(1 if failed else 0)
