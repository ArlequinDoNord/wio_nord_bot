"""Smoke 372: бой в Ледяном кубе — экран боя с фото врага, обморожение, репутация по группам.

Проверяет:
1. Колонки: newyear_enemies.on_hit_effects, cube_runs.frost_left / enemy_round.
2. Сид обморожения: базовые 5%, сильные 10%, Крампус 15%, Торвальд 20%, барс без эффектов; admin_tuned не трогается.
3. Фото врага: image → photo_key → текст без фото; переходы текст↔фото в _paint.
4. Экран боя: имя крупно, HP врага и пилота с числами, статы врага, эффекты, раунд.
5. Обморожение: наложение по шансу, лечение ×0.5, спад, снятие зельем (cure_frostbite).
6. Репутация рыцарей за врага по группам: basic 2, strong 3, sub_boss 4, boss 5.

Запуск: .venv\\Scripts\\python.exe smoke_372.py
"""
import asyncio
import json
import os
import sys

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke372.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

UID = 372001
PHOTO_KEY = "_smoke372"


class FakeMsg:
    def __init__(self, photo=None):
        self.photo = photo
        self.calls = []
        self.last_text = ""

    async def edit_media(self, media, reply_markup=None):
        self.calls.append("edit_media")
        self.last_text = media.caption or ""

    async def edit_text(self, text, reply_markup=None):
        self.calls.append("edit_text")
        self.last_text = text

    async def answer_photo(self, photo, caption=None, reply_markup=None):
        self.calls.append("answer_photo")
        self.last_text = caption or ""

    async def answer(self, text, reply_markup=None):
        self.calls.append("answer")
        self.last_text = text

    async def delete(self):
        self.calls.append("delete")


class FakeCb:
    def __init__(self, uid, data="", photo=None):
        class _U:
            pass
        self.from_user = _U()
        self.from_user.id = uid
        self.data = data
        self.message = FakeMsg(photo)

    async def answer(self, *args, **kwargs):
        return None


async def run():
    import config
    import database.db as db
    from bot.handlers import cube
    from utils import onhit
    from utils.localization import STRINGS

    await db.init_db()
    passed = 0
    failed = 0

    def check(name, cond, extra=""):
        nonlocal passed, failed
        shown = name.encode("cp1251", "replace").decode("cp1251")
        if cond:
            passed += 1
            print(f"  OK   {shown}")
        else:
            failed += 1
            print(f"  FAIL {shown} {extra}")

    orig_pilot = cube.roll_pilot_damage
    orig_enemy = cube.roll_enemy_damage
    photo_file = os.path.join("assets", "img", f"{PHOTO_KEY}_day.jpg")
    made_photo = False
    try:
        await db.add_user(UID, "smoke372", "Smoke", "")
        await db.ensure_mine_items()
        await db.ensure_cube_loot_items()
        await db.ensure_cube_items()

        print("1. Колонки")
        check("newyear_enemies.on_hit_effects есть", await db_has_column("newyear_enemies", "on_hit_effects"))
        check("cube_runs.frost_left есть", await db_has_column("cube_runs", "frost_left"))
        check("cube_runs.enemy_round есть", await db_has_column("cube_runs", "enemy_round"))

        print("2. Сид обморожения")
        await db.ensure_cube_placeholder_enemies()
        expected = {"cube_basic_1": 5, "cube_basic_2": 5, "cube_basic_3": 5,
                    "cube_strong_1": 10, "cube_strong_2": 10, "cube_strong_3": 10,
                    "cube_sub_boss": 15, "cube_boss": 20}
        for key, chance in expected.items():
            row = await db.get_source_enemy_by_key("newyear", key, "cube")
            effects = onhit.parse_on_hit_effects(row["on_hit_effects"]) if row else []
            ok = len(effects) == 1 and effects[0]["kind"] == "frostbite" and effects[0]["chance"] == chance
            check(f"{key}: обморожение {chance}%", ok, str(effects))
        bars = await db.get_source_enemy_by_key("newyear", "cube_bars", "cube")
        check("cube_bars без обморожения", onhit.parse_on_hit_effects(bars["on_hit_effects"]) == [])
        check("config: барс не в таблице шанса", "cube_bars" not in config.CUBE_ENEMY_FROSTBITE_CHANCE)

        strong1 = await db.get_source_enemy_by_key("newyear", "cube_strong_1", "cube")
        await db.set_source_enemy_on_hit_effects("newyear", strong1["id"], [])
        await db.ensure_cube_placeholder_enemies()
        fresh = await db.get_source_enemy_by_key("newyear", "cube_strong_1", "cube")
        check("admin_tuned: правка админа не перезаписана", onhit.parse_on_hit_effects(fresh["on_hit_effects"]) == [])

        print("3. Фото врага")
        check("image важнее photo_key", cube._cube_enemy_media({"image": "FILE", "photo_key": PHOTO_KEY}) == ("FILE", None))
        os.makedirs(os.path.dirname(photo_file), exist_ok=True)
        with open(photo_file, "wb") as fh:
            fh.write(b"\xff\xd8\xff\xd9")
        made_photo = True
        pid, path = cube._cube_enemy_media({"image": None, "photo_key": PHOTO_KEY})
        check("photo_key → локальный файл", pid is None and path is not None and os.path.isfile(path), str(path))
        check("без image и photo_key — текст", cube._cube_enemy_media({"image": None, "photo_key": None}) == (None, None))
        check("photo_key без файла — текст", cube._cube_enemy_media({"photo_key": "__nope__"}) == (None, None))

        print("4. Переходы экрана _paint")
        kb = None
        cb = FakeCb(UID, photo=None)
        await cube._paint(cb, "t", kb, photo_id="F")
        check("текст → фото: answer_photo + delete", cb.message.calls == ["answer_photo", "delete"], str(cb.message.calls))
        cb = FakeCb(UID, photo=[1])
        await cube._paint(cb, "t", kb, photo_id="F")
        check("фото → фото: edit_media", cb.message.calls == ["edit_media"], str(cb.message.calls))
        cb = FakeCb(UID, photo=[1])
        await cube._paint(cb, "t", kb)
        check("фото → текст: answer + delete", cb.message.calls == ["answer", "delete"], str(cb.message.calls))
        cb = FakeCb(UID, photo=None)
        await cube._paint(cb, "t", kb)
        check("текст → текст: edit_text", cb.message.calls == ["edit_text"], str(cb.message.calls))

        print("5. Экран боя")
        enemy = dict(await cube._cube_enemy("cube_basic_1", UID))
        stats = await cube._cube_stats(UID, {"armor_bonus": 0, "hp_max_delta": 0, "forge_left": 0})
        run = {"pos": 2, "hp": 30, "enemy_hp": 20, "enemy_round": 3, "frost_left": 2, "enemy_bleed": 0}
        text = cube._cube_battle_text(run, enemy, stats, ["Ты наносишь 4 урона."])
        check("имя врага крупно", enemy["name"].upper() in text)
        check("HP врага с числами", f"20/{enemy['hp']}" in text, text)
        check("статы врага", f"Урон {enemy['dmg_min']}–{enemy['dmg_max']}" in text and f"Уклонение {enemy['dodge']}%" in text)
        check("HP пилота с числами", f"30/{stats['hp_max']}" in text)
        check("обморожение в эффектах", "Обморожение" in text)
        check("номер раунда 4", "Раунд 4" in text)
        check("комната 3 из N", "комната 3 из" in text)
        check("строка раунда в конце", "Ты наносишь 4 урона." in text)

        print("6. Обморожение: механика")
        store_run = {"frost_left": 0}
        chance_100 = {"kind": "frostbite", "chance": 100, "rounds": 4}
        lines = cube._frost_proc({"name": "Тест", "on_hit_effects": json.dumps([chance_100])}, store_run,
                                 {"dodged": False})
        check("шанс 100%: обморожение на 4 хода", store_run["frost_left"] == 4 and len(lines) == 1)
        store_run = {"frost_left": 0}
        check("уворот: обморожения нет", cube._frost_proc({"name": "Тест", "on_hit_effects": json.dumps([chance_100])},
                                                          store_run, {"dodged": True}) == []
              and store_run["frost_left"] == 0)
        store_run = {"frost_left": 0}
        check("шанс 0: обморожения нет", cube._frost_proc({"name": "Тест", "on_hit_effects": "[]"}, store_run,
                                                           {"dodged": False}) == [])
        check("лечение ×0.5: 10 → 5", cube._frost_heal(10, 0.5) == 5)
        check("лечение не ниже 1: 1 → 1", cube._frost_heal(1, 0.5) == 1)
        check("без обморожения лечение полное", cube._frost_heal(10, 1.0) == 10)
        tick_run = {"frost_left": 2}
        check("спад: 2 → 1", cube._frost_tick(tick_run) == [] and tick_run["frost_left"] == 1)
        expired = cube._frost_tick(tick_run)
        check("спад: 1 → 0 с фразой", tick_run["frost_left"] == 0 and len(expired) == 1, str(expired))

        print("7. Репутация по группам и интеграция раунда")
        for key in ("cube_basic_1", "cube_strong_2", "cube_sub_boss", "cube_boss"):
            check(f"config: {key} в KNIGHTS_REP_BY_GROUP", key in config.KNIGHTS_REP_BY_GROUP)
        check("KNIGHTS_REP_BY_GROUP: 2/3/4/5",
              [config.KNIGHTS_REP_BY_GROUP[k] for k in ("cube_basic_1", "cube_strong_2", "cube_sub_boss", "cube_boss")]
              == [2, 3, 4, 5])
        check("KNIGHTS_REP_PER_ENEMY не тронута", config.KNIGHTS_REP_PER_ENEMY == 5)
        check("барс без репутации", config.KNIGHTS_REP_BY_GROUP["cube_bars"] == 0)
        from utils.localization import STRINGS as _S
        check("бегство: предупреждение ru/en",
              "выкинет тебя из пространства куба" in _S["cube.flee.warn"]["ru"]
              and "cube's space" in _S["cube.flee.warn"]["en"])
        check("бегство: обработчик подтверждения есть", hasattr(cube, "cube_flee_cb"))

        cube.roll_enemy_damage = lambda stats, enemy, pierce_pct=None: {
            "damage": 0, "dodged": True, "raw": 0, "armor_blocked": 0, "crit": False, "pierced": False}
        cube.roll_pilot_damage = lambda stats, enemy: {
            "damage": 999, "dodged": False, "raw": 999, "armor_blocked": 0, "crit": False}

        async def start(key, types, hp=50):
            await db.end_cube_run(UID)
            await db.start_cube_run(UID, ["A00001"], [types], hp, [])
            await db.update_cube_run(UID, enemy_key=key, enemy_hp=1)
            return await db.get_cube_run(UID)

        for key, room, want in (("cube_basic_1", "basic", 2), ("cube_strong_2", "strong", 3),
                                ("cube_sub_boss", "sub_boss", 4), ("cube_boss", "boss", 5)):
            before = await db.get_reputation(UID, config.CUBE_FACTION_KEY)
            run_row = await start(key, room)
            enemy = await cube._cube_enemy(key, UID)
            cb = FakeCb(UID)
            await cube._cube_round(cb, UID, run_row, enemy)
            after = await db.get_reputation(UID, config.CUBE_FACTION_KEY)
            check(f"победа над {key}: +{want} очков рыцарей", after - before == want, f"{before}->{after}")
            check(f"{key}: текст победы показывает +{want}", f"Очки рыцарей: +{want}." in cb.message.last_text,
                  cb.message.last_text)

        print("8. Интеграция: обморожение в раунде, спад, снятие при смерти врага")
        cube.roll_pilot_damage = orig_pilot
        cube.roll_enemy_damage = lambda stats, enemy, pierce_pct=None: {
            "damage": 2, "dodged": False, "raw": 2, "armor_blocked": 0, "crit": False, "pierced": False}
        run_row = await start("cube_basic_1", "basic")
        await db.update_cube_run(UID, enemy_hp=500)
        run_row = await db.get_cube_run(UID)
        enemy = dict(await cube._cube_enemy("cube_basic_1", UID))
        enemy["on_hit_effects"] = json.dumps([chance_100])
        await cube._cube_round(FakeCb(UID), UID, run_row, enemy)
        row = await db.get_cube_run(UID)
        check("попадание 100%: в БД frost_left=4", row and row["frost_left"] == 4, str(row and row["frost_left"]))
        check("enemy_round вырос", row and row["enemy_round"] == 1)

        enemy["on_hit_effects"] = "[]"
        await cube._cube_round(FakeCb(UID), UID, await db.get_cube_run(UID), enemy)
        row = await db.get_cube_run(UID)
        check("спад в раунде: frost_left 4 → 3", row["frost_left"] == 3, str(row["frost_left"]))

        await db.update_cube_run(UID, enemy_hp=1)
        cube.roll_pilot_damage = lambda stats, enemy: {
            "damage": 999, "dodged": False, "raw": 999, "armor_blocked": 0, "crit": False}
        await cube._cube_round(FakeCb(UID), UID, await db.get_cube_run(UID), enemy)
        row = await db.get_cube_run(UID)
        check("смерть врага снимает обморожение", row["frost_left"] == 0 and row["enemy_key"] == cube.CUBE_DONE)

        print("9. Слот зелья: ×0.5 без снятия и снятие обморожения")
        cube.roll_enemy_damage = lambda stats, enemy, pierce_pct=None: {
            "damage": 0, "dodged": True, "raw": 0, "armor_blocked": 0, "crit": False, "pierced": False}
        ore = await db.get_item_by_name("Железная руда")
        await db.add_inventory_item(UID, ore["id"], 5)
        loadout_plain = [{"slot": "potion1", "id": int(ore["id"]), "name": "Тестовое зелье", "heal": 20,
                          "cure_frostbite": 0}]
        await db.end_cube_run(UID)
        await db.start_cube_run(UID, ["A00001"], ["basic"], 10, loadout_plain)
        await db.update_cube_run(UID, enemy_key="cube_basic_1", enemy_hp=500, frost_left=4)
        run_row = await db.get_cube_run(UID)
        await cube._cube_slot_flow(FakeCb(UID, data="cube:slot:potion1"), confirmed=True)
        row = await db.get_cube_run(UID)
        check("обморожение: зелье лечит ×0.5 (10 → 20 → 20, +10)", row["hp"] == 20, str(row["hp"]))
        check("обморожение спадает в ходе боя: 4 → 3", row["frost_left"] == 3, str(row["frost_left"]))

        loadout_cure = [{"slot": "potion1", "id": int(ore["id"]), "name": "Тестовое зелье", "heal": 20,
                         "cure_frostbite": 1}]
        await db.end_cube_run(UID)
        await db.start_cube_run(UID, ["A00001"], ["basic"], 10, loadout_cure)
        await db.update_cube_run(UID, enemy_key="cube_basic_1", enemy_hp=500, frost_left=4)
        await cube._cube_slot_flow(FakeCb(UID, data="cube:slot:potion1"), confirmed=True)
        row = await db.get_cube_run(UID)
        check("зелье cure_frostbite снимает обморожение", row["frost_left"] == 0, str(row["frost_left"]))
        check("после снятия лечение полное: 10 → 30", row["hp"] == 30, str(row["hp"]))

        print("10. Локализация новых ключей (ru и en)")
        new_keys = ("cube.btn.flee", "cube.battle.title", "cube.battle.head", "cube.battle.stats",
                    "cube.battle.enemy_hp", "cube.battle.you_hp", "cube.battle.enemy_bleed",
                    "cube.battle.round", "cube.run.frost_cured")
        for key in new_keys:
            entry = STRINGS.get(key, {})
            check(f"{key}: ru и en", "ru" in entry and "en" in entry)
    finally:
        cube.roll_pilot_damage = orig_pilot
        cube.roll_enemy_damage = orig_enemy
        if made_photo and os.path.isfile(photo_file):
            os.remove(photo_file)
        await db.close_db()

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


async def db_has_column(table, column):
    import database.db as db
    conn = await db.get_db()
    cur = await conn.execute(f"PRAGMA table_info({table})")
    rows = await cur.fetchall()
    return any(r["name"] == column for r in rows)


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
