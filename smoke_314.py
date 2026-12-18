# -*- coding: utf-8 -*-
"""Smoke 314 — фото водорослей, лут при выходе из подземелья, запрет «Муки», награда «Гендальф».

Проверки:
a) Главное фото «Кусочек водорослей» = фото озёрного мусора. Миграция sync_seaweed_item_photo
   идемпотентна; водохранилищный мусор без своего фото берёт фото предмета (DB wins над локальным файлом).
b) Выход из подземелья в город: строки лута «Название ×N» (ru и en), с НМ.
c) «Мука» (ингредиент без эффекта) не списывается и отказывает (inv_use и process_item_use, ru/en).
   Расходник с эффектом (ОД) по-прежнему тратится.
d) Ачивка «Теперь Я Гендальф Белый!» (один уровень, 🧙): старая награда превращается в строку уровня
   на месте (выдачи не дублируются), отдельная старая строка сливается, ретро-выдача по логам
   «Использовал «Мука»» (только тем, кто использовал), держатели видят ачивку в достижениях, не в медалях;
   скидка 1% считается один раз (100 НМ → 99 НМ), повторный запуск ничего не меняет, переименование не
   создаёт дубль.

Запуск: .venv\\Scripts\\python.exe smoke_314.py
"""
import asyncio
import os
import sys
from types import SimpleNamespace

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke314.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

SEAWEED = "Кусочек водорослей"
FLOUR = "Мука"
LEAF = "Лапка паука"
LAKE_PHOTO = "FID_LAKE_SMOKE314"


class FakeState:
    def __init__(self):
        self._data = {}

    async def get_data(self):
        return dict(self._data)

    async def update_data(self, **kw):
        self._data.update(kw)

    async def clear(self):
        self._data.clear()


class FakeMessage:
    def __init__(self):
        self.sent = []

    async def answer(self, text=None, *a, **kw):
        self.sent.append(text)


class FakeCallback:
    def __init__(self, user_id, data=""):
        self.from_user = SimpleNamespace(id=user_id)
        self.message = FakeMessage()
        self.data = data

    async def answer(self, *a, **kw):
        return True


async def run():
    from database.db import (
        init_db, close_db, get_db, seed_default_items, seed_dungeon,
        ensure_dungeon_shop_items, ensure_dungeon_enemy_drops, ensure_life_items,
        ensure_dungeon_reservoir_items, ensure_water_fish, ensure_kvp_award,
        ensure_market_license_item, migrate_legacy_junk, update_water_junk, ensure_recipes,
        add_user, get_item_by_name, get_inventory_item, add_inventory_item,
        start_dungeon_run, get_active_run, add_run_item, get_all_dungeons,
        process_item_use, item_has_effect, log_activity,
        sync_seaweed_item_photo, ensure_achievements, ensure_gandalf_achievement,
        create_award, grant_award, set_setting, get_user_medals, get_user_achievements,
        shop_price_for, get_award_bonus, GANDALF_AWARD_NAME, GANDALF_AKEY,
    )
    from utils.localization import use_lang
    from bot.handlers.fishing import junk_photo
    from bot.handlers.start import _abandon_active_run_if_left
    from bot.handlers.inventory import inv_use

    await init_db()
    await seed_default_items()
    await seed_dungeon()
    await ensure_dungeon_shop_items()
    await ensure_dungeon_enemy_drops()
    await ensure_life_items()
    await ensure_dungeon_reservoir_items()
    await ensure_water_fish()
    await ensure_kvp_award()
    await ensure_market_license_item()
    await migrate_legacy_junk()
    await ensure_recipes()

    passed = 0
    failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"  OK  {name}")
        else:
            failed += 1
            print(f"  FAIL: {name}")

    uid_u = 999140
    uid_plain = 999141
    uid_flour = 999142
    uid_no_flour = 999143
    uid_run = 999144
    for uid in (uid_u, uid_plain, uid_flour, uid_no_flour, uid_run):
        await add_user(uid, f"tester{uid}", "Тест", "")

    try:
        async def item_id(name):
            it = await get_item_by_name(name)
            return it["id"] if it else None

        async def photo_of(name):
            conn = await get_db()
            row = await (await conn.execute(
                "SELECT photo_file_id FROM items WHERE name = ?", (name,))).fetchone()
            return row["photo_file_id"] if row else None

        print("\na) Фото водорослей")
        await update_water_junk("lake", SEAWEED, "photo_file_id", LAKE_PHOTO)
        await update_water_junk("reservoir", SEAWEED, "photo_file_id", None)
        check("до миграции фото предмета пустое", not await photo_of(SEAWEED))
        check("миграция сработала", await sync_seaweed_item_photo() is True)
        check("фото предмета = фото озёрного мусора", await photo_of(SEAWEED) == LAKE_PHOTO)
        check("повторный запуск ничего не меняет", await sync_seaweed_item_photo() is False)
        check("значение не сбилось", await photo_of(SEAWEED) == LAKE_PHOTO)
        check("водохранилищный мусор без своего фото берёт фото предмета",
              await junk_photo("reservoir", SEAWEED) == LAKE_PHOTO)
        check("озёрный мусор отдаёт своё фото", await junk_photo("lake", SEAWEED) == LAKE_PHOTO)

        print("\nb) Лут при выходе из подземелья")
        dungeon = (await get_all_dungeons(training=False))[0]
        leaf_id = await item_id(LEAF)
        sea_id = await item_id(SEAWEED)
        check("предметы лута есть в каталоге", bool(leaf_id) and bool(sea_id))

        await start_dungeon_run(uid_run, dungeon["id"])
        run = await get_active_run(uid_run)
        await add_run_item(run["id"], leaf_id, 2)
        await add_run_item(run["id"], sea_id, 1)
        text_ru = await _abandon_active_run_if_left(uid_run, FakeState())
        check("ru: имя первого предмета с ×2", f"{LEAF} ×2" in (text_ru or ""))
        check("ru: имя второго предмета с ×1", f"{SEAWEED} ×1" in (text_ru or ""))
        check("ru: текст выхода", "забег завершён" in (text_ru or ""))
        check("лут перенесён в инвентарь",
              (await get_inventory_item(uid_run, leaf_id))["quantity"] == 2)

        await start_dungeon_run(uid_run, dungeon["id"])
        run = await get_active_run(uid_run)
        await add_run_item(run["id"], leaf_id, 2)
        use_lang("en")
        try:
            text_en = await _abandon_active_run_if_left(uid_run, FakeState())
        finally:
            use_lang("ru")
        check("en: имя предмета с ×2", f"{LEAF} ×2" in (text_en or ""))
        check("en: текст выхода по-английски", "the run is over" in (text_en or ""))

        print("\nc) Мука: запрет использования, расходник с эффектом тратится")
        flour_id = await item_id(FLOUR)
        check("«Мука» в каталоге", bool(flour_id))
        check("«Мука» не имеет эффекта", not item_has_effect(await _item_row(flour_id)))
        check("«Кусочек водорослей» имеет эффект (ОД)", item_has_effect(await _item_row(sea_id)))
        await add_inventory_item(uid_flour, flour_id, 2)
        ok, msg = await process_item_use(uid_flour, flour_id)
        check("process_item_use отказывает", ok is False)
        check("текст отказа — про ингредиент", "ингредиент" in msg)
        check("количество «Муки» не изменилось",
              (await get_inventory_item(uid_flour, flour_id))["quantity"] == 2)

        cb = FakeCallback(uid_flour, f"inv_use:{flour_id}")
        await inv_use(cb)
        check("кнопка «Использовать» показывает отказ",
              cb.message.sent and cb.message.sent[-1].startswith("❌") and "ингредиент" in cb.message.sent[-1])
        check("после кнопки «Муки» по-прежнему 2",
              (await get_inventory_item(uid_flour, flour_id))["quantity"] == 2)

        use_lang("en")
        try:
            ok_en, msg_en = await process_item_use(uid_flour, flour_id)
        finally:
            use_lang("ru")
        check("en: отказ на английском", ok_en is False and "can't be used on its own" in msg_en)

        await add_inventory_item(uid_flour, sea_id, 1)
        ok_s, msg_s = await process_item_use(uid_flour, sea_id)
        check("расходник с ОД использовался", ok_s is True)
        left = await get_inventory_item(uid_flour, sea_id)
        check("расходник с ОД списан", (left["quantity"] if left else 0) == 0)

        print("\nd) Ачивка «Гендальф» (перенос старой награды, ретро, скидка)")
        await log_activity(uid_no_flour, "item_use", f"Использовал «{SEAWEED}»")
        await log_activity(uid_u, "item_use", f"Использовал «{FLOUR}»")
        await log_activity(uid_plain, "item_use", f"Использовал «{FLOUR}» из улова")

        conn = await get_db()
        _, legacy_id = await create_award(GANDALF_AWARD_NAME, "старая награда", "🧙", None,
                                          bonus_shop_discount=1)
        await set_setting("gandalf_award_id", str(legacy_id))
        await grant_award(uid_u, legacy_id, granted_by=None, comment="старая выдача")
        await ensure_achievements()
        aid = await ensure_gandalf_achievement()
        check("ачивка создана", bool(aid))
        check("старая награда превращена в строку уровня на месте", aid == legacy_id)
        arow = await (await conn.execute("SELECT * FROM awards WHERE id = ?", (aid,))).fetchone()
        check("achievement_key = gandalf, уровень 1",
              arow["achievement_key"] == GANDALF_AKEY and arow["achievement_level"] == 1)
        check("имя ачивки", arow["name"] == GANDALF_AWARD_NAME)
        check("эмодзи 🧙", arow["emoji"] == "🧙")
        check("bonus_shop_discount = 1", arow["bonus_shop_discount"] == 1)

        async def holders():
            rows = await (await conn.execute(
                "SELECT user_id FROM user_awards WHERE award_id = ?", (aid,))).fetchall()
            return sorted(r["user_id"] for r in rows)

        async def ach_holders():
            rows = await (await conn.execute(
                "SELECT user_id, level FROM user_achievements WHERE akey = ?",
                (GANDALF_AKEY,))).fetchall()
            return {r["user_id"]: r["level"] for r in rows}

        granted = await holders()
        print(f"  выдачи: {len(granted)} пользователь(ей) → {granted}")
        check("выдана тем, кто использовал «Мука»", uid_u in granted and uid_plain in granted)
        check("не выдана тем, кто использовал другое", uid_no_flour not in granted)
        check("ровно 2 пользователя (старый держатель без дубля)", len(granted) == 2)
        check("у старого держателя одна строка выдачи",
              (await (await conn.execute(
                  "SELECT COUNT(*) AS c FROM user_awards WHERE award_id = ? AND user_id = ?",
                  (aid, uid_u))).fetchone())["c"] == 1)
        ach = await ach_holders()
        check("держатели получили уровень ачивки", ach.get(uid_u) == 1 and ach.get(uid_plain) == 1)
        check("не-держатель без строки ачивки", uid_no_flour not in ach)
        check("ачивка не в списке медалей",
              all(m["award_id"] != aid for m in await get_user_medals(uid_u)))
        check("ачивка в разделе достижений",
              any(a["akey"] == GANDALF_AKEY and a["level"] == 1
                  for a in await get_user_achievements(uid_u)))

        await ensure_gandalf_achievement()
        check("повторный запуск не дублирует выдачу", await holders() == granted)

        _, legacy2 = await create_award("Старое название Гендальфа", "старая", "🧙", None,
                                        bonus_shop_discount=1)
        await grant_award(uid_no_flour, legacy2, granted_by=None, comment="старая выдача 2")
        await set_setting("gandalf_award_id", str(legacy2))
        check("слияние отдельной старой строки: тот же id ачивки",
              await ensure_gandalf_achievement() == aid)
        check("отдельная старая строка удалена",
              (await (await conn.execute(
                  "SELECT COUNT(*) AS c FROM awards WHERE id = ?", (legacy2,))).fetchone())["c"] == 0)
        granted2 = await holders()
        check("старый держатель перенесён одной строкой",
              granted2.count(uid_no_flour) == 1 and len(set(granted2)) == 3 and len(granted2) == 3)
        check("старый держатель видит ачивку", (await ach_holders()).get(uid_no_flour) == 1)
        check("после слияния повторный запуск ничего не меняет",
              await ensure_gandalf_achievement() == aid and await holders() == granted2)

        await conn.execute("UPDATE awards SET name = ? WHERE id = ?", ("Переименовано", aid))
        await conn.commit()
        check("переименование не создаёт дубль (поиск по ключу)",
              await ensure_gandalf_achievement() == aid and
              (await (await conn.execute(
                  "SELECT COUNT(*) AS c FROM awards WHERE achievement_key = ?",
                  (GANDALF_AKEY,))).fetchone())["c"] == 1)
        await conn.execute("UPDATE awards SET name = ? WHERE id = ?", (GANDALF_AWARD_NAME, aid))
        await conn.commit()

        bonus = await get_award_bonus(uid_u)
        check("скидка в сумме = 1% (одна строка выдачи)", bonus["shop_discount"] == 1)
        check("цена 100 НМ → 99 НМ (один раз)", await shop_price_for(uid_u, 100) == 99)
        check("без ачивки цена 100 НМ", await shop_price_for(uid_run, 100) == 100)
        check("без ачивки скидки нет", (await get_award_bonus(uid_run))["shop_discount"] == 0)

        from database.db import get_run_items
        run_src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "bot", "handlers", "dungeon.py"),
                       encoding="utf-8").read()
        check("экран выхода читает лут по полям строки (r['name'], r['quantity']), не через распаковку словаря",
              'for r in run_items' in run_src and 'for n, q in run_items' not in run_src)

        print(f"\nИТОГО: {passed} passed, {failed} failed")
    finally:
        await close_db()
    return failed


async def _item_row(item_id):
    from database.db import get_item
    return await get_item(item_id)


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
