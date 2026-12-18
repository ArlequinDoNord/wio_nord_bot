"""DoT врага от яда «Бутылочки» в боях (лес, шахта; остальные движки — позже).

Правила одни для всех движков:
- удар игрока попал и яд на оружии активен — яд накладывается на врага с шансом;
- DoT врага тикает сразу после удара игрока и снимает HP врага;
- неубиваемые (Белый Волк, Неясыть) не опускаются ниже 1 HP: их выход из боя
  (ярость волка, отлёт неясыти) решает собственная механика движка.

Состояние хранится в battle['enemy_dots'] — словарь {вид: {dmg, ticks}}.
"""
import random

from database.db import get_equipped_weapon, get_weapon_poison
from utils import effects
from utils.localization import t

UNKILLABLE_FLOOR = 1


async def roll_bottle_poison(user_id: int, battle: dict, resist: dict | None = None) -> str:
    """Попадание игрока: с шансом накладывает яд из «Бутылочки» на врага.

    resist — сопротивления врага (effects.parse_resist), если известны.
    Возвращает строку для лога боя (с переводом строки) или пустую строку.
    """
    from bot.handlers.dungeon import WEAPON_DOT_TICKS
    weapon = await get_equipped_weapon(user_id)
    if not weapon:
        return ""
    poison = await get_weapon_poison(user_id, weapon['id'])
    if not poison:
        return ""
    if effects.is_immune(resist, 'poison'):
        return ""
    chance = effects.effective_chance(int(poison['chance']), resist, 'poison')
    if random.randint(1, 100) > chance:
        return ""
    dots = dict(battle.get('enemy_dots') or {})
    effects.apply_dot(dots, 'poison', int(poison['dmg']), WEAPON_DOT_TICKS)
    battle['enemy_dots'] = dots
    return t("battle.weapon.dot_applied", emoji="☠️", attack=t("battle.weapon.attack.poison"),
             label=t("battle.weapon.label.poison"), dmg=int(poison['dmg']),
             ticks=WEAPON_DOT_TICKS) + "\n\n"


def tick_enemy_dots(battle: dict, hp_key: str, unkillable: bool = False) -> str:
    """Тик DoT врага: снимает HP с battle[hp_key], возвращает строку лога (или '')."""
    dots = dict(battle.get('enemy_dots') or {})
    if not dots:
        return ""
    dmg, parts = effects.tick_dots(dots)
    battle['enemy_dots'] = dots
    if dmg <= 0:
        return ""
    before = int(battle.get(hp_key) or 0)
    after = max(UNKILLABLE_FLOOR if unkillable else 0, before - dmg)
    battle[hp_key] = after
    battle['dealt'] = battle.get('dealt', 0) + max(0, before - after)
    return "".join(
        t(f"battle.enemy.dot_tick.{kind}", emoji="☠️", dmg=d) + "\n\n"
        for kind, d in parts if d > 0)
