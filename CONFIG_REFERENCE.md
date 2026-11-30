# Справочник констант `config.py`

> **Сгенерировано** `tools/export_config.py`. Перегенерация:
> `.venv\Scripts\python.exe tools/export_config.py`.
>
> Все модульные константы `config.py`, сгруппированные по секциям
> (комментариям-разделителям `# ── … ──`). Длинные значения усечены `…`;
> точное значение — в `config.py` по строке из первой колонки.

Всего констант: **392**; разделов: **13**.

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
| `FIRE_PUMPKIN_SEED_NAME` | `'Семечко тыквы'` | посадка в кадку / клан. сад | :77 |
| `FIRE_CROW_FEATHER_NAME` | `'Перо ворона'` | ресурс (дроп стража? — Ф5) | :78 |
| `FIRE_WIRE_NAME` | `'Моток железной проволоки'` | ингредиент трости | :79 |
| `FIRE_EGGS_NAME` | `'Яйца'` | ингредиент пирога (x2) | :80 |
| `FIRE_CROWN_NAME` | `'Огненный венец'` | голова: броня 2, лечение +25% | :81 |
| `FIRE_CLOAK_NAME` | `'Плащ Памяти'` | тело: броня 2, уклон +5% | :82 |
| `FIRE_GLOVES_NAME` | `'Перчатки стража посевов'` | руки: броня 2, уклон +3% | :83 |
| `FIRE_KEYS_NAME` | `'Вилы'` | оружие: +2 к удару, кровотечение | :84 |
| `FIRE_FLAME_DEVICE_NAME` | `'Ручное пламенеющее устройство'` | ингредиент трости | :85 |
| `FIRELAB_SCARECROW_SEED` | `{'key': 'scarecrow', 'spot': 'firelab', 'name': 'Пугало', 'hp': FIRELAB_SCARECROW_HP, 'dmg_min': FIRELAB_SCARECROW_DMG[0], 'dmg_max': FIRELAB_SCARECROW_DMG[1], 'dodge': FIRELAB_SCARECROW_DODGE, 'ar…` |  | :87 |
| `FIRELAB_APPLE_CHILD_SEED` | `{'key': 'apple_child', 'spot': 'firelab', 'name': 'Дитя Яблони', 'hp': FIRELAB_APPLE_CHILD_HP, 'dmg_min': FIRELAB_APPLE_CHILD_DMG[0], 'dmg_max': FIRELAB_APPLE_CHILD_DMG[1], 'dodge': FIRELAB_APPLE_C…` |  | :114 |
| `FIRELAB_CROW_SEED` | `{'key': 'crow', 'spot': 'firelab', 'name': 'Ворон', 'hp': FIRELAB_CROW_HP, 'dmg_min': FIRELAB_CROW_DMG[0], 'dmg_max': FIRELAB_CROW_DMG[1], 'dodge': FIRELAB_CROW_DODGE, 'loss_ap': 0, 'chance': 0, 'p…` |  | :141 |
| `FIRELAB_HUB_SEED` | `{'key': 'hub', 'spot': 'firelab', 'name': 'Хуб', 'hp': FIRELAB_HUB_HP, 'dmg_min': FIRELAB_HUB_DMG[0], 'dmg_max': FIRELAB_HUB_DMG[1], 'dodge': FIRELAB_HUB_DODGE, 'loss_ap': 0, 'chance': 0, 'pity_tar…` |  | :166 |
| `FIRELAB_PUMPKIN_SEED` | `{'key': 'pumpkin_boss', 'spot': 'firelab', 'name': 'Мощный Мистер Огненная Тыква', 'hp': FIRELAB_PUMPKIN_HP, 'dmg_min': FIRELAB_PUMPKIN_DMG[0], 'dmg_max': FIRELAB_PUMPKIN_DMG[1], 'dodge': FIRELAB_P…` |  | :193 |
| `FIRELAB_ENEMY_SEEDS` | `(FIRELAB_SCARECROW_SEED, FIRELAB_APPLE_CHILD_SEED, FIRELAB_CROW_SEED, FIRELAB_HUB_SEED, FIRELAB_PUMPKIN_SEED)` |  | :223 |
| `FIRE_EVENT_ENABLED` | `True` |  | :231 |
| `FIRE_EVENT_START` | `(2026, 10, 30, 0, 0)` | МСК, ночь на пятницу 30.10 | :232 |
| `FIRE_EVENT_DURATION_DAYS` | `7` | до ~00:00 МСК 6.11 (т.е. весь 5.11) | :233 |
| `FIRE_LAB_ENABLED` | `True` |  | :235 |
| `FIRE_EVENT_LAB_FEE` | `32` | вход в лабиринт, НМ | :236 |
| `FIRE_EVENT_MAX_ENTRIES_DAY` | `4` | максимум заходов за сутки | :237 |
| `FIRE_LAB_SESSION_TTL_SEC` | `3600` | неактивность: сессия закрывается автоматически (1 ч) | :238 |
| `FIRE_LAB_FORK_KEY` | `'city/fire_maze'` | развилка (вход/смерть/уход/финиш) | :241 |
| `FIRE_LAB_WELL_KEY` | `'city/fire_well'` | Колодец | :242 |
| `FIRE_LAB_TREE_KEY` | `'city/fire_tree'` | Древо Огня | :243 |
| `FIRE_LAB_SCARECROW_BLIND_P` | `0.15` | Пугало: «сено в лицо» — ослепление | :248 |
| `FIRE_LAB_APPLE_STUN_P` | `0.1` | Дитя Яблони: «яблочко» — оглушение | :249 |
| `FIRE_LAB_CROW_BLIND_P` | `0.15` | Ворон: ослепление (как сова) | :250 |
| `FIRE_LAB_HUB_SLOW_P` | `0.25` |  | :251 |
| `FIRE_LAB_HUB_SLOW_ROUNDS` | `3` |  | :252 |
| `FIRE_LAB_HUB_PLAYER_DODGE_PENALTY` | `35` |  | :253 |
| `FIRE_LAB_HUB_ENEMY_DODGE_BONUS` | `10` |  | :254 |
| `FIRE_LAB_BOSS_BURN_P` | `0.25` | Босс «Мистер Тыква»: поджиг игрока | :255 |
| `FIRE_LAB_BOSS_BURN_DMG` | `2` | −HP/ход | :256 |
| `FIRE_LAB_BOSS_BURN_ROUNDS` | `3` |  | :257 |
| `FIRE_LAB_BOSS_MAX` | `2` | максимум встреч с боссом за заход | :258 |
| `FIRE_LAB_ROOMS_MAX` | `25` | после 25 комнат-развилок выход автоматом | :259 |
| `FIRE_LAB_TIER_MAX` | `10` | кап усилений | :262 |
| `FIRE_LAB_TIER_HP_STEP` | `2` | +HP всем врагам за тир (1–4) | :263 |
| `FIRE_LAB_TIER_HP_LAST` | `8` | 5-й тир: разово +8 (итого +16) | :264 |
| `FIRE_LAB_TIER_HP_STEP_MID` | `4` | +HP всем врагам за тир (6–9) | :265 |
| `FIRE_LAB_TIER_HP_10` | `16` | 10-й тир: разово +16 | :266 |
| `FIRE_LAB_TIER_LOOT_STEP` | `0.02` | лут ×(1+2%) за тир (1–4, 6–9) | :267 |
| `FIRE_LAB_RARE_MIN_RARITY` | `3` | редкий лут = предмет с полем редкости >= 3 («Редкий» и выше) | :268 |
| `FIRE_LAB_RARE_TIER_BONUS` | `0.014` | редкий лут: +1.4 п.п. шанса за каждый тир (в долях) | :269 |
| `FIRE_LAB_TIER_LOOT_LAST` | `0.1` | 5-й и 10-й тиры: ×(1+10%) | :270 |
| `FIRE_LAB_WELL_MAX` | `3` | максимум посещений колодца за заход | :273 |
| `FIRE_LAB_TREE_MAX` | `1` | древо — раз за заход | :274 |
| `FIRE_LAB_ROOM_WEIGHTS` | `{(False, True): (('tree', 9), ('well', 6), ('enemy', 60)), (False, False): (('enemy', 65),), (True, True): (('tree', 9), ('well', 6), ('boss', 32), ('enemy', 41)), (True, False): (('boss', 32), ('e…` |  | :278 |
| `FIRE_TREE_DMG_BONUS_PCT` | `15` | +15% урона | :287 |
| `FIRE_TREE_REGEN_HP` | `1` | +1 HP после каждого удара игрока | :288 |
| `FIRE_LAB_PATTERN_WELL` | `('L', 'L', 'S', 'S')` | ЛЛПП → Колодец (до 3) | :292 |
| `FIRE_LAB_PATTERN_TREE` | `('L', 'L', 'S', 'S', 'R', 'R')` | ЛЛППНН → Древо Огня (1) | :293 |
| `FIRE_LAB_WELL_FISH_TRIES` | `6` | попыток рыбалки за один визит в Колодец | :296 |
| `FIRE_LAB_WELL_HEAL` | `50` | колодец: фиксированное лечение за визит, HP | :297 |
| `FIRE_LAB_WELL_AP` | `10` | колодец: восстановление ОД за визит (не выше максимума) | :298 |
| `FIRE_SET_REGEN_HP` | `1` | сет праздничной одежды+оружия: регенерация за ход в Лабиринте | :299 |
| `FIRE_EXCHANGE_ENABLED` | `True` |  | :302 |
| `FIRE_EXCHANGE_OFFERS` | `((FIRE_LAB_HAY_NAME, 3, FIRE_LAB_PIE_NAME, 1), (FIRE_LAB_BRANCH_NAME, 3, FIRE_LAB_CANDY_NAME, 1), (((FIRE_LAB_HAY_NAME, 15), (FIRE_LAB_BRANCH_NAME, 15)), 'Рецепт: Леденец из ягод', 1))` |  | :303 |
| `FIRE_LAB_FISH_DELAY` | `(7, 15)` | колодец: поклёвка через N секунд (как на озере) | :311 |
| `FIRE_LAB_NOBAIT_FIND_P` | `0.12` | колодец без наживки: шанс поднять что-то со дна (%/100) | :312 |
| `FIRE_LAB_NOBAIT_FIND` | `((FIRE_WIRE_NAME, 35), (FIRE_LAB_HAY_NAME, 65))` | что поднимается без наживки (вес) | :313 |
| `FIRE_LAB_FISH_OSETR_NAME` | `'Спектральная Латимерия'` | рыба 1 (rarity 2) | :318 |
| `FIRE_LAB_FISH_SOUL_NAME` | `'Скелетная Арована'` | рыба 2 (rarity 3) | :319 |
| `FIRE_LAB_FISH_CARP_NAME` | `'Пылающая Душа'` | рыба 3 (rarity 4, редкая) | :320 |
| `FIRE_LAB_FISH_TABLE` | `((FIRE_LAB_FISH_OSETR_NAME, 60), (FIRE_LAB_FISH_SOUL_NAME, 25), (FIRE_LAB_FISH_CARP_NAME, 15))` | взвешенный выбор улова | :321 |
| `FIRE_FISHER_ACH_KEY` | `'fire_fisher'` |  | :327 |
| `FIRE_FISHER_THRESHOLD` | `3` |  | :328 |
| `FIRE_FISHER_REWARD_NM` | `150` |  | :329 |
| `FIRE_LAB_PIE_HEAL` | `15` |  | :331 |
| `FIRE_LAB_CANDY_HEAL` | `12` |  | :332 |
| `FIRE_PUMPKIN_NAME` | `'Тыква'` | плод; ингредиент пирога | :336 |
| `FIRE_SUGAR_NAME` | `'Сахар'` | ингредиент пирога | :337 |
| `FIRE_KEYS_DMG` | `2` |  | :338 |
| `FIRE_KEYS_BLEED_P` | `10` |  | :339 |
| `FIRE_KEYS_BLEED_DMG` | `2` |  | :340 |
| `FIRE_CROWN_HEAL_BONUS_PCT` | `25` |  | :341 |
| `FIRE_CLOAK_DODGE` | `5` |  | :342 |
| `FIRE_GLOVES_DODGE` | `3` |  | :343 |
| `FIRE_CANE_NAME` | `'Обжигающая трость'` | оружие: удар 3, поджог 20% | :344 |
| `FIRE_CANE_DMG` | `3` |  | :345 |
| `FIRE_CANE_BURN_P` | `20` |  | :346 |
| `FIRE_CANE_BURN_DMG` | `2` |  | :347 |
| `FIRE_CANE_BURN_ROUNDS` | `3` |  | :348 |
| `FIRE_LANTERN_NAME` | `'Лампа Круговорота'` | награда за «Чтящего Предков» (Ф4б) | :349 |
| `FIRE_MUSHROOM_NAME` | `'Огненный гриб'` | гриб леса; только пожертвование | :352 |
| `FIRE_BERRY_NAME` | `'Горсть Пылающих ягод'` | ягода леса (прогалина); только пожертвование | :353 |
| `FIRE_ORE_NAME` | `'Пламенная руда'` | добыча шахты; только пожертвование | :354 |
| `FIRE_ORE_CHANCE` | `15` | % за один удар киркой | :355 |
| `FIRE_TALISMAN_NAME` | `'Талисман памяти'` | награда за полное пожертвование: +1 регенерация за ход | :356 |
| `FIRE_TALISMAN_REGEN` | `1` |  | :357 |
| `FIRE_SPOILED_FOOD_NAME` | `'Испорченная еда'` | один предмет для любой испорченной съедобной еды | :358 |
| `FIRE_TREE_DONATION` | `((FIRE_MUSHROOM_NAME, 2), (FIRE_BERRY_NAME, 2), (FIRE_ORE_NAME, 1))` |  | :360 |
| `FIRE_DONATION_ONLY` | `(FIRE_MUSHROOM_NAME, FIRE_BERRY_NAME, FIRE_ORE_NAME)` |  | :366 |
| `FIRE_AMBER_NAME` | `'Пламя Памяти'` | янтарь из Лампы (Ф4б), продам 100 НМ | :367 |
| `FIRE_LANTERN_MEDIT_AP` | `20` | 🪔 медитация раз в сутки | :368 |
| `FIRE_LANTERN_AMBER_DAYS` | `7` | янтарь раз в N суток | :369 |
| `FIRE_PREDKI_NAME` | `'Предания предков'` |  | :372 |
| `FIRE_PREDKI_HEAL` | `60` | +60 HP в бою | :373 |
| `FIRE_PREDKI_REGEN` | `50` | регенерация: 50% от лечения | :374 |
| `FIRE_PREDKI_REGEN_TURNS` | `4` | разлитая на 4 хода (нестандарт!) | :375 |
| `FIRE_PREDKI_DODGE_PCT` | `5` | суточный баф: уворот +5% | :376 |
| `FIRE_PREDKI_DODGE_HOURS` | `24` | длительность бафа (не продлевается) | :377 |
| `CLAN_BUILDING_TYPES` | `{'house': {'name': 'Дом Клана', 'slots': 2, 'max_level': 2, 'days': 2, 'price_nm': 3000, 'required': {'Доска': 60, 'Бревна': 20, 'Железная руда': 15}}, 'manor': {'name': 'Клановое поместье', 'slots…` |  | :379 |
| `CLAN_BUILDING_NO_RESOURCES_MULT` | `2` |  | :394 |
| `CLAN_EXPANSION_TYPES` | `('kitchen', 'workbench', 'shower', 'garden', 'library', 'shop', 'tree')` |  | :396 |
| `CLAN_EXPANSION_INFO` | `{'kitchen': {'name': 'Кухня', 'icon': '🍳', 'desc': 'Готовка по выученным рецептам; уровень задаёт доступные блюда.'}, 'workbench': {'name': 'Крафтовый стол', 'icon': '🛠', 'desc': 'Крафт снаряжения …` |  | :398 |
| `FIRE_TREE_CLAN_MEDIT_AP` | `20` | 🧘 медитация у Древа (в доп. к домашней) | :420 |
| `FIRE_TREE_CLAN_ESSENCE_NAME` | `'Эссенция Памяти'` |  | :421 |
| `FIRE_TREE_CLAN_ESSENCE_DAYS` | `30` | раз в 30 дней (от установки/сбора) | :422 |
| `FIRE_TREE_CLAN_ESSENCE_SELL` | `500` | продажа кристалла на скупке | :423 |
| `CLAN_EXPANSION_UPGRADE` | `{2: {'nm': 1500, 'required': {'Доска': 20, 'Железная руда': 10}}, 3: {'nm': 4000, 'required': {'Доска': 50, 'Железная руда': 30}}, 4: {'nm': 9000, 'required': {'Доска': 100, 'Железная руда': 60}}}` |  | :425 |
| `CLAN_SHOWER_AP_BY_LEVEL` | `{1: 25, 2: 50, 3: 75, 4: 100}` |  | :433 |
| `CLAN_SHOWER_SOBER_MINUTES` | `{1: 60, 2: 120, 3: 180, 4: 240}` |  | :434 |
| `CLAN_GARDEN_PLOTS` | `{1: 2, 2: 3, 3: 4, 4: 6}` |  | :436 |
| `CLAN_SHOP_DAILY_LIMIT` | `3` |  | :437 |
| `CLAN_SHOP_DISCOUNT` | `10` |  | :438 |
| `BOT_TOKEN` | `os.getenv('BOT_TOKEN')` |  | :440 |
| `ADMIN_IDS` | `[int(x) for x in os.getenv('ADMIN_IDS', '').split(',') if x.strip()]` |  | :441 |
| `_news_raw` | `os.getenv('NEWS_CHAT_ID', '').strip()` |  | :444 |
| `NEWS_CHAT_ID` | `int(_news_raw) if _news_raw.lstrip('-').isdigit() else None` |  | :445 |
| `DB_PATH` | `os.getenv('DATABASE_PATH', 'database/nordmark.db')` |  | :448 |
| `FSM_STORAGE_PATH` | `os.getenv('FSM_STORAGE_PATH', '').strip() or os.path.join(os.path.dirname(os.path.abspath(DB_PATH)), 'fsm')` |  | :457 |
| `REPORT_DAY_START_MINUTE` | `0` |  | :467 |
| `RANKS` | `[('Рекрут', 0), ('Рядовой', 100), ('Ефрейтор', 350), ('Капрал', 500), ('Сержант', 850), ('Старший Сержант', 1500), ('Лейтенант', 2500), ('Старший Лейтенант', 4040), ('Капитан', 6000), ('Майор', 850…` |  | :469 |
| `MAX_SELF_RANK_TROOPS` | `4040` |  | :490 |
| `ACTIVITY_XP_DAILY_CAP` | `50` |  | :495 |
| `ACTIVITY_XP_LIGHT_CUTOFF_RANK` | `'Старший Сержант'` |  | :498 |
| `ACTIVITY_XP_MINE_ORE` | `4` | удачный удар киркой (руда, огненная руда) до Старшего Сержанта | :499 |
| `ACTIVITY_XP_MINE_ORE_SENIOR` | `2` | то же с Старшего Сержанта и выше | :500 |
| `ACTIVITY_XP_LOGGING_WOOD` | `4` | удачная рубка (бревно) до Старшего Сержанта, сильное | :501 |
| `ACTIVITY_XP_LOGGING_WOOD_SENIOR` | `2` | то же с Старшего Сержанта и выше | :502 |
| `ACTIVITY_XP_FOREST_FIND` | `1` | найденный гриб или ягода, лёгкое | :503 |
| `ACTIVITY_XP_FISH_CATCH` | `1` | удачная поклёвка в озере и водохранилище, лёгкое | :504 |
| `ACTIVITY_XP_DUNGEON_ENEMY` | `1` | обычный враг в подземелье, сильное | :505 |
| `ACTIVITY_XP_DUNGEON_BOSS` | `2` | капитан или король в подземелье, сильное | :506 |
| `ACTIVITY_XP_BEASTS` | `{'boar': (1, False), 'bear': (2, False), 'mollusk': (1, True), 'bat': (1, True), 'snake': (1, True), 'owl': (1, True)}` |  | :510 |
| `AUTO_RANK_NAMES` | `('Рекрут', 'Рядовой', 'Ефрейтор', 'Капрал', 'Сержант', 'Старший Сержант', 'Лейтенант', 'Старший Лейтенант')` |  | :520 |
| `AWARD_MAX_SHOP_DISCOUNT` | `40` |  | :527 |
| `AWARD_MIN_REPORT_TAX` | `5` |  | :528 |
| `REPORT_TAX_MIN_PERCENT` | `5` |  | :530 |
| `PASSPORT_CATEGORY` | `'documents'` |  | :536 |
| `RANK_STATUS_TAGS` | `{'Ефрейтор': 'pilot2', 'Старший Сержант': 'pilot1', 'Старший Лейтенант': 'veteran', 'Майор': 'master_pilot', 'Полковник': 'ace'}` |  | :538 |
| `LEGIONER_ACCESS_CAP_ORDER` | `5` |  | :551 |
| `RANK_DAMAGE_TIERS` | `{'ace': (4, 8), 'master_pilot': (3, 5), 'veteran': (2, 4), 'pilot1': (1, 3), 'pilot2': (1, 2), 'recruit': (1, 1), 'tourist': (0, 1)}` |  | :557 |
| `RANK_CRIT_CHANCE` | `{'ace': 7.5, 'master_pilot': 6.0, 'veteran': 4.5, 'pilot1': 3.0, 'pilot2': 1.5, 'recruit': 0.0, 'tourist': 0.0}` |  | :575 |
| `PILOT_CRIT_MULT` | `1.4` |  | :589 |
| `PILOT_NO_WEAPON_DMG` | `(1, 1)` |  | :592 |
| `DUEL_ZONE_LABELS` | `{'head': 'Голова', 'body': 'Тело', 'hands': 'Руки', 'legs': 'Ноги'}` |  | :599 |
| `DUEL_ZONE_EMOJI` | `{'head': '🧠', 'body': '🫀', 'hands': '✊', 'legs': '🦵'}` |  | :605 |
| `DUEL_AP_COST` | `15` | списывается с обоих при старте боя | :611 |
| `DUEL_RATING_WIN` | `2` | рейтинг за победу | :612 |
| `DUEL_RATING_LOSS` | `-3` | рейтинг за поражение | :613 |
| `DUEL_RATING_DRAW` | `0` | рейтинг за ничью | :614 |
| `DUEL_RATING_FORFEIT` | `-1` | рейтинг тому, кто покинул бой («Покинуть дуэль») | :615 |
| `DUEL_RATING_FORFEIT_WIN` | `1` | рейтинг сопернику, если противник покинул бой (меньше чистой победы) | :616 |
| `DUEL_MIN_DAMAGE` | `1` | минимум урона за попавший (не уклонённый) удар | :617 |
| `DUEL_GUARD_REDUCTION` | `0.5` | доля урона, остающаяся при угаданной зоне защиты | :618 |
| `DUEL_HEAL_BETWEEN` | `0` | восстановление HP между раундами (пока нет) | :619 |
| `DUEL_CHALLENGE_TIMEOUT_SEC` | `120` | сколько живёт неотвеченный вызов | :620 |
| `DUEL_STALE_SEC` | `1800` | зависшая дуэль авто-завершается как void | :621 |
| `DUEL_GLOVES_NAME` | `'Дуэльные перчатки'` |  | :622 |
| `DUEL_GLOVES_DAMAGE` | `7` |  | :623 |
| `DUEL_GLOVES_PRICE` | `200` |  | :624 |
| `DUEL_GLOVES_SELL` | `100` |  | :625 |
| `DUEL_CLUB_CARD_NAME` | `'Клубная карта «Дом Дуэлей»'` |  | :626 |
| `DUEL_CLUB_CARD_PRICE` | `150` |  | :627 |
| `DUEL_CLUB_CARD_SELL` | `75` |  | :628 |
| `DUEL_CLUB_CARD_DAYS` | `30` |  | :629 |
| `DUEL_ACCESS_TAG` | `'pilot2'` |  | :632 |
| `RARITY_LEVELS` | `{1: 'Обычный', 2: 'Качественный', 3: 'Редкий', 4: 'Шедевр', 5: 'Легендарный'}` |  | :634 |
| `SALE_CONFIRM_MIN_RARITY` | `3` |  | :643 |
| `RARITY_EMOJI` | `{1: '⬜', 2: '🟩', 3: '🟦', 4: '🟪', 5: '🟧'}` |  | :645 |
| `ITEM_CATEGORIES` | `{'documents': 'Документы', 'weapon': 'Оружие', 'consumable': 'Расходники', 'building': 'Недвижимость', 'housing': 'Жильё', 'furniture': 'Мебель и расширения', 'seeds': 'Семена', 'equipment': 'Одежд…` |  | :653 |
| `MARKET_LICENSE_SLOTS` | `2` | доп. слоты при активной лицензии | :678 |
| `MARKET_LICENSE_DAYS` | `30` | срок действия лицензии (дней) | :679 |
| `MARKET_LICENSE_PRICE` | `500` | цена лицензии в НМ | :680 |
| `DUNGEON_HEAL_HARD_LIMIT` | `10` | после этого — ×1/2 | :697 |
| `DUNGEON_HEAL_SOFT_MULT` | `2 / 3` |  | :698 |
| `DUNGEON_HEAL_HARD_MULT` | `1 / 2` |  | :699 |
| `ESCAPE_HP_BONUS` | `20` |  | :714 |
| `DUNGEON_SMOKE_ESCAPE` | `95` |  | :715 |
| `DUNGEON_SMOKE_MAX` | `2` |  | :716 |
| `DUNGEON_ESCAPE_DRUNK_MULT` | `0.5` |  | :719 |
| `AP_MAX` | `150` |  | :721 |
| `AP_DAILY_RECOVERY` | `100` |  | :722 |
| `AP_BONUS_FROM_CONSUMABLE` | `50` |  | :723 |
| `AP_DAILY_RESTORE_LIMIT` | `150` |  | :728 |
| `AP_EXHAUSTED_MINUTES` | `2880` | 2 суток | :729 |
| `AP_EXHAUSTED_DAILY_RECOVERY` | `75` | суточное восстановление в «истощении» | :730 |
| `AP_EXHAUSTED_MAX_AP` | `90` | максимум ОД в «истощении» | :731 |
| `FIRE_LANTERN_EXHAUST_REDUCE_PCT` | `50` |  | :733 |
| `SEAWEED_DAILY_LIMIT` | `6` |  | :736 |
| `DIGESTIVE_UPSET_MINUTES` | `1440` | 24 часа | :737 |
| `ALCOHOL_WEAK_DRUNK_LIMIT` | `3` |  | :742 |
| `ALCOHOL_WEAK_VERY_DRUNK_LIMIT` | `6` |  | :743 |
| `ALCOHOL_STRONG_DRUNK_LIMIT` | `1` |  | :745 |
| `ALCOHOL_STRONG_VERY_DRUNK_LIMIT` | `2` |  | :746 |
| `DRUNK_MINUTES` | `60` |  | :747 |
| `VERY_DRUNK_MINUTES` | `360` | 6 часов | :748 |
| `DRINK_EFFECT_LABELS` | `{'alcohol_weak': '🍺 Слабоалкогольный: 3 шт/сутки — «пьян», 6 — «очень пьян»', 'alcohol_strong': '🥃 Крепкий алкоголь: 1 шт — «пьян», 2 — «очень пьян»', 'indigestion': '🤢 Вызывает «несварение» на сут…` |  | :751 |
| `SPECIAL_DEPT_CODE_MIN_LEN` | `4` |  | :762 |
| `SPECIAL_DEPT_CODE_MAX_LEN` | `8` |  | :763 |
| `SPECIAL_DEPT_ATTEMPTS_LIMIT` | `3` | ошибок кода подряд | :764 |
| `SPECIAL_DEPT_BLOCK_MINUTES` | `1440` | бан на 24 часа после 3 ошибок | :765 |
| `FISH_AP_COST` | `3` | стоимость одного заброса удочки | :768 |
| `FISH_BAIT_SEAWEED_CHANCE` | `4` |  | :771 |
| `RESERVOIR_AP_COST` | `5` |  | :776 |
| `FISH_WEIGHTS` | `[{'key': 'small', 'label': 'Мелкая', 'mult': 1.0, 'chance': 40}, {'key': 'medium', 'label': 'Средняя', 'mult': 1.15, 'chance': 40}, {'key': 'large', 'label': 'Большая', 'mult': 1.25, 'chance': 20}]` |  | :781 |
| `FISH_TREASURY_SALE_MULT` | `0.5` |  | :789 |
| `FISH_TREASURY_DAILY_LIMIT` | `500` |  | :795 |
| `FRIED_FISH_NAMES` | `('Жареный сиг', 'Жареный муксун', 'Жареный чир', 'Жареный налим', 'Жареный сом', 'Жареный угорь', 'Жареный форель')` |  | :799 |
| `FOREST_AP_COST` | `4` | запасной цена поиска, если у зоны нет ap_cost в БД | :805 |
| `FOREST_RESULT_DELAY` | `(5, 10)` | результат поиска через 5–10 секунд | :808 |
| `FOREST_SOLD_DAILY_LIMIT` | `250` |  | :813 |
| `FOREST_ALLOW_TOURISTS` | `False` |  | :818 |
| `FOREST_BOAR_PITY_TARGET` | `12` |  | :821 |
| `FOREST_BOAR_CHANCE` | `4.0` |  | :825 |
| `CALLSIGN_PRICE` | `500` |  | :827 |
| `PILOT_BASE_HP` | `100` |  | :829 |
| `FOREST_BOAR_HP` | `40` |  | :834 |
| `FOREST_BOAR_DMG` | `(4, 7)` |  | :835 |
| `FOREST_BOAR_DODGE` | `15` |  | :836 |
| `FOREST_BOAR_LOSS_AP` | `10` |  | :838 |
| `FOREST_BOAR_LOOT` | `[('Мясо кабана', 50), ('Шкура кабана', 20), ('Клык кабана', 10), ('', 20)]` |  | :840 |
| `FOREST_WHITE_WOLF_HP` | `120` |  | :852 |
| `FOREST_WHITE_WOLF_DMG` | `(7, 12)` |  | :853 |
| `FOREST_WHITE_WOLF_DODGE` | `20` |  | :854 |
| `FOREST_WHITE_WOLF_LOSS_AP` | `15` |  | :856 |
| `FOREST_WHITE_WOLF_CHANCE` | `2.0` |  | :857 |
| `FOREST_WHITE_WOLF_PITY_TARGET` | `36` |  | :860 |
| `FOREST_WHITE_WOLF_BLEED_CHANCE` | `30` |  | :862 |
| `FOREST_WHITE_WOLF_BLEED_DMG` | `3` |  | :863 |
| `FOREST_WHITE_WOLF_AUTOWIN_HP` | `20` |  | :865 |
| `FOREST_WHITE_WOLF_SMALL_BLESSING` | `'внимание севера'` |  | :867 |
| `FOREST_WHITE_WOLF_BIG_BLESSING` | `'благословение севера'` |  | :868 |
| `FOREST_BOAR_SEED` | `{'key': 'boar', 'spot': 'forest', 'name': 'Дикий кабан', 'hp': FOREST_BOAR_HP, 'dmg_min': FOREST_BOAR_DMG[0], 'dmg_max': FOREST_BOAR_DMG[1], 'dodge': FOREST_BOAR_DODGE, 'loss_ap': FOREST_BOAR_LOSS_…` |  | :875 |
| `FOREST_WHITE_WOLF_SEED` | `{'key': 'white_wolf', 'spot': 'forest', 'name': 'Белый Волк Севера', 'hp': FOREST_WHITE_WOLF_HP, 'dmg_min': FOREST_WHITE_WOLF_DMG[0], 'dmg_max': FOREST_WHITE_WOLF_DMG[1], 'dodge': FOREST_WHITE_WOLF…` |  | :900 |
| `FOREST_BERRY_BLUEBERRY` | `'Горсть черники'` |  | :928 |
| `FOREST_BERRY_RASPBERRY` | `'Горсть малины'` |  | :929 |
| `FOREST_BERRY_STRAWBERRY` | `'Горсть земляники'` |  | :930 |
| `FOREST_BEAR_SKIN_NAME` | `'Шкура медведя'` |  | :931 |
| `FOREST_BERRY_TABLE` | `{'glade': ((FOREST_BERRY_BLUEBERRY, 50),), 'clearing': ((FOREST_BERRY_BLUEBERRY, 40), (FOREST_BERRY_RASPBERRY, 25), (FOREST_BERRY_STRAWBERRY, 20), ('bear', 5), (FIRE_BERRY_NAME, 10))}` |  | :934 |
| `FOREST_BEAR_SEED` | `{'key': 'bear', 'spot': 'forest', 'name': 'Медведь', 'hp': round(FOREST_BOAR_HP * 1.5), 'dmg_min': round(FOREST_BOAR_DMG[0] * 1.5), 'dmg_max': round(FOREST_BOAR_DMG[1] * 1.5), 'dodge': FOREST_BOAR_…` |  | :941 |
| `CLAN_CAPE_NAME` | `'Клановая накидка'` |  | :963 |
| `CLAN_CAPE_DODGE` | `2` | +% уклонения, пока накидка надета | :964 |
| `MOLLUSK_SEED` | `{'key': 'mollusk', 'spot': 'reservoir', 'name': 'Мутировавший моллюск', 'hp': 24, 'dmg_min': 5, 'dmg_max': 9, 'dodge': 20, 'loss_ap': 12, 'chance': 4, 'pity_target': 0, 'reward_nm': 0, 'photo_key':…` |  | :967 |
| `MOLLUSK_ITEM_SEEDS` | `[('Мясо моллюска', 'Плотное мясо мутировавшего моллюска. В сыром виде есть нельзя — прожарь на кухне.', 120, 60, 2, 'resource', 0), ('Жемчужина', 'Редчайшая жемчужина из раковины мутировавшего молл…` |  | :990 |
| `MOLLUSK_ENEMY_DROPS` | `('Мясо моллюска', 'Жемчужина')` |  | :1005 |
| `MINE_AP_COST` | `12` | стоимость одной попытки добычи | :1014 |
| `MINE_BASE_CHANCE` | `60` | базовый шанс успеха без бонуса кирки (PLAN:432) | :1015 |
| `MINE_PICKAXE_BONUS_BY_RANK` | `(5, 10, 20, 30)` |  | :1017 |
| `MINE_CHANCE_CAP` | `90` | потолок шанса успеха | :1018 |
| `MINE_RESULT_DELAY` | `(7, 15)` | результат добычи через 7–15 секунд | :1019 |
| `MINE_REQUIRED_STATUS` | `'pilot1'` | вход в копь — с «Пилота 1 класса» | :1020 |
| `MINE_GEM_CAP` | `1` | из самоцветов за бой выпадает не больше одного | :1021 |
| `MINE_PICKAXE_NAME` | `'Кирка'` |  | :1022 |
| `MINE_ORE_NAME` | `'Железная руда'` |  | :1023 |
| `MINE_LEVEL2_ORE_TARGET` | `1000` |  | :1025 |
| `MINE_COAL_NAME` | `'Уголь'` |  | :1028 |
| `MINE_SALT_ORE_NAME` | `'Солевая руда'` |  | :1029 |
| `MINE_DOLOMITE_NAME` | `'Доломит'` |  | :1030 |
| `MINE_PYRITE_NAME` | `'Пирит'` |  | :1031 |
| `MINE_ORE_WEIGHTS_BY_RANK` | `{1: {MINE_COAL_NAME: 26, MINE_ORE_NAME: 17, MINE_SALT_ORE_NAME: 12, MINE_DOLOMITE_NAME: 7, MINE_PYRITE_NAME: 3}, 2: {MINE_COAL_NAME: 20, MINE_ORE_NAME: 16, MINE_SALT_ORE_NAME: 18, MINE_DOLOMITE_NAM…` |  | :1032 |
| `MINE_MARKET_ORES` | `(MINE_ORE_NAME, MINE_COAL_NAME, MINE_SALT_ORE_NAME, MINE_DOLOMITE_NAME, MINE_PYRITE_NAME)` |  | :1040 |
| `MARKET_PACK_SIZES` | `{MINE_ORE_NAME: 5, MINE_COAL_NAME: 5, MINE_SALT_ORE_NAME: 5, MINE_DOLOMITE_NAME: 5, MINE_PYRITE_NAME: 5}` |  | :1042 |
| `MINE_BAT_KEY` | `'bat'` |  | :1046 |
| `MINE_BAT_SPOT` | `'iron'` |  | :1047 |
| `MINE_BAT_CHANCE` | `7.0` |  | :1048 |
| `MINE_BAT_PITY_TARGET` | `12` |  | :1049 |
| `MINE_BAT_SEED` | `{'key': MINE_BAT_KEY, 'spot': MINE_BAT_SPOT, 'name': 'Летучая мышь', 'hp': 22, 'dmg_min': 3, 'dmg_max': 7, 'dodge': 35, 'loss_ap': 15, 'chance': MINE_BAT_CHANCE, 'pity_target': MINE_BAT_PITY_TARGET…` |  | :1054 |
| `MINE_ITEM_SEEDS` | `[(MINE_PICKAXE_NAME, 'Простая кирка шахтёра: без неё в штольню не сунешься, а с ней порода поддаётся легче. Повышает шанс успешной добычи руды.', 300, 150, 1, 'mining', 0), (MINE_ORE_NAME, 'Кусок ж…` |  | :1080 |
| `MINE_SHOP_ITEMS` | `(MINE_PICKAXE_NAME,)` |  | :1113 |
| `MINE_ENEMY_DROPS` | `('Изумруд', 'Рубин', 'Сапфир')` |  | :1116 |
| `ON_HIT_EFFECTS` | `{'bleed': {'emoji': '🩸', 'title': 'Кровотечение', 'until_battle_end': True, 'params': (('chance', 'Шанс наложить, %', 'percent'), ('dmg', 'Урон, HP за ход', 'int')), 'hint': 'Раны сочатся кровью ка…` |  | :1125 |
| `ON_HIT_KIND_ORDER` | `('bleed', 'poison', 'frostbite', 'state', 'lifesteal', 'armor_pierce')` |  | :1189 |
| `ON_HIT_STATE_ROUNDS` | `{'оглушён': 3, 'ослеплён': 4}` |  | :1191 |
| `CLAN_ROLES` | `{'leader': '👑 Глава клана', 'seneschal': '🛡 Сенешаль клана', 'banner': '🚩 Знаменосец клана', 'elder': '⭐ Старшина', 'member': '▪️ Пилот клана'}` |  | :1197 |
| `CLAN_ROLE_ORDER` | `('leader', 'seneschal', 'banner', 'elder', 'member')` |  | :1204 |
| `LOGGING_AP_COST` | `12` | стоимость одной попытки рубки | :1210 |
| `LOGGING_BASE_CHANCE` | `35` | базовый шанс успеха без бонуса топора | :1211 |
| `LOGGING_AXE_BONUS_PER_RANK` | `15` | надбавка к шансу за ступень топора | :1212 |
| `LOGGING_CHANCE_CAP` | `90` | потолок шанса успеха | :1213 |
| `GATHER_BAG_SIZE` | `100` |  | :1216 |
| `LOGGING_AXE_SLIP_CHANCE` | `2` | шанс, что топор отскочит пилоту в плечо, % (целое — карточка мешка) | :1217 |
| `LOGGING_RESULT_DELAY` | `(7, 15)` | результат рубки через 7–15 секунд | :1218 |
| `LOGGING_AXE_NAME` | `'Топор'` |  | :1219 |
| `LOGGING_WOOD_NAME` | `'Бревна'` |  | :1220 |
| `LOGGING_PLANK_NAME` | `'Доска'` |  | :1226 |
| `LOGGING_FIREWOOD_NAME` | `'Пак дров'` |  | :1227 |
| `LOGGING_PLANK_YIELD` | `3` | досок из одного бревна | :1228 |
| `LOGGING_PLANK_FEE` | `15` | НМ за распил одного бревна (в казну) | :1229 |
| `LOGGING_FIREWOOD_YIELD` | `3` | паков дров из одного бревна | :1230 |
| `LOGGING_FIREWOOD_AP_COST` | `4` | ОД за рубку дров из одного бревна | :1231 |
| `LOGGING_SNAKE_KEY` | `'snake'` |  | :1235 |
| `LOGGING_OWL_KEY` | `'owl'` |  | :1236 |
| `LOGGING_SPOT` | `'logging'` |  | :1237 |
| `LOGGING_SNAKE_CHANCE` | `8.0` |  | :1238 |
| `LOGGING_SNAKE_PITY_TARGET` | `10` |  | :1239 |
| `LOGGING_OWL_CHANCE` | `3.0` |  | :1240 |
| `LOGGING_OWL_PITY_TARGET` | `24` |  | :1241 |
| `LOGGING_SNAKE_POISON_CHANCE` | `30` |  | :1243 |
| `LOGGING_SNAKE_POISON_DMG` | `2` |  | :1244 |
| `LOGGING_OWL_FLEE_HP` | `20` |  | :1248 |
| `LOGGING_OWL_BLIND_CHANCE` | `30` |  | :1249 |
| `LOGGING_OWL_BLIND_ROUNDS` | `4` |  | :1250 |
| `LOGGING_SNAKE_SEED` | `{'key': LOGGING_SNAKE_KEY, 'spot': LOGGING_SPOT, 'name': 'Лесная змея', 'hp': 30, 'dmg_min': 4, 'dmg_max': 8, 'dodge': 25, 'loss_ap': 10, 'chance': LOGGING_SNAKE_CHANCE, 'pity_target': LOGGING_SNAK…` |  | :1254 |
| `LOGGING_OWL_SEED` | `{'key': LOGGING_OWL_KEY, 'spot': LOGGING_SPOT, 'name': 'Неясыть', 'hp': 90, 'dmg_min': 7, 'dmg_max': 12, 'dodge': 30, 'loss_ap': 15, 'chance': LOGGING_OWL_CHANCE, 'pity_target': LOGGING_OWL_PITY_TA…` |  | :1284 |
| `LOGGING_ITEM_SEEDS` | `[(LOGGING_AXE_NAME, 'Крепкий лесорубский топор: без него к срубам не подпустят. Повышает шанс успешной рубки деревьев.', 300, 150, 1, 'mining', 0), (LOGGING_WOOD_NAME, 'Свежие срубленные брёвна из …` |  | :1316 |
| `LOGGING_SHOP_ITEMS` | `(LOGGING_AXE_NAME,)` |  | :1350 |
| `LOGGING_ENEMY_DROPS` | `('Змеиная кожа', 'Змеиный яд', 'Совиное перо')` |  | :1353 |
| `LOGGING_MARKET_RESOURCES` | `(LOGGING_PLANK_NAME, LOGGING_FIREWOOD_NAME)` |  | :1356 |
| `REPORT_DAILY_LIMIT` | `3` |  | :1358 |
| `REPORT_AUTO_APPROVE_TROOPS` | `100` |  | :1359 |
| `NEWS_PUBLISH_BONUS` | `10` |  | :1363 |
| `NEWS_PUBLISH_CAP` | `28` |  | :1364 |
| `ROLE_SALARY_PAY_DAY` | `28` |  | :1367 |
| `REPORT_DAILY_PAY_CAP` | `4000` |  | :1372 |
| `REPORT_MAX_TROOPS` | `1000000` |  | :1373 |
| `REPORT_MAX_REGION` | `38` | 0 = Столица, 1..38 регионы | :1374 |
| `REJECTED_REPORTS_FRESH_DAYS` | `7` |  | :1378 |
| `REJECTED_REPORTS_PAGE` | `8` |  | :1379 |
| `WALL_TEXT_MAX_LEN` | `40` | лимит символов на одно изречение | :1382 |
| `WALL_FREE_PER_DAY` | `2` | бесплатных сообщений в сутки | :1383 |
| `WALL_PAID_STEPS` | `[(3, 30), (3, 90), (3, 200)]` | далее платные ступени: (кол-во, цена НМ) | :1384 |
| `WALL_REVIEW_TOTAL` | `11` | максимум сообщений в сутки (2 + 3+3+3) | :1389 |
| `WALL_PAGE_SIZE` | `5` | постов на страницу стены | :1390 |
| `WALL_ARCHIVE_PAGE_SIZE` | `8` | записей архива стены на страницу списка | :1391 |
| `REPORT_ARCHIVE_PAGE` | `8` | отчётов на страницу архива МВД и в «Моих отчётах» | :1394 |
| `POLL_MAX_DAYS` | `10` | максимум дней, сколько живёт опрос. Не закрыл | :1397 |
| `POLL_VISIBLE` | `4` | сколько новейших опросов висит в меню голосования. | :1400 |
| `POLL_ARCHIVE_DAYS_PER_PAGE` | `5` | дней (дат) архива опросов на страницу списка | :1403 |
| `POLL_ARCHIVE_PER_DAY` | `6` | опросов под одним заголовком-днём | :1404 |
| `REP_SPEECH_MAX_LEN` | `100` | лимит символов одного обращения | :1407 |
| `REP_SPEECH_PER_DAY` | `2` | обращений в сутки от представителя | :1408 |
| `AUTO_PROMOTE_MAX_TROOPS` | `4040` |  | :1413 |

## Снежки (зима)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `SNOW_SEASON_START_MSK` | `'2026-12-01 10:00'` | начало сезона по МСК (оповещение и кнопка в городе) | :70 |

## Древо Пламенного Круговорота (клановое расширение 'tree')

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `FIRE_TREE_CLAN_REQ_LAMPS` | `5` | сколько чланов с Лампой нужно для получения Древа | :419 |

## Суточный цикл Нордхайма

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `REPORT_DAY_START_HOUR` | `10` |  | :466 |

## КГБ и паспорта

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `PASSPORT_ITEM_NAME` | `'Паспорт Нордхайма'` |  | :535 |

## Дом Дуэлей (PvP-арена)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `DUEL_ZONES` | `('head', 'body', 'hands', 'legs')` |  | :598 |

## Рынок: слоты продажи

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `MARKET_BASE_SLOTS` | `1` | слоты без лицензии | :677 |

## Налог на недвижимость (НМ/мес)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `HOUSING_TAX` | `{'municipal': 0, 'studio': 20, 'apartment': 35, 'improved': 60, 'mansion': 100}` |  | :683 |

## Банк: лимит счёта туриста (НМ)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `TOURIST_BALANCE_LIMIT` | `200` |  | :693 |

## Данж: лимит хила (количество применений за забег)

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `DUNGEON_HEAL_SOFT_LIMIT` | `6` | после этого — ×2/3 | :696 |

## Сброс протухших забегов подземелья

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `DUNGEON_RUN_STALE_SEC` | `3600` |  | :705 |

## Данж: побег и дымовая шашка

| Константа | Значение | Комментарий | config.py |
|---|---|---|---|
| `ESCAPE_BASE_CHANCE` | `25` |  | :713 |

