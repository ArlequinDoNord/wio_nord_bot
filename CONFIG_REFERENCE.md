# Справочник констант `config.py`

> **Сгенерировано** `tools/export_config.py`. Перегенерация:
> `.venv\Scripts\python.exe tools/export_config.py`.
>
> Все модульные константы `config.py`, сгруппированные по секциям
> (комментариям-разделителям `# ── … ──`). Длинные значения усечены `…`;
> точное значение — в `config.py` по строке из первой колонки.

Всего констант: **417**; разделов: **15**.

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
| `RESERVE_STALE_DAYS` | `7` |  | :35 |
| `RESERVE_STALE_ICON` | `'⚪'` |  | :36 |
| `FIRELAB_SCARECROW_HP` | `25` |  | :39 |
| `FIRELAB_SCARECROW_DMG` | `(3, 5)` |  | :40 |
| `FIRELAB_SCARECROW_DODGE` | `10` |  | :41 |
| `FIRELAB_SCARECROW_ARMOR` | `1` | броня Пугала (стены соломы) | :42 |
| `FIRELAB_APPLE_CHILD_HP` | `27` |  | :43 |
| `FIRELAB_APPLE_CHILD_DMG` | `(2, 4)` |  | :44 |
| `FIRELAB_APPLE_CHILD_DODGE` | `9` |  | :45 |
| `FIRELAB_CROW_HP` | `16` |  | :46 |
| `FIRELAB_CROW_DMG` | `(2, 4)` |  | :47 |
| `FIRELAB_CROW_DODGE` | `20` |  | :48 |
| `FIRELAB_GHOST_HP` | `24` |  | :49 |
| `FIRELAB_GHOST_DMG` | `(2, 4)` |  | :50 |
| `FIRELAB_GHOST_DODGE` | `15` |  | :51 |
| `FIRELAB_HUB_DODGE` | `FIRELAB_GHOST_DODGE` |  | :52 |
| `FIRELAB_HUB_HP` | `FIRELAB_GHOST_HP` |  | :53 |
| `FIRELAB_HUB_DMG` | `FIRELAB_GHOST_DMG` |  | :54 |
| `FIRELAB_PUMPKIN_HP` | `60` |  | :55 |
| `FIRELAB_PUMPKIN_DMG` | `(4, 7)` |  | :56 |
| `FIRELAB_PUMPKIN_DODGE` | `5` |  | :57 |
| `FIRELAB_PUMPKIN_ARMOR` | `2` | броня босса | :58 |
| `FIRE_LAB_PIE_NAME` | `'Кусочек тыквенного пирога'` |  | :62 |
| `FIRE_LAB_CANDY_NAME` | `'Леденец языков пламени'` |  | :63 |
| `FIRE_LAB_HAY_NAME` | `'Пучок сена'` |  | :64 |
| `FIRE_LAB_BRANCH_NAME` | `'Ветка дерева'` |  | :65 |
| `FIRE_LAB_RECIPE_NAME` | `'Рецепт: Тыквенный пирог'` |  | :66 |
| `RECIPE_SCRAP_PRICE` | `5` | НМ за штуку: лишняя копия уже выученного рецепта (не ниже sell_price) | :67 |
| `SNOW_LEPKA_AP` | `3` | ОД за то, чтобы слепить снежок | :71 |
| `SNOW_TARGET_DAYS` | `10` | в цель можно кидать пилотов, заходивших в бота за последние N суток | :72 |
| `SNOW_BASE_HIT` | `60` | базовый шанс попадания, % | :73 |
| `SNOW_HIT_MIN` | `5` | пол шанса, % | :74 |
| `SNOW_HIT_MAX` | `95` | потолок шанса, % | :75 |
| `SNOW_ACC_PER_LEVEL` | `3` | +точность за каждый уровень достижения «Снежки», п.п. | :76 |
| `ACTIVE_PILOT_MIN_TROOPS` | `50` | очков за игровые сутки (как «за сутки» в отчёте), чтобы получить баф | :80 |
| `ACTIVE_PILOT_AP_DISCOUNT` | `1` | скидка ОД на все активности, требующие ОД (минимум 1 ОД) | :81 |
| `FIRE_PUMPKIN_SEED_NAME` | `'Семечко тыквы'` | посадка в кадку / клан. сад | :82 |
| `FIRE_CROW_FEATHER_NAME` | `'Перо ворона'` | ресурс (дроп стража? — Ф5) | :83 |
| `FIRE_WIRE_NAME` | `'Моток железной проволоки'` | ингредиент трости | :84 |
| `FIRE_EGGS_NAME` | `'Яйца'` | ингредиент пирога (x2) | :85 |
| `FIRE_CROWN_NAME` | `'Огненный венец'` | голова: броня 2, лечение +25% | :86 |
| `FIRE_CLOAK_NAME` | `'Плащ Памяти'` | тело: броня 2, уклон +5% | :87 |
| `FIRE_GLOVES_NAME` | `'Перчатки стража посевов'` | руки: броня 2, уклон +3% | :88 |
| `FIRE_KEYS_NAME` | `'Вилы'` | оружие: +2 к удару, кровотечение | :89 |
| `FIRE_FLAME_DEVICE_NAME` | `'Ручное пламенеющее устройство'` | ингредиент трости | :90 |
| `FIRELAB_SCARECROW_SEED` | `{'key': 'scarecrow', 'spot': 'firelab', 'name': 'Пугало', 'hp': FIRELAB_SCARECROW_HP, 'dmg_min': FIRELAB_SCARECROW_DMG[0], 'dmg_max': FIRELAB_SCARECROW_DMG[1], 'dodge': FIRELAB_SCARECROW_DODGE, 'ar…` |  | :92 |
| `FIRELAB_APPLE_CHILD_SEED` | `{'key': 'apple_child', 'spot': 'firelab', 'name': 'Дитя Яблони', 'hp': FIRELAB_APPLE_CHILD_HP, 'dmg_min': FIRELAB_APPLE_CHILD_DMG[0], 'dmg_max': FIRELAB_APPLE_CHILD_DMG[1], 'dodge': FIRELAB_APPLE_C…` |  | :119 |
| `FIRELAB_CROW_SEED` | `{'key': 'crow', 'spot': 'firelab', 'name': 'Ворон', 'hp': FIRELAB_CROW_HP, 'dmg_min': FIRELAB_CROW_DMG[0], 'dmg_max': FIRELAB_CROW_DMG[1], 'dodge': FIRELAB_CROW_DODGE, 'loss_ap': 0, 'chance': 0, 'p…` |  | :146 |
| `FIRELAB_HUB_SEED` | `{'key': 'hub', 'spot': 'firelab', 'name': 'Хуб', 'hp': FIRELAB_HUB_HP, 'dmg_min': FIRELAB_HUB_DMG[0], 'dmg_max': FIRELAB_HUB_DMG[1], 'dodge': FIRELAB_HUB_DODGE, 'loss_ap': 0, 'chance': 0, 'pity_tar…` |  | :171 |
| `FIRELAB_PUMPKIN_SEED` | `{'key': 'pumpkin_boss', 'spot': 'firelab', 'name': 'Мощный Мистер Огненная Тыква', 'hp': FIRELAB_PUMPKIN_HP, 'dmg_min': FIRELAB_PUMPKIN_DMG[0], 'dmg_max': FIRELAB_PUMPKIN_DMG[1], 'dodge': FIRELAB_P…` |  | :198 |
| `FIRELAB_ENEMY_SEEDS` | `(FIRELAB_SCARECROW_SEED, FIRELAB_APPLE_CHILD_SEED, FIRELAB_CROW_SEED, FIRELAB_HUB_SEED, FIRELAB_PUMPKIN_SEED)` |  | :228 |
| `FIRE_EVENT_ENABLED` | `True` |  | :236 |
| `FIRE_EVENT_START` | `(2026, 10, 30, 0, 0)` | МСК, ночь на пятницу 30.10 | :237 |
| `FIRE_EVENT_DURATION_DAYS` | `7` | до ~00:00 МСК 6.11 (т.е. весь 5.11) | :238 |
| `FIRE_LAB_ENABLED` | `True` |  | :240 |
| `FIRE_EVENT_LAB_FEE` | `32` | вход в лабиринт, НМ | :241 |
| `FIRE_EVENT_MAX_ENTRIES_DAY` | `4` | максимум заходов за сутки | :242 |
| `FIRE_LAB_SESSION_TTL_SEC` | `3600` | неактивность: сессия закрывается автоматически (1 ч) | :243 |
| `FIRE_LAB_FORK_KEY` | `'city/fire_maze'` | развилка (вход/смерть/уход/финиш) | :246 |
| `FIRE_LAB_WELL_KEY` | `'city/fire_well'` | Колодец | :247 |
| `FIRE_LAB_TREE_KEY` | `'city/fire_tree'` | Древо Огня | :248 |
| `FIRE_LAB_SCARECROW_BLIND_P` | `0.15` | Пугало: «сено в лицо» — ослепление | :253 |
| `FIRE_LAB_APPLE_STUN_P` | `0.1` | Дитя Яблони: «яблочко» — оглушение | :254 |
| `FIRE_LAB_CROW_BLIND_P` | `0.15` | Ворон: ослепление (как сова) | :255 |
| `FIRE_LAB_HUB_SLOW_P` | `0.25` |  | :256 |
| `FIRE_LAB_HUB_SLOW_ROUNDS` | `3` |  | :257 |
| `FIRE_LAB_HUB_PLAYER_DODGE_PENALTY` | `35` |  | :258 |
| `FIRE_LAB_HUB_ENEMY_DODGE_BONUS` | `10` |  | :259 |
| `FIRE_LAB_BOSS_BURN_P` | `0.25` | Босс «Мистер Тыква»: поджиг игрока | :260 |
| `FIRE_LAB_BOSS_BURN_DMG` | `2` | −HP/ход | :261 |
| `FIRE_LAB_BOSS_BURN_ROUNDS` | `3` |  | :262 |
| `FIRE_LAB_BOSS_MAX` | `2` | максимум встреч с боссом за заход | :263 |
| `FIRE_LAB_ROOMS_MAX` | `25` | после 25 комнат-развилок выход автоматом | :264 |
| `FIRE_LAB_TIER_MAX` | `10` | кап усилений | :267 |
| `FIRE_LAB_TIER_HP_STEP` | `2` | +HP всем врагам за тир (1–4) | :268 |
| `FIRE_LAB_TIER_HP_LAST` | `8` | 5-й тир: разово +8 (итого +16) | :269 |
| `FIRE_LAB_TIER_HP_STEP_MID` | `4` | +HP всем врагам за тир (6–9) | :270 |
| `FIRE_LAB_TIER_HP_10` | `16` | 10-й тир: разово +16 | :271 |
| `FIRE_LAB_TIER_LOOT_STEP` | `0.02` | лут ×(1+2%) за тир (1–4, 6–9) | :272 |
| `FIRE_LAB_RARE_MIN_RARITY` | `3` | редкий лут = предмет с полем редкости >= 3 («Редкий» и выше) | :273 |
| `FIRE_LAB_RARE_TIER_BONUS` | `0.014` | редкий лут: +1.4 п.п. шанса за каждый тир (в долях) | :274 |
| `FIRE_LAB_TIER_LOOT_LAST` | `0.1` | 5-й и 10-й тиры: ×(1+10%) | :275 |
| `FIRE_LAB_WELL_MAX` | `3` | максимум посещений колодца за заход | :278 |
| `FIRE_LAB_TREE_MAX` | `1` | древо — раз за заход | :279 |
| `FIRE_LAB_ROOM_WEIGHTS` | `{(False, True): (('tree', 9), ('well', 6), ('enemy', 60)), (False, False): (('enemy', 65),), (True, True): (('tree', 9), ('well', 6), ('boss', 32), ('enemy', 41)), (True, False): (('boss', 32), ('e…` |  | :283 |
| `FIRE_TREE_DMG_BONUS_PCT` | `15` | +15% урона | :292 |
| `FIRE_TREE_REGEN_HP` | `1` | +1 HP после каждого удара игрока | :293 |
| `FIRE_LAB_PATTERN_WELL` | `('L', 'L', 'S', 'S')` | ЛЛПП → Колодец (до 3) | :297 |
| `FIRE_LAB_PATTERN_TREE` | `('L', 'L', 'S', 'S', 'R', 'R')` | ЛЛППНН → Древо Огня (1) | :298 |
| `FIRE_LAB_WELL_FISH_TRIES` | `6` | попыток рыбалки за один визит в Колодец | :301 |
| `FIRE_LAB_WELL_HEAL` | `50` | колодец: фиксированное лечение за визит, HP | :302 |
| `FIRE_LAB_WELL_AP` | `10` | колодец: восстановление ОД за визит (не выше максимума) | :303 |
| `FIRE_SET_REGEN_HP` | `1` | сет праздничной одежды+оружия: регенерация за ход в Лабиринте | :304 |
| `FIRE_EXCHANGE_ENABLED` | `True` |  | :307 |
| `FIRE_EXCHANGE_OFFERS` | `((FIRE_LAB_HAY_NAME, 3, FIRE_LAB_PIE_NAME, 1), (FIRE_LAB_BRANCH_NAME, 3, FIRE_LAB_CANDY_NAME, 1), (((FIRE_LAB_HAY_NAME, 15), (FIRE_LAB_BRANCH_NAME, 15)), 'Рецепт: Леденец из ягод', 1))` |  | :308 |
| `FIRE_LAB_FISH_DELAY` | `(7, 15)` | колодец: поклёвка через N секунд (как на озере) | :316 |
| `FIRE_LAB_NOBAIT_FIND_P` | `0.12` | колодец без наживки: шанс поднять что-то со дна (%/100) | :317 |
| `FIRE_LAB_NOBAIT_FIND` | `((FIRE_WIRE_NAME, 35), (FIRE_LAB_HAY_NAME, 65))` | что поднимается без наживки (вес) | :318 |
| `FIRE_LAB_FISH_OSETR_NAME` | `'Спектральная Латимерия'` | рыба 1 (rarity 2) | :323 |
| `FIRE_LAB_FISH_SOUL_NAME` | `'Скелетная Арована'` | рыба 2 (rarity 3) | :324 |
| `FIRE_LAB_FISH_CARP_NAME` | `'Пылающая Душа'` | рыба 3 (rarity 4, редкая) | :325 |
| `FIRE_LAB_FISH_TABLE` | `((FIRE_LAB_FISH_OSETR_NAME, 60), (FIRE_LAB_FISH_SOUL_NAME, 25), (FIRE_LAB_FISH_CARP_NAME, 15))` | взвешенный выбор улова | :326 |
| `FIRE_FISHER_ACH_KEY` | `'fire_fisher'` |  | :332 |
| `FIRE_FISHER_THRESHOLD` | `3` |  | :333 |
| `FIRE_FISHER_REWARD_NM` | `150` |  | :334 |
| `FIRE_LAB_PIE_HEAL` | `15` |  | :336 |
| `FIRE_LAB_CANDY_HEAL` | `12` |  | :337 |
| `FIRE_PUMPKIN_NAME` | `'Тыква'` | плод; ингредиент пирога | :341 |
| `FIRE_SUGAR_NAME` | `'Сахар'` | ингредиент пирога | :342 |
| `FIRE_KEYS_DMG` | `2` |  | :343 |
| `FIRE_KEYS_BLEED_P` | `10` |  | :344 |
| `FIRE_KEYS_BLEED_DMG` | `2` |  | :345 |
| `FIRE_CROWN_HEAL_BONUS_PCT` | `25` |  | :346 |
| `FIRE_CLOAK_DODGE` | `5` |  | :347 |
| `FIRE_GLOVES_DODGE` | `3` |  | :348 |
| `FIRE_CANE_NAME` | `'Обжигающая трость'` | оружие: удар 3, поджог 20% | :349 |
| `FIRE_CANE_DMG` | `3` |  | :350 |
| `FIRE_CANE_BURN_P` | `20` |  | :351 |
| `FIRE_CANE_BURN_DMG` | `2` |  | :352 |
| `FIRE_CANE_BURN_ROUNDS` | `3` |  | :353 |
| `FIRE_LANTERN_NAME` | `'Лампа Круговорота'` | награда за «Чтящего Предков» (Ф4б) | :354 |
| `FIRE_MUSHROOM_NAME` | `'Огненный гриб'` | гриб леса; только пожертвование | :357 |
| `FIRE_BERRY_NAME` | `'Горсть Пылающих ягод'` | ягода леса (прогалина); только пожертвование | :358 |
| `FIRE_ORE_NAME` | `'Пламенная руда'` | добыча шахты; только пожертвование | :359 |
| `FIRE_ORE_CHANCE` | `15` | % за один удар киркой | :360 |
| `FIRE_TALISMAN_NAME` | `'Талисман памяти'` | награда за полное пожертвование: +1 регенерация за ход | :361 |
| `FIRE_TALISMAN_REGEN` | `1` |  | :362 |
| `FIRE_SPOILED_FOOD_NAME` | `'Испорченная еда'` | один предмет для любой испорченной съедобной еды | :363 |
| `FIRE_TREE_DONATION` | `((FIRE_MUSHROOM_NAME, 2), (FIRE_BERRY_NAME, 2), (FIRE_ORE_NAME, 1))` |  | :365 |
| `FIRE_DONATION_ONLY` | `(FIRE_MUSHROOM_NAME, FIRE_BERRY_NAME, FIRE_ORE_NAME)` |  | :371 |
| `FIRE_AMBER_NAME` | `'Пламя Памяти'` | янтарь из Лампы (Ф4б), продам 100 НМ | :372 |
| `FIRE_LANTERN_MEDIT_AP` | `20` | 🪔 медитация раз в сутки | :373 |
| `FIRE_LANTERN_AMBER_DAYS` | `7` | янтарь раз в N суток | :374 |
| `FIRE_PREDKI_NAME` | `'Предания предков'` |  | :377 |
| `FIRE_PREDKI_HEAL` | `60` | +60 HP в бою | :378 |
| `FIRE_PREDKI_REGEN` | `50` | регенерация: 50% от лечения | :379 |
| `FIRE_PREDKI_REGEN_TURNS` | `4` | разлитая на 4 хода (нестандарт!) | :380 |
| `FIRE_PREDKI_DODGE_PCT` | `5` | суточный баф: уворот +5% | :381 |
| `FIRE_PREDKI_DODGE_HOURS` | `24` | длительность бафа (не продлевается) | :382 |
| `CLAN_BUILDING_TYPES` | `{'house': {'name': 'Дом Клана', 'slots': 2, 'max_level': 2, 'days': 2, 'price_nm': 3000, 'required': {'Доска': 60, 'Бревна': 20, 'Железная руда': 15}}, 'manor': {'name': 'Клановое поместье', 'slots…` |  | :384 |
| `CLAN_BUILDING_NO_RESOURCES_MULT` | `2` |  | :399 |
| `CLAN_EXPANSION_TYPES` | `('kitchen', 'workbench', 'shower', 'garden', 'library', 'shop', 'tree')` |  | :401 |
| `CLAN_EXPANSION_INFO` | `{'kitchen': {'name': 'Кухня', 'icon': '🍳', 'desc': 'Готовка по выученным рецептам; уровень задаёт доступные блюда.'}, 'workbench': {'name': 'Крафтовый стол', 'icon': '🛠', 'desc': 'Крафт снаряжения …` |  | :403 |
| `FIRE_TREE_CLAN_MEDIT_AP` | `20` | 🧘 медитация у Древа (в доп. к домашней) | :427 |
| `FIRE_TREE_CLAN_ESSENCE_NAME` | `'Эссенция Памяти'` |  | :428 |
| `FIRE_TREE_CLAN_ESSENCE_DAYS` | `30` | раз в 30 дней (от установки/сбора) | :429 |
| `FIRE_TREE_CLAN_ESSENCE_SELL` | `500` | продажа кристалла на скупке | :430 |
| `CLAN_EXPANSION_UPGRADE` | `{2: {'nm': 1500, 'required': {'Доска': 20, 'Железная руда': 10}}, 3: {'nm': 4000, 'required': {'Доска': 50, 'Железная руда': 30}}, 4: {'nm': 9000, 'required': {'Доска': 100, 'Железная руда': 60}}}` |  | :432 |
| `CLAN_SHOWER_AP_BY_LEVEL` | `{1: 25, 2: 50, 3: 75, 4: 100}` |  | :440 |
| `CLAN_SHOWER_SOBER_MINUTES` | `{1: 60, 2: 120, 3: 180, 4: 240}` |  | :441 |
| `CLAN_GARDEN_PLOTS` | `{1: 2, 2: 3, 3: 4, 4: 6}` |  | :443 |
| `CLAN_SHOP_DAILY_LIMIT` | `3` |  | :444 |
| `CLAN_SHOP_DISCOUNT` | `10` |  | :445 |
| `BOT_TOKEN` | `os.getenv('BOT_TOKEN')` |  | :447 |
| `ADMIN_IDS` | `[int(x) for x in os.getenv('ADMIN_IDS', '').split(',') if x.strip()]` |  | :448 |
| `_news_raw` | `os.getenv('NEWS_CHAT_ID', '').strip()` |  | :451 |
| `NEWS_CHAT_ID` | `int(_news_raw) if _news_raw.lstrip('-').isdigit() else None` |  | :452 |
| `DB_PATH` | `os.getenv('DATABASE_PATH', 'database/nordmark.db')` |  | :455 |
| `FSM_STORAGE_PATH` | `os.getenv('FSM_STORAGE_PATH', '').strip() or os.path.join(os.path.dirname(os.path.abspath(DB_PATH)), 'fsm')` |  | :464 |
| `REPORT_DAY_START_MINUTE` | `0` |  | :474 |
| `RANKS` | `[('Рекрут', 0), ('Рядовой', 100), ('Ефрейтор', 350), ('Капрал', 500), ('Сержант', 850), ('Старший Сержант', 1500), ('Лейтенант', 2500), ('Старший Лейтенант', 4040), ('Капитан', 6000), ('Майор', 850…` |  | :476 |
| `MAX_SELF_RANK_TROOPS` | `4040` |  | :497 |
| `ACTIVITY_XP_DAILY_CAP` | `50` |  | :502 |
| `ACTIVITY_XP_LIGHT_CUTOFF_RANK` | `'Старший Сержант'` |  | :505 |
| `ACTIVITY_XP_MINE_ORE` | `4` | удачный удар киркой (руда, огненная руда) до Старшего Сержанта | :506 |
| `ACTIVITY_XP_MINE_ORE_SENIOR` | `2` | то же с Старшего Сержанта и выше | :507 |
| `ACTIVITY_XP_LOGGING_WOOD` | `4` | удачная рубка (бревно) до Старшего Сержанта, сильное | :508 |
| `ACTIVITY_XP_LOGGING_WOOD_SENIOR` | `2` | то же с Старшего Сержанта и выше | :509 |
| `ACTIVITY_XP_FOREST_FIND` | `1` | найденный гриб или ягода, лёгкое | :510 |
| `ACTIVITY_XP_FISH_CATCH` | `1` | удачная поклёвка в озере и водохранилище, лёгкое | :511 |
| `ACTIVITY_XP_DUNGEON_ENEMY` | `1` | обычный враг в подземелье, сильное | :512 |
| `ACTIVITY_XP_DUNGEON_BOSS` | `2` | капитан или король в подземелье, сильное | :513 |
| `ACTIVITY_XP_BEASTS` | `{'boar': (1, False), 'bear': (2, False), 'mollusk': (1, True), 'bat': (1, True), 'snake': (1, True), 'owl': (1, True)}` |  | :517 |
| `AUTO_RANK_NAMES` | `('Рекрут', 'Рядовой', 'Ефрейтор', 'Капрал', 'Сержант', 'Старший Сержант', 'Лейтенант', 'Старший Лейтенант')` |  | :527 |
| `AWARD_MAX_SHOP_DISCOUNT` | `40` |  | :534 |
| `AWARD_MIN_REPORT_TAX` | `5` |  | :535 |
| `REPORT_TAX_MIN_PERCENT` | `5` |  | :537 |
| `PASSPORT_CATEGORY` | `'documents'` |  | :543 |
| `RANK_STATUS_TAGS` | `{'Ефрейтор': 'pilot2', 'Старший Сержант': 'pilot1', 'Старший Лейтенант': 'veteran', 'Майор': 'master_pilot', 'Полковник': 'ace'}` |  | :545 |
| `LEGIONER_ACCESS_CAP_ORDER` | `5` |  | :558 |
| `RANK_DAMAGE_TIERS` | `{'ace': (4, 8), 'master_pilot': (3, 5), 'veteran': (2, 4), 'pilot1': (1, 3), 'pilot2': (1, 2), 'recruit': (1, 1), 'tourist': (0, 1)}` |  | :564 |
| `RANK_CRIT_CHANCE` | `{'ace': 7.5, 'master_pilot': 6.0, 'veteran': 4.5, 'pilot1': 3.0, 'pilot2': 1.5, 'recruit': 0.0, 'tourist': 0.0}` |  | :582 |
| `PILOT_CRIT_MULT` | `1.4` |  | :596 |
| `PILOT_NO_WEAPON_DMG` | `(1, 1)` |  | :599 |
| `DUEL_ZONE_LABELS` | `{'head': 'Голова', 'body': 'Тело', 'hands': 'Руки', 'legs': 'Ноги'}` |  | :606 |
| `DUEL_ZONE_EMOJI` | `{'head': '🧠', 'body': '🫀', 'hands': '✊', 'legs': '🦵'}` |  | :612 |
| `DUEL_AP_COST` | `15` | списывается с обоих при старте боя | :618 |
| `DUEL_RATING_WIN` | `2` | рейтинг за победу | :619 |
| `DUEL_RATING_LOSS` | `-3` | рейтинг за поражение | :620 |
| `DUEL_RATING_DRAW` | `0` | рейтинг за ничью | :621 |
| `DUEL_RATING_FORFEIT` | `-1` | рейтинг тому, кто покинул бой («Покинуть дуэль») | :622 |
| `DUEL_RATING_FORFEIT_WIN` | `1` | рейтинг сопернику, если противник покинул бой (меньше чистой победы) | :623 |
| `DUEL_MIN_DAMAGE` | `1` | минимум урона за попавший (не уклонённый) удар | :624 |
| `DUEL_GUARD_REDUCTION` | `0.5` | доля урона, остающаяся при угаданной зоне защиты | :625 |
| `DUEL_HEAL_BETWEEN` | `0` | восстановление HP между раундами (пока нет) | :626 |
| `DUEL_CHALLENGE_TIMEOUT_SEC` | `120` | сколько живёт неотвеченный вызов | :627 |
| `DUEL_STALE_SEC` | `1800` | зависшая дуэль авто-завершается как void | :628 |
| `DUEL_GLOVES_NAME` | `'Дуэльные перчатки'` |  | :629 |
| `DUEL_GLOVES_DAMAGE` | `7` |  | :630 |
| `DUEL_GLOVES_PRICE` | `200` |  | :631 |
| `DUEL_GLOVES_SELL` | `100` |  | :632 |
| `DUEL_CLUB_CARD_NAME` | `'Клубная карта «Дом Дуэлей»'` |  | :633 |
| `DUEL_CLUB_CARD_PRICE` | `150` |  | :634 |
| `DUEL_CLUB_CARD_SELL` | `75` |  | :635 |
| `DUEL_CLUB_CARD_DAYS` | `30` |  | :636 |
| `DUEL_ACCESS_TAG` | `'pilot2'` |  | :639 |
| `RARITY_LEVELS` | `{1: 'Обычный', 2: 'Качественный', 3: 'Редкий', 4: 'Шедевр', 5: 'Легендарный'}` |  | :641 |
| `SALE_CONFIRM_MIN_RARITY` | `3` |  | :650 |
| `RARITY_EMOJI` | `{1: '⬜', 2: '🟩', 3: '🟦', 4: '🟪', 5: '🟧'}` |  | :652 |
| `ITEM_CATEGORIES` | `{'documents': 'Документы', 'weapon': 'Оружие', 'consumable': 'Расходники', 'building': 'Недвижимость', 'housing': 'Жильё', 'furniture': 'Мебель и расширения', 'seeds': 'Семена', 'equipment': 'Одежд…` |  | :660 |
| `MARKET_LICENSE_SLOTS` | `2` | доп. слоты при активной лицензии | :685 |
| `MARKET_LICENSE_DAYS` | `30` | срок действия лицензии (дней) | :686 |
| `MARKET_LICENSE_PRICE` | `500` | цена лицензии в НМ | :687 |
| `DUNGEON_HEAL_HARD_LIMIT` | `10` | после этого — ×1/2 | :704 |
| `DUNGEON_HEAL_SOFT_MULT` | `2 / 3` |  | :705 |
| `DUNGEON_HEAL_HARD_MULT` | `1 / 2` |  | :706 |
| `ESCAPE_HP_BONUS` | `20` |  | :721 |
| `DUNGEON_SMOKE_ESCAPE` | `95` |  | :722 |
| `DUNGEON_SMOKE_MAX` | `2` |  | :723 |
| `DUNGEON_ESCAPE_DRUNK_MULT` | `0.5` |  | :726 |
| `AP_MAX` | `150` |  | :728 |
| `AP_DAILY_RECOVERY` | `100` |  | :729 |
| `AP_BONUS_FROM_CONSUMABLE` | `50` |  | :730 |
| `AP_DAILY_RESTORE_LIMIT` | `150` |  | :735 |
| `AP_EXHAUSTED_MINUTES` | `2880` | 2 суток | :736 |
| `AP_EXHAUSTED_DAILY_RECOVERY` | `75` | суточное восстановление в «истощении» | :737 |
| `AP_EXHAUSTED_MAX_AP` | `90` | максимум ОД в «истощении» | :738 |
| `FIRE_LANTERN_EXHAUST_REDUCE_PCT` | `50` |  | :740 |
| `SEAWEED_DAILY_LIMIT` | `6` |  | :743 |
| `DIGESTIVE_UPSET_MINUTES` | `1440` | 24 часа | :744 |
| `ALCOHOL_WEAK_DRUNK_LIMIT` | `3` |  | :749 |
| `ALCOHOL_WEAK_VERY_DRUNK_LIMIT` | `6` |  | :750 |
| `ALCOHOL_STRONG_DRUNK_LIMIT` | `1` |  | :752 |
| `ALCOHOL_STRONG_VERY_DRUNK_LIMIT` | `2` |  | :753 |
| `DRUNK_MINUTES` | `60` |  | :754 |
| `VERY_DRUNK_MINUTES` | `360` | 6 часов | :755 |
| `DRINK_EFFECT_LABELS` | `{'alcohol_weak': '🍺 Слабоалкогольный: 3 шт/сутки — «пьян», 6 — «очень пьян»', 'alcohol_strong': '🥃 Крепкий алкоголь: 1 шт — «пьян», 2 — «очень пьян»', 'indigestion': '🤢 Вызывает «несварение» на сут…` |  | :758 |
| `SPECIAL_DEPT_CODE_MIN_LEN` | `4` |  | :769 |
| `SPECIAL_DEPT_CODE_MAX_LEN` | `8` |  | :770 |
| `SPECIAL_DEPT_ATTEMPTS_LIMIT` | `3` | ошибок кода подряд | :771 |
| `SPECIAL_DEPT_BLOCK_MINUTES` | `1440` | бан на 24 часа после 3 ошибок | :772 |
| `FISH_AP_COST` | `3` | стоимость одного заброса удочки | :775 |
| `FISH_BAIT_SEAWEED_CHANCE` | `8` |  | :778 |
| `RESERVOIR_AP_COST` | `5` |  | :783 |
| `FISH_WEIGHTS` | `[{'key': 'small', 'label': 'Мелкая', 'mult': 1.0, 'chance': 40}, {'key': 'medium', 'label': 'Средняя', 'mult': 1.15, 'chance': 40}, {'key': 'large', 'label': 'Большая', 'mult': 1.25, 'chance': 20}]` |  | :788 |
| `COOKED_DISH_SHELF_DAYS` | `10` |  | :796 |
| `RAW_FOOD_SHELF_DAYS` | `4` |  | :797 |
| `COOKED_NON_FOOD` | `('Малая настойка здоровья', 'Улучшенная настойка здоровья', 'Энергетик', 'Бутылочка с ядом', 'Пиво "Мерцание Севера"')` |  | :798 |
| `FISH_UNIT_MULT` | `1.15` |  | :801 |
| `FISH_TREASURY_SALE_MULT` | `0.5` |  | :805 |
| `FISH_TREASURY_DAILY_LIMIT` | `500` |  | :811 |
| `MEAT_TREASURY_DAILY_LIMIT` | `300` |  | :814 |
| `SUBPRODUCT_TREASURY_DAILY_LIMIT` | `300` |  | :815 |
| `DISH_TREASURY_DAILY_LIMIT` | `400` |  | :816 |
| `FRIED_FISH_NAMES` | `('Жареный сиг', 'Жареный муксун', 'Жареный чир', 'Жареный налим', 'Жареный сом', 'Жареный угорь', 'Жареный форель')` |  | :820 |
| `FOREST_AP_COST` | `4` | запасной цена поиска, если у зоны нет ap_cost в БД | :826 |
| `FOREST_WINTER_AP_SURCHARGE` | `1` | зимой (сезон winter) каждая активность в лесу дороже на 1 ОД | :827 |
| `FOREST_RESULT_DELAY` | `(5, 10)` | результат поиска через 5–10 секунд | :830 |
| `FOREST_SOLD_DAILY_LIMIT` | `250` |  | :835 |
| `FOREST_ALLOW_TOURISTS` | `False` |  | :840 |
| `FOREST_BOAR_PITY_TARGET` | `12` |  | :843 |
| `FOREST_BOAR_CHANCE` | `4.0` |  | :847 |
| `CALLSIGN_PRICE` | `500` |  | :849 |
| `PILOT_BASE_HP` | `100` |  | :851 |
| `FOREST_BOAR_HP` | `40` |  | :856 |
| `FOREST_BOAR_DMG` | `(4, 7)` |  | :857 |
| `FOREST_BOAR_DODGE` | `15` |  | :858 |
| `FOREST_BOAR_LOSS_AP` | `10` |  | :860 |
| `FOREST_BOAR_LOOT` | `[('Мясо кабана', 50), ('Шкура кабана', 20), ('Клык кабана', 10), ('', 20)]` |  | :862 |
| `FOREST_WHITE_WOLF_HP` | `120` |  | :874 |
| `FOREST_WHITE_WOLF_DMG` | `(7, 12)` |  | :875 |
| `FOREST_WHITE_WOLF_DODGE` | `20` |  | :876 |
| `FOREST_WHITE_WOLF_LOSS_AP` | `15` |  | :878 |
| `FOREST_WHITE_WOLF_CHANCE` | `2.0` |  | :879 |
| `FOREST_WHITE_WOLF_PITY_TARGET` | `36` |  | :882 |
| `FOREST_WHITE_WOLF_BLEED_CHANCE` | `30` |  | :884 |
| `FOREST_WHITE_WOLF_BLEED_DMG` | `3` |  | :885 |
| `FOREST_WHITE_WOLF_AUTOWIN_HP` | `20` |  | :887 |
| `FOREST_WHITE_WOLF_SMALL_BLESSING` | `'внимание севера'` |  | :889 |
| `FOREST_WHITE_WOLF_BIG_BLESSING` | `'благословение севера'` |  | :890 |
| `FOREST_BOAR_SEED` | `{'key': 'boar', 'spot': 'forest', 'name': 'Дикий кабан', 'hp': FOREST_BOAR_HP, 'dmg_min': FOREST_BOAR_DMG[0], 'dmg_max': FOREST_BOAR_DMG[1], 'dodge': FOREST_BOAR_DODGE, 'loss_ap': FOREST_BOAR_LOSS_…` |  | :897 |
| `FOREST_WHITE_WOLF_SEED` | `{'key': 'white_wolf', 'spot': 'forest', 'name': 'Белый Волк Севера', 'hp': FOREST_WHITE_WOLF_HP, 'dmg_min': FOREST_WHITE_WOLF_DMG[0], 'dmg_max': FOREST_WHITE_WOLF_DMG[1], 'dodge': FOREST_WHITE_WOLF…` |  | :922 |
| `FOREST_BERRY_BLUEBERRY` | `'Горсть черники'` |  | :950 |
| `FOREST_BERRY_RASPBERRY` | `'Горсть малины'` |  | :951 |
| `FOREST_BERRY_STRAWBERRY` | `'Горсть земляники'` |  | :952 |
| `FOREST_BEAR_SKIN_NAME` | `'Шкура медведя'` |  | :953 |
| `FOREST_BEAR_MEAT_NAME` | `'Мясо медведя'` |  | :954 |
| `FOREST_BEAR_LOOT` | `((FOREST_BEAR_MEAT_NAME, 30), (FOREST_BEAR_SKIN_NAME, 50))` |  | :956 |
| `FOREST_BERRY_TABLE` | `{'glade': ((FOREST_BERRY_BLUEBERRY, 50),), 'clearing': ((FOREST_BERRY_BLUEBERRY, 40), (FOREST_BERRY_RASPBERRY, 25), (FOREST_BERRY_STRAWBERRY, 20), ('bear', 5), (FIRE_BERRY_NAME, 10))}` |  | :959 |
| `FOREST_BEAR_SEED` | `{'key': 'bear', 'spot': 'forest', 'name': 'Медведь', 'hp': round(FOREST_BOAR_HP * 1.5), 'dmg_min': round(FOREST_BOAR_DMG[0] * 1.5), 'dmg_max': round(FOREST_BOAR_DMG[1] * 1.5), 'dodge': FOREST_BOAR_…` |  | :966 |
| `CLAN_CAPE_NAME` | `'Клановая накидка'` |  | :988 |
| `CLAN_CAPE_DODGE` | `2` | +% уклонения, пока накидка надета | :989 |
| `MOLLUSK_SEED` | `{'key': 'mollusk', 'spot': 'reservoir', 'name': 'Мутировавший моллюск', 'hp': 24, 'dmg_min': 5, 'dmg_max': 9, 'dodge': 20, 'loss_ap': 12, 'chance': 4, 'pity_target': 0, 'reward_nm': 0, 'photo_key':…` |  | :992 |
| `MOLLUSK_ITEM_SEEDS` | `[('Мясо моллюска', 'Плотное мясо мутировавшего моллюска. В сыром виде есть нельзя — прожарь на кухне.', 120, 60, 2, 'resource', 0), ('Жемчужина', 'Редчайшая жемчужина из раковины мутировавшего молл…` |  | :1015 |
| `MOLLUSK_ENEMY_DROPS` | `('Мясо моллюска', 'Жемчужина')` |  | :1027 |
| `MINE_AP_COST` | `12` | стоимость одной попытки добычи | :1036 |
| `MINE_BASE_CHANCE` | `60` | базовый шанс успеха без бонуса кирки (PLAN:432) | :1037 |
| `MINE_PICKAXE_BONUS_BY_RANK` | `(5, 10, 20, 30)` |  | :1039 |
| `MINE_CHANCE_CAP` | `90` | потолок шанса успеха | :1040 |
| `MINE_RESULT_DELAY` | `(7, 15)` | результат добычи через 7–15 секунд | :1041 |
| `MINE_REQUIRED_STATUS` | `'pilot2'` | вход в копь — с «Пилота 2 класса» | :1042 |
| `MINE_GEM_CAP` | `1` | из самоцветов за бой выпадает не больше одного | :1043 |
| `MINE_PICKAXE_NAME` | `'Кирка'` |  | :1044 |
| `MINE_PICKAXE2_NAME` | `'Кирка второго ранга'` |  | :1046 |
| `MINE_PICKAXE2_ACH_LEVEL` | `2` |  | :1047 |
| `MINE_ORE_NAME` | `'Железная руда'` |  | :1048 |
| `MINE_LEVEL2_ORE_TARGET` | `1000` |  | :1050 |
| `MINE_COAL_NAME` | `'Уголь'` |  | :1053 |
| `MINE_SALT_ORE_NAME` | `'Солевая руда'` |  | :1054 |
| `MINE_DOLOMITE_NAME` | `'Доломит'` |  | :1055 |
| `MINE_PYRITE_NAME` | `'Пирит'` |  | :1056 |
| `MINE_ORE_WEIGHTS_BY_RANK` | `{1: {MINE_COAL_NAME: 26, MINE_ORE_NAME: 17, MINE_SALT_ORE_NAME: 12, MINE_DOLOMITE_NAME: 7, MINE_PYRITE_NAME: 3}, 2: {MINE_COAL_NAME: 20, MINE_ORE_NAME: 16, MINE_SALT_ORE_NAME: 18, MINE_DOLOMITE_NAM…` |  | :1057 |
| `MINE_MARKET_ORES` | `(MINE_ORE_NAME, MINE_COAL_NAME, MINE_SALT_ORE_NAME, MINE_DOLOMITE_NAME, MINE_PYRITE_NAME)` |  | :1065 |
| `MARKET_PACK_SIZES` | `{MINE_ORE_NAME: 5, MINE_COAL_NAME: 5, MINE_SALT_ORE_NAME: 5, MINE_DOLOMITE_NAME: 5, MINE_PYRITE_NAME: 5}` |  | :1067 |
| `MINE_BAT_KEY` | `'bat'` |  | :1071 |
| `MINE_BAT_SPOT` | `'iron'` |  | :1072 |
| `MINE_BAT_CHANCE` | `7.0` |  | :1073 |
| `MINE_BAT_PITY_TARGET` | `12` |  | :1074 |
| `MINE_BAT_SEED` | `{'key': MINE_BAT_KEY, 'spot': MINE_BAT_SPOT, 'name': 'Летучая мышь', 'hp': 22, 'dmg_min': 3, 'dmg_max': 7, 'dodge': 35, 'loss_ap': 15, 'chance': MINE_BAT_CHANCE, 'pity_target': MINE_BAT_PITY_TARGET…` |  | :1079 |
| `MINE_WORM_KEY` | `'worm'` |  | :1105 |
| `MINE_WORM_SPOT` | `'deep'` |  | :1106 |
| `MINE_WORM_CHANCE` | `8.0` |  | :1107 |
| `MINE_WORM_SEED` | `{'key': MINE_WORM_KEY, 'spot': MINE_WORM_SPOT, 'name': 'Червь', 'hp': 44, 'dmg_min': 6, 'dmg_max': 14, 'dodge': 0, 'armor': 2, 'loss_ap': 20, 'chance': MINE_WORM_CHANCE, 'pity_target': 0, 'reward_n…` |  | :1108 |
| `MINE_L3_ORE_TARGET` | `6000` | руды второго уровня, которые откроют третий уровень (стартовое значение) | :1135 |
| `MINE_ITEM_SEEDS` | `[(MINE_PICKAXE2_NAME, 'Кирка второго ранга: закалённое полотно и удобная рукоять. Порода поддаётся заметно легче, а на втором уровне попытка стоит на 1 ОД меньше.', 450, 225, 2, 'mining', 0), (MINE…` |  | :1140 |
| `MINE_SHOP_ITEMS` | `(MINE_PICKAXE_NAME, MINE_PICKAXE2_NAME)` |  | :1177 |
| `MINE_L2_ORE_WEIGHTS` | `{'Жильный кварц': 32, 'Бокситы': 24, 'Марганцевая руда': 12, 'Хромит': 8, 'Медно-никелевая руда': 3, 'Самородный кобальт': 1}` |  | :1183 |
| `MINE_L2_ITEM_SEEDS` | `[('Жильный кварц', 'Жильный кварц из глубоких штолен: чистый, нужен для электроники. Плавится с углем.', 50, 25, 2, 'resource', 0), ('Бокситы', 'Бокситовая руда: дешёвая и частая. Сама по себе почт…` |  | :1193 |
| `MINE_L2_ORE_NAMES` | `tuple((seed[0] for seed in MINE_L2_ITEM_SEEDS))` |  | :1208 |
| `MINE_ALL_ORE_NAMES` | `(MINE_ORE_NAME, MINE_COAL_NAME, MINE_SALT_ORE_NAME, MINE_DOLOMITE_NAME, MINE_PYRITE_NAME) + MINE_L2_ORE_NAMES` |  | :1209 |
| `MINE_ENEMY_DROPS` | `('Изумруд', 'Рубин', 'Сапфир')` |  | :1213 |
| `ON_HIT_EFFECTS` | `{'bleed': {'emoji': '🩸', 'title': 'Кровотечение', 'until_battle_end': True, 'params': (('chance', 'Шанс наложить, %', 'percent'), ('dmg', 'Урон, HP за ход', 'int')), 'hint': 'Раны сочатся кровью ка…` |  | :1222 |
| `ON_HIT_KIND_ORDER` | `('bleed', 'poison', 'frostbite', 'state', 'lifesteal', 'armor_pierce')` |  | :1286 |
| `ON_HIT_STATE_ROUNDS` | `{'оглушён': 3, 'ослеплён': 4}` |  | :1288 |
| `CLAN_ROLES` | `{'leader': '👑 Глава клана', 'seneschal': '🛡 Сенешаль клана', 'banner': '🚩 Знаменосец клана', 'elder': '⭐ Старшина', 'member': '▪️ Пилот клана'}` |  | :1294 |
| `CLAN_ROLE_ORDER` | `('leader', 'seneschal', 'banner', 'elder', 'member')` |  | :1301 |
| `LOGGING_AP_COST` | `12` | стоимость одной попытки рубки | :1307 |
| `LOGGING_BASE_CHANCE` | `35` | базовый шанс успеха без бонуса топора | :1308 |
| `LOGGING_AXE_BONUS_PER_RANK` | `15` | надбавка к шансу за ступень топора | :1309 |
| `LOGGING_CHANCE_CAP` | `90` | потолок шанса успеха | :1310 |
| `GATHER_BAG_SIZE` | `100` |  | :1313 |
| `LOGGING_AXE_SLIP_CHANCE` | `2` | шанс, что топор отскочит пилоту в плечо, % (целое — карточка мешка) | :1314 |
| `LOGGING_RESULT_DELAY` | `(7, 15)` | результат рубки через 7–15 секунд | :1315 |
| `LOGGING_AXE_NAME` | `'Топор'` |  | :1316 |
| `LOGGING_WOOD_NAME` | `'Бревна'` |  | :1317 |
| `LOGGING_PLANK_NAME` | `'Доска'` |  | :1323 |
| `LOGGING_FIREWOOD_NAME` | `'Пак дров'` |  | :1324 |
| `LOGGING_PLANK_YIELD` | `3` | досок из одного бревна | :1325 |
| `LOGGING_PLANK_FEE` | `15` | НМ за распил одного бревна (в казну) | :1326 |
| `LOGGING_FIREWOOD_YIELD` | `3` | паков дров из одного бревна | :1327 |
| `LOGGING_FIREWOOD_AP_COST` | `4` | ОД за рубку дров из одного бревна | :1328 |
| `LOGGING_SNAKE_KEY` | `'snake'` |  | :1332 |
| `LOGGING_OWL_KEY` | `'owl'` |  | :1333 |
| `LOGGING_SPOT` | `'logging'` |  | :1334 |
| `LOGGING_SNAKE_CHANCE` | `8.0` |  | :1335 |
| `LOGGING_SNAKE_PITY_TARGET` | `10` |  | :1336 |
| `LOGGING_OWL_CHANCE` | `3.0` |  | :1337 |
| `LOGGING_OWL_PITY_TARGET` | `24` |  | :1338 |
| `LOGGING_SNAKE_POISON_CHANCE` | `30` |  | :1340 |
| `LOGGING_SNAKE_POISON_DMG` | `2` |  | :1341 |
| `LOGGING_OWL_FLEE_HP` | `20` |  | :1345 |
| `LOGGING_OWL_BLIND_CHANCE` | `30` |  | :1346 |
| `LOGGING_OWL_BLIND_ROUNDS` | `4` |  | :1347 |
| `LOGGING_SNAKE_SEED` | `{'key': LOGGING_SNAKE_KEY, 'spot': LOGGING_SPOT, 'name': 'Лесная змея', 'hp': 30, 'dmg_min': 4, 'dmg_max': 8, 'dodge': 25, 'loss_ap': 10, 'chance': LOGGING_SNAKE_CHANCE, 'pity_target': LOGGING_SNAK…` |  | :1351 |
| `LOGGING_OWL_SEED` | `{'key': LOGGING_OWL_KEY, 'spot': LOGGING_SPOT, 'name': 'Неясыть', 'hp': 90, 'dmg_min': 7, 'dmg_max': 12, 'dodge': 30, 'loss_ap': 15, 'chance': LOGGING_OWL_CHANCE, 'pity_target': LOGGING_OWL_PITY_TA…` |  | :1381 |
| `LOGGING_ITEM_SEEDS` | `[(LOGGING_AXE_NAME, 'Крепкий лесорубский топор: без него к срубам не подпустят. Повышает шанс успешной рубки деревьев.', 300, 150, 1, 'mining', 0), (LOGGING_WOOD_NAME, 'Свежие срубленные брёвна из …` |  | :1413 |
| `LOGGING_SHOP_ITEMS` | `(LOGGING_AXE_NAME,)` |  | :1447 |
| `LOGGING_ENEMY_DROPS` | `('Змеиная кожа', 'Змеиный яд', 'Совиное перо')` |  | :1450 |
| `LOGGING_MARKET_RESOURCES` | `(LOGGING_PLANK_NAME, LOGGING_FIREWOOD_NAME)` |  | :1453 |
| `REPORT_DAILY_LIMIT` | `3` |  | :1455 |
| `REPORT_AUTO_APPROVE_TROOPS` | `100` |  | :1456 |
| `NEWS_PUBLISH_BONUS` | `10` |  | :1460 |
| `NEWS_PUBLISH_CAP` | `28` |  | :1461 |
| `ROLE_SALARY_PAY_DAY` | `28` |  | :1464 |
| `REPORT_DAILY_PAY_CAP` | `4000` |  | :1469 |
| `REPORT_MAX_TROOPS` | `1000000` |  | :1470 |
| `REPORT_MAX_REGION` | `38` | 0 = Столица, 1..38 регионы | :1471 |
| `REJECTED_REPORTS_FRESH_DAYS` | `7` |  | :1475 |
| `REJECTED_REPORTS_PAGE` | `8` |  | :1476 |
| `WALL_TEXT_MAX_LEN` | `40` | лимит символов на одно изречение | :1479 |
| `WALL_FREE_PER_DAY` | `2` | бесплатных сообщений в сутки | :1480 |
| `WALL_PAID_STEPS` | `[(3, 30), (3, 90), (3, 200)]` | далее платные ступени: (кол-во, цена НМ) | :1481 |
| `WALL_REVIEW_TOTAL` | `11` | максимум сообщений в сутки (2 + 3+3+3) | :1486 |
| `WALL_PAGE_SIZE` | `5` | постов на страницу стены | :1487 |
| `WALL_ARCHIVE_PAGE_SIZE` | `8` | записей архива стены на страницу списка | :1488 |
| `REPORT_ARCHIVE_PAGE` | `8` | отчётов на страницу архива МВД и в «Моих отчётах» | :1491 |
| `POLL_MAX_DAYS` | `10` | максимум дней, сколько живёт опрос. Не закрыл | :1494 |
| `POLL_VISIBLE` | `4` | сколько новейших опросов висит в меню голосования. | :1497 |
| `POLL_ARCHIVE_DAYS_PER_PAGE` | `5` | дней (дат) архива опросов на страницу списка | :1500 |
| `POLL_ARCHIVE_PER_DAY` | `6` | опросов под одним заголовком-днём | :1501 |
| `REP_SPEECH_MAX_LEN` | `100` | лимит символов одного обращения | :1504 |
| `REP_SPEECH_PER_DAY` | `2` | обращений в сутки от представителя | :1505 |
| `AUTO_PROMOTE_MAX_TROOPS` | `4040` |  | :1510 |

## Снежки (зима)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `SNOW_SEASON_START_MSK` | `'2026-12-01 10:00'` | начало сезона по МСК (оповещение и кнопка в городе) | :70 |

## Баф «Активный пилот»

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `WINTER_ROD_NAME` | `'Удочка для зимней рыбалки'` | зимой озеро во льду: заброс только через лунку этой удочкой | :79 |

## Древо Пламенного Круговорота (клановое расширение 'tree')

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `FIRE_TREE_CLAN_REQ_LAMPS` | `5` | сколько чланов с Лампой нужно для получения Древа | :426 |

## Суточный цикл Нордхайма

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `REPORT_DAY_START_HOUR` | `10` |  | :473 |

## КГБ и паспорта

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `PASSPORT_ITEM_NAME` | `'Паспорт Нордхайма'` |  | :542 |

## Дом Дуэлей (PvP-арена)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `DUEL_ZONES` | `('head', 'body', 'hands', 'legs')` |  | :605 |

## Рынок: слоты продажи

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `MARKET_BASE_SLOTS` | `1` | слоты без лицензии | :684 |

## Налог на недвижимость (НМ/мес)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `HOUSING_TAX` | `{'municipal': 0, 'studio': 20, 'apartment': 35, 'improved': 60, 'mansion': 100}` |  | :690 |

## Банк: лимит счёта туриста (НМ)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `TOURIST_BALANCE_LIMIT` | `200` |  | :700 |

## Данж: лимит хила (количество применений за забег)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `DUNGEON_HEAL_SOFT_LIMIT` | `6` | после этого — ×2/3 | :703 |

## Сброс протухших забегов подземелья

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `DUNGEON_RUN_STALE_SEC` | `3600` |  | :712 |

## Данж: побег и дымовая шашка

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `ESCAPE_BASE_CHANCE` | `25` |  | :720 |

## Второй уровень копи (решения владельца, 2026-12-02)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `MINE_L2_AP_COST` | `14` | база попытки второго уровня; скидки: кирка 2, баф, достижение «Шахты» | :1180 |

