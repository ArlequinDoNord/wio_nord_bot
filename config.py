import os
from dotenv import load_dotenv

load_dotenv()

# Версия и заметки живут в version.py (см. комментарий там): бамп не трогает этот файл.
from version import VERSION, VERSION_NOTES, PREV_VERSION, PREV_VERSION_NOTES  # noqa: F401
# ── Буклет туриста ─────────────────────────────────────────────────────────────
TOURIST_BOOKLET_NAME = "Буклет туриста"
TOURIST_BOOKLET_DESCRIPTION = ("Печатная карта Нордхайма для гостей города. "
                               "Просматривай превью городских локаций — и отмечай их в "
                               "буклете. Собери все 9 и получи награду от командования.")
TOURIST_BOOKLET_PRICE = 1
TOURIST_BOOKLET_SELL_PRICE = 0  # буклет не продаётся (иначе чек-лист теряется)
TOURIST_BOOKLET_AWARD = "Опытный турист"
TOURIST_BOOKLET_AWARD_EMOJI = "🧭"
TOURIST_BOOKLET_AWARD_DESCRIPTION = ("Посетил все городские локации Нордхайма по "
                                     "«Буклету туриста». Знак почётного гостя города.")
TOURIST_BOOKLET_REWARD_NM = 20
TOURIST_BOOKLET_REWARD_TX = "booklet"
# Городские локации буклета (ключи `locations`). Превью доступно всем, поэтому
# турист тоже может отметить каждую.
TOURIST_BOOKLET_LOCATIONS = (
    "townhall", "library", "park", "gossmi", "bank",
    "kvp", "hq", "contracts", "nii",
)

# Клан-холл (проект)
# Открыт с v0.39.8 (Фазы 1–8 готовы, смоки 158–171 зелёные; подробности — CLAN_HALL.md).
CLAN_HALL_ENABLED = True

# Земельный налог клан-холла: платит глава клана из личных НМ, уходит в казну государства.
# Ставка в месяц по типу здания. Клан из CLAN_LAND_TAX_EXEMPT_IDS не платит (первый построенный замок).
CLAN_LAND_TAX = {"house": 150, "manor": 350, "castle": 1000}
CLAN_LAND_TAX_EXEMPT_IDS = (12,)  # ВС НОРДХАЙМА
# Каждый месяц долга блокирует одно расширение (по порядку слотов); при этом сроке вход в замок закрыт.
CLAN_LAND_TAX_CASTLE_LOCK_MONTHS = 3

# Случайные встречи при входе в городскую локацию (скелет, utils/encounters.py).
# Выключено: пока ENCOUNTERS_ENABLED = False, вход в локацию не меняется (ни ролла, ни записи в БД).
ENCOUNTERS_ENABLED = False
ENCOUNTER_CHANCE = 0.10
ENCOUNTER_DAILY_CAP = 3
ENCOUNTER_COOLDOWN_MIN = 30

# Резерв ВВС: метка пилотов, которые давно не заходили в бота (v0.43.25).
# Отсчитывается от users.last_active (epoch, сек); 0/NULL — никогда не входил,
# такой пилот тоже считается неактивным. Показывается в пуле резерва (штаб и админка).
RESERVE_STALE_DAYS = 7
RESERVE_STALE_ICON = "⚪"

# --- Огненный Лабиринт: враги (Фаза 2, ТЗ — FIRE_EVENT.md §4) ---
FIRELAB_SCARECROW_HP = 25
FIRELAB_SCARECROW_DMG = (3, 5)
FIRELAB_SCARECROW_DODGE = 10
FIRELAB_SCARECROW_ARMOR = 1               # броня Пугала (стены соломы)
FIRELAB_APPLE_CHILD_HP = 27
FIRELAB_APPLE_CHILD_DMG = (2, 4)
FIRELAB_APPLE_CHILD_DODGE = 9
FIRELAB_CROW_HP = 16
FIRELAB_CROW_DMG = (2, 4)
FIRELAB_CROW_DODGE = 20
FIRELAB_GHOST_HP = 24
FIRELAB_GHOST_DMG = (2, 4)
FIRELAB_GHOST_DODGE = 15
FIRELAB_HUB_DODGE = FIRELAB_GHOST_DODGE
FIRELAB_HUB_HP = FIRELAB_GHOST_HP
FIRELAB_HUB_DMG = FIRELAB_GHOST_DMG
FIRELAB_PUMPKIN_HP = 60
FIRELAB_PUMPKIN_DMG = (4, 7)
FIRELAB_PUMPKIN_DODGE = 5
FIRELAB_PUMPKIN_ARMOR = 2                 # броня босса

# Имена предметов праздника, используемые в сидах врагов (Ф5) — объявлены
# раньше самих сидов; перечень см. ниже (Ф3/Ф4). Дублирование осознанное.
FIRE_LAB_PIE_NAME = "Кусочек тыквенного пирога"
FIRE_LAB_CANDY_NAME = "Леденец языков пламени"
FIRE_LAB_HAY_NAME = "Пучок сена"
FIRE_LAB_BRANCH_NAME = "Ветка дерева"
FIRE_LAB_RECIPE_NAME = "Рецепт: Тыквенный пирог"
RECIPE_SCRAP_PRICE = 5  # НМ за штуку: лишняя копия уже выученного рецепта (не ниже sell_price)

# ── Снежки (зима) ──
SNOW_SEASON_START_MSK = "2026-12-01 10:00"  # начало сезона по МСК (оповещение и кнопка в городе)
SNOW_LEPKA_AP = 3          # ОД за то, чтобы слепить снежок
SNOW_TARGET_DAYS = 10      # в цель можно кидать пилотов, заходивших в бота за последние N суток
SNOW_BASE_HIT = 60         # базовый шанс попадания, %
SNOW_HIT_MIN = 5           # пол шанса, %
SNOW_HIT_MAX = 95          # потолок шанса, %
SNOW_ACC_PER_LEVEL = 3     # +точность за каждый уровень достижения «Снежки», п.п.

# ── Журналы ──
ACTIVITY_LOG_RETENTION_DAYS = 60  # activity_log: записи старше N суток удаляются раз в сутки (main.py)
# Страховка роста журналов (чистка раз в сутки, main.py). Сроки предварительные:
# пересмотреть после анализа реального роста таблиц (PLAN.md, «Логирование»).
COMBAT_LOG_RETENTION_DAYS = 60
SALE_LOG_RETENTION_DAYS = 90
ITEM_TRANSFERS_RETENTION_DAYS = 180
ENCOUNTERS_LOG_RETENTION_DAYS = 90
CRAFT_LOG_RETENTION_DAYS = 180  # craft_log: журнал крафта (экономика); economy_snapshot не чистится
# Яд из «Бутылочки с ядом» на оружии: шанс наложить яд при ударе, урон за ход, бои действия.
POISON_BOTTLE_NAME = "Бутылочка с ядом"
WEAPON_POISON_CHANCE = 40
WEAPON_POISON_DMG = 3
WEAPON_POISON_FIGHTS = 5

# ── Баф «Активный пилот» ──
WINTER_ROD_NAME = "Удочка для зимней рыбалки"  # зимой озеро во льду: заброс только через лунку этой удочкой
ACTIVE_PILOT_MIN_TROOPS = 50   # очков за игровые сутки (как «за сутки» в отчёте), чтобы получить баф
ACTIVE_PILOT_AP_DISCOUNT = 1   # скидка ОД на все активности, требующие ОД (минимум 1 ОД)
FIRE_PUMPKIN_SEED_NAME = "Семечко тыквы"      # посадка в кадку / клан. сад
FIRE_CROW_FEATHER_NAME = "Перо ворона"        # ресурс (дроп стража? — Ф5)
FIRE_WIRE_NAME = "Моток железной проволоки"   # ингредиент трости
FIRE_EGGS_NAME = "Яйца"                       # ингредиент пирога (x2)
FIRE_CROWN_NAME = "Огненный венец"            # голова: броня 2, лечение +25%
FIRE_CLOAK_NAME = "Плащ Памяти"               # тело: броня 2, уклон +5%
FIRE_GLOVES_NAME = "Перчатки стража посевов"  # руки: броня 2, уклон +3%
FIRE_KEYS_NAME = "Вилы"                       # оружие: +2 к удару, кровотечение
FIRE_FLAME_DEVICE_NAME = "Ручное пламенеющее устройство"   # ингредиент трости

# Улучшение вил на верстаке (решение владельца 2026-12-20): инструмент покупается один раз,
# в крафте не расходуется (см. RECIPE_TOOL_NAMES).
ENGRAVE_TOOL_NAME = "Базовый гравировальный инструмент"
ENGRAVE_TOOL_PRICE = 150
ENGRAVE_TOOL_HOLD_LIMIT = 1
VILY_UPG_NAME = "Боевые северные вилы"
VILY_UPG_DMG = 3                 # +1 к базовому урону вил
VILY_UPG_BLEED_P = 20            # шанс кровотечения, было 15
VILY_UPG_BLEED_DMG = 3           # урон кровотечения, было 2
VILY_UPG_RECIPE_PRICE = 300
RECIPE_TOOL_NAMES = frozenset({ENGRAVE_TOOL_NAME})

FIRELAB_SCARECROW_SEED = {
    "key": "scarecrow",
    "spot": "firelab",
    "name": "Пугало",
    "hp": FIRELAB_SCARECROW_HP,
    "dmg_min": FIRELAB_SCARECROW_DMG[0],
    "dmg_max": FIRELAB_SCARECROW_DMG[1],
    "dodge": FIRELAB_SCARECROW_DODGE,
    "armor": FIRELAB_SCARECROW_ARMOR,
    "loss_ap": 0,
    "chance": 0,          # шанс встречи задаёт механика развилок, не пул
    "pity_target": 0,
    "reward_nm": 0,
    "photo_key": "city/fire_scarecrow",
    "description": (
        "Соломенный нелюдимоватый: бьёт на 3–5 HP, уклоняется в 10% ударов. "
        "Иногда швыряет сено в лицо — ослепление (15%)."
    ),
    # Дроп Ф5: сено/ветки, редкие перчатки, супер-редкие Вилы
    "loot": (
        (FIRE_LAB_HAY_NAME, 45),
        (FIRE_LAB_BRANCH_NAME, 30),
        (FIRE_GLOVES_NAME, 6),
        (FIRE_KEYS_NAME, 2),
    ),
}

FIRELAB_APPLE_CHILD_SEED = {
    "key": "apple_child",
    "spot": "firelab",
    "name": "Дитя Яблони",
    "hp": FIRELAB_APPLE_CHILD_HP,
    "dmg_min": FIRELAB_APPLE_CHILD_DMG[0],
    "dmg_max": FIRELAB_APPLE_CHILD_DMG[1],
    "dodge": FIRELAB_APPLE_CHILD_DODGE,
    "loss_ap": 0,
    "chance": 0,
    "pity_target": 0,
    "reward_nm": 0,
    "photo_key": "city/fire_apple_child",
    "description": (
        "Розовощёкий веснушчатый хитрец: бьёт на 2–4 HP, уклоняется в 9%. "
        "Иногда бросает спелое яблоко — оглушение (10%)."
    ),
    # Дроп Ф5: ветки/сено, редкие яблоко и леденец, супер-редкое яблочное семечко
    "loot": (
        (FIRE_LAB_BRANCH_NAME, 35),
        (FIRE_LAB_HAY_NAME, 35),
        ("Яблоко", 12),
        (FIRE_LAB_CANDY_NAME, 10),
        ("Яблочное семечко", 1),
    ),
}

FIRELAB_CROW_SEED = {
    "key": "crow",
    "spot": "firelab",
    "name": "Ворон",
    "hp": FIRELAB_CROW_HP,
    "dmg_min": FIRELAB_CROW_DMG[0],
    "dmg_max": FIRELAB_CROW_DMG[1],
    "dodge": FIRELAB_CROW_DODGE,
    "loss_ap": 0,
    "chance": 0,
    "pity_target": 0,
    "reward_nm": 0,
    "photo_key": "city/fire_crow",
    "description": (
        "Верткий вестник вечера: HP мал, зато уклоняется в 20% ударов. "
        "Может наложить ослепление (15%) — как неясыть в лесу."
    ),
    # Дроп Ф5: веточка + проволока, редкое Перо ворона
    "loot": (
        (FIRE_LAB_BRANCH_NAME, 45),
        (FIRE_WIRE_NAME, 15),
        (FIRE_CROW_FEATHER_NAME, 8),
    ),
}

FIRELAB_HUB_SEED = {
    "key": "hub",
    "spot": "firelab",
    "name": "Хуб",
    "hp": FIRELAB_HUB_HP,
    "dmg_min": FIRELAB_HUB_DMG[0],
    "dmg_max": FIRELAB_HUB_DMG[1],
    "dodge": FIRELAB_HUB_DODGE,
    "loss_ap": 0,
    "chance": 0,
    "pity_target": 0,
    "reward_nm": 0,
    "photo_key": "city/fire_hub",
    "description": (
        "Паукообразное существо, сплетённое из чёрных веток и сена. "
        "Быстрое, цепкое: с шансом 25% опутывает паутиной — замедление на 3 хода: "
        "сильно снижает уклонение пилота (−35%), а самому Хубу добавляет +10% уклонения."
    ),
    # Дроп Ф5: сено/ветки, редкие яйца, очень редкий Плащ Памяти
    "loot": (
        (FIRE_LAB_HAY_NAME, 40),
        (FIRE_LAB_BRANCH_NAME, 30),
        (FIRE_EGGS_NAME, 15),
        (FIRE_CLOAK_NAME, 1),
    ),
}

FIRELAB_PUMPKIN_SEED = {
    "key": "pumpkin_boss",
    "spot": "firelab",
    "name": "Мощный Мистер Огненная Тыква",
    "hp": FIRELAB_PUMPKIN_HP,
    "dmg_min": FIRELAB_PUMPKIN_DMG[0],
    "dmg_max": FIRELAB_PUMPKIN_DMG[1],
    "dodge": FIRELAB_PUMPKIN_DODGE,
    "armor": FIRELAB_PUMPKIN_ARMOR,
    "loss_ap": 0,
    "chance": 0,
    "pity_target": 0,
    "reward_nm": 0,
    "photo_key": "city/fire_pumpkin_boss",
    "description": (
        "Босс Огненного Лабиринта: HP 60, урон 4–7, броня 2. При своём ударе "
        "с шансом 25% поджигает пилота — −2 HP каждый ход, 3 хода (угасание)."
    ),
    # Дроп Ф5: леденец/пирог, редкие рецепт-свитки, очень редкие венец/РПУ и семечко
    "loot": (
        (FIRE_LAB_CANDY_NAME, 40),
        (FIRE_LAB_PIE_NAME, 30),
        (FIRE_LAB_RECIPE_NAME, 6),
        ("Рецепт: Обжигающая трость", 5),
        (FIRE_CROWN_NAME, 1),
        (FIRE_FLAME_DEVICE_NAME, 1),
        (FIRE_PUMPKIN_SEED_NAME, 1),
    ),
}

FIRELAB_ENEMY_SEEDS = (FIRELAB_SCARECROW_SEED, FIRELAB_APPLE_CHILD_SEED,
                       FIRELAB_CROW_SEED, FIRELAB_HUB_SEED,
                       FIRELAB_PUMPKIN_SEED)

# --- Дни Пламенного Круговорота (праздничное событие, ТЗ — FIRE_EVENT.md) ---
# Событие проведено (30.10–~06.11). Флаги оставлены включёнными для истории и
# для повторного запуска: при FIRE_LAB_ENABLED = False городская кнопка скрыта,
# все `fireevent:`-хендлеры отвечают заглушкой.
FIRE_EVENT_ENABLED = True
FIRE_EVENT_START = (2026, 10, 30, 0, 0)   # МСК, ночь на пятницу 30.10
FIRE_EVENT_DURATION_DAYS = 7              # до ~00:00 МСК 6.11 (т.е. весь 5.11)
# Лабиринт (каркас): включает и кнопку города, и FSM лабиринта.
FIRE_LAB_ENABLED = False
FIRE_EVENT_LAB_FEE = 32                   # вход в лабиринт, НМ
FIRE_EVENT_MAX_ENTRIES_DAY = 4            # максимум заходов за сутки
FIRE_LAB_SESSION_TTL_SEC = 3600           # неактивность: сессия закрывается автоматически (1 ч)

# Новогодний ивент (решение владельца 2026-12-22): для всех пилотов открывается 31.12 в 23:00 МСК
# и идёт до 10.01 включительно (конец — 11.01 00:00 МСК, не включая).
# До старта хранитель (can_manage_admins) видит праздничные картинки города для тестов.
NEWYEAR_EVENT_ENABLED = True
NEWYEAR_EVENT_START = (2026, 12, 31, 23, 0)   # МСК
NEWYEAR_EVENT_END = (2027, 1, 11, 0, 0)       # МСК, не включая
# Фейерверк на главной картинке города: окно 3 часа с 31.12 23:59 МСК (предложение владельца).
FIREWORKS_START = (2026, 12, 31, 23, 59)      # МСК
FIREWORKS_DURATION_HOURS = 3
# Ледяной куб: фракция «Рыцари Покрова» (рабочее название) — ключ в таблице reputation.
# Открывается после первой гибели в кубе (сообщение рыцаря, вкладка «Походный оплот РП»).
CUBE_FACTION_KEY = "knights"
# Лавка рыцарей «Походный оплот РП» (решение владельца 2026-12-22): цены в НМ.
KNIGHTS_BALSAM_NAME = "Согревающий рыцарский бальзам"
KNIGHTS_BALSAM_PRICE = 30
KNIGHTS_BALSAM_DODGE_PCT = 3          # уворот +3% на весь бой (с врагом, против которого выпит)
KNIGHTS_KEY_NAME = "Ключ ледяного куба"
KNIGHTS_KEY_PRICE = 50
# Репутация рыцарей (A9, решение владельца 2026-12-23): очки дают только прохождение куба и победы
# над его врагами (бои куба — A5, пока не сделаны). Покупки в лавке очков не дают, скидок нет.
# KNIGHTS_REP_PER_ENEMY — очки за одного побеждённого врага куба (предложение, владелец уточнит).
# KNIGHTS_SHOP_LEVELS — минимальный уровень репутации (db.REPUTATION_LEVELS) для каждого товара.
KNIGHTS_REP_PER_ENEMY = 5
KNIGHTS_PROGRAMMATOR_NAME = "Программатор ледяного куба"  # 300 НМ, с уровня «Дружба» (два символа кода видны)
OMS_FLASK_NAME = "Склянка ОМС"                # пустая: особое морозостойкое стекло; не передаётся и не на рынке
OMS_FLASK_PRICE = 75                          # НМ в лавке оплота
OMS_WATER_FLASK_NAME = "Склянка кристально чистой морозной воды"   # наполненная у озера куба
KNIGHTS_SHOP_LEVELS = {
    KNIGHTS_BALSAM_NAME: "neutral",
    KNIGHTS_KEY_NAME: "neutral",
    KNIGHTS_PROGRAMMATOR_NAME: "friendship",
    OMS_FLASK_NAME: "worship",                # с «Поклонения» (3000 очков)
    "Перчатки Ледяного Прецептора": "friendly",   # 50
    "Ботинки Ледяного Прецептора": "comrade",     # 300
    "Шлем Ледяного Прецептора": "friendship",     # 1000
    "Штаны Ледяного Прецептора": "worship",       # 3000 (вместе с курткой)
    "Куртка Ледяного Прецептора": "worship",      # 3000
    "Сабля Ледяного Прецептора": "exalted",       # 5000, самая высокая
}
# Комплект «Ледяной Прецептор» в лавке оплота: цены в НМ, порядок по репутации (решение владельца 2026-12-30).
PRECEPTOR_SHOP_PRICES = (
    ("Перчатки Ледяного Прецептора", 200),
    ("Ботинки Ледяного Прецептора", 250),
    ("Шлем Ледяного Прецептора", 300),
    ("Штаны Ледяного Прецептора", 300),
    ("Куртка Ледяного Прецептора", 450),
    ("Сабля Ледяного Прецептора", 600),
)
# Ледяной куб, забег (A5, решения владельца 2026-12-24). Пул 88 комнат, один заход — CUBE_RUN_ROOMS.
# CUBE_POOL_COUNTS — число комнат каждого типа в пуле (сумма = 88).
CUBE_POOL_COUNTS = {
    "basic": 29,       # базовые враги
    "special": 8,      # спец-комнаты
    "strong": 19,      # сложные враги
    "trap": 16,        # ловушки
    "empty": 14,       # пустые
    "sub_boss": 1,     # комната саб-босса Крампуса
    "boss": 1,         # комната главного босса
}
CUBE_RUN_ROOMS = 30
CUBE_OPTIONS = 4                      # кнопок выбора следующей комнаты
CUBE_SUB_BOSS_ROOM = 17               # саб-босс Крампус: всегда в этой комнате (все кнопки перед ней — его код)
CUBE_BOSS_ROOM = 25                   # главный босс: всегда в этой комнате
CUBE_REPEAT_CHANCE = 2                # % за выбор: саб-босс (после 17) или главный босс (после 25) выпадает снова
CUBE_POWER_STEP_PCT = 10              # сила куба: +% к HP и урону врагов за каждый пройденный заход
CUBE_WATER_HEAL = 40                  # озеро: кристально чистая вода — HP, один раз за заход
CUBE_WATER_AP = 10                    # ...и ОД за ту же воду
CUBE_CODE_LENGTH = 6                  # символов в коде: первый — буква, остальные — цифры
CUBE_CODE_LETTERS = "АБВГДЕЖЗИКЛМНОПРСТУФХЦЧШЭЮЯ"
# Маска кода по очкам репутации рыцарей: (очки, сколько символов видно). Ниже первого порога номер не виден.
CUBE_CODE_REVEAL = ((300, 1), (1000, 2), (3000, 3), (5000, 4))
CUBE_PROGRAMMATOR_PRICE = 300         # НМ
CUBE_PROGRAMMATOR_CHARGE_ROOMS = 4    # заряд: после стольких обычных комнат
CUBE_GLADE_HP_COST = 25               # «умиротворение»: −максимум здоровья на забег
CUBE_GLADE_ARMOR = 3                  # ...и +броня на забег
CUBE_TRAP_DMG = 5                     # ловушка: плоский урон здоровью (предложение)
# Спец-комнаты куба (решения владельца 2026-12-25). Каждый вид — одна комната в пуле.
CUBE_SPECIAL_KINDS = ("glade", "forge", "tree", "cave", "master", "bars", "lake", "secret")
CUBE_FORGE_DMG = 2                    # кузня: +урон оружия (предложение, владелец уточнит число)
CUBE_FORGE_ROOMS = 3                  # кузня: на три ближайшие комнаты
CUBE_TREE_REGEN = 1                   # древо: +1 здоровья за ход в бою (как огненный круговорот)
# Баффы спец-комнат (кузня, древо, пещера): базовые значения выше, растут с очками рыцарей.
# CUBE_BUFF_ROOMS_BY_REP — сколько комнат действует (база 3); CUBE_BUFF_STRENGTH_BY_REP — прибавка силы к базе.
CUBE_BUFF_ROOMS_BY_REP = ((0, 3), (1000, 4), (3000, 5), (5000, 7))
CUBE_BUFF_STRENGTH_BY_REP = ((0, 0), (1000, 1), (3000, 2), (5000, 3))
CUBE_CAVE_DODGE_DOWN = 5              # пещера: −5% уворота врагов (вариант из PLAN, владелец выбрал)
CUBE_CAVE_ROOMS = 3
CUBE_MASTER_TITLE = "Кузнец-Отшельник"  # мастер железного льда (имя утверждено 2026-12-29)
CUBE_MASTER_NAME = "Хальвар Исенгар"
CUBE_SHARPEN_DMG = 1                    # заточка: +урон оружия
CUBE_SHARPEN_BATTLES = 3                # ...на столько боёв (очки рыцарей ниже «Дружбы»)
CUBE_SHARPEN_BATTLES_IDEAL = 5          # ...идеальная заточка на столько боёв (от «Дружбы»)
CUBE_SHARPEN_MATERIAL_NAME = "Жильный кварц"  # за каждую заточку после первой бесплатной (1 шт.)
CUBE_SMITH_TIER_REP = 1000              # от этого порога (очки рыцарей, «Дружба»): обмен открыт, заточка идеальная, кузнец иначе говорит
CUBE_BARS_ROOMS = 8                   # снежный барс: идёт с пилотом 8 комнат после победы
CUBE_BARS_HEAL = 10                   # лечит 10 HP...
CUBE_BARS_HEAL_EVERY = 3              # ...каждые 3 комнаты (предложение из PLAN)
CUBE_LAKE_CHANCE = 50                 # озеро: шанс поймать рыбу за один заброс (предложение, владелец уточнит)
CUBE_SECRET_CODE_LENGTH = 10
CUBE_SECRET_CODE = None               # код кодовой двери пока не задан (владелец пришлёт)
# Снежная костяника — особая ягода полянки куба (решение владельца 2026-12-24): со своей переработкой.
CUBE_CRANBERRY_NAME = "Снежная костяника"
CUBE_CRANBERRY_POWDER_NAME = "Мерцающий костяной порошок"
CUBE_OTHERWORLD_ESSENCE_NAME = "Потусторонняя эссенция"
CUBE_ESSENCE_CHANCE = 1               # % за сбор костяники на полянке (супер-редкий шанс, предложение)
CUBE_GLADE_BERRIES_MIN = 1            # «собрать костянику»: горстей от 1 до 3
CUBE_GLADE_BERRIES_MAX = 3
CUBE_GLADE_BERRIES_AP = 10              # сбор костяники на полянке: ОД
CUBE_CAVE_MINE_ATTEMPTS = 4             # пещера: попыток добычи (железный лёд или кристалл мороза)
CUBE_CRYSTAL_NAME = "Мерцающий кристалл мороза"
CUBE_CRYSTAL_CHANCE = 25                # % удачной попытки в пещере, которая даёт кристалл
CUBE_BARS_DMG = 5                       # барс-союзник: урон врагу за один удар
CUBE_BARS_ATTACK_EVERY = (3, 4)         # ...раз в 3 или 4 хода боя (выбирается случайно)
CUBE_BARS_BLEED_CHANCE = 30             # % удара барса: кровотечение на врага
CUBE_BARS_BLEED_TURNS = 3               # кровотечение длится столько ходов
CUBE_BLEED_DMG = 2                      # урон кровотечения за ход
# Шанс обморожения (%) при попавшем ударе врага куба: база 5, сильные 10, Крампус 15, Торвальд 20.
# Снежный барс — союзник, в таблице его нет (шанс 0). Пишется в on_hit_effects врага при сиде.
CUBE_ENEMY_FROSTBITE_CHANCE = {
    "cube_basic_1": 5, "cube_basic_2": 5, "cube_basic_3": 5,
    "cube_strong_1": 10, "cube_strong_2": 10, "cube_strong_3": 10,
    "cube_sub_boss": 15, "cube_boss": 20,
}
# Очки рыцарей за победу над врагом куба (по сложности). KNIGHTS_REP_PER_ENEMY для куба не используется.
# cube_bars — барс-союзник: репутация отключена (решение владельца 2026-01-01).
# Электричество врагов куба (решение владельца 2026-01-02): удар с шансом даёт урон, который игнорирует броню,
# и снижает уворот пилота на dodge_down % на rounds ходов.
CUBE_SHOCK_ENEMIES = {
    "cube_strong_3": {"chance": 20, "bonus_dmg": 3, "dodge_down": 10, "rounds": 2},   # Йольский кот
    "cube_boss": {"chance": 25, "bonus_dmg": 3, "dodge_down": 15, "rounds": 2},       # Торвальд Снелинд
}
KNIGHTS_REP_BY_GROUP = {
    "cube_basic_1": 2, "cube_basic_2": 2, "cube_basic_3": 2, "cube_bars": 0,
    "cube_strong_1": 3, "cube_strong_2": 3, "cube_strong_3": 3,
    "cube_sub_boss": 4,
    "cube_boss": 5,
}
CUBE_MINE_ATTEMPTS = 2                  # пустая комната — ледяной коридор: попыток отколоть кусок льда
CUBE_MINE_AP = 15                       # ОД за попытку
CUBE_MINE_CHANCE = 30                   # % удачной добычи за попытку (кусок железного льда)
CUBE_ATTEMPTS_PER_DAY = 5
CUBE_FREE_KEY_PER_DAY = 1             # бесплатный заход в день...
CUBE_FREE_KEY_MIN_REP = 1000          # ...только при очках рыцарей от 1000 («Дружба», видны две цифры комнаты)
# Подарок новогоднего ивента «🎁 Забрать подарок» (A1, решение владельца 2026-12-22):
# один раз на пилота в окне ивента. (название предмета, количество).
NEWYEAR_GIFT_ITEMS = (
    ("Мандарин", 2),
    ("Шампанское Сияние Севера", 1),
    (KNIGHTS_KEY_NAME, 1),
    ("Звездочка для елки", 1),
)
# Новогодняя лотерея (A4, решение владельца 2026-12-23): билет 35 НМ, номера присваиваются
# по порядку без ограничения тиража (LOTTERY_FIRST_NUMBER — первый номер, 5 знаков).
# Максимум за одну покупку — 5 билетов (решение владельца 2026-12-23), без ограничения по времени.
LOTTERY_TICKET_PRICE = 35
LOTTERY_FIRST_NUMBER = 10001
LOTTERY_MAX_PER_BUY = 5
# Розыгрыш (решение владельца 2026-12-30): 10 января 2027 в 12:00 МСК. Призы — по одному выигрышу
# каждого номинала, от крупного к мелкому. Выигравший пилот выбывает из всех следующих розыгрышей.
LOTTERY_DRAW_AT_MSK = (2027, 1, 10, 12, 0)
LOTTERY_PRIZES = (1500, 1000, 500)
# Комплекты новогоднего ивента (A2, решение владельца 2026-12-23). Поля: название, слот,
# броня (для одежды) или урон (для оружия), эффект оружия weapon_effect / шанс / значение.
# «Ледяной Прецептор» — за репутацию рыцарей; «Морозный Сенешаль» — выпадает из куба.
# Электричество (саблю) и двойной эффект глефы подключаем в боях отдельным шагом.
NEWYEAR_OUTFIT_ITEMS = (
    {"name": "Шлем Ледяного Прецептора", "slot": "head", "armor": 3},
    {"name": "Куртка Ледяного Прецептора", "slot": "body", "armor": 4},
    {"name": "Перчатки Ледяного Прецептора", "slot": "hands", "armor": 2},
    {"name": "Ботинки Ледяного Прецептора", "slot": "legs", "armor": 2},
    {"name": "Штаны Ледяного Прецептора", "slot": "pants", "armor": 3},
    {"name": "Сабля Ледяного Прецептора", "slot": "weapon", "damage": 3,
     "weapon_effect": "electric", "weapon_effect_chance": 15, "weapon_effect_dmg": 20},
    {"name": "Шлем Морозного Сенешаля", "slot": "head", "armor": 3},
    {"name": "Куртка Морозного Сенешаля", "slot": "body", "armor": 4},
    {"name": "Перчатки Морозного Сенешаля", "slot": "hands", "armor": 3},
    {"name": "Ботинки Морозного Сенешаля", "slot": "legs", "armor": 3},
    {"name": "Штаны Морозного Сенешаля", "slot": "pants", "armor": 3},
    {"name": "Витой посох Морозного Сенешаля", "slot": "weapon", "damage": 4,
     "weapon_effect": "stun", "weapon_effect_chance": 10, "weapon_effect_dmg": 20},
    {"name": "Глефа Первозданного Покрова", "slot": "weapon", "damage": 5,
     "weapon_effect": "stun", "weapon_effect_chance": 10, "weapon_effect_dmg": 20,
     "weapon_effect2": "electric", "weapon_effect2_chance": 15, "weapon_effect2_dmg": 20},
    {"name": "Новогодний фейерверк", "slot": "weapon_aux", "damage": 5},
    {"name": "Улучшенный витой посох Морозного Сенешаля", "slot": "weapon", "damage": 5,
     "weapon_effect": "stun", "weapon_effect_chance": 10, "weapon_effect_dmg": 20},
)
# Секретный комплект «Облачение Первозданного Покрова» (решение владельца 2026-12-23): каждый элемент
# получается объединением предмета «Ледяного Прецептора» и предмета «Морозного Сенешаля» плюс ингредиент.
# Открывается, когда у пилота есть оба полных комплекта (см. db.newyear_super_set_unlocked).
# Броня/урон — предложение, ингредиенты и рецепты — ждём от владельца.
NEWYEAR_SUPER_SET_ITEMS = (
    {"name": "Шлем Первозданного Покрова", "slot": "head", "armor": 4},
    {"name": "Куртка Первозданного Покрова", "slot": "body", "armor": 5},
    {"name": "Перчатки Первозданного Покрова", "slot": "hands", "armor": 4},
    {"name": "Ботинки Первозданного Покрова", "slot": "legs", "armor": 4},
    {"name": "Штаны Первозданного Покрова", "slot": "pants", "armor": 4},
)
# Кузня ордена (решение владельца 2026-12-24). Ингредиенты заглушки (железный лёд — шахта,
# дроп босса — куб), вносятся один раз на все элементы. Количество 6 — предложение:
# владелец сказал «больше 5 штук каждого», точное число уточнит.
NEWYEAR_ICE_NAME = "Железный лёд"
NEWYEAR_BOSS_DROP_NAME = "НГ дроп босса куба"
NEWYEAR_FORGE_NEEDS = ((NEWYEAR_ICE_NAME, 6), (NEWYEAR_BOSS_DROP_NAME, 6))
# Бумага выдаётся один раз, когда у пилота оба полных комплекта; при использовании пропадает
# и открывает в лавке рыцарей кнопку «Кузня ордена».
NEWYEAR_FORGE_PAPER_NAME = "Разрешение на доступ в кузницу ордена"
NEWYEAR_IMPROVED_STAFF_NAME = "Улучшенный витой посох Морозного Сенешаля"
NEWYEAR_SUPER_GLAIVE_NAME = "Глефа Первозданного Покрова"
# Бой (решение владельца 2026-12-24). Электричество (сабля): при срабатывании шанса враг на
# ELECTRIC_TICKS ходов теряет точность (weapon_effect_dmg %), получает ELECTRIC_BONUS_DMG урона
# сразу и уворот врага снижен на ELECTRIC_DODGE_DOWN % на тот же срок.
ELECTRIC_TICKS = 2
ELECTRIC_BONUS_DMG = 2
ELECTRIC_DODGE_DOWN = 5
# Фазы главного босса (каркас, решение владельца 2026-12-24): вторая фаза, когда осталась последняя
# треть здоровья — злее (урон × BOSS_PHASE2_DMG_MULT). Новые способности фазы — позже.
BOSS_PHASE2_HP_PCT = 33
BOSS_PHASE2_DMG_MULT = 1.5
# Фейерверк — боевой расходник: дополнительный удар в свой ход, тратит один заряд из слота weapon_aux.
NEWYEAR_FIREWORK_NAME = "Новогодний фейерверк"
NEWYEAR_FIREWORK_DMG = 5
# Игла признания — метательный кинжал из того же слота, тоже расходник (урон ниже фейерверка, без эффектов).
NEWYEAR_IGLA_NAME = "Игла признания"
NEWYEAR_IGLA_DMG = 3
NEWYEAR_AUX_CONSUMABLES = {NEWYEAR_FIREWORK_NAME: NEWYEAR_FIREWORK_DMG, NEWYEAR_IGLA_NAME: NEWYEAR_IGLA_DMG}
NEWYEAR_PRECEPTOR_SET = ("Шлем Ледяного Прецептора", "Куртка Ледяного Прецептора",
                         "Перчатки Ледяного Прецептора", "Ботинки Ледяного Прецептора",
                         "Штаны Ледяного Прецептора", "Сабля Ледяного Прецептора")
NEWYEAR_SENESCHAL_SET = ("Шлем Морозного Сенешаля", "Куртка Морозного Сенешаля",
                         "Перчатки Морозного Сенешаля", "Ботинки Морозного Сенешаля",
                         "Штаны Морозного Сенешаля", "Витой посох Морозного Сенешаля")
# Праздничные предметы-заглушки (A11): названия поменяет владелец.
# Праздничная рыба озера куба (решение владельца 2026-12-28): три градации + суперредкая.
NEWYEAR_FISH_NAMES = ("Стеклянный Малёк", "Слепая Ледяная Рыба", "Зеркальный Голец Инъёрда")
# Прежние заглушки на проде переименовываются в эти названия (без потери записей).
NEWYEAR_FISH_RENAMES = {"НГ рыба 1": "Стеклянный Малёк", "НГ рыба 2": "Слепая Ледяная Рыба",
                        "НГ рыба 3": "Зеркальный Голец Инъёрда"}
NEWYEAR_FISH_TIER_WEIGHTS = (60, 30, 10)   # веса обычной/необычной/редкой при обычном улове (предложение)
NEWYEAR_FISH_SUPER = "Искроглазый Осетрёнок"  # суперредкая, нельзя съесть; обмен у Мастера — позже
CUBE_LAKE_SUPER_CHANCE = 1            # % за заброс (предложение владельца: 1–2%)
NEWYEAR_ORNAMENT_NAMES = ("Елочная игрушка 1", "Елочная игрушка 2", "Елочная игрушка 3",
                          "Елочная игрушка 4", "Елочная игрушка 5")

# Картинки локаций Лабиринта (assets/img/<ключ>.jpg; постфиксы _day/_night не обязательны)
FIRE_LAB_FORK_KEY = "city/fire_maze"      # развилка (вход/смерть/уход/финиш)
FIRE_LAB_WELL_KEY = "city/fire_well"      # Колодец
FIRE_LAB_TREE_KEY = "city/fire_tree"      # Древо Огня

# --- Огненный Лабиринт: боевые статы (Фаза 2) ---
# Обычные враги: source 'firelab'; характеристики хранятся в карточках врагов,
# но фирменные эффекты и лимиты — константами:
FIRE_LAB_SCARECROW_BLIND_P = 0.15         # Пугало: «сено в лицо» — ослепление
FIRE_LAB_APPLE_STUN_P = 0.10              # Дитя Яблони: «яблочко» — оглушение
FIRE_LAB_CROW_BLIND_P = 0.15              # Ворон: ослепление (как сова)
FIRE_LAB_HUB_SLOW_P = 0.25
FIRE_LAB_HUB_SLOW_ROUNDS = 3
FIRE_LAB_HUB_PLAYER_DODGE_PENALTY = 35
FIRE_LAB_HUB_ENEMY_DODGE_BONUS = 10
FIRE_LAB_BOSS_BURN_P = 0.25               # Босс «Мистер Тыква»: поджиг игрока
FIRE_LAB_BOSS_BURN_DMG = 2                # −HP/ход
FIRE_LAB_BOSS_BURN_ROUNDS = 3
FIRE_LAB_BOSS_MAX = 2                     # максимум встреч с боссом за заход
FIRE_LAB_ROOMS_MAX = 25                   # после 25 комнат-развилок выход автоматом

# --- Огненное эхо (Тир сложности, Фаза 2): за полное прохождение 25 комнат ---
FIRE_LAB_TIER_MAX = 10                    # кап усилений
FIRE_LAB_TIER_HP_STEP = 2                 # +HP всем врагам за тир (1–4)
FIRE_LAB_TIER_HP_LAST = 8                 # 5-й тир: разово +8 (итого +16)
FIRE_LAB_TIER_HP_STEP_MID = 4             # +HP всем врагам за тир (6–9)
FIRE_LAB_TIER_HP_10 = 16                 # 10-й тир: разово +16
FIRE_LAB_TIER_LOOT_STEP = 0.02            # лут ×(1+2%) за тир (1–4, 6–9)
FIRE_LAB_RARE_MIN_RARITY = 3          # редкий лут = предмет с полем редкости >= 3 («Редкий» и выше)
FIRE_LAB_RARE_TIER_BONUS = 0.014      # редкий лут: +1.4 п.п. шанса за каждый тир (в долях)
FIRE_LAB_TIER_LOOT_LAST = 0.10            # 5-й и 10-й тиры: ×(1+10%)

# --- Огненный Лабиринт: шансы комнат (Фаза 3) ---
FIRE_LAB_WELL_MAX = 3                     # максимум посещений колодца за заход
FIRE_LAB_TREE_MAX = 1                     # древо — раз за заход
# Шансы исходов комнаты, в %. Порядок важен: древо → колодец → босс → враг; остаток — пусто.
# Ключ: (босс доступен, древо или колодец ещё доступны). Недоступный особый исход выпадает из
# таблицы, его доля остаётся пустой комнатой. Паттерны ЛЛПП и ЛЛППНН перебивают броски.
FIRE_LAB_ROOM_WEIGHTS = {
    (False, True):  (("tree", 9), ("well", 6), ("enemy", 60)),
    (False, False): (("enemy", 65),),
    (True, True):   (("tree", 9), ("well", 6), ("boss", 32), ("enemy", 41)),
    (True, False):  (("boss", 32), ("enemy", 41)),
}
# Сундук убран из праздника (v0.41.4) — лут переехал в дропы врагов

# Благословение Древа Огня (на остаток сессии):
FIRE_TREE_DMG_BONUS_PCT = 15              # +15% урона
FIRE_TREE_REGEN_HP = 1                    # +1 HP после каждого удара игрока

# Скрытые паттерны геометрии (Фаза 3):
# 'L' налево, 'S' прямо, 'R' направо; срабатывание — окно последних шагов.
FIRE_LAB_PATTERN_WELL = ("L", "L", "S", "S")              # ЛЛПП → Колодец (до 3)
FIRE_LAB_PATTERN_TREE = ("L", "L", "S", "S", "R", "R")     # ЛЛППНН → Древо Огня (1)

# --- Огненный Лабиринт: особые комнаты (Фаза 3) ---
FIRE_LAB_WELL_FISH_TRIES = 6              # попыток рыбалки за один визит в Колодец
FIRE_LAB_WELL_HEAL = 50                   # колодец: фиксированное лечение за визит, HP
FIRE_LAB_WELL_AP = 10                     # колодец: восстановление ОД за визит (не выше максимума)
FIRE_SET_REGEN_HP = 1                     # сет праздничной одежды+оружия: регенерация за ход в Лабиринте
# Праздничная лавка на входе в Лабиринт (обмен ветки/сена на сладости). Подготовлена,
# НЕ активна: включается отдельным флагом. Курсы — предварительные, их согласует владелец.
FIRE_EXCHANGE_ENABLED = True
FIRE_EXCHANGE_OFFERS = (
    # (что отдаём, сколько, что получаем, сколько)
    # сено падает реже (67 против 88 у веток) → более ценный пирог; ветки → леденец
    (FIRE_LAB_HAY_NAME, 3, FIRE_LAB_PIE_NAME, 1),
    (FIRE_LAB_BRANCH_NAME, 3, FIRE_LAB_CANDY_NAME, 1),
    # рецепт «Леденец из ягод» продаётся в лавке: две позиции оплаты
    (((FIRE_LAB_HAY_NAME, 15), (FIRE_LAB_BRANCH_NAME, 15)), "Рецепт: Леденец из ягод", 1),
)
FIRE_LAB_FISH_DELAY = (7, 15)             # колодец: поклёвка через N секунд (как на озере)
FIRE_LAB_NOBAIT_FIND_P = 0.12             # колодец без наживки: шанс поднять что-то со дна (%/100)
FIRE_LAB_NOBAIT_FIND = (                  # что поднимается без наживки (вес)
    (FIRE_WIRE_NAME, 35),                 # моток железной проволоки — для обжигающей трости
    (FIRE_LAB_HAY_NAME, 65),              # пучок сена
)
# Названия праздничных рыб (v0.41.3): только улов в Колодце, в магазине скрыты
FIRE_LAB_FISH_OSETR_NAME = "Спектральная Латимерия"    # рыба 1 (rarity 2)
FIRE_LAB_FISH_SOUL_NAME = "Скелетная Арована"          # рыба 2 (rarity 3)
FIRE_LAB_FISH_CARP_NAME = "Пылающая Душа"              # рыба 3 (rarity 4, редкая)
FIRE_LAB_FISH_TABLE = (                   # взвешенный выбор улова
    (FIRE_LAB_FISH_OSETR_NAME, 60),
    (FIRE_LAB_FISH_SOUL_NAME, 25),
    (FIRE_LAB_FISH_CARP_NAME, 15),
)
# Ачивка «Рыбак древних» (все 3 рыбы): порог и разовая премия
FIRE_FISHER_ACH_KEY = "fire_fisher"
FIRE_FISHER_THRESHOLD = 3
FIRE_FISHER_REWARD_NM = 150

FIRE_LAB_PIE_HEAL = 15
FIRE_LAB_CANDY_HEAL = 12
# Сундук сокровищ убран из праздника (v0.41.4) — его лут ушёл в дропы врагов

# --- Огненный Лабиринт: экипировка/рецепты/достижение (Фаза 4) ---
FIRE_PUMPKIN_NAME = "Тыква"                   # плод; ингредиент пирога
FIRE_SUGAR_NAME = "Сахар"                     # ингредиент пирога
FIRE_KEYS_DMG = 2
FIRE_KEYS_BLEED_P = 15
FIRE_KEYS_BLEED_DMG = 2
FIRE_CROWN_HEAL_BONUS_PCT = 25
FIRE_CLOAK_DODGE = 5
FIRE_GLOVES_DODGE = 3
FIRE_CANE_NAME = "Обжигающая трость"          # оружие: удар 3, поджог 20%
FIRE_CANE_DMG = 3
FIRE_CANE_BURN_P = 20
FIRE_CANE_BURN_DMG = 2
FIRE_CANE_BURN_ROUNDS = 3
FIRE_LANTERN_NAME = "Лампа Круговорота"       # награда за «Чтящего Предков» (Ф4б)

# --- Пожертвования Древу Огня (v0.41.21) ---
FIRE_MUSHROOM_NAME = "Огненный гриб"          # гриб леса; только пожертвование
FIRE_BERRY_NAME = "Горсть Пылающих ягод"      # ягода леса (прогалина); только пожертвование
FIRE_ORE_NAME = "Пламенная руда"              # добыча шахты; только пожертвование
FIRE_ORE_CHANCE = 15                          # % за один удар киркой
FIRE_TALISMAN_NAME = "Талисман памяти"        # награда за полное пожертвование: +1 регенерация за ход
FIRE_TALISMAN_REGEN = 1
FIRE_SPOILED_FOOD_NAME = "Испорченная еда"    # один предмет для любой испорченной съедобной еды
# Требования пожертвования (на аккаунт, один раз) = сколько всего можно добыть каждого вида.
FIRE_TREE_DONATION = (
    (FIRE_MUSHROOM_NAME, 2),
    (FIRE_BERRY_NAME, 2),
    (FIRE_ORE_NAME, 1),
)
# Только пожертвование: не продаётся, не перерабатывается, на рынке не бывает.
FIRE_DONATION_ONLY = (FIRE_MUSHROOM_NAME, FIRE_BERRY_NAME, FIRE_ORE_NAME)
FIRE_AMBER_NAME = "Пламя Памяти"              # янтарь из Лампы (Ф4б), продам 100 НМ
FIRE_LANTERN_MEDIT_AP = 20                    # 🪔 медитация раз в сутки
FIRE_LANTERN_AMBER_DAYS = 7                   # янтарь раз в N суток

# Праздничный рыбный пирог «Предания предков» (рецепт из 3 видов рыб)
FIRE_PREDKI_NAME = "Предания предков"
FIRE_PREDKI_HEAL = 60                         # +60 HP в бою
FIRE_PREDKI_REGEN = 50                        # регенерация: 50% от лечения
FIRE_PREDKI_REGEN_TURNS = 4                   # разлитая на 4 хода (нестандарт!)
FIRE_PREDKI_DODGE_PCT = 5                     # суточный баф: уворот +5%
FIRE_PREDKI_DODGE_HOURS = 24                  # длительность бафа (не продлевается)

CLAN_BUILDING_TYPES = {
    "house":  {"name": "Дом Клана",         "slots": 2, "max_level": 2, "days": 2,
               "price_nm": 3000,
               "required": {"Доска": 60,  "Бревна": 20,  "Железная руда": 15}},
    "manor":  {"name": "Клановое поместье", "slots": 4, "max_level": 2, "days": 4,
               "price_nm": 8000,
               "required": {"Доска": 150, "Бревна": 60,  "Железная руда": 50}},
    "castle": {"name": "Индивидуальный проект резиденции клана",
               "slots": 7, "max_level": 4, "days": 7,
               "price_nm": 20000,
               "required": {"Доска": 400, "Бревна": 150, "Железная руда": 150}},
}

# Можно не копить ресурсы: глава оплачивает работы в двойном размере, и склад
# клана не тратится. С ресурсами цена остаётся базовой (price_nm).
CLAN_BUILDING_NO_RESOURCES_MULT = 2

CLAN_EXPANSION_TYPES = ("kitchen", "workbench", "shower", "garden", "library", "shop", "tree")

CLAN_EXPANSION_INFO = {
    "kitchen":   {"name": "Кухня", "icon": "🍳",
                  "desc": "Готовка по выученным рецептам; уровень задаёт доступные блюда."},
    "workbench": {"name": "Крафтовый стол", "icon": "🛠",
                  "desc": "Крафт снаряжения по выученным рецептам; уровень задаёт доступное."},
    "shower":    {"name": "Душевые", "icon": "🚿",
                  "desc": "Раз в сутки каждому члену клана: +ОД по уровню (25–100), отрезвление и снятие морозных состояний (личный кулдаун)."},
    "shower_lvl4": {"name": "Банный спа-комплекс (4 ур.)", "icon": "🧖",
                    "desc": "Картинка 4 уровня душевых клана: банный спа-комплекс."},
    "garden":    {"name": "Сад", "icon": "🌱",
                  "desc": "Общие грядки: сажают все, урожай уходит в клановый склад."},
    "library":   {"name": "Библиотека рецептов", "icon": "📚",
                  "desc": "Клановые рецепты, доступные всем членам клана."},
    "shop":      {"name": "Клановая лавка", "icon": "🏪",
                  "desc": "Скидки на расходники и снаряжение, клановая накидка."},
    "tree":      {"name": "Древо Пламенного Круговорота", "icon": "🌳",
                  "desc": ("Праздничное клановое Древо (требуется 7 Ламп у членов): "
                           "медитация +20 ОД у Древа всем членам в сутки (отдельно "
                           "от домашней Лампы), Эссенция Памяти раз в 30 дней — "
                           "глава собирает в инвентарь или на склад клана.")},
}

# ── Древо Пламенного Круговорота (клановое расширение 'tree') ──────
FIRE_TREE_CLAN_REQ_LAMPS = 5           # сколько чланов с Лампой нужно для получения Древа
FIRE_TREE_CLAN_MEDIT_AP = 20           # 🧘 медитация у Древа (в доп. к домашней)
FIRE_TREE_CLAN_ESSENCE_NAME = "Эссенция Памяти"
FIRE_TREE_CLAN_ESSENCE_DAYS = 30       # раз в 30 дней (от установки/сбора)
FIRE_TREE_CLAN_ESSENCE_SELL = 500      # продажа кристалла на скупке

CLAN_EXPANSION_UPGRADE = {
    2: {"nm": 1500, "required": {"Доска": 20,  "Железная руда": 10}},
    3: {"nm": 4000, "required": {"Доска": 50,  "Железная руда": 30}},
    4: {"nm": 9000, "required": {"Доска": 100, "Железная руда": 60}},
}

# Клановые душевые: +ОД и отрезвление по уровню расширения. Кулдаун личный и
# общий с душевой в жилье (одна помывка в игровые сутки).
CLAN_SHOWER_AP_BY_LEVEL = {1: 25, 2: 50, 3: 75, 4: 100}
CLAN_SHOWER_SOBER_MINUTES = {1: 60, 2: 120, 3: 180, 4: 240}

CLAN_GARDEN_PLOTS = {1: 2, 2: 3, 3: 4, 4: 6}
CLAN_SHOP_DAILY_LIMIT = 3
CLAN_SHOP_DISCOUNT = 10

BOT_TOKEN = os.getenv("BOT_TOKEN")
ADMIN_IDS = [int(x) for x in os.getenv("ADMIN_IDS", "").split(",") if x.strip()]

# Чат для игровых оповещений (группа), если задан
_news_raw = os.getenv("NEWS_CHAT_ID", "").strip()
NEWS_CHAT_ID = int(_news_raw) if _news_raw.lstrip("-").isdigit() else None

# Путь к базе данных (aiosqlite)
DB_PATH = os.getenv("DATABASE_PATH", "database/nordmark.db")

# Где хранить состояния FSM (незаконченные формы: отчёт, передача предмета, забег).
# Раньше состояние жило в памяти процесса, поэтому ЛЮБОЙ рестарт/деплой стирал его:
# пилот на середине формы (например, сдал скриншот и ввёл суточную сумму) дальше
# не получал вообще ничего — его состояние исчезало, а хендлеры форм живут на нём.
# Каталог кладём рядом с БД: в контейнере это /app/data (docker volume), который
# переживает пересоздание контейнера. Если переменная не задана или пуста, берётся
# каталог рядом с БД — то есть состояние по умолчанию сохраняется на диск (v0.22.7).
FSM_STORAGE_PATH = os.getenv("FSM_STORAGE_PATH", "").strip() or (
    os.path.join(os.path.dirname(os.path.abspath(DB_PATH)), "fsm")
)

# ── Суточный цикл Нордхайма ───────────────────────────────────────────────────
# Сутки считаются ОТ выплаты ДО выплаты: 10:00 МСК → 10:00 МСК следующего дня.
# Один и тот же час используют планировщик (main.py) и отчёты (database/db.py),
# поэтому он живёт здесь. Время берётся с часов сервера (контейнер, синхронизирован
# по NTP), зона — фиксированная МСК UTC+3, без перехода на летнее время.
REPORT_DAY_START_HOUR = 10
REPORT_DAY_START_MINUTE = 0

RANKS = [
    ("Рекрут", 0),
    ("Рядовой", 100),
    ("Ефрейтор", 350),
    ("Капрал", 500),
    ("Сержант", 850),
    ("Старший Сержант", 1500),
    ("Лейтенант", 2500),
    ("Старший Лейтенант", 4040),
    ("Капитан", 6000),
    ("Майор", 8500),
    ("Подполковник", 11000),
    ("Полковник", 15000),
    ("Генерал-майор", 22000),
    ("Генерал-лейтенант", 33000),
    ("Генерал-полковник", 45000),
    ("Генерал Армии", 60000),
]

# До этого звания (по войскам) пилот набирает войска через отчёты;
# свыше — только ручная выдача главным админом/МВД (порог войск всё равно должен соблюдаться).
MAX_SELF_RANK_TROOPS = 4040

# Опыт за обычные активности (звание и xp_balance одновременно). Слабее отчётов:
# суточный лимит на все активности вместе, сброс в 10:00 МСК. Выше порога
# MAX_SELF_RANK_TROOPS опыт за активности не начисляется.
ACTIVITY_XP_DAILY_CAP = 50
# С этого звания «лёгкие» действия (руда, грибы, рыба, слабые враги) опыт не дают.
# Остаются рубка и сильные враги: опыт на старшие звания идёт только с них.
ACTIVITY_XP_LIGHT_CUTOFF_RANK = "Старший Сержант"
ACTIVITY_XP_MINE_ORE = 4          # удачный удар киркой (руда, огненная руда) до Старшего Сержанта
ACTIVITY_XP_MINE_ORE_SENIOR = 2   # то же с Старшего Сержанта и выше
ACTIVITY_XP_LOGGING_WOOD = 4      # удачная рубка (бревно) до Старшего Сержанта, сильное
ACTIVITY_XP_LOGGING_WOOD_SENIOR = 2  # то же с Старшего Сержанта и выше
ACTIVITY_XP_FOREST_FIND = 1       # найденный гриб или ягода, лёгкое
ACTIVITY_XP_FISH_CATCH = 1        # удачная поклёвка в озере и водохранилище, лёгкое
ACTIVITY_XP_DUNGEON_ENEMY = 1     # обычный враг в подземелье, сильное
ACTIVITY_XP_DUNGEON_BOSS = 2      # капитан или король в подземелье, сильное
# Бои с полевыми зверями: ключ врага → (опыт, лёгкое). Лёгкое — не даёт опыт
# с ACTIVITY_XP_LIGHT_CUTOFF_RANK.
# Волк опыта не даёт: за победу он дарит благословение.
ACTIVITY_XP_BEASTS = {
    "boar": (1, False),
    "bear": (2, False),
    "mollusk": (1, True),
    "bat": (1, True),
    "snake": (1, True),
    "owl": (1, True),
}

# Автоматические звания (присваиваются по войскам без участия админа).
AUTO_RANK_NAMES = ("Рекрут", "Рядовой", "Ефрейтор", "Капрал", "Сержант",
                   "Старший Сержант", "Лейтенант", "Старший Лейтенант")

# Статус, который автоматически появляется вместе со званием (по тегу статуса).
# Потолки бонусов от наград (медалей). Бонусы нескольких медалей складываются,
# но не могут съесть экономику: скидка в магазине не выше 40%, налог с отчёта
# не ниже 5% (не ноль — иначе отчёт становится совсем бесплатным).
AWARD_MAX_SHOP_DISCOUNT = 40
AWARD_MIN_REPORT_TAX = 5
# Минимум базовой ставки налога с отчётов, которую может выставить минфин (раздел «Финансы»).
REPORT_TAX_MIN_PERCENT = 5

# ── КГБ и паспорта ──
# Паспорт — персональный документ: один предмет на категорию «documents», данные пилота
# хранятся в таблице passports. Предмет не продаётся и не передаётся.
PASSPORT_ITEM_NAME = "Паспорт Нордхайма"
PASSPORT_CATEGORY = "documents"

RANK_STATUS_TAGS = {
    "Ефрейтор": "pilot2",
    "Старший Сержант": "pilot1",
    "Старший Лейтенант": "veteran",
    "Майор": "master_pilot",
    "Полковник": "ace",
}

# Потолок доступа для легионера (v0.21.0). Легионер — обычный гражданский пилот
# с гражданством чужого государства: доступы не выше Ветерана, голосовать нельзя.
# Кеп появляется из флага users.legioner, а не из sort_order статуса, потому что
# иначе он ломался бы по мере роста звания (MAX(sort_order) растёт сам).
# Значение = sort_order статуса «Ветеран» в канонической иерархии.
LEGIONER_ACCESS_CAP_ORDER = 5

# Базовый урон пилота в бою по званию (тег статуса → (минимум, максимум)).
# Считается в database.get_pilot_base_damage: берётся самый высокий статус
# из этой шкалы, положенный званию не выше текущего. Оружие прибавляется сверху.
# Порядок важен — от сильного к слабому.
RANK_DAMAGE_TIERS = {
    "ace": (4, 8),           # Полковник и выше (админские звания)
    "master_pilot": (3, 5),  # Майор
    "veteran": (2, 4),       # Старший Лейтенант
    "pilot1": (1, 3),        # Старший Сержант
    "pilot2": (1, 2),        # Ефрейтор
    "recruit": (1, 1),       # Рекрут, Рядовой и промежуточные звания без статуса
    # Турист в бои не пускают, но если окажется — может вообще не ударить.
    "tourist": (0, 1),
}

# Базовый шанс критического удара пилота по званию, в процентах.
# Шкала та же, что у RANK_DAMAGE_TIERS, и с тем же шагом: порог звания
# совпадает с порогом урона, шаг — 1.5% (решение владельца 2026-10-03).
# Промежуточные звания без своего статуса наследуют значение предыдущей
# ступени — так же, как урон в get_pilot_base_damage.
# Итоговый шанс = этот базовый + crit_chance снаряжения + bonus_crit наград,
# см. get_pilot_crit_chance в database/db.py.
RANK_CRIT_CHANCE = {
    "ace": 7.5,           # Полковник и выше
    "master_pilot": 6.0,  # Майор
    "veteran": 4.5,       # Старший Лейтенант
    "pilot1": 3.0,        # Старший Сержант
    "pilot2": 1.5,        # Ефрейтор
    "recruit": 0.0,       # Рекрут и ниже
    "tourist": 0.0,
}

# Множитель урона при критическом ударе пилота.
# У врагов остаётся 1.5 (см. roll_enemy_damage): враг опаснее и встречается
# реже, поэтому пилот чуть скромнее — иначе бой превращается в «кто больше
# нафармил крититов» вместо выбора зон. Решение владельца 2026-10-03.
PILOT_CRIT_MULT = 1.4
# Хранителя (keeper) в таблице намеренно нет: он бьёт как обычный пилот
# по своему званию, а не получает отдельный бонус за должность.
PILOT_NO_WEAPON_DMG = (1, 1)

# ── Дом Дуэлей (PvP-арена) ────────────────────────────────────────────────────
# Дуэль — поединок двух пилотов «зона на зону»: голова / тело / руки / ноги.
# Каждый раунд оба участника тайно выбирают зону атаки и зону защиты; если
# защита угадывает зону атаки, удар гасится (см. DUEL_GUARD_REDUCTION).
DUEL_ZONES = ("head", "body", "hands", "legs")
DUEL_ZONE_LABELS = {
    "head": "Голова",
    "body": "Тело",
    "hands": "Руки",
    "legs": "Ноги",
}
DUEL_ZONE_EMOJI = {
    "head": "🧠",
    "body": "🫀",
    "hands": "✊",
    "legs": "🦵",
}
DUEL_AP_COST = 15             # списывается с обоих при старте боя
DUEL_RATING_WIN = 2           # рейтинг за победу
DUEL_RATING_LOSS = -3         # рейтинг за поражение
DUEL_RATING_DRAW = 0          # рейтинг за ничью
DUEL_RATING_FORFEIT = -1      # рейтинг тому, кто покинул бой («Покинуть дуэль»)
DUEL_RATING_FORFEIT_WIN = 1   # рейтинг сопернику, если противник покинул бой (меньше чистой победы)
DUEL_MIN_DAMAGE = 1           # минимум урона за попавший (не уклонённый) удар
DUEL_GUARD_REDUCTION = 0.5    # доля урона, остающаяся при угаданной зоне защиты
DUEL_HEAL_BETWEEN = 0         # восстановление HP между раундами (пока нет)
DUEL_CHALLENGE_TIMEOUT_SEC = 120   # сколько живёт неотвеченный вызов
DUEL_STALE_SEC = 1800              # зависшая дуэль авто-завершается как void
DUEL_GLOVES_NAME = "Дуэльные перчатки"
DUEL_GLOVES_DAMAGE = 7
DUEL_GLOVES_PRICE = 200
DUEL_GLOVES_SELL = 100
DUEL_CLUB_CARD_NAME = "Клубная карта «Дом Дуэлей»"
DUEL_CLUB_CARD_PRICE = 150
DUEL_CLUB_CARD_SELL = 75
DUEL_CLUB_CARD_DAYS = 30
# Дуэли доступны с этого статуса (и всем, кто выше по иерархии).
# v0.23.3: порог снижен с «Пилота 1 класса» (pilot1) до «Пилота 2 класса» (pilot2).
DUEL_ACCESS_TAG = "pilot2"

RARITY_LEVELS = {
    1: "Обычный",
    2: "Качественный",
    3: "Редкий",
    4: "Шедевр",
    5: "Легендарный",
}

# С этой редкости продажа предмета требует второго подтверждения (Редкий и выше).
SALE_CONFIRM_MIN_RARITY = 3

RARITY_EMOJI = {
    1: "⬜",
    2: "🟩",
    3: "🟦",
    4: "🟪",
    5: "🟧",
}

ITEM_CATEGORIES = {
    "documents": "Документы",
    "weapon": "Оружие",
    "consumable": "Расходники",
    "building": "Недвижимость",
    "housing": "Жильё",
    "furniture": "Мебель и расширения",
    "seeds": "Семена",
    "equipment": "Одежда",
    "resource": "Ресурсы",
    "special": "Особое",
    "special_dept": "Спец-отдел",
    "souvenirs": "Сувениры",
    "library_card": "Читательские билеты",
    "fishing": "Рыбалка",
    "mining": "⛏ Добыча ресурсов",
    "license": "Торговые лицензии",
    "recipes": "📜 Рецепты",
    "market": "🎪 Рынок",
    "duel_gear": "🥊 Дуэльное снаряжение",
    "duel_card": "🎫 Клубные карты",
}

# ── Рынок: слоты продажи ──
MARKET_BASE_SLOTS = 1          # слоты без лицензии
MARKET_LICENSE_SLOTS = 2       # доп. слоты при активной лицензии
MARKET_LICENSE_DAYS = 30       # срок действия лицензии (дней)
MARKET_LICENSE_PRICE = 500     # цена лицензии в НМ

# ── Налог на недвижимость (НМ/мес) ──
HOUSING_TAX = {
    "municipal": 0,
    "studio": 20,
    "apartment": 35,
    "improved": 60,
    "mansion": 100,
}

# ── Банк: лимит счёта туриста (НМ) ──
# Туристам доступен банк, но их счёт не может превышать этот лимит.
TOURIST_BALANCE_LIMIT = 200

# ── Данж: лимит хила (количество применений за забег) ──
DUNGEON_HEAL_SOFT_LIMIT = 6    # после этого — ×2/3
DUNGEON_HEAL_HARD_LIMIT = 10   # после этого — ×1/2
DUNGEON_HEAL_SOFT_MULT = 2 / 3
DUNGEON_HEAL_HARD_MULT = 1 / 2

# ── Сброс протухших забегов подземелья ──
# Если пилот вышел из подземелья (или застрял в нём), активный забег дольше
# этого времени считается «протухшим» и автоматически завершается — иначе он
# навсегда блокирует рыбалку и другие зоны («Ты в подземелье!»).
DUNGEON_RUN_STALE_SEC = 3600

# ── Данж: побег и дымовая шашка ──
# Без дымовой шашки побег даётся тяжело: базовый шанс ESCAPE_BASE_CHANCE +
# ESCAPE_HP_BONUS × (1 − hp) — от 25% при полном HP до 45% на грани смерти.
# «Дымовая шашка» ставится в отдельный слот снаряжения и даёт DUNGEON_SMOKE_ESCAPE%
# шанс убежать; с собой в подземелье можно взять не больше DUNGEON_SMOKE_MAX шт.
# От боссов не убегают вовсе (кнопка побега в бою с боссом не показывается).
ESCAPE_BASE_CHANCE = 25
ESCAPE_HP_BONUS = 20
DUNGEON_SMOKE_ESCAPE = 95
DUNGEON_SMOKE_MAX = 2
# В состоянии «очень пьян» шанс побега умножается на DUNGEON_ESCAPE_DRUNK_MULT,
# даже через дымовую шашку (95% → ~47.5%): едва держишься на ногах.
DUNGEON_ESCAPE_DRUNK_MULT = 0.5

AP_MAX = 150
AP_DAILY_RECOVERY = 100
AP_BONUS_FROM_CONSUMABLE = 50

# Лимит ДОПОЛНИТЕЛЬНОГО восстановления ОД через расходники за сутки.
# Естественный запас — 150 ОД (ap_max). Сверху можно восстановить ещё 150 ОД,
# а при достижении лимита наступает состояние «истощён» (передозировка).
AP_DAILY_RESTORE_LIMIT = 150
AP_EXHAUSTED_MINUTES = 2880          # 2 суток
AP_EXHAUSTED_DAILY_RECOVERY = 75     # суточное восстановление в «истощении»
AP_EXHAUSTED_MAX_AP = 90             # максимум ОД в «истощении»
# Лампа Круговорота в личном жилье: сокращает «истощение» (передозировку энергетиком) на N%
FIRE_LANTERN_EXHAUST_REDUCE_PCT = 50

# Водоросли: лимит применения в сутки (при превышении — «несварение»)
SEAWEED_DAILY_LIMIT = 6
DIGESTIVE_UPSET_MINUTES = 1440       # 24 часа

# Напитки с действием на состояние (поле items.drink_effect).
# Слабоалкогольный (пиво и т.п.): 3-я за сутки → «пьян»; 6-я → «очень пьян»
# (заменяет «пьян», снимается только через 6 часов). Пьётся где угодно.
ALCOHOL_WEAK_DRUNK_LIMIT = 3
ALCOHOL_WEAK_VERY_DRUNK_LIMIT = 6
# Крепкий алкоголь (водка и т.п.): 1-я за сутки → «пьян»; 2-я → «очень пьян».
ALCOHOL_STRONG_DRUNK_LIMIT = 1
ALCOHOL_STRONG_VERY_DRUNK_LIMIT = 2
DRUNK_MINUTES = 60
VERY_DRUNK_MINUTES = 360            # 6 часов

# Подписи типов напитков (для админки и карточки товара).
DRINK_EFFECT_LABELS = {
    "alcohol_weak": "🍺 Слабоалкогольный: 3 шт/сутки — «пьян», 6 — «очень пьян»",
    "alcohol_strong": "🥃 Крепкий алкоголь: 1 шт — «пьян», 2 — «очень пьян»",
    "indigestion": "🤢 Вызывает «несварение» на сутки",
    "exhaustion": "🥵 Вызывает «истощён» на 2 суток",
    "indigestion_exhaustion": "⚠️ Вызывает «несварение» и «истощён»",
    "none": "🥤 Безалкогольный, без действия на состояние",
}

# Спец-отдел: закрытая секция магазина, доступная по коду (4-8 цифр),
# который задаёт админ с правами управления магазином.
SPECIAL_DEPT_CODE_MIN_LEN = 4
SPECIAL_DEPT_CODE_MAX_LEN = 8
SPECIAL_DEPT_ATTEMPTS_LIMIT = 3     # ошибок кода подряд
SPECIAL_DEPT_BLOCK_MINUTES = 1440   # бан на 24 часа после 3 ошибок

# Рыбалка
FISH_AP_COST = 3                     # стоимость одного заброса удочки
# Водоросль как исход ловли с наживкой: % заброса, отрезанный от неудачных (промах),
# поклёвка рыбы не меняется. Пример: 4% → около 46% за 15 забросов при любой наживке.
FISH_BAIT_SEAWEED_CHANCE = 8
# Подземное водохранилище (награда за босса Крысиного капитана): улов дороже
# озера в разы (120/250/600 НМ против 8–120), плюс бой с моллюском может
# дополнительно списать ОД. Раньше водохранилище наследовало цену озера (3 ОД)
# и было в ~9 раз выгоднее на единицу ОД — v0.22.7: 5 ОД, как рекомендовал баланс.
RESERVOIR_AP_COST = 5

# Вес улова: от него зависит цена продажи (множитель к базовой цене).
# Разница между «Мелкой» и «Большой» — 25% стоимости. key хранится в БД как
# индекс +1 (small=1, medium=2, large=3).
FISH_WEIGHTS = [
    {"key": "small",  "label": "Мелкая",  "mult": 1.00, "chance": 40},
    {"key": "medium", "label": "Средняя", "mult": 1.15, "chance": 40},
    {"key": "large",  "label": "Большая", "mult": 1.25, "chance": 20},
]

# Срок годности: готовые блюда из еды — 10 дней, сырая еда (рыба, мясо, грибы) — 4 дня.
# Напитки, яды и полуфабрикаты (ломтики, филе, дольки) срока не имеют.
COOKED_DISH_SHELF_DAYS = 10
RAW_FOOD_SHELF_DAYS = 4
COOKED_NON_FOOD = ("Малая настойка здоровья", "Улучшенная настойка здоровья", "Энергетик",
                   "Бутылочка с ядом", "Пиво \"Мерцание Севера\"")
# Рыба продаётся за штуку: средний множитель по весу 1.11, берём чуть выше.
FISH_UNIT_MULT = 1.15

# Множитель выкупа рыбы казной (чистая продажа в магазин). Снижен до 0.35 (v0.48.5):
# сырая рыба дешевле, блюда из неё дороже (см. _migrate_fish_dish_prices).
FISH_TREASURY_SALE_MULT = 0.35

# Суточный лимит выкупа рыбы казной на одного игрока (НМ). Считается по сумме,
# полученной за продажу уловов «Скупщику» за текущие сутки (МСК). Позволяет
# ограничить «деньгопечатник у озера», не трогая цены сырья и крафт.
# Общий для сырой рыбы и жареной: жареное блюдо тоже уходит в этот лимит.
FISH_TREASURY_DAILY_LIMIT = 500
# Корзины суточного лимита казны (v0.48): сырое мясо, субпродукты разделки/переработки, готовые блюда.
# Сырая рыба — FISH_TREASURY_DAILY_LIMIT, сырые грибы и ягоды — FOREST_SOLD_DAILY_LIMIT (правится в админке).
MEAT_TREASURY_DAILY_LIMIT = 300
SUBPRODUCT_TREASURY_DAILY_LIMIT = 300
DISH_TREASURY_DAILY_LIMIT = 400

# --- Лес на окраине (v0.18.15) ---
FOREST_AP_COST = 4                 # запасной цена поиска, если у зоны нет ap_cost в БД
FOREST_WINTER_AP_SURCHARGE = 1     # зимой (сезон winter) каждая активность в лесу дороже на 1 ОД
                                  # (v0.18.19: опушка — 4 ОД, поляна — 5 ОД, задаётся
                                  # в forest_zones и правится в админке)
FOREST_RESULT_DELAY = (5, 10)      # результат поиска через 5–10 секунд
# Суточный лимит выкупа грибов казной на одного игрока (НМ). Считается по сумме
# продажи грибов (сырых и жареных) за текущие сутки МСК. Лес — единственный
# источник грибов, поэтому без потолка он перебивает рыбалку: сбор стоит 4 ОД,
# а выручка за сутки не ограничена. Рынок игроков кап не затрагивает.
FOREST_SOLD_DAILY_LIMIT = 250
# v0.18.18: лес разделён на опушку и лесную поляну, и доступ туристов задаётся
# для каждой зоны отдельно (forest_zones.allow_tourists, правится в админке).
# Опушка туристов пускает, поляна — нет. Этот флаг оставлен как значение по
# умолчанию для зон, которых ещё нет в БД.
FOREST_ALLOW_TOURISTS = False
# Встреча с кабаном — не чаще 1 раза на 12 попыток: у каждой попытки свой шанс,
# а если 11 попыток подряд зверь не встретился — 12-я гарантированно.
FOREST_BOAR_PITY_TARGET = 12
# Базовый шанс встречи с кабаном за один сбор грибов (в процентах). Раньше он
# жёстко равнялся 100/PITY (8.33%), из-за чего зверь попадался слишком часто —
# шанс отвязан от гарантии, чтобы встречи были реже при сохранении пity.
FOREST_BOAR_CHANCE = 4.0
# Стоимость смены позывного (первая установка — бесплатно, всегда).
CALLSIGN_PRICE = 500
# Базовое здоровье пилота в бою (плюс бонус HP из наград).
PILOT_BASE_HP = 100
# Базовый урон по статусу лежит в RANK_DAMAGE_TIERS (выше по файлу).
# PILOT_NO_WEAPON_DMG — запасное значение, если у пилота нет ни одного
# статуса из таблицы.
# Статы и урон кабана в мини-бою (ХП пилота: PILOT_BASE_HP + бонусы наград).
FOREST_BOAR_HP = 40
FOREST_BOAR_DMG = (4, 7)
FOREST_BOAR_DODGE = 15
# Штраф за проигрыш кабану: −10 ОД (до нуля, если не хватает).
FOREST_BOAR_LOSS_AP = 10
# Добыча за победу (сумма = 100).
FOREST_BOAR_LOOT = [
    ("Мясо кабана", 50),
    ("Шкура кабана", 20),
    ("Клык кабана", 10),
    ("", 20),  # пусто
]

# Белый Волк Севера — легендарный второй зверь леса (v0.27.0), заменил серого
# волка. Его нельзя убить: HP никогда не падает ниже 1, а при
# FOREST_WHITE_WOLF_AUTOWIN_HP и ниже волк «ярится» (силы, броня и здоровье
# словно возвращаются к нему) и побеждает следующим ударом. За поражение пилот
# получает суточное благословение; добычи с волка нет.
FOREST_WHITE_WOLF_HP = 120
FOREST_WHITE_WOLF_DMG = (7, 12)
FOREST_WHITE_WOLF_DODGE = 20
# Штраф за поражение от волка: −15 ОД (до нуля, если не хватает).
FOREST_WHITE_WOLF_LOSS_AP = 15
FOREST_WHITE_WOLF_CHANCE = 2.0
# Гарантия: если волк не встретился столько поисков подряд — встреча
# принудительна. Счётчик волка независим от кабаньего.
FOREST_WHITE_WOLF_PITY_TARGET = 36
# Кровотечение: шанс наложить при удачном ударе (%) и урон в HP за ход.
FOREST_WHITE_WOLF_BLEED_CHANCE = 30
FOREST_WHITE_WOLF_BLEED_DMG = 3
# Порог ярости: при HP <= этого значения волк бьёт наверняка (см. seed/логику).
FOREST_WHITE_WOLF_AUTOWIN_HP = 20
# Ключи суточных благословений (состояния из utils.states.STATE_CONF).
FOREST_WHITE_WOLF_SMALL_BLESSING = "внимание севера"
FOREST_WHITE_WOLF_BIG_BLESSING = "благословение севера"

# --- Враги вне подземелья (лес, рыбалка): стартовые значения для БД ---
# После первой записи параметры правит админ в разделе «⚔️ Враги»;
# константы нужны только для сида (ensure_forest_enemies / ensure_fishing_enemies).

# Кабан — параметры из FOREST_BOAR_* выше, перенесённые в строку сида.
FOREST_BOAR_SEED = {
    "key": "boar",
    "spot": "forest",
    "name": "Дикий кабан",
    "hp": FOREST_BOAR_HP,
    "dmg_min": FOREST_BOAR_DMG[0],
    "dmg_max": FOREST_BOAR_DMG[1],
    "dodge": FOREST_BOAR_DODGE,
    "loss_ap": FOREST_BOAR_LOSS_AP,
    "chance": FOREST_BOAR_CHANCE,
    "pity_target": FOREST_BOAR_PITY_TARGET,
    "reward_nm": 0,
    "photo_key": "city/forest_boar",
    "description": (
        "Зверь с опушки: бьёт головой на 4–7 HP, уклоняется в 15% ударов. "
        "Победа — мясо, шкура и клык; поражение — минус 10 ОД."
    ),
    # Дропы: (имя предмета, шанс %). Остальное — «пусто».
    "loot": [("Мясо кабана", 50), ("Шкура кабана", 20), ("Клык кабана", 10)],
}

# Белый Волк Севера — параметры из FOREST_WHITE_WOLF_* выше, перенесённые в
# строку сида. Своя гарантия (pity_target=36): встречается редко, но не реже,
# чем раз в 36 поисков поляны. При ударе может вызвать кровотечение. Добычи нет:
# за поражение — суточное благословение, победа над волком невозможна.
FOREST_WHITE_WOLF_SEED = {
    "key": "white_wolf",
    "spot": "forest",
    "name": "Белый Волк Севера",
    "hp": FOREST_WHITE_WOLF_HP,
    "dmg_min": FOREST_WHITE_WOLF_DMG[0],
    "dmg_max": FOREST_WHITE_WOLF_DMG[1],
    "dodge": FOREST_WHITE_WOLF_DODGE,
    "loss_ap": FOREST_WHITE_WOLF_LOSS_AP,
    "chance": FOREST_WHITE_WOLF_CHANCE,
    "pity_target": FOREST_WHITE_WOLF_PITY_TARGET,
    # v0.38.0: кровотечение — общий эффект при ударе (единая система).
    "on_hit_effects": [
        {"kind": "bleed", "chance": FOREST_WHITE_WOLF_BLEED_CHANCE,
         "dmg": FOREST_WHITE_WOLF_BLEED_DMG},
    ],
    "reward_nm": 0,
    "photo_key": "city/forest_white_wolf",
    "description": (
        "Легендарный Белый Волк Севера: HP 120, урон 7–12, уклонение 20%, "
        "рвущие раны. Его нельзя убить — раненый, он ярится и побеждает, но "
        "отпускает пилота с благословением. Добычи не оставляет."
    ),
    # Дропы отсутствуют: волк оставляет только суточные благословения.
    "loot": [],
}

# Ягоды леса (v0.41.19): отдельная кнопка «Искать ягоды» в каждой зоне. Единица — горсть.
FOREST_BERRY_BLUEBERRY = "Горсть черники"
FOREST_BERRY_RASPBERRY = "Горсть малины"
FOREST_BERRY_STRAWBERRY = "Горсть земляники"
FOREST_BEAR_SKIN_NAME = "Шкура медведя"
FOREST_BEAR_MEAT_NAME = "Мясо медведя"
# Лут медведя — один бросок: мясо и шкура делят карточки, остальное — пусто (шансы в %).
FOREST_BEAR_LOOT = ((FOREST_BEAR_MEAT_NAME, 30), (FOREST_BEAR_SKIN_NAME, 50))
# Исходы поиска ягод, в %. "bear" — встреча с медведем; пока медведь выключен
# (enabled=0), исход превращается в «ничего». Остаток до 100% — пусто.
FOREST_BERRY_TABLE = {
    "glade": ((FOREST_BERRY_BLUEBERRY, 50),),
    "clearing": ((FOREST_BERRY_BLUEBERRY, 40), (FOREST_BERRY_RASPBERRY, 25),
                 (FOREST_BERRY_STRAWBERRY, 20), ("bear", 5),
                 (FIRE_BERRY_NAME, 10)),  # Пылающие ягоды 10%; сумма 100%, пустых исходов не осталось
}
# Медведь: в 1.5 раза сильнее кабана, шкура точно. В поиске грибов не появляется (chance=0).
FOREST_BEAR_SEED = {
    "key": "bear",
    "spot": "forest",
    "name": "Медведь",
    "hp": round(FOREST_BOAR_HP * 1.5),
    "dmg_min": round(FOREST_BOAR_DMG[0] * 1.5),
    "dmg_max": round(FOREST_BOAR_DMG[1] * 1.5),
    "dodge": FOREST_BOAR_DODGE,
    "loss_ap": FOREST_BOAR_LOSS_AP,
    "chance": 0,
    "pity_target": 0,
    "enabled": 1,
    "reward_nm": 0,
    "photo_key": "city/forest_bear",
    "description": (
        "Медведь леса: в полтора раза сильнее кабана. Бьёт тяжело, шкура — "
        "трофей. Пока не активен: встречается только в ягодных поисках."
    ),
    "loot": [(FOREST_BEAR_SKIN_NAME, 100)],
}

# Клановая накидка (v0.41.19): покупается в клановой лавке, слот «Клановая накидка».
CLAN_CAPE_NAME = "Клановая накидка"
CLAN_CAPE_DODGE = 2                       # +% уклонения, пока накидка надета

# Мутировавший моллюск — редкий боевой улов в подземном водохранилище.
MOLLUSK_SEED = {
    "key": "mollusk",
    "spot": "reservoir",
    "name": "Мутировавший моллюск",
    "hp": 24,
    "dmg_min": 5,
    "dmg_max": 9,
    "dodge": 20,
    "loss_ap": 12,
    "chance": 4,
    "pity_target": 0,
    "reward_nm": 0,
    "photo_key": "city/mollusk",
    "description": (
        "Мутировавший моллюск из тёмной воды водохранилища: вместо рыбы он "
        "вцепляется в снасть. Урон 5–9 HP, уклоняется в 20% ударов. "
        "Победа — мясо моллюска (и очень редко жемчужина), поражение — минус 12 ОД."
    ),
    "loot": [("Мясо моллюска", 70), ("Жемчужина", 2)],
}

# Предметы добычи моллюска: имя → (описание, цена, продажа, редкость, категория, heal).
# Вне магазина (is_available=0): добываются только в водохранилище.
MOLLUSK_ITEM_SEEDS = [
    ("Мясо моллюска",
     "Плотное мясо мутировавшего моллюска. В сыром виде есть нельзя — прожарь на кухне.",
     120, 60, 2, "resource", 0),
    ("Жемчужина",
     "Редчайшая жемчужина из раковины мутировавшего моллюска. Только с него самого: "
     "в магазин не продаётся и на рынок не выставляется, пригодится в крафте.",
     1800, 900, 5, "resource", 0),
]

# Прямой лут моллюска — только с него самого: вне магазина, вне рынка игроков
# (market_ok=0) и с пометкой loot_only в базе. Жареное мясо — крафт, торгуется.
MOLLUSK_ENEMY_DROPS = ("Мясо моллюска", "Жемчужина")

# --- Железная копи (v0.31.0) — ресурсная локация по образцу леса и рыбалки ---
# Пилот заходит в копь и бьёт породу («⛏ Добыть руду»): 15 ОД за попытку,
# результат через 7–15 секунд. Без кирки копать нельзя. Базовый шанс успеха —
# 30%; кирка даёт надбавку (базовая +15%), итог не выше MINE_CHANCE_CAP. Провал —
# пусто (без штрафа ОД, ОД уже списаны за попытку). Врагов в копи пока один:
# Летучая мышь. Как в сборе грибов, её встреча бросается ПЕРЕД находкой руды и
# заменяет её (мышь прерывает добычу): свой шанс + гарантия раз в 12 попыток.
MINE_AP_COST = 12                 # стоимость одной попытки добычи
MINE_BASE_CHANCE = 60             # базовый шанс успеха без бонуса кирки (PLAN:432)
# Надбавка к шансу по рангу кирки (ранг 1..4; выше 4 — последнее значение): 65/70/80/90%.
MINE_PICKAXE_BONUS_BY_RANK = (5, 10, 20, 30)
MINE_CHANCE_CAP = 90              # потолок шанса успеха
MINE_RESULT_DELAY = (7, 15)       # результат добычи через 7–15 секунд
MINE_REQUIRED_STATUS = "pilot2"   # вход в копь — с «Пилота 2 класса»
MINE_GEM_CAP = 1                  # из самоцветов за бой выпадает не больше одного
MINE_PICKAXE_NAME = "Кирка"
# Кирка второго ранга: отдельный предмет (ранг = редкость), получается после достижения «Шахты» 2 ур.
MINE_PICKAXE2_NAME = "Кирка второго ранга"
MINE_PICKAXE2_ACH_LEVEL = 2
MINE_ORE_NAME = "Железная руда"
# Общий счётчик руды первого уровня (киркой, все пилоты): при достижении открывается второй уровень.
MINE_LEVEL2_ORE_TARGET = 1000
# Руды 1 уровня (утверждено владельцем 2026-11-21, PLAN.md:432). Состав мешка по рангу кирки:
# карточки руды = шанс успеха по рангу, остаток до 100 — «пусто». Ранг выше 4 — как 4.
MINE_COAL_NAME = "Уголь"
MINE_SALT_ORE_NAME = "Солевая руда"
# Соль (товар магазина): еженедельная выкладка идёт со склада и из солевой руды (1 кусок → 3 пачки).
SALT_ITEM_NAME = "Соль"
SALT_PACKS_PER_ORE = 3
# Опыт звания за закрытый государственный контракт на солевую руду (раз за поставку).
STATE_CONTRACT_XP_REWARD = 10
MINE_DOLOMITE_NAME = "Доломит"
MINE_PYRITE_NAME = "Пирит"
MINE_ORE_WEIGHTS_BY_RANK = {
    1: {MINE_COAL_NAME: 26, MINE_ORE_NAME: 17, MINE_SALT_ORE_NAME: 12, MINE_DOLOMITE_NAME: 7, MINE_PYRITE_NAME: 3},
    2: {MINE_COAL_NAME: 20, MINE_ORE_NAME: 16, MINE_SALT_ORE_NAME: 18, MINE_DOLOMITE_NAME: 10, MINE_PYRITE_NAME: 6},
    3: {MINE_COAL_NAME: 20, MINE_ORE_NAME: 16, MINE_SALT_ORE_NAME: 23, MINE_DOLOMITE_NAME: 13, MINE_PYRITE_NAME: 8},
    4: {MINE_COAL_NAME: 20, MINE_ORE_NAME: 16, MINE_SALT_ORE_NAME: 28, MINE_DOLOMITE_NAME: 16, MINE_PYRITE_NAME: 10},
}
# Руда, которую на рынке продают только паками (единиц в одном лоте). Новые руды добавляются сюда.
# Руды копи торгуются на рынке игроков и по контрактам на поставку (пачками, см. MARKET_PACK_SIZES).
MINE_MARKET_ORES = (MINE_ORE_NAME, MINE_COAL_NAME, MINE_SALT_ORE_NAME,
                    MINE_DOLOMITE_NAME, MINE_PYRITE_NAME)
MARKET_PACK_SIZES = {MINE_ORE_NAME: 5, MINE_COAL_NAME: 5, MINE_SALT_ORE_NAME: 5,
                     MINE_DOLOMITE_NAME: 5, MINE_PYRITE_NAME: 5}
# Гарантия встречи с Летучей мышью: базовый шанс за попытку и потолок — не реже,
# чем раз в N попыток. Правится в админ-редакторе врагов.
MINE_BAT_KEY = "bat"
MINE_BAT_SPOT = "iron"
MINE_BAT_CHANCE = 7.0
MINE_BAT_PITY_TARGET = 12

# Летучая мышь — единственный враг копи (пока). Живёт в глубоких штольнях:
# верткая (уклонение 35%), бьёт 3–7 HP, за поражение −15 ОД. Победа — редкий
# самоцвет; выпадает не больше одного за бой (MINE_GEM_CAP в коде handler'а).
MINE_BAT_SEED = {
    "key": MINE_BAT_KEY,
    "spot": MINE_BAT_SPOT,
    "name": "Летучая мышь",
    "hp": 22,
    "dmg_min": 3,
    "dmg_max": 7,
    "dodge": 35,
    "loss_ap": 15,
    "chance": MINE_BAT_CHANCE,
    "pity_target": MINE_BAT_PITY_TARGET,
    "reward_nm": 0,
    "photo_key": "city/mine_bat",
    "description": (
        "Летучая мышь из тёмных штолен: стремительная и верткая, уклоняется "
        "в 35% ударов, бьёт на 3–7 HP. Победа — редкий самоцвет; поражение — "
        "минус 15 ОД."
    ),
    # Дропы (имя предмета, шанс %): три самоцвета независимыми бросками, но
    # выпадет не больше одного за бой — кэп в коде handler'а.
    "loot": [("Изумруд", 1), ("Рубин", 1), ("Сапфир", 1)],
}

# Червь — враг второго уровня копи (только там). Вдвое сильнее мыши по урону и HP,
# броня, оглушение 25%, яд 8%; поражение — −20 ОД; самоцветов выпадает чаще мыши.
# Значения яда (урон за ход 2) и брони (2) — стартовые, владелец уточнит.
MINE_WORM_KEY = "worm"
MINE_WORM_SPOT = "deep"
MINE_WORM_CHANCE = 8.0
MINE_WORM_SEED = {
    "key": MINE_WORM_KEY,
    "spot": MINE_WORM_SPOT,
    "name": "Червь",
    "hp": 44,
    "dmg_min": 6,
    "dmg_max": 14,
    "dodge": 0,
    "armor": 2,
    "loss_ap": 20,
    "chance": MINE_WORM_CHANCE,
    "pity_target": 0,
    "reward_nm": 0,
    "photo_key": "city/mine_worm",
    "description": (
        "Червь из глубинных штолен второго уровня: кольчатое тело в броне, бьёт всем "
        "весом на 6–14 HP. Может оглушить и отравить. Поражение — минус 20 ОД."
    ),
    "on_hit_effects": [
        {"kind": "state", "key": "оглушён", "chance": 25},
        {"kind": "poison", "chance": 8, "dmg": 2},
    ],
    # Самоцветы выпадают чаще, чем у мыши (1% каждый): кэп — один за бой (MINE_GEM_CAP).
    "loot": [("Изумруд", 3), ("Рубин", 3), ("Сапфир", 3)],
}

# Руды второго уровня (после MINE_L2_ITEM_SEEDS).
MINE_L3_ORE_TARGET = 6000  # руды второго уровня, которые откроют третий уровень (стартовое значение)

# Предметы Железной копи: имя → (описание, цена, продажа, редкость, категория, heal).
# Кирка — обычный товар магазина (категория mining). Руда и самоцветы — вне
# магазина: руду покупает казна, самоцветы выпадают только с мыши.
MINE_ITEM_SEEDS = [
    (MINE_PICKAXE2_NAME,
     "Кирка второго ранга: закалённое полотно и удобная рукоять. Порода поддаётся "
     "заметно легче, а на втором уровне попытка стоит на 1 ОД меньше.",
     450, 225, 2, "mining", 0),
    (MINE_PICKAXE_NAME,
     "Простая кирка шахтёра: без неё в штольню не сунешься, а с ней порода "
     "поддаётся легче. Повышает шанс успешной добычи руды.",
     300, 150, 1, "mining", 0),
    (MINE_ORE_NAME,
     "Кусок железной руды из копей Нордхайма. Крафтовое сырьё: казна покупает "
     "её, и её можно продать пачками по 5 на рынке игроков.",
     50, 25, 1, "resource", 0),
    (MINE_COAL_NAME,
     "Кусок угля из штольни. Самая частая порода копи, топливо для будущей плавки.",
     20, 10, 1, "resource", 0),
    (MINE_SALT_ORE_NAME,
     "Белый солевой камень из копи. Из одного куска при переработке выходит две пачки соли.",
     30, 15, 2, "resource", 0),
    (MINE_DOLOMITE_NAME,
     "Доломит — светлая порода из копи, флюс для будущей плавки железа.",
     120, 60, 3, "resource", 0),
    (MINE_PYRITE_NAME,
     "Пиритовый блеск из жилы копи. Редкая порода, блестит на свету; пока бесполезна в крафте.",
     180, 90, 4, "resource", 0),
    ("Изумруд",
     "Гранёный изумруд из недр копей. Редкая находка — высокая цена при продаже в казну.",
     240, 120, 4, "resource", 0),
    ("Рубин",
     "Кроваво-красный рубин из глубоких штолен. Редкая находка — высокая цена при продаже в казну.",
     240, 120, 4, "resource", 0),
    ("Сапфир",
     "Синий, как ночное небо Севера, сапфир. Редкая находка — высокая цена при продаже в казну.",
     240, 120, 4, "resource", 0),
]

# Товары магазина в категории «⛏ Добыча ресурсов» (продаются в витрине).
MINE_SHOP_ITEMS = (MINE_PICKAXE_NAME, MINE_PICKAXE2_NAME)

# ── Второй уровень копи (решения владельца, 2026-12-02) ──
MINE_L2_AP_COST = 14  # база попытки второго уровня; скидки: кирка 2, баф, достижение «Шахты»
# Мешок второго уровня — те же 100 попыток: руды по весам таблицы редкости (×0,8),
# остальное — пустая попытка (сумма 80, пустых 20).
MINE_L2_ORE_WEIGHTS = {
    "Жильный кварц": 32,
    "Бокситы": 24,
    "Марганцевая руда": 12,
    "Хромит": 8,
    "Медно-никелевая руда": 3,
    "Самородный кобальт": 1,
}
# Руды второго уровня: скупка казной = sell_price (лестница: самая дешёвая — как 3-я ценная
# руда первого уровня, дальше по нарастанию). Цена магазина/шахты = 2×sell (как у первого).
MINE_L2_ITEM_SEEDS = [
    ("Жильный кварц", "Жильный кварц из глубоких штолен: чистый, нужен для электроники. Плавится с углем.",
     50, 25, 2, "resource", 0),
    ("Бокситы", "Бокситовая руда: дешёвая и частая. Сама по себе почти ничего не стоит: ценность — после переработки со щёлочью.",
     70, 35, 2, "resource", 0),
    ("Марганцевая руда", "Марганец для легированной стали: главный компонент базовой стали, расходуется большими объёмами.",
     120, 60, 2, "resource", 0),
    ("Хромит", "Хромит (хром): нужен для нержавейки и жаропрочных деталей. Встречается жилами, поэтому дорог.",
     180, 90, 3, "resource", 0),
    ("Медно-никелевая руда", "Медно-никелевая руда: при переработке с кислотой даёт медь, никель и примесь кобальта.",
     240, 120, 3, "resource", 0),
    ("Самородный кобальт", "Самородный кобальт — самый дорогой металл второго уровня. Нужен для сверхпрочных буров, аккумуляторов и магнитов.",
     400, 200, 4, "resource", 0),
]
# Все руды шахты (оба уровня): вкладка «Руда из шахты» в хранилище.
MINE_L2_ORE_NAMES = tuple(seed[0] for seed in MINE_L2_ITEM_SEEDS)
MINE_ALL_ORE_NAMES = (MINE_ORE_NAME, MINE_COAL_NAME, MINE_SALT_ORE_NAME,
                      MINE_DOLOMITE_NAME, MINE_PYRITE_NAME) + MINE_L2_ORE_NAMES
# Прямой лут Летучей мыши: вне магазина, вне рынка игроков (market_ok=0),
# с пометкой loot_only. Самоцветы пока не участвуют в крафте.
MINE_ENEMY_DROPS = ("Изумруд", "Рубин", "Сапфир")

# --- v0.38.0: Единая система эффектов при ударе врага ---
# У каждого врага (лес/рыбалка/копь/лесозаготовка/данж) может быть список
# эффектов on_hit_effects (JSON-массив на строке врага), которые накладываются
# при каждом попавшем ответном ударе. Длительность — в ходах боя: кровотечение
# и яд живут до конца боя, остальное — заданное число ходов (тикает в конце
# хода). Расширение: новая запись здесь + (если нужен свой тик) ветка в
# utils/onhit.py.
ON_HIT_EFFECTS = {
    "bleed": {
        "emoji": "🩸",
        "title": "Кровотечение",
        "until_battle_end": True,
        "params": (
            ("chance", "Шанс наложить, %", "percent"),
            ("dmg", "Урон, HP за ход", "int"),
        ),
        "hint": "Раны сочатся кровью каждый ход до конца боя.",
    },
    "poison": {
        "emoji": "☠️",
        "title": "Отравление",
        "until_battle_end": True,
        "params": (
            ("chance", "Шанс наложить, %", "percent"),
            ("dmg", "Урон, HP за ход", "int"),
        ),
        "hint": "Яд сочится каждый ход до конца боя.",
    },
    "frostbite": {
        "emoji": "💧",
        "title": "Обморожение",
        "until_battle_end": False,
        "default_rounds": 4,
        "params": (
            ("chance", "Шанс наложить, %", "percent"),
            ("rounds", "Сколько ходов", "int"),
        ),
        "hint": "Мороз сковывает тело: лечение хуже, пока не пройдёт.",
    },
    "state": {
        "emoji": "✨",
        "title": "Состояние",
        "until_battle_end": False,
        "needs_key": True,
        "params": (
            ("chance", "Шанс наложить, %", "percent"),
            ("rounds", "Сколько ходов", "int"),
        ),
        "hint": "Накладывает состояние игрока из STATE_CONF на ходы боя.",
    },
    "lifesteal": {
        "emoji": "🩸",
        "title": "Кровопийца",
        "until_battle_end": True,
        "params": (
            ("chance", "Шанс срабатывания, %", "percent"),
            ("pct", "Восполнение от нанесённого урона, %", "int"),
        ),
        "hint": "Часть нанесённого урона восстанавливает нападающему здоровье.",
    },
    "armor_pierce": {
        "emoji": "🗡",
        "title": "Пробитие брони",
        "until_battle_end": False,
        "params": (
            ("chance", "Шанс пробить броню, %", "percent"),
            ("pct", "Какая часть урона проходит мимо брони, % (50 или 100)", "int"),
        ),
        "hint": "Удар мимо брони: враг наносит pct% своего урона, броня пилота не режет.",
    },
}
ON_HIT_KIND_ORDER = ("bleed", "poison", "frostbite", "state", "lifesteal", "armor_pierce")
# Дефолтное число ходов для kind'а state — по ключу состояния.
ON_HIT_STATE_ROUNDS = {"оглушён": 3, "ослеплён": 4}

# --- Иерархия клана (Фаза 7.5) ---
# Роли членов клана по убыванию значимости. Хранятся в clan_members.role.
# 'leader' держится синхронизированным с clans.leader_id (_backfill_clan_member_roles).
# Должности seneschal/banner/elder — эксклюзивные: по одной на клан.
CLAN_ROLES = {
    "leader":    "👑 Глава клана",
    "seneschal": "🛡 Сенешаль клана",
    "banner":    "🚩 Знаменосец клана",
    "elder":     "⭐ Старшина",
    "member":    "▪️ Пилот клана",
}
CLAN_ROLE_ORDER = ("leader", "seneschal", "banner", "elder", "member")

# --- Лесозаготовка (v0.37.0) ---
# Ресурсная локация в лесу, вход кнопкой с Лесной поляны. Рубка деревьев
# по образцу добычи руды: 15 ОД за попытку, результат через 7–15 секунд,
# без топора нельзя, шанс = база + ступень топора (как кирка).
LOGGING_AP_COST = 12                 # стоимость одной попытки рубки
LOGGING_BASE_CHANCE = 35             # базовый шанс успеха без бонуса топора
LOGGING_AXE_BONUS_PER_RANK = 15      # надбавка к шансу за ступень топора
LOGGING_CHANCE_CAP = 90              # потолок шанса успеха
# Мешок добычи: персональный набор карточек на 100 попыток (рубка, руда). Исход каждой
# попытки — карточка; состав мешка = текущие шансы, мешок без суточного сброса.
GATHER_BAG_SIZE = 100
LOGGING_AXE_SLIP_CHANCE = 2          # шанс, что топор отскочит пилоту в плечо, % (целое — карточка мешка)
# Ушиб руки после отскока топора: следующие N попыток рубки дерева и добычи руды дороже на M ОД.
ARM_HURT_ATTEMPTS = 3
ARM_HURT_AP = 3
# «Ледяной покров» (морозное состояние): +ОД к ресурсным активностям — рыбалка, лес (сбор),
# рубка деревьев, шахта.
ICE_COAT_RESOURCE_AP = 1
LOGGING_RESULT_DELAY = (7, 15)       # результат рубки через 7–15 секунд
LOGGING_AXE_NAME = "Топор"
LOGGING_WOOD_NAME = "Бревна"
# Переработка брёвен (v0.38.2): в окне Лесозаготовки — два действия.
# 1) Распил на доски в артели: 1 бревно → LOGGING_PLANK_YIELD досок, за плату
#    LOGGING_PLANK_FEE НМ за бревно (деньги в казну), топор НЕ нужен.
# 2) Самостоятельная рубка дров: 1 бревно → LOGGING_FIREWOOD_YIELD паков дров,
#    бесплатно, но тратит LOGGING_FIREWOOD_AP_COST ОД; топор ОБЯЗАТЕЛЕН.
LOGGING_PLANK_NAME = "Доска"
LOGGING_FIREWOOD_NAME = "Пак дров"
LOGGING_PLANK_YIELD = 3               # досок из одного бревна
LOGGING_PLANK_FEE = 15                # НМ за распил одного бревна (в казну)
LOGGING_FIREWOOD_YIELD = 3            # паков дров из одного бревна
LOGGING_FIREWOOD_AP_COST = 4          # ОД за рубку дров из одного бревна
# Задание мастеров артели (v0.48.9): открывается с уровня «Дружелюбие» (см. db.REPUTATION_LEVELS).
# Сдача — ингредиенты на похлёбку на всю артель; взамен свиток рецепта (учится из инвентаря)
# и баф на рубку деревьев. Свиток нельзя продать и передать (db.UNTRANSFERABLE_ITEMS).
ARTEL_QUEST_REP_MIN = 50              # очков репутации артели, с которых открыто задание
ARTEL_QUEST_COST = (("Грибные кубики", 20), ("Бутылка чистой воды", 3), ("Соль", 1))
ARTEL_SOUP_NAME = "Грибная похлёбка"  # блюдо; свиток его рецепта выдаётся за сдачу задания
# Заказ мастеров: топор (решение владельца 2026-12-20). Открыт с «Товарищества», бонус рубки −1 ОД
# (как кирка 2 ранга на руду; базовый топор нужен по-прежнему).
AXE_QUEST_REP_MIN = 300
AXE_QUEST_COST = (("Жильный кварц", 2), ("Уголь", 2), ("Железная руда", 2), ("Пак дров", 1))
AXE_MASTER_NAME = "Топор Мастера Лесоруба"
AXE_MASTER_AP_BONUS = 1
ARTEL_SOUP_ATTEMPTS = 10              # попыток рубки деревьев с бафом после еды
ARTEL_SOUP_AP_BONUS = 2               # −ОД за попытку рубки деревьев во время баффа
# Змея и Неясыть: встреча бросается ПЕРЕД находкой бревен и заменяет её.
# Змея обычный враг (убиваема, может травить ядом), Неясыть — редкая и
# сильная, убить нельзя: отлетает при низком HP, может ослепить.
LOGGING_SNAKE_KEY = "snake"
LOGGING_OWL_KEY = "owl"
LOGGING_SPOT = "logging"
LOGGING_SNAKE_CHANCE = 8.0
LOGGING_SNAKE_PITY_TARGET = 10
LOGGING_OWL_CHANCE = 3.0
LOGGING_OWL_PITY_TARGET = 24
# Яд Змеи: шанс отравить при ответном ударе (%) и урон яда в HP за ход.
LOGGING_SNAKE_POISON_CHANCE = 30
LOGGING_SNAKE_POISON_DMG = 2
# Неясыть: при HP <= этого значения отлетает (убить нельзя). Шанс наложить
# ослепление при своём ударе (%) — хранится в on_hit_effects врага
# (эффект «состояние: ослеплён» на LOGGING_OWL_BLIND_ROUNDS ходов боя).
LOGGING_OWL_FLEE_HP = 20
LOGGING_OWL_BLIND_CHANCE = 30
LOGGING_OWL_BLIND_ROUNDS = 4

# Змея Лесозаготовки: верткая (уклонение 25%), бьёт 4–8 HP, может отравить
# (яд — −2 HP за ход на протяжении боя). Поражение — −10 ОД.
LOGGING_SNAKE_SEED = {
    "key": LOGGING_SNAKE_KEY,
    "spot": LOGGING_SPOT,
    "name": "Лесная змея",
    "hp": 30,
    "dmg_min": 4,
    "dmg_max": 8,
    "dodge": 25,
    "loss_ap": 10,
    "chance": LOGGING_SNAKE_CHANCE,
    "pity_target": LOGGING_SNAKE_PITY_TARGET,
    # v0.38.0: яд змеи — общий эффект при ударе (до конца боя).
    "on_hit_effects": [
        {"kind": "poison", "chance": LOGGING_SNAKE_POISON_CHANCE,
         "dmg": LOGGING_SNAKE_POISON_DMG},
    ],
    "reward_nm": 0,
    "photo_key": "city/logging_snake",
    "description": (
        "Лесная змея из подлеска: верткая (уклонение 25%), бьёт на 4–8 HP "
        "и может отравить — яд сочится ещё несколько ходов. Поражение — "
        "минус 10 ОД."
    ),
    # Дропы (имя предмета, шанс %): кожа — часто, яд — редко.
    "loot": [("Змеиная кожа", 50), ("Змеиный яд", 10), ("Мясо змеи", 50)],
}

# Неясыть Лесозаготовки: сильная и редкая. Убить НЕЛЬЗЯ: при HP <=
# LOGGING_OWL_FLEE_HP отлетает (победа — редкое перо). Может наложить
# ослепление. Поражение — −15 ОД.
LOGGING_OWL_SEED = {
    "key": LOGGING_OWL_KEY,
    "spot": LOGGING_SPOT,
    "name": "Неясыть",
    "hp": 90,
    "dmg_min": 7,
    "dmg_max": 12,
    "dodge": 30,
    "loss_ap": 15,
    "chance": LOGGING_OWL_CHANCE,
    "pity_target": LOGGING_OWL_PITY_TARGET,
    # v0.38.0: ослепление неясыти — общий эффект при ударе (состояние на ходы).
    "on_hit_effects": [
        {"kind": "state", "key": "ослеплён", "chance": LOGGING_OWL_BLIND_CHANCE,
         "rounds": LOGGING_OWL_BLIND_ROUNDS},
    ],
    "reward_nm": 0,
    "photo_key": "city/logging_owl",
    "description": (
        "Неясыть — сова-переросток из самых глухих закоулков леса. Бьёт "
        "сильно (7–12 HP) и может ослепить. Убить её нельзя: раненая "
        "просто отлетает. Поражение — минус 15 ОД."
    ),
    # Дропы (имя предмета, шанс %): перо редкое — выпадает не всегда
    # за победу (отлёт неясыти).
    "loot": [("Совиное перо", 35)],
}

# Предметы Лесозаготовки: имя → (описание, цена, продажа, редкость, категория, heal).
# Топор — обычный товар магазина (та же категория mining, что и Кирка).
# Бревна — ресурс (казна покупает, на рынок не выставляется).
# Дропы змеи и неясыти — loot_only, вне магазина и рынка.
LOGGING_ITEM_SEEDS = [
    (LOGGING_AXE_NAME,
     "Крепкий лесорубский топор: без него к срубам не подпустят. Повышает "
     "шанс успешной рубки деревьев.",
     300, 150, 1, "mining", 0),
    (LOGGING_WOOD_NAME,
     "Свежие срубленные брёвна из лесов Нордхайма. Крафтовое сырьё: казна "
     "покупает его, но на рынок игроков брёвна не выставляются.",
     40, 20, 1, "resource", 0),
    (LOGGING_PLANK_NAME,
     "Ровные доски, распиленные из брёвен на артельной пилораме. Идут на "
     "строительство и крафт: казна выкупает их для городского склада, "
     "а пилоты торгуют между собой.",
     34, 17, 1, "resource", 0),
    (LOGGING_FIREWOOD_NAME,
     "Пак дров — шесть аккуратно наколотых полешек, перевязанных лыком. "
     "Топливо для печей и личного жилья; казна покупает его для городского "
     "склада, пилоты торгуют между собой.",
     20, 10, 1, "resource", 0),
    ("Змеиная кожа",
     "Чешуйчатая кожа лесной змеи — гладкая и крепкая. Казна выкупает её "
     "как ценное сырьё.",
     80, 40, 2, "resource", 0),
    ("Змеиный яд",
     "Редкий флакон змеиного яда. Добыча с поверженной змеи — высоко "
     "ценится в казне.",
     200, 100, 4, "resource", 0),
    ("Совиное перо",
     "Гигантское перо Неясыти. Добыча за победу над совой, которую нельзя "
     "убить — редчайший трофей.",
     240, 120, 4, "resource", 0),
]

# Товары магазина Лесозаготовки (витрина «⛏ Добыча ресурсов», рядом с Киркой).
LOGGING_SHOP_ITEMS = (LOGGING_AXE_NAME,)
# Прямой лут Змеи и Неясыти: вне магазина, вне рынка игроков (market_ok=0),
# с пометкой loot_only.
LOGGING_ENEMY_DROPS = ("Змеиная кожа", "Змеиный яд", "Совиное перо")
# Ресурсы переработки (доски/дрова): казна выкупает их И игроки торгуют между
# собой — в отличие от брёвен, для них market_ok=1.
LOGGING_MARKET_RESOURCES = (LOGGING_PLANK_NAME, LOGGING_FIREWOOD_NAME)

REPORT_DAILY_LIMIT = 3
REPORT_AUTO_APPROVE_TROOPS = 100

# Гонорар ГосСМИ за публикацию (журналист/редактор): 10 НМ за выпуск,
# не более NEWS_PUBLISH_CAP публикаций в месяц на игрока.
NEWS_PUBLISH_BONUS = 10
NEWS_PUBLISH_CAP = 28

# Оклады за должности (ролевые) выплачиваются 28-го числа раз в месяц.
ROLE_SALARY_PAY_DAY = 28

# Максимум войск, который можно начислить за одни сутки по всем отчётам пилота
# (сумма одобренных отчётов за день). 0 — без ограничения. Меняется супер-админом
# в админке отчётов. Поле «всего» этим лимитом НЕ ограничивается.
REPORT_DAILY_PAY_CAP = 4000
REPORT_MAX_TROOPS = 1000000
REPORT_MAX_REGION = 38  # 0 = Столица, 1..38 регионы

# Вкладка админки «Отклонённые»: показываем только свежие решения — за последние N
# дней. Старое чистится из списка автоматически (сами записи остаются в БД).
REJECTED_REPORTS_FRESH_DAYS = 7
REJECTED_REPORTS_PAGE = 8

# --- Стена изречений (доска объявлений) ---
WALL_TEXT_MAX_LEN = 40                    # лимит символов на одно изречение
WALL_FREE_PER_DAY = 2                     # бесплатных сообщений в сутки
WALL_PAID_STEPS = [                        # далее платные ступени: (кол-во, цена НМ)
    (3, 30),
    (3, 90),
    (3, 200),
]
WALL_REVIEW_TOTAL = 11                    # максимум сообщений в сутки (2 + 3+3+3)
WALL_PAGE_SIZE = 5                        # постов на страницу стены
WALL_ARCHIVE_PAGE_SIZE = 8                # записей архива стены на страницу списка

# --- Отчёты пилотов: архив в Здании МВД и «Мои отчёты» ---
REPORT_ARCHIVE_PAGE = 8                    # отчётов на страницу архива МВД и в «Моих отчётах»

# --- Голосование Ратуши ---
POLL_MAX_DAYS = 10                        # максимум дней, сколько живёт опрос. Не закрыл
                                         # автор — закрывается сам, на POLL_MAX_DAYS сутки
                                         # после создания (по МСК).
POLL_VISIBLE = 4                          # сколько новейших опросов висит в меню голосования.
                                         # Всё, что старше (5-е и далее), автоматически
                                         # уходит в архив библиотеки.
POLL_ARCHIVE_DAYS_PER_PAGE = 5            # дней (дат) архива опросов на страницу списка
POLL_ARCHIVE_PER_DAY = 6                  # опросов под одним заголовком-днём

# --- Речь представителя ---
REP_SPEECH_MAX_LEN = 100                  # лимит символов одного обращения
REP_SPEECH_PER_DAY = 2                    # обращений в сутки от представителя

# --- Система званий (на основе войск) ---


AUTO_PROMOTE_MAX_TROOPS = 4040


def get_rank(troops: int) -> str:
    """Звание по войскам (автоматическое, до любого уровня)."""
    rank = RANKS[0][0]
    for rank_name, required in RANKS:
        if troops >= required:
            rank = rank_name
        else:
            break
    return rank


def get_effective_rank(troops: int, promoted_rank: str = None) -> str:
    """Звание для отображения: если есть admin-назначение — используем его,
    иначе автоматическое, но не выше «Старший Лейтенант» (дальше — только админ).
    """
    if promoted_rank:
        return promoted_rank
    rank = get_rank(troops)
    if rank not in AUTO_RANK_NAMES:
        return AUTO_RANK_NAMES[-1]
    return rank


def get_next_rank(troops: int) -> tuple:
    for rank_name, required in RANKS:
        if troops < required:
            return rank_name, required
    return RANKS[-1][0], RANKS[-1][1]


def get_rank_index(troops: int) -> int:
    for i, (rank_name, required) in enumerate(RANKS):
        if troops < required:
            return max(0, i - 1)
    return len(RANKS) - 1


