"""Разделка рыбы и мяса на кухне: требуха, ломтики, филе и изысканное филе.

Каждый выбранный предмет при разделке даёт требуху (всегда) и один продукт:
ломтики (2–4 штуки), рыбное/мясное филе (1) или изысканное филе (1). Шансы зависят от
редкости рыбы или от вида животного. Филе в ломтики перерабатывается в одну сторону:
филе — 4 ломтика, изысканное филе — 7 ломтиков.
"""
import random

from database.db import (
    get_item_by_name, get_user, add_inventory_item, remove_inventory_item, remove_ap,
    log_activity, has_processing_skill,
)
from utils.crafting import CRAFTING, CraftError

CUT_AP_COST = 1
SLICES_RANGE = (2, 4)
FILLET_TO_SLICES = 4
EXQUISITE_TO_SLICES = 7

# Рыба по редкости: шансы (%) на филе и изысканное филе; остальное — ломтики.
# Редкость 4 (Светящаяся форель): 75% изысканное филе, 25% обычное филе, ломтиков нет.
FISH_CUT_TABLE = {
    1: {"fillet": 0, "exquisite": 0},
    2: {"fillet": 45, "exquisite": 5},
    3: {"fillet": 25, "exquisite": 45},
    4: {"fillet": 25, "exquisite": 75},
}

# Мясо по источнику. Змея и кабан — одна таблица (как по шансам мяса кабана).
MEAT_CUT_TABLE = {
    "boar": {"fillet": 3, "exquisite": 0},
    "mollusk": {"fillet": 40, "exquisite": 5},
    "bear": {"fillet": 40, "exquisite": 5},
}
MEAT_SOURCE = {
    "Мясо кабана": "boar",
    "Мясо змеи": "boar",
    "Мясо моллюска": "mollusk",
    "Мясо медведя": "bear",
}

FISH_PRODUCTS = {
    "guts": "Рыбная требуха", "slices": "Рыбные ломтики",
    "fillet": "Рыбное филе", "exquisite": "Изысканное рыбное филе",
}
MEAT_PRODUCTS = {
    "guts": "Требуха", "slices": "Мясные ломтики",
    "fillet": "Мясное филе", "exquisite": "Изысканное мясное филе",
}

CUT_ITEM_SEEDS = [
    # (имя, описание, цена, продажа, редкость)
    ("Рыбная требуха", "Внутренности рыбы. Получается при любой разделке рыбы.", 0, 2, 1),
    ("Рыбные ломтики", "Тонкие ломтики рыбы — базовая позиция с самой частой рыбы.", 0, 10, 1),
    ("Рыбное филе", "Филе из рыбы, которую ловят реже. Из него можно нарезать ломтики.", 0, 60, 2),
    ("Изысканное рыбное филе", "Филе из самой редкой рыбы. Нужно для изысканных блюд.", 0, 200, 3),
    ("Требуха", "Внутренности животного или моллюска. Получается при любой разделке мяса.", 0, 3, 1),
    ("Мясные ломтики", "Тонкие ломтики мяса — базовая позиция.", 0, 12, 1),
    ("Мясное филе", "Мясное филе — редкий результат разделки. Из него можно нарезать ломтики.", 0, 70, 2),
    ("Изысканное мясное филе", "Изысканное мясное филе — самый редкий результат разделки.", 0, 220, 3),
]


def roll_cut(table: dict, rng=None) -> str:
    """Исход разделки одной рыбы или одного мяса: 'exquisite', 'fillet' или 'slices'."""
    rng = rng or random
    r = rng.random() * 100
    if r < table["exquisite"]:
        return "exquisite"
    if r < table["exquisite"] + table["fillet"]:
        return "fillet"
    return "slices"


async def cut_kind(item: dict):
    """('fish', table) для рыбы, ('meat', table) для мяса, иначе (None, None)."""
    name = item.get("name") or ""
    if name in MEAT_SOURCE:
        return "meat", MEAT_CUT_TABLE[MEAT_SOURCE[name]]
    from database.db import is_water_fish_name
    if await is_water_fish_name(name):
        return "fish", FISH_CUT_TABLE.get(int(item.get("rarity") or 1), FISH_CUT_TABLE[3])
    return None, None


async def process_cutting(user_id: int, item_id: int, mode: str = "1", rng=None, clan_id: int = None) -> dict:
    """Разделка 1 или всех предметов выбранного вида: требуха + продукт на каждый предмет."""
    if user_id in CRAFTING:
        raise CraftError("⏳ Уже готовишься!")
    rng = rng or random
    item = await get_item_by_name_by_id(item_id)
    if not item:
        raise CraftError("❌ Предмет не найден.")
    inv = await get_inventory_qty(user_id, item_id)
    if inv <= 0:
        raise CraftError("❌ У тебя нет такого предмета.")
    kind, table = await cut_kind(item)
    if not kind:
        raise CraftError("❌ Это нельзя разделать.")
    skill = "fish_cut" if kind == "fish" else "meat_cut"
    from database.db import clan_has_cutting_skill, get_clan_member_role
    clan_ok = (bool(clan_id) and bool(await get_clan_member_role(clan_id, user_id))
               and await clan_has_cutting_skill(clan_id, skill))
    if not clan_ok and not await has_processing_skill(user_id, skill):
        raise CraftError("❌ Нужен рецепт разделки. Купи его в магазине (категория «Рецепты») и изучи.")

    count = inv if mode == "all" else max(1, min(inv, int(mode) if str(mode).isdigit() else 1))
    ap_cost = count * CUT_AP_COST
    have_ap = int(((await get_user(user_id)) or {}).get("ap") or 0)
    if have_ap < ap_cost:
        raise CraftError(f"❌ Не хватает ОД: нужно {ap_cost} ОД, а у тебя {have_ap} ОД.")

    products = FISH_PRODUCTS if kind == "fish" else MEAT_PRODUCTS
    outcomes = {"guts": count, "slices": 0, "fillet": 0, "exquisite": 0}
    slices = 0
    for _ in range(count):
        out = roll_cut(table, rng)
        if out == "slices":
            slices += rng.randint(*SLICES_RANGE)
            outcomes["slices"] += 1
        else:
            outcomes[out] += 1

    if not await remove_inventory_item(user_id, item_id, count):
        raise CraftError("❌ Не удалось списать предмет.")
    if not await remove_ap(user_id, ap_cost, reason=f"разделка ({item['name']} x{count})"):
        await add_inventory_item(user_id, item_id, count)
        raise CraftError("❌ Не хватает ОД!")

    for key, qty in (("guts", count), ("fillet", outcomes["fillet"]), ("exquisite", outcomes["exquisite"])):
        if qty > 0:
            produced = await get_item_by_name(products[key])
            if produced:
                await add_inventory_item(user_id, int(produced["id"]), qty)
    if slices > 0:
        produced = await get_item_by_name(products["slices"])
        if produced:
            await add_inventory_item(user_id, int(produced["id"]), slices)

    await log_activity(
        user_id, "crafting",
        f"Разделал «{item['name']}» x{count} (−{ap_cost} ОД): требуха {count}, "
        f"ломтики {slices}, филе {outcomes['fillet']}, изысканное {outcomes['exquisite']}")
    return {"item_name": item["name"], "count": count, "slices": slices,
            "fillet": outcomes["fillet"], "exquisite": outcomes["exquisite"], "guts": count}


async def convert_fillet_to_slices(user_id: int, item_id: int, count: int = 1) -> dict:
    """Филе в ломтики (одна сторона): рыбное/мясное филе — 4 ломтика, изысканное — 7."""
    item = await get_item_by_name_by_id(item_id)
    if not item:
        raise CraftError("❌ Предмет не найден.")
    per = EXQUISITE_TO_SLICES if item["name"] in ("Изысканное рыбное филе", "Изысканное мясное филе") else (
        FILLET_TO_SLICES if item["name"] in ("Рыбное филе", "Мясное филе") else 0)
    if not per:
        raise CraftError("❌ Это не филе.")
    inv = await get_inventory_qty(user_id, item_id)
    if inv < count:
        raise CraftError("❌ Недостаточно филе в инвентаре.")
    if not await remove_inventory_item(user_id, item_id, count):
        raise CraftError("❌ Не удалось списать филе.")
    slices_name = "Рыбные ломтики" if "рыб" in item["name"].lower() else "Мясные ломтики"
    slices_item = await get_item_by_name(slices_name)
    total = per * count
    if slices_item:
        await add_inventory_item(user_id, int(slices_item["id"]), total)
    return {"item_name": item["name"], "slices": total}


async def get_item_by_name_by_id(item_id: int):
    from database.db import get_item
    row = await get_item(int(item_id))
    return dict(row) if row else None


async def get_inventory_qty(user_id: int, item_id: int) -> int:
    from database.db import get_inventory_item
    row = await get_inventory_item(user_id, int(item_id))
    return int((row or {}).get("quantity") or 0)
