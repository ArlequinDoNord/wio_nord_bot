# Справочник констант `config.py`

> **Сгенерировано** `tools/export_config.py`. Перегенерация:
> `.venv\Scripts\python.exe tools/export_config.py`.
>
> Все модульные константы `config.py`, сгруппированные по секциям
> (комментариям-разделителям `# ── … ──`). Длинные значения усечены `…`;
> точное значение — в `config.py` по строке из первой колонки.

Всего констант: **491**; разделов: **16**.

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
| `FIRE_LAB_ENABLED` | `True` |  | :281 |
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
| `KNIGHTS_SHOP_LEVELS` | `{KNIGHTS_BALSAM_NAME: 'neutral', KNIGHTS_KEY_NAME: 'neutral'}` |  | :309 |
| `NEWYEAR_GIFT_ITEMS` | `(('Мандарин', 2), ('Шампанское Сияние Севера', 1), (KNIGHTS_KEY_NAME, 1), ('Звездочка для елки', 1))` |  | :315 |
| `LOTTERY_TICKET_PRICE` | `35` |  | :324 |
| `LOTTERY_FIRST_NUMBER` | `10001` |  | :325 |
| `LOTTERY_MAX_PER_BUY` | `5` |  | :326 |
| `NEWYEAR_OUTFIT_ITEMS` | `({'name': 'Шлем Ледяного Прецептора', 'slot': 'head', 'armor': 3}, {'name': 'Куртка Ледяного Прецептора', 'slot': 'body', 'armor': 4}, {'name': 'Перчатки Ледяного Прецептора', 'slot': 'hands', 'arm…` |  | :331 |
| `NEWYEAR_SUPER_SET_ITEMS` | `({'name': 'Шлем Первозданного Покрова', 'slot': 'head', 'armor': 4}, {'name': 'Куртка Первозданного Покрова', 'slot': 'body', 'armor': 5}, {'name': 'Перчатки Первозданного Покрова', 'slot': 'hands'…` |  | :357 |
| `NEWYEAR_ICE_NAME` | `'Железный лёд'` |  | :367 |
| `NEWYEAR_BOSS_DROP_NAME` | `'НГ дроп босса куба'` |  | :368 |
| `NEWYEAR_FORGE_NEEDS` | `((NEWYEAR_ICE_NAME, 6), (NEWYEAR_BOSS_DROP_NAME, 6))` |  | :369 |
| `NEWYEAR_FORGE_PAPER_NAME` | `'Разрешение на доступ в кузницу ордена'` |  | :372 |
| `NEWYEAR_IMPROVED_STAFF_NAME` | `'Улучшенный витой посох Морозного Сенешаля'` |  | :373 |
| `NEWYEAR_SUPER_GLAIVE_NAME` | `'Глефа Первозданного Покрова'` |  | :374 |
| `ELECTRIC_TICKS` | `2` |  | :378 |
| `ELECTRIC_BONUS_DMG` | `2` |  | :379 |
| `ELECTRIC_DODGE_DOWN` | `5` |  | :380 |
| `NEWYEAR_FIREWORK_NAME` | `'Новогодний фейерверк'` |  | :382 |
| `NEWYEAR_FIREWORK_DMG` | `5` |  | :383 |
| `NEWYEAR_PRECEPTOR_SET` | `('Шлем Ледяного Прецептора', 'Куртка Ледяного Прецептора', 'Перчатки Ледяного Прецептора', 'Ботинки Ледяного Прецептора', 'Штаны Ледяного Прецептора', 'Сабля Ледяного Прецептора')` |  | :384 |
| `NEWYEAR_SENESCHAL_SET` | `('Шлем Морозного Сенешаля', 'Куртка Морозного Сенешаля', 'Перчатки Морозного Сенешаля', 'Ботинки Морозного Сенешаля', 'Штаны Морозного Сенешаля', 'Витой посох Морозного Сенешаля')` |  | :387 |
| `NEWYEAR_FISH_NAMES` | `('НГ рыба 1', 'НГ рыба 2', 'НГ рыба 3')` |  | :391 |
| `NEWYEAR_ORNAMENT_NAMES` | `('Елочная игрушка 1', 'Елочная игрушка 2', 'Елочная игрушка 3', 'Елочная игрушка 4', 'Елочная игрушка 5')` |  | :392 |
| `FIRE_LAB_FORK_KEY` | `'city/fire_maze'` | развилка (вход/смерть/уход/финиш) | :396 |
| `FIRE_LAB_WELL_KEY` | `'city/fire_well'` | Колодец | :397 |
| `FIRE_LAB_TREE_KEY` | `'city/fire_tree'` | Древо Огня | :398 |
| `FIRE_LAB_SCARECROW_BLIND_P` | `0.15` | Пугало: «сено в лицо» — ослепление | :403 |
| `FIRE_LAB_APPLE_STUN_P` | `0.1` | Дитя Яблони: «яблочко» — оглушение | :404 |
| `FIRE_LAB_CROW_BLIND_P` | `0.15` | Ворон: ослепление (как сова) | :405 |
| `FIRE_LAB_HUB_SLOW_P` | `0.25` |  | :406 |
| `FIRE_LAB_HUB_SLOW_ROUNDS` | `3` |  | :407 |
| `FIRE_LAB_HUB_PLAYER_DODGE_PENALTY` | `35` |  | :408 |
| `FIRE_LAB_HUB_ENEMY_DODGE_BONUS` | `10` |  | :409 |
| `FIRE_LAB_BOSS_BURN_P` | `0.25` | Босс «Мистер Тыква»: поджиг игрока | :410 |
| `FIRE_LAB_BOSS_BURN_DMG` | `2` | −HP/ход | :411 |
| `FIRE_LAB_BOSS_BURN_ROUNDS` | `3` |  | :412 |
| `FIRE_LAB_BOSS_MAX` | `2` | максимум встреч с боссом за заход | :413 |
| `FIRE_LAB_ROOMS_MAX` | `25` | после 25 комнат-развилок выход автоматом | :414 |
| `FIRE_LAB_TIER_MAX` | `10` | кап усилений | :417 |
| `FIRE_LAB_TIER_HP_STEP` | `2` | +HP всем врагам за тир (1–4) | :418 |
| `FIRE_LAB_TIER_HP_LAST` | `8` | 5-й тир: разово +8 (итого +16) | :419 |
| `FIRE_LAB_TIER_HP_STEP_MID` | `4` | +HP всем врагам за тир (6–9) | :420 |
| `FIRE_LAB_TIER_HP_10` | `16` | 10-й тир: разово +16 | :421 |
| `FIRE_LAB_TIER_LOOT_STEP` | `0.02` | лут ×(1+2%) за тир (1–4, 6–9) | :422 |
| `FIRE_LAB_RARE_MIN_RARITY` | `3` | редкий лут = предмет с полем редкости >= 3 («Редкий» и выше) | :423 |
| `FIRE_LAB_RARE_TIER_BONUS` | `0.014` | редкий лут: +1.4 п.п. шанса за каждый тир (в долях) | :424 |
| `FIRE_LAB_TIER_LOOT_LAST` | `0.1` | 5-й и 10-й тиры: ×(1+10%) | :425 |
| `FIRE_LAB_WELL_MAX` | `3` | максимум посещений колодца за заход | :428 |
| `FIRE_LAB_TREE_MAX` | `1` | древо — раз за заход | :429 |
| `FIRE_LAB_ROOM_WEIGHTS` | `{(False, True): (('tree', 9), ('well', 6), ('enemy', 60)), (False, False): (('enemy', 65),), (True, True): (('tree', 9), ('well', 6), ('boss', 32), ('enemy', 41)), (True, False): (('boss', 32), ('e…` |  | :433 |
| `FIRE_TREE_DMG_BONUS_PCT` | `15` | +15% урона | :442 |
| `FIRE_TREE_REGEN_HP` | `1` | +1 HP после каждого удара игрока | :443 |
| `FIRE_LAB_PATTERN_WELL` | `('L', 'L', 'S', 'S')` | ЛЛПП → Колодец (до 3) | :447 |
| `FIRE_LAB_PATTERN_TREE` | `('L', 'L', 'S', 'S', 'R', 'R')` | ЛЛППНН → Древо Огня (1) | :448 |
| `FIRE_LAB_WELL_FISH_TRIES` | `6` | попыток рыбалки за один визит в Колодец | :451 |
| `FIRE_LAB_WELL_HEAL` | `50` | колодец: фиксированное лечение за визит, HP | :452 |
| `FIRE_LAB_WELL_AP` | `10` | колодец: восстановление ОД за визит (не выше максимума) | :453 |
| `FIRE_SET_REGEN_HP` | `1` | сет праздничной одежды+оружия: регенерация за ход в Лабиринте | :454 |
| `FIRE_EXCHANGE_ENABLED` | `True` |  | :457 |
| `FIRE_EXCHANGE_OFFERS` | `((FIRE_LAB_HAY_NAME, 3, FIRE_LAB_PIE_NAME, 1), (FIRE_LAB_BRANCH_NAME, 3, FIRE_LAB_CANDY_NAME, 1), (((FIRE_LAB_HAY_NAME, 15), (FIRE_LAB_BRANCH_NAME, 15)), 'Рецепт: Леденец из ягод', 1))` |  | :458 |
| `FIRE_LAB_FISH_DELAY` | `(7, 15)` | колодец: поклёвка через N секунд (как на озере) | :466 |
| `FIRE_LAB_NOBAIT_FIND_P` | `0.12` | колодец без наживки: шанс поднять что-то со дна (%/100) | :467 |
| `FIRE_LAB_NOBAIT_FIND` | `((FIRE_WIRE_NAME, 35), (FIRE_LAB_HAY_NAME, 65))` | что поднимается без наживки (вес) | :468 |
| `FIRE_LAB_FISH_OSETR_NAME` | `'Спектральная Латимерия'` | рыба 1 (rarity 2) | :473 |
| `FIRE_LAB_FISH_SOUL_NAME` | `'Скелетная Арована'` | рыба 2 (rarity 3) | :474 |
| `FIRE_LAB_FISH_CARP_NAME` | `'Пылающая Душа'` | рыба 3 (rarity 4, редкая) | :475 |
| `FIRE_LAB_FISH_TABLE` | `((FIRE_LAB_FISH_OSETR_NAME, 60), (FIRE_LAB_FISH_SOUL_NAME, 25), (FIRE_LAB_FISH_CARP_NAME, 15))` | взвешенный выбор улова | :476 |
| `FIRE_FISHER_ACH_KEY` | `'fire_fisher'` |  | :482 |
| `FIRE_FISHER_THRESHOLD` | `3` |  | :483 |
| `FIRE_FISHER_REWARD_NM` | `150` |  | :484 |
| `FIRE_LAB_PIE_HEAL` | `15` |  | :486 |
| `FIRE_LAB_CANDY_HEAL` | `12` |  | :487 |
| `FIRE_PUMPKIN_NAME` | `'Тыква'` | плод; ингредиент пирога | :491 |
| `FIRE_SUGAR_NAME` | `'Сахар'` | ингредиент пирога | :492 |
| `FIRE_KEYS_DMG` | `2` |  | :493 |
| `FIRE_KEYS_BLEED_P` | `15` |  | :494 |
| `FIRE_KEYS_BLEED_DMG` | `2` |  | :495 |
| `FIRE_CROWN_HEAL_BONUS_PCT` | `25` |  | :496 |
| `FIRE_CLOAK_DODGE` | `5` |  | :497 |
| `FIRE_GLOVES_DODGE` | `3` |  | :498 |
| `FIRE_CANE_NAME` | `'Обжигающая трость'` | оружие: удар 3, поджог 20% | :499 |
| `FIRE_CANE_DMG` | `3` |  | :500 |
| `FIRE_CANE_BURN_P` | `20` |  | :501 |
| `FIRE_CANE_BURN_DMG` | `2` |  | :502 |
| `FIRE_CANE_BURN_ROUNDS` | `3` |  | :503 |
| `FIRE_LANTERN_NAME` | `'Лампа Круговорота'` | награда за «Чтящего Предков» (Ф4б) | :504 |
| `FIRE_MUSHROOM_NAME` | `'Огненный гриб'` | гриб леса; только пожертвование | :507 |
| `FIRE_BERRY_NAME` | `'Горсть Пылающих ягод'` | ягода леса (прогалина); только пожертвование | :508 |
| `FIRE_ORE_NAME` | `'Пламенная руда'` | добыча шахты; только пожертвование | :509 |
| `FIRE_ORE_CHANCE` | `15` | % за один удар киркой | :510 |
| `FIRE_TALISMAN_NAME` | `'Талисман памяти'` | награда за полное пожертвование: +1 регенерация за ход | :511 |
| `FIRE_TALISMAN_REGEN` | `1` |  | :512 |
| `FIRE_SPOILED_FOOD_NAME` | `'Испорченная еда'` | один предмет для любой испорченной съедобной еды | :513 |
| `FIRE_TREE_DONATION` | `((FIRE_MUSHROOM_NAME, 2), (FIRE_BERRY_NAME, 2), (FIRE_ORE_NAME, 1))` |  | :515 |
| `FIRE_DONATION_ONLY` | `(FIRE_MUSHROOM_NAME, FIRE_BERRY_NAME, FIRE_ORE_NAME)` |  | :521 |
| `FIRE_AMBER_NAME` | `'Пламя Памяти'` | янтарь из Лампы (Ф4б), продам 100 НМ | :522 |
| `FIRE_LANTERN_MEDIT_AP` | `20` | 🪔 медитация раз в сутки | :523 |
| `FIRE_LANTERN_AMBER_DAYS` | `7` | янтарь раз в N суток | :524 |
| `FIRE_PREDKI_NAME` | `'Предания предков'` |  | :527 |
| `FIRE_PREDKI_HEAL` | `60` | +60 HP в бою | :528 |
| `FIRE_PREDKI_REGEN` | `50` | регенерация: 50% от лечения | :529 |
| `FIRE_PREDKI_REGEN_TURNS` | `4` | разлитая на 4 хода (нестандарт!) | :530 |
| `FIRE_PREDKI_DODGE_PCT` | `5` | суточный баф: уворот +5% | :531 |
| `FIRE_PREDKI_DODGE_HOURS` | `24` | длительность бафа (не продлевается) | :532 |
| `CLAN_BUILDING_TYPES` | `{'house': {'name': 'Дом Клана', 'slots': 2, 'max_level': 2, 'days': 2, 'price_nm': 3000, 'required': {'Доска': 60, 'Бревна': 20, 'Железная руда': 15}}, 'manor': {'name': 'Клановое поместье', 'slots…` |  | :534 |
| `CLAN_BUILDING_NO_RESOURCES_MULT` | `2` |  | :549 |
| `CLAN_EXPANSION_TYPES` | `('kitchen', 'workbench', 'shower', 'garden', 'library', 'shop', 'tree')` |  | :551 |
| `CLAN_EXPANSION_INFO` | `{'kitchen': {'name': 'Кухня', 'icon': '🍳', 'desc': 'Готовка по выученным рецептам; уровень задаёт доступные блюда.'}, 'workbench': {'name': 'Крафтовый стол', 'icon': '🛠', 'desc': 'Крафт снаряжения …` |  | :553 |
| `FIRE_TREE_CLAN_MEDIT_AP` | `20` | 🧘 медитация у Древа (в доп. к домашней) | :577 |
| `FIRE_TREE_CLAN_ESSENCE_NAME` | `'Эссенция Памяти'` |  | :578 |
| `FIRE_TREE_CLAN_ESSENCE_DAYS` | `30` | раз в 30 дней (от установки/сбора) | :579 |
| `FIRE_TREE_CLAN_ESSENCE_SELL` | `500` | продажа кристалла на скупке | :580 |
| `CLAN_EXPANSION_UPGRADE` | `{2: {'nm': 1500, 'required': {'Доска': 20, 'Железная руда': 10}}, 3: {'nm': 4000, 'required': {'Доска': 50, 'Железная руда': 30}}, 4: {'nm': 9000, 'required': {'Доска': 100, 'Железная руда': 60}}}` |  | :582 |
| `CLAN_SHOWER_AP_BY_LEVEL` | `{1: 25, 2: 50, 3: 75, 4: 100}` |  | :590 |
| `CLAN_SHOWER_SOBER_MINUTES` | `{1: 60, 2: 120, 3: 180, 4: 240}` |  | :591 |
| `CLAN_GARDEN_PLOTS` | `{1: 2, 2: 3, 3: 4, 4: 6}` |  | :593 |
| `CLAN_SHOP_DAILY_LIMIT` | `3` |  | :594 |
| `CLAN_SHOP_DISCOUNT` | `10` |  | :595 |
| `BOT_TOKEN` | `os.getenv('BOT_TOKEN')` |  | :597 |
| `ADMIN_IDS` | `[int(x) for x in os.getenv('ADMIN_IDS', '').split(',') if x.strip()]` |  | :598 |
| `_news_raw` | `os.getenv('NEWS_CHAT_ID', '').strip()` |  | :601 |
| `NEWS_CHAT_ID` | `int(_news_raw) if _news_raw.lstrip('-').isdigit() else None` |  | :602 |
| `DB_PATH` | `os.getenv('DATABASE_PATH', 'database/nordmark.db')` |  | :605 |
| `FSM_STORAGE_PATH` | `os.getenv('FSM_STORAGE_PATH', '').strip() or os.path.join(os.path.dirname(os.path.abspath(DB_PATH)), 'fsm')` |  | :614 |
| `REPORT_DAY_START_MINUTE` | `0` |  | :624 |
| `RANKS` | `[('Рекрут', 0), ('Рядовой', 100), ('Ефрейтор', 350), ('Капрал', 500), ('Сержант', 850), ('Старший Сержант', 1500), ('Лейтенант', 2500), ('Старший Лейтенант', 4040), ('Капитан', 6000), ('Майор', 850…` |  | :626 |
| `MAX_SELF_RANK_TROOPS` | `4040` |  | :647 |
| `ACTIVITY_XP_DAILY_CAP` | `50` |  | :652 |
| `ACTIVITY_XP_LIGHT_CUTOFF_RANK` | `'Старший Сержант'` |  | :655 |
| `ACTIVITY_XP_MINE_ORE` | `4` | удачный удар киркой (руда, огненная руда) до Старшего Сержанта | :656 |
| `ACTIVITY_XP_MINE_ORE_SENIOR` | `2` | то же с Старшего Сержанта и выше | :657 |
| `ACTIVITY_XP_LOGGING_WOOD` | `4` | удачная рубка (бревно) до Старшего Сержанта, сильное | :658 |
| `ACTIVITY_XP_LOGGING_WOOD_SENIOR` | `2` | то же с Старшего Сержанта и выше | :659 |
| `ACTIVITY_XP_FOREST_FIND` | `1` | найденный гриб или ягода, лёгкое | :660 |
| `ACTIVITY_XP_FISH_CATCH` | `1` | удачная поклёвка в озере и водохранилище, лёгкое | :661 |
| `ACTIVITY_XP_DUNGEON_ENEMY` | `1` | обычный враг в подземелье, сильное | :662 |
| `ACTIVITY_XP_DUNGEON_BOSS` | `2` | капитан или король в подземелье, сильное | :663 |
| `ACTIVITY_XP_BEASTS` | `{'boar': (1, False), 'bear': (2, False), 'mollusk': (1, True), 'bat': (1, True), 'snake': (1, True), 'owl': (1, True)}` |  | :667 |
| `AUTO_RANK_NAMES` | `('Рекрут', 'Рядовой', 'Ефрейтор', 'Капрал', 'Сержант', 'Старший Сержант', 'Лейтенант', 'Старший Лейтенант')` |  | :677 |
| `AWARD_MAX_SHOP_DISCOUNT` | `40` |  | :684 |
| `AWARD_MIN_REPORT_TAX` | `5` |  | :685 |
| `REPORT_TAX_MIN_PERCENT` | `5` |  | :687 |
| `PASSPORT_CATEGORY` | `'documents'` |  | :693 |
| `RANK_STATUS_TAGS` | `{'Ефрейтор': 'pilot2', 'Старший Сержант': 'pilot1', 'Старший Лейтенант': 'veteran', 'Майор': 'master_pilot', 'Полковник': 'ace'}` |  | :695 |
| `LEGIONER_ACCESS_CAP_ORDER` | `5` |  | :708 |
| `RANK_DAMAGE_TIERS` | `{'ace': (4, 8), 'master_pilot': (3, 5), 'veteran': (2, 4), 'pilot1': (1, 3), 'pilot2': (1, 2), 'recruit': (1, 1), 'tourist': (0, 1)}` |  | :714 |
| `RANK_CRIT_CHANCE` | `{'ace': 7.5, 'master_pilot': 6.0, 'veteran': 4.5, 'pilot1': 3.0, 'pilot2': 1.5, 'recruit': 0.0, 'tourist': 0.0}` |  | :732 |
| `PILOT_CRIT_MULT` | `1.4` |  | :746 |
| `PILOT_NO_WEAPON_DMG` | `(1, 1)` |  | :749 |
| `DUEL_ZONE_LABELS` | `{'head': 'Голова', 'body': 'Тело', 'hands': 'Руки', 'legs': 'Ноги'}` |  | :756 |
| `DUEL_ZONE_EMOJI` | `{'head': '🧠', 'body': '🫀', 'hands': '✊', 'legs': '🦵'}` |  | :762 |
| `DUEL_AP_COST` | `15` | списывается с обоих при старте боя | :768 |
| `DUEL_RATING_WIN` | `2` | рейтинг за победу | :769 |
| `DUEL_RATING_LOSS` | `-3` | рейтинг за поражение | :770 |
| `DUEL_RATING_DRAW` | `0` | рейтинг за ничью | :771 |
| `DUEL_RATING_FORFEIT` | `-1` | рейтинг тому, кто покинул бой («Покинуть дуэль») | :772 |
| `DUEL_RATING_FORFEIT_WIN` | `1` | рейтинг сопернику, если противник покинул бой (меньше чистой победы) | :773 |
| `DUEL_MIN_DAMAGE` | `1` | минимум урона за попавший (не уклонённый) удар | :774 |
| `DUEL_GUARD_REDUCTION` | `0.5` | доля урона, остающаяся при угаданной зоне защиты | :775 |
| `DUEL_HEAL_BETWEEN` | `0` | восстановление HP между раундами (пока нет) | :776 |
| `DUEL_CHALLENGE_TIMEOUT_SEC` | `120` | сколько живёт неотвеченный вызов | :777 |
| `DUEL_STALE_SEC` | `1800` | зависшая дуэль авто-завершается как void | :778 |
| `DUEL_GLOVES_NAME` | `'Дуэльные перчатки'` |  | :779 |
| `DUEL_GLOVES_DAMAGE` | `7` |  | :780 |
| `DUEL_GLOVES_PRICE` | `200` |  | :781 |
| `DUEL_GLOVES_SELL` | `100` |  | :782 |
| `DUEL_CLUB_CARD_NAME` | `'Клубная карта «Дом Дуэлей»'` |  | :783 |
| `DUEL_CLUB_CARD_PRICE` | `150` |  | :784 |
| `DUEL_CLUB_CARD_SELL` | `75` |  | :785 |
| `DUEL_CLUB_CARD_DAYS` | `30` |  | :786 |
| `DUEL_ACCESS_TAG` | `'pilot2'` |  | :789 |
| `RARITY_LEVELS` | `{1: 'Обычный', 2: 'Качественный', 3: 'Редкий', 4: 'Шедевр', 5: 'Легендарный'}` |  | :791 |
| `SALE_CONFIRM_MIN_RARITY` | `3` |  | :800 |
| `RARITY_EMOJI` | `{1: '⬜', 2: '🟩', 3: '🟦', 4: '🟪', 5: '🟧'}` |  | :802 |
| `ITEM_CATEGORIES` | `{'documents': 'Документы', 'weapon': 'Оружие', 'consumable': 'Расходники', 'building': 'Недвижимость', 'housing': 'Жильё', 'furniture': 'Мебель и расширения', 'seeds': 'Семена', 'equipment': 'Одежд…` |  | :810 |
| `MARKET_LICENSE_SLOTS` | `2` | доп. слоты при активной лицензии | :835 |
| `MARKET_LICENSE_DAYS` | `30` | срок действия лицензии (дней) | :836 |
| `MARKET_LICENSE_PRICE` | `500` | цена лицензии в НМ | :837 |
| `DUNGEON_HEAL_HARD_LIMIT` | `10` | после этого — ×1/2 | :854 |
| `DUNGEON_HEAL_SOFT_MULT` | `2 / 3` |  | :855 |
| `DUNGEON_HEAL_HARD_MULT` | `1 / 2` |  | :856 |
| `ESCAPE_HP_BONUS` | `20` |  | :871 |
| `DUNGEON_SMOKE_ESCAPE` | `95` |  | :872 |
| `DUNGEON_SMOKE_MAX` | `2` |  | :873 |
| `DUNGEON_ESCAPE_DRUNK_MULT` | `0.5` |  | :876 |
| `AP_MAX` | `150` |  | :878 |
| `AP_DAILY_RECOVERY` | `100` |  | :879 |
| `AP_BONUS_FROM_CONSUMABLE` | `50` |  | :880 |
| `AP_DAILY_RESTORE_LIMIT` | `150` |  | :885 |
| `AP_EXHAUSTED_MINUTES` | `2880` | 2 суток | :886 |
| `AP_EXHAUSTED_DAILY_RECOVERY` | `75` | суточное восстановление в «истощении» | :887 |
| `AP_EXHAUSTED_MAX_AP` | `90` | максимум ОД в «истощении» | :888 |
| `FIRE_LANTERN_EXHAUST_REDUCE_PCT` | `50` |  | :890 |
| `SEAWEED_DAILY_LIMIT` | `6` |  | :893 |
| `DIGESTIVE_UPSET_MINUTES` | `1440` | 24 часа | :894 |
| `ALCOHOL_WEAK_DRUNK_LIMIT` | `3` |  | :899 |
| `ALCOHOL_WEAK_VERY_DRUNK_LIMIT` | `6` |  | :900 |
| `ALCOHOL_STRONG_DRUNK_LIMIT` | `1` |  | :902 |
| `ALCOHOL_STRONG_VERY_DRUNK_LIMIT` | `2` |  | :903 |
| `DRUNK_MINUTES` | `60` |  | :904 |
| `VERY_DRUNK_MINUTES` | `360` | 6 часов | :905 |
| `DRINK_EFFECT_LABELS` | `{'alcohol_weak': '🍺 Слабоалкогольный: 3 шт/сутки — «пьян», 6 — «очень пьян»', 'alcohol_strong': '🥃 Крепкий алкоголь: 1 шт — «пьян», 2 — «очень пьян»', 'indigestion': '🤢 Вызывает «несварение» на сут…` |  | :908 |
| `SPECIAL_DEPT_CODE_MIN_LEN` | `4` |  | :919 |
| `SPECIAL_DEPT_CODE_MAX_LEN` | `8` |  | :920 |
| `SPECIAL_DEPT_ATTEMPTS_LIMIT` | `3` | ошибок кода подряд | :921 |
| `SPECIAL_DEPT_BLOCK_MINUTES` | `1440` | бан на 24 часа после 3 ошибок | :922 |
| `FISH_AP_COST` | `3` | стоимость одного заброса удочки | :925 |
| `FISH_BAIT_SEAWEED_CHANCE` | `8` |  | :928 |
| `RESERVOIR_AP_COST` | `5` |  | :933 |
| `FISH_WEIGHTS` | `[{'key': 'small', 'label': 'Мелкая', 'mult': 1.0, 'chance': 40}, {'key': 'medium', 'label': 'Средняя', 'mult': 1.15, 'chance': 40}, {'key': 'large', 'label': 'Большая', 'mult': 1.25, 'chance': 20}]` |  | :938 |
| `COOKED_DISH_SHELF_DAYS` | `10` |  | :946 |
| `RAW_FOOD_SHELF_DAYS` | `4` |  | :947 |
| `COOKED_NON_FOOD` | `('Малая настойка здоровья', 'Улучшенная настойка здоровья', 'Энергетик', 'Бутылочка с ядом', 'Пиво "Мерцание Севера"')` |  | :948 |
| `FISH_UNIT_MULT` | `1.15` |  | :951 |
| `FISH_TREASURY_SALE_MULT` | `0.35` |  | :955 |
| `FISH_TREASURY_DAILY_LIMIT` | `500` |  | :961 |
| `MEAT_TREASURY_DAILY_LIMIT` | `300` |  | :964 |
| `SUBPRODUCT_TREASURY_DAILY_LIMIT` | `300` |  | :965 |
| `DISH_TREASURY_DAILY_LIMIT` | `400` |  | :966 |
| `FOREST_AP_COST` | `4` | запасной цена поиска, если у зоны нет ap_cost в БД | :969 |
| `FOREST_WINTER_AP_SURCHARGE` | `1` | зимой (сезон winter) каждая активность в лесу дороже на 1 ОД | :970 |
| `FOREST_RESULT_DELAY` | `(5, 10)` | результат поиска через 5–10 секунд | :973 |
| `FOREST_SOLD_DAILY_LIMIT` | `250` |  | :978 |
| `FOREST_ALLOW_TOURISTS` | `False` |  | :983 |
| `FOREST_BOAR_PITY_TARGET` | `12` |  | :986 |
| `FOREST_BOAR_CHANCE` | `4.0` |  | :990 |
| `CALLSIGN_PRICE` | `500` |  | :992 |
| `PILOT_BASE_HP` | `100` |  | :994 |
| `FOREST_BOAR_HP` | `40` |  | :999 |
| `FOREST_BOAR_DMG` | `(4, 7)` |  | :1000 |
| `FOREST_BOAR_DODGE` | `15` |  | :1001 |
| `FOREST_BOAR_LOSS_AP` | `10` |  | :1003 |
| `FOREST_BOAR_LOOT` | `[('Мясо кабана', 50), ('Шкура кабана', 20), ('Клык кабана', 10), ('', 20)]` |  | :1005 |
| `FOREST_WHITE_WOLF_HP` | `120` |  | :1017 |
| `FOREST_WHITE_WOLF_DMG` | `(7, 12)` |  | :1018 |
| `FOREST_WHITE_WOLF_DODGE` | `20` |  | :1019 |
| `FOREST_WHITE_WOLF_LOSS_AP` | `15` |  | :1021 |
| `FOREST_WHITE_WOLF_CHANCE` | `2.0` |  | :1022 |
| `FOREST_WHITE_WOLF_PITY_TARGET` | `36` |  | :1025 |
| `FOREST_WHITE_WOLF_BLEED_CHANCE` | `30` |  | :1027 |
| `FOREST_WHITE_WOLF_BLEED_DMG` | `3` |  | :1028 |
| `FOREST_WHITE_WOLF_AUTOWIN_HP` | `20` |  | :1030 |
| `FOREST_WHITE_WOLF_SMALL_BLESSING` | `'внимание севера'` |  | :1032 |
| `FOREST_WHITE_WOLF_BIG_BLESSING` | `'благословение севера'` |  | :1033 |
| `FOREST_BOAR_SEED` | `{'key': 'boar', 'spot': 'forest', 'name': 'Дикий кабан', 'hp': FOREST_BOAR_HP, 'dmg_min': FOREST_BOAR_DMG[0], 'dmg_max': FOREST_BOAR_DMG[1], 'dodge': FOREST_BOAR_DODGE, 'loss_ap': FOREST_BOAR_LOSS_…` |  | :1040 |
| `FOREST_WHITE_WOLF_SEED` | `{'key': 'white_wolf', 'spot': 'forest', 'name': 'Белый Волк Севера', 'hp': FOREST_WHITE_WOLF_HP, 'dmg_min': FOREST_WHITE_WOLF_DMG[0], 'dmg_max': FOREST_WHITE_WOLF_DMG[1], 'dodge': FOREST_WHITE_WOLF…` |  | :1065 |
| `FOREST_BERRY_BLUEBERRY` | `'Горсть черники'` |  | :1093 |
| `FOREST_BERRY_RASPBERRY` | `'Горсть малины'` |  | :1094 |
| `FOREST_BERRY_STRAWBERRY` | `'Горсть земляники'` |  | :1095 |
| `FOREST_BEAR_SKIN_NAME` | `'Шкура медведя'` |  | :1096 |
| `FOREST_BEAR_MEAT_NAME` | `'Мясо медведя'` |  | :1097 |
| `FOREST_BEAR_LOOT` | `((FOREST_BEAR_MEAT_NAME, 30), (FOREST_BEAR_SKIN_NAME, 50))` |  | :1099 |
| `FOREST_BERRY_TABLE` | `{'glade': ((FOREST_BERRY_BLUEBERRY, 50),), 'clearing': ((FOREST_BERRY_BLUEBERRY, 40), (FOREST_BERRY_RASPBERRY, 25), (FOREST_BERRY_STRAWBERRY, 20), ('bear', 5), (FIRE_BERRY_NAME, 10))}` |  | :1102 |
| `FOREST_BEAR_SEED` | `{'key': 'bear', 'spot': 'forest', 'name': 'Медведь', 'hp': round(FOREST_BOAR_HP * 1.5), 'dmg_min': round(FOREST_BOAR_DMG[0] * 1.5), 'dmg_max': round(FOREST_BOAR_DMG[1] * 1.5), 'dodge': FOREST_BOAR_…` |  | :1109 |
| `CLAN_CAPE_NAME` | `'Клановая накидка'` |  | :1131 |
| `CLAN_CAPE_DODGE` | `2` | +% уклонения, пока накидка надета | :1132 |
| `MOLLUSK_SEED` | `{'key': 'mollusk', 'spot': 'reservoir', 'name': 'Мутировавший моллюск', 'hp': 24, 'dmg_min': 5, 'dmg_max': 9, 'dodge': 20, 'loss_ap': 12, 'chance': 4, 'pity_target': 0, 'reward_nm': 0, 'photo_key':…` |  | :1135 |
| `MOLLUSK_ITEM_SEEDS` | `[('Мясо моллюска', 'Плотное мясо мутировавшего моллюска. В сыром виде есть нельзя — прожарь на кухне.', 120, 60, 2, 'resource', 0), ('Жемчужина', 'Редчайшая жемчужина из раковины мутировавшего молл…` |  | :1158 |
| `MOLLUSK_ENEMY_DROPS` | `('Мясо моллюска', 'Жемчужина')` |  | :1170 |
| `MINE_AP_COST` | `12` | стоимость одной попытки добычи | :1179 |
| `MINE_BASE_CHANCE` | `60` | базовый шанс успеха без бонуса кирки (PLAN:432) | :1180 |
| `MINE_PICKAXE_BONUS_BY_RANK` | `(5, 10, 20, 30)` |  | :1182 |
| `MINE_CHANCE_CAP` | `90` | потолок шанса успеха | :1183 |
| `MINE_RESULT_DELAY` | `(7, 15)` | результат добычи через 7–15 секунд | :1184 |
| `MINE_REQUIRED_STATUS` | `'pilot2'` | вход в копь — с «Пилота 2 класса» | :1185 |
| `MINE_GEM_CAP` | `1` | из самоцветов за бой выпадает не больше одного | :1186 |
| `MINE_PICKAXE_NAME` | `'Кирка'` |  | :1187 |
| `MINE_PICKAXE2_NAME` | `'Кирка второго ранга'` |  | :1189 |
| `MINE_PICKAXE2_ACH_LEVEL` | `2` |  | :1190 |
| `MINE_ORE_NAME` | `'Железная руда'` |  | :1191 |
| `MINE_LEVEL2_ORE_TARGET` | `1000` |  | :1193 |
| `MINE_COAL_NAME` | `'Уголь'` |  | :1196 |
| `MINE_SALT_ORE_NAME` | `'Солевая руда'` |  | :1197 |
| `SALT_ITEM_NAME` | `'Соль'` |  | :1199 |
| `SALT_PACKS_PER_ORE` | `3` |  | :1200 |
| `STATE_CONTRACT_XP_REWARD` | `10` |  | :1202 |
| `MINE_DOLOMITE_NAME` | `'Доломит'` |  | :1203 |
| `MINE_PYRITE_NAME` | `'Пирит'` |  | :1204 |
| `MINE_ORE_WEIGHTS_BY_RANK` | `{1: {MINE_COAL_NAME: 26, MINE_ORE_NAME: 17, MINE_SALT_ORE_NAME: 12, MINE_DOLOMITE_NAME: 7, MINE_PYRITE_NAME: 3}, 2: {MINE_COAL_NAME: 20, MINE_ORE_NAME: 16, MINE_SALT_ORE_NAME: 18, MINE_DOLOMITE_NAM…` |  | :1205 |
| `MINE_MARKET_ORES` | `(MINE_ORE_NAME, MINE_COAL_NAME, MINE_SALT_ORE_NAME, MINE_DOLOMITE_NAME, MINE_PYRITE_NAME)` |  | :1213 |
| `MARKET_PACK_SIZES` | `{MINE_ORE_NAME: 5, MINE_COAL_NAME: 5, MINE_SALT_ORE_NAME: 5, MINE_DOLOMITE_NAME: 5, MINE_PYRITE_NAME: 5}` |  | :1215 |
| `MINE_BAT_KEY` | `'bat'` |  | :1219 |
| `MINE_BAT_SPOT` | `'iron'` |  | :1220 |
| `MINE_BAT_CHANCE` | `7.0` |  | :1221 |
| `MINE_BAT_PITY_TARGET` | `12` |  | :1222 |
| `MINE_BAT_SEED` | `{'key': MINE_BAT_KEY, 'spot': MINE_BAT_SPOT, 'name': 'Летучая мышь', 'hp': 22, 'dmg_min': 3, 'dmg_max': 7, 'dodge': 35, 'loss_ap': 15, 'chance': MINE_BAT_CHANCE, 'pity_target': MINE_BAT_PITY_TARGET…` |  | :1227 |
| `MINE_WORM_KEY` | `'worm'` |  | :1253 |
| `MINE_WORM_SPOT` | `'deep'` |  | :1254 |
| `MINE_WORM_CHANCE` | `8.0` |  | :1255 |
| `MINE_WORM_SEED` | `{'key': MINE_WORM_KEY, 'spot': MINE_WORM_SPOT, 'name': 'Червь', 'hp': 44, 'dmg_min': 6, 'dmg_max': 14, 'dodge': 0, 'armor': 2, 'loss_ap': 20, 'chance': MINE_WORM_CHANCE, 'pity_target': 0, 'reward_n…` |  | :1256 |
| `MINE_L3_ORE_TARGET` | `6000` | руды второго уровня, которые откроют третий уровень (стартовое значение) | :1283 |
| `MINE_ITEM_SEEDS` | `[(MINE_PICKAXE2_NAME, 'Кирка второго ранга: закалённое полотно и удобная рукоять. Порода поддаётся заметно легче, а на втором уровне попытка стоит на 1 ОД меньше.', 450, 225, 2, 'mining', 0), (MINE…` |  | :1288 |
| `MINE_SHOP_ITEMS` | `(MINE_PICKAXE_NAME, MINE_PICKAXE2_NAME)` |  | :1325 |
| `MINE_L2_ORE_WEIGHTS` | `{'Жильный кварц': 32, 'Бокситы': 24, 'Марганцевая руда': 12, 'Хромит': 8, 'Медно-никелевая руда': 3, 'Самородный кобальт': 1}` |  | :1331 |
| `MINE_L2_ITEM_SEEDS` | `[('Жильный кварц', 'Жильный кварц из глубоких штолен: чистый, нужен для электроники. Плавится с углем.', 50, 25, 2, 'resource', 0), ('Бокситы', 'Бокситовая руда: дешёвая и частая. Сама по себе почт…` |  | :1341 |
| `MINE_L2_ORE_NAMES` | `tuple((seed[0] for seed in MINE_L2_ITEM_SEEDS))` |  | :1356 |
| `MINE_ALL_ORE_NAMES` | `(MINE_ORE_NAME, MINE_COAL_NAME, MINE_SALT_ORE_NAME, MINE_DOLOMITE_NAME, MINE_PYRITE_NAME) + MINE_L2_ORE_NAMES` |  | :1357 |
| `MINE_ENEMY_DROPS` | `('Изумруд', 'Рубин', 'Сапфир')` |  | :1361 |
| `ON_HIT_EFFECTS` | `{'bleed': {'emoji': '🩸', 'title': 'Кровотечение', 'until_battle_end': True, 'params': (('chance', 'Шанс наложить, %', 'percent'), ('dmg', 'Урон, HP за ход', 'int')), 'hint': 'Раны сочатся кровью ка…` |  | :1370 |
| `ON_HIT_KIND_ORDER` | `('bleed', 'poison', 'frostbite', 'state', 'lifesteal', 'armor_pierce')` |  | :1434 |
| `ON_HIT_STATE_ROUNDS` | `{'оглушён': 3, 'ослеплён': 4}` |  | :1436 |
| `CLAN_ROLES` | `{'leader': '👑 Глава клана', 'seneschal': '🛡 Сенешаль клана', 'banner': '🚩 Знаменосец клана', 'elder': '⭐ Старшина', 'member': '▪️ Пилот клана'}` |  | :1442 |
| `CLAN_ROLE_ORDER` | `('leader', 'seneschal', 'banner', 'elder', 'member')` |  | :1449 |
| `LOGGING_AP_COST` | `12` | стоимость одной попытки рубки | :1455 |
| `LOGGING_BASE_CHANCE` | `35` | базовый шанс успеха без бонуса топора | :1456 |
| `LOGGING_AXE_BONUS_PER_RANK` | `15` | надбавка к шансу за ступень топора | :1457 |
| `LOGGING_CHANCE_CAP` | `90` | потолок шанса успеха | :1458 |
| `GATHER_BAG_SIZE` | `100` |  | :1461 |
| `LOGGING_AXE_SLIP_CHANCE` | `2` | шанс, что топор отскочит пилоту в плечо, % (целое — карточка мешка) | :1462 |
| `ARM_HURT_ATTEMPTS` | `3` |  | :1464 |
| `ARM_HURT_AP` | `3` |  | :1465 |
| `ICE_COAT_RESOURCE_AP` | `1` |  | :1468 |
| `LOGGING_RESULT_DELAY` | `(7, 15)` | результат рубки через 7–15 секунд | :1469 |
| `LOGGING_AXE_NAME` | `'Топор'` |  | :1470 |
| `LOGGING_WOOD_NAME` | `'Бревна'` |  | :1471 |
| `LOGGING_PLANK_NAME` | `'Доска'` |  | :1477 |
| `LOGGING_FIREWOOD_NAME` | `'Пак дров'` |  | :1478 |
| `LOGGING_PLANK_YIELD` | `3` | досок из одного бревна | :1479 |
| `LOGGING_PLANK_FEE` | `15` | НМ за распил одного бревна (в казну) | :1480 |
| `LOGGING_FIREWOOD_YIELD` | `3` | паков дров из одного бревна | :1481 |
| `LOGGING_FIREWOOD_AP_COST` | `4` | ОД за рубку дров из одного бревна | :1482 |
| `ARTEL_QUEST_REP_MIN` | `50` | очков репутации артели, с которых открыто задание | :1486 |
| `ARTEL_QUEST_COST` | `(('Грибные кубики', 20), ('Бутылка чистой воды', 3), ('Соль', 1))` |  | :1487 |
| `ARTEL_SOUP_NAME` | `'Грибная похлёбка'` | блюдо; свиток его рецепта выдаётся за сдачу задания | :1488 |
| `AXE_QUEST_REP_MIN` | `300` |  | :1491 |
| `AXE_QUEST_COST` | `(('Жильный кварц', 2), ('Уголь', 2), ('Железная руда', 2), ('Пак дров', 1))` |  | :1492 |
| `AXE_MASTER_NAME` | `'Топор Мастера Лесоруба'` |  | :1493 |
| `AXE_MASTER_AP_BONUS` | `1` |  | :1494 |
| `ARTEL_SOUP_ATTEMPTS` | `10` | попыток рубки деревьев с бафом после еды | :1495 |
| `ARTEL_SOUP_AP_BONUS` | `2` | −ОД за попытку рубки деревьев во время баффа | :1496 |
| `LOGGING_SNAKE_KEY` | `'snake'` |  | :1500 |
| `LOGGING_OWL_KEY` | `'owl'` |  | :1501 |
| `LOGGING_SPOT` | `'logging'` |  | :1502 |
| `LOGGING_SNAKE_CHANCE` | `8.0` |  | :1503 |
| `LOGGING_SNAKE_PITY_TARGET` | `10` |  | :1504 |
| `LOGGING_OWL_CHANCE` | `3.0` |  | :1505 |
| `LOGGING_OWL_PITY_TARGET` | `24` |  | :1506 |
| `LOGGING_SNAKE_POISON_CHANCE` | `30` |  | :1508 |
| `LOGGING_SNAKE_POISON_DMG` | `2` |  | :1509 |
| `LOGGING_OWL_FLEE_HP` | `20` |  | :1513 |
| `LOGGING_OWL_BLIND_CHANCE` | `30` |  | :1514 |
| `LOGGING_OWL_BLIND_ROUNDS` | `4` |  | :1515 |
| `LOGGING_SNAKE_SEED` | `{'key': LOGGING_SNAKE_KEY, 'spot': LOGGING_SPOT, 'name': 'Лесная змея', 'hp': 30, 'dmg_min': 4, 'dmg_max': 8, 'dodge': 25, 'loss_ap': 10, 'chance': LOGGING_SNAKE_CHANCE, 'pity_target': LOGGING_SNAK…` |  | :1519 |
| `LOGGING_OWL_SEED` | `{'key': LOGGING_OWL_KEY, 'spot': LOGGING_SPOT, 'name': 'Неясыть', 'hp': 90, 'dmg_min': 7, 'dmg_max': 12, 'dodge': 30, 'loss_ap': 15, 'chance': LOGGING_OWL_CHANCE, 'pity_target': LOGGING_OWL_PITY_TA…` |  | :1549 |
| `LOGGING_ITEM_SEEDS` | `[(LOGGING_AXE_NAME, 'Крепкий лесорубский топор: без него к срубам не подпустят. Повышает шанс успешной рубки деревьев.', 300, 150, 1, 'mining', 0), (LOGGING_WOOD_NAME, 'Свежие срубленные брёвна из …` |  | :1581 |
| `LOGGING_SHOP_ITEMS` | `(LOGGING_AXE_NAME,)` |  | :1615 |
| `LOGGING_ENEMY_DROPS` | `('Змеиная кожа', 'Змеиный яд', 'Совиное перо')` |  | :1618 |
| `LOGGING_MARKET_RESOURCES` | `(LOGGING_PLANK_NAME, LOGGING_FIREWOOD_NAME)` |  | :1621 |
| `REPORT_DAILY_LIMIT` | `3` |  | :1623 |
| `REPORT_AUTO_APPROVE_TROOPS` | `100` |  | :1624 |
| `NEWS_PUBLISH_BONUS` | `10` |  | :1628 |
| `NEWS_PUBLISH_CAP` | `28` |  | :1629 |
| `ROLE_SALARY_PAY_DAY` | `28` |  | :1632 |
| `REPORT_DAILY_PAY_CAP` | `4000` |  | :1637 |
| `REPORT_MAX_TROOPS` | `1000000` |  | :1638 |
| `REPORT_MAX_REGION` | `38` | 0 = Столица, 1..38 регионы | :1639 |
| `REJECTED_REPORTS_FRESH_DAYS` | `7` |  | :1643 |
| `REJECTED_REPORTS_PAGE` | `8` |  | :1644 |
| `WALL_TEXT_MAX_LEN` | `40` | лимит символов на одно изречение | :1647 |
| `WALL_FREE_PER_DAY` | `2` | бесплатных сообщений в сутки | :1648 |
| `WALL_PAID_STEPS` | `[(3, 30), (3, 90), (3, 200)]` | далее платные ступени: (кол-во, цена НМ) | :1649 |
| `WALL_REVIEW_TOTAL` | `11` | максимум сообщений в сутки (2 + 3+3+3) | :1654 |
| `WALL_PAGE_SIZE` | `5` | постов на страницу стены | :1655 |
| `WALL_ARCHIVE_PAGE_SIZE` | `8` | записей архива стены на страницу списка | :1656 |
| `REPORT_ARCHIVE_PAGE` | `8` | отчётов на страницу архива МВД и в «Моих отчётах» | :1659 |
| `POLL_MAX_DAYS` | `10` | максимум дней, сколько живёт опрос. Не закрыл | :1662 |
| `POLL_VISIBLE` | `4` | сколько новейших опросов висит в меню голосования. | :1665 |
| `POLL_ARCHIVE_DAYS_PER_PAGE` | `5` | дней (дат) архива опросов на страницу списка | :1668 |
| `POLL_ARCHIVE_PER_DAY` | `6` | опросов под одним заголовком-днём | :1669 |
| `REP_SPEECH_MAX_LEN` | `100` | лимит символов одного обращения | :1672 |
| `REP_SPEECH_PER_DAY` | `2` | обращений в сутки от представителя | :1673 |
| `AUTO_PROMOTE_MAX_TROOPS` | `4040` |  | :1678 |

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
| `FIRE_TREE_CLAN_REQ_LAMPS` | `5` | сколько чланов с Лампой нужно для получения Древа | :576 |

## Суточный цикл Нордхайма

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `REPORT_DAY_START_HOUR` | `10` |  | :623 |

## КГБ и паспорта

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `PASSPORT_ITEM_NAME` | `'Паспорт Нордхайма'` |  | :692 |

## Дом Дуэлей (PvP-арена)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `DUEL_ZONES` | `('head', 'body', 'hands', 'legs')` |  | :755 |

## Рынок: слоты продажи

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `MARKET_BASE_SLOTS` | `1` | слоты без лицензии | :834 |

## Налог на недвижимость (НМ/мес)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `HOUSING_TAX` | `{'municipal': 0, 'studio': 20, 'apartment': 35, 'improved': 60, 'mansion': 100}` |  | :840 |

## Банк: лимит счёта туриста (НМ)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `TOURIST_BALANCE_LIMIT` | `200` |  | :850 |

## Данж: лимит хила (количество применений за забег)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `DUNGEON_HEAL_SOFT_LIMIT` | `6` | после этого — ×2/3 | :853 |

## Сброс протухших забегов подземелья

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `DUNGEON_RUN_STALE_SEC` | `3600` |  | :862 |

## Данж: побег и дымовая шашка

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `ESCAPE_BASE_CHANCE` | `25` |  | :870 |

## Второй уровень копи (решения владельца, 2026-12-02)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `MINE_L2_AP_COST` | `14` | база попытки второго уровня; скидки: кирка 2, баф, достижение «Шахты» | :1328 |

