"""Инвентарь: просмотр, использование расходников, продажа и передача предметов."""

import time

from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, FSInputFile
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

from database.db import (
    get_inventory, get_item, process_item_use, remove_inventory_item,
    pay_player_from_treasury, get_treasury_balance, get_user, get_inventory_item,
    get_inventory_expiry, get_all_users, add_treasury, remove_nordmarks,
    add_inventory_item, update_item, get_db,
    get_equipment, set_equipment_slot, clear_equipment_slot, log_activity, log_sale,
    get_fish_catches, take_fish_catch, sell_one_fish_catch, get_active_run,
    process_food_expiry, add_fish_offer, add_fish_catch, RAW_FISH_SHELF_SEC,
    place_item_offer,
    fish_sale_daily_left, add_fish_sale_amount, fish_sold_today, fish_treasury_left, is_water_fish_name, fish_inventory_to_catch,
    sale_bucket, sale_limit, sale_left, add_sale_amount,
    fish_kind_sold_today, mark_fish_kind_sold,
    is_forest_mushroom, forest_sale_daily_left, add_forest_sale_amount,
    get_market_slots_info,
    item_fits_slot, item_is_battle_consumable, ARMOR_SLOTS, EQUIPMENT_SLOT_LABELS, EQUIPMENT_LOCKED_SLOTS,
    get_award_bonus, get_player_weapon_damage, get_player_armor,
    get_player_armor_with_bonus, get_player_dodge, get_equipped_weapon,
    get_player_crit_chance, get_pilot_crit_chance,
    user_is_tourist, UNTRANSFERABLE_ITEMS,
    bump_achievement, add_city_storage, message_block_applies, recipe_unit_sell_value,
)
from utils.helpers import (
    rarity_emoji, rarity_label, plural_nordmark, is_main_menu_text,
    item_local_photo, fish_weight_tier, fish_sell_price, edit_or_replace,
    row_get,
)
from keyboards.keyboards import cancel_keyboard, main_menu_kb
from utils.permissions import log_action
from config import (TOURIST_BOOKLET_NAME, PASSPORT_CATEGORY, POISON_BOTTLE_NAME,
                    WEAPON_POISON_CHANCE, WEAPON_POISON_DMG, WEAPON_POISON_FIGHTS)
from utils.localization import t

router = Router()


class TransferItem(StatesGroup):
    target = State()
    amount = State()
    message = State()


async def find_user(text: str):
    text = text.strip().lstrip("@")
    if text.isdigit():
        return await get_user(int(text))
    users = await get_all_users()
    for u in users:
        if u['username'] and u['username'].lower() == text.lower():
            return u
    return None


def _fish_groups(catches):
    """Уловы (рыба и находки), сгруппированные по (предмет, вес) с подсчётом."""
    from collections import OrderedDict
    groups = OrderedDict()
    for c in catches:
        key = (c['item_id'], c['weight'])
        kind = c.get('kind', 'fish') or 'fish'
        if key not in groups:
            groups[key] = {"count": 0, "name": c['name'], "rarity": c['rarity'], "kind": kind}
        groups[key]["kind"] = kind
        groups[key]["count"] += 1
    return groups


# Порядок категорий в подменю инвентаря (как каталог магазина)
INV_CATEGORIES = [
    "weapon", "equipment", "consumable",     "resource", "seeds",
    "fishing", "mining", "housing", "furniture", "special", "souvenirs",
    "library_card", "building", "recipes", "documents",
]
FISH_ALL_KEY = "__fish__"

# Расходники, которые нельзя «употребить» из меню предмета (ингредиенты).
NOT_EDIBLE_ITEMS = {"Соль"}


def inv_categories_markup(items, catches):
    """Подменю категорий: сколько предметов в каждой + улов."""
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    from utils.helpers import category_label
    counts = {}
    for it in items:
        counts[it['category']] = counts.get(it['category'], 0) + (it['quantity'] or 1)
    fish_total = sum(g["count"] for g in _fish_groups(catches or []).values())
    if fish_total > 0:
        counts[FISH_ALL_KEY] = fish_total

    rows = []
    rows.append([InlineKeyboardButton(text=f"🛡️ {t('inv.gear')}", callback_data="inventory:eq")])
    for cat in INV_CATEGORIES:
        if cat not in counts or counts[cat] <= 0:
            continue
        label = category_label(cat)
        emoji = {"weapon": "⚔️", "equipment": "👕", "consumable": "🧪",
                 "resource": "⛏️", "seeds": "🌱", "fishing": "🎣",
                 "housing": "🏠", "furniture": "🪑", "special": "💎",
                 "souvenirs": "🏺", "library_card": "📚", "building": "🏗️",
                 "recipes": "📜", "documents": "📄"}.get(cat, "📦")
        rows.append([InlineKeyboardButton(
            text=f"{emoji} {label} — {counts[cat]}",
            callback_data=f"inventory:cat:{cat}")])
    if FISH_ALL_KEY in counts:
        rows.append([InlineKeyboardButton(
            text=f"🐟 {t('inv.catch')} — {counts[FISH_ALL_KEY]}",
            callback_data=f"inventory:cat:{FISH_ALL_KEY}")])
    rows.append([InlineKeyboardButton(text="🔙 В меню", callback_data="back:main")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


def inv_stock_label(qty, shop_qty=0, limit=0) -> str:
    """«×4» или «×4 · 🛠2 / 🛒2 · лим. 2/2»: 🛠 добытое/скрафченное, 🛒 купленное в магазине.

    Разбивку показываем, если есть купленное или задан лимит на руках."""
    qty = int(qty or 0)
    shop = min(int(shop_qty or 0), qty)
    limit = int(limit or 0)
    if not shop and not limit:
        return f"×{qty}"
    label = f"×{qty} · 🛠{qty - shop} / 🛒{shop}"
    if limit:
        label += f" · лим. {shop}/{limit}"
    return label


def _inv_val(row, key, default=0):
    return row[key] if key in row.keys() and row[key] is not None else default


def inv_list_markup(items, catches=None, back_cb: str = "back:main", back_label: str = "🔙 В меню"):
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    buttons = []
    for it in items:
        emoji = rarity_emoji(it['rarity'])
        label = inv_stock_label(it['quantity'], _inv_val(it, 'shop_qty'), _inv_val(it, 'shop_limit'))
        buttons.append([InlineKeyboardButton(
            text=f"{emoji} {it['name']} {label}",
            callback_data=f"invitem:{it['id']}"
        )])
    for key, g in _fish_groups(catches or []).items():
        item_id, weight = key
        emoji = rarity_emoji(g['rarity'])
        if g['kind'] == 'resource':
            text = f"{emoji} {g['name']} x{g['count']}"
        else:
            tier = fish_weight_tier(weight)
            text = f"{emoji} {g['name']} — {tier['label']} x{g['count']}"
        buttons.append([InlineKeyboardButton(text=text, callback_data=f"fishcatch:{item_id}:{weight}")])
    buttons.append([InlineKeyboardButton(text=back_label, callback_data=back_cb)])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


def inv_item_markup(item_id: int, category: str, can_use: bool = False, is_equipped: bool = False,
                    equip_slot: str = None, potion_slots: list = None, sellable: bool = True,
                    qty: int = 1, occupied: dict = None, market_ok: bool = False,
                    transferable: bool = True, poison_bottle: bool = False):
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    buttons = []
    if can_use:
        buttons.append([InlineKeyboardButton(text="✅ Использовать", callback_data=f"inv_use:{item_id}")])
    if poison_bottle:
        buttons.append([InlineKeyboardButton(text="🧪 Нанести на оружие", callback_data=f"inv_poison:{item_id}")])
    if category == 'consumable' and potion_slots is not None:
        occupied = occupied or {}
        slot_row = []
        if 1 in potion_slots:
            slot_row.append(InlineKeyboardButton(text="⚗️ Слот 1 ✓", callback_data=f"inv_unslot:potion1"))
        else:
            occ = occupied.get('potion1')
            label = f"⚗️ В слот 1 (замен. «{occ}»)" if occ else "⚗️ В слот 1"
            slot_row.append(InlineKeyboardButton(text=label, callback_data=f"inv_slot:{item_id}:1"))
        if 2 in potion_slots:
            slot_row.append(InlineKeyboardButton(text="⚗️ Слот 2 ✓", callback_data=f"inv_unslot:potion2"))
        else:
            occ = occupied.get('potion2')
            label = f"⚗️ В слот 2 (замен. «{occ}»)" if occ else "⚗️ В слот 2"
            slot_row.append(InlineKeyboardButton(text=label, callback_data=f"inv_slot:{item_id}:2"))
        buttons.append(slot_row)
    if equip_slot:
        if is_equipped:
            buttons.append([InlineKeyboardButton(text="✖️ Снять с себя", callback_data=f"inv_unequip:{item_id}")])
        else:
            buttons.append([InlineKeyboardButton(text="⚔️ Экипировать", callback_data=f"inv_equip:{item_id}")])
    if sellable:
        if qty > 1:
            buttons.append([
                InlineKeyboardButton(text="💵 Продать 1", callback_data=f"inv_sell:{item_id}"),
                InlineKeyboardButton(text=f"💵 Продать всё ({qty})", callback_data=f"inv_sellall:{item_id}"),
            ])
            if qty > 3:
                buttons[-1].append(
                    InlineKeyboardButton(text="💵 Оставить 1", callback_data=f"inv_sell_keep1:{item_id}")
                )
        else:
            buttons.append([InlineKeyboardButton(text="💵 Продать", callback_data=f"inv_sell:{item_id}")])
    if market_ok:
        buttons.append([InlineKeyboardButton(text="🏪 На рынок", callback_data=f"itemmarket:{item_id}")])
    if transferable:
        buttons.append([InlineKeyboardButton(text="📤 Передать", callback_data=f"inv_transfer:{item_id}")])
    buttons.append([InlineKeyboardButton(text="🔙 В категорию", callback_data=f"inventory:cat:{category}")])
    buttons.append([InlineKeyboardButton(text="🔙 К списку категорий", callback_data="inventory:list")])
    return InlineKeyboardMarkup(inline_keyboard=buttons)


# ── Снаряжение: вкладка со слотами и списком подходящего из инвентаря ──

_ARMOR_SLOT_EMOJI = {"head": "🪖", "body": "🦺", "hands": "🧤", "legs": "🥾", "pants": "👖"}


def _slot_emoji(slot: str) -> str:
    if slot == 'weapon':
        return '⚔️'
    if slot == 'smoke':
        return '💨'
    if slot == 'duel':
        return '🥊'
    if slot == 'talisman':
        return '🧿'
    if slot == 'clan_cape':
        return '🦸'
    if slot in _ARMOR_SLOT_EMOJI:
        return _ARMOR_SLOT_EMOJI[slot]
    return '⚗️'


def _slot_extra(item, slot: str) -> str:
    if slot == 'weapon' and item['damage']:
        return f" ({item['damage']} ур.)"
    if slot == 'duel' and item['damage']:
        return f" ({item['damage']} ур. на арене)"
    if slot in ARMOR_SLOTS and item['armor']:
        return f" ({item['armor']} защ.)"
    return ""


async def _combat_stats(user_id: int) -> dict:
    """Сводка боевых характеристик: атака, защита, уклонение + их источники.

    Учитывает снаряженное оружие и броню, суммарные бонусы наград (%) и
    активные состояния (множители атаки/уклонения). Пересчитывается при каждом
    рендере вкладки «Снаряжение», поэтому живёт вместе с одеванием/снятием.
    """
    from utils.states import get_state_info, combat_multipliers

    weapon = await get_equipped_weapon(user_id)
    weapon_damage = int(weapon['damage'] or 0) if weapon else 0
    award = await get_award_bonus(user_id)

    info = await get_state_info(user_id)
    mults = combat_multipliers(info['names'])
    am = mults.get('attack_mult', 1.0)
    dm = mults.get('dodge_mult', 1.0)

    attack = weapon_damage if weapon_damage else 0
    attack_bonus = award['attack']
    defense_bonus = award['defense']
    dodge_bonus = award['dodge']
    hp_bonus = award['hp']
    crit_bonus = int(award.get('crit') or 0)

    # Итоговая сила атаки: базовый урон + % наград + штраф состояний.
    total_attack = int(round(attack * (1 + attack_bonus / 100.0) * am)) if attack else 0
    # Итоговая защита уже учитывает % наград.
    base_armor = await get_player_armor(user_id)
    total_armor = await get_player_armor_with_bonus(user_id)
    # Итоговое уклонение уже включает базу 3% и бонус наград, × множитель состояний.
    total_dodge = await get_player_dodge(user_id, dm)
    # Критический удар: базовый шанс по званию + снаряжение + награды.
    total_crit = await get_player_crit_chance(user_id)
    base_crit = await get_pilot_crit_chance(user_id)

    weapon_effect = None
    weapon_effect2 = None
    if weapon:
        eff = weapon['weapon_effect'] if 'weapon_effect' in weapon.keys() else None
        if eff:
            weapon_effect = {
                "key": eff,
                "chance": int(weapon['weapon_effect_chance'] or 0),
                "dmg": int(weapon['weapon_effect_dmg'] or 0),
            }
        eff2 = weapon['weapon_effect2'] if 'weapon_effect2' in weapon.keys() else None
        if eff2:
            weapon_effect2 = {
                "key": eff2,
                "chance": int(weapon['weapon_effect2_chance'] or 0),
                "dmg": int(weapon['weapon_effect2_dmg'] or 0),
            }

    return {
        "attack": total_attack,
        "weapon_damage": attack,
        "attack_bonus": attack_bonus,
        "attack_mult": am,
        "base_armor": base_armor,
        "armor": total_armor,
        "defense_bonus": defense_bonus,
        "dodge": total_dodge,
        "dodge_bonus": dodge_bonus,
        "dodge_mult": dm,
        "hp_bonus": hp_bonus,
        "crit_bonus": crit_bonus,
        "base_crit": base_crit,
        "total_crit": total_crit,
        "weapon_effect": weapon_effect,
        "weapon_effect2": weapon_effect2,
        "states": info['states'],
    }


def _fmt_percent_bonus(value: int) -> str:
    """'награды +10%' или '' если бонуса нет."""
    return f"награды +{value}%" if value else ""


async def _combat_summary_lines(user_id: int) -> list:
    """Строки блока «БОЕВЫЕ ХАРАКТЕРИСТИКИ» для вкладки снаряжения."""
    s = await _combat_stats(user_id)
    lines = ["⚡ БОЕВЫЕ ХАРАКТЕРИСТИКИ"]

    atk_src = []
    if s["weapon_damage"]:
        atk_src.append(f"оружие {s['weapon_damage']}")
    if s["attack_bonus"]:
        atk_src.append(f"награды +{s['attack_bonus']}%")
    if s["attack_mult"] != 1.0:
        atk_src.append(f"состояние ×{s['attack_mult']:g}")
    atk_line = f"⚔️ Атака: {s['attack']}"
    if atk_src:
        atk_line += f" ({', '.join(atk_src)})"
    lines.append(atk_line)

    labels = {
        "poison": "☠️ отравление",
        "bleed": "🩸 кровотечение",
        "frostbite": "🧊 обморожение",
        "stun": "💫 оглушение",
        "electric": "⚡ электричество",
    }
    for weff in (s.get("weapon_effect"), s.get("weapon_effect2")):
        if not weff:
            continue
        label = labels.get(weff["key"], weff["key"])
        if weff["key"] == "stun":
            lines.append(f"   ⚔️ Эффект: {label} — −{weff['dmg']}% точности врага (2 хода)")
        elif weff["key"] == "electric":
            from config import ELECTRIC_DODGE_DOWN
            lines.append(f"   ⚔️ Эффект: {label} — {weff['chance']}% шанс, −{weff['dmg']}% точности врага, "
                         f"уворот врага −{ELECTRIC_DODGE_DOWN}% (2 хода)")
        else:
            lines.append(f"   ⚔️ Эффект: {label} — {weff['chance']}% шанс, −{weff['dmg']} HP/ход")

    def_src = []
    if s["base_armor"]:
        def_src.append(f"броня {s['base_armor']}")
    if s["defense_bonus"]:
        def_src.append(f"награды +{s['defense_bonus']}%")
    def_line = f"🛡️ Защита: {s['armor']}"
    if def_src:
        def_line += f" ({', '.join(def_src)})"
    lines.append(def_line)

    # Показываем шаг с дробными процентами: 1.5% у пилота 2 класса — это
    # реальное значение, и «1%» смотрелось бы как ошибка округления.
    def _fmt_chance(value):
        return f"{value:.1f}".rstrip("0").rstrip(".")

    crit_src = []
    if s["base_crit"]:
        crit_src.append(f"звание {_fmt_chance(s['base_crit'])}%")
    if s["crit_bonus"]:
        crit_src.append(f"награды +{s['crit_bonus']}%")
    if _fmt_chance(s["total_crit"]) != _fmt_chance(s["base_crit"]) and not s["crit_bonus"]:
        crit_src.append("снаряжение")
    crit_line = f"💥 Крит: {_fmt_chance(s['total_crit'])}%"
    if crit_src:
        crit_line += f" ({', '.join(crit_src)})"
    lines.append(crit_line)

    dodge_src = []
    if s["dodge_bonus"]:
        dodge_src.append(f"награды +{s['dodge_bonus']}%")
    if s["dodge_mult"] != 1.0:
        dodge_src.append(f"состояние ×{s['dodge_mult']:g}")
    dodge_line = f"💨 Уклонение: {s['dodge']}%"
    if dodge_src:
        dodge_line += f" ({', '.join(dodge_src)})"
    if s["hp_bonus"]:
        dodge_line += f"  ·  ❤️ Бонус HP: +{s['hp_bonus']}"
    lines.append(dodge_line)

    state_parts = []
    for st in s["states"]:
        if not st["conf"].get("hint"):
            continue
        mods = []
        if st["conf"].get("attack_mult"):
            mods.append(f"атака ×{st['conf']['attack_mult']:g}")
        if st["conf"].get("dodge_mult"):
            mods.append(f"уклонение ×{st['conf']['dodge_mult']:g}")
        tail = f" ({', '.join(mods)})" if mods else ""
        state_parts.append(f"{st['emoji']} {st['title']}{tail}")
    if state_parts:
        lines.append("ℹ️ Состояния: " + ", ".join(state_parts))

    return lines


async def _equipment_view(user_id: int):
    """Текст и клавиатура вкладки «Снаряжение»."""
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    eq = await get_equipment(user_id)
    equipped = {}
    for slot, item_id in eq.items():
        if slot not in EQUIPMENT_SLOT_LABELS:
            continue
        it = await get_item(item_id)
        if it:
            equipped[slot] = it

    def slot_line(slot):
        it = equipped.get(slot)
        emoji = _slot_emoji(slot)
        label = EQUIPMENT_SLOT_LABELS[slot]
        if not it:
            return f"{emoji} {label}: —"
        return f"{emoji} {label}: {it['name']}{_slot_extra(it, slot)}"

    def slot_button(slot):
        it = equipped.get(slot)
        emoji = _slot_emoji(slot)
        label = EQUIPMENT_SLOT_LABELS[slot]
        if not it:
            return f"{emoji} {label}: —"
        return f"{emoji} {label}: {it['name']}{_slot_extra(it, slot)}"

    lines = ["🛡️ СНАРЯЖЕНИЕ", "", "Нажми на слот — покажу подходящее из инвентаря."]
    lines += [""] + await _combat_summary_lines(user_id)
    lines += ["", "▫️ ⚔️ ОРУЖИЕ"]
    lines.append("• " + slot_line('weapon'))
    lines.append("• " + slot_line('weapon_aux'))
    lines += ["", "▫️ 🛡️ ЗАЩИТА"]
    for s in ARMOR_SLOTS:
        lines.append("• " + slot_line(s))
    lines += ["", "▫️ 🧪 РАСХОДНИКИ"]
    for s in ('potion1', 'potion2'):
        lines.append("• " + slot_line(s))
    lines.append("• " + slot_line('smoke'))
    if 'potion3' in EQUIPMENT_LOCKED_SLOTS:
        lines.append("• 🔒 Слот 3: заблокирован")
    lines += ["", "▫️ 🧿 ТАЛИСМАНЫ"]
    lines.append("• " + slot_line('talisman'))
    lines += ["", "▫️ 🦸 КЛАНОВАЯ НАКИДКА"]
    lines.append("• " + slot_line('clan_cape'))
    lines += ["", "▫️ 🥊 ДУЭЛЬНОЕ СНАРЯЖЕНИЕ"]
    lines.append("• " + slot_line('duel'))

    rows = []
    rows.append([InlineKeyboardButton(text=slot_button('weapon'),
                                      callback_data=f"eqslot:weapon")])
    rows.append([InlineKeyboardButton(text=slot_button('weapon_aux'),
                                      callback_data="eqslot:weapon_aux")])
    for s in ARMOR_SLOTS:
        rows.append([InlineKeyboardButton(text=slot_button(s),
                                          callback_data=f"eqslot:{s}")])
    for s in ('potion1', 'potion2'):
        rows.append([InlineKeyboardButton(text=slot_button(s),
                                          callback_data=f"eqslot:{s}")])
    rows.append([InlineKeyboardButton(text=slot_button('smoke'),
                                      callback_data="eqslot:smoke")])
    rows.append([InlineKeyboardButton(text=slot_button('talisman'),
                                      callback_data="eqslot:talisman")])
    rows.append([InlineKeyboardButton(text=slot_button('clan_cape'),
                                      callback_data="eqslot:clan_cape")])
    rows.append([InlineKeyboardButton(text=slot_button('duel'),
                                      callback_data="eqslot:duel")])

    rows.append([InlineKeyboardButton(text="🔒 Слот 3 — заблокирован",
                                      callback_data="eqlock:potion3")])
    rows.append([InlineKeyboardButton(text="🔙 К категориям", callback_data="inventory:list")])
    return "\n".join(lines), InlineKeyboardMarkup(inline_keyboard=rows)


async def _render_equipment(message, user_id: int):
    text, markup = await _equipment_view(user_id)
    await edit_or_replace(message, text, markup)


async def _render_equip_slot(message, user_id: int, slot: str):
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    label = EQUIPMENT_SLOT_LABELS.get(slot, slot)
    eq = await get_equipment(user_id)
    equipped_id = eq.get(slot)
    equipped = await get_item(equipped_id) if equipped_id else None
    items = await get_inventory(user_id)
    candidates = [it for it in items if item_fits_slot(it, slot)]

    text = f"🛡️ СНАРЯЖЕНИЕ → {label}"
    text += f" {_slot_emoji(slot)}\n\n"
    if equipped:
        text += (f"Надето: {equipped['name']}{_slot_extra(equipped, slot)}\n")
    else:
        text += "Слот пуст.\n"
    if candidates:
        text += "\nПодходит из инвентаря:"
    else:
        text += "\nВ инвентаре нет подходящих предметов."

    summary = (await _combat_summary_lines(user_id))
    text += "\n\n⚡ " + " · ".join(summary[1:4])

    rows = []
    if equipped:
        rows.append([InlineKeyboardButton(text="✖️ Снять с себя",
                                          callback_data=f"equnequip:{slot}")])
    for it in candidates:
        marker = "✅ " if it['id'] == equipped_id else ""
        rows.append([InlineKeyboardButton(
            text=f"{marker}{it['name']} x{it['quantity']}",
            callback_data=f"eqequip:{slot}:{it['id']}")])
    rows.append([InlineKeyboardButton(text="🔙 К снаряжению",
                                      callback_data="inventory:eq")])
    await edit_or_replace(message, text, InlineKeyboardMarkup(inline_keyboard=rows))


@router.callback_query(F.data == "inventory:eq")
async def inventory_eq_cb(callback: CallbackQuery):
    await callback.answer()
    await _render_equipment(callback.message, callback.from_user.id)


@router.callback_query(F.data.regexp(r"^eqlock:[a-z0-9_]+$"))
async def equip_slot_locked_cb(callback: CallbackQuery):
    await callback.answer("Слот заблокирован — откроется позже.", show_alert=True)


@router.callback_query(F.data.regexp(r"^eqslot:[a-z0-9_]+$"))
async def equip_slot_cb(callback: CallbackQuery):
    await callback.answer()
    slot = callback.data.split(":", 1)[1]
    await _render_equip_slot(callback.message, callback.from_user.id, slot)


@router.callback_query(F.data.regexp(r"^eqequip:[a-z0-9_]+:\d+$"))
async def equip_from_slot_cb(callback: CallbackQuery):
    await callback.answer()
    user_id = callback.from_user.id
    if await get_active_run(user_id):
        await callback.message.answer("⏳ Идёт забег в подземелье: менять снаряжение в бою нельзя.")
        return
    _, slot, item_id_s = callback.data.split(":")
    item_id = int(item_id_s)
    item = await get_item(item_id)
    inv = await get_inventory_item(user_id, item_id)
    if not item or not inv or inv['quantity'] < 1:
        await callback.message.answer("❌ У тебя нет этого предмета.")
        return
    if not item_fits_slot(item, slot):
        await callback.message.answer("❌ Этот предмет не подходит в этот слот.")
        return
    eq = await get_equipment(user_id)
    replaced = eq.get(slot)
    await set_equipment_slot(user_id, slot, item_id)
    note = ""
    if replaced and replaced != item_id:
        old = await get_item(replaced)
        note = f" (было заменено: «{old['name'] if old else replaced}»)"
    await log_activity(user_id, "equip",
                       f"Надел «{item['name']}» в слот «{EQUIPMENT_SLOT_LABELS[slot]}»")
    await callback.message.answer(
        f"✅ Надето: {item['name']} — {EQUIPMENT_SLOT_LABELS[slot]}.{note}"
    )
    await _render_equip_slot(callback.message, user_id, slot)


@router.callback_query(F.data.regexp(r"^equnequip:[a-z0-9_]+$"))
async def unequip_slot_cb(callback: CallbackQuery):
    await callback.answer()
    user_id = callback.from_user.id
    if await get_active_run(user_id):
        await callback.message.answer("⏳ Идёт забег в подземелье: менять снаряжение в бою нельзя.")
        return
    slot = callback.data.split(":", 1)[1]
    eq = await get_equipment(user_id)
    item_id = eq.get(slot)
    if not item_id:
        await callback.message.answer("Этот слот пуст.")
        return
    item = await get_item(item_id)
    await clear_equipment_slot(user_id, slot)
    await log_activity(user_id, "unequip",
                       f"Снял «{item['name'] if item else item_id}» со слота «{EQUIPMENT_SLOT_LABELS.get(slot, slot)}»")
    await callback.message.answer(f"✖️ Снято: {item['name'] if item else 'предмет'}")
    await _render_equip_slot(callback.message, user_id, slot)


from utils.localization import btn_labels


@router.message(F.text.in_(btn_labels("btn.inventory")))
async def inventory_menu(message: Message):
    spoiled = await process_food_expiry(message.from_user.id)
    items = await get_inventory(message.from_user.id)
    catches = await get_fish_catches(message.from_user.id)
    if not items and not catches:
        await message.answer("Твой инвентарь пуст.")
        return
    header = "🎒 ИНВЕНТАРЬ\n\nВыбери категорию:"
    if spoiled:
        header = f"🥀 Часть провизии испортилась: {spoiled} шт. обращено.\n\n" + header
    run = await get_active_run(message.from_user.id)
    if run:
        header = ("🎒 ИНВЕНТАРЬ\n"
                  "⏳ Идёт забег в подземелье: вернуться в бой можно "
                  "старыми кнопками «Атаковать/Продолжить» в чате.\n\n"
                  "Выбери категорию:")
    await message.answer(header, reply_markup=inv_categories_markup(items, catches))


@router.callback_query(F.data == "inventory:list")
async def inventory_list_cb(callback: CallbackQuery):
    await callback.answer()
    spoiled = await process_food_expiry(callback.from_user.id)
    items = await get_inventory(callback.from_user.id)
    catches = await get_fish_catches(callback.from_user.id)
    if not items and not catches:
        await edit_or_replace(callback.message, "Твой инвентарь пуст.", None)
        return
    header = "🎒 ИНВЕНТАРЬ\n\nВыбери категорию:"
    if spoiled:
        header = f"🥀 Часть провизии испортилась: {spoiled} шт. обращено.\n\n" + header
    await edit_or_replace(
        callback.message,
        header,
        inv_categories_markup(items, catches)
    )


@router.callback_query(F.data.regexp(r"^inventory:cat:[^:]+$"))
async def inventory_cat_cb(callback: CallbackQuery):
    await callback.answer()
    cat = callback.data.split(":", 2)[2]
    user_id = callback.from_user.id
    items = await get_inventory(user_id)
    catches = await get_fish_catches(user_id)
    if cat != FISH_ALL_KEY:
        items = [i for i in items if i['category'] == cat]
        catches = []
    else:
        items = []
    if not items and not catches:
        await edit_or_replace(callback.message, "В этой категории нет предметов.", None)
        return
    header = "🎒 ИНВЕНТАРЬ"
    if cat == FISH_ALL_KEY:
        header += f"\n{t('inv.catch')}:"
        from config import FISH_TREASURY_DAILY_LIMIT
        sold = await fish_sold_today(user_id)
        if await fish_sale_daily_left(user_id):
            header += (
                f"\n💵 Скупщик: {FISH_TREASURY_DAILY_LIMIT - sold}/"
                f"{FISH_TREASURY_DAILY_LIMIT} НМ доступно сегодня"
            )
        else:
            header += f"\n🚫 Суточный лимит выкупа рыбы исчерпан ({FISH_TREASURY_DAILY_LIMIT} НМ/день)."
    else:
        from utils.helpers import category_label
        header += f"\n{category_label(cat)}:"
    await edit_or_replace(callback.message, header,
                          inv_list_markup(items, catches,
                                          back_cb="inventory:list",
                                          back_label="🔙 К категориям"))


async def _render_item_card(message, user_id: int, item_id: int, note: str = ""):
    """Перерисовывает карточку предмета в указанном сообщении (edit или replace).

    note — строка об операции (например, чек продажи), показывается сверху карточки.
    """
    item = await get_item(item_id)
    inv = await get_inventory_item(user_id, item_id)
    if not item or not inv:
        await edit_or_replace(message, "Предмет не найден.", None)
        return
    if item['category'] == PASSPORT_CATEGORY:
        from bot.handlers.kgb import render_passport_card
        await render_passport_card(message, user_id)
        return

    eq = await get_equipment(user_id)
    in_run = bool(await get_active_run(user_id))

    text = (
        f"{rarity_emoji(item['rarity'])} {item['name']} {rarity_emoji(item['rarity'])}\n"
        f"Редкость: {rarity_label(item['rarity'])}\n"
        f"В наличии: {inv['quantity']} шт.\n"
        + (f"🛠 добытых/скрафченных: {inv['quantity'] - min(_inv_val(inv, 'shop_qty'), inv['quantity'])}"
           f" · 🛒 купленных: {min(_inv_val(inv, 'shop_qty'), inv['quantity'])}"
           + (f" · лимит на руках: {min(_inv_val(inv, 'shop_qty'), inv['quantity'])}/{item['shop_limit']}"
              if _inv_val(item, 'shop_limit') else "") + "\n"
           if _inv_val(inv, 'shop_qty') or _inv_val(item, 'shop_limit') else "")
        + "\n"
    )
    dots = []
    if item['category'] == 'weapon':
        dots.append(f"⚔️ Урон: {item['damage']}")
    if item['category'] == 'equipment' and item['armor']:
        dots.append(f"🛡️ Защита: {item['armor']}")
    if item['heal']:
        dots.append(f"💚 Лечение: {item['heal']}")
    if item.get('regen'):
        rturns = int(row_get(item, 'regen_turns') or 0) or 3
        dots.append(f"♻ Регенерация: {item['regen']}% от лечения "
                    f"(затухает за {rturns} хода)")
    if int(row_get(item, 'dodge_buff_pct') or 0) > 0:
        dots.append(f"🪁 Баф: уворот +{row_get(item, 'dodge_buff_pct')}% на сутки "
                    f"(повторное применение не продлевает)")
    if dots:
        text += " • ".join(dots) + "\n\n"
    if item['heal'] and item['name'] != 'Дымовая шашка':
        text += "💊 Применяется в бою подземелья: поставь в слот 1/2 (кнопки ниже) и жми в бою.\n\n"
    if item['name'] == 'Дымовая шашка':
        smoke_slotted = eq.get('smoke') == item_id
        text += ("💨 Дымовая шашка ставится в отдельный слот «Дымовая шашка» "
                 "(Инвентарь → Снаряжение). В бою подземелья: шанс убежать 95%. "
                 f"С собой за забег можно взять не больше 2 шт.\n")
        if smoke_slotted:
            text += "✅ Сейчас стоит в слоте дымовой шашки.\n\n"
    if item['description']:
        text += f"📝 {item['description']}\n\n"

    # Срок годности (жареная рыба)
    exp = await get_inventory_expiry(user_id, item_id)
    if exp:
        try:
            remaining = float(exp) - time.time()
            if remaining > 0:
                text += f"⏳ Срок годности: ~{remaining/86400:.1f} сут\n"
            else:
                text += "🥀 Провизия испортилась…\n"
        except (TypeError, ValueError):
            pass

    unit_sell = await recipe_unit_sell_value(user_id, item)
    text += f"💵 Продажа: {unit_sell} {plural_nordmark(unit_sell)}"

    # Суточный лимит выкупа грибов казной (v0.18.16) — как у рыбы, только свои 250 НМ.
    if await is_forest_mushroom(item):
        from config import FOREST_SOLD_DAILY_LIMIT
        left = await forest_sale_daily_left(user_id)
        if left > 0:
            text += (f"\n💵 Казна покупает грибы: {left}/{FOREST_SOLD_DAILY_LIMIT} НМ "
                     f"доступно сегодня")
        else:
            text += (f"\n🚫 Суточный лимит выкупа грибов исчерпан "
                     f"({FOREST_SOLD_DAILY_LIMIT} НМ/день) — продажа завтра или на рынок")

    # Определяем слот снаряжения и статус экипировки
    equip_slot = None
    if item['category'] == 'weapon':
        equip_slot = 'weapon'
    elif item['category'] == 'equipment' and item['armor']:
        equip_slot = item['equip_slot'] if ('equip_slot' in item.keys() and item['equip_slot']) else 'body'
    is_equipped = eq.get(equip_slot) == item_id if equip_slot else False
    if is_equipped:
        text += f"\n\n🔹 Экипировано: {_slot_emoji(equip_slot)} {EQUIPMENT_SLOT_LABELS.get(equip_slot, equip_slot)}"

    # Активные слоты зелий (potion1/potion2) — в каких стоит этот предмет.
    # Дымовая шашка и расходники без боевого эффекта (энергетик) в зелья не ставятся.
    is_smoke = item['name'] == 'Дымовая шашка'
    potion_slots = [n for n, slot in ((1, 'potion1'), (2, 'potion2')) if eq.get(slot) == item_id]
    if is_smoke or not item_is_battle_consumable(item):
        potion_slots = None
    if potion_slots:
        text += f"\n\n⚗️ В активном слоте: {', '.join(str(n) for n in potion_slots)}"

    # Сколько экземпляров занято активными слотами — их продать нельзя, пока не снято
    used_slots = [s for s in EQUIPMENT_SLOT_LABELS if eq.get(s) == item_id]
    inventory_qty = inv['quantity'] or 0
    sellable_qty = max(0, inventory_qty - len(used_slots)) if used_slots else inventory_qty
    if used_slots:
        if sellable_qty > 0:
            text += (f"\n\n⚠️ {len(used_slots)} шт. занято слотами — "
                     f"продать можно не больше {sellable_qty} шт.")
        else:
            text += f"\n\n⚠️ Все {inventory_qty} шт. занято слотами — сними, чтобы продать."

    if item['category'] == 'weapon':
        from database.db import get_weapon_poison
        poison = await get_weapon_poison(user_id, item_id)
        if poison:
            text += (f"\n\n🧪 Смазка клинка: Яд ещё на {poison['fights_left']} боёв "
                     f"(шанс {poison['chance']}%, {poison['dmg']} урона за ход)")

    if note:
        text = f"{note}\n\n{text}"

    # Кто сейчас занимает слоты (для честной замены — без сюрпризов)
    occupied = {}
    if item['category'] == 'consumable':
        for n, slot in ((1, 'potion1'), (2, 'potion2')):
            occ_id = eq.get(slot)
            if occ_id and occ_id != item_id:
                occ_item = await get_item(occ_id)
                occupied[slot] = occ_item['name'] if occ_item else f"#{occ_id}"

    unit_sell = await recipe_unit_sell_value(user_id, item)
    can_use = (
        item['category'] == "recipes"
        or item['name'] == TOURIST_BOOKLET_NAME
        or (item['category'] == "consumable"
            and item['name'] not in NOT_EDIBLE_ITEMS
            and (not (item['heal'] or 0) or bool(row_get(item, 'drink_effect'))))
    )
    if in_run:
        can_use = False
        equip_slot = None
        potion_slots = []
        occupied = {}
    markup = inv_item_markup(item_id, item['category'], can_use=can_use,
                             is_equipped=is_equipped, equip_slot=equip_slot,
                             potion_slots=(None if is_smoke else potion_slots),
                             sellable=unit_sell > 0 and sellable_qty > 0,
                             qty=sellable_qty,
                             occupied=occupied,
                             transferable=item['name'] not in UNTRANSFERABLE_ITEMS,
                             market_ok=bool(item.get('market_ok')) and sellable_qty > 0
                             and not await user_is_tourist(user_id),
                             poison_bottle=(item['name'] == POISON_BOTTLE_NAME
                                            and sellable_qty > 0 and not in_run))

    photo_id = item['photo_file_id'] if 'photo_file_id' in item.keys() else None
    local_photo = None if photo_id else item_local_photo(item['name'])
    if photo_id or local_photo:
        media = photo_id or FSInputFile(local_photo)
        from aiogram.types import InputMediaPhoto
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
        await message.edit_text(text, reply_markup=markup)


@router.callback_query(F.data.startswith("invitem:"))
async def inv_item_view(callback: CallbackQuery):
    await callback.answer()
    item_id = int(callback.data.split(":")[1])
    await _render_item_card(callback.message, callback.from_user.id, item_id)


@router.callback_query(F.data.startswith("inv_equip:"))
async def inv_equip(callback: CallbackQuery):
    await callback.answer()
    user_id = callback.from_user.id
    run = await get_active_run(user_id)
    if run:
        await callback.message.answer("⏳ Идёт забег в подземелье: менять оружие и броню в бою нельзя.")
        return
    item_id = int(callback.data.split(":")[1])
    item = await get_item(item_id)
    inv = await get_inventory_item(user_id, item_id)
    if not item or not inv or inv['quantity'] < 1:
        await callback.message.answer("❌ У тебя нет этого предмета.")
        return

    if item['category'] == 'weapon':
        slot = 'weapon'
    elif item['category'] == 'equipment' and item['armor']:
        slot = item['equip_slot'] if ('equip_slot' in item.keys() and item['equip_slot']) else 'body'
    else:
        await callback.message.answer("❌ Этот предмет нельзя экипировать.")
        return

    await set_equipment_slot(user_id, slot, item_id)
    await callback.message.answer(
        f"✅ Экипировано: {item['name']} — {EQUIPMENT_SLOT_LABELS.get(slot, slot)}"
    )
    await _render_item_card(callback.message, user_id, item_id)


@router.callback_query(F.data.startswith("inv_unequip:"))
async def inv_unequip(callback: CallbackQuery):
    await callback.answer()
    user_id = callback.from_user.id
    run = await get_active_run(user_id)
    if run:
        await callback.message.answer("⏳ Идёт забег в подземелье: менять оружие и броню в бою нельзя.")
        return
    item_id = int(callback.data.split(":")[1])
    item = await get_item(item_id)
    if not item:
        return

    eq = await get_equipment(user_id)
    slot = next((s for s in ("weapon", "head", "body", "hands", "legs", "pants",
                             "potion1", "potion2") if eq.get(s) == item_id), None)
    if not slot:
        await callback.message.answer("❌ Этот предмет сейчас не надет.")
        return
    await clear_equipment_slot(user_id, slot)
    await callback.message.answer(f"✖️ Снято: {item['name']}")
    await _render_item_card(callback.message, user_id, item_id)


@router.callback_query(F.data.startswith("inv_slot:"))
async def inv_potion_slot(callback: CallbackQuery):
    await callback.answer()
    user_id = callback.from_user.id
    run = await get_active_run(user_id)
    if run:
        await callback.message.answer("⏳ Идёт забег в подземелье: менять активные слоты нельзя. "
                                      "Заготовь слоты до входа или в новом забеге.")
        return
    _, item_id_s, slot_n = callback.data.split(":")
    item_id = int(item_id_s)
    item = await get_item(item_id)
    inv = await get_inventory_item(user_id, item_id)
    if not item or not inv or inv['quantity'] < 1:
        await callback.message.answer("❌ У тебя нет этого предмета.")
        return
    if item['category'] != 'consumable':
        await callback.message.answer("❌ В активный слот можно ставить только расходники (зелья/антидот).")
        return
    slot = f"potion{slot_n}"
    if not item_fits_slot(item, slot):
        await callback.message.answer(t("inv.slot.not_battle"))
        return

    eq = await get_equipment(user_id)
    replaced = eq.get(slot)
    await set_equipment_slot(user_id, slot, item_id)
    note = ""
    if replaced and replaced != item_id:
        old = await get_item(replaced)
        note = f" (было заменено: «{old['name'] if old else replaced}»)"
    await callback.message.answer(
        f"⚗️ {item['name']} поставлен в активный слот {slot_n}.{note}\n"
        f"Используется в бою подземелья кнопкой слота."
    )
    await _render_item_card(callback.message, user_id, item_id)


@router.callback_query(F.data.startswith("inv_unslot:"))
async def inv_potion_unslot(callback: CallbackQuery):
    await callback.answer()
    user_id = callback.from_user.id
    run = await get_active_run(user_id)
    if run:
        await callback.message.answer("⏳ Идёт забег в подземелье: менять активные слоты нельзя. "
                                      "Заготовь слоты до входа или в новом забеге.")
        return
    slot = callback.data.split(":", 1)[1]
    eq = await get_equipment(user_id)
    item_id = eq.get(slot)
    if not item_id:
        await callback.message.answer("Этот слот пуст.")
        return
    item = await get_item(item_id)
    await clear_equipment_slot(user_id, slot)
    name = item['name'] if item else "Предмет"
    await callback.message.answer(f"✖️ {name} снят из активного слота.")
    await _render_item_card(callback.message, user_id, item_id)


@router.callback_query(F.data.startswith("inv_use:"))
async def inv_use(callback: CallbackQuery):
    await callback.answer()
    user_id = callback.from_user.id
    item_id = int(callback.data.split(":")[1])
    item = await get_item(item_id)
    # Буклет туриста — не расходник: открываем панель буклета в любом состоянии.
    if item and item.get('name') == TOURIST_BOOKLET_NAME:
        from bot.handlers.tourist_booklet import show_booklet_menu
        await show_booklet_menu(callback.message, user_id)
        return
    run = await get_active_run(user_id)
    if run:
        await callback.message.answer("⏳ Идёт забег в подземелье: использовать расходники из инвентаря нельзя. "
                                      "Зелья — только через активные слоты в бою, водоросли/энергетики — после забега.")
        return
    ok, msg = await process_item_use(callback.from_user.id, item_id)
    if ok:
        item = await get_item(item_id)
        await log_activity(callback.from_user.id, "item_use",
                           f"Использовал «{item['name']}»" if item else f"item #{item_id}")
    await callback.message.answer(("✅ " if ok else "❌ ") + msg)


@router.callback_query(F.data.startswith("inv_poison:"))
async def inv_poison_pick(callback: CallbackQuery):
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    await callback.answer()
    user_id = callback.from_user.id
    bottle_id = int(callback.data.split(":")[1])
    if await get_active_run(user_id):
        await callback.message.answer("⏳ Идёт забег в подземелье: наносить яд нельзя.")
        return
    inv = await get_inventory_item(user_id, bottle_id)
    if not inv or inv['quantity'] < 1:
        await callback.message.answer("❌ У тебя нет этого предмета.")
        return
    weapons = [w for w in await get_inventory(user_id) if w['category'] == 'weapon']
    if not weapons:
        await callback.message.answer("❌ Нет оружия, на которое можно нанести яд.")
        return
    rows = [[InlineKeyboardButton(text=f"⚔️ {w['name']}",
                                  callback_data=f"inv_poison_do:{bottle_id}:{w['id']}")]
            for w in weapons]
    rows.append([InlineKeyboardButton(text="🔙 Назад", callback_data=f"invitem:{bottle_id}")])
    await callback.message.answer(
        f"🧪 Выбери оружие для яда: {WEAPON_POISON_FIGHTS} боёв, шанс {WEAPON_POISON_CHANCE}%, "
        f"{WEAPON_POISON_DMG} урона за ход.",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))


@router.callback_query(F.data.startswith("inv_poison_do:"))
async def inv_poison_do(callback: CallbackQuery):
    from database.db import apply_weapon_poison
    await callback.answer()
    user_id = callback.from_user.id
    _, bottle_s, weapon_s = callback.data.split(":")
    bottle_id, weapon_id = int(bottle_s), int(weapon_s)
    if await get_active_run(user_id):
        await callback.message.answer("⏳ Идёт забег в подземелье: наносить яд нельзя.")
        return
    bottle = await get_inventory_item(user_id, bottle_id)
    weapon_inv = await get_inventory_item(user_id, weapon_id)
    weapon = await get_item(weapon_id)
    if (not bottle or bottle['quantity'] < 1 or not weapon_inv or weapon_inv['quantity'] < 1
            or not weapon or weapon['category'] != 'weapon'):
        await callback.message.answer("❌ Яд нельзя нанести на это оружие.")
        return
    await remove_inventory_item(user_id, bottle_id, 1)
    await apply_weapon_poison(user_id, weapon_id, WEAPON_POISON_CHANCE,
                              WEAPON_POISON_DMG, WEAPON_POISON_FIGHTS)
    await log_activity(user_id, "weapon_poison", f"Яд нанесён на «{weapon['name']}»")
    await callback.message.answer(
        f"🧪 Яд нанесён на «{weapon['name']}»: {WEAPON_POISON_FIGHTS} боёв. "
        f"При ударе шанс {WEAPON_POISON_CHANCE}% отравить врага.")
    await _render_item_card(callback.message, user_id, weapon_id)


@router.callback_query(F.data.startswith("inv_sell:"))
async def inv_sell(callback: CallbackQuery):
    item_id = int(callback.data.split(":")[1])
    inv = await get_inventory_item(callback.from_user.id, item_id)
    if inv and inv['quantity'] > 1:
        await _sell_confirm(callback, item_id, 1)
    else:
        await _sell_item(callback, item_id, 1)


@router.callback_query(F.data.startswith("inv_sellall:"))
async def inv_sellall(callback: CallbackQuery):
    item_id = int(callback.data.split(":")[1])
    inv = await get_inventory_item(callback.from_user.id, item_id)
    if not inv:
        await callback.answer("❌ Такого предмета нет в инвентаре.", show_alert=True)
        return
    await _sell_confirm(callback, item_id, inv['quantity'])


@router.callback_query(F.data.startswith("inv_sell_keep1:"))
async def inv_sell_keep1(callback: CallbackQuery):
    item_id = int(callback.data.split(":")[1])
    inv = await get_inventory_item(callback.from_user.id, item_id)
    if not inv:
        await callback.answer("❌ Такого предмета нет в инвентаре.", show_alert=True)
        return
    if inv['quantity'] <= 1:
        await callback.answer("❌ Нечего продавать — останется одна штука.", show_alert=True)
        return
    await _sell_confirm(callback, item_id, inv['quantity'] - 1)


BUCKET_LABELS = {
    "fish": "рыбу", "meat": "мясо", "mush": "грибы и ягоды",
    "sub": "субпродукты", "dish": "готовые блюда",
}


async def _bucket_cap(user_id: int, item, qty: int, bucket: str) -> tuple:
    """Суточный лимит казны по корзине: (qty, текст примечания, текст ошибки).

    Продажа ужимается по остатку лимита, а не отменяется. Одна штука каждого вида рыбы
    в сутки продаётся всегда, даже сверх лимита (только корзина fish).
    """
    limit = await sale_limit(bucket)
    left = await sale_left(user_id, bucket)
    label = BUCKET_LABELS[bucket]
    unit = await recipe_unit_sell_value(user_id, item)
    max_by_cap = left // unit if unit > 0 else qty
    if bucket == "fish" and max_by_cap <= 0 and not await fish_kind_sold_today(user_id, item['id']):
        max_by_cap = 1
    if max_by_cap <= 0:
        if left <= 0:
            return 0, "", (f"🚫 Суточный лимит выкупа — {label} ({limit} НМ) исчерпан. "
                           f"Продажа возобновится завтра.")
        return 0, "", f"🚫 Остаток лимита {left} НМ не хватает даже на 1 шт. Продажа — завтра."
    if qty > max_by_cap:
        note = (f"\n\n🚫 Казна выкупает {label} до {limit} НМ в сутки — "
                f"продать можно не больше {max_by_cap} шт. Остальное — завтра или на рынок.")
        return max_by_cap, note, ""
    return qty, "", ""


async def _fried_fish_cap(user_id: int, item, qty: int) -> tuple:
    """Лимит рыбной корзины (сырая и жареная рыба) — см. _bucket_cap."""
    return await _bucket_cap(user_id, item, qty, "fish")


_TREASURY_EMPTY_TEXT = "🏦 Казна сейчас пуста — выкупить нечем. Попробуй позже или продай на рынке."


async def _treasury_cap(qty: int, unit: int) -> tuple:
    """Ужимает продажу по балансу казны: (qty, текст примечания, текст ошибки)."""
    if unit <= 0:
        return qty, "", ""
    balance = await get_treasury_balance()
    max_by_treasury = balance // unit
    if max_by_treasury <= 0:
        return 0, "", _TREASURY_EMPTY_TEXT
    if qty > max_by_treasury:
        note = (f"\n\n🏦 В казне сейчас {balance} НМ — выкуп ограничен {max_by_treasury} шт. "
                f"Остальное — позже или на рынок.")
        return max_by_treasury, note, ""
    return qty, "", ""


async def _sell_confirm(callback: CallbackQuery, item_id: int, qty: int):
    """Подтверждение продажи: сколько и за сколько, перед списанием."""
    user_id = callback.from_user.id
    item = await get_item(item_id)
    inv = await get_inventory_item(user_id, item_id)
    if not item or not inv or inv['quantity'] < qty:
        await callback.answer(f"❌ У тебя меньше {qty} шт. этого предмета.", show_alert=True)
        return

    # Суточный лимит выкупа грибов казной (v0.18.16): продажа ужимается по остатку
    # лимита, а не отменяется — игрок может продать часть грибов и прийти завтра.
    cap_note = ""
    bucket = await sale_bucket(item)
    if bucket:
        qty, cap_note, cap_err = await _bucket_cap(user_id, item, qty, bucket)
        if cap_err:
            await callback.answer(cap_err, show_alert=True)
            return

    # Занятые слотом экземпляры продать нельзя (иначе останется «призрачный слот»);
    # продаются только лишние, сверх надетых/занятых.
    eq = await get_equipment(user_id)
    used_slots = [s for s in EQUIPMENT_SLOT_LABELS if eq.get(s) == item_id]
    if used_slots:
        max_sellable = max(0, inv['quantity'] - len(used_slots))
        if qty > max_sellable:
            used = [s.lower() for s in used_slots]
            extra = "" if max_sellable > 0 else " Сначала сними его."
            await callback.answer(
                f"❌ «{item['name']}» сейчас используется ({', '.join(used)}). "
                f"Можно продать не больше {max_sellable} шт.{extra}", show_alert=True
            )
            return

    total = await recipe_unit_sell_value(user_id, item) * qty
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    from config import SALE_CONFIRM_MIN_RARITY
    rare = int(item['rarity'] or 1) >= SALE_CONFIRM_MIN_RARITY
    yes_cb = f"inv_sell_ask:{item_id}:{qty}" if rare else f"inv_sell_ok:{item_id}:{qty}"
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="✅ Да, продать", callback_data=yes_cb)],
        [InlineKeyboardButton(text="↩️ Нет, отмена", callback_data=f"invitem:{item_id}")],
    ])
    await callback.answer()
    await edit_or_replace(
        callback.message,
        f"💵 Продать «{item['name']}» x{qty} за {total} {plural_nordmark(total)}?\n\n"
        f"Предмет будет списан сразу.{cap_note}",
        markup
    )


@router.callback_query(F.data.startswith("inv_sell_ask:"))
async def inv_sell_ask(callback: CallbackQuery):
    """Второй шаг для редких предметов: явное подтверждение продажи редкости."""
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    from utils.localization import t
    await callback.answer()
    _, item_s, qty_s = callback.data.split(":")
    item = await get_item(int(item_s))
    if not item:
        return
    markup = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=t("sell.rare_final"), callback_data=f"inv_sell_ok:{item_s}:{qty_s}")],
        [InlineKeyboardButton(text=t("sell.cancel"), callback_data=f"invitem:{item_s}")],
    ])
    rarity = t(f"rarity.{int(item['rarity'] or 1)}")
    await edit_or_replace(
        callback.message,
        t("sell.rare_ask", name=item['name'], rarity=rarity, qty=qty_s),
        markup
    )


@router.callback_query(F.data.startswith("inv_sell_ok:"))
async def inv_sell_ok(callback: CallbackQuery):
    await callback.answer()
    _, item_s, qty_s = callback.data.split(":")
    await _sell_item(callback, int(item_s), int(qty_s))


async def _sell_item(callback: CallbackQuery, item_id: int, qty: int):
    user_id = callback.from_user.id
    item = await get_item(item_id)
    inv = await get_inventory_item(user_id, item_id)
    if not item or not inv or inv['quantity'] < qty:
        await callback.answer(f"❌ У тебя меньше {qty} шт. этого предмета.", show_alert=True)
        return

    # Занятые слотом экземпляры продать нельзя (иначе останется «призрачный слот»:
    # урон/защита берутся напрямую из items по id в equipment, без проверки инвентаря).
    eq = await get_equipment(user_id)
    used_slots = [s for s in EQUIPMENT_SLOT_LABELS if eq.get(s) == item_id]
    if used_slots:
        max_sellable = max(0, inv['quantity'] - len(used_slots))
        if qty > max_sellable:
            used = [EQUIPMENT_SLOT_LABELS[s].lower() for s in used_slots]
            extra = "" if max_sellable > 0 else " Сначала сними его."
            await callback.answer(
                f"❌ «{item['name']}» сейчас используется ({', '.join(used)}). "
                f"Можно продать не больше {max_sellable} шт.{extra}", show_alert=True
            )
            return

    # Кап грибов проверяем ещё раз на самой сделке: между подтверждением и
    # продажей лимит мог быть выбран другим товаром (или кнопка устарела).
    cap_note = ""
    bucket = await sale_bucket(item)
    if bucket:
        qty, cap_note, cap_err = await _bucket_cap(user_id, item, qty, bucket)
        if cap_err:
            await callback.answer(cap_err, show_alert=True)
            return
    # Казна платит из своего баланса: продажа ужимается по балансу, пустая казна — отказ.
    unit = await recipe_unit_sell_value(user_id, item)
    qty, treasury_note, treasury_err = await _treasury_cap(qty, unit)
    if treasury_err:
        await callback.answer(treasury_err, show_alert=True)
        return
    cap_note += treasury_note
    total = unit * qty
    if not await pay_player_from_treasury(user_id, total, "shop_sale", f"Продажа: {item['name']} x{qty}"):
        await callback.answer(_TREASURY_EMPTY_TEXT, show_alert=True)
        return
    # Отвечаем ровно один раз: с текстом, если продажа ужалась по лимиту.
    if cap_note:
        await callback.answer(cap_note.strip(), show_alert=True)
    else:
        await callback.answer()

    await remove_inventory_item(user_id, item_id, qty)
    await log_activity(user_id, "shop_sale", f"Продал «{item['name']}» x{qty} за {total} НМ")
    await log_sale(user_id, item_id, qty, unit, total, bucket, "scalper")
    if bucket:
        await add_sale_amount(user_id, bucket, total)
    if bucket == "fish":
        await mark_fish_kind_sold(user_id, item['id'], qty)

    # Городские склады: проданные казне ресурсы не исчезают — казна складывает
    # их на городской склад (позже пойдут на строительство).
    if (item['category'] or "") == "resource":
        await add_city_storage(item_id, qty)

    # Маркетплейс: товар с ограниченным остатком (не -1 «безлимит») после продажи игроком
    # возвращается в магазин — сколько продали, столько и появилось к покупке.
    if item['stock'] != -1:
        await update_item(item_id, is_available=1)
        db = await get_db()
        await db.execute("UPDATE items SET stock = stock + ? WHERE id = ?", (qty, item_id))
        await db.commit()

    # Чек операции + две кнопки: «Продать ещё» (если предмет ещё есть) и
    # «Вернуться в инвентарь» — не нужно заходить в инвентарь заново.
    receipt = f"💵 Ты продал {item['name']} x{qty} за {total} {plural_nordmark(total)}!"
    await _render_sell_result(callback.message, user_id, item_id, receipt)


async def _render_sell_result(message, user_id: int, item_id: int, receipt: str):
    """Экран чека продажи: «Продать ещё» + «Вернуться в инвентарь»."""
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    inv = await get_inventory_item(user_id, item_id)
    total_left = (inv['quantity'] or 0) if inv else 0
    left = await _sellable_left(user_id, item_id)
    text = receipt
    if total_left > 0:
        text += f"\n\n📦 Осталось в инвентаре: {total_left} шт."
    rows = []
    if left > 0:
        rows.append([InlineKeyboardButton(
            text="💵 Продать ещё", callback_data=f"inv_sellmore:{item_id}")])
    rows.append([InlineKeyboardButton(
        text="🔙 Вернуться в инвентарь", callback_data="inventory:list")])
    await edit_or_replace(message, text, InlineKeyboardMarkup(inline_keyboard=rows))


async def _sellable_left(user_id: int, item_id: int) -> int:
    """Сколько экземпляров предмета ещё можно продать (минус занятые слоты)."""
    inv = await get_inventory_item(user_id, item_id)
    left = (inv['quantity'] or 0) if inv else 0
    if left <= 0:
        return 0
    eq = await get_equipment(user_id)
    used = [s for s in EQUIPMENT_SLOT_LABELS if eq.get(s) == item_id]
    return max(0, left - len(used))


@router.callback_query(F.data.startswith("inv_sellmore:"))
async def inv_sellmore(callback: CallbackQuery):
    """Кнопка «Продать ещё» из чека: продаёт ровно 1 шт. и остаётся в этом же экране."""
    await _sell_item(callback, int(callback.data.split(":")[1]), 1)


# ── Рынок: выкладка обычного предмета (±30% от sell_price) ──

@router.callback_query(F.data.startswith("itemmarket:"))
async def item_market_set_price(callback: CallbackQuery):
    """Экран выбора цены ±30% от sell_price для обычного предмета."""
    await callback.answer()
    item_id = int(callback.data.split(":")[1])
    user_id = callback.from_user.id
    if await user_is_tourist(user_id):
        await callback.message.answer("⛔ Рынок — только для пилотов.")
        return
    item = await get_item(item_id)
    if not item:
        return
    if await is_water_fish_name(item['name']):
        if await fish_inventory_to_catch(user_id, item_id):
            await _show_fish_catch(callback.message, user_id, item_id, 1)
        else:
            await callback.message.answer("❌ Предмета уже нет в инвентаре.")
        return
    if not item.get('market_ok'):
        await callback.message.answer("❌ Этот предмет запрещён к продаже на рынке.")
        return
    inv = await get_inventory_item(user_id, item_id)
    if not inv or inv['quantity'] < 1:
        await callback.message.answer("❌ Предмета уже нет в инвентаре.")
        return
    base = item['sell_price']
    if not base:
        await callback.message.answer("❌ У предмета нет базовой цены (sell_price = 0).")
        return
    await _show_item_price_screen(callback, item, base, base)


def _item_price_keyboard(item_id: int, current: int, base: int):
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    min_p = max(1, int(base * 0.7))
    max_p = int(base * 1.3)
    current = max(min_p, min(max_p, current))

    adj_row = []
    p10d = max(min_p, current - max(1, current // 10))
    p1d = max(min_p, current - 1)
    p1i = min(max_p, current + 1)
    p10i = min(max_p, current + max(1, current // 10))
    if p10d < current:
        adj_row.append(InlineKeyboardButton(text="−10", callback_data=f"itemprice:{item_id}:{p10d}"))
    if p1d < current and p1d != p10d:
        adj_row.append(InlineKeyboardButton(text="−1", callback_data=f"itemprice:{item_id}:{p1d}"))
    if p1i > current:
        adj_row.append(InlineKeyboardButton(text="+1", callback_data=f"itemprice:{item_id}:{p1i}"))
    if p10i > current and p10i != p1i:
        adj_row.append(InlineKeyboardButton(text="+10", callback_data=f"itemprice:{item_id}:{p10i}"))

    rows = []
    if adj_row:
        rows.append(adj_row)
    rows.append([InlineKeyboardButton(
        text=f"✅ Выставить за {current} НМ",
        callback_data=f"itemgo:{item_id}:{current}")])
    rows.append([InlineKeyboardButton(text="🔙 Назад", callback_data=f"invitem:{item_id}")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def _show_item_price_screen(callback, item, current, base):
    min_p = max(1, int(base * 0.7))
    max_p = int(base * 1.3)
    current = max(min_p, min(max_p, current))
    text = (
        f"🏪 ВЫСТАВЛЕНИЕ НА РЫНОК\n\n"
        f"{rarity_emoji(item['rarity'])} {item['name']} {rarity_emoji(item['rarity'])}\n\n"
        f"📊 Базовая цена (скупщик): {base} НМ\n"
        f"💲 Цена продажи: {current} НМ\n"
        f"📐 Диапазон: {min_p} – {max_p} НМ\n\n"
        f"Выбери цену кнопками или подтверди."
    )
    if current <= min_p:
        text += "\n\n⚠️ Достигнут нижний предел (−30% от базы). Ниже выставить нельзя."
    elif current >= max_p:
        text += "\n\n⚠️ Достигнут верхний предел (+30% от базы). Выше выставить нельзя."
    kb = _item_price_keyboard(item['id'], current, base)
    try:
        await callback.message.edit_text(text, reply_markup=kb)
    except Exception:
        await callback.message.answer(text, reply_markup=kb)


@router.callback_query(F.data.startswith("itemprice:"))
async def item_price_adjust(callback: CallbackQuery):
    await callback.answer()
    _, item_id_s, price_s = callback.data.split(":")
    item_id, price = int(item_id_s), int(price_s)
    item = await get_item(item_id)
    if not item or not item.get('market_ok'):
        return
    await _show_item_price_screen(callback, item, price, item['sell_price'])


@router.callback_query(F.data.startswith("itemgo:"))
async def item_market_confirm(callback: CallbackQuery):
    """Подтверждение выкладки: проверка слотов, списание 1 шт., объявление."""
    await callback.answer()
    _, item_id_s, price_s = callback.data.split(":")
    item_id, price = int(item_id_s), int(price_s)
    user_id = callback.from_user.id
    item = await get_item(item_id)
    if not item or not item.get('market_ok'):
        return

    base = item['sell_price'] or 0
    min_p = max(1, int(base * 0.7))
    max_p = int(base * 1.3)
    price = max(min_p, min(max_p, price))

    slots = await get_market_slots_info(user_id)
    if slots['active_count'] >= slots['total_slots']:
        from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
        await callback.message.answer(
            f"❌ Нет свободных слотов!\n"
            f"У тебя {slots['active_count']}/{slots['total_slots']} активных объявлений.\n\n"
            f"💡 Купи «Торговую лицензию» в Магазине → «Торговые лицензии» — +2 слота на 30 дней.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🛒 Магазин → Лицензии", callback_data="shopcat:license")],
                [InlineKeyboardButton(text="🔙 Назад", callback_data=f"invitem:{item_id}")],
            ])
        )
        return

    eq = await get_equipment(user_id)
    used_slots = [s for s in EQUIPMENT_SLOT_LABELS if eq.get(s) == item_id]
    if used_slots:
        await callback.message.answer(
            f"❌ «{item['name']}» используется в снаряжении — сначала сними его.")
        return

    from config import MARKET_PACK_SIZES
    pack = MARKET_PACK_SIZES.get(item['name'], 1)
    inv = await get_inventory_item(user_id, item_id)
    if not inv or inv['quantity'] < pack:
        await callback.message.answer(
            f"❌ Для пака нужно {pack} шт. «{item['name']}» в инвентаре."
            if pack > 1 else "❌ Предмета уже нет в инвентаре.")
        return

    total = price * pack
    from database.db import place_item_lot
    if not await place_item_lot(user_id, item_id, pack, total):
        await callback.message.answer(
            f"❌ Для пака нужно {pack} шт. «{item['name']}» в инвентаре."
            if pack > 1 else "❌ Предмета уже нет в инвентаре.")
        return
    await bump_achievement(user_id, "trader", 1)
    pack_line = f" ×{pack}" if pack > 1 else ""
    await callback.message.answer(
        f"🏪 «{item['name']}»{pack_line} выставлен на продажу за "
        f"{total} {plural_nordmark(total)}!\n\n"
        f"📊 База (скупщик): {base} НМ за шт. | Твоя: {price} НМ за шт.\n"
        f"💰 Нордмарки придут после покупки (за вычетом налога)."
    )
    await _render_item_card(callback.message, user_id, item_id)


@router.callback_query(F.data.startswith("fishcatch:"))
async def fish_catch_view(callback: CallbackQuery):
    await callback.answer()
    _, item_id_s, weight_s = callback.data.split(":")
    await _show_fish_catch(callback.message, callback.from_user.id,
                           int(item_id_s), int(weight_s))


@router.callback_query(F.data.startswith("fishuse:"))
async def fish_catch_use(callback: CallbackQuery):
    """«Использовать» улов-ресурс (например, водоросли на +1 ОД).

    Берём копию улова, временно кладём в инвентарь и используем через общий
    process_item_use (одна логика с обычными расходниками). Если не вышло —
    возвращаем улов обратно.
    """
    await callback.answer()
    user_id = callback.from_user.id
    run = await get_active_run(user_id)
    if run:
        await callback.message.answer("⏳ Идёт забег в подземелье: использовать ресурсы из улова нельзя.")
        return
    _, item_id_s, weight_s = callback.data.split(":")
    item_id, weight = int(item_id_s), int(weight_s)
    catches = await get_fish_catches(user_id)
    catch = next((c for c in catches
                  if c['item_id'] == item_id and c['weight'] == weight
                  and (c.get('kind') or 'fish') == 'resource'), None)
    if not catch:
        await callback.message.answer("❌ Такого улова больше нет.")
        await _show_fish_catch(callback.message, user_id, item_id, weight)
        return

    taken = await take_fish_catch(user_id, catch['item_id'], catch['weight'])
    if not taken:
        await callback.message.answer("❌ Не удалось взять улов.")
        return
    await add_inventory_item(user_id, item_id, 1)
    ok, msg = await process_item_use(user_id, item_id)
    if ok:
        item = await get_item(item_id)
        await log_activity(user_id, "item_use",
                           f"Использовал «{item['name']}» из улова" if item else f"item #{item_id}")
    else:
        await remove_inventory_item(user_id, item_id, 1)
        await add_fish_catch(user_id, item_id, weight, kind='resource')
    await callback.message.answer(("✅ " if ok else "❌ ") + msg)
    await _show_fish_catch(callback.message, user_id, item_id, weight)


async def _show_fish_catch(message, user_id: int, item_id: int, weight: int):
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    item = await get_item(item_id)
    if not item:
        await edit_or_replace(message, "Улов не найден.", None)
        return
    catches = await get_fish_catches(user_id)
    mine = [c for c in catches if c['item_id'] == item_id and c['weight'] == weight]
    count = len(mine)
    if count < 1:
        await edit_or_replace(message, "Такого улова у тебя больше нет.", None)
        return
    kind = (mine[0].get('kind') or 'fish') if mine else 'fish'

    tier = fish_weight_tier(weight)
    sell = fish_sell_price(item['sell_price'])
    sell_text = f"{sell} {plural_nordmark(sell)}"
    market_allowed = bool(item.get('market_ok')) and not await user_is_tourist(user_id)

    if kind == 'resource':
        use_ok = (item.get('category') == 'consumable'
                  and (item.get('ap_cost') or 0) > 0
                  and item['name'] not in NOT_EDIBLE_ITEMS)
        daily_left = await fish_sale_daily_left(user_id)
        text = (
            f"{rarity_emoji(item['rarity'])} {item['name']} {rarity_emoji(item['rarity'])}\n"
            f"Категория: {item.get('category')}\n\n"
            f"В наличии: {count} шт.\n"
            f"🧺 Находка из улова: не портится.\n\n"
            f"{item['description']}\n\n"
            f"💰 Цена: {sell_text}"
        )
        rows = []
        if market_allowed:
            rows.append([InlineKeyboardButton(text="🏪 На рынок",
                                              callback_data=f"fishmarket:{item_id}:{weight}")])
        if use_ok:
            rows.append([InlineKeyboardButton(text="💊 Использовать",
                                              callback_data=f"fishuse:{item_id}:{weight}")])
        if daily_left:
            rows.append([InlineKeyboardButton(text=f"💵 Скупщику сразу (за {sell_text})",
                                              callback_data=f"fishsell:{item_id}:{weight}")])
        else:
            text += "\n\n🚫 Суточный лимит выкупа рыбы исчерпан. Продажа возобновится завтра."
        rows.append([InlineKeyboardButton(text="🔙 В категорию",
                                          callback_data=f"inventory:cat:{FISH_ALL_KEY}")])
        rows.append([InlineKeyboardButton(text="🔙 К списку категорий",
                                          callback_data="inventory:list")])
        markup = InlineKeyboardMarkup(inline_keyboard=rows)
    else:
        remaining = mine[0].get('remaining_sec', 0)
        if remaining > 0:
            d, rem = divmod(remaining, 86400)
            h, m = rem // 3600, (rem % 3600) // 60
            if d > 0:
                fresh_line = f"⏳ Свежесть: {d} дн {h} ч"
            else:
                fresh_line = f"⏳ Свежесть: {h} ч {m} мин"
        else:
            fresh_line = "⏳ Свежий улов"
        text = (
            f"{rarity_emoji(item['rarity'])} {item['name']} {rarity_emoji(item['rarity'])}\n"
            f"Редкость: {rarity_label(item['rarity'])}\n\n"
            f"⚖️ Вес: {tier['label']}\n"
            f"В наличии: {count} шт.\n"
            f"{fresh_line}\n\n"
            f"{item['description']}\n\n"
            f"💰 Цена (с учётом веса): {sell_text}"
        )
        daily_left = await fish_sale_daily_left(user_id)
        if not daily_left:
            text += "\n\n🚫 Суточный лимит выкупа рыбы исчерпан. Продажа возобновится завтра."
        rows = []
        if market_allowed:
            rows.append([InlineKeyboardButton(text="🏪 На рынок",
                                              callback_data=f"fishmarket:{item_id}:{weight}")])
        if daily_left:
            rows.append([InlineKeyboardButton(text=f"💵 Скупщику сразу (за {sell_text})",
                                              callback_data=f"fishsell:{item_id}:{weight}")])
        rows.append([InlineKeyboardButton(text="🔙 В категорию",
                                          callback_data=f"inventory:cat:{FISH_ALL_KEY}")])
        rows.append([InlineKeyboardButton(text="🔙 К списку категорий",
                                          callback_data="inventory:list")])
        markup = InlineKeyboardMarkup(inline_keyboard=rows)

    photo_id = item.get('photo_file_id')
    local_photo = None if photo_id else item_local_photo(item['name'])
    if photo_id or local_photo:
        media = photo_id or FSInputFile(local_photo)
        from aiogram.types import InputMediaPhoto
        try:
            if message.photo:
                await message.edit_media(media=InputMediaPhoto(media=media, caption=text),
                                         reply_markup=markup)
            else:
                await message.delete()
                await message.answer_photo(photo=media, caption=text, reply_markup=markup)
        except Exception:
            await message.answer_photo(photo=media, caption=text, reply_markup=markup)
    else:
        await message.edit_text(text, reply_markup=markup)


@router.callback_query(F.data.startswith("fishmarket:"))
async def fish_market_set_price(callback: CallbackQuery):
    """Экран выбора цены ±30% от рыночной для вылова на рынок."""
    await callback.answer()
    user_id = callback.from_user.id
    if await user_is_tourist(user_id):
        await callback.message.answer("⛔ Рынок — только для пилотов.")
        return
    _, item_id_s, weight_s = callback.data.split(":")
    item_id, weight = int(item_id_s), int(weight_s)
    item = await get_item(item_id)
    if not item:
        return

    catches = await get_fish_catches(user_id)
    catch = next((c for c in catches if c['item_id'] == item_id and c['weight'] == weight), None)
    if not catch:
        await callback.message.answer("❌ Свежего улова уже нет.")
        await _show_fish_catch(callback.message, user_id, item_id, weight)
        return

    base = fish_sell_price(item['sell_price'])
    await _show_price_screen(callback, item, weight, base, base)


def _price_keyboard(item_id: int, weight: int, current: int, base: int):
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    min_p = max(1, int(base * 0.7))
    max_p = int(base * 1.3)
    current = max(min_p, min(max_p, current))

    adj_row = []
    p10d = max(min_p, current - max(1, current // 10))
    p1d = max(min_p, current - 1)
    p1i = min(max_p, current + 1)
    p10i = min(max_p, current + max(1, current // 10))
    if p10d < current:
        adj_row.append(InlineKeyboardButton(text="−10", callback_data=f"fishprice:{item_id}:{weight}:{p10d}"))
    if p1d < current and p1d != p10d:
        adj_row.append(InlineKeyboardButton(text="−1", callback_data=f"fishprice:{item_id}:{weight}:{p1d}"))
    if p1i > current:
        adj_row.append(InlineKeyboardButton(text="+1", callback_data=f"fishprice:{item_id}:{weight}:{p1i}"))
    if p10i > current and p10i != p1i:
        adj_row.append(InlineKeyboardButton(text="+10", callback_data=f"fishprice:{item_id}:{weight}:{p10i}"))

    rows = []
    if adj_row:
        rows.append(adj_row)
    rows.append([InlineKeyboardButton(
        text=f"✅ Выставить за {current} НМ",
        callback_data=f"fishgo:{item_id}:{weight}:{current}")])
    rows.append([InlineKeyboardButton(text="🔙 Назад", callback_data=f"fishcatch:{item_id}:{weight}")])
    return InlineKeyboardMarkup(inline_keyboard=rows)


async def _show_price_screen(callback, item, weight, current, base):
    tier = fish_weight_tier(weight)
    min_p = max(1, int(base * 0.7))
    max_p = int(base * 1.3)
    current = max(min_p, min(max_p, current))
    text = (
        f"🏪 ВЫСТАВЛЕНИЕ НА РЫНОК\n\n"
        f"{rarity_emoji(item['rarity'])} {item['name']} {rarity_emoji(item['rarity'])}\n"
        f"⚖️ Вес: {tier['label']}\n\n"
        f"📊 Рыночная цена: {base} НМ\n"
        f"💲 Цена продажи: {current} НМ\n"
        f"📐 Диапазон: {min_p} – {max_p} НМ\n\n"
        f"Выбери цену кнопками или подтверди."
    )
    if current <= min_p:
        text += "\n\n⚠️ Достигнут нижний предел (−30% от рыночной). Ниже выставить нельзя."
    elif current >= max_p:
        text += "\n\n⚠️ Достигнут верхний предел (+30% от рыночной). Выше выставить нельзя."
    kb = _price_keyboard(item['id'], weight, current, base)
    try:
        await callback.message.edit_text(text, reply_markup=kb)
    except Exception:
        await callback.message.answer(text, reply_markup=kb)


@router.callback_query(F.data.startswith("fishprice:"))
async def fish_price_adjust(callback: CallbackQuery):
    await callback.answer()
    _, item_id_s, weight_s, price_s = callback.data.split(":")
    item_id, weight, price = int(item_id_s), int(weight_s), int(price_s)
    user_id = callback.from_user.id
    item = await get_item(item_id)
    if not item:
        return
    catches = await get_fish_catches(user_id)
    catch = next((c for c in catches if c['item_id'] == item_id and c['weight'] == weight), None)
    if not catch:
        await callback.answer("❌ Свежего улова уже нет.", show_alert=True)
        return
    base = fish_sell_price(item['sell_price'])
    await _show_price_screen(callback, item, weight, price, base)


@router.callback_query(F.data.startswith("fishgo:"))
async def fish_market_confirm(callback: CallbackQuery):
    """Подтверждение выкладки на рынок с проверкой слотов."""
    await callback.answer()
    _, item_id_s, weight_s, price_s = callback.data.split(":")
    item_id, weight, price = int(item_id_s), int(weight_s), int(price_s)
    user_id = callback.from_user.id
    item = await get_item(item_id)
    if not item:
        return

    base = fish_sell_price(item['sell_price'])
    min_p = max(1, int(base * 0.7))
    max_p = int(base * 1.3)
    price = max(min_p, min(max_p, price))

    slots = await get_market_slots_info(user_id)
    if slots['active_count'] >= slots['total_slots']:
        from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
        await callback.message.answer(
            f"❌ Нет свободных слотов!\n"
            f"У тебя {slots['active_count']}/{slots['total_slots']} активных объявлений.\n\n"
            f"💡 Купи «Торговую лицензию» в Магазине → «Торговые лицензии» — +2 слота на 30 дней.",
            reply_markup=InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(text="🛒 Магазин → Лицензии", callback_data="shopcat:license")],
                [InlineKeyboardButton(text="🔙 Назад", callback_data=f"fishcatch:{item_id}:{weight}")],
            ])
        )
        return

    c = await take_fish_catch(user_id, item_id, weight)
    if not c:
        await callback.message.answer("❌ Свежего улова уже нет.")
        await _show_fish_catch(callback.message, user_id, item_id, weight)
        return

    now = int(time.time())
    exp = c.get('expires_at')
    try:
        expi = int(float(exp)) if exp else None
    except (TypeError, ValueError):
        expi = None
    remaining = max(1, (expi or (now + RAW_FISH_SHELF_SEC)) - now)

    lot_id = await add_fish_offer(user_id, item_id, weight, price, remaining, base_price=base)
    await log_activity(user_id, "market_list_fish",
                       f"«{item['name']}» {weight} г за {price} НМ (лот #{lot_id})")
    await bump_achievement(user_id, "trader", 1)
    await callback.message.answer(
        f"🏪 «{item['name']}» выставлен на продажу за "
        f"{price} {plural_nordmark(price)}!\n\n"
        f"📊 Рыночная цена: {base} НМ | Твоя: {price} НМ\n"
        f"💰 Нордмарки придут после покупки (за вычетом налога).\n"
        f"⏳ Срок годности заморожен."
    )
    await _show_fish_catch(callback.message, user_id, item_id, weight)


@router.callback_query(F.data.startswith("fishsell:"))
async def fish_sell(callback: CallbackQuery):
    await callback.answer()
    user_id = callback.from_user.id
    _, item_id_s, weight_s = callback.data.split(":")
    item_id, weight = int(item_id_s), int(weight_s)
    item = await get_item(item_id)
    if not item:
        return
    if not await fish_sale_daily_left(user_id) and await fish_kind_sold_today(user_id, item_id):
        await callback.message.answer(
            "🚫 Суточный лимит выкупа рыбы казной исчерпан, и этот вид сегодня уже продан. "
            "Продажа возобновится в новом дне.\n\n"
            "Рыбу можно продать на 🏪 рыбном рынке другим пилотам или "
            "использовать в рецептах."
        )
        return
    sell = fish_sell_price(item['sell_price'])
    if await get_treasury_balance() < sell:
        await callback.message.answer(_TREASURY_EMPTY_TEXT)
        return
    if not await pay_player_from_treasury(user_id, sell, "shop_sale", f"Продажа: {item['name']}"):
        await callback.message.answer(_TREASURY_EMPTY_TEXT)
        return
    ok = await sell_one_fish_catch(user_id, item_id, weight)
    if not ok:
        await remove_nordmarks(user_id, sell, "shop_sale_refund", f"Возврат: {item['name']}")
        await add_treasury(sell, f"Возврат выкупа: {item['name']}")
        await callback.message.answer("❌ Такого улова уже нет.")
        return
    await add_fish_sale_amount(user_id, sell)
    await mark_fish_kind_sold(user_id, item_id)
    await log_activity(user_id, "shop_sale", f"Продал «{item['name']}» за {sell} НМ")
    await log_sale(user_id, item_id, 1, sell, sell, "fish", "fish_scalper")
    await callback.message.answer(
        f"💵 Ты продал {item['name']} за {sell} {plural_nordmark(sell)}!"
    )
    # Обновляем карточку (или показываем, что рыбы не осталось)
    await _show_fish_catch(callback.message, user_id, item_id, weight)


@router.callback_query(F.data.startswith("inv_transfer:"))
async def inv_transfer_start(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    user_id = callback.from_user.id
    item_id = int(callback.data.split(":")[1])
    item = await get_item(item_id)
    inv = await get_inventory_item(user_id, item_id)
    if not item or not inv or inv['quantity'] < 1:
        await callback.message.answer("❌ У тебя нет этого предмета.")
        return

    if item['name'] in UNTRANSFERABLE_ITEMS:
        await callback.message.answer(
            f"❌ «{item['name']}» нельзя передать игроку.\n"
            "Её можно только продать скупщику."
        )
        return

    eq = await get_equipment(user_id)
    if item_id in eq.values():
        used = [EQUIPMENT_SLOT_LABELS[s].lower() for s in EQUIPMENT_SLOT_LABELS if eq.get(s) == item_id]
        await callback.message.answer(
            f"❌ «{item['name']}» сейчас используется ({', '.join(used)}). "
            f"Сначала сними его."
        )
        return

    await state.update_data(item_id=item_id, item_name=item['name'])
    await state.set_state(TransferItem.target)
    await callback.message.answer(
        f"📤 Передача «{item['name']}» (у тебя: {inv['quantity']} шт.)\n\n"
        f"Введи @username или ID игрока, которому передать:",
        reply_markup=None
    )


@router.message(TransferItem.target, ~F.text.func(is_main_menu_text))
async def inv_transfer_target(message: Message, state: FSMContext):
    target = await find_user(message.text)
    if not target:
        await message.answer("❌ Игрок не найден. Попробуй @username или ID (или /cancel):")
        return
    await state.update_data(target_id=target['user_id'])
    data = await state.get_data()
    await state.set_state(TransferItem.amount)
    await message.answer(
        f"📤 Передача — получатель @{target['username'] or target['user_id']}\n"
        f"Введи количество (или «-» = 1):"
    )


@router.message(TransferItem.amount, ~F.text.func(is_main_menu_text))
async def inv_transfer_amount(message: Message, state: FSMContext):
    text = message.text.strip()
    if text == "-":
        amount = 1
    else:
        try:
            amount = int(text)
        except ValueError:
            await message.answer("❌ Введи целое число или «-».")
            return
    if amount < 1:
        await message.answer("❌ Количество должно быть не меньше 1.")
        return

    data = await state.get_data()
    from_user = message.from_user.id
    item_id = data['item_id']
    inv = await get_inventory_item(from_user, item_id)
    if not inv or inv['quantity'] < amount:
        await message.answer(f"❌ У тебя нет столько. В наличии: {inv['quantity'] if inv else 0} шт.")
        return

    eq = await get_equipment(from_user)
    if item_id in eq.values():
        await message.answer(
            f"❌ «{data['item_name']}» сейчас экипирован или в активном слоте. "
            f"Передать его можно только снятыми из слота."
        )
        return

    target_id = data['target_id']
    await state.update_data(target_id=target_id, amount=amount)
    await state.set_state(TransferItem.message)
    await message.answer(
        "📨 Сообщение получателю (до 40 символов).\n"
        "Отправь «Пропустить», чтобы передать без сообщения:",
        reply_markup=cancel_keyboard()
    )


@router.message(TransferItem.message, ~F.text.func(is_main_menu_text))
async def inv_transfer_message(message: Message, state: FSMContext):
    text = message.text.strip()
    if text in ("Отмена", "Пропустить", "Без сообщения", "-"):
        text = ""
    elif len(text) > 40:
        await message.answer("❌ Сообщение длиннее 40 символов. Сократи и пришли ещё раз:")
        return

    data = await state.get_data()
    from_user = message.from_user.id
    item_id = data['item_id']
    amount = data['amount']
    target_id = data['target_id']
    # Страховка от устаревшего состояния FSM: передача запрещённых предметов не проходит.
    if data.get('item_name') in UNTRANSFERABLE_ITEMS:
        await message.answer(
            f"❌ «{data['item_name']}» нельзя передать игроку.\n"
            "Её можно только продать скупщику."
        )
        await state.clear()
        return
    from database.db import fines_block_text
    blocked = await fines_block_text(from_user)
    if blocked:
        await message.answer(blocked)
        await state.clear()
        return
    inv = await get_inventory_item(from_user, item_id)
    if not inv or inv['quantity'] < amount:
        await message.answer(f"❌ У тебя нет столько. В наличии: {inv['quantity'] if inv else 0} шт.")
        await state.clear()
        return

    from database.db import transfer_inventory_units
    ok, refusal = await transfer_inventory_units(from_user, target_id, item_id, amount)
    if not ok:
        await message.answer(refusal or "❌ Не удалось списать предмет.")
        await state.clear()
        return

    muted_text = ""
    if text and await message_block_applies(target_id, from_user):
        muted_text = text
        text = ""
        await log_action(from_user, "message_blocked", target_id,
                         f"передача {amount} шт. «{data['item_name']}», текст: {muted_text}")

    target_user = await get_user(target_id)
    target_name = f"@{target_user['username']}" if target_user and target_user['username'] else f"#{target_id}"
    await state.clear()

    sender_label = message.from_user.first_name or f"#{from_user}"
    if message.from_user.username:
        sender_label += f" (@{message.from_user.username})"

    # Оповещение получателю
    note = (
        f"📦 Тебе передали: {amount} шт. «{data['item_name']}»\n"
        f"От: {sender_label}"
    )
    if text:
        note += f"\n📨 Сообщение: «{text}»"
    try:
        await message.bot.send_message(target_id, note)
    except Exception:
        pass

    reply = (
        f"✅ Ты передал {amount} шт. «{data['item_name']}» игроку {target_name}!"
    )
    if text:
        reply += f"\n📨 Сообщение: «{text}»"
    if muted_text:
        reply += f"\n🚫 {t('blacklist.muted_notice')}"
    await message.answer(reply, reply_markup=await main_menu_kb(message.from_user.id))