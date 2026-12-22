"""Универсальные локации города: превью (всем) + вход (по доступу).

Превью локации (картинка + описание) доступно всем, даже пьяным.
Вход в локацию проверяет статусный режим (all/min/exact) и блокирующие
состояния, а также специфичные условия самой локации (например,
читательский билет в Библиотеке).
"""

import os

from aiogram import Router, F
from aiogram.types import CallbackQuery, FSInputFile, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext

from database.db import (
    get_location_by_key, can_enter_location, location_access_label,
    user_has_status_tag, log_location_visit, mark_booklet_visit,
    location_photo_for_tod,
)
from utils.helpers import resolve_image, resolve_image_seasonal, time_of_day_key, season_key
from utils.permissions import has_permission, is_admin, can_enter_mvd, can_enter_kgb
from utils.encounters import maybe_start_encounter
from utils.localization import t
from keyboards.keyboards import (
    admin_quarter_keyboard, business_quarter_keyboard, countryside_keyboard,
)

router = Router()

# Специальные строки доступа для зданий со своим правилом (не статусом).
LOCATION_ACCESS_LINES = {
    "gossmi": "🎙 Вход: только сотрудники ГосСМИ (журналист / редактор)",
    "hq": "🎖 Вход: командование ВВС (приказы авиакрыльям)",
    "contracts": "📜 Вход: только пилоты (контракты на зачистку)",
    "mine": "⛏️ Вход: с «Пилота 2 класса»",
    "storage": "📦 Вход: с «Пилота 1 класса»",
    "duel_house": "🥊 Вход: с пилота второго класса",
    "mvd": "🚔 Вход: сотрудникам МВД, Представителю, Хранителю и администрации",
    "kgb": "🕵️ Вход: только сотрудникам КГБ (глава КГБ и Хранитель)",
}


@router.callback_query(F.data.startswith("location:preview:"))
async def location_preview(callback: CallbackQuery, encounter_checked: bool = False):
    await callback.answer()
    key = callback.data.split(":", 2)[2]
    loc = await get_location_by_key(key)
    if not loc:
        await callback.message.answer("❌ Локация не найдена.")
        return

    # Случайная встреча при переходе на карточку локации (до показа кнопки «Войти»).
    from database.db import location_denial_reason
    if not encounter_checked and not await location_denial_reason(callback.from_user.id, key):
        if await maybe_start_encounter(callback, key):
            return

    if key in LOCATION_ACCESS_LINES:
        access_line = LOCATION_ACCESS_LINES[key]
    else:
        access_label = await location_access_label(loc['access_mode'], loc['required_status'])
        # Открытые всем локации: подпись «Доступ: 🌐 Всем» лишняя — не показываем.
        access_line = None if access_label == "🌐 Всем" else f"Доступ: {access_label}"

    # Буклет туриста: просмотр превью засчитывает локацию (только если буклет в
    # инвентаре — ретроспектива не ведётся).
    await mark_booklet_visit(callback.from_user.id, key)

    text = f"📍 {loc['name']}\n────────────────\n{loc['description'] or ''}"
    if access_line:
        text += f"\n\n{access_line}"
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔑 Войти", callback_data=f"location:enter:{key}")],
        [InlineKeyboardButton(text="🔙 В город", callback_data="city:menu")],
    ])

    photo = None
    # Приоритет: К.В.П. → сезон + время суток (сезонные картинки из админки) →
    # обычные слоты photo_<tod> → asset-ключ (resolve_image_seasonal) → единый file_id
    tod = time_of_day_key()
    season = season_key()
    keys = loc.keys()
    # К.В.П.: админ задаёт фото данжа через менеджер подземелий — они же показываются
    # и в превью города, и на меню курса, и внутри курса (одна и та же картинка).
    if key == "kvp":
        from bot.handlers.kvp import kvp_dungeon_photo
        kvp_photo = await kvp_dungeon_photo()
        if kvp_photo:
            photo = kvp_photo
    # Праздничная картинка локации — только пока идёт праздник (перекрывает всё выше).
    from database.db import fire_event_visible
    if 'fire_photo' in keys and loc['fire_photo'] and fire_event_visible():
        photo = loc['fire_photo']
    # Новогодняя картинка: с 31.12 23:00 МСК всем, до старта — хранителю для теста.
    from database.db import newyear_event_visible, newyear_preview_for
    if 'newyear_photo' in keys and loc['newyear_photo'] and newyear_event_visible(
            await newyear_preview_for(callback.from_user.id)):
        photo = loc['newyear_photo']
    if not photo:
        photo = location_photo_for_tod(loc, season, tod)
    if not photo and 'preview_photo' in keys and loc['preview_photo']:
        candidate = resolve_image_seasonal(loc['preview_photo'])
        if os.path.isfile(candidate):
            photo = FSInputFile(candidate)
        elif not loc['preview_photo'].startswith("city/"):
            photo = loc['preview_photo']
    if not photo and key == "contracts":
        # Единая картинка доски контрактов (тот же файл, что и в меню контрактов).
        candidate = resolve_image("city/contracts_board")
        if os.path.isfile(candidate):
            photo = FSInputFile(candidate)
    if photo:
        try:
            await callback.message.answer_photo(
                photo=photo,
                caption=text,
                reply_markup=kb
            )
            return
        except Exception:
            pass
    await callback.message.answer(text, reply_markup=kb)


@router.callback_query(F.data.startswith("location:enter:"))
async def location_enter(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    key = callback.data.split(":", 2)[2]
    loc = await get_location_by_key(key)
    if not loc:
        await callback.message.answer("❌ Локация не найдена.")
        return

    from database.db import location_denial_reason
    reason = await location_denial_reason(callback.from_user.id, key)
    if reason:
        await callback.message.answer(reason)
        return

    # ГосСМИ: войти могут только сотрудники (журналист/редактор) и администрация.
    # Штаб ВВС: вход только командованию (приказы) и администрации.
    # Доска контрактов: вход только пилотам.
    # Кнопка «Войти» видна всем, но остальные получают предупреждение.
    if key == "gossmi":
        actor = callback.from_user.id
        if not (await is_admin(actor) or await has_permission(actor, "can_post_news")):
            await callback.message.answer(
                f"⛔ Вход в здание «{loc['name']}» — только для сотрудников медиацентра.\n\n"
                f"Обычным жителям Нордхайма внутрь попасть нельзя. Свежие выпуски "
                f"новостей читай в главном меню — «📰 Новости Нордхайма».",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="🔙 В город", callback_data="city:menu")]
                ])
            )
            return
    elif key == "hq":
        actor = callback.from_user.id
        if not (await is_admin(actor)
                or await has_permission(actor, "can_send_orders")
                or await has_permission(actor, "can_wing_commands")):
            await callback.message.answer(
                f"⛔ Вход в здание «{loc['name']}» — только для командования ВВС.\n\n"
                f"Здесь отдаются приказы авиакрыльям. Пилотам вход воспрещён.",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="🔙 В город", callback_data="city:menu")]
                ])
            )
            return
    elif key == "contracts":
        if not await user_has_status_tag(callback.from_user.id, "pilot2"):
            await callback.message.answer(
                f"⛔ Вход на «{loc['name']}» — только для пилотов ВВС.\n\n"
                f"Контракты на зачистку подземелий выдаются действующим пилотам.",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="🔙 В город", callback_data="city:menu")]
                ])
            )
            return
    elif key == "kgb":
        if not await can_enter_kgb(callback.from_user.id):
            await callback.message.answer(
                f"{t('kgb.no_access')}\n\n"
                f"Здесь ведётся учёт личных дел пилотов и выдаются паспорта.",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="🔙 В город", callback_data="city:menu")]
                ])
            )
            return
    elif key == "mvd":
        # Архив отчётов — служебное дело: пускаем только МВД (модератор),
        # Вице-доминуса, Представителя, Хранителя и владельца (.env).
        if not await can_enter_mvd(callback.from_user.id):
            await callback.message.answer(
                f"⛔ Вход в «{loc['name']}» — только для сотрудников МВД.\n\n"
                f"Здесь хранится архив сданных отчётов и ведётся их проверка. "
                f"Свои отчёты смотрай в профиле — «📋 Мои отчёты».",
                reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                    [InlineKeyboardButton(text="🔙 В город", callback_data="city:menu")]
                ])
            )
            return

    # Логируем успешный вход в локацию (для анализа популярности аспектов игры)
    await log_location_visit(callback.from_user.id, key)

    await open_location(callback, key, state)


async def open_location(callback: CallbackQuery, key: str, state: FSMContext):
    """Передаёт управление специфическому функционалу локации (после проверок входа)."""
    if key == "townhall":
        from bot.handlers.pilots import town_hall_menu
        await town_hall_menu(callback)
    elif key == "library":
        from bot.handlers.library import library_enter
        await library_enter(callback)
    elif key == "park":
        from bot.handlers.park import park_enter
        await park_enter(callback)
    elif key == "bank":
        from bot.handlers.bank import bank_menu_cb
        await bank_menu_cb(callback)
    elif key == "gossmi":
        from bot.handlers.news import news_tab
        await news_tab(callback.message, user_id=callback.from_user.id)
    elif key == "kvp":
        from bot.handlers.kvp import kvp_menu_cb
        await kvp_menu_cb(callback)
    elif key == "hq":
        from bot.handlers.hq import hq_menu_show
        await hq_menu_show(callback.message, callback.from_user.id)
    elif key == "contracts":
        from bot.handlers.dungeon import show_contracts
        await show_contracts(callback.message, callback.from_user.id, state)
    elif key == "forest":
        from bot.handlers.forest import forest_menu_cb
        await forest_menu_cb(callback)
    elif key == "mine":
        from bot.handlers.mine import mine_menu_cb
        await mine_menu_cb(callback)
    elif key == "storage":
        from bot.handlers.storage import storage_menu
        await storage_menu(callback)
    elif key == "nii":
        from bot.handlers.nii import nii_menu
        await nii_menu(callback)
    elif key == "mvd":
        from bot.handlers.mvd import mvd_menu
        await mvd_menu(callback)
    elif key == "kgb":
        from bot.handlers.kgb import kgb_menu
        await kgb_menu(callback)
    elif key == "duel_house":
        from bot.handlers.duel import duel_house_menu
        await duel_house_menu(callback)


@router.callback_query(F.data.startswith("encounter:continue:"))
async def encounter_continue(callback: CallbackQuery, state: FSMContext):
    """Кнопка «Продолжить» на экране встречи: возвращает на карточку локации без повторного ролла."""
    await location_preview(callback, encounter_checked=True)


@router.callback_query(F.data == "city:quarter")
async def city_admin_quarter(callback: CallbackQuery):
    """Подменю Административного квартала: Банк, Ратуша, Штаб ВВС, МВД.

    Здания убраны из общего списка города (см. ADMIN_QUARTER_KEYS в
    keyboards.keyboards) и собраны здесь. Кнопка видна всем, но внутрь
    зданий пускают их собственные правила входа (location_enter).
    """
    await callback.answer()
    text = (
        "🏢 АДМИНИСТРАТИВНЫЙ КВАРТАЛ\n"
        "────────────────\n"
        "Здесь решаются деньги, порядок и приказы: банк, ратуша, штаб ВВС, "
        "здание МВД и здание КГБ."
    )
    await callback.message.answer(text, reply_markup=admin_quarter_keyboard())


@router.callback_query(F.data == "city:business")
async def city_business_quarter(callback: CallbackQuery):
    """Подменю Делового квартала: библиотека, парк, ГосСМИ, контракты,
    дом дуэлей, НИИ и городские склады.

    Здания убраны из общего списка города (см. BUSINESS_QUARTER_KEYS в
    keyboards.keyboards) и собраны здесь. Кнопка видна всем, но внутрь
    зданий пускают их собственные правила входа (location_enter).
    """
    await callback.answer()
    text = (
        "💼 ДЕЛОВОЙ КВАРТАЛ\n"
        "────────────────\n"
        "Знаешь, где в Аркхольме ищут знания, работу и ресурсы: библиотека, "
        "городской парк, ГосСМИ, доска контрактов, дом дуэлей, НИИ и "
        "городские склады."
    )
    await callback.message.answer(text, reply_markup=business_quarter_keyboard())


@router.callback_query(F.data == "city:countryside")
async def city_countryside(callback: CallbackQuery):
    """Подменю Загородных территорий: Лес на окраине и Железная копи."""
    await callback.answer()
    text = (
        "🌲 ЗАГОРОДНЫЕ ТЕРРИТОРИИ\n"
        "────────────────\n"
        "За пределами Аркхольма: тёмный еловый лес на окраине и тёплые "
        "штольни железных копей."
    )
    await callback.message.answer(text, reply_markup=countryside_keyboard())
