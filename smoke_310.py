"""Smoke v0.47.5: скелет случайных встреч при входе в город (utils/encounters.py).

Проверяется: окно времени (sunset/night), выключенный флаг (ни ролла, ни записи),
пустой реестр (no-op), дневной лимит и кулдаун на фейковом реестре (monkeypatch,
восстановление в finally), загородные зоны вне города, наличие хука в locations.py.

Запуск: .venv\\Scripts\\python.exe smoke_310.py
"""
import asyncio
import os
import sys
from datetime import datetime

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke310.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(__file__))


class _Msg:
    def __init__(self):
        self.sent = []

    async def answer(self, text, reply_markup=None):
        self.sent.append(text)


class _User:
    def __init__(self, uid):
        self.id = uid


class _Cb:
    def __init__(self, uid):
        self.from_user = _User(uid)
        self.message = _Msg()


FAKE_REGISTRY = [{"key": "smoke_enc", "tier": "petty", "weight": 1, "group": None}]


async def run():
    import config
    from database.db import init_db, close_db, add_user, get_db
    from utils import encounters as enc
    from utils.helpers import MOSCOW_TZ

    passed = 0
    failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    saved = {
        "ENCOUNTERS_ENABLED": enc.ENCOUNTERS_ENABLED,
        "ENCOUNTER_REGISTRY": enc.ENCOUNTER_REGISTRY,
        "ENCOUNTER_COOLDOWN_MIN": enc.ENCOUNTER_COOLDOWN_MIN,
        "ENCOUNTER_DAILY_CAP": enc.ENCOUNTER_DAILY_CAP,
        "encounter_chance": enc.encounter_chance,
        "encounter_time_ok": enc.encounter_time_ok,
    }

    def setp(name, value):
        setattr(enc, name, value)

    async def enc_rows(uid):
        db = await get_db()
        cur = await db.execute("SELECT COUNT(*) AS c FROM encounters_log WHERE user_id = ?", (uid,))
        return (await cur.fetchone())["c"]

    await init_db()
    uid1, uid2, uid3 = 999310, 999311, 999312
    await add_user(uid1, "tester1", "Тест1", "")
    await add_user(uid2, "tester2", "Тест2", "")
    await add_user(uid3, "tester3", "Тест3", "")

    try:
        # ── 0. дефолты: флаг выключен, реестр пуст ──
        check("ENCOUNTERS_ENABLED по умолчанию False", config.ENCOUNTERS_ENABLED is False)
        check("реестр пуст", saved["ENCOUNTER_REGISTRY"] == [])
        check("шанс 10%, лимит 3, кулдаун 30 мин",
              config.ENCOUNTER_CHANCE == 0.10 and config.ENCOUNTER_DAILY_CAP == 3
              and config.ENCOUNTER_COOLDOWN_MIN == 30)

        # ── 1. окно времени: только sunset и night ──
        check("закат 19:05 → да",
              enc.encounter_time_ok(datetime(2026, 12, 16, 19, 5, tzinfo=MOSCOW_TZ)))
        check("ночь 23:30 → да",
              enc.encounter_time_ok(datetime(2026, 12, 16, 23, 30, tzinfo=MOSCOW_TZ)))
        check("ночь 03:00 → да",
              enc.encounter_time_ok(datetime(2026, 12, 16, 3, 0, tzinfo=MOSCOW_TZ)))
        check("день 12:00 → нет",
              not enc.encounter_time_ok(datetime(2026, 12, 16, 12, 0, tzinfo=MOSCOW_TZ)))
        check("рассвет 08:05 → нет",
              not enc.encounter_time_ok(datetime(2026, 12, 16, 8, 5, tzinfo=MOSCOW_TZ)))

        # ── 2. флаг выключен: ни ролла, ни записи, даже с шансом 1.0 и открытым временем ──
        setp("encounter_chance", lambda *a, **k: 1.0)
        setp("encounter_time_ok", lambda *a, **k: True)
        setp("ENCOUNTER_REGISTRY", FAKE_REGISTRY)
        setp("ENCOUNTERS_ENABLED", False)
        cb = _Cb(uid1)
        res = await enc.maybe_start_encounter(cb, "park")
        check("флаг off → False", res is False)
        check("флаг off → ничего не записано", await enc_rows(uid1) == 0)
        check("флаг off → ничего не показано", cb.message.sent == [])

        # ── 3. флаг включён, шанс 1.0, реестр пуст: успешный ролл — no-op ──
        setp("ENCOUNTERS_ENABLED", True)
        setp("ENCOUNTER_REGISTRY", [])
        cb = _Cb(uid1)
        res = await enc.maybe_start_encounter(cb, "park")
        check("пустой реестр → False", res is False)
        check("пустой реестр → ничего не записано", await enc_rows(uid1) == 0)
        check("пустой реестр → ничего не показано", cb.message.sent == [])

        # ── 4a. кулдаун: первая встреча показана, вторая блокируется ──
        setp("ENCOUNTER_REGISTRY", FAKE_REGISTRY)
        setp("ENCOUNTER_COOLDOWN_MIN", 30)
        setp("ENCOUNTER_DAILY_CAP", 3)
        cb = _Cb(uid2)
        r1 = await enc.maybe_start_encounter(cb, "park")
        check("первый вход → встреча показана", r1 is True)
        check("экран встречи отправлен один раз", len(cb.message.sent) == 1)
        check("встреча залогирована", await enc_rows(uid2) == 1)
        r2 = await enc.maybe_start_encounter(_Cb(uid2), "bank")
        check("кулдаун блокирует второй вход", r2 is False)
        check("после кулдауна записей по-прежнему 1", await enc_rows(uid2) == 1)

        # ── 4b. дневной лимит: кулдаун 0, лимит 3 → 4 попытки дают 3 встречи ──
        setp("ENCOUNTER_COOLDOWN_MIN", 0)
        results = []
        for loc in ("park", "bank", "library", "townhall"):
            results.append(await enc.maybe_start_encounter(_Cb(uid3), loc))
        check("лимит: 3 встречи из 4 попыток", results == [True, True, True, False])
        check("лимит: в БД ровно 3 записи", await enc_rows(uid3) == 3)
        check("лимит: count_encounters_today == 3",
              await _count_today(uid3) == 3)

        # ── 5. загородные зоны вне города: встреч нет даже при открытых условиях ──
        setp("ENCOUNTER_COOLDOWN_MIN", 0)
        for loc in ("forest", "mine"):
            cb = _Cb(uid1)
            res = await enc.maybe_start_encounter(cb, loc)
            check(f"{loc} (загород) → False", res is False and cb.message.sent == [])
        check("загород: записей не добавлено", await enc_rows(uid1) == 0)

        # ── 6. хук стоит на карточке превью (до кнопки «Войти»), «Продолжить» не роллит повторно ──
        root = os.path.dirname(__file__)
        with open(os.path.join(root, "bot", "handlers", "locations.py"), encoding="utf-8") as f:
            src = f.read()
        preview = src.split("async def location_preview", 1)[1].split("async def location_enter", 1)[0]
        check("locations.py: хук maybe_start_encounter(callback, key) в location_preview",
              "maybe_start_encounter(callback, key)" in preview)
        check("locations.py: encounter_checked в location_preview",
              "if not encounter_checked and not await location_denial_reason" in preview)
        check("locations.py: в location_enter хука нет",
              "maybe_start_encounter" not in src.split("async def location_enter", 1)[1].split("async def open_location", 1)[0])
        check("locations.py: хендлер encounter:continue:",
              'F.data.startswith("encounter:continue:")' in src)
    finally:
        for name, value in saved.items():
            setattr(enc, name, value)
        await close_db()

    print(f"\nSmoke 310: {passed} passed, {failed} failed")
    sys.exit(1 if failed else 0)


async def _count_today(uid):
    from database.db import count_encounters_today
    return await count_encounters_today(uid)


if __name__ == "__main__":
    try:
        asyncio.run(run())
    except SystemExit:
        raise
    except Exception as e:
        from database.db import close_db
        asyncio.run(close_db())
        print(f"SMOKE ERROR: {e!r}")
        sys.exit(1)
