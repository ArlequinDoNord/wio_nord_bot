"""Smoke v0.51.7: бой и кузня — электричество, два эффекта глефы, фейерверк как боевой расходник,
посох в кузне (улучшенный, если есть).

Проверяет:
1. Сабля — электричество (weapon_effect); глефа — оглушение и электричество (два эффекта, каждый со своим шансом).
2. _weapon_effects: у оружия без второго эффекта один, у глефы два, у пустого — ноль.
3. Синхронизация: существующая сабля (создана без эффекта) получает электричество после повторного запуска.
4. Кузня: секретный комплект открыт и с улучшенным посохом вместо обычного.
5. Кузня: при улучшенном посохе создание берёт его, обычный посох остаётся.
6. Фейерверк: без экипировки _take_firework → False; с фейерверком в weapon_aux — списывает заряд.
7. Тексты электричества, фейерверка и бонуса есть в STRINGS (ru и en).

Запуск: .venv\\Scripts\\python.exe smoke_349.py
"""
import asyncio
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke349.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))

UID = 991350


async def run():
    import config
    import database.db as db
    from bot.handlers import dungeon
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

    await db.add_user(UID, "tester349", "Тест", "")
    await db.ensure_newyear_outfit_items()
    await db.ensure_newyear_forge_items()

    saber = await db.get_item_by_name("Сабля Ледяного Прецептора")
    glaive = await db.get_item_by_name(config.NEWYEAR_SUPER_GLAIVE_NAME)
    check("сабля — электричество", saber["weapon_effect"] == "electric" and int(saber["weapon_effect_chance"]) == 15)
    check("глефа — оглушение (первый)", glaive["weapon_effect"] == "stun")
    check("глефа — электричество (второй)", glaive["weapon_effect2"] == "electric"
          and int(glaive["weapon_effect2_chance"]) == 15)

    effs_glaive = dungeon._weapon_effects(dict(glaive))
    check("глефа даёт два эффекта", [e[0] for e in effs_glaive] == ["stun", "electric"], str(effs_glaive))
    effs_saber = dungeon._weapon_effects(dict(saber))
    check("сабля даёт один эффект", [e[0] for e in effs_saber] == ["electric"], str(effs_saber))
    check("пустое оружие — ноль эффектов", dungeon._weapon_effects(None) == [])

    conn = await db.get_db()
    await conn.execute("UPDATE items SET weapon_effect = NULL, weapon_effect_chance = 0, weapon_effect_dmg = 0 "
                       "WHERE name = ?", ("Сабля Ледяного Прецептора",))
    await conn.commit()
    await db.ensure_newyear_outfit_items()
    saber = await db.get_item_by_name("Сабля Ледяного Прецептора")
    check("повторный запуск дописывает эффект существующей сабле", saber["weapon_effect"] == "electric")

    async def give(name, n=1):
        item = await db.get_item_by_name(name)
        await db.add_inventory_item(UID, item["id"], n)

    for name in config.NEWYEAR_PRECEPTOR_SET:
        await give(name)
    for name in config.NEWYEAR_SENESCHAL_SET[:-1]:
        await give(name)
    check("обычный посох не выдан — комплект не открыт", await db.newyear_super_set_unlocked(UID) is False)
    await give(config.NEWYEAR_IMPROVED_STAFF_NAME)
    check("улучшенный посох заменяет обычный — комплект открыт", await db.newyear_super_set_unlocked(UID) is True)

    await give(config.NEWYEAR_SENESCHAL_SET[-1])
    await db.newyear_forge_paper_check(UID)
    await db.newyear_forge_use_paper(UID)
    for name, need in config.NEWYEAR_FORGE_NEEDS:
        await give(name, need)
        await db.newyear_forge_deposit(UID, name)
    check("создание с улучшенным посохом — ok", await db.newyear_forge_create(UID) == "ok")
    improved = await db.get_item_by_name(config.NEWYEAR_IMPROVED_STAFF_NAME)
    inv = await db.get_inventory_item(UID, improved["id"])
    check("улучшенный посох израсходован", inv is None or int(inv["quantity"] or 0) == 0)
    regular = await db.get_item_by_name(config.NEWYEAR_SENESCHAL_SET[-1])
    inv = await db.get_inventory_item(UID, regular["id"])
    check("обычный посох не тронут (лежит в инвентаре)", inv is not None and int(inv["quantity"] or 0) == 1)

    check("без фейерверка в слоте — заряд не списывается", await dungeon._take_firework(UID) is False)
    firework = await db.get_item_by_name(config.NEWYEAR_FIREWORK_NAME)
    await give(config.NEWYEAR_FIREWORK_NAME, 2)
    await db.set_equipment_slot(UID, "weapon_aux", firework["id"])
    slot = await dungeon._firework_slot(UID)
    check("фейерверк виден как боевой расходник", slot is not None and slot["quantity"] == 2)
    check("заряд списан", await dungeon._take_firework(UID) is True)
    slot = await dungeon._firework_slot(UID)
    check("осталось 1 заряд", slot is not None and slot["quantity"] == 1)

    check("фаза 2 босса — последняя треть здоровья", config.BOSS_PHASE2_HP_PCT == 33)
    check("фаза 2 босса — урон умножается", config.BOSS_PHASE2_DMG_MULT > 1)
    for key in ("battle.weapon.label.electric", "battle.weapon.attack.electric", "battle.weapon.electric_bonus",
                "battle.weapon.electric_applied", "dungeon.btn.firework", "dungeon.fight.firework",
                "dungeon.alert.no_firework", "boss.phase2.line"):
        check(f"текст «{key}» ru и en", key in STRINGS and "ru" in STRINGS[key] and "en" in STRINGS[key])

    await db.close_db()
    print(f"Smoke 349: {passed} passed, {failed} failed")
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
