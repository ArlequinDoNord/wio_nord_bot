"""Smoke 373: редактор праздника и картинок локаций (входа куба, лавки, заглавной картинки города).

Проверяет:
1. Кнопка newyear:menu открывает экран праздника (раньше падала NameError в _menu_screen);
   без права can_manage_locations экран не открывается.
2. Поля картинок входа в Ледяной куб и лавки (cube_entry / cube_shop): время суток без сезона,
   сезон × время суток, праздничная — сохраняются, читаются, очищаются; выбор картинки идёт
   по приоритету праздник → сезон → время суток.
3. Заглавная картинка города: слой «без сезона по времени суток» читается и участвует в
   _city_media; вкладка «Заглавная картинка города» в редакторе локаций открывает все слои.
4. Админские экраны праздника: вход в куб/лавку, выбор слота, сохранение и очистка через FSM.

Запуск: .venv\\Scripts\\python.exe smoke_373.py
"""
import asyncio
import os
import sys
from datetime import datetime

_TEST_DB = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_test_smoke373.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

KEEPER = 777373001   # super_admin: право can_manage_locations и can_manage_admins
PILOT = 777373002    # без ролей


class _Photo:
    def __init__(self, file_id):
        self.file_id = file_id


class _Msg:
    def __init__(self, uid, photo=None, text=None):
        self.from_user = type("U", (), {"id": uid})()
        self.photo = [_Photo(photo)] if photo else None
        self.text = text
        self.sent = []
        self.edited = None

    async def answer(self, text="", reply_markup=None, **kw):
        self.sent.append(("answer", text, reply_markup))

    async def answer_photo(self, photo=None, caption=None, reply_markup=None, **kw):
        self.sent.append(("photo", caption, reply_markup))

    async def edit_text(self, text, reply_markup=None, **kw):
        self.edited = (text, reply_markup)

    async def edit_media(self, media=None, reply_markup=None, **kw):
        self.edited = (getattr(media, "caption", None), reply_markup)


class _Cb:
    def __init__(self, uid, data):
        self.from_user = type("U", (), {"id": uid})()
        self.data = data
        self.message = _Msg(uid)

    async def answer(self, *a, **kw):
        return None


class _State:
    def __init__(self):
        self.data = {}
        self.state = None

    async def get_data(self):
        return dict(self.data)

    async def update_data(self, **kw):
        self.data.update(kw)

    async def set_state(self, s):
        self.state = s

    async def clear(self):
        self.data = {}
        self.state = None


def _buttons(markup):
    return [b.callback_data for row in markup.inline_keyboard for b in row]


async def run():
    import database.db as db
    from utils.helpers import MOSCOW_TZ
    from bot.handlers import admin, admin_newyear, cube, start
    from aiogram.types import FSInputFile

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

    # Детерминизм: окно ивента и фейерверк не зависят от текущей даты.
    real_active = db.newyear_event_active
    real_city_season = db.city_season_photo_now
    real_fire_visible = db.fire_event_visible
    real_fireworks = db.fireworks_active
    event_flag = {"on": False}
    db.newyear_event_active = lambda: event_flag["on"]
    db.fireworks_active = lambda: False
    db.fire_event_visible = lambda: False

    async def _no_city_season(now=None):
        return None
    db.city_season_photo_now = _no_city_season

    summer_day = datetime(2027, 7, 10, 12, 0, tzinfo=MOSCOW_TZ)
    winter_day = datetime(2027, 1, 10, 12, 0, tzinfo=MOSCOW_TZ)
    winter_night = datetime(2027, 1, 10, 23, 0, tzinfo=MOSCOW_TZ)
    summer_night = datetime(2027, 7, 10, 23, 0, tzinfo=MOSCOW_TZ)

    try:
        conn = await db.get_db()
        await conn.execute("INSERT OR IGNORE INTO user_roles (telegram_id, role) VALUES (?, ?)",
                           (KEEPER, "super_admin"))
        await conn.commit()

        print("1. Кнопка newyear:menu")
        cb = _Cb(KEEPER, "newyear:menu")
        state = _State()
        await admin_newyear.newyear_menu_cb(cb, state)
        check("экран праздника отредактирован", cb.message.edited is not None)
        text, kb = cb.message.edited or ("", None)
        btns = _buttons(kb) if kb else []
        check("заголовок «Новогодний ивент»", "Новогодний ивент" in text, text[:80])
        check("кнопка города", "newyear:set:city" in btns, str(btns))
        check("кнопки лавки репутации", {"newyear:set:shop_day", "newyear:set:shop_evening"} <= set(btns))
        check("кнопка входа в куб", "newyear:cube:cube_entry" in btns)
        check("кнопка лавки куба", "newyear:cube:cube_shop" in btns)
        check("возврат в редактор локаций", "admin:locations" in btns)

        pilot_cb = _Cb(PILOT, "newyear:menu")
        await admin_newyear.newyear_menu_cb(pilot_cb, _State())
        check("без права локаций экран не открывается", pilot_cb.message.edited is None)

        root = _Cb(KEEPER, "admin:locations")
        await admin.admin_locations(root)
        root_btns = _buttons(root.message.edited[1]) if root.message.edited else []
        check("корень локаций: вкладка «Заглавная картинка города»", "loc:city_main" in root_btns)
        check("корень локаций: кнопка праздника", "newyear:menu" in root_btns)
        check("старые кнопки города убраны из корня",
              not ({"loc:city_fire", "loc:fireworks", "loc:city_seasons"} & set(root_btns)))

        print("2. Поля картинок куба (вход и лавка)")
        await db.update_tod_photo("day", "ENTRY_DAY", "cube_entry")
        check("время суток без сезона сохранено",
              (await db.get_tod_photos("cube_entry")) == {"day": "ENTRY_DAY"})
        await db.update_season_photo("winter", "night", "ENTRY_WIN_NIGHT", "cube_entry")
        check("сезон x время суток сохранено",
              (await db.get_season_photos("cube_entry")).get("winter", {}).get("night") == "ENTRY_WIN_NIGHT")
        await db.set_holiday_photo("cube_entry", "ENTRY_HOLI")
        check("праздничная читается", await db.get_holiday_photo("cube_entry") == "ENTRY_HOLI")
        await db.update_tod_photo("day", "SHOP_DAY", "cube_shop")
        check("лавка хранится отдельно от входа",
              (await db.get_tod_photos("cube_shop")) == {"day": "SHOP_DAY"}
              and (await db.get_tod_photos("cube_entry")) == {"day": "ENTRY_DAY"})
        check("праздничной лавки ещё нет", await db.get_holiday_photo("cube_shop") is None)

        event_flag["on"] = False
        check("вне ивента без предпросмотра праздничная не нужна — сезон по времени",
              await db.cube_photo_now("cube_entry", False, winter_day) == "ENTRY_WIN_NIGHT")
        check("лето днём — время суток без сезона",
              await db.cube_photo_now("cube_entry", False, summer_day) == "ENTRY_DAY")
        check("лето ночью — тот же слот времени суток (фолбэк)",
              await db.cube_photo_now("cube_entry", False, summer_night) == "ENTRY_DAY")
        check("без предпросмотра праздничная не показывается",
              await db.cube_photo_now("cube_entry", False, summer_day) != "ENTRY_HOLI")
        check("предпросмотр хранителя включает праздничную",
              await db.cube_photo_now("cube_entry", True, summer_day) == "ENTRY_HOLI")
        event_flag["on"] = True
        check("ивент идёт — праздничная важнее сезона",
              await db.cube_photo_now("cube_entry", False, winter_day) == "ENTRY_HOLI")
        event_flag["on"] = False
        check("лавка — свой слот времени суток", await db.cube_photo_now("cube_shop", False, summer_day) == "SHOP_DAY")

        await db.update_tod_photo("day", None, "cube_entry")
        await db.update_season_photo("winter", "night", None, "cube_entry")
        await db.set_holiday_photo("cube_entry", None)
        check("очистка входа", await db.cube_photo_now("cube_entry", True, summer_day) is None)
        check("очистка не задела лавку", await db.cube_photo_now("cube_shop", False, summer_day) == "SHOP_DAY")
        try:
            await db.set_holiday_photo("city", "X")
            check("праздничная только для куба", False, "не бросила ValueError")
        except ValueError:
            check("праздничная только для куба", True)

        print("3. Заглавная картинка города")
        await db.update_tod_photo("dawn", "CITY_DAWN", "city")
        check("город: слой без сезона сохранён",
              (await db.get_tod_photos("city")) == {"dawn": "CITY_DAWN"})
        check("город: ночью — фолбэк на утро (без сезона)",
              await db.tod_photo_now("city", winter_night) == "CITY_DAWN")
        await db.update_city_season_photo("summer", "day", "CITY_SUM_DAY")
        check("город: сезонный слот приоритетнее сезонно-нейтрального",
              await db.season_photo_now("city", summer_day) == "CITY_SUM_DAY")
        await db.set_city_fire_photo("CITY_FIRE")
        check("праздник Круговорота сохраняется", await db.get_city_fire_photo() == "CITY_FIRE")
        await db.set_city_newyear_photo("CITY_NY")
        check("новогодняя картинка города читается", await db.get_city_newyear_photo() == "CITY_NY")
        await db.set_city_fireworks("CITY_FW", kind="photo")
        check("фейерверк читается", await db.get_city_fireworks() == ("photo", "CITY_FW"))

        await db.set_city_newyear_photo(None)
        await db.set_city_fire_photo(None)
        await db.set_city_fireworks(None)
        await db.update_city_season_photo("summer", "day", None)
        await db.update_tod_photo("dawn", None, "city")
        check("очистка слоёв города", await db.tod_photo_now("city", summer_day) is None)

        await db.update_tod_photo("day", "CITY_DAY", "city")
        media = await start._city_media(PILOT)
        check("_city_media берёт слой без сезона", media == ("photo", "CITY_DAY"), str(media))
        await db.update_tod_photo("day", None, "city")
        media = await start._city_media(PILOT)
        check("без картинок — обычный файл города", isinstance(media[1], FSInputFile), str(media))

        print("4. Вкладка «Заглавная картинка города» в редакторе локаций")
        tab = _Cb(KEEPER, "loc:city_main")
        await admin.loc_city_main(tab, _State())
        tab_btns = _buttons(tab.message.edited[1]) if tab.message.edited else []
        check("вкладка открыта", tab.message.edited is not None)
        check("слои в одной вкладке",
              {"loc:fireworks", "newyear:set:city", "loc:city_fire", "loc:city_seasons", "loc:city_tod"} <= set(tab_btns),
              str(tab_btns))

        tod_cb = _Cb(KEEPER, "loc:city_tod")
        await admin.loc_city_tod(tod_cb, _State())
        tod_btns = _buttons(tod_cb.message.edited[1]) if tod_cb.message.edited else []
        check("экран времени суток: четыре слота",
              {f"loc:city_tod_slot:{k}" for k in ("dawn", "day", "sunset", "night")} <= set(tod_btns))

        slot_state = _State()
        slot_cb = _Cb(KEEPER, "loc:city_tod_slot:sunset")
        await admin.loc_city_tod_slot(slot_cb, slot_state)
        check("слот ждёт фото", slot_state.data.get("city_tod") == "sunset")
        photo_msg = _Msg(KEEPER, photo="CITY_SUNSET")
        await admin.loc_city_tod_save(photo_msg, slot_state)
        check("фото слота сохранено", (await db.get_tod_photos("city")).get("sunset") == "CITY_SUNSET")
        clear_msg = _Msg(KEEPER, text="-")
        clear_state = _State()
        clear_state.data = {"city_tod": "sunset"}
        await admin.loc_city_tod_save(clear_msg, clear_state)
        check("«-» очищает слот", "sunset" not in await db.get_tod_photos("city"))

        print("5. Админские экраны праздника: куб и лавка (FSM)")
        ny_state = _State()
        entry_cb = _Cb(KEEPER, "newyear:cube:cube_entry")
        await admin_newyear.newyear_cube_cb(entry_cb, ny_state)
        entry_btns = _buttons(entry_cb.message.edited[1]) if entry_cb.message.edited else []
        check("экран входа в куб открыт", entry_cb.message.edited is not None)
        check("кнопки входа: время суток, сезоны, праздничная",
              {"newyear:cube:cube_entry:tod", "newyear:cube:cube_entry:season",
               "newyear:ph:cube_entry:holiday"} <= set(entry_btns), str(entry_btns))

        tod_list = _Cb(KEEPER, "newyear:cube:cube_shop:tod")
        await admin_newyear.newyear_cube_cb(tod_list, ny_state)
        check("лавка: слоты времени суток",
              {f"newyear:ph:cube_shop:tod:{k}" for k in ("dawn", "day", "sunset", "night")}
              <= set(_buttons(tod_list.message.edited[1])))

        season_list = _Cb(KEEPER, "newyear:cube:cube_shop:season:winter")
        await admin_newyear.newyear_cube_cb(season_list, ny_state)
        check("лавка: зима x время суток",
              "newyear:ph:cube_shop:season:winter:night" in _buttons(season_list.message.edited[1]))

        slot_pick = _Cb(KEEPER, "newyear:ph:cube_shop:season:winter:night")
        await admin_newyear.newyear_slot_cb(slot_pick, ny_state)
        check("слот лавки ждёт фото", ny_state.data.get("slot") == "season:winter:night"
              and ny_state.data.get("newyear") == "cube_shop")
        await admin_newyear.newyear_photo_save(_Msg(KEEPER, photo="SHOP_WIN_NIGHT"), ny_state)
        check("фото сезонного слота лавки сохранено",
              (await db.get_season_photos("cube_shop")).get("winter", {}).get("night") == "SHOP_WIN_NIGHT")

        hol_pick = _Cb(KEEPER, "newyear:ph:cube_entry:holiday")
        await admin_newyear.newyear_slot_cb(hol_pick, ny_state)
        await admin_newyear.newyear_photo_save(_Msg(KEEPER, photo="ADM_HOLI"), ny_state)
        check("праздничная входа сохранена через админку", await db.get_holiday_photo("cube_entry") == "ADM_HOLI")
        hol_pick = _Cb(KEEPER, "newyear:ph:cube_entry:holiday")
        await admin_newyear.newyear_slot_cb(hol_pick, ny_state)
        await admin_newyear.newyear_photo_save(_Msg(KEEPER, text="-"), ny_state)
        check("«-» убирает праздничную входа", await db.get_holiday_photo("cube_entry") is None)

        bad_state = _State()
        bad_pick = _Cb(KEEPER, "newyear:ph:cube_entry:tod:noon")
        await admin_newyear.newyear_slot_cb(bad_pick, bad_state)
        check("неизвестное время суток — состояние не ставим", bad_state.state is None and not bad_state.data)

        denied = _Cb(PILOT, "newyear:cube:cube_entry")
        await admin_newyear.newyear_cube_cb(denied, _State())
        check("куб без права локаций — экран не открыт", denied.message.edited is None)

        city_state = _State()
        city_pick = _Cb(KEEPER, "newyear:set:city")
        await admin_newyear.newyear_pick_cb(city_pick, city_state)
        check("старый путь города: ждёт фото", city_state.data.get("newyear") == "city")
        await admin_newyear.newyear_photo_save(_Msg(KEEPER, photo="CITY_NY2"), city_state)
        check("старый путь города: сохраняет", await db.get_city_newyear_photo() == "CITY_NY2")

        bad_point = _Cb(KEEPER, "newyear:set:cube_entry")
        await admin_newyear.newyear_pick_cb(bad_point, _State())
        check("вход куба не идёт через старый путь точек",
              bad_point.message.sent and bad_point.message.sent[-1][0] == "answer")

        toggle = _Cb(KEEPER, "newyear:toggle")
        await admin_newyear.newyear_toggle_cb(toggle, _State())
        check("переключатель «как пилот» включается", await db.get_newyear_as_pilot(KEEPER) is True)
        await admin_newyear.newyear_toggle_cb(_Cb(KEEPER, "newyear:toggle"), _State())
        check("переключатель выключается", await db.get_newyear_as_pilot(KEEPER) is False)

        print("6. Экран входа в куб с картинкой")
        await db.update_tod_photo("day", "ENTRY_DAY", "cube_entry")
        with_photo = _Cb(PILOT, "cube:enter")
        await cube._paint_scene(with_photo, "cube_entry", "Вход в куб", None)
        check("картинка входа уходит фото-сообщением",
              with_photo.message.sent and with_photo.message.sent[-1][0] == "photo"
              and with_photo.message.sent[-1][1] == "Вход в куб")
        long_text = "Я" * 1100
        long_cb = _Cb(PILOT, "cube:enter")
        await cube._paint_scene(long_cb, "cube_entry", long_text, None)
        check("длинный текст (больше подписи) — текстом, без фото",
              long_cb.message.edited is not None and not any(s[0] == "photo" for s in long_cb.message.sent))
        await db.update_tod_photo("day", None, "cube_entry")
        no_photo = _Cb(PILOT, "cube:enter")
        await cube._paint_scene(no_photo, "cube_entry", "Вход в куб", None)
        check("без картинки — обычный текст",
              no_photo.message.edited is not None and not any(s[0] == "photo" for s in no_photo.message.sent))
    finally:
        db.newyear_event_active = real_active
        db.city_season_photo_now = real_city_season
        db.fire_event_visible = real_fire_visible
        db.fireworks_active = real_fireworks
        await db.close_db()

    print(f"\nИтого: {passed} passed, {failed} failed")
    return failed


if __name__ == "__main__":
    sys.exit(1 if asyncio.run(run()) else 0)
