from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton

from utils.localization import STRINGS, place_name, t


def main_menu_keyboard(is_admin: bool = False, is_pilot: bool = True):
    from utils.localization import t
    keyboard = [
        [KeyboardButton(text=t("btn.profile"))],
        [KeyboardButton(text=t("btn.report"))],
        [KeyboardButton(text=t("btn.inventory")), KeyboardButton(text=t("btn.shop"))],
        [KeyboardButton(text=t("btn.housing"))],
        [KeyboardButton(text=t("btn.city"))],
        [KeyboardButton(text=t("btn.news"))],
        [KeyboardButton(text=t("btn.wall"))],
        [KeyboardButton(text=t("btn.lang"))],
    ]
    if is_admin:
        keyboard.append([KeyboardButton(text=t("btn.admin"))])
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


async def main_menu_kb(user_id: int):
    """Reply-клавиатура главного меню с АКТУАЛЬНЫМИ флагами админа/пилота.

    Все обработчики («В меню», «Отмена», завершения FSM) должны перерисовывать
    главное меню именно через эту функцию, иначе у админа пропадает кнопка
    «👑 Админ-панель» после навигации (флаг пересчитывается каждый раз).
    """
    from utils.permissions import is_admin
    from database.db import user_is_tourist
    admin_flag = await is_admin(user_id)
    pilot_flag = not await user_is_tourist(user_id)
    return main_menu_keyboard(is_admin=admin_flag, is_pilot=pilot_flag)


def admin_panel_keyboard(permissions: dict):
    from utils.localization import t
    buttons = []
    if permissions.get('can_issue_fines'):
        buttons.append([InlineKeyboardButton(text=t("admin.fines_btn"), callback_data="fines:menu")])
    if permissions.get('can_manage_shop'):
        buttons.append([InlineKeyboardButton(text="🛒 Управление магазином", callback_data="admin:shop")])
        buttons.append([InlineKeyboardButton(text="📜 Менеджер рецептов", callback_data="recadm:menu")])
    if permissions.get('can_manage_finance') or permissions.get('can_view_balances') or permissions.get('can_add_currency') or permissions.get('can_remove_currency'):
        buttons.append([InlineKeyboardButton(text="💰 Финансы", callback_data="admin:finance")])
    if permissions.get('can_view_reports') or permissions.get('can_approve_reports'):
        buttons.append([InlineKeyboardButton(text="📋 Отчёты", callback_data="admin:reports")])
    if permissions.get('can_manage_admins') or permissions.get('can_assign_mvd_helper'):
        buttons.append([InlineKeyboardButton(text="👑 Управление ролями", callback_data="admin:roles")])
    if permissions.get('can_manage_statuses') or permissions.get('can_grant_statuses') \
            or permissions.get('can_grant_citizen_status'):
        buttons.append([InlineKeyboardButton(text="🎖️ Статусы", callback_data="admin:statuses")])
    if permissions.get('can_grant_troops'):
        buttons.append([InlineKeyboardButton(text="⭐ Повышение в звании", callback_data="admin:ranks")])
    if permissions.get('can_manage_states'):
        buttons.append([InlineKeyboardButton(text="🎭 Состояния", callback_data="admin:states")])
    if permissions.get('can_manage_awards') or permissions.get('can_grant_awards'):
        buttons.append([InlineKeyboardButton(text="🏅 Награды", callback_data="admin:awards")])
    if permissions.get('can_manage_locations'):
        buttons.append([InlineKeyboardButton(text="📍 Локации", callback_data="admin:locations")])
        buttons.append([InlineKeyboardButton(text="🏰 Подземелья", callback_data="admin:dungeons")])
        buttons.append([InlineKeyboardButton(text="🐟 Рыбалка", callback_data="admin:fishing")])
        buttons.append([InlineKeyboardButton(text="🍄 Грибы леса", callback_data="admin:forest")])
        buttons.append([InlineKeyboardButton(text="⚔️ Враги", callback_data="admin:enemies")])
    if permissions.get('can_view_logs'):
        buttons.append([InlineKeyboardButton(text="🧾 Логи действий", callback_data="admin:logs")])
        buttons.append([InlineKeyboardButton(text="📒 Лог игрока", callback_data="admin:player_log")])
        buttons.append([InlineKeyboardButton(text="📊 Активность игроков", callback_data="act:all")])
        buttons.append([InlineKeyboardButton(text="📈 Популярность локаций", callback_data="locstat:7")])
    if permissions.get('can_manage_users'):
        buttons.append([InlineKeyboardButton(text="🗑 Удалить фото пилота", callback_data="admin:del_photo")])
        buttons.append([InlineKeyboardButton(text="📡 Установить позывной", callback_data="admin:callsign")])
    if permissions.get('can_manage_wing'):
        buttons.append([InlineKeyboardButton(text="🪽 Авиакрылья", callback_data="admin:wing")])
    if permissions.get('can_manage_storage'):
        buttons.append([InlineKeyboardButton(text="📦 Хранилище", callback_data="admin:storage")])
    if permissions.get('can_manage_clans'):
        buttons.append([InlineKeyboardButton(text="🏪 Клановые лавки", callback_data="clanshopadm:menu")])
        buttons.append([InlineKeyboardButton(text="🖼 Картинки клан-холла", callback_data="clanhph:menu")])
    if permissions.get('can_manage_locations'):
        buttons.append([InlineKeyboardButton(text="🪔 Картинки Круговорота", callback_data="fireph:menu")])
        buttons.append([InlineKeyboardButton(text="❄️ Новогодний ивент", callback_data="newyear:menu")])
    buttons.append([InlineKeyboardButton(text="🔙 В меню", callback_data="back:main")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def profile_keyboard(notify_enabled: bool = True, profile_public: bool = True, can_toggle_visibility: bool = False, has_callsign: bool = False,
                     clan_id: int | None = None, clan_name: str | None = None, gender: str | None = None):
    from utils.localization import t
    rows = [
        [InlineKeyboardButton(text=t("profile.set_photo"), callback_data="profile:set_photo")],
        [InlineKeyboardButton(text=t("profile.choose_status"), callback_data="profile:choose_status")],
        [InlineKeyboardButton(text=t("profile.about"), callback_data="profile:edit_about")],
        [InlineKeyboardButton(text=t("profile.gender_btn", value=t(f"profile.gender_{gender or 'none'}")),
                              callback_data="profile:gender")],
    ]
    callsign_text = "📡 Сменить позывной" if has_callsign else "📡 Установить позывной"
    rows.append([InlineKeyboardButton(text=callsign_text, callback_data="profile:callsign")])
    rows.append([InlineKeyboardButton(text=t("profile.awards"), callback_data="profile:awards")])
    rows.append([InlineKeyboardButton(text=t("profile.reputation"), callback_data="profile:reputation")])
    rows.append([InlineKeyboardButton(text=t("profile.recipes"), callback_data="profile:recipes")])
    rows.append([InlineKeyboardButton(text=t("profile.pilot_card"), callback_data="profile:pilot_card")])
    if clan_id:
        # В caption название клана некликабельно (Telegram не поддерживает ссылки
        # внутри текста), поэтому переход в карточку — отдельной кнопкой.
        label = (clan_name or "").strip() or f"#{clan_id}"
        if len(label) > 28:
            label = label[:27] + "…"
        rows.append([InlineKeyboardButton(
            text=f"🏰 Клан: {label}", callback_data=f"clans:view:{clan_id}")])
    rows.append([InlineKeyboardButton(
        text="🔔 Оповещения: вкл" if notify_enabled else "🔕 Оповещения: выкл",
        callback_data="profile:notify_toggle"
    )])
    if can_toggle_visibility:
        rows.append([InlineKeyboardButton(
            text="👁 Профиль виден: всем" if profile_public else "🔒 Профиль скрыт",
            callback_data="profile:public_toggle"
        )])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def shop_keyboard():
    from utils.localization import t
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t("shop.catalog"), callback_data="shop:catalog")],
        [InlineKeyboardButton(text=t("shop.my_purchases"), callback_data="shop:my_purchases")],
        [InlineKeyboardButton(text=t("shop.sell"), callback_data="shop:sell")],
    ])


def shop_catalog_keyboard(available: dict, back_cb: str = "back:main"):
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    from utils.helpers import category_label
    rows = []
    for key, count in available.items():
        label = category_label(key)
        rows.append([InlineKeyboardButton(text=f"{label} ({count})", callback_data=f"shopcat:{key}")])
    rows.append([InlineKeyboardButton(text="🔙 Назад", callback_data=back_cb)])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def item_card_keyboard(item_id: int, price_nord: int, can_buy_nord: bool = True):
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    buttons = []
    if price_nord > 0 and can_buy_nord:
        buttons.append([InlineKeyboardButton(text=f"💰 Купить за {price_nord}", callback_data=f"buy_nord:{item_id}")])
    buttons.append([InlineKeyboardButton(text="🔙 В каталог", callback_data="shop:catalog")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def shop_admin_keyboard():
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Добавить товар", callback_data="shop_admin:add")],
        [InlineKeyboardButton(text="Удалить товар", callback_data="shop_admin:delete")],
        [InlineKeyboardButton(text="Изменить товар", callback_data="shop_admin:edit")],
        [InlineKeyboardButton(text="🔐 Код спец-отдела", callback_data="shop_admin:special_code")],
        [InlineKeyboardButton(text="🔙 Назад", callback_data="admin:menu")],
    ])


def bank_keyboard():
    from utils.localization import t
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t("bank.my_balance"), callback_data="bank:balance")],
        [InlineKeyboardButton(text=t("bank.transfer_btn"), callback_data="bank:transfer")],
        [InlineKeyboardButton(text=t("bank.to_treasury"), callback_data="bank:treasury")],
        [InlineKeyboardButton(text=t("bank.history_btn"), callback_data="bank:history")],
        [InlineKeyboardButton(text=t("bank.taxes_btn"), callback_data="bank:taxes")],
        [InlineKeyboardButton(text=t("bank.fines_btn"), callback_data="bank:fines")],
        [InlineKeyboardButton(text=t("blacklist.menu_btn"), callback_data="bank:blacklist")],
        [InlineKeyboardButton(text=t("bank.back_to_city"), callback_data="city:menu")],
    ])


def inventory_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Использовать", callback_data="inv:use")],
    ])


def trade_keyboard(trade_id: int):
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Принять", callback_data=f"trade:accept:{trade_id}"),
            InlineKeyboardButton(text="Отклонить", callback_data=f"trade:decline:{trade_id}")
        ]
    ])


def back_to_main():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Назад", callback_data="back:main")]
    ])


def cancel_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Отмена", callback_data="cancel")]
    ])


def interaction_keyboard(user_id: int):
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Помочь", callback_data=f"interact:help:{user_id}")],
        [InlineKeyboardButton(text="Похвалить", callback_data=f"interact:praise:{user_id}")],
        [InlineKeyboardButton(text="Поддержать", callback_data=f"interact:support:{user_id}")],
        [InlineKeyboardButton(text="Вызвать на дуэль", callback_data=f"interact:duel:{user_id}")],
    ])


# Кнопки зданий города: эмодзи по ключу локации (остальные — 📍).
LOCATION_BUTTON_EMOJI = {
    "hq": "🎖️",
    "contracts": "📜",
    "duel_house": "🥊",
    "mine": "⛏️",
    "storage": "📦",
    "mvd": "🚔",
    "kgb": "🕵️",
    "library": "📚",
    "park": "🌳",
    "gossmi": "📰",
    "forest": "🌲",
    "kvp": "🧭",
    "nii": "🔬",
}

# Русские надписи подменю берём из STRINGS (en — перевод в place_name).
_LOC_RU = {key: STRINGS[f"loc.{key}"]["ru"]
           for key in ("bank", "townhall", "hq", "mvd", "kgb", "library", "park", "gossmi",
                       "contracts", "duel_house", "nii", "storage", "forest", "mine")}

# Здания, вынесенные из общего списка города в подменю «Административный квартал».
ADMIN_QUARTER_KEYS = ("townhall", "bank", "hq", "mvd", "kgb")
ADMIN_QUARTER_TEXT = "🏢 Административный квартал"

# Здания, вынесенные в подменю «Деловой квартал».
BUSINESS_QUARTER_KEYS = (
    "library", "park", "gossmi", "contracts", "duel_house", "nii", "storage",
)
BUSINESS_QUARTER_TEXT = "💼 Деловой квартал"

# Зоны, вынесенные в подменю «Загородные территории».
COUNTRYSIDE_KEYS = ("forest", "mine")
COUNTRYSIDE_TEXT = "🌲 Загородные территории"

# Все локации, скрытые из общего списка города (живут в подменю кварталов).
QUARTER_HIDDEN_KEYS = ADMIN_QUARTER_KEYS + BUSINESS_QUARTER_KEYS + COUNTRYSIDE_KEYS


def city_keyboard(is_pilot: bool = True, locations: list = None,
                  event_visible: bool = False, cube_visible: bool = False, gift_visible: bool = False,
                  lottery_visible: bool = False):
    from utils.localization import t
    buttons = [
        [InlineKeyboardButton(text=t("city.business"), callback_data="city:business")],
        [InlineKeyboardButton(text=t("city.admin"), callback_data="city:quarter")],
        [InlineKeyboardButton(text=t("city.countryside"), callback_data="city:countryside")],
    ]
    # Дни Пламенного Круговорота: праздничная кнопка — видна только в окне дат
    # и при открытом лабиринте (решает вызывающий код; до Фазы 5 — скрыта,
    # см. FIRE_EVENT.md §2).
    if event_visible:
        buttons.append([InlineKeyboardButton(
            text="🪔 Дни Пламенного Круговорота", callback_data="fireevent:enter")])
    # Ледяной куб (Новогодний ивент): кнопка видна в окне ивента (для хранителя — в предпросмотре).
    if cube_visible:
        buttons.append([InlineKeyboardButton(text=t("city.knights_tab"), callback_data="cube:enter")])
    # Подарок новогоднего ивента: пока не получен (решает вызывающий код, см. newyear.gift_visible_for).
    if gift_visible:
        buttons.append([InlineKeyboardButton(text=t("newyear.gift.btn"), callback_data="newyear:gift")])
    # Новогодняя лотерея (A4): пилотам в окне ивента (решает вызывающий код, см. lottery.lottery_visible_for).
    if lottery_visible:
        buttons.append([InlineKeyboardButton(text=t("lottery.btn.city"), callback_data="lottery:menu")])
    from database.db import snow_season_started
    if snow_season_started():
        buttons.append([InlineKeyboardButton(text=t("snow.city_btn"), callback_data="snow:menu")])
    for loc in (locations or []):
        if loc.get('key') in QUARTER_HIDDEN_KEYS:
            continue
        emoji = LOCATION_BUTTON_EMOJI.get(loc.get('key'), "📍")
        name = place_name(loc.get('key'), loc['name'])
        buttons.append([InlineKeyboardButton(
            text=f"{emoji} {name}",
            callback_data=f"location:preview:{loc['key']}"
        )])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def business_quarter_keyboard():
    """Подменю Делового квартала: библиотека, парк, ГосСМИ, контракты,
    дом дуэлей, НИИ и городские склады.

    Порядок — по пожеланию владельца. Кнопки ведут в превью локаций (оттуда
    «Войти»), поэтому доступ по-прежнему решается в location_enter.
    """
    entries = (
        ("library", "📚"),
        ("park", "🌳"),
        ("gossmi", "📰"),
        ("contracts", "📜"),
        ("duel_house", "🥊"),
        ("nii", "🔬"),
        ("storage", "📦"),
    )
    buttons = [[InlineKeyboardButton(text=f"{emoji} {place_name(key, _LOC_RU[key])}",
                                     callback_data=f"location:preview:{key}")]
               for key, emoji in entries]
    buttons.append([InlineKeyboardButton(text=t("city.back"), callback_data="city:menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def countryside_keyboard():
    """Подменю Загородных территорий: Лес на окраине и Железная копь."""
    entries = (
        ("forest", "🌲"),
        ("mine", "⛏️"),
    )
    buttons = [[InlineKeyboardButton(text=f"{emoji} {place_name(key, _LOC_RU[key])}",
                                     callback_data=f"location:preview:{key}")]
               for key, emoji in entries]
    buttons.append([InlineKeyboardButton(text=t("city.back"), callback_data="city:menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def admin_quarter_keyboard():
    """Подменю Административного квартала: Банк, Ратуша, Штаб ВВС, Здание МВД.

    Порядок — по пожеланию владельца. Кнопки ведут в превью локаций (оттуда
    «Войти»), поэтому доступ по-прежнему решается в location_enter: кнопка
    «Здание МВД» видна всем, но внутрь пускают только сотрудники.
    """
    entries = (
        ("bank", "🏦"),
        ("townhall", "🏛"),
        ("hq", "🎖️"),
        ("mvd", "🚔"),
        ("kgb", "🕵️"),
    )
    buttons = [[InlineKeyboardButton(text=f"{emoji} {place_name(key, _LOC_RU[key])}",
                                     callback_data=f"location:preview:{key}")]
               for key, emoji in entries]
    buttons.append([InlineKeyboardButton(text=t("city.back"), callback_data="city:menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def pagination_keyboard(items: list, page: int, per_page: int, callback_prefix: str):
    total_pages = max(1, (len(items) + per_page - 1) // per_page)
    page = max(0, min(page, total_pages - 1))
    start = page * per_page
    end = start + per_page
    current_items = items[start:end]

    buttons = []
    for item in current_items:
        rarity = item.get('rarity', 1) if hasattr(item, 'get') else 1
        buttons.append([InlineKeyboardButton(
            text=f"{item['name']} - {item['price']} НМ",
            callback_data=f"{callback_prefix}:item:{item['id']}"
        )])

    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="◀️", callback_data=f"{callback_prefix}:page:{page-1}"))
    nav.append(InlineKeyboardButton(text=f"{page+1}/{total_pages}", callback_data="noop"))
    if page < total_pages - 1:
        nav.append(InlineKeyboardButton(text="▶️", callback_data=f"{callback_prefix}:page:{page+1}"))
    if nav:
        buttons.append(nav)

    return InlineKeyboardMarkup(inline_keyboard=buttons)


def wall_keyboard(page: int = 0, total_posts: int = 0, post_ids: list = None,
                  is_admin: bool = False, can_manage: bool = False):
    """Клавиатура «Стены изречений»: пагинация, «Оставить изречение», вход в город.

    Для админов под каждым постом — кнопка удаления (с возвратом автору).
    """
    from config import WALL_PAGE_SIZE
    total_pages = max(1, (total_posts + WALL_PAGE_SIZE - 1) // WALL_PAGE_SIZE)
    page = max(0, min(page, total_pages - 1))

    buttons = []
    for pid in (post_ids or []):
        if is_admin or can_manage:
            buttons.append([InlineKeyboardButton(
                text=f"🗑 Удалить #{pid}",
                callback_data=f"wall:delete:{pid}"
            )])
    if total_pages > 1:
        nav = []
        if page > 0:
            nav.append(InlineKeyboardButton(text="◀️", callback_data=f"wall:page:{page-1}"))
        nav.append(InlineKeyboardButton(text=f"{page+1}/{total_pages}", callback_data="noop"))
        if page < total_pages - 1:
            nav.append(InlineKeyboardButton(text="▶️", callback_data=f"wall:page:{page+1}"))
        if nav:
            buttons.append(nav)
    buttons.append([InlineKeyboardButton(text="✍️ Оставить изречение", callback_data="wall:write")])
    buttons.append([InlineKeyboardButton(text="🗂 Архив изречений", callback_data="wall:archive")])
    buttons.append([InlineKeyboardButton(text="🏠 В меню города", callback_data="city:menu")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def confirm_keyboard(action: str, target_id: int):
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="Да", callback_data=f"confirm:{action}:{target_id}"),
            InlineKeyboardButton(text="Нет", callback_data="cancel")
        ]
    ])


def admin_keyboard():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Управление магазином")],
            [KeyboardButton(text="Начислить НМ"), KeyboardButton(text="Отчёты на проверку")],
            [KeyboardButton(text="Управление пользователями")],
            [KeyboardButton(text="Назад")],
        ],
        resize_keyboard=True
    )


def dungeon_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="⚔️ Сражаться", callback_data="dungeon:fight")],
        [InlineKeyboardButton(text="📦 Инвентарь", callback_data="dungeon:inventory")],
        [InlineKeyboardButton(text="🏠 Назад", callback_data="back:main")],
    ])


def production_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="Мои здания", callback_data="prod:my_buildings")],
        [InlineKeyboardButton(text="Купить здание", callback_data="prod:buy_building")],
        [InlineKeyboardButton(text="Производство", callback_data="prod:start")],
        [InlineKeyboardButton(text="Назад", callback_data="back:main")],
    ])


def report_keyboard():
    from utils.localization import t
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t("report.btn_submit"), callback_data="report:submit")],
        [InlineKeyboardButton(text=t("report.btn_my"), callback_data="report:my_reports")],
        [InlineKeyboardButton(text=t("common.back"), callback_data="back:main")],
    ])
