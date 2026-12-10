"""Разделка рыбы и мяса на кухне: требуха, ломтики, филе и изысканное филе.

Каждый выбранный предмет при разделке даёт требуху (всегда) и один продукт:
ломтики (2–4 штуки), рыбное/мясное филе (1) или изысканное филе (1). Шансы зависят от
редкости рыбы или от вида животного. Филе в ломтики перерабатывается в одну сторону:
филе — 4 ломтика, изысканное филе — 7 ломтиков.
"""
import random

from database.db import (
    get_item_by_name, get_user, add_inventory_item, remove_inventory_item, remove_ap, add_ap,
    log_activity, has_processing_skill, get_cuttable_qty, consume_cuttable,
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

# Съедобные грибы по редкости (решение владельца 2026-12-09): шансы те же, что у рыбы.
MUSHROOM_TIER = {
    "Опёнок": 1, "Подберёзовик": 1, "Лисичка": 1, "Трутовик берёзовый": 1, "Зимний опёнок": 1,
    "Белый гриб": 2, "Чага": 2, "Вешенка устричная": 2,
    "Гиропор": 3, "Дрожалка оранжевая": 3,
    "Ежовик гребенчатый": 4, "Шепот Ильмы": 4,
}
MUSH_CUT_TABLE = {
    1: {"fillet": 0, "exquisite": 0},
    2: {"fillet": 45, "exquisite": 5},
    3: {"fillet": 25, "exquisite": 45},
    4: {"fillet": 25, "exquisite": 75},
}
MUSH_PRODUCTS = {
    "guts": None, "slices": "Грибные кубики",
    "fillet": "Грибные дольки", "exquisite": "Изысканные грибные слайсы",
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
    ("Грибные кубики", "Кубики из съедобного гриба: базовый ингредиент для блюд из грибов.", 0, 8, 1),
    ("Грибные дольки", "Дольки из съедобного гриба средней редкости.", 0, 40, 2),
    ("Изысканные грибные слайсы", "Слайсы из самого редкого съедобного гриба.", 0, 150, 3),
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
    if name in MUSHROOM_TIER:
        return "mush", MUSH_CUT_TABLE[MUSHROOM_TIER[name]]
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
    CRAFTING.add(user_id)
    try:
        return await _process_cutting(user_id, item_id, mode, rng, clan_id)
    finally:
        CRAFTING.discard(user_id)


async def _process_cutting(user_id: int, item_id: int, mode: str, rng, clan_id) -> dict:
    rng = rng or random
    item = await get_item_by_name_by_id(item_id)
    if not item:
        raise CraftError("❌ Предмет не найден.")
    inv = await get_cuttable_qty(user_id, item_id)
    if inv <= 0:
        raise CraftError("❌ У тебя нет такого предмета.")
    kind, table = await cut_kind(item)
    if not kind:
        raise CraftError("❌ Это нельзя разделать.")
    skill = {"fish": "fish_cut", "meat": "meat_cut"}.get(kind, "mush_cut")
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

    products = {"fish": FISH_PRODUCTS, "meat": MEAT_PRODUCTS}.get(kind, MUSH_PRODUCTS)
    guts_count = count if kind != "mush" else 0
    outcomes = {"guts": guts_count, "slices": 0, "fillet": 0, "exquisite": 0}
    slices = 0
    for _ in range(count):
        out = roll_cut(table, rng)
        if out == "slices":
            slices += rng.randint(*SLICES_RANGE)
            outcomes["slices"] += 1
        else:
            outcomes[out] += 1

    if not await remove_ap(user_id, ap_cost, reason=f"разделка ({item['name']} x{count})"):
        raise CraftError("❌ Не хватает ОД!")
    if not await consume_cuttable(user_id, item_id, count):
        await add_ap(user_id, ap_cost, reason="возврат ОД: разделка не состоялась")
        raise CraftError("❌ Не удалось списать предмет.")

    for key, qty in (("guts", guts_count), ("fillet", outcomes["fillet"]), ("exquisite", outcomes["exquisite"])):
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
            "fillet": outcomes["fillet"], "exquisite": outcomes["exquisite"], "guts": guts_count}


# Конвертация только вниз по цене: дорогой расходник → больше дешёвых (обратно нельзя).
CONVERT_DOWN = {
    "Изысканное рыбное филе": ("Рыбные ломтики", 7),
    "Рыбное филе": ("Рыбные ломтики", 4),
    "Изысканное мясное филе": ("Мясные ломтики", 7),
    "Мясное филе": ("Мясные ломтики", 4),
    "Изысканные грибные слайсы": ("Грибные дольки", 2),
    "Грибные дольки": ("Грибные кубики", 4),
}


async def convert_down(user_id: int, item_id: int, count: int = 1) -> dict:
    """Конвертация расходника в более дешёвый: слайсы → 2 дольки, дольки → 4 кубика, филе → ломтики (4/7)."""
    item = await get_item_by_name_by_id(item_id)
    if not item:
        raise CraftError("❌ Предмет не найден.")
    if item["name"] not in CONVERT_DOWN:
        raise CraftError("❌ Этот предмет нельзя конвертировать.")
    target_name, per = CONVERT_DOWN[item["name"]]
    inv = await get_inventory_qty(user_id, item_id)
    if inv < count:
        raise CraftError("❌ Недостаточно предметов в инвентаре.")
    if not await remove_inventory_item(user_id, item_id, count):
        raise CraftError("❌ Не удалось списать предмет.")
    target = await get_item_by_name(target_name)
    total = per * count
    if target:
        await add_inventory_item(user_id, int(target["id"]), total)
    return {"item_name": item["name"], "result": target_name, "count": total}


async def convert_fillet_to_slices(user_id: int, item_id: int, count: int = 1) -> dict:
    """Совместимость: филе → ломтики (см. convert_down)."""
    out = await convert_down(user_id, item_id, count)
    return {"item_name": out["item_name"], "slices": out["count"]}


async def get_item_by_name_by_id(item_id: int):
    from database.db import get_item
    row = await get_item(int(item_id))
    return dict(row) if row else None


async def grind_candidates(user_id: int) -> list:
    """Предметы из инвентаря, которые можно измельчить (понизить на один уровень)."""
    from database.db import get_inventory, process_food_expiry
    await process_food_expiry(user_id)
    out = []
    for item in await get_inventory(user_id):
        if int(item.get("quantity") or 0) > 0 and item["name"] in CONVERT_DOWN:
            out.append(dict(item))
    return out


async def get_inventory_qty(user_id: int, item_id: int) -> int:
    from database.db import get_inventory_item
    row = await get_inventory_item(user_id, int(item_id))
    return int((row or {}).get("quantity") or 0)


async def cut_candidates(user_id: int, kind: str) -> list:
    """Предметы для разделки вида kind (fish/meat/mush): инвентарь плюс свежие уловы рыбы."""
    from database.db import get_inventory, get_fish_catches, get_item, process_food_expiry
    await process_food_expiry(user_id)
    stock = {}
    for item in await get_inventory(user_id):
        row = dict(item)
        if int(row.get("quantity") or 0) > 0:
            stock[row["id"]] = row
    for catch in await get_fish_catches(user_id):
        if catch["item_id"] in stock:
            stock[catch["item_id"]]["quantity"] += 1
        else:
            row = dict(await get_item(catch["item_id"]))
            row["quantity"] = 1
            stock[row["id"]] = row
    out = []
    for row in stock.values():
        k, _ = await cut_kind(row)
        if k == kind:
            out.append(row)
    return out
