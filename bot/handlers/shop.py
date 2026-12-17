"""Магазин: каталог по категориям, покупка за Нордмарки и AP."""

import asyncio
import os
import json
import time

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database.db import recipe_item_already_learned
from database.db import (
    get_available_items, get_item, add_inventory_item, get_inventory_item,
    get_user, remove_nordmarks, add_nordmarks, get_db, user_has_status_tag, get_status_by_tag,
    get_all_statuses, user_status_visibility_top,
    user_is_tourist,
    activate_library_card, get_library_cards,
    add_treasury, get_sale_tax_percent, log_activity, update_item,
    get_player_housing, get_housing_slots, set_housing_slot, set_player_housing,
    set_inventory_plant_data,
    get_item_by_name, HOUSING_TYPES, HOUSING_ORDER,
    get_special_dept_code, get_special_fails, register_special_fail,
    is_special_blocked, special_dept_block_left_minutes, clear_special_blocked,
    get_fish_offers, get_fish_offer,
    get_item_offers, get_item_offer,
    add_fish_catch,
    shop_price_for, get_award_bonus, bump_achievement, shop_recipe_group,
)
from config import AWARD_MAX_SHOP_DISCOUNT
from keyboards.keyboards import (
    shop_catalog_keyboard, item_card_keyboard, cancel_keyboard, main_menu_kb,
)
from bot.handlers.housing import (
    FURNITURE_BY_ITEM, FURNITURE_BY_EXPANSION, HOUSING_ITEM_BY_NAME,
    _housing_photo, housing_menu,
)
from utils.helpers import (
    rarity_emoji, rarity_label, plural_nordmark, item_local_photo,
    edit_or_replace, fish_weight_tier, fish_sell_price, category_label,
)
from config import SPECIAL_DEPT_ATTEMPTS_LIMIT, TOURIST_BOOKLET_NAME

router = Router()

# Защита от двойного нажатия кнопки «Купить»: пока обработка покупки идёт,
# повторные клики игнорируются (как лок крафта в жильё).
_PURCHASING: set = set()

CATEGORIES = [
    "weapon", "consumable", "equipment", "building", "resource",
    "special", "special_dept", "souvenirs", "library_card", "fishing",
    "mining", "housing", "furniture", "seeds", "license", "recipes", "market",
    "duel_gear", "duel_card",
]
PER_PAGE = 6

# Раздел «Рецепты»: подменю и виртуальные списки. В БД все товары — категория recipes,
# разделение по имени (shop_recipe_group), без миграции.
RECIPE_SUBMENUS = {
    "recipes": ("recipes_scrolls", "recipes_books"),
    "recipes_scrolls": ("recipes_craft", "recipes_cook"),
}
RECIPE_SUB_GROUPS = {
    "recipes_scrolls": ("craft", "cook", "scroll_other"),
    "recipes_books": ("book",),
    "recipes_craft": ("craft",),
    "recipes_cook": ("cook", "scroll_other"),
}
RECIPE_BACK = {
    "recipes_books": "recipes",
    "recipes_craft": "recipes_scrolls",
    "recipes_cook": "recipes_scrolls",
}


class SpecialDeptBuy(StatesGroup):
    """Ввод кода доступа к спец-отделу при покупке товара."""
    code = State()


def _allow_multi_buy(item) -> bool:
    """Покупать пачками (>1 шт.) можно только расходники и наживку.

    Жильё, мебель, удочки, билеты и прочее — только по одной штуке.
    """
    item = dict(item)
    if item.get("category") == "consumable":
        return True
    if item.get("category") == "fishing":
        text = f"{item['name']} {item.get('description') or ''}".lower()
        return "наживка" in text
    return False


async def furniture_block_reason(user_id: int, item) -> str:
    """Причина, почему расширение нельзя купить (некуда ставить), иначе пустая строка."""
    item = dict(item)
    if item.get("category") != "furniture":
        return ""
    h = await get_player_housing(user_id)
    info = HOUSING_TYPES[h["housing_type"]]
    # Студию нельзя расширять/улучшать по описанию: у неё только встроенная кухня
    if h["housing_type"] == "studio":
        return "студию нельзя расширять: у неё только встроенная кухня и нет слотов для мебели"
    slots = await get_housing_slots(user_id)
    free = info["slots"] - sum(1 for s in slots.values() if s.get("expansion_type"))
    if free > 0:
        return ""
    # Кухня более высокого уровня заменяет уже установленную кухню (не встроенную)
    mapping = FURNITURE_BY_ITEM.get(item["name"])
    if mapping:
        et, lvl = mapping
        if et == "kitchen":
            for s in slots.values():
                if (not s.get("embedded") and s.get("expansion_type") == "kitchen"
                        and s.get("expansion_level", 1) < lvl):
                    return ""
    return f"некуда установить: в твоём жилье «{info['name']}» нет свободных слотов"


async def is_pilot(user_id: int) -> bool:
    """Гражданин ли (рекрут и выше). Туристам доступен только раздел сувениров."""
    return not await user_is_tourist(user_id)


async def visible_items(user_id: int, items) -> list:
    """Отфильтровать товары магазина для витрины игрока.

    Пилоты видят товары своего статуса и одной следующей ступени иерархии
    (требуется статус не далее следующего) — так сохраняется мотивация и
    «сюрприз» появления новинок при получении нового статуса. Товары, которым
    нужен статус на две ступени выше текущего и дальше, скрываются.
    Туристы (без статуса «Пилот») видят только сувениры.
    """
    pilot = await is_pilot(user_id)
    if pilot:
        bound = await user_status_visibility_top(user_id)
        order = {s['access_tag']: s['sort_order'] for s in await get_all_statuses()}
    else:
        bound = None
        order = {}
    result = []
    for it in items:
        if it.get('loot_only'):
            continue
        if it['category'] == "souvenirs":
            result.append(it)
            continue
        if not pilot:
            continue
        req = it['required_status']
        if req:
            req_order = order.get(req)
            if req_order is not None and (bound is None or req_order > bound):
                continue
        result.append(it)
    return result


def recipe_item_group(item) -> str:
    """Раздел рецепта; «Рецепт: …» без известного набора относится к готовке."""
    return shop_recipe_group(item['name']) or "scroll_other"


async def recipe_category_items(user_id: int, key: str) -> list:
    """Товары виртуального раздела рецептов (recipes_scrolls/books/craft/cook)."""
    items = await visible_items(user_id, await get_available_items(category="recipes"))
    groups = RECIPE_SUB_GROUPS[key]
    return [it for it in items if recipe_item_group(it) in groups]


async def recipe_submenu_counts(user_id: int, key: str) -> dict:
    """Счётчики кнопок подменю «Рецепты» / «Свитки рецептов» (по тому же классификатору)."""
    items = await visible_items(user_id, await get_available_items(category="recipes"))
    counts = {}
    for sub in RECIPE_SUBMENUS[key]:
        n = sum(1 for it in items if recipe_item_group(it) in RECIPE_SUB_GROUPS[sub])
        if n:
            counts[sub] = n
    return counts


def fish_offer_items(offers) -> list:
    """Псевдо-товары рыбного рынка для ленты каталога «Рынок»."""
    out = []
    for o in offers:
        out.append({
            "__offer__": True,
            "__offer_type__": "fish",
            "id": o["id"],
            "seller_id": o["seller_id"],
            "name": o["name"],
            "rarity": o["rarity"],
            "price": o["price"],
            "weight": o["weight"],
            "remaining_sec": o["remaining_sec"],
            "damage": 0,
            "armor": 0,
        })
    return out


def item_offer_items(offers) -> list:
    """Псевдо-товары предметного рынка для ленты каталога «Рынок»."""
    out = []
    for o in offers:
        out.append({
            "__offer__": True,
            "__offer_type__": "item",
            "id": o["id"],
            "seller_id": o["seller_id"],
            "name": o["name"] + (f" ×{o['qty']}" if (o['qty'] or 1) > 1 else ""),
            "rarity": o["rarity"],
            "price": o["price"],
            "damage": 0,
            "armor": 0,
        })
    return out


async def market_offer_items() -> list:
    """Лента «Рынка»: обычные предметы + рыба."""
    return (item_offer_items(await get_item_offers())
            + fish_offer_items(await get_fish_offers()))


async def status_req_label(tag: str) -> str:
    if not tag:
        return ""
    s = await get_status_by_tag(tag)
    return s['name'] if s else tag


@router.message(Command("shop"))
async def shop_cmd(message: Message):
    await shop_menu(message)


from utils.localization import btn_labels, t


@router.message(F.text.in_(btn_labels("btn.shop")))
async def shop_menu(message: Message):
    user = await get_user(message.from_user.id)
    if not user:
        await message.answer("Сначала нажми /start")
        return

    items = await visible_items(message.from_user.id, await get_available_items())
    counts = {c: 0 for c in CATEGORIES}
    for it in items:
        if it['category'] in counts:
            counts[it['category']] += 1
    is_tourist = await user_is_tourist(message.from_user.id)
    padder = await market_offer_items()
    if padder and not is_tourist:
        counts['market'] = counts.get('market', 0) + len(padder)
    counts = {k: v for k, v in counts.items() if v > 0}

    if not counts:
        await message.answer("🛒 Магазин временно пуст.")
        return

    await message.answer(
        f"🛒 МАГАЗИН\n\n"
        f"💰 Баланс: {user['nordmarks']} {plural_nordmark(user['nordmarks'])}\n"
        f"⚡ AP: {user['ap']}/{user['ap_max']}\n\n"
        f"Выбери категорию:",
        reply_markup=shop_catalog_keyboard(counts)
    )


@router.callback_query(F.data == "shop:catalog")
async def shop_catalog(callback: CallbackQuery):
    await callback.answer()
    items = await visible_items(callback.from_user.id, await get_available_items())
    counts = {c: 0 for c in CATEGORIES}
    for it in items:
        if it['category'] in counts:
            counts[it['category']] += 1
    is_tourist = await user_is_tourist(callback.from_user.id)
    padder = await market_offer_items()
    if padder and not is_tourist:
        counts['market'] = counts.get('market', 0) + len(padder)
    counts = {k: v for k, v in counts.items() if v > 0}
    await edit_or_replace(
        callback.message,
        "🛒 Каталог — выбери категорию:",
        shop_catalog_keyboard(counts)
    )


@router.callback_query(F.data.regexp(r"^shopcat:[^:]+$"))
async def shop_category(callback: CallbackQuery):
    await callback.answer()
    category = callback.data.split(":")[1]
    if category == "market":
        if await user_is_tourist(callback.from_user.id):
            await callback.message.answer("⛔ Рынок — только для пилотов.")
            return
        items = await market_offer_items()
    elif category in RECIPE_SUBMENUS:
        counts = await recipe_submenu_counts(callback.from_user.id, category)
        if not counts:
            await edit_or_replace(
                callback.message,
                "В этой категории пока нет доступных товаров.", None)
            return
        back_cb = "shop:catalog" if category == "recipes" else "shopcat:recipes"
        await edit_or_replace(
            callback.message,
            f"{category_label(category)}\n{t('shop.rec.pick')}",
            shop_catalog_keyboard(counts, back_cb=back_cb))
        return
    elif category in RECIPE_SUB_GROUPS:
        items = await recipe_category_items(callback.from_user.id, category)
    else:
        items = await visible_items(callback.from_user.id, await get_available_items(category=category))
    if not items:
        await edit_or_replace(
            callback.message,
            "В этой категории пока нет доступных товаров.", None)
        return
    await show_items_page(callback, category, items, 0)


async def items_page_markup(items, category, page: int, user_id: int = None):
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    total = len(items)
    pages = max(1, (total + PER_PAGE - 1) // PER_PAGE)
    page = max(0, min(page, pages - 1))
    start = page * PER_PAGE
    chunk = items[start:start + PER_PAGE]

    buttons = []
    for it in chunk:
        if isinstance(it, dict) and it.get("__offer__"):
            # Своё объявление помечаем в ленте — иначе его сложно найти, а без
            # этого кнопка снятия с продажи была бы недостижима.
            tag = (" 👤 твоё"
                   if user_id is not None and it.get("seller_id") == user_id else "")
            if it.get("__offer_type__") == "item":
                buttons.append([InlineKeyboardButton(
                    text=f"📦 {it['name']} — {it['price']} НМ{tag}",
                    callback_data=f"itemoffer:{it['id']}"
                )])
            else:
                buttons.append([InlineKeyboardButton(
                    text=f"🐟 {it['name']} — {it['price']} НМ{tag}",
                    callback_data=f"fishoffer:{it['id']}"
                )])
            continue
        emoji = rarity_emoji(it['rarity'])
        stats = ""
        if it['damage'] > 0:
            stats += f" ⚔️{it['damage']}"
        if it['armor'] > 0:
            stats += f" 🛡{it['armor']}"
        price = await shop_price_for(user_id, it['price'], it.get('category')) if user_id else it['price']
        learned = ""
        if user_id is not None and await recipe_item_already_learned(user_id, it):
            learned = " · ✅ изучено"
        buttons.append([InlineKeyboardButton(
            text=f"{emoji} {it['name']}{stats} — {price} НМ{learned}",
            callback_data=f"shopitem:{it['id']}"
        )])

    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="◀️", callback_data=f"shopcat:{category}:{page-1}"))
    nav.append(InlineKeyboardButton(text=f"{page+1}/{pages}", callback_data="noop"))
    if page < pages - 1:
        nav.append(InlineKeyboardButton(text="▶️", callback_data=f"shopcat:{category}:{page+1}"))
    if nav:
        buttons.append(nav)

    if category == "market":
        buttons.append([InlineKeyboardButton(text="📜 Контракты на поставку", callback_data="mkt:contracts")])
    if category in RECIPE_BACK:
        buttons.append([InlineKeyboardButton(text="🔙 Назад", callback_data=f"shopcat:{RECIPE_BACK[category]}")])
    else:
        buttons.append([InlineKeyboardButton(text="🔙 В каталог", callback_data="shop:catalog")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


async def show_items_page(callback: CallbackQuery, category: str, items, page: int):
    header = f"🛒 {category_label(category)}:"
    # Пометка о скидке от медали — только в магазинных категориях и только если
    # медаль реально даёт скидку (на рынке чужие цены, скидка там не действует).
    if category != "market":
        disc = (await get_award_bonus(callback.from_user.id))['shop_discount']
        if disc > 0:
            header += (
                f"\n💰 Медальные скидки уже учтены: до "
                f"{min(int(disc), AWARD_MAX_SHOP_DISCOUNT)}% на этот раздел."
            )
    await edit_or_replace(
        callback.message,
        header,
        await items_page_markup(items, category, page, callback.from_user.id)
    )


@router.callback_query(F.data.regexp(r"^shopcat:[^:]+:\d+$"))
async def shop_category_page(callback: CallbackQuery):
    await callback.answer()
    category, page = callback.data.split(":")[1], int(callback.data.split(":")[2])
    if category == "market":
        items = await market_offer_items()
    elif category in RECIPE_SUB_GROUPS:
        items = await recipe_category_items(callback.from_user.id, category)
    else:
        items = await visible_items(callback.from_user.id, await get_available_items(category=category))
    await show_items_page(callback, category, items, page)


@router.callback_query(F.data.startswith("shopitem:"))
async def shop_item_view(callback: CallbackQuery):
    await callback.answer()
    item_id = int(callback.data.split(":")[1])
    item = await get_item(item_id)
    if not item:
        await edit_or_replace(callback.message, "Товар не найден.", None)
        return
    await _show_item_card(callback.message, item, callback.from_user.id)


async def _item_card_text(item, user_id: int) -> str:
    """Текст карточки товара с актуальными данными по игроку."""
    header = (
        f"{rarity_emoji(item['rarity'])} {item['name']} {rarity_emoji(item['rarity'])}\n"
        f"Редкость: {rarity_label(item['rarity'])}\n"
        f"Категория: {category_label(item['category'])}"
    )
    if item['damage'] > 0:
        header += f"\n⚔️ Урон: {item['damage']}"
    if item['armor'] > 0:
        header += f"\n🛡 Броня: {item['armor']}"
    header += "\n\n"
    body = ""
    if item['description']:
        body += f"📝 {item['description']}\n\n"
    # Цена с учётом скидок от медалей (shop_price_for — единственный расчёт)
    price = await shop_price_for(user_id, item['price'], item.get('category'))
    disc = (await get_award_bonus(user_id))['shop_discount']
    body += f"💰 Цена: {price} {plural_nordmark(price)}"
    if price < item['price']:
        body += f" (было {item['price']}, скидка {min(disc, AWARD_MAX_SHOP_DISCOUNT)}%)"
    stock_text = "безлимит" if item['stock'] == -1 else item['stock']
    body += f"\n📦 Остаток: {stock_text}"

    inv_have = await get_inventory_item(user_id, item['id'])
    if inv_have and inv_have['quantity'] > 0:
        body += f"\n🎒 У тебя уже есть: {inv_have['quantity']} шт."

    req = await status_req_label(item['required_status'])
    if req:
        body += f"\n🔒 Требуется статус: {req}"

    if item['category'] == "special_dept":
        has_code = bool(await get_special_dept_code())
        body += (
            "\n🔐 Товар из Спец-отдела: покупка возможна только по коду доступа."
            if has_code else "\n🔒 Спец-отдел сейчас закрыт."
        )

    producer = item['produced_by'] if 'produced_by' in item.keys() else None
    if producer:
        sale_tax = await get_sale_tax_percent()
        seller = await get_user(producer)
        seller_name = f"@{seller['username']}" if seller and seller['username'] else f"#{producer}"
        body += (
            f"\n👨‍🏭 Продавец: {seller_name}\n"
            f"📊 Налог с продажи: {sale_tax}% (выручка продавцу за вычетом налога)"
        )

    # Мебель (расширения жилья): предупреждение, если устанавливать некуда
    block_reason = await furniture_block_reason(user_id, item)
    if block_reason:
        body += f"\n⚠️ {block_reason}"

    # Нехватка Нордмарок: показываем сразу в карточке, а не только при покупке
    has_access = await user_has_status_tag(user_id, item['required_status'])
    cannot_buy = (item['stock'] == 0) or not has_access
    user = await get_user(user_id)
    balance = user['nordmarks'] if user else 0
    if price > 0 and not cannot_buy and balance < price:
        body += (
            f"\n⚠️ Не хватает {price - balance} "
            f"{plural_nordmark(price - balance)} "
            f"(нужно {price}, у тебя {balance})"
        )

    return header + body


async def _item_card_markup(item, user_id: int) -> InlineKeyboardMarkup:
    """Кнопки карточки товара."""
    has_access = await user_has_status_tag(user_id, item['required_status'])
    cannot_buy = (item['stock'] == 0) or not has_access
    markup = item_card_keyboard(item['id'], await shop_price_for(user_id, item['price'], item.get('category')),
                                can_buy_nord=not cannot_buy)

    # Для безлимитных расходников и наживки — кнопка «Купить 5 шт»
    if (item['stock'] == -1 and not cannot_buy and item['price'] > 0
            and _allow_multi_buy(item)):
        rows = list(markup.inline_keyboard)
        buy5_price = (await shop_price_for(user_id, item['price'], item.get('category'))) * 5
        rows.insert(-1, [InlineKeyboardButton(
            text=f"💰 Купить 5 за {buy5_price}",
            callback_data=f"buy5_nord:{item['id']}"
        )])
        markup = InlineKeyboardMarkup(inline_keyboard=rows)
    return markup


async def _show_item_card(message, item, user_id: int, bought_line: str = ""):
    """Показывает карточку товара с актуальными данными.

    bought_line — строка об успешной покупке, показывается сверху карточки.
    """
    text = await _item_card_text(item, user_id)
    if bought_line:
        text = f"{bought_line}\n\n{text}"
    markup = await _item_card_markup(item, user_id)

    photo_id = item['photo_file_id'] if 'photo_file_id' in item.keys() else None
    local_photo = None if photo_id else item_local_photo(item['name'])
    if not photo_id and not local_photo and item['category'] == "housing":
        htype = HOUSING_ITEM_BY_NAME.get(item['name'])
        if htype:
            local_photo = _housing_photo(htype)
    if photo_id or local_photo:
        from aiogram.types import InputMediaPhoto, FSInputFile
        media = photo_id or FSInputFile(local_photo)
        try:
            if message.photo:
                await message.edit_media(
                    media=InputMediaPhoto(media=media, caption=text),
                    reply_markup=markup
                )
            else:
                await message.delete()
                await message.answer_photo(photo=media, caption=text, reply_markup=markup)
        except Exception:
            await message.answer_photo(photo=media, caption=text, reply_markup=markup)
    else:
        await edit_or_replace(message, text, markup)


@router.callback_query(F.data.startswith("buy_nord:"))
async def buy_nord(callback: CallbackQuery, state: FSMContext):
    item_id = int(callback.data.split(":")[1])
    item = await get_item(item_id)
    if item and item['category'] == "special_dept":
        await _start_special_dept_buy(callback, state, item_id, 1)
        return
    await _buy_item(callback, item_id, 1)


@router.callback_query(F.data.startswith("buy5_nord:"))
async def buy5_nord(callback: CallbackQuery, state: FSMContext):
    item_id = int(callback.data.split(":")[1])
    item = await get_item(item_id)
    if not item:
        await callback.answer("❌ Товар не найден.", show_alert=True)
        return
    if item['category'] == "special_dept":
        await _start_special_dept_buy(callback, state, item_id, 5)
        return
    if _allow_multi_buy(item):
        await _buy_item(callback, item_id, 5)
    else:
        await callback.answer("❌ Этот товар продаётся только по одной штуке.", show_alert=True)


async def _start_special_dept_buy(callback: CallbackQuery, state: FSMContext, item_id: int, qty: int):
    """Начать покупку из спец-отдела: запрашиваем код доступа."""
    uid = callback.from_user.id

    code = await get_special_dept_code()
    if not code:
        await callback.answer("🔐 Спец-отдел сейчас закрыт.", show_alert=True)
        return

    if await is_special_blocked(uid):
        minutes = await special_dept_block_left_minutes(uid)
        await callback.answer(
            f"⛔ Ты ввёл код спец-отдела неверно 3 раза. "
            f"Покупки заблокированы ещё на {minutes} мин.",
            show_alert=True)
        return

    await state.set_state(SpecialDeptBuy.code)
    await state.update_data(special_item_id=item_id, special_qty=qty)
    await callback.message.answer(
        "🔐 СПЕЦ-ОТДЕЛ\n\n"
        "Эта секция магазина доступна по коду доступа.\n"
        f"Осталось попыток: {SPECIAL_DEPT_ATTEMPTS_LIMIT}.\n\n"
        "Введи код:",
        reply_markup=cancel_keyboard()
    )


@router.message(SpecialDeptBuy.code)
async def special_dept_enter_code(message: Message, state: FSMContext):
    text = (message.text or "").strip()
    uid = message.from_user.id

    if text in ("Отмена", "-", "Пропустить"):
        await state.clear()
        await message.answer("Отменено.", reply_markup=await main_menu_kb(uid))
        return

    data = await state.get_data()
    item_id = data.get('special_item_id')
    qty = data.get('special_qty') or 1

    code = await get_special_dept_code()
    if not code:
        await state.clear()
        await message.answer("🔐 Спец-отдел сейчас закрыт.", reply_markup=await main_menu_kb(uid))
        return

    if await is_special_blocked(uid):
        minutes = await special_dept_block_left_minutes(uid)
        await state.clear()
        await message.answer(
            f"⛔ Ты ввёл код спец-отдела неверно 3 раза. "
            f"Покупки заблокированы ещё на {minutes} мин.",
            reply_markup=await main_menu_kb(uid))
        return

    if text == code:
        await clear_special_blocked(uid)
        await state.clear()
        await _buy_item(_MsgSender(message), item_id, qty, special_verified=True)
        return

    banned = await register_special_fail(uid)
    if banned:
        await state.clear()
        await message.answer(
            "⛔ Неверный код! Ты ввёл его неверно 3 раза — "
            f"покупки в спец-отделе заблокированы на 24 часа.",
            reply_markup=await main_menu_kb(uid))
        return

    fails = await get_special_fails(uid)
    left = max(0, SPECIAL_DEPT_ATTEMPTS_LIMIT - fails)
    await message.answer(
        f"❌ Неверный код. Осталось попыток: {left}.\n"
        "Введи код ещё раз:",
        reply_markup=cancel_keyboard()
    )


class _MsgSender:
    """Обёртка Message как CallbackQuery для повторного использования _buy_item."""

    def __init__(self, message: Message):
        self.message = message
        self.from_user = message.from_user

    async def answer(self, text: str = "", show_alert: bool = False):
        if text:
            await self.message.answer(text)


_BUY_LOCKS: dict = {}
SHOP_LIMITED_MAX_PER_BUY = 5


def _buy_lock(user_id: int) -> asyncio.Lock:
    return _BUY_LOCKS.setdefault(user_id, asyncio.Lock())


async def _buy_item_impl(callback: CallbackQuery, item_id: int, qty: int, special_verified: bool = False):
    """Покупка под блокировкой на пилота: проверка лимита и списание идут строго по одному."""
    async with _buy_lock(callback.from_user.id):
        return await _buy_item_impl_unlocked(callback, item_id, qty, special_verified)


async def _buy_item_impl_unlocked(callback: CallbackQuery, item_id: int, qty: int, special_verified: bool = False):
    user_id = callback.from_user.id
    from database.db import fines_block_text
    blocked = await fines_block_text(user_id)
    if blocked:
        await callback.answer(blocked, show_alert=True)
        return
    item = await get_item(item_id)

    if not item or not item['is_available']:
        await callback.answer("❌ Товар недоступен.", show_alert=True)
        return

    if not await user_has_status_tag(user_id, item['required_status']):
        await callback.answer("❌ Тебе нужен статус, чтобы купить этот товар.", show_alert=True)
        return

    from config import MINE_PICKAXE2_NAME, MINE_PICKAXE2_ACH_LEVEL
    from database.db import get_achievement_level
    if item['name'] == MINE_PICKAXE2_NAME and \
            await get_achievement_level(user_id, "mining") < MINE_PICKAXE2_ACH_LEVEL:
        await callback.answer("❌ Кирка второго ранга — после второго уровня добычи руды "
                              "(достижение «Шахты» 2 ур.).", show_alert=True)
        return

    # Спец-отдел: без подтверждённого кода покупка не проходит (кроме попытки из FSM)
    if not special_verified and item['category'] == "special_dept":
        await callback.answer("🔐 Покупка в спец-отделе только по коду доступа.", show_alert=True)
        return

    if item['stock'] == 0:
        await callback.answer("❌ Товар распродан.", show_alert=True)
        return

    if await recipe_item_already_learned(user_id, item):
        await callback.answer("✅ Этот рецепт уже изучен — покупать его не нужно.", show_alert=True)
        return

    if item['stock'] != -1 and item['stock'] < qty:
        await callback.answer(f"❌ В магазине осталось меньше {qty} шт.", show_alert=True)
        return

    from database.db import shop_limit_status
    from utils.localization import t
    held, limit = await shop_limit_status(callback.from_user.id, item_id)
    if limit and held + qty > limit:
        await callback.answer(t("shop.limit_reached", held=held, limit=limit), show_alert=True)
        return
    if limit:
        if qty > SHOP_LIMITED_MAX_PER_BUY:
            await callback.answer(f"❌ За одну покупку — не больше {SHOP_LIMITED_MAX_PER_BUY} шт.",
                                  show_alert=True)
            return
        from database.db import shop_cooldown_left
        left = await shop_cooldown_left(user_id, item_id)
        if left > 0:
            await callback.answer(f"⏳ Следующую покупку этого товара можно через {left} мин.",
                                  show_alert=True)
            return

    # Расширения жилья нельзя купить, если их некуда ставить
    block_reason = await furniture_block_reason(user_id, item)
    if block_reason:
        await callback.answer(f"❌ {block_reason}", show_alert=True)
        return

    user = await get_user(user_id)
    # Скидка от медалей применяется здесь же, где цена показана в карточке:
    # unit — та же функция, что и в тексте, иначе покажут одно, а снимут другое.
    unit = await shop_price_for(user_id, item['price'], item.get('category'))
    total = unit * qty
    if user['nordmarks'] < total:
        await callback.answer(
            f"❌ Недостаточно. Нужно {total} {plural_nordmark(total)}", show_alert=True
        )
        return

    # Жильё покупается как ПЕРЕЕЗД: показываем подтверждение вместо покупки
    if item['category'] == 'housing':
        await callback.answer()
        await _housing_purchase_confirm(callback, item)
        return

    # Буклет туриста — один на аккаунт: галочки в нём живут с момента покупки, а
    # продажа отключена, поэтому второго экземпляра быть не должно.
    if item['name'] == TOURIST_BOOKLET_NAME:
        existing = await get_inventory_item(user_id, item_id)
        if existing and existing['quantity'] > 0:
            await callback.answer("❌ У тебя уже есть «Буклет туриста» — он один на аккаунт.",
                                  show_alert=True)
            return

    await callback.answer()

    async def _refund_stock():
        if item['stock'] != -1:
            db = await get_db()
            await db.execute("UPDATE items SET stock = stock + ? WHERE id = ?", (qty, item_id))
            await db.commit()

    # Лимит, остаток, деньги и запись в инвентарь — под общим локом с передачей и рынком,
    # иначе параллельная покупка с рынка пройдёт проверку лимита раньше этой записи.
    from database.db import inventory_limit_lock
    async with inventory_limit_lock():
        # Остаток резервируем атомарно (условие в SQL): два покупателя на последнюю
        # единицу не пройдут оба. Если деньги не спишутся — резерв возвращаем.
        if item['stock'] != -1:
            db = await get_db()
            cur = await db.execute(
                "UPDATE items SET stock = stock - ? WHERE id = ? AND stock >= ?",
                (qty, item_id, qty))
            await db.commit()
            if cur.rowcount == 0:
                await callback.message.answer("❌ Товар только что раскупили — осталось меньше, чем ты хочешь.")
                return
        if limit:
            held_now, _ = await shop_limit_status(user_id, item_id)
            if held_now + qty > limit:
                await _refund_stock()
                await callback.message.answer(t("shop.limit_reached", held=held_now, limit=limit))
                return
        if (await get_user(user_id))['nordmarks'] < total:
            await _refund_stock()
            await callback.message.answer(
                f"❌ Недостаточно. Нужно {total} {plural_nordmark(total)}")
            return
        try:
            await remove_nordmarks(user_id, total, "shop_purchase", f"Покупка: {item['name']} x{qty}")
        except Exception:
            await _refund_stock()
            raise
        await add_inventory_item(user_id, item_id, qty, from_shop=True)
    if limit:
        from database.db import mark_shop_cooldown
        await mark_shop_cooldown(user_id, item_id)

    if item['stock'] != -1:
        refreshed = await get_item(item_id)
        if refreshed['stock'] <= 0:
            await update_item(item_id, is_available=0)

    await log_activity(user_id, "shop_purchase", f"Купил «{item['name']}» x{qty} за {total} НМ")
    await add_treasury(total, f"Продажа: {item['name']} x{qty}")

    producer = item['produced_by'] if 'produced_by' in item.keys() else None
    if producer:
        sale_tax = await get_sale_tax_percent()
        tax_amount = int(total * sale_tax / 100)
        seller_pay = total - tax_amount
        await add_nordmarks(
            producer, seller_pay, "shop_payout",
            f"Продажа товара: {item['name']} x{qty} ({sale_tax}% налог)"
        )

    if item['category'] == "library_card" and qty == 1:
        card_type = "silver" if "Серебряный" in item['name'] else "basic"
        await activate_library_card(user_id, card_type)
        await callback.message.answer(
            f"✅ Читательский билет активирован на 30 дней!\n"
            f"📚 Заходи в Библиотеку через Город."
        )
    elif item['category'] == "license":
        from database.db import activate_market_license, get_market_slots_info
        await activate_market_license(user_id)
        info = await get_market_slots_info(user_id)
        await callback.message.answer(
            f"📜 Торговая лицензия активирована!\n\n"
            f"🗓 Действует до {info['license_expires']} (МСК)\n"
            f"📦 Теперь у тебя {info['total_slots']} слота для продажи на рыбном рынке."
        )
    else:
        inv_after = await get_inventory_item(user_id, item_id)
        have = (inv_after['quantity'] if inv_after else qty)
        bought_line = (
            f"✅ Куплено: {item['name']} x{qty} за {total} {plural_nordmark(total)}!\n"
            f"🎒 В инвентаре стало: {have} шт."
        )
        # Покупка из спец-отдела: код вводили отдельным сообщением, карточки нет
        if isinstance(callback, _MsgSender):
            await callback.message.answer(bought_line)
            return
        # Всплывающее окно о покупке — чтобы было видно, что кнопка сработала,
        # и никто не жал повторно «из-за тихой перерисовки карточки».
        await callback.answer(bought_line, show_alert=True)
        card_item = refreshed if item['stock'] != -1 else item
        await _show_item_card(callback.message, card_item, user_id, bought_line=bought_line)


async def _buy_item(callback: CallbackQuery, item_id: int, qty: int, special_verified: bool = False):
    """Покупка с защитой от двойного нажатия «Купить» (двойная покупка кадки/верстака)."""
    user_id = callback.from_user.id
    if user_id in _PURCHASING:
        await callback.answer("⏳ Покупка уже обрабатывается…", show_alert=True)
        return
    _PURCHASING.add(user_id)
    try:
        await _buy_item_impl(callback, item_id, qty, special_verified)
    finally:
        _PURCHASING.discard(user_id)


@router.callback_query(F.data.startswith("fishoffer:"))
async def fish_offer_view(callback: CallbackQuery):
    await callback.answer()
    offer_id = int(callback.data.split(":")[1])
    offer = await get_fish_offer(offer_id)
    if not offer:
        await edit_or_replace(callback.message, "❌ Этот улов уже продан.", None)
        return

    item = await get_item(offer['item_id'])
    tier = fish_weight_tier(offer['weight'])
    sell = fish_sell_price(item['sell_price']) if item else offer['price']
    rem = max(0, offer['remaining_sec'])
    d, rem2 = divmod(rem, 86400)
    h = rem2 // 3600
    fresh_line = f"⏳ Свежесть: {d} дн {h} ч" if d > 0 else f"⏳ Свежесть: {h} ч"

    seller = await get_user(offer['seller_id'])
    seller_name = (f"@{seller['username']}" if seller and seller['username']
                   else f"#{offer['seller_id']}")
    base_price = offer['base_price'] if 'base_price' in offer.keys() else None
    base_line = ""
    if base_price and offer['price'] != base_price:
        diff = offer['price'] - base_price
        sign = "+" if diff > 0 else ""
        base_line = f"\n📊 Рыночная цена: {base_price} НМ ({sign}{diff})"

    text = (
        f"{rarity_emoji(offer['rarity'])} {offer['name']} {rarity_emoji(offer['rarity'])}\n"
        f"Редкость: {rarity_label(offer['rarity'])}\n\n"
        f"⚖️ Вес: {tier['label']}\n"
        f"{fresh_line}\n"
        f"👨‍🏭 Продаёт: {seller_name}\n\n"
        f"💰 Цена: {offer['price']} {plural_nordmark(offer['price'])}"
        f"{base_line}\n"
        f"Срок годности в магазине заморожен — продолжится у покупателя."
    )
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    back_row = [InlineKeyboardButton(text="🔙 Рынок", callback_data="shopcat:market")]
    if offer['seller_id'] == callback.from_user.id:
        # Своё объявление: покупать у себя нельзя, вместо этого — снятие с продажы
        # (слот освобождается, улов возвращается в «Улов» со свежестью, что была).
        text += "\n\n👤 Это твоё объявление — можно снять с продажи."
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔕 Снять с продажи",
                                  callback_data=f"offercancel:fish:{offer['id']}")],
            back_row,
        ])
    else:
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(
                text=f"💰 Купить за {offer['price']} {plural_nordmark(offer['price'])}",
                callback_data=f"fishbuy:{offer['id']}")],
            back_row,
        ])

    photo_id = item['photo_file_id'] if item and 'photo_file_id' in item.keys() else None
    local_photo = None if photo_id else (item_local_photo(offer['name'])
                                         if item else None)
    if photo_id or local_photo:
        from aiogram.types import InputMediaPhoto, FSInputFile
        media = photo_id or FSInputFile(local_photo)
        try:
            if callback.message.photo:
                await callback.message.edit_media(
                    media=InputMediaPhoto(media=media, caption=text), reply_markup=kb)
            else:
                await callback.message.delete()
                await callback.message.answer_photo(photo=media, caption=text, reply_markup=kb)
        except Exception:
            await callback.message.answer_photo(photo=media, caption=text, reply_markup=kb)
    else:
        await edit_or_replace(callback.message, text, kb)


@router.callback_query(F.data.startswith("fishbuy:"))
async def fish_buy(callback: CallbackQuery):
    await callback.answer()
    user_id = callback.from_user.id
    from database.db import fines_block_text
    blocked = await fines_block_text(user_id)
    if blocked:
        await callback.message.answer(blocked)
        return
    offer_id = int(callback.data.split(":")[1])
    offer = await get_fish_offer(offer_id)
    if not offer:
        await edit_or_replace(callback.message, "❌ Этот улов уже продан.", None)
        return
    if offer['seller_id'] == user_id:
        await callback.answer("❌ Это твой собственный улов — сними его с продажи кнопкой "
                              "«🔕 Снять с продажи».", show_alert=True)
        return

    from database.db import inventory_limit_lock, claim_fish_offer, restore_fish_offer
    price = offer['price']
    now = int(time.time())
    # Покупка улова попадает в «Улов», а не в инвентарь. Рыба продолжает портиться
    # у покупателя (в магазине срок был заморожен), находки-ресурсы не портятся.
    bought_item = await get_item(offer['item_id'])
    kind = "fish" if (bought_item and bought_item.get('category') == 'fishing') else "resource"
    remaining = offer.get('remaining_sec')
    expires_at = str(now + max(1, int(remaining))) if kind == "fish" and remaining else None
    # Лот забираем атомарно до списания денег: второй покупатель и продавец, снимающий
    # объявление, получают «уже продан» и деньги не двигаются. Всё под общим локом с покупками.
    async with inventory_limit_lock():
        if not await get_fish_offer(offer_id):
            await edit_or_replace(callback.message, "❌ Этот улов уже продан.", None)
            return
        user = await get_user(user_id)
        if user['nordmarks'] < price:
            await callback.message.answer(
                f"❌ Недостаточно. Нужно {price} {plural_nordmark(price)}")
            return
        if not await claim_fish_offer(offer_id):
            await edit_or_replace(callback.message, "❌ Этот улов уже продан.", None)
            return
        await remove_nordmarks(user_id, price, "shop_purchase",
                               f"Покупка улова: {offer['name']}")
        try:
            await add_fish_catch(user_id, offer['item_id'], offer['weight'] or 1, kind=kind,
                                 expires_at=expires_at)
        except Exception:
            await add_nordmarks(user_id, price, "shop_refund",
                                f"Возврат: улов не выдан ({offer['name']})")
            await restore_fish_offer(offer)
            raise
        from database.db import log_item_transfer
        await log_item_transfer(offer['seller_id'], user_id, offer['item_id'], 1, 0,
                                "fish_market_buy")

    sale_tax = await get_sale_tax_percent()
    tax_amount = int(price * sale_tax / 100)
    seller_pay = price - tax_amount
    await add_nordmarks(offer['seller_id'], seller_pay, "shop_payout",
                        f"Продажа улова: {offer['name']} ({sale_tax}% налог)")
    await add_treasury(tax_amount, f"Налог: {offer['name']}")
    await bump_achievement(offer['seller_id'], "trader", 1)

    await log_activity(user_id, "shop_purchase",
                       f"Купил улов «{offer['name']}» за {price} НМ")
    await log_activity(offer['seller_id'], "shop_sale",
                       f"Продан улов «{offer['name']}» за {price} НМ")
    if kind == "fish":
        restock_line = "⏳ Срок годности продолжился — храни в прохладном месте."
    else:
        restock_line = "🧺 Находка добавлена в «Улов» — не портится."
    await callback.message.answer(
        f"✅ Куплено: {offer['name']} за {price} {plural_nordmark(price)}!\n"
        f"🎒 Улов записан в «Улов».\n{restock_line}"
    )


@router.callback_query(F.data.startswith("itemoffer:"))
async def item_offer_view(callback: CallbackQuery):
    await callback.answer()
    offer_id = int(callback.data.split(":")[1])
    offer = await get_item_offer(offer_id)
    if not offer:
        await edit_or_replace(callback.message, "❌ Этот предмет уже продан.", None)
        return

    item = await get_item(offer['item_id'])
    seller = await get_user(offer['seller_id'])
    seller_name = (f"@{seller['username']}" if seller and seller['username']
                   else f"#{offer['seller_id']}")
    text = (
        f"{rarity_emoji(offer['rarity'])} {offer['name']} {rarity_emoji(offer['rarity'])}\n"
        f"Редкость: {rarity_label(offer['rarity'])}\n\n"
    )
    dots = []
    if item:
        if item['damage']:
            dots.append(f"⚔️ Урон: {item['damage']}")
        if item['armor']:
            dots.append(f"🛡 Броня: {item['armor']}")
        if item['heal']:
            dots.append(f"💚 Лечение: {item['heal']}")
        if item['description']:
            dots.append(f"📝 {item['description']}")
    if dots:
        text += " • ".join(dots) + "\n\n"
    text += (
        f"👨‍🏭 Продаёт: {seller_name}\n"
        f"📊 База (скупщик): {offer['sell_price'] or 0} НМ\n\n"
        f"💰 Цена: {offer['price']} {plural_nordmark(offer['price'])}"
    )
    if offer['seller_id'] == callback.from_user.id:
        text += "\n\n👤 Это твоё объявление — можно снять с продажи."
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="🔕 Снять с продажи",
                                  callback_data=f"offercancel:item:{offer['id']}")],
            [InlineKeyboardButton(text="🔙 Рынок", callback_data="shopcat:market")],
        ])
    else:
        kb = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(
                text=f"💰 Купить за {offer['price']} {plural_nordmark(offer['price'])}",
                callback_data=f"itembuy:{offer['id']}")],
            [InlineKeyboardButton(text="🔙 Рынок", callback_data="shopcat:market")],
        ])

    photo_id = item['photo_file_id'] if item and 'photo_file_id' in item.keys() else None
    local_photo = None if photo_id else (item_local_photo(offer['name'])
                                         if item else None)
    if photo_id or local_photo:
        from aiogram.types import InputMediaPhoto, FSInputFile
        media = photo_id or FSInputFile(local_photo)
        try:
            if callback.message.photo:
                await callback.message.edit_media(
                    media=InputMediaPhoto(media=media, caption=text), reply_markup=kb)
            else:
                await callback.message.delete()
                await callback.message.answer_photo(photo=media, caption=text, reply_markup=kb)
        except Exception:
            await callback.message.answer_photo(photo=media, caption=text, reply_markup=kb)
    else:
        await edit_or_replace(callback.message, text, kb)


@router.callback_query(F.data.startswith("itembuy:"))
async def item_buy(callback: CallbackQuery):
    await callback.answer()
    user_id = callback.from_user.id
    from database.db import fines_block_text
    blocked = await fines_block_text(user_id)
    if blocked:
        await callback.message.answer(blocked)
        return
    offer_id = int(callback.data.split(":")[1])
    offer = await get_item_offer(offer_id)
    if not offer:
        await edit_or_replace(callback.message, "❌ Этот предмет уже продан.", None)
        return
    if offer['seller_id'] == user_id:
        await callback.answer("❌ Это твоё собственное объявление — сними его кнопкой "
                              "«🔕 Снять с продажи».", show_alert=True)
        return

    from database.db import shop_limit_refusal, inventory_limit_lock, claim_item_offer
    price = offer['price']
    lot_shop = int(offer['shop_qty'] or 0)
    lot_qty = int(offer['qty'] or 1)
    # Проверка объявления, лимита и денег, снятие денег, забор лота и выдача предмета — одним
    # куском под локом: два покупателя не смогут оба забрать один лот.
    async with inventory_limit_lock():
        if not await get_item_offer(offer_id):
            await edit_or_replace(callback.message, "❌ Этот предмет уже продан.", None)
            return
        user = await get_user(user_id)
        if user['nordmarks'] < price:
            await callback.message.answer(
                f"❌ Недостаточно. Нужно {price} {plural_nordmark(price)}")
            return
        refusal = await shop_limit_refusal(user_id, offer['item_id'], lot_shop, key="shop.market.shop_limit")
        if refusal:
            await callback.message.answer(refusal)
            return
        await remove_nordmarks(user_id, price, "shop_purchase",
                               f"Покупка с рынка: {offer['name']}")
        if not await claim_item_offer(offer_id):
            await add_nordmarks(user_id, price, "shop_refund",
                                f"Возврат: лот с рынка уже забрали ({offer['name']})")
            await edit_or_replace(callback.message, "❌ Этот предмет уже продан.", None)
            return
        await add_inventory_item(user_id, offer['item_id'], lot_qty, shop_units=lot_shop)
        from database.db import log_item_transfer
        await log_item_transfer(offer['seller_id'], user_id, offer['item_id'], lot_qty,
                                lot_shop, "market_buy")

    sale_tax = await get_sale_tax_percent()
    tax_amount = int(price * sale_tax / 100)
    seller_pay = price - tax_amount
    await add_nordmarks(offer['seller_id'], seller_pay, "shop_payout",
                        f"Продажа с рынка: {offer['name']} ({sale_tax}% налог)")
    await add_treasury(tax_amount, f"Налог: {offer['name']}")
    await bump_achievement(offer['seller_id'], "trader", 1)

    await log_activity(user_id, "shop_purchase",
                       f"Купил с рынка «{offer['name']}» за {price} НМ")
    await log_activity(offer['seller_id'], "shop_sale",
                       f"Продан с рынка «{offer['name']}» за {price} НМ")
    await callback.message.answer(
        f"✅ Куплено: {offer['name']}{f' ×{lot_qty}' if lot_qty > 1 else ''} за {price} {plural_nordmark(price)}!\n"
        f"🎒 Предмет уже в твоём инвентаре."
    )


# ───────── Рынок: снятие своего объявления с продажи ─────────

@router.callback_query(F.data.startswith("offercancel:fish:"))
async def fish_offer_cancel(callback: CallbackQuery):
    await _cancel_offer(callback, "fish", int(callback.data.rsplit(":", 1)[1]))


@router.callback_query(F.data.startswith("offercancel:item:"))
async def item_offer_cancel(callback: CallbackQuery):
    await _cancel_offer(callback, "item", int(callback.data.rsplit(":", 1)[1]))


async def _cancel_offer(callback: CallbackQuery, kind: str, offer_id: int):
    """Снятие своего объявления: товар возвращается владельцу, слот освобождается.

    Обычный предмет уходит обратно в инвентарь, улов — в «Улов» с той же
    заморозкой свежести, что была на витрине (как у покупателя). Чужие
    объявления снять нельзя.
    """
    user_id = callback.from_user.id
    offer = await get_fish_offer(offer_id) if kind == "fish" else await get_item_offer(offer_id)
    if not offer:
        await callback.answer("❌ Объявления уже нет — его купили или сняли.",
                              show_alert=True)
        return
    if offer['seller_id'] != user_id:
        await callback.answer("❌ Снять с продажи можно только своё объявление.",
                              show_alert=True)
        return

    item = await get_item(offer['item_id'])
    name = item['name'] if item else f"предмет #{offer['item_id']}"
    rows = []

    from database.db import claim_item_offer, claim_fish_offer
    if kind == "item":
        if not await claim_item_offer(offer_id):
            await callback.answer("❌ Объявления уже нет — его купили или сняли.",
                                  show_alert=True)
            return
        await add_inventory_item(user_id, offer['item_id'], int(offer['qty'] or 1),
                                 shop_units=int(offer['shop_qty'] or 0))
        from database.db import log_item_transfer
        await log_item_transfer(user_id, user_id, offer['item_id'], int(offer['qty'] or 1),
                                int(offer['shop_qty'] or 0), "market_cancel")
        back_line = "🎒 Предмет вернулся в инвентарь."
        rows.append([InlineKeyboardButton(
            text="🎒 Посмотреть предмет", callback_data=f"invitem:{offer['item_id']}")])
    else:
        if not await claim_fish_offer(offer_id):
            await callback.answer("❌ Объявления уже нет — его купили или сняли.",
                                  show_alert=True)
            return
        rem = max(1, int(offer['remaining_sec'] or 1))
        is_fish = bool(item) and item.get('category') == 'fishing'
        expires_at = str(int(time.time()) + rem) if is_fish else None
        await add_fish_catch(user_id, offer['item_id'], offer['weight'] or 1,
                             kind="fish" if is_fish else "resource",
                             expires_at=expires_at)
        from database.db import log_item_transfer
        await log_item_transfer(user_id, user_id, offer['item_id'], 1, 0, "market_cancel")
        if is_fish:
            back_line = "🎒 Рыба вернулась в инвентарь — свежесть продолжается."
            rows.append([InlineKeyboardButton(
                text="🎒 Посмотреть предмет", callback_data=f"invitem:{offer['item_id']}")])
        else:
            back_line = "🧺 Улов вернулся в «Улов» — свежесть продолжается."
            rows.append([InlineKeyboardButton(
                text="🧺 Посмотреть улов",
                callback_data=f"fishcatch:{offer['item_id']}:{offer['weight'] or 1}")])

    rows.append([InlineKeyboardButton(text="🏪 Рынок", callback_data="shopcat:market")])
    await log_activity(user_id, "market_cancel",
                       f"Снял с рынка «{name}» за {offer['price']} НМ")
    await callback.answer("🔕 Снят с продажи")
    await edit_or_replace(
        callback.message,
        f"🔕 «{name}» снят с продажы.\n\n"
        f"{back_line}\n"
        f"💳 Нордмарки за покупку не придут — товар снова твой.",
        InlineKeyboardMarkup(inline_keyboard=rows))


async def decrement_stock(item_id: int):
    item = await get_item(item_id)
    if item and item['stock'] != -1 and item['stock'] > 0:
        db = await get_db()
        await db.execute(
            "UPDATE items SET stock = stock - 1 WHERE id = ? AND stock >= 1", (item_id,))
        await db.commit()


# ───────── жильё: покупка = переезд с подтверждением ─────────

async def _housing_purchase_confirm(callback: CallbackQuery, item):
    """Экран подтверждения: покупка жилья сразу переселяет и заменяет текущее."""
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    item = dict(item)
    h = await get_player_housing(callback.from_user.id)
    current_name = HOUSING_TYPES[h['housing_type']]['name'] if h else '—'
    price = await shop_price_for(callback.from_user.id, item['price'], item.get('category'))
    price_line = f"• Стоимость: {price} {plural_nordmark(price)}"
    if price < item['price']:
        price_line += f" (было {item['price']}, скидка от медали)"
    text = (
        f"{rarity_emoji(item['rarity'])} {item['name']}\n\n"
        f"⚠️ Это жильё покупается сразу как ПЕРЕЕЗД:\n"
        f"• Текущее жильё «{current_name}» будет заменено.\n"
        f"• Вся установленная мебель вернётся в инвентарь.\n"
        f"{price_line}\n\n"
        f"Подтверждаешь переезд?"
    )
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Да, переезжаем", callback_data=f"buy_housing:{item['id']}")],
        [InlineKeyboardButton(text="❌ Отмена", callback_data=f"buy_housing_cancel:{item['id']}")],
    ])
    local_photo = None
    htype = item.get('housing_type') or HOUSING_ITEM_BY_NAME.get(item.get('name'))
    if htype:
        local_photo = _housing_photo(htype)
    if local_photo and os.path.isfile(local_photo):
        from aiogram.types import FSInputFile
        await callback.message.answer_photo(photo=FSInputFile(local_photo), caption=text,
                                            reply_markup=kb)
    else:
        await callback.message.answer(text, reply_markup=kb)


@router.callback_query(F.data.startswith("buy_housing_cancel:"))
async def buy_housing_cancel(callback: CallbackQuery):
    await callback.answer()
    try:
        await callback.message.delete()
    except Exception:
        pass


@router.callback_query(F.data.startswith("buy_housing:"))
async def buy_housing_confirm(callback: CallbackQuery):
    await callback.answer()
    uid = callback.from_user.id
    from database.db import fines_block_text
    blocked = await fines_block_text(uid)
    if blocked:
        await callback.message.answer(blocked)
        return
    item_id = int(callback.data.split(":")[1])
    item = await get_item(item_id)
    if not item or item['category'] != 'housing':
        return

    if not await user_has_status_tag(uid, item['required_status']):
        await callback.answer("❌ Тебе нужен статус, чтобы купить этот товар.", show_alert=True)
        return
    if item['stock'] == 0 or (item['stock'] != -1 and item['stock'] < 1):
        await callback.answer("❌ Товар распродан.", show_alert=True)
        return

    h = await get_player_housing(uid)
    current_idx = HOUSING_ORDER.index(h['housing_type']) if h and h['housing_type'] in HOUSING_ORDER else -1
    target = item.get('housing_type') or HOUSING_ITEM_BY_NAME.get(item['name'])
    if not target or target not in HOUSING_ORDER:
        return
    if HOUSING_ORDER.index(target) <= current_idx:
        await callback.answer("❌ У тебя уже есть такое жильё или лучше.", show_alert=True)
        return

    user = await get_user(uid)
    # Жильё покупается отдельным обработчиком, но скидка от медали действует и здесь.
    total = await shop_price_for(uid, item['price'], item.get('category'))
    if user['nordmarks'] < total:
        await callback.answer(
            f"❌ Недостаточно. Нужно {total} {plural_nordmark(total)}", show_alert=True
        )
        return

    # Списываем деньги
    await remove_nordmarks(uid, total, "shop_purchase", f"Покупка: {item['name']} (переезд)")
    await add_treasury(total, f"Продажа: {item['name']}")

    # Вся текущая мебель возвращается в инвентарь (кроме встроенной)
    slots = await get_housing_slots(uid)
    plant_saved = False
    for i, s in slots.items():
        et, lvl = s.get("expansion_type"), s.get("expansion_level", 1)
        await set_housing_slot(uid, i, None)
        if s.get("embedded"):
            continue
        fname = FURNITURE_BY_EXPANSION.get((et, lvl))
        if fname:
            fi = await get_item_by_name(fname)
            if fi:
                await add_inventory_item(uid, fi["id"], 1)
                # Кадка с растением: сохраняем plant_data в инвентарь (прогресс замораживается),
                # чтобы в новом доме рост продолжился, а не начался заново.
                if et == "plant_pot":
                    try:
                        pdata = json.loads(s.get("plant_data") or "{}")
                    except Exception:
                        pdata = {}
                    if pdata.get("seed"):
                        pdata["stowed_at"] = time.time()
                        await set_inventory_plant_data(uid, fi["id"], pdata)
                        plant_saved = True

    # Переезд
    await set_player_housing(uid, target, housing_label=item['name'],
                             housing_slots=item.get('housing_slots'))
    if target == "studio":
        await set_housing_slot(uid, 0, "kitchen", 1, embedded=True)

    # Остаток на складе
    if item['stock'] != -1:
        db = await get_db()
        await db.execute(
            "UPDATE items SET stock = stock - 1 WHERE id = ? AND stock >= 1", (item_id,))
        await db.commit()
        refreshed = await get_item(item_id)
        if refreshed['stock'] <= 0:
            await update_item(item_id, is_available=0)

    await log_activity(uid, "housing_move", target)
    await log_activity(uid, "shop_purchase",
                       f"Купил «{item['name']}» за {total} НМ (переезд)")

    await callback.answer(
        f"🎉 Переезд в «{HOUSING_TYPES[target]['name']}» завершён!"
        + ("\n\n🌱 Кадка с растением сохранена в инвентаре — прогресс заморожен." if plant_saved else ""),
        show_alert=True
    )
    await housing_menu(callback)
