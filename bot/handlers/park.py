"""Городской парк Аркхольма: озеро (статика), фонтан и аллея статуй.

Статуи добавляются/удаляются админом (право can_manage_locations — супер-админ,
с заделом на выдачу этого права другим ролям). У статуи можно задать картинки
по времени суток (рассвет/день/закат/ночь); недостающие заменяются дневной,
затем любой другой.
"""

import asyncio
import os

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile, InputMediaPhoto
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database.db import (
    get_park_statues, get_park_statue, add_park_statue, delete_park_statue,
    update_park_statue,
    can_enter_location, PARK_TOD_KEYS,
    get_user, add_ap, can_use_fountain, mark_fountain_used, log_activity,
    bump_achievement, get_achievement_bonus,
)
from keyboards.keyboards import cancel_keyboard
from utils.permissions import has_permission, log_action
from utils.helpers import resolve_image, time_of_day_key, edit_message_safe, is_main_menu_text
from bot.handlers.create_skip import create_step_keyboard

router = Router()

PARK_PHOTO = "city/park"
FOUNTAIN_PHOTO = "city/park/fountain"
FOUNTAIN_AP_BONUS = 15
FOUNTAIN_WAIT_SEC = 15
# Пользователи, которые сейчас отдыхают у фонтана (защита от двойного клика)
_FOUNTAIN_USING: set = set()

TOD_LABEL = {
    "dawn": "🌅 Рассвет",
    "day": "☀️ День",
    "sunset": "🌇 Закат",
    "night": "🌙 Ночь",
}


class AdminStatue(StatesGroup):
    name = State()
    description = State()
    image_dawn = State()
    image_day = State()
    image_sunset = State()
    image_night = State()


async def park_photo():
    """Заглавная картинка парка: та же, что у входа в парк (сезон и время суток локации).
    Фолбэк — статичный файл парка, затем общая картинка города."""
    from database.db import get_location_by_key, location_photo_for_tod
    from utils.helpers import season_key
    loc = await get_location_by_key("park")
    if loc:
        fid = location_photo_for_tod(loc, season_key(), time_of_day_key())
        if fid:
            return fid
    path = resolve_image(PARK_PHOTO)
    if not os.path.isfile(path):
        path = resolve_image("city/arkholm")
    return FSInputFile(path)


def statue_image(statue: dict) -> str | None:
    """Картинка статуи: сезонный слот (сезон и время суток), иначе общая по времени суток."""
    from database.db import park_statue_season_images
    from utils.helpers import season_key
    current = time_of_day_key()
    candidates = list(dict.fromkeys([current, "day"] + list(PARK_TOD_KEYS)))
    slots = park_statue_season_images(statue).get(season_key()) or {}
    for key in candidates:
        if slots.get(key):
            return slots[key]
    for key in candidates:
        val = statue.get(f"image_{key}")
        if val:
            return val
    return None


async def _show(message, media, caption, kb):
    """Фото-сообщение: либо переписываем существующее, либо отвечаем новым."""
    if message.photo:
        await message.edit_media(media=InputMediaPhoto(media=media, caption=caption), reply_markup=kb)
    else:
        await message.answer_photo(photo=media, caption=caption, reply_markup=kb)


def park_menu_markup():
    rows = [
        [InlineKeyboardButton(text="🗿 Аллея статуй", callback_data="park:statues")],
        [InlineKeyboardButton(text="💧 Фонтан", callback_data="park:fountain")],
        [InlineKeyboardButton(text="🌊 Озеро", callback_data="park:lake")],
        [InlineKeyboardButton(text="🔙 В город", callback_data="city:menu")],
    ]
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def park_enter(callback: CallbackQuery):
    """Точка входа из locations.py (маршрут location:enter:park)."""
    caption = (
        "🌳 ГОРОДСКОЙ ПАРК АРКХОЛЬМА\n\n"
        "Тенистые аллеи, пруд и тишина вместо шума цеха.\n"
        "Парк открыт для всех — и для пилотов, и для туристов."
    )
    await _show(callback.message, await park_photo(), caption, park_menu_markup())


@router.callback_query(F.data == "park:menu")
async def park_menu_cb(callback: CallbackQuery):
    await callback.answer()
    await park_enter(callback)


@router.callback_query(F.data == "park:lake")
async def park_lake(callback: CallbackQuery):
    from bot.handlers.fishing import fishing_lake_menu
    await fishing_lake_menu(callback)


# ============ ФОНТАН ============

async def _fountain_photo_file():
    from database.db import season_photo_now
    fid = await season_photo_now("fountain")
    if fid:
        return fid
    path = resolve_image(FOUNTAIN_PHOTO)
    if os.path.isfile(path):
        return FSInputFile(path)
    return await park_photo()


def fountain_markup(can_use: bool, full: bool = False):
    rows = []
    if can_use and not full:
        rows.append([InlineKeyboardButton(
            text=f"💧 Восстановить {FOUNTAIN_AP_BONUS} ОД",
            callback_data="park:fountain:drink")])
    rows.append([InlineKeyboardButton(text="🔙 В парк", callback_data="park:menu")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def _show_fountain(message, caption, kb):
    await _show(message, await _fountain_photo_file(), caption, kb)


@router.callback_query(F.data == "park:fountain")
async def park_fountain(callback: CallbackQuery):
    await callback.answer()
    uid = callback.from_user.id
    can = await can_use_fountain(uid)
    user = await get_user(uid) or {}
    caption = (
        "💧 ФОНТАН АРКХОЛЬМА\n\n"
        "Струи чистой воды радуют глаз, а прохладная свежесть бодрит.\n"
        "Раз в сутки у фонтана можно восстановить 15 ОД.\n"
    )
    full = bool(user) and user.get('ap', 0) >= user.get('ap_max', 0) and user.get('ap_max', 0) > 0
    if not can:
        caption += "\n⏳ Фонтан уже использован сегодня. Приходи завтра."
    elif full:
        caption += (
            f"\n⚡ ОД сейчас: {user.get('ap', 0)}/{user.get('ap_max', 0)}\n"
            "\n⚠️ У тебя полный запас ОД — отдых у фонтана ничего не даст. "
            "Не трать суточное использование впустую!"
        )
    else:
        caption += f"\n⚡ ОД сейчас: {user.get('ap', 0)}/{user.get('ap_max', 0)}"
    await _show_fountain(callback.message, caption, fountain_markup(can, full))


@router.callback_query(F.data == "park:fountain:drink")
async def park_fountain_drink(callback: CallbackQuery):
    uid = callback.from_user.id
    if uid in _FOUNTAIN_USING:
        await callback.answer("⏳ Ты уже отдыхаешь у фонтана!", show_alert=True)
        return
    if not await can_use_fountain(uid):
        await callback.answer("❌ Фонтан уже использован сегодня.", show_alert=True)
        return

    user = await get_user(uid) or {}
    if user.get('ap_max', 0) > 0 and user.get('ap', 0) >= user.get('ap_max', 0):
        await callback.answer("❌ У тебя полный запас ОД — отдых ничего не даст.",
                              show_alert=True)
        return

    await callback.answer("💧 Отдыхаешь у фонтана…")
    _FOUNTAIN_USING.add(uid)
    try:
        caption = (
            "💧 *Фонтан*\n\n"
            f"Отдыхаешь у фонтана… {FOUNTAIN_WAIT_SEC} сек"
        )
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="⏳ Отдых…", callback_data="noop")]])
        await callback.message.edit_caption(caption=caption, reply_markup=kb)

        await asyncio.sleep(FOUNTAIN_WAIT_SEC)

        await add_ap(uid, FOUNTAIN_AP_BONUS, reason="фонтан")
        await mark_fountain_used(uid)
        await log_activity(uid, "fountain_drink", f"+{FOUNTAIN_AP_BONUS} ОД")
        # Ачивка «Фонтан»: помимо суточного восстановления даёт +ОД за уровень.
        ap_bonus = await get_achievement_bonus(uid, "fountain", "ap_bonus")
        if ap_bonus > 0:
            await add_ap(uid, ap_bonus, reason="фонтан ачивка")
        await bump_achievement(uid, "fountain", 1)

        caption = (
            "💧 *Фонтан*\n\n"
            f"✅ Ты отдохнул у фонтана: +{FOUNTAIN_AP_BONUS} ОД.\n"
        )
        if ap_bonus > 0:
            caption += f"{'✨ и ' + str(ap_bonus) + ' ОД от мастерства!'}\n"
        caption += "Фонтан можно использовать раз в сутки."
        await callback.message.edit_caption(
            caption=caption, reply_markup=fountain_markup(False))
    finally:
        _FOUNTAIN_USING.discard(uid)


# ============ АЛЛЕЯ СТАТУЙ ============

def statue_browse_markup(total: int, idx: int, is_manager: bool = False):
    rows = []
    nav = []
    if total > 1 and idx > 0:
        nav.append(InlineKeyboardButton(text="◀️", callback_data=f"park:statue:{idx - 1}"))
    nav.append(InlineKeyboardButton(text=f"{idx + 1}/{total}", callback_data="noop"))
    if total > 1 and idx < total - 1:
        nav.append(InlineKeyboardButton(text="▶️", callback_data=f"park:statue:{idx + 1}"))
    if nav:
        rows.append(nav)
    if is_manager:
        rows.append([InlineKeyboardButton(text="🛠 Управление статуями", callback_data="park:admin")])
    rows.append([InlineKeyboardButton(text="🔙 В парк", callback_data="park:menu")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def _show_statue(message, statue: dict, idx: int, total: int, is_manager: bool = False):
    text = f"🗿 {statue['name']}\n"
    if statue.get('description'):
        text += f"\n{statue['description']}\n"
    image = statue_image(statue)
    kb = statue_browse_markup(total, idx, is_manager)
    if image:
        await _show(message, image, text, kb)
    else:
        await edit_message_safe(message, text, kb)


@router.callback_query(F.data == "park:statues")
async def park_statues(callback: CallbackQuery):
    await callback.answer()
    is_manager = await has_permission(callback.from_user.id, "can_manage_locations")
    statues = await get_park_statues()
    if not statues:
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔙 В парк", callback_data="park:menu")]
        ])
        caption = "🗿 АЛЛЕЯ СТАТУЙ\n\nПока пусто. Статуи появятся позже."
        await _show(callback.message, await park_photo(), caption, kb)
        return
    await _show_statue(callback.message, statues[0], 0, len(statues), is_manager)


@router.callback_query(F.data.startswith("park:statue:"))
async def park_statue_nav(callback: CallbackQuery):
    await callback.answer()
    try:
        idx = int(callback.data.split(":", 2)[2])
    except ValueError:
        return
    is_manager = await has_permission(callback.from_user.id, "can_manage_locations")
    statues = await get_park_statues()
    if not statues:
        return
    idx = max(0, min(idx, len(statues) - 1))
    await _show_statue(callback.message, statues[idx], idx, len(statues), is_manager)


# ============ УПРАВЛЕНИЕ СТАТУЯМИ (админ) ============

@router.callback_query(F.data == "park:admin")
async def park_admin(callback: CallbackQuery):
    await callback.answer()
    if not await has_permission(callback.from_user.id, "can_manage_locations"):
        await callback.message.answer("❌ Нет прав для управления статуями.")
        return
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="➕ Добавить статую", callback_data="park:admin:add")],
        [InlineKeyboardButton(text="✏️ Изменить статую", callback_data="park:admin:editlist")],
        [InlineKeyboardButton(text="🗑️ Удалить статую", callback_data="park:admin:list")],
        [InlineKeyboardButton(text="🔙 В парк", callback_data="park:menu")],
    ])
    await callback.message.answer("🛠 УПРАВЛЕНИЕ СТАТУЯМИ\n\nВыбери действие:", reply_markup=kb)


@router.callback_query(F.data == "park:admin:add")
async def statue_add_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    if not await has_permission(callback.from_user.id, "can_manage_locations"):
        return
    await state.set_state(AdminStatue.name)
    await callback.message.answer("🗿 Введи название статуи:", reply_markup=cancel_keyboard())


@router.message(AdminStatue.name, F.text, ~F.text.func(is_main_menu_text))
async def statue_name(message: Message, state: FSMContext):
    await state.update_data(name=message.text.strip())
    await state.set_state(AdminStatue.description)
    await message.answer("📝 Введи описание статуи:", reply_markup=cancel_keyboard())


@router.message(AdminStatue.description, ~F.text.func(is_main_menu_text))
async def statue_description(message: Message, state: FSMContext):
    await state.update_data(description=(message.text or "").strip())
    await state.set_state(AdminStatue.image_day)
    await _ask_statue_image(message, "day", required=True)


async def _ask_statue_image(message, key: str, required: bool = False):
    if required:
        text = f"🖼️ Пришли фото статуи для времени суток «{TOD_LABEL[key]}» (обязательно):"
        await message.answer(text, reply_markup=cancel_keyboard())
        return
    text = (f"🖼️ Пришли фото статуи для времени суток «{TOD_LABEL[key]}»\n"
            f"или нажми «Пропустить»:")
    await message.answer(text, reply_markup=create_step_keyboard())


async def _collect_statue_image(message, state, key: str, required: bool = False):
    if message.photo:
        file_id = message.photo[-1].file_id
    elif message.text and message.text.strip() in ("—", "-") and not required:
        file_id = None
    else:
        if required:
            await message.answer("❌ Пришли фото статуи (картинку):", reply_markup=cancel_keyboard())
        else:
            await message.answer("❌ Пришли фото или нажми «Пропустить»:", reply_markup=create_step_keyboard())
        return False
    await state.update_data(**{f"image_{key}": file_id})
    return True


@router.message(AdminStatue.image_day, ~F.text.func(is_main_menu_text))
async def statue_img_day(message: Message, state: FSMContext):
    if not await _collect_statue_image(message, state, "day", required=True):
        return
    await state.set_state(AdminStatue.image_dawn)
    await _ask_statue_image(message, "dawn")


@router.message(AdminStatue.image_dawn, ~F.text.func(is_main_menu_text))
async def statue_img_dawn(message: Message, state: FSMContext):
    if not await _collect_statue_image(message, state, "dawn"):
        return
    await state.set_state(AdminStatue.image_sunset)
    await _ask_statue_image(message, "sunset")


@router.message(AdminStatue.image_sunset, ~F.text.func(is_main_menu_text))
async def statue_img_sunset(message: Message, state: FSMContext):
    if not await _collect_statue_image(message, state, "sunset"):
        return
    await state.set_state(AdminStatue.image_night)
    await _ask_statue_image(message, "night")


@router.message(AdminStatue.image_night, ~F.text.func(is_main_menu_text))
async def statue_img_night(message: Message, state: FSMContext):
    if not await _collect_statue_image(message, state, "night"):
        return
    data = await state.get_data()
    await add_park_statue(
        name=data['name'],
        description=data['description'],
        images={k: data.get(f"image_{k}") for k in PARK_TOD_KEYS},
        created_by=message.from_user.id,
    )
    await log_action(message.from_user.id, 'add_statue', None, data['name'])
    await state.clear()
    await message.answer(f"✅ Статуя «{data['name']}» добавлена в парк.")


@router.callback_query(F.data == "park:admin:list")
async def statue_admin_list(callback: CallbackQuery):
    await callback.answer()
    if not await has_permission(callback.from_user.id, "can_manage_locations"):
        return
    statues = await get_park_statues()
    if not statues:
        await callback.message.answer("Пока нет ни одной статуи.")
        return
    rows = [[InlineKeyboardButton(text=f"🗑 {s['name']}", callback_data=f"park:admin:del:{s['id']}")] for s in statues]
    rows.append([InlineKeyboardButton(text="🔙 Назад", callback_data="park:admin")])
    await edit_message_safe(callback.message, "Выбери статую для удаления:", InlineKeyboardMarkup(inline_keyboard=rows))


@router.callback_query(F.data.startswith("park:admin:del:"))
async def statue_admin_del_confirm(callback: CallbackQuery):
    await callback.answer()
    if not await has_permission(callback.from_user.id, "can_manage_locations"):
        return
    try:
        statue_id = int(callback.data.split(":", 3)[3])
    except ValueError:
        return
    statue = await get_park_statue(statue_id)
    if not statue:
        await callback.message.answer("❌ Статуя не найдена.")
        return
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Да, удалить", callback_data=f"park:admin:delyes:{statue_id}")],
        [InlineKeyboardButton(text="❌ Отмена", callback_data="park:admin:list")],
    ])
    await edit_message_safe(callback.message, f"Удалить статую «{statue['name']}»?", kb)


@router.callback_query(F.data.startswith("park:admin:delyes:"))
async def statue_admin_delete(callback: CallbackQuery):
    await callback.answer()
    if not await has_permission(callback.from_user.id, "can_manage_locations"):
        return
    try:
        statue_id = int(callback.data.split(":", 3)[3])
    except ValueError:
        return
    statue = await get_park_statue(statue_id)
    if not statue:
        await callback.message.answer("❌ Статуя не найдена.")
        return
    await delete_park_statue(statue_id)
    await log_action(callback.from_user.id, 'delete_statue', None, statue['name'])
    await callback.message.answer(f"🗑️ Статуя «{statue['name']}» удалена из парка.")


# ============ ИЗМЕНЕНИЕ СТАТУИ (админ) ============

class AdminStatueEdit(StatesGroup):
    field = State()
    value = State()


async def _statue_edit_fields_menu(callback: CallbackQuery, statue: dict):
    """Inline-меню выбора поля статуи для редактирования."""
    def flabel(key, current):
        short = ""
        if key == "description":
            short = (current or "—")[:40]
        else:
            short = "есть" if current else "—"
        return f"{TOD_LABEL.get(key, key)}: «{short}»"

    rows = [
        [InlineKeyboardButton(
            text=f"📝 Описание: «{(statue.get('description') or '—')[:40]}»",
            callback_data=f"park:adminedit:f:{statue['id']}:description",
        )],
    ]
    for key in PARK_TOD_KEYS:
        rows.append([InlineKeyboardButton(
            text=flabel(key, statue.get(f"image_{key}")),
            callback_data=f"park:adminedit:f:{statue['id']}:{key}",
        )])
    from database.db import park_statue_season_images
    seasons_data = park_statue_season_images(statue)
    count = len([v for s in seasons_data.values() for v in (s or {}).values() if v])
    rows.append([InlineKeyboardButton(
        text=f"🍂 Сезонные картинки ({count}/16)",
        callback_data=f"park:adminedit:s:{statue['id']}",
    )])
    rows.append([InlineKeyboardButton(text="✅ Готово", callback_data="park:admin")])
    await callback.message.edit_text(
        f"✏️ Редактирование статуи «{statue['name']}»\nВыбери поле для изменения:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows)
    )


@router.callback_query(F.data == "park:admin:editlist")
async def statue_admin_edit_list(callback: CallbackQuery):
    await callback.answer()
    if not await has_permission(callback.from_user.id, "can_manage_locations"):
        return
    statues = await get_park_statues()
    if not statues:
        await callback.message.answer("Пока нет ни одной статуи.")
        return
    rows = [[InlineKeyboardButton(text=f"✏️ {s['name']}", callback_data=f"park:admin:edit:{s['id']}")] for s in statues]
    rows.append([InlineKeyboardButton(text="🔙 Назад", callback_data="park:admin")])
    await edit_message_safe(callback.message, "Выбери статую для редактирования:",
                            InlineKeyboardMarkup(inline_keyboard=rows))


@router.callback_query(F.data.startswith("park:admin:edit:"))
async def statue_admin_edit_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    if not await has_permission(callback.from_user.id, "can_manage_locations"):
        return
    try:
        statue_id = int(callback.data.split(":", 3)[3])
    except ValueError:
        return
    statue = await get_park_statue(statue_id)
    if not statue:
        await callback.message.answer("❌ Статуя не найдена.")
        return
    await state.update_data(statue_id=statue_id, field=None)
    await state.set_state(AdminStatueEdit.field)
    await _statue_edit_fields_menu(callback, statue)


SEASON_LABELS_PARK = {
    "winter": "❄ Зима",
    "spring": "🌱 Весна",
    "summer": "☀ Лето",
    "autumn": "🍂 Осень",
}


@router.callback_query(F.data.regexp(r"^park:adminedit:s:\d+(:(winter|spring|summer|autumn))?$"))
async def statue_admin_seasons(callback: CallbackQuery):
    """Сезонные картинки статуи: выбор сезона, затем времени суток."""
    await callback.answer()
    if not await has_permission(callback.from_user.id, "can_manage_locations"):
        return
    from database.db import park_statue_season_images
    parts = callback.data.split(":")
    statue_id = parts[3]
    statue = await get_park_statue(statue_id)
    if not statue:
        return
    data = park_statue_season_images(statue)
    rows = []
    if len(parts) == 4:
        for season, label in SEASON_LABELS_PARK.items():
            count = len([v for v in (data.get(season) or {}).values() if v])
            rows.append([InlineKeyboardButton(
                text=f"{count}/4 {label}", callback_data=f"park:adminedit:s:{statue_id}:{season}")])
        text = f"🍂 Сезонные картинки статуи «{statue['name']}». Выбери сезон:"
        back = f"park:admin:edit:{statue_id}"
    else:
        season = parts[4]
        slots = data.get(season) or {}
        for tod in PARK_TOD_KEYS:
            rows.append([InlineKeyboardButton(
                text=f"{'✅' if slots.get(tod) else '—'} {TOD_LABEL[tod]}",
                callback_data=f"park:adminedit:f:{statue_id}:s:{season}:{tod}")])
        text = f"🍂 «{statue['name']}» — {SEASON_LABELS_PARK[season]}. Выбери время суток:"
        back = f"park:adminedit:s:{statue_id}"
    rows.append([InlineKeyboardButton(text="🔙 Назад", callback_data=back)])
    await callback.message.edit_text(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))


@router.callback_query(F.data.startswith("park:adminedit:f:"))
async def statue_admin_edit_field(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    if not await has_permission(callback.from_user.id, "can_manage_locations"):
        return
    _, _, _, statue_id, field = callback.data.split(":", 4)
    await state.update_data(field=field)
    await state.set_state(AdminStatueEdit.value)
    statue = await get_park_statue(statue_id)
    if field == 'description':
        cur_desc = (statue.get('description') or '—') if statue else '—'
        await callback.message.edit_text(
            f"📝 Описание статуи «{statue['name'] if statue else statue_id}».\n"
            f"Сейчас: {cur_desc}\n\nВведи новое описание:",
            reply_markup=cancel_keyboard()
        )
    else:
        from database.db import park_statue_season_images
        if field.startswith("s:"):
            _, season, tod = field.split(":")
            cur_photo_file = park_statue_season_images(statue).get(season, {}).get(tod)
            tod_label = f"{SEASON_LABELS_PARK.get(season, season)} · {TOD_LABEL.get(tod, tod)}"
        else:
            image_key = f"image_{field}" if field in PARK_TOD_KEYS else 'image'
            cur_photo_file = (statue or {}).get(image_key)
            tod_label = TOD_LABEL.get(field, field)
        cur_photo = bool(cur_photo_file)
        cur_name = statue['name'] if statue else statue_id
        text = (f"🖼️ Фото статуи «{cur_name}» для «{tod_label}» "
                f"(сейчас: {'есть картинка' if cur_photo else 'нет'})\n"
                f"Пришли фото или отправь «—», чтобы оставить без изменений:")
        if cur_photo_file:
            try:
                await callback.message.answer_photo(
                    cur_photo_file, caption=text, reply_markup=cancel_keyboard())
                return
            except Exception:
                pass
        await callback.message.edit_text(text, reply_markup=cancel_keyboard())


@router.message(AdminStatueEdit.value, ~F.text.func(is_main_menu_text))
async def statue_admin_edit_value(message: Message, state: FSMContext):
    data = await state.get_data()
    statue_id = data.get('statue_id')
    field = data.get('field')
    if not statue_id or not field:
        await state.clear()
        return
    if field == 'description':
        await update_park_statue(statue_id, description=(message.text or "").strip())
    else:
        if not (message.photo or (message.text and message.text.strip() == "—")):
            await message.answer("❌ Пришли фото или «—» чтобы оставить как есть.", reply_markup=cancel_keyboard())
            return
        if message.text and message.text.strip() == "—":
            # «—» без изменений
            pass
        else:
            file_id = message.photo[-1].file_id
            if field.startswith("s:"):
                from database.db import update_park_statue_season
                _, season, tod = field.split(":")
                await update_park_statue_season(int(statue_id), season, tod, file_id)
            else:
                await update_park_statue(statue_id, **{field: file_id})

    statue = await get_park_statue(statue_id)
    await message.answer("✅ Сохранено.", reply_markup=InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✏️ Ещё изменений", callback_data=f"park:admin:edit:{statue_id}")],
        [InlineKeyboardButton(text="✅ Готово", callback_data="park:admin")],
    ]))
    await state.set_state(AdminStatueEdit.field)