# Справочник констант `config.py`

> **Сгенерировано** `tools/export_config.py`. Перегенерация:
> `.venv\Scripts\python.exe tools/export_config.py`.
>
> Все модульные константы `config.py`, сгруппированные по секциям
> (комментариям-разделителям `# ── … ──`). Длинные значения усечены `…`;
> точное значение — в `config.py` по строке из первой колонки.

Всего констант: **568**; разделов: **16**.

## Буклет туриста

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `TOURIST_BOOKLET_NAME` | `'Буклет туриста'` |  | :9 |

## Без раздела

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `TOURIST_BOOKLET_DESCRIPTION` | `'Печатная карта Нордхайма для гостей города. Просматривай превью городских локаций — и отмечай их в буклете. Собери все 9 и получи награду от командования.'` |  | :10 |
| `TOURIST_BOOKLET_PRICE` | `1` |  | :13 |
| `TOURIST_BOOKLET_SELL_PRICE` | `0` | буклет не продаётся (иначе чек-лист теряется) | :14 |
| `TOURIST_BOOKLET_AWARD` | `'Опытный турист'` |  | :15 |
| `TOURIST_BOOKLET_AWARD_EMOJI` | `'🧭'` |  | :16 |
| `TOURIST_BOOKLET_AWARD_DESCRIPTION` | `'Посетил все городские локации Нордхайма по «Буклету туриста». Знак почётного гостя города.'` |  | :17 |
| `TOURIST_BOOKLET_REWARD_NM` | `20` |  | :19 |
| `TOURIST_BOOKLET_REWARD_TX` | `'booklet'` |  | :20 |
| `TOURIST_BOOKLET_LOCATIONS` | `('townhall', 'library', 'park', 'gossmi', 'bank', 'kvp', 'hq', 'contracts', 'nii')` |  | :23 |
| `CLAN_HALL_ENABLED` | `True` |  | :30 |
| `CLAN_LAND_TAX` | `{'house': 150, 'manor': 350, 'castle': 1000}` |  | :34 |
| `CLAN_LAND_TAX_EXEMPT_IDS` | `(12,)` | ВС НОРДХАЙМА | :35 |
| `CLAN_LAND_TAX_CASTLE_LOCK_MONTHS` | `3` |  | :37 |
| `ENCOUNTERS_ENABLED` | `False` |  | :41 |
| `ENCOUNTER_CHANCE` | `0.1` |  | :42 |
| `ENCOUNTER_DAILY_CAP` | `3` |  | :43 |
| `ENCOUNTER_COOLDOWN_MIN` | `30` |  | :44 |
| `RESERVE_STALE_DAYS` | `7` |  | :49 |
| `RESERVE_STALE_ICON` | `'⚪'` |  | :50 |
| `FIRELAB_SCARECROW_HP` | `25` |  | :53 |
| `FIRELAB_SCARECROW_DMG` | `(3, 5)` |  | :54 |
| `FIRELAB_SCARECROW_DODGE` | `10` |  | :55 |
| `FIRELAB_SCARECROW_ARMOR` | `1` | броня Пугала (стены соломы) | :56 |
| `FIRELAB_APPLE_CHILD_HP` | `27` |  | :57 |
| `FIRELAB_APPLE_CHILD_DMG` | `(2, 4)` |  | :58 |
| `FIRELAB_APPLE_CHILD_DODGE` | `9` |  | :59 |
| `FIRELAB_CROW_HP` | `16` |  | :60 |
| `FIRELAB_CROW_DMG` | `(2, 4)` |  | :61 |
| `FIRELAB_CROW_DODGE` | `20` |  | :62 |
| `FIRELAB_GHOST_HP` | `24` |  | :63 |
| `FIRELAB_GHOST_DMG` | `(2, 4)` |  | :64 |
| `FIRELAB_GHOST_DODGE` | `15` |  | :65 |
| `FIRELAB_HUB_DODGE` | `FIRELAB_GHOST_DODGE` |  | :66 |
| `FIRELAB_HUB_HP` | `FIRELAB_GHOST_HP` |  | :67 |
| `FIRELAB_HUB_DMG` | `FIRELAB_GHOST_DMG` |  | :68 |
| `FIRELAB_PUMPKIN_HP` | `60` |  | :69 |
| `FIRELAB_PUMPKIN_DMG` | `(4, 7)` |  | :70 |
| `FIRELAB_PUMPKIN_DODGE` | `5` |  | :71 |
| `FIRELAB_PUMPKIN_ARMOR` | `2` | броня босса | :72 |
| `FIRE_LAB_PIE_NAME` | `'Кусочек тыквенного пирога'` |  | :76 |
| `FIRE_LAB_CANDY_NAME` | `'Леденец языков пламени'` |  | :77 |
| `FIRE_LAB_HAY_NAME` | `'Пучок сена'` |  | :78 |
| `FIRE_LAB_BRANCH_NAME` | `'Ветка дерева'` |  | :79 |
| `FIRE_LAB_RECIPE_NAME` | `'Рецепт: Тыквенный пирог'` |  | :80 |
| `RECIPE_SCRAP_PRICE` | `5` | НМ за штуку: лишняя копия уже выученного рецепта (не ниже sell_price) | :81 |
| `SNOW_LEPKA_AP` | `3` | ОД за то, чтобы слепить снежок | :85 |
| `SNOW_TARGET_DAYS` | `10` | в цель можно кидать пилотов, заходивших в бота за последние N суток | :86 |
| `SNOW_BASE_HIT` | `60` | базовый шанс попадания, % | :87 |
| `SNOW_HIT_MIN` | `5` | пол шанса, % | :88 |
| `SNOW_HIT_MAX` | `95` | потолок шанса, % | :89 |
| `SNOW_ACC_PER_LEVEL` | `3` | +точность за каждый уровень достижения «Снежки», п.п. | :90 |
| `COMBAT_LOG_RETENTION_DAYS` | `60` |  | :96 |
| `SALE_LOG_RETENTION_DAYS` | `90` |  | :97 |
| `ITEM_TRANSFERS_RETENTION_DAYS` | `180` |  | :98 |
| `ENCOUNTERS_LOG_RETENTION_DAYS` | `90` |  | :99 |
| `CRAFT_LOG_RETENTION_DAYS` | `180` | craft_log: журнал крафта (экономика); economy_snapshot не чистится | :100 |
| `POISON_BOTTLE_NAME` | `'Бутылочка с ядом'` |  | :102 |
| `WEAPON_POISON_CHANCE` | `40` |  | :103 |
| `WEAPON_POISON_DMG` | `3` |  | :104 |
| `WEAPON_POISON_FIGHTS` | `5` |  | :105 |
| `ACTIVE_PILOT_MIN_TROOPS` | `50` | очков за игровые сутки (как «за сутки» в отчёте), чтобы получить баф | :109 |
| `ACTIVE_PILOT_AP_DISCOUNT` | `1` | скидка ОД на все активности, требующие ОД (минимум 1 ОД) | :110 |
| `FIRE_PUMPKIN_SEED_NAME` | `'Семечко тыквы'` | посадка в кадку / клан. сад | :111 |
| `FIRE_CROW_FEATHER_NAME` | `'Перо ворона'` | ресурс (дроп стража? — Ф5) | :112 |
| `FIRE_WIRE_NAME` | `'Моток железной проволоки'` | ингредиент трости | :113 |
| `FIRE_EGGS_NAME` | `'Яйца'` | ингредиент пирога (x2) | :114 |
| `FIRE_CROWN_NAME` | `'Огненный венец'` | голова: броня 2, лечение +25% | :115 |
| `FIRE_CLOAK_NAME` | `'Плащ Памяти'` | тело: броня 2, уклон +5% | :116 |
| `FIRE_GLOVES_NAME` | `'Перчатки стража посевов'` | руки: броня 2, уклон +3% | :117 |
| `FIRE_KEYS_NAME` | `'Вилы'` | оружие: +2 к удару, кровотечение | :118 |
| `FIRE_FLAME_DEVICE_NAME` | `'Ручное пламенеющее устройство'` | ингредиент трости | :119 |
| `ENGRAVE_TOOL_NAME` | `'Базовый гравировальный инструмент'` |  | :123 |
| `ENGRAVE_TOOL_PRICE` | `150` |  | :124 |
| `ENGRAVE_TOOL_HOLD_LIMIT` | `1` |  | :125 |
| `VILY_UPG_NAME` | `'Боевые северные вилы'` |  | :126 |
| `VILY_UPG_DMG` | `3` | +1 к базовому урону вил | :127 |
| `VILY_UPG_BLEED_P` | `20` | шанс кровотечения, было 15 | :128 |
| `VILY_UPG_BLEED_DMG` | `3` | урон кровотечения, было 2 | :129 |
| `VILY_UPG_RECIPE_PRICE` | `300` |  | :130 |
| `RECIPE_TOOL_NAMES` | `frozenset({ENGRAVE_TOOL_NAME})` |  | :131 |
| `FIRELAB_SCARECROW_SEED` | `{'key': 'scarecrow', 'spot': 'firelab', 'name': 'Пугало', 'hp': FIRELAB_SCARECROW_HP, 'dmg_min': FIRELAB_SCARECROW_DMG[0], 'dmg_max': FIRELAB_SCARECROW_DMG[1], 'dodge': FIRELAB_SCARECROW_DODGE, 'ar…` |  | :133 |
| `FIRELAB_APPLE_CHILD_SEED` | `{'key': 'apple_child', 'spot': 'firelab', 'name': 'Дитя Яблони', 'hp': FIRELAB_APPLE_CHILD_HP, 'dmg_min': FIRELAB_APPLE_CHILD_DMG[0], 'dmg_max': FIRELAB_APPLE_CHILD_DMG[1], 'dodge': FIRELAB_APPLE_C…` |  | :160 |
| `FIRELAB_CROW_SEED` | `{'key': 'crow', 'spot': 'firelab', 'name': 'Ворон', 'hp': FIRELAB_CROW_HP, 'dmg_min': FIRELAB_CROW_DMG[0], 'dmg_max': FIRELAB_CROW_DMG[1], 'dodge': FIRELAB_CROW_DODGE, 'loss_ap': 0, 'chance': 0, 'p…` |  | :187 |
| `FIRELAB_HUB_SEED` | `{'key': 'hub', 'spot': 'firelab', 'name': 'Хуб', 'hp': FIRELAB_HUB_HP, 'dmg_min': FIRELAB_HUB_DMG[0], 'dmg_max': FIRELAB_HUB_DMG[1], 'dodge': FIRELAB_HUB_DODGE, 'loss_ap': 0, 'chance': 0, 'pity_tar…` |  | :212 |
| `FIRELAB_PUMPKIN_SEED` | `{'key': 'pumpkin_boss', 'spot': 'firelab', 'name': 'Мощный Мистер Огненная Тыква', 'hp': FIRELAB_PUMPKIN_HP, 'dmg_min': FIRELAB_PUMPKIN_DMG[0], 'dmg_max': FIRELAB_PUMPKIN_DMG[1], 'dodge': FIRELAB_P…` |  | :239 |
| `FIRELAB_ENEMY_SEEDS` | `(FIRELAB_SCARECROW_SEED, FIRELAB_APPLE_CHILD_SEED, FIRELAB_CROW_SEED, FIRELAB_HUB_SEED, FIRELAB_PUMPKIN_SEED)` |  | :269 |
| `FIRE_EVENT_ENABLED` | `True` |  | :277 |
| `FIRE_EVENT_START` | `(2026, 10, 30, 0, 0)` | МСК, ночь на пятницу 30.10 | :278 |
| `FIRE_EVENT_DURATION_DAYS` | `7` | до ~00:00 МСК 6.11 (т.е. весь 5.11) | :279 |
| `FIRE_LAB_ENABLED` | `False` |  | :281 |
| `FIRE_EVENT_LAB_FEE` | `32` | вход в лабиринт, НМ | :282 |
| `FIRE_EVENT_MAX_ENTRIES_DAY` | `4` | максимум заходов за сутки | :283 |
| `FIRE_LAB_SESSION_TTL_SEC` | `3600` | неактивность: сессия закрывается автоматически (1 ч) | :284 |
| `NEWYEAR_EVENT_ENABLED` | `True` |  | :289 |
| `NEWYEAR_EVENT_START` | `(2026, 12, 31, 23, 0)` | МСК | :290 |
| `NEWYEAR_EVENT_END` | `(2027, 1, 11, 0, 0)` | МСК, не включая | :291 |
| `FIREWORKS_START` | `(2026, 12, 31, 23, 59)` | МСК | :293 |
| `FIREWORKS_DURATION_HOURS` | `3` |  | :294 |
| `CUBE_FACTION_KEY` | `'knights'` |  | :297 |
| `KNIGHTS_BALSAM_NAME` | `'Согревающий рыцарский бальзам'` |  | :299 |
| `KNIGHTS_BALSAM_PRICE` | `30` |  | :300 |
| `KNIGHTS_BALSAM_DODGE_PCT` | `3` | уворот +3% на весь бой (с врагом, против которого выпит) | :301 |
| `KNIGHTS_KEY_NAME` | `'Ключ ледяного куба'` |  | :302 |
| `KNIGHTS_KEY_PRICE` | `50` |  | :303 |
| `KNIGHTS_REP_PER_ENEMY` | `5` |  | :308 |
| `KNIGHTS_PROGRAMMATOR_NAME` | `'Программатор ледяного куба'` | 300 НМ, с уровня «Дружба» (два символа кода видны) | :309 |
| `OMS_FLASK_NAME` | `'Склянка ОМС'` | пустая: особое морозостойкое стекло; не передаётся и не на рынке | :310 |
| `OMS_FLASK_PRICE` | `75` | НМ в лавке оплота | :311 |
| `OMS_WATER_FLASK_NAME` | `'Склянка кристально чистой морозной воды'` | наполненная у озера куба | :312 |
| `KNIGHTS_SHOP_LEVELS` | `{KNIGHTS_BALSAM_NAME: 'neutral', KNIGHTS_KEY_NAME: 'neutral', KNIGHTS_PROGRAMMATOR_NAME: 'friendship', OMS_FLASK_NAME: 'worship', 'Перчатки Ледяного Прецептора': 'friendly', 'Ботинки Ледяного Преце…` |  | :313 |
| `PRECEPTOR_SHOP_PRICES` | `(('Перчатки Ледяного Прецептора', 200), ('Ботинки Ледяного Прецептора', 250), ('Шлем Ледяного Прецептора', 300), ('Штаны Ледяного Прецептора', 300), ('Куртка Ледяного Прецептора', 450), ('Сабля Лед…` |  | :326 |
| `CUBE_POOL_COUNTS` | `{'basic': 29, 'special': 8, 'strong': 19, 'trap': 16, 'empty': 14, 'sub_boss': 1, 'boss': 1}` |  | :336 |
| `CUBE_RUN_ROOMS` | `30` |  | :345 |
| `CUBE_OPTIONS` | `4` | кнопок выбора следующей комнаты | :346 |
| `CUBE_SUB_BOSS_ROOM` | `17` | саб-босс Крампус: всегда в этой комнате (все кнопки перед ней — его код) | :347 |
| `CUBE_BOSS_ROOM` | `25` | главный босс: всегда в этой комнате | :348 |
| `CUBE_REPEAT_CHANCE` | `2` | % за выбор: саб-босс (после 17) или главный босс (после 25) выпадает снова | :349 |
| `CUBE_POWER_STEP_PCT` | `10` | сила куба: +% к HP и урону врагов за каждый пройденный заход | :350 |
| `CUBE_WATER_HEAL` | `40` | озеро: кристально чистая вода — HP, один раз за заход | :351 |
| `CUBE_WATER_AP` | `10` | ...и ОД за ту же воду | :352 |
| `CUBE_CODE_LENGTH` | `6` | символов в коде: первый — буква, остальные — цифры | :353 |
| `CUBE_CODE_LETTERS` | `'АБВГДЕЖЗИКЛМНОПРСТУФХЦЧШЭЮЯ'` |  | :354 |
| `CUBE_CODE_REVEAL` | `((300, 1), (1000, 2), (3000, 3), (5000, 4))` |  | :356 |
| `CUBE_PROGRAMMATOR_PRICE` | `300` | НМ | :357 |
| `CUBE_PROGRAMMATOR_CHARGE_ROOMS` | `4` | заряд: после стольких обычных комнат | :358 |
| `CUBE_GLADE_HP_COST` | `25` | «умиротворение»: −максимум здоровья на забег | :359 |
| `CUBE_GLADE_ARMOR` | `3` | ...и +броня на забег | :360 |
| `CUBE_TRAP_DMG` | `5` | ловушка: плоский урон здоровью (предложение) | :361 |
| `CUBE_SPECIAL_KINDS` | `('glade', 'forge', 'tree', 'cave', 'master', 'bars', 'lake', 'secret')` |  | :363 |
| `CUBE_FORGE_DMG` | `2` | кузня: +урон оружия (предложение, владелец уточнит число) | :364 |
| `CUBE_FORGE_ROOMS` | `3` | кузня: на три ближайшие комнаты | :365 |
| `CUBE_TREE_REGEN` | `1` | древо: +1 здоровья за ход в бою (как огненный круговорот) | :366 |
| `CUBE_BUFF_ROOMS_BY_REP` | `((0, 3), (1000, 4), (3000, 5), (5000, 7))` |  | :369 |
| `CUBE_BUFF_STRENGTH_BY_REP` | `((0, 0), (1000, 1), (3000, 2), (5000, 3))` |  | :370 |
| `CUBE_CAVE_DODGE_DOWN` | `5` | пещера: −5% уворота врагов (вариант из PLAN, владелец выбрал) | :371 |
| `CUBE_CAVE_ROOMS` | `3` |  | :372 |
| `CUBE_MASTER_TITLE` | `'Кузнец-Отшельник'` | мастер железного льда (имя утверждено 2026-12-29) | :373 |
| `CUBE_MASTER_NAME` | `'Хальвар Исенгар'` |  | :374 |
| `CUBE_SHARPEN_DMG` | `1` | заточка: +урон оружия | :375 |
| `CUBE_SHARPEN_BATTLES` | `3` | ...на столько боёв (очки рыцарей ниже «Дружбы») | :376 |
| `CUBE_SHARPEN_BATTLES_IDEAL` | `5` | ...идеальная заточка на столько боёв (от «Дружбы») | :377 |
| `CUBE_SHARPEN_MATERIAL_NAME` | `'Жильный кварц'` | за каждую заточку после первой бесплатной (1 шт.) | :378 |
| `CUBE_SMITH_TIER_REP` | `1000` | от этого порога (очки рыцарей, «Дружба»): обмен открыт, заточка идеальная, кузнец иначе говорит | :379 |
| `CUBE_BARS_ROOMS` | `8` | снежный барс: идёт с пилотом 8 комнат после победы | :380 |
| `CUBE_BARS_HEAL` | `10` | лечит 10 HP... | :381 |
| `CUBE_BARS_HEAL_EVERY` | `3` | ...каждые 3 комнаты (предложение из PLAN) | :382 |
| `CUBE_LAKE_CHANCE` | `50` | озеро: шанс поймать рыбу за один заброс (предложение, владелец уточнит) | :383 |
| `CUBE_SECRET_CODE_LENGTH` | `10` |  | :384 |
| `CUBE_SECRET_CODE` | `None` | код кодовой двери пока не задан (владелец пришлёт) | :385 |
| `CUBE_CRANBERRY_NAME` | `'Снежная костяника'` |  | :387 |
| `CUBE_CRANBERRY_POWDER_NAME` | `'Мерцающий костяной порошок'` |  | :388 |
| `CUBE_OTHERWORLD_ESSENCE_NAME` | `'Потусторонняя эссенция'` |  | :389 |
| `CUBE_ESSENCE_CHANCE` | `1` | % за сбор костяники на полянке (супер-редкий шанс, предложение) | :390 |
| `CUBE_GLADE_BERRIES_MIN` | `1` | «собрать костянику»: горстей от 1 до 3 | :391 |
| `CUBE_GLADE_BERRIES_MAX` | `3` |  | :392 |
| `CUBE_GLADE_BERRIES_AP` | `10` | сбор костяники на полянке: ОД | :393 |
| `CUBE_CAVE_MINE_ATTEMPTS` | `4` | пещера: попыток добычи (железный лёд или кристалл мороза) | :394 |
| `CUBE_CRYSTAL_NAME` | `'Мерцающий кристалл мороза'` |  | :395 |
| `CUBE_CRYSTAL_CHANCE` | `25` | % удачной попытки в пещере, которая даёт кристалл | :396 |
| `CUBE_BARS_DMG` | `5` | барс-союзник: урон врагу за один удар | :397 |
| `CUBE_BARS_ATTACK_EVERY` | `(3, 4)` | ...раз в 3 или 4 хода боя (выбирается случайно) | :398 |
| `CUBE_BARS_BLEED_CHANCE` | `30` | % удара барса: кровотечение на врага | :399 |
| `CUBE_BARS_BLEED_TURNS` | `3` | кровотечение длится столько ходов | :400 |
| `CUBE_BLEED_DMG` | `2` | урон кровотечения за ход | :401 |
| `CUBE_ENEMY_FROSTBITE_CHANCE` | `{'cube_basic_1': 5, 'cube_basic_2': 5, 'cube_basic_3': 5, 'cube_strong_1': 10, 'cube_strong_2': 10, 'cube_strong_3': 10, 'cube_sub_boss': 15, 'cube_boss': 20}` |  | :404 |
| `KNIGHTS_REP_BY_GROUP` | `{'cube_basic_1': 2, 'cube_basic_2': 2, 'cube_basic_3': 2, 'cube_bars': 0, 'cube_strong_1': 3, 'cube_strong_2': 3, 'cube_strong_3': 3, 'cube_sub_boss': 4, 'cube_boss': 5}` |  | :411 |
| `CUBE_MINE_ATTEMPTS` | `2` | пустая комната — ледяной коридор: попыток отколоть кусок льда | :417 |
| `CUBE_MINE_AP` | `15` | ОД за попытку | :418 |
| `CUBE_MINE_CHANCE` | `30` | % удачной добычи за попытку (кусок железного льда) | :419 |
| `CUBE_ATTEMPTS_PER_DAY` | `5` |  | :420 |
| `CUBE_FREE_KEY_PER_DAY` | `1` | бесплатный заход в день... | :421 |
| `CUBE_FREE_KEY_MIN_REP` | `1000` | ...только при очках рыцарей от 1000 («Дружба», видны две цифры комнаты) | :422 |
| `NEWYEAR_GIFT_ITEMS` | `(('Мандарин', 2), ('Шампанское Сияние Севера', 1), (KNIGHTS_KEY_NAME, 1), ('Звездочка для елки', 1))` |  | :425 |
| `LOTTERY_TICKET_PRICE` | `35` |  | :434 |
| `LOTTERY_FIRST_NUMBER` | `10001` |  | :435 |
| `LOTTERY_MAX_PER_BUY` | `5` |  | :436 |
| `LOTTERY_DRAW_AT_MSK` | `(2027, 1, 10, 12, 0)` |  | :439 |
| `LOTTERY_PRIZES` | `(1500, 1000, 500)` |  | :440 |
| `NEWYEAR_OUTFIT_ITEMS` | `({'name': 'Шлем Ледяного Прецептора', 'slot': 'head', 'armor': 3}, {'name': 'Куртка Ледяного Прецептора', 'slot': 'body', 'armor': 4}, {'name': 'Перчатки Ледяного Прецептора', 'slot': 'hands', 'arm…` |  | :445 |
| `NEWYEAR_SUPER_SET_ITEMS` | `({'name': 'Шлем Первозданного Покрова', 'slot': 'head', 'armor': 4}, {'name': 'Куртка Первозданного Покрова', 'slot': 'body', 'armor': 5}, {'name': 'Перчатки Первозданного Покрова', 'slot': 'hands'…` |  | :471 |
| `NEWYEAR_ICE_NAME` | `'Железный лёд'` |  | :481 |
| `NEWYEAR_BOSS_DROP_NAME` | `'НГ дроп босса куба'` |  | :482 |
| `NEWYEAR_FORGE_NEEDS` | `((NEWYEAR_ICE_NAME, 6), (NEWYEAR_BOSS_DROP_NAME, 6))` |  | :483 |
| `NEWYEAR_FORGE_PAPER_NAME` | `'Разрешение на доступ в кузницу ордена'` |  | :486 |
| `NEWYEAR_IMPROVED_STAFF_NAME` | `'Улучшенный витой посох Морозного Сенешаля'` |  | :487 |
| `NEWYEAR_SUPER_GLAIVE_NAME` | `'Глефа Первозданного Покрова'` |  | :488 |
| `ELECTRIC_TICKS` | `2` |  | :492 |
| `ELECTRIC_BONUS_DMG` | `2` |  | :493 |
| `ELECTRIC_DODGE_DOWN` | `5` |  | :494 |
| `BOSS_PHASE2_HP_PCT` | `33` |  | :497 |
| `BOSS_PHASE2_DMG_MULT` | `1.5` |  | :498 |
| `NEWYEAR_FIREWORK_NAME` | `'Новогодний фейерверк'` |  | :500 |
| `NEWYEAR_FIREWORK_DMG` | `5` |  | :501 |
| `NEWYEAR_IGLA_NAME` | `'Игла признания'` |  | :503 |
| `NEWYEAR_IGLA_DMG` | `3` |  | :504 |
| `NEWYEAR_AUX_CONSUMABLES` | `{NEWYEAR_FIREWORK_NAME: NEWYEAR_FIREWORK_DMG, NEWYEAR_IGLA_NAME: NEWYEAR_IGLA_DMG}` |  | :505 |
| `NEWYEAR_PRECEPTOR_SET` | `('Шлем Ледяного Прецептора', 'Куртка Ледяного Прецептора', 'Перчатки Ледяного Прецептора', 'Ботинки Ледяного Прецептора', 'Штаны Ледяного Прецептора', 'Сабля Ледяного Прецептора')` |  | :506 |
| `NEWYEAR_SENESCHAL_SET` | `('Шлем Морозного Сенешаля', 'Куртка Морозного Сенешаля', 'Перчатки Морозного Сенешаля', 'Ботинки Морозного Сенешаля', 'Штаны Морозного Сенешаля', 'Витой посох Морозного Сенешаля')` |  | :509 |
| `NEWYEAR_FISH_NAMES` | `('Стеклянный Малёк', 'Слепая Ледяная Рыба', 'Зеркальный Голец Инъёрда')` |  | :514 |
| `NEWYEAR_FISH_RENAMES` | `{'НГ рыба 1': 'Стеклянный Малёк', 'НГ рыба 2': 'Слепая Ледяная Рыба', 'НГ рыба 3': 'Зеркальный Голец Инъёрда'}` |  | :516 |
| `NEWYEAR_FISH_TIER_WEIGHTS` | `(60, 30, 10)` | веса обычной/необычной/редкой при обычном улове (предложение) | :518 |
| `NEWYEAR_FISH_SUPER` | `'Искроглазый Осетрёнок'` | суперредкая, нельзя съесть; обмен у Мастера — позже | :519 |
| `CUBE_LAKE_SUPER_CHANCE` | `1` | % за заброс (предложение владельца: 1–2%) | :520 |
| `NEWYEAR_ORNAMENT_NAMES` | `('Елочная игрушка 1', 'Елочная игрушка 2', 'Елочная игрушка 3', 'Елочная игрушка 4', 'Елочная игрушка 5')` |  | :521 |
| `FIRE_LAB_FORK_KEY` | `'city/fire_maze'` | развилка (вход/смерть/уход/финиш) | :525 |
| `FIRE_LAB_WELL_KEY` | `'city/fire_well'` | Колодец | :526 |
| `FIRE_LAB_TREE_KEY` | `'city/fire_tree'` | Древо Огня | :527 |
| `FIRE_LAB_SCARECROW_BLIND_P` | `0.15` | Пугало: «сено в лицо» — ослепление | :532 |
| `FIRE_LAB_APPLE_STUN_P` | `0.1` | Дитя Яблони: «яблочко» — оглушение | :533 |
| `FIRE_LAB_CROW_BLIND_P` | `0.15` | Ворон: ослепление (как сова) | :534 |
| `FIRE_LAB_HUB_SLOW_P` | `0.25` |  | :535 |
| `FIRE_LAB_HUB_SLOW_ROUNDS` | `3` |  | :536 |
| `FIRE_LAB_HUB_PLAYER_DODGE_PENALTY` | `35` |  | :537 |
| `FIRE_LAB_HUB_ENEMY_DODGE_BONUS` | `10` |  | :538 |
| `FIRE_LAB_BOSS_BURN_P` | `0.25` | Босс «Мистер Тыква»: поджиг игрока | :539 |
| `FIRE_LAB_BOSS_BURN_DMG` | `2` | −HP/ход | :540 |
| `FIRE_LAB_BOSS_BURN_ROUNDS` | `3` |  | :541 |
| `FIRE_LAB_BOSS_MAX` | `2` | максимум встреч с боссом за заход | :542 |
| `FIRE_LAB_ROOMS_MAX` | `25` | после 25 комнат-развилок выход автоматом | :543 |
| `FIRE_LAB_TIER_MAX` | `10` | кап усилений | :546 |
| `FIRE_LAB_TIER_HP_STEP` | `2` | +HP всем врагам за тир (1–4) | :547 |
| `FIRE_LAB_TIER_HP_LAST` | `8` | 5-й тир: разово +8 (итого +16) | :548 |
| `FIRE_LAB_TIER_HP_STEP_MID` | `4` | +HP всем врагам за тир (6–9) | :549 |
| `FIRE_LAB_TIER_HP_10` | `16` | 10-й тир: разово +16 | :550 |
| `FIRE_LAB_TIER_LOOT_STEP` | `0.02` | лут ×(1+2%) за тир (1–4, 6–9) | :551 |
| `FIRE_LAB_RARE_MIN_RARITY` | `3` | редкий лут = предмет с полем редкости >= 3 («Редкий» и выше) | :552 |
| `FIRE_LAB_RARE_TIER_BONUS` | `0.014` | редкий лут: +1.4 п.п. шанса за каждый тир (в долях) | :553 |
| `FIRE_LAB_TIER_LOOT_LAST` | `0.1` | 5-й и 10-й тиры: ×(1+10%) | :554 |
| `FIRE_LAB_WELL_MAX` | `3` | максимум посещений колодца за заход | :557 |
| `FIRE_LAB_TREE_MAX` | `1` | древо — раз за заход | :558 |
| `FIRE_LAB_ROOM_WEIGHTS` | `{(False, True): (('tree', 9), ('well', 6), ('enemy', 60)), (False, False): (('enemy', 65),), (True, True): (('tree', 9), ('well', 6), ('boss', 32), ('enemy', 41)), (True, False): (('boss', 32), ('e…` |  | :562 |
| `FIRE_TREE_DMG_BONUS_PCT` | `15` | +15% урона | :571 |
| `FIRE_TREE_REGEN_HP` | `1` | +1 HP после каждого удара игрока | :572 |
| `FIRE_LAB_PATTERN_WELL` | `('L', 'L', 'S', 'S')` | ЛЛПП → Колодец (до 3) | :576 |
| `FIRE_LAB_PATTERN_TREE` | `('L', 'L', 'S', 'S', 'R', 'R')` | ЛЛППНН → Древо Огня (1) | :577 |
| `FIRE_LAB_WELL_FISH_TRIES` | `6` | попыток рыбалки за один визит в Колодец | :580 |
| `FIRE_LAB_WELL_HEAL` | `50` | колодец: фиксированное лечение за визит, HP | :581 |
| `FIRE_LAB_WELL_AP` | `10` | колодец: восстановление ОД за визит (не выше максимума) | :582 |
| `FIRE_SET_REGEN_HP` | `1` | сет праздничной одежды+оружия: регенерация за ход в Лабиринте | :583 |
| `FIRE_EXCHANGE_ENABLED` | `True` |  | :586 |
| `FIRE_EXCHANGE_OFFERS` | `((FIRE_LAB_HAY_NAME, 3, FIRE_LAB_PIE_NAME, 1), (FIRE_LAB_BRANCH_NAME, 3, FIRE_LAB_CANDY_NAME, 1), (((FIRE_LAB_HAY_NAME, 15), (FIRE_LAB_BRANCH_NAME, 15)), 'Рецепт: Леденец из ягод', 1))` |  | :587 |
| `FIRE_LAB_FISH_DELAY` | `(7, 15)` | колодец: поклёвка через N секунд (как на озере) | :595 |
| `FIRE_LAB_NOBAIT_FIND_P` | `0.12` | колодец без наживки: шанс поднять что-то со дна (%/100) | :596 |
| `FIRE_LAB_NOBAIT_FIND` | `((FIRE_WIRE_NAME, 35), (FIRE_LAB_HAY_NAME, 65))` | что поднимается без наживки (вес) | :597 |
| `FIRE_LAB_FISH_OSETR_NAME` | `'Спектральная Латимерия'` | рыба 1 (rarity 2) | :602 |
| `FIRE_LAB_FISH_SOUL_NAME` | `'Скелетная Арована'` | рыба 2 (rarity 3) | :603 |
| `FIRE_LAB_FISH_CARP_NAME` | `'Пылающая Душа'` | рыба 3 (rarity 4, редкая) | :604 |
| `FIRE_LAB_FISH_TABLE` | `((FIRE_LAB_FISH_OSETR_NAME, 60), (FIRE_LAB_FISH_SOUL_NAME, 25), (FIRE_LAB_FISH_CARP_NAME, 15))` | взвешенный выбор улова | :605 |
| `FIRE_FISHER_ACH_KEY` | `'fire_fisher'` |  | :611 |
| `FIRE_FISHER_THRESHOLD` | `3` |  | :612 |
| `FIRE_FISHER_REWARD_NM` | `150` |  | :613 |
| `FIRE_LAB_PIE_HEAL` | `15` |  | :615 |
| `FIRE_LAB_CANDY_HEAL` | `12` |  | :616 |
| `FIRE_PUMPKIN_NAME` | `'Тыква'` | плод; ингредиент пирога | :620 |
| `FIRE_SUGAR_NAME` | `'Сахар'` | ингредиент пирога | :621 |
| `FIRE_KEYS_DMG` | `2` |  | :622 |
| `FIRE_KEYS_BLEED_P` | `15` |  | :623 |
| `FIRE_KEYS_BLEED_DMG` | `2` |  | :624 |
| `FIRE_CROWN_HEAL_BONUS_PCT` | `25` |  | :625 |
| `FIRE_CLOAK_DODGE` | `5` |  | :626 |
| `FIRE_GLOVES_DODGE` | `3` |  | :627 |
| `FIRE_CANE_NAME` | `'Обжигающая трость'` | оружие: удар 3, поджог 20% | :628 |
| `FIRE_CANE_DMG` | `3` |  | :629 |
| `FIRE_CANE_BURN_P` | `20` |  | :630 |
| `FIRE_CANE_BURN_DMG` | `2` |  | :631 |
| `FIRE_CANE_BURN_ROUNDS` | `3` |  | :632 |
| `FIRE_LANTERN_NAME` | `'Лампа Круговорота'` | награда за «Чтящего Предков» (Ф4б) | :633 |
| `FIRE_MUSHROOM_NAME` | `'Огненный гриб'` | гриб леса; только пожертвование | :636 |
| `FIRE_BERRY_NAME` | `'Горсть Пылающих ягод'` | ягода леса (прогалина); только пожертвование | :637 |
| `FIRE_ORE_NAME` | `'Пламенная руда'` | добыча шахты; только пожертвование | :638 |
| `FIRE_ORE_CHANCE` | `15` | % за один удар киркой | :639 |
| `FIRE_TALISMAN_NAME` | `'Талисман памяти'` | награда за полное пожертвование: +1 регенерация за ход | :640 |
| `FIRE_TALISMAN_REGEN` | `1` |  | :641 |
| `FIRE_SPOILED_FOOD_NAME` | `'Испорченная еда'` | один предмет для любой испорченной съедобной еды | :642 |
| `FIRE_TREE_DONATION` | `((FIRE_MUSHROOM_NAME, 2), (FIRE_BERRY_NAME, 2), (FIRE_ORE_NAME, 1))` |  | :644 |
| `FIRE_DONATION_ONLY` | `(FIRE_MUSHROOM_NAME, FIRE_BERRY_NAME, FIRE_ORE_NAME)` |  | :650 |
| `FIRE_AMBER_NAME` | `'Пламя Памяти'` | янтарь из Лампы (Ф4б), продам 100 НМ | :651 |
| `FIRE_LANTERN_MEDIT_AP` | `20` | 🪔 медитация раз в сутки | :652 |
| `FIRE_LANTERN_AMBER_DAYS` | `7` | янтарь раз в N суток | :653 |
| `FIRE_PREDKI_NAME` | `'Предания предков'` |  | :656 |
| `FIRE_PREDKI_HEAL` | `60` | +60 HP в бою | :657 |
| `FIRE_PREDKI_REGEN` | `50` | регенерация: 50% от лечения | :658 |
| `FIRE_PREDKI_REGEN_TURNS` | `4` | разлитая на 4 хода (нестандарт!) | :659 |
| `FIRE_PREDKI_DODGE_PCT` | `5` | суточный баф: уворот +5% | :660 |
| `FIRE_PREDKI_DODGE_HOURS` | `24` | длительность бафа (не продлевается) | :661 |
| `CLAN_BUILDING_TYPES` | `{'house': {'name': 'Дом Клана', 'slots': 2, 'max_level': 2, 'days': 2, 'price_nm': 3000, 'required': {'Доска': 60, 'Бревна': 20, 'Железная руда': 15}}, 'manor': {'name': 'Клановое поместье', 'slots…` |  | :663 |
| `CLAN_BUILDING_NO_RESOURCES_MULT` | `2` |  | :678 |
| `CLAN_EXPANSION_TYPES` | `('kitchen', 'workbench', 'shower', 'garden', 'library', 'shop', 'tree')` |  | :680 |
| `CLAN_EXPANSION_INFO` | `{'kitchen': {'name': 'Кухня', 'icon': '🍳', 'desc': 'Готовка по выученным рецептам; уровень задаёт доступные блюда.'}, 'workbench': {'name': 'Крафтовый стол', 'icon': '🛠', 'desc': 'Крафт снаряжения …` |  | :682 |
| `FIRE_TREE_CLAN_MEDIT_AP` | `20` | 🧘 медитация у Древа (в доп. к домашней) | :706 |
| `FIRE_TREE_CLAN_ESSENCE_NAME` | `'Эссенция Памяти'` |  | :707 |
| `FIRE_TREE_CLAN_ESSENCE_DAYS` | `30` | раз в 30 дней (от установки/сбора) | :708 |
| `FIRE_TREE_CLAN_ESSENCE_SELL` | `500` | продажа кристалла на скупке | :709 |
| `CLAN_EXPANSION_UPGRADE` | `{2: {'nm': 1500, 'required': {'Доска': 20, 'Железная руда': 10}}, 3: {'nm': 4000, 'required': {'Доска': 50, 'Железная руда': 30}}, 4: {'nm': 9000, 'required': {'Доска': 100, 'Железная руда': 60}}}` |  | :711 |
| `CLAN_SHOWER_AP_BY_LEVEL` | `{1: 25, 2: 50, 3: 75, 4: 100}` |  | :719 |
| `CLAN_SHOWER_SOBER_MINUTES` | `{1: 60, 2: 120, 3: 180, 4: 240}` |  | :720 |
| `CLAN_GARDEN_PLOTS` | `{1: 2, 2: 3, 3: 4, 4: 6}` |  | :722 |
| `CLAN_SHOP_DAILY_LIMIT` | `3` |  | :723 |
| `CLAN_SHOP_DISCOUNT` | `10` |  | :724 |
| `BOT_TOKEN` | `os.getenv('BOT_TOKEN')` |  | :726 |
| `ADMIN_IDS` | `[int(x) for x in os.getenv('ADMIN_IDS', '').split(',') if x.strip()]` |  | :727 |
| `_news_raw` | `os.getenv('NEWS_CHAT_ID', '').strip()` |  | :730 |
| `NEWS_CHAT_ID` | `int(_news_raw) if _news_raw.lstrip('-').isdigit() else None` |  | :731 |
| `DB_PATH` | `os.getenv('DATABASE_PATH', 'database/nordmark.db')` |  | :734 |
| `FSM_STORAGE_PATH` | `os.getenv('FSM_STORAGE_PATH', '').strip() or os.path.join(os.path.dirname(os.path.abspath(DB_PATH)), 'fsm')` |  | :743 |
| `REPORT_DAY_START_MINUTE` | `0` |  | :753 |
| `RANKS` | `[('Рекрут', 0), ('Рядовой', 100), ('Ефрейтор', 350), ('Капрал', 500), ('Сержант', 850), ('Старший Сержант', 1500), ('Лейтенант', 2500), ('Старший Лейтенант', 4040), ('Капитан', 6000), ('Майор', 850…` |  | :755 |
| `MAX_SELF_RANK_TROOPS` | `4040` |  | :776 |
| `ACTIVITY_XP_DAILY_CAP` | `50` |  | :781 |
| `ACTIVITY_XP_LIGHT_CUTOFF_RANK` | `'Старший Сержант'` |  | :784 |
| `ACTIVITY_XP_MINE_ORE` | `4` | удачный удар киркой (руда, огненная руда) до Старшего Сержанта | :785 |
| `ACTIVITY_XP_MINE_ORE_SENIOR` | `2` | то же с Старшего Сержанта и выше | :786 |
| `ACTIVITY_XP_LOGGING_WOOD` | `4` | удачная рубка (бревно) до Старшего Сержанта, сильное | :787 |
| `ACTIVITY_XP_LOGGING_WOOD_SENIOR` | `2` | то же с Старшего Сержанта и выше | :788 |
| `ACTIVITY_XP_FOREST_FIND` | `1` | найденный гриб или ягода, лёгкое | :789 |
| `ACTIVITY_XP_FISH_CATCH` | `1` | удачная поклёвка в озере и водохранилище, лёгкое | :790 |
| `ACTIVITY_XP_DUNGEON_ENEMY` | `1` | обычный враг в подземелье, сильное | :791 |
| `ACTIVITY_XP_DUNGEON_BOSS` | `2` | капитан или король в подземелье, сильное | :792 |
| `ACTIVITY_XP_BEASTS` | `{'boar': (1, False), 'bear': (2, False), 'mollusk': (1, True), 'bat': (1, True), 'snake': (1, True), 'owl': (1, True)}` |  | :796 |
| `AUTO_RANK_NAMES` | `('Рекрут', 'Рядовой', 'Ефрейтор', 'Капрал', 'Сержант', 'Старший Сержант', 'Лейтенант', 'Старший Лейтенант')` |  | :806 |
| `AWARD_MAX_SHOP_DISCOUNT` | `40` |  | :813 |
| `AWARD_MIN_REPORT_TAX` | `5` |  | :814 |
| `REPORT_TAX_MIN_PERCENT` | `5` |  | :816 |
| `PASSPORT_CATEGORY` | `'documents'` |  | :822 |
| `RANK_STATUS_TAGS` | `{'Ефрейтор': 'pilot2', 'Старший Сержант': 'pilot1', 'Старший Лейтенант': 'veteran', 'Майор': 'master_pilot', 'Полковник': 'ace'}` |  | :824 |
| `LEGIONER_ACCESS_CAP_ORDER` | `5` |  | :837 |
| `RANK_DAMAGE_TIERS` | `{'ace': (4, 8), 'master_pilot': (3, 5), 'veteran': (2, 4), 'pilot1': (1, 3), 'pilot2': (1, 2), 'recruit': (1, 1), 'tourist': (0, 1)}` |  | :843 |
| `RANK_CRIT_CHANCE` | `{'ace': 7.5, 'master_pilot': 6.0, 'veteran': 4.5, 'pilot1': 3.0, 'pilot2': 1.5, 'recruit': 0.0, 'tourist': 0.0}` |  | :861 |
| `PILOT_CRIT_MULT` | `1.4` |  | :875 |
| `PILOT_NO_WEAPON_DMG` | `(1, 1)` |  | :878 |
| `DUEL_ZONE_LABELS` | `{'head': 'Голова', 'body': 'Тело', 'hands': 'Руки', 'legs': 'Ноги'}` |  | :885 |
| `DUEL_ZONE_EMOJI` | `{'head': '🧠', 'body': '🫀', 'hands': '✊', 'legs': '🦵'}` |  | :891 |
| `DUEL_AP_COST` | `15` | списывается с обоих при старте боя | :897 |
| `DUEL_RATING_WIN` | `2` | рейтинг за победу | :898 |
| `DUEL_RATING_LOSS` | `-3` | рейтинг за поражение | :899 |
| `DUEL_RATING_DRAW` | `0` | рейтинг за ничью | :900 |
| `DUEL_RATING_FORFEIT` | `-1` | рейтинг тому, кто покинул бой («Покинуть дуэль») | :901 |
| `DUEL_RATING_FORFEIT_WIN` | `1` | рейтинг сопернику, если противник покинул бой (меньше чистой победы) | :902 |
| `DUEL_MIN_DAMAGE` | `1` | минимум урона за попавший (не уклонённый) удар | :903 |
| `DUEL_GUARD_REDUCTION` | `0.5` | доля урона, остающаяся при угаданной зоне защиты | :904 |
| `DUEL_HEAL_BETWEEN` | `0` | восстановление HP между раундами (пока нет) | :905 |
| `DUEL_CHALLENGE_TIMEOUT_SEC` | `120` | сколько живёт неотвеченный вызов | :906 |
| `DUEL_STALE_SEC` | `1800` | зависшая дуэль авто-завершается как void | :907 |
| `DUEL_GLOVES_NAME` | `'Дуэльные перчатки'` |  | :908 |
| `DUEL_GLOVES_DAMAGE` | `7` |  | :909 |
| `DUEL_GLOVES_PRICE` | `200` |  | :910 |
| `DUEL_GLOVES_SELL` | `100` |  | :911 |
| `DUEL_CLUB_CARD_NAME` | `'Клубная карта «Дом Дуэлей»'` |  | :912 |
| `DUEL_CLUB_CARD_PRICE` | `150` |  | :913 |
| `DUEL_CLUB_CARD_SELL` | `75` |  | :914 |
| `DUEL_CLUB_CARD_DAYS` | `30` |  | :915 |
| `DUEL_ACCESS_TAG` | `'pilot2'` |  | :918 |
| `RARITY_LEVELS` | `{1: 'Обычный', 2: 'Качественный', 3: 'Редкий', 4: 'Шедевр', 5: 'Легендарный'}` |  | :920 |
| `SALE_CONFIRM_MIN_RARITY` | `3` |  | :929 |
| `RARITY_EMOJI` | `{1: '⬜', 2: '🟩', 3: '🟦', 4: '🟪', 5: '🟧'}` |  | :931 |
| `ITEM_CATEGORIES` | `{'documents': 'Документы', 'weapon': 'Оружие', 'consumable': 'Расходники', 'building': 'Недвижимость', 'housing': 'Жильё', 'furniture': 'Мебель и расширения', 'seeds': 'Семена', 'equipment': 'Одежд…` |  | :939 |
| `MARKET_LICENSE_SLOTS` | `2` | доп. слоты при активной лицензии | :964 |
| `MARKET_LICENSE_DAYS` | `30` | срок действия лицензии (дней) | :965 |
| `MARKET_LICENSE_PRICE` | `500` | цена лицензии в НМ | :966 |
| `DUNGEON_HEAL_HARD_LIMIT` | `10` | после этого — ×1/2 | :983 |
| `DUNGEON_HEAL_SOFT_MULT` | `2 / 3` |  | :984 |
| `DUNGEON_HEAL_HARD_MULT` | `1 / 2` |  | :985 |
| `ESCAPE_HP_BONUS` | `20` |  | :1000 |
| `DUNGEON_SMOKE_ESCAPE` | `95` |  | :1001 |
| `DUNGEON_SMOKE_MAX` | `2` |  | :1002 |
| `DUNGEON_ESCAPE_DRUNK_MULT` | `0.5` |  | :1005 |
| `AP_MAX` | `150` |  | :1007 |
| `AP_DAILY_RECOVERY` | `100` |  | :1008 |
| `AP_BONUS_FROM_CONSUMABLE` | `50` |  | :1009 |
| `AP_DAILY_RESTORE_LIMIT` | `150` |  | :1014 |
| `AP_EXHAUSTED_MINUTES` | `2880` | 2 суток | :1015 |
| `AP_EXHAUSTED_DAILY_RECOVERY` | `75` | суточное восстановление в «истощении» | :1016 |
| `AP_EXHAUSTED_MAX_AP` | `90` | максимум ОД в «истощении» | :1017 |
| `FIRE_LANTERN_EXHAUST_REDUCE_PCT` | `50` |  | :1019 |
| `SEAWEED_DAILY_LIMIT` | `6` |  | :1022 |
| `DIGESTIVE_UPSET_MINUTES` | `1440` | 24 часа | :1023 |
| `ALCOHOL_WEAK_DRUNK_LIMIT` | `3` |  | :1028 |
| `ALCOHOL_WEAK_VERY_DRUNK_LIMIT` | `6` |  | :1029 |
| `ALCOHOL_STRONG_DRUNK_LIMIT` | `1` |  | :1031 |
| `ALCOHOL_STRONG_VERY_DRUNK_LIMIT` | `2` |  | :1032 |
| `DRUNK_MINUTES` | `60` |  | :1033 |
| `VERY_DRUNK_MINUTES` | `360` | 6 часов | :1034 |
| `DRINK_EFFECT_LABELS` | `{'alcohol_weak': '🍺 Слабоалкогольный: 3 шт/сутки — «пьян», 6 — «очень пьян»', 'alcohol_strong': '🥃 Крепкий алкоголь: 1 шт — «пьян», 2 — «очень пьян»', 'indigestion': '🤢 Вызывает «несварение» на сут…` |  | :1037 |
| `SPECIAL_DEPT_CODE_MIN_LEN` | `4` |  | :1048 |
| `SPECIAL_DEPT_CODE_MAX_LEN` | `8` |  | :1049 |
| `SPECIAL_DEPT_ATTEMPTS_LIMIT` | `3` | ошибок кода подряд | :1050 |
| `SPECIAL_DEPT_BLOCK_MINUTES` | `1440` | бан на 24 часа после 3 ошибок | :1051 |
| `FISH_AP_COST` | `3` | стоимость одного заброса удочки | :1054 |
| `FISH_BAIT_SEAWEED_CHANCE` | `8` |  | :1057 |
| `RESERVOIR_AP_COST` | `5` |  | :1062 |
| `FISH_WEIGHTS` | `[{'key': 'small', 'label': 'Мелкая', 'mult': 1.0, 'chance': 40}, {'key': 'medium', 'label': 'Средняя', 'mult': 1.15, 'chance': 40}, {'key': 'large', 'label': 'Большая', 'mult': 1.25, 'chance': 20}]` |  | :1067 |
| `COOKED_DISH_SHELF_DAYS` | `10` |  | :1075 |
| `RAW_FOOD_SHELF_DAYS` | `4` |  | :1076 |
| `COOKED_NON_FOOD` | `('Малая настойка здоровья', 'Улучшенная настойка здоровья', 'Энергетик', 'Бутылочка с ядом', 'Пиво "Мерцание Севера"')` |  | :1077 |
| `FISH_UNIT_MULT` | `1.15` |  | :1080 |
| `FISH_TREASURY_SALE_MULT` | `0.35` |  | :1084 |
| `FISH_TREASURY_DAILY_LIMIT` | `500` |  | :1090 |
| `MEAT_TREASURY_DAILY_LIMIT` | `300` |  | :1093 |
| `SUBPRODUCT_TREASURY_DAILY_LIMIT` | `300` |  | :1094 |
| `DISH_TREASURY_DAILY_LIMIT` | `400` |  | :1095 |
| `FOREST_AP_COST` | `4` | запасной цена поиска, если у зоны нет ap_cost в БД | :1098 |
| `FOREST_WINTER_AP_SURCHARGE` | `1` | зимой (сезон winter) каждая активность в лесу дороже на 1 ОД | :1099 |
| `FOREST_RESULT_DELAY` | `(5, 10)` | результат поиска через 5–10 секунд | :1102 |
| `FOREST_SOLD_DAILY_LIMIT` | `250` |  | :1107 |
| `FOREST_ALLOW_TOURISTS` | `False` |  | :1112 |
| `FOREST_BOAR_PITY_TARGET` | `12` |  | :1115 |
| `FOREST_BOAR_CHANCE` | `4.0` |  | :1119 |
| `CALLSIGN_PRICE` | `500` |  | :1121 |
| `PILOT_BASE_HP` | `100` |  | :1123 |
| `FOREST_BOAR_HP` | `40` |  | :1128 |
| `FOREST_BOAR_DMG` | `(4, 7)` |  | :1129 |
| `FOREST_BOAR_DODGE` | `15` |  | :1130 |
| `FOREST_BOAR_LOSS_AP` | `10` |  | :1132 |
| `FOREST_BOAR_LOOT` | `[('Мясо кабана', 50), ('Шкура кабана', 20), ('Клык кабана', 10), ('', 20)]` |  | :1134 |
| `FOREST_WHITE_WOLF_HP` | `120` |  | :1146 |
| `FOREST_WHITE_WOLF_DMG` | `(7, 12)` |  | :1147 |
| `FOREST_WHITE_WOLF_DODGE` | `20` |  | :1148 |
| `FOREST_WHITE_WOLF_LOSS_AP` | `15` |  | :1150 |
| `FOREST_WHITE_WOLF_CHANCE` | `2.0` |  | :1151 |
| `FOREST_WHITE_WOLF_PITY_TARGET` | `36` |  | :1154 |
| `FOREST_WHITE_WOLF_BLEED_CHANCE` | `30` |  | :1156 |
| `FOREST_WHITE_WOLF_BLEED_DMG` | `3` |  | :1157 |
| `FOREST_WHITE_WOLF_AUTOWIN_HP` | `20` |  | :1159 |
| `FOREST_WHITE_WOLF_SMALL_BLESSING` | `'внимание севера'` |  | :1161 |
| `FOREST_WHITE_WOLF_BIG_BLESSING` | `'благословение севера'` |  | :1162 |
| `FOREST_BOAR_SEED` | `{'key': 'boar', 'spot': 'forest', 'name': 'Дикий кабан', 'hp': FOREST_BOAR_HP, 'dmg_min': FOREST_BOAR_DMG[0], 'dmg_max': FOREST_BOAR_DMG[1], 'dodge': FOREST_BOAR_DODGE, 'loss_ap': FOREST_BOAR_LOSS_…` |  | :1169 |
| `FOREST_WHITE_WOLF_SEED` | `{'key': 'white_wolf', 'spot': 'forest', 'name': 'Белый Волк Севера', 'hp': FOREST_WHITE_WOLF_HP, 'dmg_min': FOREST_WHITE_WOLF_DMG[0], 'dmg_max': FOREST_WHITE_WOLF_DMG[1], 'dodge': FOREST_WHITE_WOLF…` |  | :1194 |
| `FOREST_BERRY_BLUEBERRY` | `'Горсть черники'` |  | :1222 |
| `FOREST_BERRY_RASPBERRY` | `'Горсть малины'` |  | :1223 |
| `FOREST_BERRY_STRAWBERRY` | `'Горсть земляники'` |  | :1224 |
| `FOREST_BEAR_SKIN_NAME` | `'Шкура медведя'` |  | :1225 |
| `FOREST_BEAR_MEAT_NAME` | `'Мясо медведя'` |  | :1226 |
| `FOREST_BEAR_LOOT` | `((FOREST_BEAR_MEAT_NAME, 30), (FOREST_BEAR_SKIN_NAME, 50))` |  | :1228 |
| `FOREST_BERRY_TABLE` | `{'glade': ((FOREST_BERRY_BLUEBERRY, 50),), 'clearing': ((FOREST_BERRY_BLUEBERRY, 40), (FOREST_BERRY_RASPBERRY, 25), (FOREST_BERRY_STRAWBERRY, 20), ('bear', 5), (FIRE_BERRY_NAME, 10))}` |  | :1231 |
| `FOREST_BEAR_SEED` | `{'key': 'bear', 'spot': 'forest', 'name': 'Медведь', 'hp': round(FOREST_BOAR_HP * 1.5), 'dmg_min': round(FOREST_BOAR_DMG[0] * 1.5), 'dmg_max': round(FOREST_BOAR_DMG[1] * 1.5), 'dodge': FOREST_BOAR_…` |  | :1238 |
| `CLAN_CAPE_NAME` | `'Клановая накидка'` |  | :1260 |
| `CLAN_CAPE_DODGE` | `2` | +% уклонения, пока накидка надета | :1261 |
| `MOLLUSK_SEED` | `{'key': 'mollusk', 'spot': 'reservoir', 'name': 'Мутировавший моллюск', 'hp': 24, 'dmg_min': 5, 'dmg_max': 9, 'dodge': 20, 'loss_ap': 12, 'chance': 4, 'pity_target': 0, 'reward_nm': 0, 'photo_key':…` |  | :1264 |
| `MOLLUSK_ITEM_SEEDS` | `[('Мясо моллюска', 'Плотное мясо мутировавшего моллюска. В сыром виде есть нельзя — прожарь на кухне.', 120, 60, 2, 'resource', 0), ('Жемчужина', 'Редчайшая жемчужина из раковины мутировавшего молл…` |  | :1287 |
| `MOLLUSK_ENEMY_DROPS` | `('Мясо моллюска', 'Жемчужина')` |  | :1299 |
| `MINE_AP_COST` | `12` | стоимость одной попытки добычи | :1308 |
| `MINE_BASE_CHANCE` | `60` | базовый шанс успеха без бонуса кирки (PLAN:432) | :1309 |
| `MINE_PICKAXE_BONUS_BY_RANK` | `(5, 10, 20, 30)` |  | :1311 |
| `MINE_CHANCE_CAP` | `90` | потолок шанса успеха | :1312 |
| `MINE_RESULT_DELAY` | `(7, 15)` | результат добычи через 7–15 секунд | :1313 |
| `MINE_REQUIRED_STATUS` | `'pilot2'` | вход в копь — с «Пилота 2 класса» | :1314 |
| `MINE_GEM_CAP` | `1` | из самоцветов за бой выпадает не больше одного | :1315 |
| `MINE_PICKAXE_NAME` | `'Кирка'` |  | :1316 |
| `MINE_PICKAXE2_NAME` | `'Кирка второго ранга'` |  | :1318 |
| `MINE_PICKAXE2_ACH_LEVEL` | `2` |  | :1319 |
| `MINE_ORE_NAME` | `'Железная руда'` |  | :1320 |
| `MINE_LEVEL2_ORE_TARGET` | `1000` |  | :1322 |
| `MINE_COAL_NAME` | `'Уголь'` |  | :1325 |
| `MINE_SALT_ORE_NAME` | `'Солевая руда'` |  | :1326 |
| `SALT_ITEM_NAME` | `'Соль'` |  | :1328 |
| `SALT_PACKS_PER_ORE` | `3` |  | :1329 |
| `STATE_CONTRACT_XP_REWARD` | `10` |  | :1331 |
| `MINE_DOLOMITE_NAME` | `'Доломит'` |  | :1332 |
| `MINE_PYRITE_NAME` | `'Пирит'` |  | :1333 |
| `MINE_ORE_WEIGHTS_BY_RANK` | `{1: {MINE_COAL_NAME: 26, MINE_ORE_NAME: 17, MINE_SALT_ORE_NAME: 12, MINE_DOLOMITE_NAME: 7, MINE_PYRITE_NAME: 3}, 2: {MINE_COAL_NAME: 20, MINE_ORE_NAME: 16, MINE_SALT_ORE_NAME: 18, MINE_DOLOMITE_NAM…` |  | :1334 |
| `MINE_MARKET_ORES` | `(MINE_ORE_NAME, MINE_COAL_NAME, MINE_SALT_ORE_NAME, MINE_DOLOMITE_NAME, MINE_PYRITE_NAME)` |  | :1342 |
| `MARKET_PACK_SIZES` | `{MINE_ORE_NAME: 5, MINE_COAL_NAME: 5, MINE_SALT_ORE_NAME: 5, MINE_DOLOMITE_NAME: 5, MINE_PYRITE_NAME: 5}` |  | :1344 |
| `MINE_BAT_KEY` | `'bat'` |  | :1348 |
| `MINE_BAT_SPOT` | `'iron'` |  | :1349 |
| `MINE_BAT_CHANCE` | `7.0` |  | :1350 |
| `MINE_BAT_PITY_TARGET` | `12` |  | :1351 |
| `MINE_BAT_SEED` | `{'key': MINE_BAT_KEY, 'spot': MINE_BAT_SPOT, 'name': 'Летучая мышь', 'hp': 22, 'dmg_min': 3, 'dmg_max': 7, 'dodge': 35, 'loss_ap': 15, 'chance': MINE_BAT_CHANCE, 'pity_target': MINE_BAT_PITY_TARGET…` |  | :1356 |
| `MINE_WORM_KEY` | `'worm'` |  | :1382 |
| `MINE_WORM_SPOT` | `'deep'` |  | :1383 |
| `MINE_WORM_CHANCE` | `8.0` |  | :1384 |
| `MINE_WORM_SEED` | `{'key': MINE_WORM_KEY, 'spot': MINE_WORM_SPOT, 'name': 'Червь', 'hp': 44, 'dmg_min': 6, 'dmg_max': 14, 'dodge': 0, 'armor': 2, 'loss_ap': 20, 'chance': MINE_WORM_CHANCE, 'pity_target': 0, 'reward_n…` |  | :1385 |
| `MINE_L3_ORE_TARGET` | `6000` | руды второго уровня, которые откроют третий уровень (стартовое значение) | :1412 |
| `MINE_ITEM_SEEDS` | `[(MINE_PICKAXE2_NAME, 'Кирка второго ранга: закалённое полотно и удобная рукоять. Порода поддаётся заметно легче, а на втором уровне попытка стоит на 1 ОД меньше.', 450, 225, 2, 'mining', 0), (MINE…` |  | :1417 |
| `MINE_SHOP_ITEMS` | `(MINE_PICKAXE_NAME, MINE_PICKAXE2_NAME)` |  | :1454 |
| `MINE_L2_ORE_WEIGHTS` | `{'Жильный кварц': 32, 'Бокситы': 24, 'Марганцевая руда': 12, 'Хромит': 8, 'Медно-никелевая руда': 3, 'Самородный кобальт': 1}` |  | :1460 |
| `MINE_L2_ITEM_SEEDS` | `[('Жильный кварц', 'Жильный кварц из глубоких штолен: чистый, нужен для электроники. Плавится с углем.', 50, 25, 2, 'resource', 0), ('Бокситы', 'Бокситовая руда: дешёвая и частая. Сама по себе почт…` |  | :1470 |
| `MINE_L2_ORE_NAMES` | `tuple((seed[0] for seed in MINE_L2_ITEM_SEEDS))` |  | :1485 |
| `MINE_ALL_ORE_NAMES` | `(MINE_ORE_NAME, MINE_COAL_NAME, MINE_SALT_ORE_NAME, MINE_DOLOMITE_NAME, MINE_PYRITE_NAME) + MINE_L2_ORE_NAMES` |  | :1486 |
| `MINE_ENEMY_DROPS` | `('Изумруд', 'Рубин', 'Сапфир')` |  | :1490 |
| `ON_HIT_EFFECTS` | `{'bleed': {'emoji': '🩸', 'title': 'Кровотечение', 'until_battle_end': True, 'params': (('chance', 'Шанс наложить, %', 'percent'), ('dmg', 'Урон, HP за ход', 'int')), 'hint': 'Раны сочатся кровью ка…` |  | :1499 |
| `ON_HIT_KIND_ORDER` | `('bleed', 'poison', 'frostbite', 'state', 'lifesteal', 'armor_pierce')` |  | :1563 |
| `ON_HIT_STATE_ROUNDS` | `{'оглушён': 3, 'ослеплён': 4}` |  | :1565 |
| `CLAN_ROLES` | `{'leader': '👑 Глава клана', 'seneschal': '🛡 Сенешаль клана', 'banner': '🚩 Знаменосец клана', 'elder': '⭐ Старшина', 'member': '▪️ Пилот клана'}` |  | :1571 |
| `CLAN_ROLE_ORDER` | `('leader', 'seneschal', 'banner', 'elder', 'member')` |  | :1578 |
| `LOGGING_AP_COST` | `12` | стоимость одной попытки рубки | :1584 |
| `LOGGING_BASE_CHANCE` | `35` | базовый шанс успеха без бонуса топора | :1585 |
| `LOGGING_AXE_BONUS_PER_RANK` | `15` | надбавка к шансу за ступень топора | :1586 |
| `LOGGING_CHANCE_CAP` | `90` | потолок шанса успеха | :1587 |
| `GATHER_BAG_SIZE` | `100` |  | :1590 |
| `LOGGING_AXE_SLIP_CHANCE` | `2` | шанс, что топор отскочит пилоту в плечо, % (целое — карточка мешка) | :1591 |
| `ARM_HURT_ATTEMPTS` | `3` |  | :1593 |
| `ARM_HURT_AP` | `3` |  | :1594 |
| `ICE_COAT_RESOURCE_AP` | `1` |  | :1597 |
| `LOGGING_RESULT_DELAY` | `(7, 15)` | результат рубки через 7–15 секунд | :1598 |
| `LOGGING_AXE_NAME` | `'Топор'` |  | :1599 |
| `LOGGING_WOOD_NAME` | `'Бревна'` |  | :1600 |
| `LOGGING_PLANK_NAME` | `'Доска'` |  | :1606 |
| `LOGGING_FIREWOOD_NAME` | `'Пак дров'` |  | :1607 |
| `LOGGING_PLANK_YIELD` | `3` | досок из одного бревна | :1608 |
| `LOGGING_PLANK_FEE` | `15` | НМ за распил одного бревна (в казну) | :1609 |
| `LOGGING_FIREWOOD_YIELD` | `3` | паков дров из одного бревна | :1610 |
| `LOGGING_FIREWOOD_AP_COST` | `4` | ОД за рубку дров из одного бревна | :1611 |
| `ARTEL_QUEST_REP_MIN` | `50` | очков репутации артели, с которых открыто задание | :1615 |
| `ARTEL_QUEST_COST` | `(('Грибные кубики', 20), ('Бутылка чистой воды', 3), ('Соль', 1))` |  | :1616 |
| `ARTEL_SOUP_NAME` | `'Грибная похлёбка'` | блюдо; свиток его рецепта выдаётся за сдачу задания | :1617 |
| `AXE_QUEST_REP_MIN` | `300` |  | :1620 |
| `AXE_QUEST_COST` | `(('Жильный кварц', 2), ('Уголь', 2), ('Железная руда', 2), ('Пак дров', 1))` |  | :1621 |
| `AXE_MASTER_NAME` | `'Топор Мастера Лесоруба'` |  | :1622 |
| `AXE_MASTER_AP_BONUS` | `1` |  | :1623 |
| `ARTEL_SOUP_ATTEMPTS` | `10` | попыток рубки деревьев с бафом после еды | :1624 |
| `ARTEL_SOUP_AP_BONUS` | `2` | −ОД за попытку рубки деревьев во время баффа | :1625 |
| `LOGGING_SNAKE_KEY` | `'snake'` |  | :1629 |
| `LOGGING_OWL_KEY` | `'owl'` |  | :1630 |
| `LOGGING_SPOT` | `'logging'` |  | :1631 |
| `LOGGING_SNAKE_CHANCE` | `8.0` |  | :1632 |
| `LOGGING_SNAKE_PITY_TARGET` | `10` |  | :1633 |
| `LOGGING_OWL_CHANCE` | `3.0` |  | :1634 |
| `LOGGING_OWL_PITY_TARGET` | `24` |  | :1635 |
| `LOGGING_SNAKE_POISON_CHANCE` | `30` |  | :1637 |
| `LOGGING_SNAKE_POISON_DMG` | `2` |  | :1638 |
| `LOGGING_OWL_FLEE_HP` | `20` |  | :1642 |
| `LOGGING_OWL_BLIND_CHANCE` | `30` |  | :1643 |
| `LOGGING_OWL_BLIND_ROUNDS` | `4` |  | :1644 |
| `LOGGING_SNAKE_SEED` | `{'key': LOGGING_SNAKE_KEY, 'spot': LOGGING_SPOT, 'name': 'Лесная змея', 'hp': 30, 'dmg_min': 4, 'dmg_max': 8, 'dodge': 25, 'loss_ap': 10, 'chance': LOGGING_SNAKE_CHANCE, 'pity_target': LOGGING_SNAK…` |  | :1648 |
| `LOGGING_OWL_SEED` | `{'key': LOGGING_OWL_KEY, 'spot': LOGGING_SPOT, 'name': 'Неясыть', 'hp': 90, 'dmg_min': 7, 'dmg_max': 12, 'dodge': 30, 'loss_ap': 15, 'chance': LOGGING_OWL_CHANCE, 'pity_target': LOGGING_OWL_PITY_TA…` |  | :1678 |
| `LOGGING_ITEM_SEEDS` | `[(LOGGING_AXE_NAME, 'Крепкий лесорубский топор: без него к срубам не подпустят. Повышает шанс успешной рубки деревьев.', 300, 150, 1, 'mining', 0), (LOGGING_WOOD_NAME, 'Свежие срубленные брёвна из …` |  | :1710 |
| `LOGGING_SHOP_ITEMS` | `(LOGGING_AXE_NAME,)` |  | :1744 |
| `LOGGING_ENEMY_DROPS` | `('Змеиная кожа', 'Змеиный яд', 'Совиное перо')` |  | :1747 |
| `LOGGING_MARKET_RESOURCES` | `(LOGGING_PLANK_NAME, LOGGING_FIREWOOD_NAME)` |  | :1750 |
| `REPORT_DAILY_LIMIT` | `3` |  | :1752 |
| `REPORT_AUTO_APPROVE_TROOPS` | `100` |  | :1753 |
| `NEWS_PUBLISH_BONUS` | `10` |  | :1757 |
| `NEWS_PUBLISH_CAP` | `28` |  | :1758 |
| `ROLE_SALARY_PAY_DAY` | `28` |  | :1761 |
| `REPORT_DAILY_PAY_CAP` | `4000` |  | :1766 |
| `REPORT_MAX_TROOPS` | `1000000` |  | :1767 |
| `REPORT_MAX_REGION` | `38` | 0 = Столица, 1..38 регионы | :1768 |
| `REJECTED_REPORTS_FRESH_DAYS` | `7` |  | :1772 |
| `REJECTED_REPORTS_PAGE` | `8` |  | :1773 |
| `WALL_TEXT_MAX_LEN` | `40` | лимит символов на одно изречение | :1776 |
| `WALL_FREE_PER_DAY` | `2` | бесплатных сообщений в сутки | :1777 |
| `WALL_PAID_STEPS` | `[(3, 30), (3, 90), (3, 200)]` | далее платные ступени: (кол-во, цена НМ) | :1778 |
| `WALL_REVIEW_TOTAL` | `11` | максимум сообщений в сутки (2 + 3+3+3) | :1783 |
| `WALL_PAGE_SIZE` | `5` | постов на страницу стены | :1784 |
| `WALL_ARCHIVE_PAGE_SIZE` | `8` | записей архива стены на страницу списка | :1785 |
| `REPORT_ARCHIVE_PAGE` | `8` | отчётов на страницу архива МВД и в «Моих отчётах» | :1788 |
| `POLL_MAX_DAYS` | `10` | максимум дней, сколько живёт опрос. Не закрыл | :1791 |
| `POLL_VISIBLE` | `4` | сколько новейших опросов висит в меню голосования. | :1794 |
| `POLL_ARCHIVE_DAYS_PER_PAGE` | `5` | дней (дат) архива опросов на страницу списка | :1797 |
| `POLL_ARCHIVE_PER_DAY` | `6` | опросов под одним заголовком-днём | :1798 |
| `REP_SPEECH_MAX_LEN` | `100` | лимит символов одного обращения | :1801 |
| `REP_SPEECH_PER_DAY` | `2` | обращений в сутки от представителя | :1802 |
| `AUTO_PROMOTE_MAX_TROOPS` | `4040` |  | :1807 |

## Снежки (зима)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `SNOW_SEASON_START_MSK` | `'2026-12-01 10:00'` | начало сезона по МСК (оповещение и кнопка в городе) | :84 |

## Журналы

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `ACTIVITY_LOG_RETENTION_DAYS` | `60` | activity_log: записи старше N суток удаляются раз в сутки (main.py) | :93 |

## Баф «Активный пилот»

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `WINTER_ROD_NAME` | `'Удочка для зимней рыбалки'` | зимой озеро во льду: заброс только через лунку этой удочкой | :108 |

## Древо Пламенного Круговорота (клановое расширение 'tree')

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `FIRE_TREE_CLAN_REQ_LAMPS` | `5` | сколько чланов с Лампой нужно для получения Древа | :705 |

## Суточный цикл Нордхайма

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `REPORT_DAY_START_HOUR` | `10` |  | :752 |

## КГБ и паспорта

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `PASSPORT_ITEM_NAME` | `'Паспорт Нордхайма'` |  | :821 |

## Дом Дуэлей (PvP-арена)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `DUEL_ZONES` | `('head', 'body', 'hands', 'legs')` |  | :884 |

## Рынок: слоты продажи

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `MARKET_BASE_SLOTS` | `1` | слоты без лицензии | :963 |

## Налог на недвижимость (НМ/мес)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `HOUSING_TAX` | `{'municipal': 0, 'studio': 20, 'apartment': 35, 'improved': 60, 'mansion': 100}` |  | :969 |

## Банк: лимит счёта туриста (НМ)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `TOURIST_BALANCE_LIMIT` | `200` |  | :979 |

## Данж: лимит хила (количество применений за забег)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `DUNGEON_HEAL_SOFT_LIMIT` | `6` | после этого — ×2/3 | :982 |

## Сброс протухших забегов подземелья

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `DUNGEON_RUN_STALE_SEC` | `3600` |  | :991 |

## Данж: побег и дымовая шашка

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `ESCAPE_BASE_CHANCE` | `25` |  | :999 |

## Второй уровень копи (решения владельца, 2026-12-02)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `MINE_L2_AP_COST` | `14` | база попытки второго уровня; скидки: кирка 2, баф, достижение «Шахты» | :1457 |

