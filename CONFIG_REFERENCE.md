# Справочник констант `config.py`

> **Сгенерировано** `tools/export_config.py`. Перегенерация:
> `.venv\Scripts\python.exe tools/export_config.py`.
>
> Все модульные константы `config.py`, сгруппированные по секциям
> (комментариям-разделителям `# ── … ──`). Длинные значения усечены `…`;
> точное значение — в `config.py` по строке из первой колонки.

Всего констант: **560**; разделов: **16**.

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
| `KNIGHTS_SHOP_LEVELS` | `{KNIGHTS_BALSAM_NAME: 'neutral', KNIGHTS_KEY_NAME: 'neutral', KNIGHTS_PROGRAMMATOR_NAME: 'friendship', OMS_FLASK_NAME: 'worship'}` |  | :313 |
| `CUBE_POOL_COUNTS` | `{'basic': 29, 'special': 8, 'strong': 19, 'trap': 16, 'empty': 14, 'sub_boss': 1, 'boss': 1}` |  | :321 |
| `CUBE_RUN_ROOMS` | `30` |  | :330 |
| `CUBE_OPTIONS` | `4` | кнопок выбора следующей комнаты | :331 |
| `CUBE_SUB_BOSS_ROOM` | `17` | саб-босс Крампус: всегда в этой комнате (все кнопки перед ней — его код) | :332 |
| `CUBE_BOSS_ROOM` | `25` | главный босс: всегда в этой комнате | :333 |
| `CUBE_REPEAT_CHANCE` | `2` | % за выбор: саб-босс (после 17) или главный босс (после 25) выпадает снова | :334 |
| `CUBE_POWER_STEP_PCT` | `10` | сила куба: +% к HP и урону врагов за каждый пройденный заход | :335 |
| `CUBE_WATER_HEAL` | `40` | озеро: кристально чистая вода — HP, один раз за заход | :336 |
| `CUBE_WATER_AP` | `10` | ...и ОД за ту же воду | :337 |
| `CUBE_CODE_LENGTH` | `6` | символов в коде: первый — буква, остальные — цифры | :338 |
| `CUBE_CODE_LETTERS` | `'АБВГДЕЖЗИКЛМНОПРСТУФХЦЧШЭЮЯ'` |  | :339 |
| `CUBE_CODE_REVEAL` | `((300, 1), (1000, 2), (3000, 3), (5000, 4))` |  | :341 |
| `CUBE_PROGRAMMATOR_PRICE` | `300` | НМ | :342 |
| `CUBE_PROGRAMMATOR_CHARGE_ROOMS` | `4` | заряд: после стольких обычных комнат | :343 |
| `CUBE_GLADE_HP_COST` | `25` | «умиротворение»: −максимум здоровья на забег | :344 |
| `CUBE_GLADE_ARMOR` | `3` | ...и +броня на забег | :345 |
| `CUBE_TRAP_DMG` | `5` | ловушка: плоский урон здоровью (предложение) | :346 |
| `CUBE_SPECIAL_KINDS` | `('glade', 'forge', 'tree', 'cave', 'master', 'bars', 'lake', 'secret')` |  | :348 |
| `CUBE_FORGE_DMG` | `2` | кузня: +урон оружия (предложение, владелец уточнит число) | :349 |
| `CUBE_FORGE_ROOMS` | `3` | кузня: на три ближайшие комнаты | :350 |
| `CUBE_TREE_REGEN` | `1` | древо: +1 здоровья за ход в бою (как огненный круговорот) | :351 |
| `CUBE_BUFF_ROOMS_BY_REP` | `((0, 3), (1000, 4), (3000, 5), (5000, 7))` |  | :354 |
| `CUBE_BUFF_STRENGTH_BY_REP` | `((0, 0), (1000, 1), (3000, 2), (5000, 3))` |  | :355 |
| `CUBE_CAVE_DODGE_DOWN` | `5` | пещера: −5% уворота врагов (вариант из PLAN, владелец выбрал) | :356 |
| `CUBE_CAVE_ROOMS` | `3` |  | :357 |
| `CUBE_MASTER_TITLE` | `'Кузнец-Отшельник'` | мастер железного льда (имя утверждено 2026-12-29) | :358 |
| `CUBE_MASTER_NAME` | `'Хальвар Исенгар'` |  | :359 |
| `CUBE_SHARPEN_DMG` | `1` | заточка: +урон оружия | :360 |
| `CUBE_SHARPEN_BATTLES` | `3` | ...на столько боёв (очки рыцарей ниже «Дружбы») | :361 |
| `CUBE_SHARPEN_BATTLES_IDEAL` | `5` | ...идеальная заточка на столько боёв (от «Дружбы») | :362 |
| `CUBE_SHARPEN_MATERIAL_NAME` | `'Жильный кварц'` | за каждую заточку после первой бесплатной (1 шт.) | :363 |
| `CUBE_SMITH_TIER_REP` | `1000` | от этого порога (очки рыцарей, «Дружба»): обмен открыт, заточка идеальная, кузнец иначе говорит | :364 |
| `CUBE_BARS_ROOMS` | `8` | снежный барс: идёт с пилотом 8 комнат после победы | :365 |
| `CUBE_BARS_HEAL` | `10` | лечит 10 HP... | :366 |
| `CUBE_BARS_HEAL_EVERY` | `3` | ...каждые 3 комнаты (предложение из PLAN) | :367 |
| `CUBE_LAKE_CHANCE` | `50` | озеро: шанс поймать рыбу за один заброс (предложение, владелец уточнит) | :368 |
| `CUBE_SECRET_CODE_LENGTH` | `10` |  | :369 |
| `CUBE_SECRET_CODE` | `None` | код кодовой двери пока не задан (владелец пришлёт) | :370 |
| `CUBE_CRANBERRY_NAME` | `'Снежная костяника'` |  | :372 |
| `CUBE_CRANBERRY_POWDER_NAME` | `'Мерцающий костяной порошок'` |  | :373 |
| `CUBE_OTHERWORLD_ESSENCE_NAME` | `'Потусторонняя эссенция'` |  | :374 |
| `CUBE_ESSENCE_CHANCE` | `1` | % за сбор костяники на полянке (супер-редкий шанс, предложение) | :375 |
| `CUBE_GLADE_BERRIES_MIN` | `1` | «собрать костянику»: горстей от 1 до 3 | :376 |
| `CUBE_GLADE_BERRIES_MAX` | `3` |  | :377 |
| `CUBE_GLADE_BERRIES_AP` | `10` | сбор костяники на полянке: ОД | :378 |
| `CUBE_CAVE_MINE_ATTEMPTS` | `4` | пещера: попыток добычи (железный лёд или кристалл мороза) | :379 |
| `CUBE_CRYSTAL_NAME` | `'Мерцающий кристалл мороза'` |  | :380 |
| `CUBE_CRYSTAL_CHANCE` | `25` | % удачной попытки в пещере, которая даёт кристалл | :381 |
| `CUBE_BARS_DMG` | `5` | барс-союзник: урон врагу за один удар | :382 |
| `CUBE_BARS_ATTACK_EVERY` | `(3, 4)` | ...раз в 3 или 4 хода боя (выбирается случайно) | :383 |
| `CUBE_BARS_BLEED_CHANCE` | `30` | % удара барса: кровотечение на врага | :384 |
| `CUBE_BARS_BLEED_TURNS` | `3` | кровотечение длится столько ходов | :385 |
| `CUBE_BLEED_DMG` | `2` | урон кровотечения за ход | :386 |
| `CUBE_MINE_ATTEMPTS` | `2` | пустая комната — ледяной коридор: попыток отколоть кусок льда | :387 |
| `CUBE_MINE_AP` | `15` | ОД за попытку | :388 |
| `CUBE_MINE_CHANCE` | `30` | % удачной добычи за попытку (кусок железного льда) | :389 |
| `CUBE_ATTEMPTS_PER_DAY` | `5` |  | :390 |
| `CUBE_FREE_KEY_PER_DAY` | `1` | бесплатный заход в день... | :391 |
| `CUBE_FREE_KEY_MIN_REP` | `1000` | ...только при очках рыцарей от 1000 («Дружба», видны две цифры комнаты) | :392 |
| `NEWYEAR_GIFT_ITEMS` | `(('Мандарин', 2), ('Шампанское Сияние Севера', 1), (KNIGHTS_KEY_NAME, 1), ('Звездочка для елки', 1))` |  | :395 |
| `LOTTERY_TICKET_PRICE` | `35` |  | :404 |
| `LOTTERY_FIRST_NUMBER` | `10001` |  | :405 |
| `LOTTERY_MAX_PER_BUY` | `5` |  | :406 |
| `NEWYEAR_OUTFIT_ITEMS` | `({'name': 'Шлем Ледяного Прецептора', 'slot': 'head', 'armor': 3}, {'name': 'Куртка Ледяного Прецептора', 'slot': 'body', 'armor': 4}, {'name': 'Перчатки Ледяного Прецептора', 'slot': 'hands', 'arm…` |  | :411 |
| `NEWYEAR_SUPER_SET_ITEMS` | `({'name': 'Шлем Первозданного Покрова', 'slot': 'head', 'armor': 4}, {'name': 'Куртка Первозданного Покрова', 'slot': 'body', 'armor': 5}, {'name': 'Перчатки Первозданного Покрова', 'slot': 'hands'…` |  | :437 |
| `NEWYEAR_ICE_NAME` | `'Железный лёд'` |  | :447 |
| `NEWYEAR_BOSS_DROP_NAME` | `'НГ дроп босса куба'` |  | :448 |
| `NEWYEAR_FORGE_NEEDS` | `((NEWYEAR_ICE_NAME, 6), (NEWYEAR_BOSS_DROP_NAME, 6))` |  | :449 |
| `NEWYEAR_FORGE_PAPER_NAME` | `'Разрешение на доступ в кузницу ордена'` |  | :452 |
| `NEWYEAR_IMPROVED_STAFF_NAME` | `'Улучшенный витой посох Морозного Сенешаля'` |  | :453 |
| `NEWYEAR_SUPER_GLAIVE_NAME` | `'Глефа Первозданного Покрова'` |  | :454 |
| `ELECTRIC_TICKS` | `2` |  | :458 |
| `ELECTRIC_BONUS_DMG` | `2` |  | :459 |
| `ELECTRIC_DODGE_DOWN` | `5` |  | :460 |
| `BOSS_PHASE2_HP_PCT` | `33` |  | :463 |
| `BOSS_PHASE2_DMG_MULT` | `1.5` |  | :464 |
| `NEWYEAR_FIREWORK_NAME` | `'Новогодний фейерверк'` |  | :466 |
| `NEWYEAR_FIREWORK_DMG` | `5` |  | :467 |
| `NEWYEAR_PRECEPTOR_SET` | `('Шлем Ледяного Прецептора', 'Куртка Ледяного Прецептора', 'Перчатки Ледяного Прецептора', 'Ботинки Ледяного Прецептора', 'Штаны Ледяного Прецептора', 'Сабля Ледяного Прецептора')` |  | :468 |
| `NEWYEAR_SENESCHAL_SET` | `('Шлем Морозного Сенешаля', 'Куртка Морозного Сенешаля', 'Перчатки Морозного Сенешаля', 'Ботинки Морозного Сенешаля', 'Штаны Морозного Сенешаля', 'Витой посох Морозного Сенешаля')` |  | :471 |
| `NEWYEAR_FISH_NAMES` | `('Стеклянный Малёк', 'Слепая Ледяная Рыба', 'Зеркальный Голец Инъёрда')` |  | :476 |
| `NEWYEAR_FISH_RENAMES` | `{'НГ рыба 1': 'Стеклянный Малёк', 'НГ рыба 2': 'Слепая Ледяная Рыба', 'НГ рыба 3': 'Зеркальный Голец Инъёрда'}` |  | :478 |
| `NEWYEAR_FISH_TIER_WEIGHTS` | `(60, 30, 10)` | веса обычной/необычной/редкой при обычном улове (предложение) | :480 |
| `NEWYEAR_FISH_SUPER` | `'Искроглазый Осетрёнок'` | суперредкая, нельзя съесть; обмен у Мастера — позже | :481 |
| `CUBE_LAKE_SUPER_CHANCE` | `1` | % за заброс (предложение владельца: 1–2%) | :482 |
| `NEWYEAR_ORNAMENT_NAMES` | `('Елочная игрушка 1', 'Елочная игрушка 2', 'Елочная игрушка 3', 'Елочная игрушка 4', 'Елочная игрушка 5')` |  | :483 |
| `FIRE_LAB_FORK_KEY` | `'city/fire_maze'` | развилка (вход/смерть/уход/финиш) | :487 |
| `FIRE_LAB_WELL_KEY` | `'city/fire_well'` | Колодец | :488 |
| `FIRE_LAB_TREE_KEY` | `'city/fire_tree'` | Древо Огня | :489 |
| `FIRE_LAB_SCARECROW_BLIND_P` | `0.15` | Пугало: «сено в лицо» — ослепление | :494 |
| `FIRE_LAB_APPLE_STUN_P` | `0.1` | Дитя Яблони: «яблочко» — оглушение | :495 |
| `FIRE_LAB_CROW_BLIND_P` | `0.15` | Ворон: ослепление (как сова) | :496 |
| `FIRE_LAB_HUB_SLOW_P` | `0.25` |  | :497 |
| `FIRE_LAB_HUB_SLOW_ROUNDS` | `3` |  | :498 |
| `FIRE_LAB_HUB_PLAYER_DODGE_PENALTY` | `35` |  | :499 |
| `FIRE_LAB_HUB_ENEMY_DODGE_BONUS` | `10` |  | :500 |
| `FIRE_LAB_BOSS_BURN_P` | `0.25` | Босс «Мистер Тыква»: поджиг игрока | :501 |
| `FIRE_LAB_BOSS_BURN_DMG` | `2` | −HP/ход | :502 |
| `FIRE_LAB_BOSS_BURN_ROUNDS` | `3` |  | :503 |
| `FIRE_LAB_BOSS_MAX` | `2` | максимум встреч с боссом за заход | :504 |
| `FIRE_LAB_ROOMS_MAX` | `25` | после 25 комнат-развилок выход автоматом | :505 |
| `FIRE_LAB_TIER_MAX` | `10` | кап усилений | :508 |
| `FIRE_LAB_TIER_HP_STEP` | `2` | +HP всем врагам за тир (1–4) | :509 |
| `FIRE_LAB_TIER_HP_LAST` | `8` | 5-й тир: разово +8 (итого +16) | :510 |
| `FIRE_LAB_TIER_HP_STEP_MID` | `4` | +HP всем врагам за тир (6–9) | :511 |
| `FIRE_LAB_TIER_HP_10` | `16` | 10-й тир: разово +16 | :512 |
| `FIRE_LAB_TIER_LOOT_STEP` | `0.02` | лут ×(1+2%) за тир (1–4, 6–9) | :513 |
| `FIRE_LAB_RARE_MIN_RARITY` | `3` | редкий лут = предмет с полем редкости >= 3 («Редкий» и выше) | :514 |
| `FIRE_LAB_RARE_TIER_BONUS` | `0.014` | редкий лут: +1.4 п.п. шанса за каждый тир (в долях) | :515 |
| `FIRE_LAB_TIER_LOOT_LAST` | `0.1` | 5-й и 10-й тиры: ×(1+10%) | :516 |
| `FIRE_LAB_WELL_MAX` | `3` | максимум посещений колодца за заход | :519 |
| `FIRE_LAB_TREE_MAX` | `1` | древо — раз за заход | :520 |
| `FIRE_LAB_ROOM_WEIGHTS` | `{(False, True): (('tree', 9), ('well', 6), ('enemy', 60)), (False, False): (('enemy', 65),), (True, True): (('tree', 9), ('well', 6), ('boss', 32), ('enemy', 41)), (True, False): (('boss', 32), ('e…` |  | :524 |
| `FIRE_TREE_DMG_BONUS_PCT` | `15` | +15% урона | :533 |
| `FIRE_TREE_REGEN_HP` | `1` | +1 HP после каждого удара игрока | :534 |
| `FIRE_LAB_PATTERN_WELL` | `('L', 'L', 'S', 'S')` | ЛЛПП → Колодец (до 3) | :538 |
| `FIRE_LAB_PATTERN_TREE` | `('L', 'L', 'S', 'S', 'R', 'R')` | ЛЛППНН → Древо Огня (1) | :539 |
| `FIRE_LAB_WELL_FISH_TRIES` | `6` | попыток рыбалки за один визит в Колодец | :542 |
| `FIRE_LAB_WELL_HEAL` | `50` | колодец: фиксированное лечение за визит, HP | :543 |
| `FIRE_LAB_WELL_AP` | `10` | колодец: восстановление ОД за визит (не выше максимума) | :544 |
| `FIRE_SET_REGEN_HP` | `1` | сет праздничной одежды+оружия: регенерация за ход в Лабиринте | :545 |
| `FIRE_EXCHANGE_ENABLED` | `True` |  | :548 |
| `FIRE_EXCHANGE_OFFERS` | `((FIRE_LAB_HAY_NAME, 3, FIRE_LAB_PIE_NAME, 1), (FIRE_LAB_BRANCH_NAME, 3, FIRE_LAB_CANDY_NAME, 1), (((FIRE_LAB_HAY_NAME, 15), (FIRE_LAB_BRANCH_NAME, 15)), 'Рецепт: Леденец из ягод', 1))` |  | :549 |
| `FIRE_LAB_FISH_DELAY` | `(7, 15)` | колодец: поклёвка через N секунд (как на озере) | :557 |
| `FIRE_LAB_NOBAIT_FIND_P` | `0.12` | колодец без наживки: шанс поднять что-то со дна (%/100) | :558 |
| `FIRE_LAB_NOBAIT_FIND` | `((FIRE_WIRE_NAME, 35), (FIRE_LAB_HAY_NAME, 65))` | что поднимается без наживки (вес) | :559 |
| `FIRE_LAB_FISH_OSETR_NAME` | `'Спектральная Латимерия'` | рыба 1 (rarity 2) | :564 |
| `FIRE_LAB_FISH_SOUL_NAME` | `'Скелетная Арована'` | рыба 2 (rarity 3) | :565 |
| `FIRE_LAB_FISH_CARP_NAME` | `'Пылающая Душа'` | рыба 3 (rarity 4, редкая) | :566 |
| `FIRE_LAB_FISH_TABLE` | `((FIRE_LAB_FISH_OSETR_NAME, 60), (FIRE_LAB_FISH_SOUL_NAME, 25), (FIRE_LAB_FISH_CARP_NAME, 15))` | взвешенный выбор улова | :567 |
| `FIRE_FISHER_ACH_KEY` | `'fire_fisher'` |  | :573 |
| `FIRE_FISHER_THRESHOLD` | `3` |  | :574 |
| `FIRE_FISHER_REWARD_NM` | `150` |  | :575 |
| `FIRE_LAB_PIE_HEAL` | `15` |  | :577 |
| `FIRE_LAB_CANDY_HEAL` | `12` |  | :578 |
| `FIRE_PUMPKIN_NAME` | `'Тыква'` | плод; ингредиент пирога | :582 |
| `FIRE_SUGAR_NAME` | `'Сахар'` | ингредиент пирога | :583 |
| `FIRE_KEYS_DMG` | `2` |  | :584 |
| `FIRE_KEYS_BLEED_P` | `15` |  | :585 |
| `FIRE_KEYS_BLEED_DMG` | `2` |  | :586 |
| `FIRE_CROWN_HEAL_BONUS_PCT` | `25` |  | :587 |
| `FIRE_CLOAK_DODGE` | `5` |  | :588 |
| `FIRE_GLOVES_DODGE` | `3` |  | :589 |
| `FIRE_CANE_NAME` | `'Обжигающая трость'` | оружие: удар 3, поджог 20% | :590 |
| `FIRE_CANE_DMG` | `3` |  | :591 |
| `FIRE_CANE_BURN_P` | `20` |  | :592 |
| `FIRE_CANE_BURN_DMG` | `2` |  | :593 |
| `FIRE_CANE_BURN_ROUNDS` | `3` |  | :594 |
| `FIRE_LANTERN_NAME` | `'Лампа Круговорота'` | награда за «Чтящего Предков» (Ф4б) | :595 |
| `FIRE_MUSHROOM_NAME` | `'Огненный гриб'` | гриб леса; только пожертвование | :598 |
| `FIRE_BERRY_NAME` | `'Горсть Пылающих ягод'` | ягода леса (прогалина); только пожертвование | :599 |
| `FIRE_ORE_NAME` | `'Пламенная руда'` | добыча шахты; только пожертвование | :600 |
| `FIRE_ORE_CHANCE` | `15` | % за один удар киркой | :601 |
| `FIRE_TALISMAN_NAME` | `'Талисман памяти'` | награда за полное пожертвование: +1 регенерация за ход | :602 |
| `FIRE_TALISMAN_REGEN` | `1` |  | :603 |
| `FIRE_SPOILED_FOOD_NAME` | `'Испорченная еда'` | один предмет для любой испорченной съедобной еды | :604 |
| `FIRE_TREE_DONATION` | `((FIRE_MUSHROOM_NAME, 2), (FIRE_BERRY_NAME, 2), (FIRE_ORE_NAME, 1))` |  | :606 |
| `FIRE_DONATION_ONLY` | `(FIRE_MUSHROOM_NAME, FIRE_BERRY_NAME, FIRE_ORE_NAME)` |  | :612 |
| `FIRE_AMBER_NAME` | `'Пламя Памяти'` | янтарь из Лампы (Ф4б), продам 100 НМ | :613 |
| `FIRE_LANTERN_MEDIT_AP` | `20` | 🪔 медитация раз в сутки | :614 |
| `FIRE_LANTERN_AMBER_DAYS` | `7` | янтарь раз в N суток | :615 |
| `FIRE_PREDKI_NAME` | `'Предания предков'` |  | :618 |
| `FIRE_PREDKI_HEAL` | `60` | +60 HP в бою | :619 |
| `FIRE_PREDKI_REGEN` | `50` | регенерация: 50% от лечения | :620 |
| `FIRE_PREDKI_REGEN_TURNS` | `4` | разлитая на 4 хода (нестандарт!) | :621 |
| `FIRE_PREDKI_DODGE_PCT` | `5` | суточный баф: уворот +5% | :622 |
| `FIRE_PREDKI_DODGE_HOURS` | `24` | длительность бафа (не продлевается) | :623 |
| `CLAN_BUILDING_TYPES` | `{'house': {'name': 'Дом Клана', 'slots': 2, 'max_level': 2, 'days': 2, 'price_nm': 3000, 'required': {'Доска': 60, 'Бревна': 20, 'Железная руда': 15}}, 'manor': {'name': 'Клановое поместье', 'slots…` |  | :625 |
| `CLAN_BUILDING_NO_RESOURCES_MULT` | `2` |  | :640 |
| `CLAN_EXPANSION_TYPES` | `('kitchen', 'workbench', 'shower', 'garden', 'library', 'shop', 'tree')` |  | :642 |
| `CLAN_EXPANSION_INFO` | `{'kitchen': {'name': 'Кухня', 'icon': '🍳', 'desc': 'Готовка по выученным рецептам; уровень задаёт доступные блюда.'}, 'workbench': {'name': 'Крафтовый стол', 'icon': '🛠', 'desc': 'Крафт снаряжения …` |  | :644 |
| `FIRE_TREE_CLAN_MEDIT_AP` | `20` | 🧘 медитация у Древа (в доп. к домашней) | :668 |
| `FIRE_TREE_CLAN_ESSENCE_NAME` | `'Эссенция Памяти'` |  | :669 |
| `FIRE_TREE_CLAN_ESSENCE_DAYS` | `30` | раз в 30 дней (от установки/сбора) | :670 |
| `FIRE_TREE_CLAN_ESSENCE_SELL` | `500` | продажа кристалла на скупке | :671 |
| `CLAN_EXPANSION_UPGRADE` | `{2: {'nm': 1500, 'required': {'Доска': 20, 'Железная руда': 10}}, 3: {'nm': 4000, 'required': {'Доска': 50, 'Железная руда': 30}}, 4: {'nm': 9000, 'required': {'Доска': 100, 'Железная руда': 60}}}` |  | :673 |
| `CLAN_SHOWER_AP_BY_LEVEL` | `{1: 25, 2: 50, 3: 75, 4: 100}` |  | :681 |
| `CLAN_SHOWER_SOBER_MINUTES` | `{1: 60, 2: 120, 3: 180, 4: 240}` |  | :682 |
| `CLAN_GARDEN_PLOTS` | `{1: 2, 2: 3, 3: 4, 4: 6}` |  | :684 |
| `CLAN_SHOP_DAILY_LIMIT` | `3` |  | :685 |
| `CLAN_SHOP_DISCOUNT` | `10` |  | :686 |
| `BOT_TOKEN` | `os.getenv('BOT_TOKEN')` |  | :688 |
| `ADMIN_IDS` | `[int(x) for x in os.getenv('ADMIN_IDS', '').split(',') if x.strip()]` |  | :689 |
| `_news_raw` | `os.getenv('NEWS_CHAT_ID', '').strip()` |  | :692 |
| `NEWS_CHAT_ID` | `int(_news_raw) if _news_raw.lstrip('-').isdigit() else None` |  | :693 |
| `DB_PATH` | `os.getenv('DATABASE_PATH', 'database/nordmark.db')` |  | :696 |
| `FSM_STORAGE_PATH` | `os.getenv('FSM_STORAGE_PATH', '').strip() or os.path.join(os.path.dirname(os.path.abspath(DB_PATH)), 'fsm')` |  | :705 |
| `REPORT_DAY_START_MINUTE` | `0` |  | :715 |
| `RANKS` | `[('Рекрут', 0), ('Рядовой', 100), ('Ефрейтор', 350), ('Капрал', 500), ('Сержант', 850), ('Старший Сержант', 1500), ('Лейтенант', 2500), ('Старший Лейтенант', 4040), ('Капитан', 6000), ('Майор', 850…` |  | :717 |
| `MAX_SELF_RANK_TROOPS` | `4040` |  | :738 |
| `ACTIVITY_XP_DAILY_CAP` | `50` |  | :743 |
| `ACTIVITY_XP_LIGHT_CUTOFF_RANK` | `'Старший Сержант'` |  | :746 |
| `ACTIVITY_XP_MINE_ORE` | `4` | удачный удар киркой (руда, огненная руда) до Старшего Сержанта | :747 |
| `ACTIVITY_XP_MINE_ORE_SENIOR` | `2` | то же с Старшего Сержанта и выше | :748 |
| `ACTIVITY_XP_LOGGING_WOOD` | `4` | удачная рубка (бревно) до Старшего Сержанта, сильное | :749 |
| `ACTIVITY_XP_LOGGING_WOOD_SENIOR` | `2` | то же с Старшего Сержанта и выше | :750 |
| `ACTIVITY_XP_FOREST_FIND` | `1` | найденный гриб или ягода, лёгкое | :751 |
| `ACTIVITY_XP_FISH_CATCH` | `1` | удачная поклёвка в озере и водохранилище, лёгкое | :752 |
| `ACTIVITY_XP_DUNGEON_ENEMY` | `1` | обычный враг в подземелье, сильное | :753 |
| `ACTIVITY_XP_DUNGEON_BOSS` | `2` | капитан или король в подземелье, сильное | :754 |
| `ACTIVITY_XP_BEASTS` | `{'boar': (1, False), 'bear': (2, False), 'mollusk': (1, True), 'bat': (1, True), 'snake': (1, True), 'owl': (1, True)}` |  | :758 |
| `AUTO_RANK_NAMES` | `('Рекрут', 'Рядовой', 'Ефрейтор', 'Капрал', 'Сержант', 'Старший Сержант', 'Лейтенант', 'Старший Лейтенант')` |  | :768 |
| `AWARD_MAX_SHOP_DISCOUNT` | `40` |  | :775 |
| `AWARD_MIN_REPORT_TAX` | `5` |  | :776 |
| `REPORT_TAX_MIN_PERCENT` | `5` |  | :778 |
| `PASSPORT_CATEGORY` | `'documents'` |  | :784 |
| `RANK_STATUS_TAGS` | `{'Ефрейтор': 'pilot2', 'Старший Сержант': 'pilot1', 'Старший Лейтенант': 'veteran', 'Майор': 'master_pilot', 'Полковник': 'ace'}` |  | :786 |
| `LEGIONER_ACCESS_CAP_ORDER` | `5` |  | :799 |
| `RANK_DAMAGE_TIERS` | `{'ace': (4, 8), 'master_pilot': (3, 5), 'veteran': (2, 4), 'pilot1': (1, 3), 'pilot2': (1, 2), 'recruit': (1, 1), 'tourist': (0, 1)}` |  | :805 |
| `RANK_CRIT_CHANCE` | `{'ace': 7.5, 'master_pilot': 6.0, 'veteran': 4.5, 'pilot1': 3.0, 'pilot2': 1.5, 'recruit': 0.0, 'tourist': 0.0}` |  | :823 |
| `PILOT_CRIT_MULT` | `1.4` |  | :837 |
| `PILOT_NO_WEAPON_DMG` | `(1, 1)` |  | :840 |
| `DUEL_ZONE_LABELS` | `{'head': 'Голова', 'body': 'Тело', 'hands': 'Руки', 'legs': 'Ноги'}` |  | :847 |
| `DUEL_ZONE_EMOJI` | `{'head': '🧠', 'body': '🫀', 'hands': '✊', 'legs': '🦵'}` |  | :853 |
| `DUEL_AP_COST` | `15` | списывается с обоих при старте боя | :859 |
| `DUEL_RATING_WIN` | `2` | рейтинг за победу | :860 |
| `DUEL_RATING_LOSS` | `-3` | рейтинг за поражение | :861 |
| `DUEL_RATING_DRAW` | `0` | рейтинг за ничью | :862 |
| `DUEL_RATING_FORFEIT` | `-1` | рейтинг тому, кто покинул бой («Покинуть дуэль») | :863 |
| `DUEL_RATING_FORFEIT_WIN` | `1` | рейтинг сопернику, если противник покинул бой (меньше чистой победы) | :864 |
| `DUEL_MIN_DAMAGE` | `1` | минимум урона за попавший (не уклонённый) удар | :865 |
| `DUEL_GUARD_REDUCTION` | `0.5` | доля урона, остающаяся при угаданной зоне защиты | :866 |
| `DUEL_HEAL_BETWEEN` | `0` | восстановление HP между раундами (пока нет) | :867 |
| `DUEL_CHALLENGE_TIMEOUT_SEC` | `120` | сколько живёт неотвеченный вызов | :868 |
| `DUEL_STALE_SEC` | `1800` | зависшая дуэль авто-завершается как void | :869 |
| `DUEL_GLOVES_NAME` | `'Дуэльные перчатки'` |  | :870 |
| `DUEL_GLOVES_DAMAGE` | `7` |  | :871 |
| `DUEL_GLOVES_PRICE` | `200` |  | :872 |
| `DUEL_GLOVES_SELL` | `100` |  | :873 |
| `DUEL_CLUB_CARD_NAME` | `'Клубная карта «Дом Дуэлей»'` |  | :874 |
| `DUEL_CLUB_CARD_PRICE` | `150` |  | :875 |
| `DUEL_CLUB_CARD_SELL` | `75` |  | :876 |
| `DUEL_CLUB_CARD_DAYS` | `30` |  | :877 |
| `DUEL_ACCESS_TAG` | `'pilot2'` |  | :880 |
| `RARITY_LEVELS` | `{1: 'Обычный', 2: 'Качественный', 3: 'Редкий', 4: 'Шедевр', 5: 'Легендарный'}` |  | :882 |
| `SALE_CONFIRM_MIN_RARITY` | `3` |  | :891 |
| `RARITY_EMOJI` | `{1: '⬜', 2: '🟩', 3: '🟦', 4: '🟪', 5: '🟧'}` |  | :893 |
| `ITEM_CATEGORIES` | `{'documents': 'Документы', 'weapon': 'Оружие', 'consumable': 'Расходники', 'building': 'Недвижимость', 'housing': 'Жильё', 'furniture': 'Мебель и расширения', 'seeds': 'Семена', 'equipment': 'Одежд…` |  | :901 |
| `MARKET_LICENSE_SLOTS` | `2` | доп. слоты при активной лицензии | :926 |
| `MARKET_LICENSE_DAYS` | `30` | срок действия лицензии (дней) | :927 |
| `MARKET_LICENSE_PRICE` | `500` | цена лицензии в НМ | :928 |
| `DUNGEON_HEAL_HARD_LIMIT` | `10` | после этого — ×1/2 | :945 |
| `DUNGEON_HEAL_SOFT_MULT` | `2 / 3` |  | :946 |
| `DUNGEON_HEAL_HARD_MULT` | `1 / 2` |  | :947 |
| `ESCAPE_HP_BONUS` | `20` |  | :962 |
| `DUNGEON_SMOKE_ESCAPE` | `95` |  | :963 |
| `DUNGEON_SMOKE_MAX` | `2` |  | :964 |
| `DUNGEON_ESCAPE_DRUNK_MULT` | `0.5` |  | :967 |
| `AP_MAX` | `150` |  | :969 |
| `AP_DAILY_RECOVERY` | `100` |  | :970 |
| `AP_BONUS_FROM_CONSUMABLE` | `50` |  | :971 |
| `AP_DAILY_RESTORE_LIMIT` | `150` |  | :976 |
| `AP_EXHAUSTED_MINUTES` | `2880` | 2 суток | :977 |
| `AP_EXHAUSTED_DAILY_RECOVERY` | `75` | суточное восстановление в «истощении» | :978 |
| `AP_EXHAUSTED_MAX_AP` | `90` | максимум ОД в «истощении» | :979 |
| `FIRE_LANTERN_EXHAUST_REDUCE_PCT` | `50` |  | :981 |
| `SEAWEED_DAILY_LIMIT` | `6` |  | :984 |
| `DIGESTIVE_UPSET_MINUTES` | `1440` | 24 часа | :985 |
| `ALCOHOL_WEAK_DRUNK_LIMIT` | `3` |  | :990 |
| `ALCOHOL_WEAK_VERY_DRUNK_LIMIT` | `6` |  | :991 |
| `ALCOHOL_STRONG_DRUNK_LIMIT` | `1` |  | :993 |
| `ALCOHOL_STRONG_VERY_DRUNK_LIMIT` | `2` |  | :994 |
| `DRUNK_MINUTES` | `60` |  | :995 |
| `VERY_DRUNK_MINUTES` | `360` | 6 часов | :996 |
| `DRINK_EFFECT_LABELS` | `{'alcohol_weak': '🍺 Слабоалкогольный: 3 шт/сутки — «пьян», 6 — «очень пьян»', 'alcohol_strong': '🥃 Крепкий алкоголь: 1 шт — «пьян», 2 — «очень пьян»', 'indigestion': '🤢 Вызывает «несварение» на сут…` |  | :999 |
| `SPECIAL_DEPT_CODE_MIN_LEN` | `4` |  | :1010 |
| `SPECIAL_DEPT_CODE_MAX_LEN` | `8` |  | :1011 |
| `SPECIAL_DEPT_ATTEMPTS_LIMIT` | `3` | ошибок кода подряд | :1012 |
| `SPECIAL_DEPT_BLOCK_MINUTES` | `1440` | бан на 24 часа после 3 ошибок | :1013 |
| `FISH_AP_COST` | `3` | стоимость одного заброса удочки | :1016 |
| `FISH_BAIT_SEAWEED_CHANCE` | `8` |  | :1019 |
| `RESERVOIR_AP_COST` | `5` |  | :1024 |
| `FISH_WEIGHTS` | `[{'key': 'small', 'label': 'Мелкая', 'mult': 1.0, 'chance': 40}, {'key': 'medium', 'label': 'Средняя', 'mult': 1.15, 'chance': 40}, {'key': 'large', 'label': 'Большая', 'mult': 1.25, 'chance': 20}]` |  | :1029 |
| `COOKED_DISH_SHELF_DAYS` | `10` |  | :1037 |
| `RAW_FOOD_SHELF_DAYS` | `4` |  | :1038 |
| `COOKED_NON_FOOD` | `('Малая настойка здоровья', 'Улучшенная настойка здоровья', 'Энергетик', 'Бутылочка с ядом', 'Пиво "Мерцание Севера"')` |  | :1039 |
| `FISH_UNIT_MULT` | `1.15` |  | :1042 |
| `FISH_TREASURY_SALE_MULT` | `0.35` |  | :1046 |
| `FISH_TREASURY_DAILY_LIMIT` | `500` |  | :1052 |
| `MEAT_TREASURY_DAILY_LIMIT` | `300` |  | :1055 |
| `SUBPRODUCT_TREASURY_DAILY_LIMIT` | `300` |  | :1056 |
| `DISH_TREASURY_DAILY_LIMIT` | `400` |  | :1057 |
| `FOREST_AP_COST` | `4` | запасной цена поиска, если у зоны нет ap_cost в БД | :1060 |
| `FOREST_WINTER_AP_SURCHARGE` | `1` | зимой (сезон winter) каждая активность в лесу дороже на 1 ОД | :1061 |
| `FOREST_RESULT_DELAY` | `(5, 10)` | результат поиска через 5–10 секунд | :1064 |
| `FOREST_SOLD_DAILY_LIMIT` | `250` |  | :1069 |
| `FOREST_ALLOW_TOURISTS` | `False` |  | :1074 |
| `FOREST_BOAR_PITY_TARGET` | `12` |  | :1077 |
| `FOREST_BOAR_CHANCE` | `4.0` |  | :1081 |
| `CALLSIGN_PRICE` | `500` |  | :1083 |
| `PILOT_BASE_HP` | `100` |  | :1085 |
| `FOREST_BOAR_HP` | `40` |  | :1090 |
| `FOREST_BOAR_DMG` | `(4, 7)` |  | :1091 |
| `FOREST_BOAR_DODGE` | `15` |  | :1092 |
| `FOREST_BOAR_LOSS_AP` | `10` |  | :1094 |
| `FOREST_BOAR_LOOT` | `[('Мясо кабана', 50), ('Шкура кабана', 20), ('Клык кабана', 10), ('', 20)]` |  | :1096 |
| `FOREST_WHITE_WOLF_HP` | `120` |  | :1108 |
| `FOREST_WHITE_WOLF_DMG` | `(7, 12)` |  | :1109 |
| `FOREST_WHITE_WOLF_DODGE` | `20` |  | :1110 |
| `FOREST_WHITE_WOLF_LOSS_AP` | `15` |  | :1112 |
| `FOREST_WHITE_WOLF_CHANCE` | `2.0` |  | :1113 |
| `FOREST_WHITE_WOLF_PITY_TARGET` | `36` |  | :1116 |
| `FOREST_WHITE_WOLF_BLEED_CHANCE` | `30` |  | :1118 |
| `FOREST_WHITE_WOLF_BLEED_DMG` | `3` |  | :1119 |
| `FOREST_WHITE_WOLF_AUTOWIN_HP` | `20` |  | :1121 |
| `FOREST_WHITE_WOLF_SMALL_BLESSING` | `'внимание севера'` |  | :1123 |
| `FOREST_WHITE_WOLF_BIG_BLESSING` | `'благословение севера'` |  | :1124 |
| `FOREST_BOAR_SEED` | `{'key': 'boar', 'spot': 'forest', 'name': 'Дикий кабан', 'hp': FOREST_BOAR_HP, 'dmg_min': FOREST_BOAR_DMG[0], 'dmg_max': FOREST_BOAR_DMG[1], 'dodge': FOREST_BOAR_DODGE, 'loss_ap': FOREST_BOAR_LOSS_…` |  | :1131 |
| `FOREST_WHITE_WOLF_SEED` | `{'key': 'white_wolf', 'spot': 'forest', 'name': 'Белый Волк Севера', 'hp': FOREST_WHITE_WOLF_HP, 'dmg_min': FOREST_WHITE_WOLF_DMG[0], 'dmg_max': FOREST_WHITE_WOLF_DMG[1], 'dodge': FOREST_WHITE_WOLF…` |  | :1156 |
| `FOREST_BERRY_BLUEBERRY` | `'Горсть черники'` |  | :1184 |
| `FOREST_BERRY_RASPBERRY` | `'Горсть малины'` |  | :1185 |
| `FOREST_BERRY_STRAWBERRY` | `'Горсть земляники'` |  | :1186 |
| `FOREST_BEAR_SKIN_NAME` | `'Шкура медведя'` |  | :1187 |
| `FOREST_BEAR_MEAT_NAME` | `'Мясо медведя'` |  | :1188 |
| `FOREST_BEAR_LOOT` | `((FOREST_BEAR_MEAT_NAME, 30), (FOREST_BEAR_SKIN_NAME, 50))` |  | :1190 |
| `FOREST_BERRY_TABLE` | `{'glade': ((FOREST_BERRY_BLUEBERRY, 50),), 'clearing': ((FOREST_BERRY_BLUEBERRY, 40), (FOREST_BERRY_RASPBERRY, 25), (FOREST_BERRY_STRAWBERRY, 20), ('bear', 5), (FIRE_BERRY_NAME, 10))}` |  | :1193 |
| `FOREST_BEAR_SEED` | `{'key': 'bear', 'spot': 'forest', 'name': 'Медведь', 'hp': round(FOREST_BOAR_HP * 1.5), 'dmg_min': round(FOREST_BOAR_DMG[0] * 1.5), 'dmg_max': round(FOREST_BOAR_DMG[1] * 1.5), 'dodge': FOREST_BOAR_…` |  | :1200 |
| `CLAN_CAPE_NAME` | `'Клановая накидка'` |  | :1222 |
| `CLAN_CAPE_DODGE` | `2` | +% уклонения, пока накидка надета | :1223 |
| `MOLLUSK_SEED` | `{'key': 'mollusk', 'spot': 'reservoir', 'name': 'Мутировавший моллюск', 'hp': 24, 'dmg_min': 5, 'dmg_max': 9, 'dodge': 20, 'loss_ap': 12, 'chance': 4, 'pity_target': 0, 'reward_nm': 0, 'photo_key':…` |  | :1226 |
| `MOLLUSK_ITEM_SEEDS` | `[('Мясо моллюска', 'Плотное мясо мутировавшего моллюска. В сыром виде есть нельзя — прожарь на кухне.', 120, 60, 2, 'resource', 0), ('Жемчужина', 'Редчайшая жемчужина из раковины мутировавшего молл…` |  | :1249 |
| `MOLLUSK_ENEMY_DROPS` | `('Мясо моллюска', 'Жемчужина')` |  | :1261 |
| `MINE_AP_COST` | `12` | стоимость одной попытки добычи | :1270 |
| `MINE_BASE_CHANCE` | `60` | базовый шанс успеха без бонуса кирки (PLAN:432) | :1271 |
| `MINE_PICKAXE_BONUS_BY_RANK` | `(5, 10, 20, 30)` |  | :1273 |
| `MINE_CHANCE_CAP` | `90` | потолок шанса успеха | :1274 |
| `MINE_RESULT_DELAY` | `(7, 15)` | результат добычи через 7–15 секунд | :1275 |
| `MINE_REQUIRED_STATUS` | `'pilot2'` | вход в копь — с «Пилота 2 класса» | :1276 |
| `MINE_GEM_CAP` | `1` | из самоцветов за бой выпадает не больше одного | :1277 |
| `MINE_PICKAXE_NAME` | `'Кирка'` |  | :1278 |
| `MINE_PICKAXE2_NAME` | `'Кирка второго ранга'` |  | :1280 |
| `MINE_PICKAXE2_ACH_LEVEL` | `2` |  | :1281 |
| `MINE_ORE_NAME` | `'Железная руда'` |  | :1282 |
| `MINE_LEVEL2_ORE_TARGET` | `1000` |  | :1284 |
| `MINE_COAL_NAME` | `'Уголь'` |  | :1287 |
| `MINE_SALT_ORE_NAME` | `'Солевая руда'` |  | :1288 |
| `SALT_ITEM_NAME` | `'Соль'` |  | :1290 |
| `SALT_PACKS_PER_ORE` | `3` |  | :1291 |
| `STATE_CONTRACT_XP_REWARD` | `10` |  | :1293 |
| `MINE_DOLOMITE_NAME` | `'Доломит'` |  | :1294 |
| `MINE_PYRITE_NAME` | `'Пирит'` |  | :1295 |
| `MINE_ORE_WEIGHTS_BY_RANK` | `{1: {MINE_COAL_NAME: 26, MINE_ORE_NAME: 17, MINE_SALT_ORE_NAME: 12, MINE_DOLOMITE_NAME: 7, MINE_PYRITE_NAME: 3}, 2: {MINE_COAL_NAME: 20, MINE_ORE_NAME: 16, MINE_SALT_ORE_NAME: 18, MINE_DOLOMITE_NAM…` |  | :1296 |
| `MINE_MARKET_ORES` | `(MINE_ORE_NAME, MINE_COAL_NAME, MINE_SALT_ORE_NAME, MINE_DOLOMITE_NAME, MINE_PYRITE_NAME)` |  | :1304 |
| `MARKET_PACK_SIZES` | `{MINE_ORE_NAME: 5, MINE_COAL_NAME: 5, MINE_SALT_ORE_NAME: 5, MINE_DOLOMITE_NAME: 5, MINE_PYRITE_NAME: 5}` |  | :1306 |
| `MINE_BAT_KEY` | `'bat'` |  | :1310 |
| `MINE_BAT_SPOT` | `'iron'` |  | :1311 |
| `MINE_BAT_CHANCE` | `7.0` |  | :1312 |
| `MINE_BAT_PITY_TARGET` | `12` |  | :1313 |
| `MINE_BAT_SEED` | `{'key': MINE_BAT_KEY, 'spot': MINE_BAT_SPOT, 'name': 'Летучая мышь', 'hp': 22, 'dmg_min': 3, 'dmg_max': 7, 'dodge': 35, 'loss_ap': 15, 'chance': MINE_BAT_CHANCE, 'pity_target': MINE_BAT_PITY_TARGET…` |  | :1318 |
| `MINE_WORM_KEY` | `'worm'` |  | :1344 |
| `MINE_WORM_SPOT` | `'deep'` |  | :1345 |
| `MINE_WORM_CHANCE` | `8.0` |  | :1346 |
| `MINE_WORM_SEED` | `{'key': MINE_WORM_KEY, 'spot': MINE_WORM_SPOT, 'name': 'Червь', 'hp': 44, 'dmg_min': 6, 'dmg_max': 14, 'dodge': 0, 'armor': 2, 'loss_ap': 20, 'chance': MINE_WORM_CHANCE, 'pity_target': 0, 'reward_n…` |  | :1347 |
| `MINE_L3_ORE_TARGET` | `6000` | руды второго уровня, которые откроют третий уровень (стартовое значение) | :1374 |
| `MINE_ITEM_SEEDS` | `[(MINE_PICKAXE2_NAME, 'Кирка второго ранга: закалённое полотно и удобная рукоять. Порода поддаётся заметно легче, а на втором уровне попытка стоит на 1 ОД меньше.', 450, 225, 2, 'mining', 0), (MINE…` |  | :1379 |
| `MINE_SHOP_ITEMS` | `(MINE_PICKAXE_NAME, MINE_PICKAXE2_NAME)` |  | :1416 |
| `MINE_L2_ORE_WEIGHTS` | `{'Жильный кварц': 32, 'Бокситы': 24, 'Марганцевая руда': 12, 'Хромит': 8, 'Медно-никелевая руда': 3, 'Самородный кобальт': 1}` |  | :1422 |
| `MINE_L2_ITEM_SEEDS` | `[('Жильный кварц', 'Жильный кварц из глубоких штолен: чистый, нужен для электроники. Плавится с углем.', 50, 25, 2, 'resource', 0), ('Бокситы', 'Бокситовая руда: дешёвая и частая. Сама по себе почт…` |  | :1432 |
| `MINE_L2_ORE_NAMES` | `tuple((seed[0] for seed in MINE_L2_ITEM_SEEDS))` |  | :1447 |
| `MINE_ALL_ORE_NAMES` | `(MINE_ORE_NAME, MINE_COAL_NAME, MINE_SALT_ORE_NAME, MINE_DOLOMITE_NAME, MINE_PYRITE_NAME) + MINE_L2_ORE_NAMES` |  | :1448 |
| `MINE_ENEMY_DROPS` | `('Изумруд', 'Рубин', 'Сапфир')` |  | :1452 |
| `ON_HIT_EFFECTS` | `{'bleed': {'emoji': '🩸', 'title': 'Кровотечение', 'until_battle_end': True, 'params': (('chance', 'Шанс наложить, %', 'percent'), ('dmg', 'Урон, HP за ход', 'int')), 'hint': 'Раны сочатся кровью ка…` |  | :1461 |
| `ON_HIT_KIND_ORDER` | `('bleed', 'poison', 'frostbite', 'state', 'lifesteal', 'armor_pierce')` |  | :1525 |
| `ON_HIT_STATE_ROUNDS` | `{'оглушён': 3, 'ослеплён': 4}` |  | :1527 |
| `CLAN_ROLES` | `{'leader': '👑 Глава клана', 'seneschal': '🛡 Сенешаль клана', 'banner': '🚩 Знаменосец клана', 'elder': '⭐ Старшина', 'member': '▪️ Пилот клана'}` |  | :1533 |
| `CLAN_ROLE_ORDER` | `('leader', 'seneschal', 'banner', 'elder', 'member')` |  | :1540 |
| `LOGGING_AP_COST` | `12` | стоимость одной попытки рубки | :1546 |
| `LOGGING_BASE_CHANCE` | `35` | базовый шанс успеха без бонуса топора | :1547 |
| `LOGGING_AXE_BONUS_PER_RANK` | `15` | надбавка к шансу за ступень топора | :1548 |
| `LOGGING_CHANCE_CAP` | `90` | потолок шанса успеха | :1549 |
| `GATHER_BAG_SIZE` | `100` |  | :1552 |
| `LOGGING_AXE_SLIP_CHANCE` | `2` | шанс, что топор отскочит пилоту в плечо, % (целое — карточка мешка) | :1553 |
| `ARM_HURT_ATTEMPTS` | `3` |  | :1555 |
| `ARM_HURT_AP` | `3` |  | :1556 |
| `ICE_COAT_RESOURCE_AP` | `1` |  | :1559 |
| `LOGGING_RESULT_DELAY` | `(7, 15)` | результат рубки через 7–15 секунд | :1560 |
| `LOGGING_AXE_NAME` | `'Топор'` |  | :1561 |
| `LOGGING_WOOD_NAME` | `'Бревна'` |  | :1562 |
| `LOGGING_PLANK_NAME` | `'Доска'` |  | :1568 |
| `LOGGING_FIREWOOD_NAME` | `'Пак дров'` |  | :1569 |
| `LOGGING_PLANK_YIELD` | `3` | досок из одного бревна | :1570 |
| `LOGGING_PLANK_FEE` | `15` | НМ за распил одного бревна (в казну) | :1571 |
| `LOGGING_FIREWOOD_YIELD` | `3` | паков дров из одного бревна | :1572 |
| `LOGGING_FIREWOOD_AP_COST` | `4` | ОД за рубку дров из одного бревна | :1573 |
| `ARTEL_QUEST_REP_MIN` | `50` | очков репутации артели, с которых открыто задание | :1577 |
| `ARTEL_QUEST_COST` | `(('Грибные кубики', 20), ('Бутылка чистой воды', 3), ('Соль', 1))` |  | :1578 |
| `ARTEL_SOUP_NAME` | `'Грибная похлёбка'` | блюдо; свиток его рецепта выдаётся за сдачу задания | :1579 |
| `AXE_QUEST_REP_MIN` | `300` |  | :1582 |
| `AXE_QUEST_COST` | `(('Жильный кварц', 2), ('Уголь', 2), ('Железная руда', 2), ('Пак дров', 1))` |  | :1583 |
| `AXE_MASTER_NAME` | `'Топор Мастера Лесоруба'` |  | :1584 |
| `AXE_MASTER_AP_BONUS` | `1` |  | :1585 |
| `ARTEL_SOUP_ATTEMPTS` | `10` | попыток рубки деревьев с бафом после еды | :1586 |
| `ARTEL_SOUP_AP_BONUS` | `2` | −ОД за попытку рубки деревьев во время баффа | :1587 |
| `LOGGING_SNAKE_KEY` | `'snake'` |  | :1591 |
| `LOGGING_OWL_KEY` | `'owl'` |  | :1592 |
| `LOGGING_SPOT` | `'logging'` |  | :1593 |
| `LOGGING_SNAKE_CHANCE` | `8.0` |  | :1594 |
| `LOGGING_SNAKE_PITY_TARGET` | `10` |  | :1595 |
| `LOGGING_OWL_CHANCE` | `3.0` |  | :1596 |
| `LOGGING_OWL_PITY_TARGET` | `24` |  | :1597 |
| `LOGGING_SNAKE_POISON_CHANCE` | `30` |  | :1599 |
| `LOGGING_SNAKE_POISON_DMG` | `2` |  | :1600 |
| `LOGGING_OWL_FLEE_HP` | `20` |  | :1604 |
| `LOGGING_OWL_BLIND_CHANCE` | `30` |  | :1605 |
| `LOGGING_OWL_BLIND_ROUNDS` | `4` |  | :1606 |
| `LOGGING_SNAKE_SEED` | `{'key': LOGGING_SNAKE_KEY, 'spot': LOGGING_SPOT, 'name': 'Лесная змея', 'hp': 30, 'dmg_min': 4, 'dmg_max': 8, 'dodge': 25, 'loss_ap': 10, 'chance': LOGGING_SNAKE_CHANCE, 'pity_target': LOGGING_SNAK…` |  | :1610 |
| `LOGGING_OWL_SEED` | `{'key': LOGGING_OWL_KEY, 'spot': LOGGING_SPOT, 'name': 'Неясыть', 'hp': 90, 'dmg_min': 7, 'dmg_max': 12, 'dodge': 30, 'loss_ap': 15, 'chance': LOGGING_OWL_CHANCE, 'pity_target': LOGGING_OWL_PITY_TA…` |  | :1640 |
| `LOGGING_ITEM_SEEDS` | `[(LOGGING_AXE_NAME, 'Крепкий лесорубский топор: без него к срубам не подпустят. Повышает шанс успешной рубки деревьев.', 300, 150, 1, 'mining', 0), (LOGGING_WOOD_NAME, 'Свежие срубленные брёвна из …` |  | :1672 |
| `LOGGING_SHOP_ITEMS` | `(LOGGING_AXE_NAME,)` |  | :1706 |
| `LOGGING_ENEMY_DROPS` | `('Змеиная кожа', 'Змеиный яд', 'Совиное перо')` |  | :1709 |
| `LOGGING_MARKET_RESOURCES` | `(LOGGING_PLANK_NAME, LOGGING_FIREWOOD_NAME)` |  | :1712 |
| `REPORT_DAILY_LIMIT` | `3` |  | :1714 |
| `REPORT_AUTO_APPROVE_TROOPS` | `100` |  | :1715 |
| `NEWS_PUBLISH_BONUS` | `10` |  | :1719 |
| `NEWS_PUBLISH_CAP` | `28` |  | :1720 |
| `ROLE_SALARY_PAY_DAY` | `28` |  | :1723 |
| `REPORT_DAILY_PAY_CAP` | `4000` |  | :1728 |
| `REPORT_MAX_TROOPS` | `1000000` |  | :1729 |
| `REPORT_MAX_REGION` | `38` | 0 = Столица, 1..38 регионы | :1730 |
| `REJECTED_REPORTS_FRESH_DAYS` | `7` |  | :1734 |
| `REJECTED_REPORTS_PAGE` | `8` |  | :1735 |
| `WALL_TEXT_MAX_LEN` | `40` | лимит символов на одно изречение | :1738 |
| `WALL_FREE_PER_DAY` | `2` | бесплатных сообщений в сутки | :1739 |
| `WALL_PAID_STEPS` | `[(3, 30), (3, 90), (3, 200)]` | далее платные ступени: (кол-во, цена НМ) | :1740 |
| `WALL_REVIEW_TOTAL` | `11` | максимум сообщений в сутки (2 + 3+3+3) | :1745 |
| `WALL_PAGE_SIZE` | `5` | постов на страницу стены | :1746 |
| `WALL_ARCHIVE_PAGE_SIZE` | `8` | записей архива стены на страницу списка | :1747 |
| `REPORT_ARCHIVE_PAGE` | `8` | отчётов на страницу архива МВД и в «Моих отчётах» | :1750 |
| `POLL_MAX_DAYS` | `10` | максимум дней, сколько живёт опрос. Не закрыл | :1753 |
| `POLL_VISIBLE` | `4` | сколько новейших опросов висит в меню голосования. | :1756 |
| `POLL_ARCHIVE_DAYS_PER_PAGE` | `5` | дней (дат) архива опросов на страницу списка | :1759 |
| `POLL_ARCHIVE_PER_DAY` | `6` | опросов под одним заголовком-днём | :1760 |
| `REP_SPEECH_MAX_LEN` | `100` | лимит символов одного обращения | :1763 |
| `REP_SPEECH_PER_DAY` | `2` | обращений в сутки от представителя | :1764 |
| `AUTO_PROMOTE_MAX_TROOPS` | `4040` |  | :1769 |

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
| `FIRE_TREE_CLAN_REQ_LAMPS` | `5` | сколько чланов с Лампой нужно для получения Древа | :667 |

## Суточный цикл Нордхайма

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `REPORT_DAY_START_HOUR` | `10` |  | :714 |

## КГБ и паспорта

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `PASSPORT_ITEM_NAME` | `'Паспорт Нордхайма'` |  | :783 |

## Дом Дуэлей (PvP-арена)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `DUEL_ZONES` | `('head', 'body', 'hands', 'legs')` |  | :846 |

## Рынок: слоты продажи

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `MARKET_BASE_SLOTS` | `1` | слоты без лицензии | :925 |

## Налог на недвижимость (НМ/мес)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `HOUSING_TAX` | `{'municipal': 0, 'studio': 20, 'apartment': 35, 'improved': 60, 'mansion': 100}` |  | :931 |

## Банк: лимит счёта туриста (НМ)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `TOURIST_BALANCE_LIMIT` | `200` |  | :941 |

## Данж: лимит хила (количество применений за забег)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `DUNGEON_HEAL_SOFT_LIMIT` | `6` | после этого — ×2/3 | :944 |

## Сброс протухших забегов подземелья

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `DUNGEON_RUN_STALE_SEC` | `3600` |  | :953 |

## Данж: побег и дымовая шашка

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `ESCAPE_BASE_CHANCE` | `25` |  | :961 |

## Второй уровень копи (решения владельца, 2026-12-02)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `MINE_L2_AP_COST` | `14` | база попытки второго уровня; скидки: кирка 2, баф, достижение «Шахты» | :1419 |

