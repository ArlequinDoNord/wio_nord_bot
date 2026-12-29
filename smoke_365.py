"""Smoke v0.53.5: зелья в боях (лес, шахта, логово, моллюск) — единый механизм.

Проверяет для каждого боя:
1. Зелье из слота лечит (HP растёт, предмет тратится на 1, ход переходит дальше).
2. ОД не списываются при применении зелья.
3. При полном HP без подтверждения — предупреждение с кнопкой «всё равно», предмет цел.
4. С подтверждением при полном HP предмет тратится.

Запуск: .venv\\Scripts\\python.exe smoke_365.py
"""
import asyncio
import os
import sys
from types import SimpleNamespace

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke365.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

UID = 365000
HEAL = 30


class FakeMessage:
    def __init__(self):
        self.sent = []

    async def answer(self, text=None, *a, **kw):
        self.sent.append((text, kw.get("reply_markup")))


class FakeCallback:
    def __init__(self, uid, data):
        self.from_user = SimpleNamespace(id=uid)
        self.data = data
        self.message = FakeMessage()
        self.alerts = []

    async def answer(self, text=None, *a, **kw):
        if text:
            self.alerts.append(text)


class FakeState:
    def __init__(self, state_name=None):
        self._state = state_name

    async def get_state(self):
        return self._state


def callbacks_of(markup):
    out = set()
    for row in getattr(markup, "inline_keyboard", []) or []:
        for btn in row:
            out.add(btn.callback_data)
    return out


def battle(token, hp, hp_max, enemy_hp, kind_key="snake"):
    return {
        "token": token, "player_hp": hp, "player_hp_max": hp_max,
        "player_hp_start": hp, "enemy_hp": enemy_hp, "enemy_hp_max": enemy_hp,
        "enemy_hp_start": enemy_hp, "bat_hp": enemy_hp, "bat_hp_max": enemy_hp,
        "boar_hp": enemy_hp, "boar_hp_max": enemy_hp, "boar_hp_start": enemy_hp,
        "round": 1, "dealt": 0, "taken": 0, "kind": kind_key,
        "emoji": "🐗", "dodge": 0, "armor": 0, "crit_chance": 0, "crit_mult": 1.5,
        "dmg_min": 0, "dmg_max": 0, "loss_ap": 5, "on_hit_effects": [],
        "boar_name": "Тест", "bat_name": "Тест", "enemy_name": "Тест",
        "beast_key": "boar", "is_white_wolf": False, "area": "glade",
        "level": 1, "bat": {}, "boar": {}, "enemy": {"name": "Тест", "loss_ap": 5,
                                                    "dmg_min": 0, "dmg_max": 0},
    }


async def run():
    import database.db as db
    import config
    from bot.handlers import forest, mine, logging_site, dungeon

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

    captured = {}

    async def fake_show(*a, **kw):
        captured["shown"] = True

    async def ok(*a, **kw):
        return True

    forest._forest_ok = ok
    mine._mine_ok = ok
    logging_site._logging_ok = ok
    forest._show_battle = fake_show
    mine._show_battle = fake_show
    logging_site._show_battle = fake_show
    dungeon._show_mollusk_battle = fake_show

    await db.add_user(UID, "smoke365", "Smoke", "")
    potion = await db.add_item(name="Тест-зелье 365", description="тест", price=0, sell_price=0,
                               rarity=1, category="consumable", stock=-1, added_by=0,
                               ap_cost=0, damage=0, heal=HEAL)
    await db.set_equipment_slot(UID, "potion1", potion)
    await db.add_inventory_item(UID, potion, 2)

    async def qty():
        inv = await db.get_inventory_item(UID, potion)
        return int(inv["quantity"]) if inv else 0

    async def ap():
        return int((await db.get_user(UID))["ap"])

    async def reset_potions(n=2):
        conn = await db.get_db()
        await conn.execute("UPDATE inventory SET quantity = ? WHERE user_id = ? AND item_id = ?",
                           (n, UID, potion))
        await conn.commit()
        await db.set_equipment_slot(UID, "potion1", potion)

    cases = [
        ("лес", forest, "forest_battle_potion", "forest:battle:potion:potion1:777001",
         "forest:battle:potionok:potion1:777001", "FOREST_BATTLE", 777001,
         lambda: battle("777001", 50, 100, 30)),
        ("шахта", mine, "mine_battle_potion", "mine:battle:potion:potion1:777002",
         "mine:battle:potionok:potion1:777002", "MINE_BATTLE", 777002,
         lambda: battle("777002", 50, 100, 30, "bat")),
        ("логово", logging_site, "logging_battle_potion", "logsite:battle:potion:potion1:777003",
         "logsite:battle:potionok:potion1:777003", "LOGGING_BATTLE", 777003,
         lambda: battle("777003", 50, 100, 30)),
    ]

    try:
        for label, mod, fn_name, data, data_ok, dict_name, token, make in cases:
            print(f"{label}")
            fn = getattr(mod, fn_name)
            store = getattr(mod, dict_name)

            await reset_potions(2)
            store[UID] = make()
            ap_before = await ap()
            captured.clear()
            cb = FakeCallback(UID, data)
            await fn(cb)
            hp_now = store.get(UID, {}).get("player_hp", 0) + store.get(UID, {}).get("taken", 0)
            check("лечение: HP +30 (50 → 80, с учётом ответа врага)", hp_now == 80, str(hp_now))
            check("зелье списано: 2 → 1", await qty() == 1, str(await qty()))
            check("ОД не списаны", await ap() == ap_before)
            check("ход перерисован", captured.get("shown") is True)
            store.pop(UID, None)

            await reset_potions(2)
            store[UID] = make()
            store[UID]["player_hp"] = 100
            captured.clear()
            cb = FakeCallback(UID, data)
            await fn(cb)
            check("полное HP: зелье не списано без подтверждения", await qty() == 2, str(await qty()))
            warn = cb.message.sent[-1] if cb.message.sent else (None, None)
            check("полное HP: предупреждение с кнопкой «всё равно»",
                  warn[1] is not None and data_ok in callbacks_of(warn[1]),
                  str(callbacks_of(warn[1])))

            cb2 = FakeCallback(UID, data_ok)
            await fn(cb2)
            check("полное HP с подтверждением: зелье списано", await qty() == 1, str(await qty()))
            store.pop(UID, None)

        print("моллюск")
        dungeon.MOLLUSK_BATTLE[UID] = battle("777004", 50, 100, 30, "mollusk")
        st = FakeState(dungeon.DungeonFSM.in_reservoir.state)
        await reset_potions(2)
        captured.clear()
        ap_before = await ap()
        await dungeon.mollusk_potion(FakeCallback(UID, "mollusk:potion:potion1:777004"), st)
        mb = dungeon.MOLLUSK_BATTLE.get(UID, {})
        check("лечение: HP +30 (50 → 80, с учётом ответа врага)",
              mb.get("player_hp", 0) + mb.get("taken", 0) == 80, str(mb))
        check("зелье списано: 2 → 1", await qty() == 1)
        check("ОД не списаны", await ap() == ap_before)
        dungeon.MOLLUSK_BATTLE.pop(UID, None)

        dungeon.MOLLUSK_BATTLE[UID] = battle("777004", 100, 100, 30, "mollusk")
        await reset_potions(2)
        cb = FakeCallback(UID, "mollusk:potion:potion1:777004")
        await dungeon.mollusk_potion(cb, st)
        check("моллюск, полное HP: без подтверждения не списано", await qty() == 2)
        warn = cb.message.sent[-1] if cb.message.sent else (None, None)
        check("моллюск: предупреждение с кнопкой",
              warn[1] is not None and "mollusk:potionok:potion1:777004" in callbacks_of(warn[1]))
        await dungeon.mollusk_potion(FakeCallback(UID, "mollusk:potionok:potion1:777004"), st)
        check("моллюск, полное HP с подтверждением: списано", await qty() == 1)
        dungeon.MOLLUSK_BATTLE.pop(UID, None)
    finally:
        await db.close_db()

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
