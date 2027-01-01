import os

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import CommandStart, Command
from aiogram.fsm.context import FSMContext
from database.db import (add_user, get_user, ensure_base_status, user_is_tourist,
                         get_all_locations, get_active_run, finalize_run_for,
                         get_latest_rep_speech, fire_event_visible)
from keyboards.keyboards import main_menu_keyboard, main_menu_kb, city_keyboard
from bot.handlers.cube import cube_visible_for
from bot.handlers.newyear import gift_visible_for
from bot.handlers.lottery import lottery_visible_for
from utils.localization import t, btn_labels, nm_word
from utils.permissions import is_admin
from utils.helpers import resolve_image
from config import VERSION, VERSION_NOTES

import database.db as db

router = Router()

WELCOME_PHOTO = "assets/img/ui/boot.jpg"
BOT_START_URL = "https://t.me/Nord_Wio_bot?start=nord"


def _version_teaser(text: str, limit: int = 120) -> str:
    """Короткая идея релиза для приветствия: первая фраза, не длиннее limit символов.

    Зачем: в приветствии нужна интрига, а не перечень правок — полное описание
    версии живёт в CHANGELOG.md. Поэтому берём только первую фразу заметок.
    """
    flat = " ".join(str(text).split())
    if not flat:
        return "…"
    cut = flat.find(". ")
    teaser = flat[:cut + 1] if cut > 0 else flat
    if not teaser.endswith((".", "!", "?")):
        teaser += "."
    if len(teaser) > limit:
        head = teaser[:limit].rsplit(" ", 1)[0].rstrip(" ,;—-")
        # Не обрываем фразу посреди скобок: «... (Опёнок» читается как мусор.
        if head.count("(") > head.count(")"):
            head = head[:head.rindex("(")].rstrip(" ,;—-")
        teaser = head + "…"
    return teaser


@router.message(CommandStart())
async def cmd_start(message: Message):
    user = message.from_user
    await add_user(user.id, user.username or "", user.first_name or "", user.last_name or "")
    await ensure_base_status(user.id)

    admin_flag = await is_admin(user.id)
    pilot_flag = not await user_is_tourist(user.id)

    welcome_text = (
        "```\n"
        "┌───────────────────────────────┐\n"
        "│ Н.О.Р.Д. v3.0 [ACTIVATED]    │\n"
        "│ Нордхаймский Органайзер       │\n"
        "│ Регистрации Действий          │\n"
        "└───────────────────────────────┘\n"
        "C:\\НОРД> boot_sequence_complete\n"
        ">> ДОСТУПНЫЕ ОПЕРАЦИИ:\n"
        "Версия сборки: "
        f"{VERSION}\n\n"
        ">> Что нового:\n"
        f"{_version_teaser(VERSION_NOTES)}\n"
        "```"
    )

    start_markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⚡ Запустить Н.О.Р.Д.", url=BOT_START_URL)],
    ])

    if os.path.isfile(WELCOME_PHOTO):
        await message.answer_photo(
            photo=FSInputFile(WELCOME_PHOTO),
            caption=welcome_text,
            reply_markup=start_markup,
            parse_mode="Markdown"
        )
    else:
        await message.answer(welcome_text, reply_markup=start_markup, parse_mode="Markdown")

    await message.answer(t("menu.choose"), reply_markup=main_menu_keyboard(is_admin=admin_flag, is_pilot=pilot_flag))


@router.message(Command("help"))
async def cmd_help(message: Message):
    await message.answer(t("help.text"))


async def _city_caption() -> str:
    """Подпись заглавной картинки города: «Город Аркхольм» + «Речь представителя».

    Речь — последнее обращение представителя (до REP_SPEECH_MAX_LEN символов),
    поэтому в подпись она помещается целиком вместе с заголовком.
    """
    caption = t("city.caption")
    speech = await get_latest_rep_speech()
    if not speech:
        return caption + "\n\n" + t("city.speech_none")
    return (f"{caption}\n\n{t('city.speech_title')}\n{speech['text']}")


async def _city_media(user_id: int | None = None):
    """(тип, медиа) картинки общего вида города: фейерверк (гифка или фото, 3 часа с 31.12 23:59),
    новогодняя (ивент или предпросмотр хранителя), праздничная Круговорота (пока праздник идёт),
    по сезону и времени суток, по времени суток без сезона или обычная. Тип: 'photo' или 'animation'."""
    if db.fireworks_active():
        fireworks = await db.get_city_fireworks()
        if fireworks:
            return fireworks
    preview = await db.newyear_preview_for(user_id) if user_id else False
    if db.newyear_event_visible(preview):
        newyear = await db.get_city_newyear_photo()
        if newyear:
            return ("photo", newyear)
    if db.fire_event_visible():
        fire = await db.get_city_fire_photo()
        if fire:
            return ("photo", fire)
    season_photo = await db.city_season_photo_now()
    if season_photo:
        return ("photo", season_photo)
    tod_photo = await db.tod_photo_now("city")
    if tod_photo:
        return ("photo", tod_photo)
    return ("photo", FSInputFile(resolve_image("city/arkholm")))


async def _city_photo(user_id: int | None = None):
    return (await _city_media(user_id))[1]


from utils.localization import btn_labels


@router.message(F.text.in_(btn_labels("btn.city")))
async def show_city(message: Message, state: FSMContext):
    left_note = await _abandon_active_run_if_left(message.from_user.id, state)
    kind, city_view = await _city_media(message.from_user.id)
    is_here_pilot = not await user_is_tourist(message.from_user.id)
    locations = await get_all_locations()
    if left_note:
        await message.answer(left_note)
    kb = city_keyboard(is_pilot=is_here_pilot, locations=locations,
                       event_visible=db.fire_event_visible(),
                       cube_visible=cube_visible_for(await db.newyear_preview_for(message.from_user.id)),
                       gift_visible=await gift_visible_for(message.from_user.id),
                       lottery_visible=await lottery_visible_for(message.from_user.id))
    if kind == "animation":
        await message.answer_animation(animation=city_view, caption=await _city_caption(), reply_markup=kb)
    else:
        await message.answer_photo(photo=city_view, caption=await _city_caption(), reply_markup=kb)


@router.message(F.text.in_(btn_labels("btn.lang")))
async def toggle_language(message: Message, state: FSMContext):
    from utils.localization import current_lang, use_lang
    uid = message.from_user.id
    new_lang = "en" if current_lang() == "ru" else "ru"
    await db.set_user_lang(uid, new_lang)
    use_lang(new_lang)
    key = "lang.switched_en" if new_lang == "en" else "lang.switched_ru"
    from utils.localization import t
    await message.answer(t(key), reply_markup=await main_menu_kb(uid))


async def _abandon_active_run_if_left(user_id: int, state: FSMContext) -> str | None:
    """Если пилот зашёл в город из подземелья — забег завершается:
    лут переносится в инвентарь, FSM подземелья сбрасывается.
    Возвращает текст о вынесенном луте (или None, если забега не было)."""
    run = await get_active_run(user_id)
    if run is None:
        return None
    items, loot_nm = await finalize_run_for(user_id, run['id'], "dungeon_left_to_city",
                                            "Покинул подземелье, уйдя в город",
                                            loot_nm=run.get('loot_nm') or 0)
    try:
        await state.clear()
    except Exception:
        pass
    parts = []
    if loot_nm:
        parts.append(t("dungeon.exit.nm", nm=loot_nm, unit=nm_word(loot_nm)))
    for name, qty in items or []:
        parts.append(t("dungeon.loot.line", name=name, qty=qty))
    if parts:
        return t("dungeon.left.note", loot="\n".join(parts))
    return t("dungeon.left.none")


@router.callback_query(F.data == "city:menu")
async def city_menu_cb(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    from bot.handlers.forest import deactivate_forest
    await deactivate_forest(callback.from_user.id)
    left_note = await _abandon_active_run_if_left(callback.from_user.id, state)
    kind, city_view = await _city_media(callback.from_user.id)
    is_here_pilot = not await user_is_tourist(callback.from_user.id)
    locations = await get_all_locations()
    if left_note:
        await callback.message.answer(left_note)
    caption = await _city_caption()
    ev = db.fire_event_visible()
    cv = cube_visible_for(await db.newyear_preview_for(callback.from_user.id))
    gift = await gift_visible_for(callback.from_user.id)
    kb = city_keyboard(is_pilot=is_here_pilot, locations=locations, event_visible=ev, cube_visible=cv,
                       gift_visible=gift, lottery_visible=await lottery_visible_for(callback.from_user.id))
    if callback.message.photo or callback.message.animation:
        from aiogram.types import InputMediaPhoto, InputMediaAnimation
        media_cls = InputMediaAnimation if kind == "animation" else InputMediaPhoto
        await callback.message.edit_media(
            media=media_cls(media=city_view, caption=caption),
            reply_markup=kb
        )
    elif kind == "animation":
        await callback.message.answer_animation(animation=city_view, caption=caption, reply_markup=kb)
    else:
        await callback.message.answer_photo(photo=city_view, caption=caption, reply_markup=kb)
