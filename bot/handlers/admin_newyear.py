# -*- coding: utf-8 -*-
"""Админ-менеджер Новогоднего ивента «Ледяной куб» (ТЗ — PLAN.md, пакет «Новый год»).

Что здесь:
- переключатель «смотреть как пилот» для хранителя (can_manage_admins): по умолчанию
  хранитель видит праздничные картинки до старта ивента, переключатель выключает это;
- картинка общего вида города и картинки ларька репутации (день/вечер);
- картинки входа в Ледяной куб и лавки «Походный оплот РП»: праздничная, по сезону и
  времени суток, по времени суток без сезона (db.cube_photo_now).
Картинки локаций — в редакторе локаций (admin.py, «Заглавная картинка города»).
"""

import database.db as db
from aiogram import Router, F
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton

from keyboards.keyboards import cancel_keyboard
from utils.localization import t
from utils.permissions import has_permission

router = Router()

CITY_KEY = "city"
POINT_KEYS = (CITY_KEY,) + tuple(db.NEWYEAR_SHOP_KEYS)
CUBE_KEYS = tuple(db.CUBE_PHOTO_KINDS)
TOD_ORDER = ("dawn", "day", "sunset", "night")
TOD_LABEL = {"dawn": "🌅 Рассвет", "day": "☀️ День", "sunset": "🌇 Закат", "night": "🌙 Ночь"}
SEASONS = ("winter", "spring", "summer", "autumn")
SEASON_LABEL = {"winter": "❄️ Зима", "spring": "🌱 Весна", "summer": "☀️ Лето", "autumn": "🍂 Осень"}


class NewYearPhotosAdmin(StatesGroup):
    wait_photo = State()


async def _require_locations(cb_or_msg) -> bool:
    uid = cb_or_msg.from_user.id
    return await has_permission(uid, "can_manage_locations")


async def _require_admins(cb_or_msg) -> bool:
    uid = cb_or_msg.from_user.id
    return await has_permission(uid, "can_manage_admins")


def _mark(ok: bool) -> str:
    return "✅" if ok else "▫️"


def _btn(text: str, data: str) -> InlineKeyboardButton:
    return InlineKeyboardButton(text=text, callback_data=data)


def _cube_label(kind: str) -> str:
    return t(f"admin.ny.btn_{kind}")


def _point_label(key: str) -> str:
    if key == CITY_KEY:
        return t("admin.ny.btn_city")
    if key in CUBE_KEYS:
        return _cube_label(key)
    return db.NEWYEAR_SHOP_LABELS[key]


async def _has_point_photo(key: str) -> bool:
    if key == CITY_KEY:
        return bool(await db.get_city_newyear_photo())
    return bool(await db.get_newyear_shop_photo(key))


def _season_count(data: dict, season: str) -> int:
    slots = data.get(season) or {}
    return len([k for k in TOD_ORDER if slots.get(k)])


async def _cube_counts(kind: str) -> tuple:
    tod = await db.get_tod_photos(kind)
    seasons = await db.get_season_photos(kind)
    n_tod = len([k for k in TOD_ORDER if tod.get(k)])
    n_seasons = sum(_season_count(seasons, s) for s in SEASONS)
    holi = bool(await db.get_holiday_photo(kind))
    return n_tod, n_seasons, holi


async def _cube_filled(kind: str) -> bool:
    n_tod, n_seasons, holi = await _cube_counts(kind)
    return bool(n_tod or n_seasons or holi)


async def _slot_photo(kind: str, slot: str) -> str | None:
    if slot == "holiday":
        return await db.get_holiday_photo(kind)
    if slot.startswith("tod:"):
        return (await db.get_tod_photos(kind)).get(slot[4:])
    _, season, tod = slot.split(":")
    return ((await db.get_season_photos(kind)).get(season) or {}).get(tod)


async def _show(source, text: str, kb: InlineKeyboardMarkup) -> None:
    if getattr(source, "message", None) is not None and hasattr(source, "data"):
        try:
            await source.message.edit_text(text, reply_markup=kb, parse_mode="HTML")
            return
        except Exception:
            pass
        await source.message.answer(text, reply_markup=kb, parse_mode="HTML")
    else:
        await source.answer(text, reply_markup=kb, parse_mode="HTML")


async def _menu_screen(source) -> None:
    uid = source.from_user.id
    as_pilot = await db.get_newyear_as_pilot(uid)
    is_admin = await has_permission(uid, "can_manage_admins")
    active = t("admin.ny.yes") if db.newyear_event_active() else t("admin.ny.no")
    lines = [t("admin.ny.head", active=active), ""]
    rows = []
    if is_admin:
        mode = t("admin.ny.mode_pilot") if as_pilot else t("admin.ny.mode_keeper")
        lines.append(t("admin.ny.view", mode=mode))
        lines.append("")
        state = t("admin.ny.yes") if as_pilot else t("admin.ny.no")
        rows.append([_btn(t("admin.ny.btn_toggle", state=state), "newyear:toggle")])
    rows.append([_btn(f"{_mark(await _has_point_photo(CITY_KEY))} {_point_label(CITY_KEY)}",
                      f"newyear:set:{CITY_KEY}")])
    for key in db.NEWYEAR_SHOP_KEYS:
        rows.append([_btn(f"{_mark(await _has_point_photo(key))} {_point_label(key)}",
                          f"newyear:set:{key}")])
    for kind in CUBE_KEYS:
        rows.append([_btn(f"{_mark(await _cube_filled(kind))} {_cube_label(kind)}",
                          f"newyear:cube:{kind}")])
    lines.append(t("admin.ny.hint"))
    rows.append([_btn(t("admin.ny.btn_back_locs"), "admin:locations")])
    await _show(source, "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=rows))


async def _cube_screen(source, kind: str) -> None:
    n_tod, n_seasons, holi = await _cube_counts(kind)
    text = t("admin.ny.cube_head", label=_cube_label(kind), tod=n_tod, seasons=n_seasons,
             holi=t("admin.ny.has") if holi else t("admin.ny.none"))
    rows = [
        [_btn(t("admin.ny.btn_cube_tod", n=n_tod), f"newyear:cube:{kind}:tod")],
        [_btn(t("admin.ny.btn_cube_seasons", n=n_seasons), f"newyear:cube:{kind}:season")],
        [_btn(f"{_mark(holi)} {t('admin.ny.btn_cube_holi')}", f"newyear:ph:{kind}:holiday")],
        [_btn(t("admin.ny.btn_back"), "newyear:menu")],
    ]
    await _show(source, text, InlineKeyboardMarkup(inline_keyboard=rows))


async def _cube_tod_screen(source, kind: str) -> None:
    slots = await db.get_tod_photos(kind)
    rows = [[_btn(f"{_mark(bool(slots.get(k)))} {TOD_LABEL[k]}", f"newyear:ph:{kind}:tod:{k}")]
            for k in TOD_ORDER]
    rows.append([_btn(t("admin.ny.btn_back"), f"newyear:cube:{kind}")])
    await _show(source, t("admin.ny.tod_pick", label=_cube_label(kind)), InlineKeyboardMarkup(inline_keyboard=rows))


async def _cube_season_screen(source, kind: str) -> None:
    data = await db.get_season_photos(kind)
    rows = []
    for s in SEASONS:
        count = _season_count(data, s)
        text = f"{count}/4 {SEASON_LABEL[s]}" if count else f"— {SEASON_LABEL[s]}"
        rows.append([_btn(text, f"newyear:cube:{kind}:season:{s}")])
    rows.append([_btn(t("admin.ny.btn_back"), f"newyear:cube:{kind}")])
    await _show(source, t("admin.ny.season_pick", label=_cube_label(kind)), InlineKeyboardMarkup(inline_keyboard=rows))


async def _cube_season_tod_screen(source, kind: str, season: str) -> None:
    slots = (await db.get_season_photos(kind)).get(season) or {}
    rows = [[_btn(f"{_mark(bool(slots.get(k)))} {TOD_LABEL[k]}", f"newyear:ph:{kind}:season:{season}:{k}")]
            for k in TOD_ORDER]
    rows.append([_btn(t("admin.ny.btn_back"), f"newyear:cube:{kind}:season")])
    await _show(source, t("admin.ny.season_tod_pick", label=_cube_label(kind), season=SEASON_LABEL[season]),
                InlineKeyboardMarkup(inline_keyboard=rows))


@router.callback_query(F.data == "newyear:menu")
async def newyear_menu_cb(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    if not await _require_locations(cb):
        return
    await state.clear()
    await _menu_screen(cb)


@router.callback_query(F.data == "newyear:toggle")
async def newyear_toggle_cb(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    if not await _require_admins(cb):
        return
    uid = cb.from_user.id
    await db.set_newyear_as_pilot(uid, not await db.get_newyear_as_pilot(uid))
    await _menu_screen(cb)


@router.callback_query(F.data.startswith("newyear:set:"))
async def newyear_pick_cb(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    if not await _require_locations(cb):
        return
    key = cb.data.split(":")[2]
    if key not in POINT_KEYS:
        await cb.message.answer(t("admin.ny.bad_point"))
        return
    await state.update_data(newyear=key, slot=None, target=None)
    await state.set_state(NewYearPhotosAdmin.wait_photo)
    await cb.message.answer(
        t("admin.ny.point_prompt", label=_point_label(key),
          state=t("admin.ny.has") if await _has_point_photo(key) else t("admin.ny.none")),
        reply_markup=cancel_keyboard())


@router.callback_query(F.data.startswith("newyear:cube:"))
async def newyear_cube_cb(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    if not await _require_locations(cb):
        return
    parts = cb.data.split(":")
    kind = parts[2] if len(parts) > 2 else ""
    rest = parts[3:]
    if kind not in CUBE_KEYS:
        return
    await state.clear()
    if not rest:
        await _cube_screen(cb, kind)
    elif rest == ["tod"]:
        await _cube_tod_screen(cb, kind)
    elif rest == ["season"]:
        await _cube_season_screen(cb, kind)
    elif len(rest) == 2 and rest[0] == "season" and rest[1] in SEASONS:
        await _cube_season_tod_screen(cb, kind, rest[1])


@router.callback_query(F.data.startswith("newyear:ph:"))
async def newyear_slot_cb(cb: CallbackQuery, state: FSMContext):
    await cb.answer()
    if not await _require_locations(cb):
        return
    parts = cb.data.split(":")
    kind = parts[2] if len(parts) > 2 else ""
    rest = parts[3:]
    if kind not in CUBE_KEYS:
        return
    label = _cube_label(kind)
    if rest == ["holiday"]:
        slot = "holiday"
        target = f"{label} · {t('admin.ny.holiday_word')}"
    elif len(rest) == 2 and rest[0] == "tod" and rest[1] in TOD_ORDER:
        slot = f"tod:{rest[1]}"
        target = f"{label} · {TOD_LABEL[rest[1]]}"
    elif len(rest) == 3 and rest[0] == "season" and rest[1] in SEASONS and rest[2] in TOD_ORDER:
        slot = f"season:{rest[1]}:{rest[2]}"
        target = f"{label} · {SEASON_LABEL[rest[1]]} · {TOD_LABEL[rest[2]]}"
    else:
        return
    await state.update_data(newyear=kind, slot=slot, target=target)
    await state.set_state(NewYearPhotosAdmin.wait_photo)
    current = await _slot_photo(kind, slot)
    await cb.message.answer(
        t("admin.ny.slot_prompt", target=target, state=t("admin.ny.has") if current else t("admin.ny.none")),
        reply_markup=cancel_keyboard())


def _incoming_file(message: Message) -> tuple:
    file_id = message.photo[-1].file_id if message.photo else None
    text_in = (message.text or "").strip()
    return file_id, text_in in ("-", "—")


@router.message(NewYearPhotosAdmin.wait_photo)
async def newyear_photo_save(message: Message, state: FSMContext):
    if not await _require_locations(message):
        await state.clear()
        return
    data = await state.get_data()
    key = data.get("newyear")
    if key in CUBE_KEYS:
        await _save_cube_slot(message, state, key, data.get("slot"), data.get("target"))
        return
    if key not in POINT_KEYS:
        await state.clear()
        await message.answer(t("admin.ny.unknown_point"))
        return
    file_id, clear = _incoming_file(message)
    if file_id is None and not clear:
        await state.clear()
        await message.answer(t("admin.ny.need_photo"))
        return
    if key == CITY_KEY:
        await db.set_city_newyear_photo(file_id)
    else:
        await db.set_newyear_shop_photo(key, file_id)
    await state.clear()
    await message.answer(t("admin.ny.saved" if file_id else "admin.ny.removed", label=_point_label(key)))
    await _menu_screen(message)


async def _save_cube_slot(message: Message, state: FSMContext, kind: str, slot, target) -> None:
    file_id, clear = _incoming_file(message)
    if file_id is None and not clear:
        await state.clear()
        await message.answer(t("admin.ny.need_photo"))
        return
    if slot == "holiday":
        await db.set_holiday_photo(kind, file_id)
    elif slot and slot.startswith("tod:"):
        await db.update_tod_photo(slot[4:], file_id, kind)
    elif slot and slot.startswith("season:"):
        _, season, tod = slot.split(":")
        await db.update_season_photo(season, tod, file_id, kind)
    else:
        await state.clear()
        await message.answer(t("admin.ny.unknown_point"))
        return
    await state.clear()
    await message.answer(t("admin.ny.slot_saved" if file_id else "admin.ny.slot_removed",
                           target=target or _cube_label(kind)))
    await _cube_screen(message, kind)
