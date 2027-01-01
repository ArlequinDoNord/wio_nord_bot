"""Лут врагов ледяного куба (решение владельца 2026-12-30).

Таблица: ключ врага → список (предмет, шанс %, количество). Шанс — за одну победу.
Общий лут (COMMON_LOOT) падает со всех врагов куба, кроме снежного барса (он союзник).
«once» — предмет выдаётся не больше одного раза на пилота за всё время.
"""
import random

COMMON_LOOT = (
    ("Морозная пыль севера", {"basic": 10, "strong": 15, "boss": 20}),
    ("Странная нить", {"basic": 10, "strong": 15, "boss": 20}),
    ("Обрывок страницы", {"basic": 10, "strong": 15, "boss": 20}),
)

# (предмет, шанс %, количество, once)
ENEMY_LOOT = {
    "cube_basic_1": (
        ("Снежный мандарин", 2, 1, False),
        ("Искрящаяся сосулька", 2, 1, False),
        ("Маленький осколок изначального льда", 3, 1, False),
    ),
    "cube_basic_2": (
        ("Снежная сова", 2, 1, False),
        ("Морозный колокольчик", 2, 1, False),
        ("Страница древней книги", 3, 1, False),
        ("Бутылёк с чернилами", 3, 1, False),
        ("Писчее перо", 3, 1, False),
    ),
    "cube_basic_3": (
        ("Застывший огонёк", 2, 1, False),
        ("Северный волчонок", 2, 1, False),
        ("Маленький осколок изначального льда", 3, 1, False),
    ),
    "cube_strong_1": (
        ("Парящий ворон", 4, 1, False),
        ("Главная шестерня", 7, 1, False),
        ("Древняя пружина", 7, 1, False),
        ("Ёмкость с густым маслом", 7, 1, False),
        ("Управляющий контур", 7, 1, False),
        ("Древняя батарея", 7, 1, False),
        ("Маленький осколок изначального льда", 5, 1, False),
        ("Шлем Морозного Сенешаля", 4, 1, False),
    ),
    "cube_strong_2": (
        ("Башня оплота", 4, 1, False),
        ("Саперная лопатка специальная", 3, 1, False),
        ("Ботинки Морозного Сенешаля", 3, 1, False),
        ("Маленький осколок изначального льда", 5, 1, False),
    ),
    "cube_strong_3": (
        ("Снежный пик", 4, 1, False),
        ("Игрушечный самолётик", 4, 1, False),
        ("Кусок пушистой искрящейся шерсти", 20, 1, False),
        ("Коготь", 20, 1, False),
        ("Маленький осколок изначального льда", 5, 1, False),
        ("Перчатки Морозного Сенешаля", 3, 1, False),
    ),
    "cube_sub_boss": (
        ("Маленький осколок изначального льда", 25, 1, False),
        ("Долговой мешок", 50, 1, False),
        ("Штаны Морозного Сенешаля", 15, 1, False),
        ("Куртка Морозного Сенешаля", 15, 1, False),
        ("Железная руда", 30, 1, False),
        ("Снежная костяника", 30, 1, False),
        ("Игла признания", 20, 1, False),
    ),
    "cube_boss": (
        ("Эссенция расслоения", 1, 1, False),
        ("Ключ ледяного куба", 1, 1, False),
        ("Загадочная сфера непонятной природы", 2, 1, True),
        ("Витой посох Морозного Сенешаля", 3, 1, False),
    ),
}


def _group(enemy_key: str) -> str:
    if enemy_key == "cube_boss":
        return "boss"
    if enemy_key == "cube_sub_boss":
        return "boss"
    if enemy_key.startswith("cube_strong"):
        return "strong"
    return "basic"


def roll_loot(enemy_key: str, rng=None) -> list:
    """Выпавшие предметы за одну победу: [(название, количество, once)]. Пустой список для барса."""
    if enemy_key == "cube_bars":
        return []
    rng = rng or random.SystemRandom()
    group = _group(enemy_key)
    drops = []
    for name, by_group in COMMON_LOOT:
        if rng.random() * 100.0 < by_group[group]:
            drops.append((name, 1, False))
    for name, chance, qty, once in ENEMY_LOOT.get(enemy_key, ()):
        if rng.random() * 100.0 < chance:
            drops.append((name, qty, once))
    return drops


def all_loot_names() -> set:
    names = {name for name, _ in COMMON_LOOT}
    names.update(entry[0] for entries in ENEMY_LOOT.values() for entry in entries)
    return names
