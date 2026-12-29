"""Единые правила зелий в бою (все бои, кроме дуэлей и КВП).

Здесь только чистая логика без БД и Telegram: сколько лечится, можно ли применить,
сколько ОД даёт вода. Обработчики боёв подключают эти функции.

Правила:
- зелья стоят в слотах potion1/potion2; во время забега подземелья/куба слоты не меняются
  (см. db.in_dungeon_run), пополнение идентичным зельем из врага увеличивает количество;
- лечение, которое уже не нужно (HP полный), не тратит предмет;
- склянка ОМС наполняется у озера в кубе и даёт ту же воду, что и озеро: HP и ОД.
"""
import config


def heal_amount(heal: int, hp: int, hp_max: int) -> int:
    """Сколько HP вернёт зелье с числом heal при текущем hp (не выше hp_max)."""
    if heal <= 0:
        return 0
    return max(0, min(int(hp_max), int(hp) + int(heal)) - int(hp))


def scaled_heal(base: int, mult: float, bonus_pct: int) -> int:
    """Итоговое лечение: базовое × множитель лимита/обморожения × (100 + бонусы %)/100, минимум 1."""
    return max(1, round(int(base) * mult * (100 + int(bonus_pct)) / 100))


def can_heal(heal: int, hp: int, hp_max: int) -> bool:
    """Тратить ли зелье: есть ли смысл лечить (HP не полный)."""
    return heal_amount(heal, hp, hp_max) > 0


async def grant_water_ap(user_id: int, item_name: str) -> int:
    """Склянка кристально чистой воды даёт ОД в любом бою (как у озера). Возвращает начисленные ОД."""
    if item_name != config.OMS_WATER_FLASK_NAME:
        return 0
    from database.db import add_ap
    await add_ap(user_id, int(config.CUBE_WATER_AP), "Склянка кристально чистой воды")
    return int(config.CUBE_WATER_AP)


def water_restore(hp: int, hp_max: int) -> tuple:
    """(HP, ОД) от склянки кристально чистой воды: как у озера в кубе."""
    return heal_amount(config.CUBE_WATER_HEAL, hp, hp_max), int(config.CUBE_WATER_AP)
