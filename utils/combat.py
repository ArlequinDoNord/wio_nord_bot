import random

from config import ESCAPE_BASE_CHANCE, ESCAPE_HP_BONUS, DUNGEON_SMOKE_ESCAPE


def roll_dice(sides: int = 20) -> int:
    """Бросок кубика (d20 по умолчанию)."""
    return random.randint(1, sides)


def calculate_attack(damage_base: int, modifier: int = 0) -> int:
    """Итоговый урон = базовый урон + модификатор снаряжения + бросок d6."""
    bonus = roll_dice(6)
    return max(1, damage_base + modifier + bonus)


def calculate_enemy_damage(attack_power: int) -> int:
    """Урон от врага = сила атаки + бросок d4."""
    bonus = roll_dice(4)
    return max(1, attack_power + bonus)


def roll_dodge(dodge_percent: int) -> bool:
    """True, если уклонение сработало (шанс dodge_percent %). 0 — никогда не уклоняется."""
    if not dodge_percent or dodge_percent <= 0:
        return False
    return random.randint(1, 100) <= dodge_percent


def escape_chance(player_hp_percent: float, dice_roll: int = None, smoke_used: bool = False,
                  percent_mult: float = 1.0) -> bool:
    """
    Шанс убежать (d20, шаг 5%):
    - с дымовой шашкой — DUNGEON_SMOKE_ESCAPE% (95% → успех на броске 1–19);
    - без неё — ESCAPE_BASE_CHANCE% + (1 − hp) × ESCAPE_HP_BONUS: от 25% при
      полном HP до 45% на грани смерти.
    percent_mult — множитель шанса (напр. 0.5 для «очень пьян»), применяется
    к итоговому проценту ДО перевода в d20.
    """
    if dice_roll is None:
        dice_roll = roll_dice(20)
    if smoke_used:
        percent = DUNGEON_SMOKE_ESCAPE * percent_mult
        success = max(1, min(20, percent * 20 // 100))
        return dice_roll <= success
    base_percent = ESCAPE_BASE_CHANCE + int((1.0 - player_hp_percent) * ESCAPE_HP_BONUS)
    percent = base_percent * percent_mult
    success = max(1, min(20, percent * 20 // 100))
    return dice_roll <= success


def calculate_escape_damage() -> int:
    """Штрафной удар при неудачном побеге."""
    return roll_dice(8)


def get_enemy_attack_text(enemy_name: str, damage: int, player_hp: int, player_hp_max: int = 100) -> str:
    """Текст атаки врага. player_hp_max — максимум HP пилота в этом бою (100 + бонусы наград)."""
    from utils.localization import t
    return t("battle.enemy_attack", enemy=enemy_name, dmg=damage, hp=player_hp, hpmax=player_hp_max)


def get_player_attack_text(player_damage: int, enemy_name: str, enemy_hp: int, enemy_max_hp: int) -> str:
    """Текст атаки игрока."""
    from utils.localization import t
    bar = _hp_bar(enemy_hp, enemy_max_hp)
    return t("battle.player_attack", dmg=player_damage, bar=bar)


def get_enemy_attack_text_boss(boss_name: str, damage: int, player_hp: int, player_hp_max: int = 100) -> str:
    """Текст атаки босса."""
    from utils.localization import t
    return t("battle.boss_attack", boss=boss_name, dmg=damage, hp=player_hp, hpmax=player_hp_max)


def _hp_bar(current: int, maximum: int, length: int = 10) -> str:
    """Генерация полоски HP."""
    filled = int(length * current / maximum) if maximum > 0 else 0
    bar = "█" * filled + "░" * (length - filled)
    return f"[{bar}] {current}/{maximum}"


def get_enemy_bar(current: int, maximum: int, length: int = 10) -> str:
    """Полоска HP врага с числом."""
    filled = int(length * current / maximum) if maximum > 0 else 0
    bar = "█" * filled + "░" * (length - filled)
    return f"👾 HP врага: [{bar}] {current}/{maximum}"


def room_type_roll() -> str:
    """
    Определяет тип комнаты:
    - enemy (60%)
    - resource (25%)
    - empty (15%)
    """
    roll = roll_dice(100)
    if roll <= 60:
        return "enemy"
    elif roll <= 85:
        return "resource"
    else:
        return "empty"


def resource_amount(floor: int) -> int:
    """Количество НМ за ресурсную комнату (зависит от этажа)."""
    return random.randint(3, 8) + floor * 2
