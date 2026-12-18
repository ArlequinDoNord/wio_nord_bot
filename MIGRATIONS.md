# История миграций базы данных

> **Сгенерировано** `tools/export_migrations.py`. Перегенерация:
> `.venv\Scripts\python.exe tools/export_migrations.py`.
>
> Схема эволюционирует **аддитивно**: новые колонки добавляются в `init_db()`
> через `_ensure_column(...)` (проверяет `PRAGMA table_info` и делает
> `ALTER TABLE ADD COLUMN`, если колонки нет). Повторный запуск безопасен.
> Засевы данных (`ensure_*`/`seed_*`) идемпотентны и вызываются из `main.py`
> при каждом старте.

## 1. Колоночные миграции `_ensure_column`

Всего вызовов: **213**; таблиц: **31**.

| Таблица | Колонка | Тип / значение по умолчанию | db.py |
|---|---|---|---|
| `awards` | `achievement_key` | `TEXT DEFAULT NULL` | :1556 |
| `awards` | `achievement_level` | `INTEGER DEFAULT 0` | :1557 |
| `awards` | `bonus_attack` | `INTEGER DEFAULT 0` | :1535 |
| `awards` | `bonus_crit` | `INTEGER DEFAULT 0` | :1542 |
| `awards` | `bonus_defense` | `INTEGER DEFAULT 0` | :1536 |
| `awards` | `bonus_dodge` | `INTEGER DEFAULT 0` | :1537 |
| `awards` | `bonus_fishing` | `INTEGER DEFAULT 0` | :1538 |
| `awards` | `bonus_hp` | `INTEGER DEFAULT 0` | :1539 |
| `awards` | `bonus_json` | `TEXT DEFAULT '{}'` | :1558 |
| `awards` | `bonus_report_tax` | `INTEGER DEFAULT 0` | :1546 |
| `awards` | `bonus_shop_discount` | `INTEGER DEFAULT 0` | :1545 |
| `awards` | `image` | `TEXT` | :1534 |
| `awards` | `monthly_nm` | `INTEGER DEFAULT 0` | :1550 |
| `awards` | `reward_nm` | `INTEGER DEFAULT 0` | :1549 |
| `buildings` | `required_status` | `TEXT` | :1269 |
| `clan_buildings` | `building_photo_file_id` | `TEXT` | :2057 |
| `clan_members` | `role` | `TEXT NOT NULL DEFAULT 'member'` | :1271 |
| `clans` | `tree_amber_at` | `TEXT DEFAULT NULL` | :1605 |
| `dungeon_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1448 |
| `dungeon_enemies` | `admin_tuned` | `INTEGER DEFAULT 0` | :1486 |
| `dungeon_enemies` | `armor` | `INTEGER DEFAULT 0` | :1444 |
| `dungeon_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1743 |
| `dungeon_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1744 |
| `dungeon_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1446 |
| `dungeon_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1447 |
| `dungeon_enemies` | `damage_max` | `INTEGER DEFAULT 0` | :1443 |
| `dungeon_enemies` | `damage_min` | `INTEGER DEFAULT 0` | :1442 |
| `dungeon_enemies` | `description` | `TEXT` | :1440 |
| `dungeon_enemies` | `dodge` | `INTEGER DEFAULT 0` | :1441 |
| `dungeon_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1445 |
| `dungeon_enemies` | `drops` | `TEXT DEFAULT '[]'` | :1436 |
| `dungeon_enemies` | `effect_resist` | `TEXT DEFAULT NULL` | :1483 |
| `dungeon_enemies` | `frostbite_chance` | `INTEGER DEFAULT 0` | :1745 |
| `dungeon_enemies` | `image` | `TEXT` | :1437 |
| `dungeon_enemies` | `poison_chance` | `INTEGER DEFAULT 0` | :1438 |
| `dungeon_enemies` | `poison_dmg` | `INTEGER DEFAULT 0` | :1439 |
| `dungeons` | `is_training` | `INTEGER DEFAULT 0` | :1731 |
| `dungeons` | `photo_dawn` | `TEXT` | :1499 |
| `dungeons` | `photo_day` | `TEXT` | :1500 |
| `dungeons` | `photo_night` | `TEXT` | :1502 |
| `dungeons` | `photo_rope` | `TEXT` | :1505 |
| `dungeons` | `photo_sunset` | `TEXT` | :1501 |
| `dungeons` | `photo_water` | `TEXT` | :1504 |
| `dungeons` | `rooms_map` | `TEXT` | :1750 |
| `fire_lab_sessions` | `boss_encounters` | `INTEGER DEFAULT 0` | :2064 |
| `fire_lab_sessions` | `effects_json` | `TEXT DEFAULT NULL` | :2063 |
| `fire_lab_sessions` | `enemy_json` | `TEXT DEFAULT NULL` | :2062 |
| `fire_lab_sessions` | `fish_used` | `INTEGER DEFAULT 0` | :2065 |
| `fire_lab_sessions` | `last_active_at` | `TIMESTAMP` | :2071 |
| `fire_lab_sessions` | `tree_open` | `INTEGER DEFAULT 0` | :2069 |
| `fire_lab_sessions` | `well_open` | `INTEGER DEFAULT 0` | :2067 |
| `firelab_enemies` | `armor` | `INTEGER DEFAULT 0` | :2061 |
| `firelab_enemies` | `on_hit_effects` | `TEXT DEFAULT NULL` | :2060 |
| `fish_catches` | `expires_at` | `TIMESTAMP` | :1595 |
| `fish_catches` | `kind` | `TEXT DEFAULT 'fish'` | :1756 |
| `fishing_enemies` | `armor` | `INTEGER DEFAULT 0` | :1459 |
| `fishing_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1457 |
| `fishing_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1458 |
| `forest_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1453 |
| `forest_enemies` | `armor` | `INTEGER DEFAULT 0` | :1449 |
| `forest_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1455 |
| `forest_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1456 |
| `forest_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1451 |
| `forest_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1452 |
| `forest_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1450 |
| `forest_mushrooms` | `zone` | `TEXT DEFAULT 'clearing'` | :1649 |
| `housing_slots` | `embedded` | `INTEGER DEFAULT 0` | :1682 |
| `inventory` | `expires_at` | `TIMESTAMP` | :1590 |
| `inventory` | `plant_data` | `TEXT` | :1592 |
| `inventory` | `shop_qty` | `INTEGER DEFAULT 0` | :1792 |
| `items` | `armor` | `INTEGER DEFAULT 0` | :1302 |
| `items` | `crit_chance` | `INTEGER DEFAULT 0` | :1305 |
| `items` | `crit_mult` | `REAL DEFAULT 0` | :1306 |
| `items` | `cure_frostbite` | `INTEGER DEFAULT 0` | :1747 |
| `items` | `cure_poison` | `INTEGER DEFAULT 0` | :1487 |
| `items` | `damage` | `INTEGER DEFAULT 0` | :1434 |
| `items` | `dodge_bonus` | `INTEGER DEFAULT 0` | :1780 |
| `items` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1784 |
| `items` | `drink_effect` | `TEXT DEFAULT NULL` | :1578 |
| `items` | `equip_slot` | `TEXT` | :1308 |
| `items` | `heal` | `INTEGER DEFAULT 0` | :1435 |
| `items` | `heal_bonus_pct` | `INTEGER DEFAULT 0` | :1779 |
| `items` | `housing_slots` | `INTEGER` | :2000 |
| `items` | `housing_type` | `TEXT` | :1999 |
| `items` | `loot_only` | `INTEGER DEFAULT 0` | :2005 |
| `items` | `market_ok` | `INTEGER DEFAULT 0` | :1753 |
| `items` | `plant_name` | `TEXT` | :1763 |
| `items` | `regen` | `INTEGER DEFAULT 0` | :1497 |
| `items` | `regen_turns` | `INTEGER DEFAULT 0` | :1783 |
| `items` | `required_status` | `TEXT` | :1268 |
| `items` | `restock_enabled` | `INTEGER DEFAULT 0` | :1787 |
| `items` | `restock_target` | `INTEGER DEFAULT 0` | :1788 |
| `items` | `shop_limit` | `INTEGER DEFAULT 0` | :1791 |
| `items` | `weapon_effect` | `TEXT` | :1774 |
| `items` | `weapon_effect_chance` | `INTEGER DEFAULT 0` | :1775 |
| `items` | `weapon_effect_dmg` | `INTEGER DEFAULT 0` | :1776 |
| `locations` | `clearing_photo` | `TEXT DEFAULT NULL` | :1633 |
| `locations` | `fire_photo` | `TEXT DEFAULT NULL` | :1631 |
| `locations` | `glade_photo` | `TEXT DEFAULT NULL` | :1632 |
| `locations` | `logging_photo` | `TEXT DEFAULT NULL` | :1644 |
| `locations` | `mine_level2_photo` | `TEXT DEFAULT NULL` | :1637 |
| `locations` | `mine_level3_photo` | `TEXT DEFAULT NULL` | :1638 |
| `locations` | `mine_level_photo` | `TEXT DEFAULT NULL` | :1636 |
| `locations` | `photo_dawn` | `TEXT` | :1489 |
| `locations` | `photo_day` | `TEXT` | :1490 |
| `locations` | `photo_night` | `TEXT` | :1492 |
| `locations` | `photo_sunset` | `TEXT` | :1491 |
| `locations` | `preview_photo` | `TEXT` | :1488 |
| `locations` | `season_photos` | `TEXT DEFAULT NULL` | :1628 |
| `locations` | `storage_photo` | `TEXT DEFAULT NULL` | :1640 |
| `locations` | `visits` | `INTEGER DEFAULT 0` | :1494 |
| `logging_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1474 |
| `logging_enemies` | `armor` | `INTEGER DEFAULT 0` | :1470 |
| `logging_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1472 |
| `logging_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1473 |
| `logging_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1471 |
| `market_fish` | `base_price` | `INTEGER DEFAULT 0` | :1734 |
| `market_items` | `qty` | `INTEGER DEFAULT 1` | :1737 |
| `market_items` | `shop_qty` | `INTEGER DEFAULT 0` | :1739 |
| `mine_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1465 |
| `mine_enemies` | `armor` | `INTEGER DEFAULT 0` | :1461 |
| `mine_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1466 |
| `mine_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1467 |
| `mine_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1463 |
| `mine_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1464 |
| `mine_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1462 |
| `nii_reports` | `photo2_file_id` | `TEXT DEFAULT NULL` | :1560 |
| `park_statues` | `season_images` | `TEXT` | :1506 |
| `player_dungeon_run` | `loot_nm` | `INTEGER DEFAULT 0` | :1421 |
| `player_dungeon_run` | `started_at` | `TIMESTAMP DEFAULT CURRENT_TIMESTAMP` | :1422 |
| `player_housing` | `expansions_installed` | `INTEGER DEFAULT 0` | :1684 |
| `player_housing` | `housing_label` | `TEXT` | :2001 |
| `player_housing` | `housing_slots` | `INTEGER` | :2002 |
| `player_housing` | `tax_last_check` | `TEXT DEFAULT NULL` | :1735 |
| `player_housing` | `tax_unpaid_months` | `INTEGER DEFAULT 0` | :1736 |
| `polls` | `archived_day` | `TEXT DEFAULT ''` | :1700 |
| `polls` | `closed_at` | `TIMESTAMP` | :1588 |
| `polls` | `closed_by` | `INTEGER` | :1587 |
| `polls` | `closes_at` | `TIMESTAMP` | :1689 |
| `polls` | `is_archived` | `INTEGER DEFAULT 0` | :1699 |
| `reports` | `credited_troops` | `INTEGER` | :1313 |
| `reports` | `paid` | `INTEGER DEFAULT 0` | :1320 |
| `reports` | `reject_reason` | `TEXT` | :1326 |
| `reports` | `reviewed_at` | `TEXT` | :1330 |
| `reports` | `reviewed_by_name` | `TEXT` | :1327 |
| `reports` | `total_troops` | `INTEGER DEFAULT 0` | :1311 |
| `statuses` | `sort_order` | `INTEGER DEFAULT 0` | :1270 |
| `users` | `about` | `TEXT DEFAULT ''` | :1296 |
| `users` | `active_buff_day` | `TEXT` | :1518 |
| `users` | `alcohol_strong_used_day` | `TEXT DEFAULT NULL` | :1582 |
| `users` | `alcohol_strong_used_today` | `INTEGER DEFAULT 0` | :1581 |
| `users` | `alcohol_weak_used_day` | `TEXT DEFAULT NULL` | :1580 |
| `users` | `alcohol_weak_used_today` | `INTEGER DEFAULT 0` | :1579 |
| `users` | `ap_recovery_day` | `TEXT DEFAULT NULL` | :1574 |
| `users` | `ap_restored_day` | `TEXT DEFAULT NULL` | :1425 |
| `users` | `ap_restored_today` | `INTEGER DEFAULT 0` | :1426 |
| `users` | `arm_hurt_left` | `INTEGER DEFAULT 0` | :1520 |
| `users` | `beer_used_day` | `TEXT DEFAULT NULL` | :1577 |
| `users` | `beer_used_today` | `INTEGER DEFAULT 0` | :1576 |
| `users` | `callsign` | `TEXT` | :1513 |
| `users` | `callsign_free_used` | `INTEGER DEFAULT 0` | :1733 |
| `users` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1896 |
| `users` | `dodge_buff_until` | `TEXT DEFAULT NULL` | :1895 |
| `users` | `duel_losses` | `INTEGER DEFAULT 0` | :1430 |
| `users` | `duel_rating` | `INTEGER DEFAULT 0` | :1428 |
| `users` | `duel_wins` | `INTEGER DEFAULT 0` | :1429 |
| `users` | `equipment` | `TEXT DEFAULT '{}'` | :1297 |
| `users` | `fish_sold_day` | `TEXT DEFAULT NULL` | :1609 |
| `users` | `fish_sold_today` | `INTEGER DEFAULT 0` | :1610 |
| `users` | `fishing_bait` | `TEXT DEFAULT ''` | :1511 |
| `users` | `forest_attempts_since_boar` | `INTEGER DEFAULT 0` | :1612 |
| `users` | `forest_attempts_since_wolf` | `INTEGER DEFAULT 0` | :1614 |
| `users` | `forest_sold_day` | `TEXT DEFAULT NULL` | :1624 |
| `users` | `forest_sold_today` | `INTEGER DEFAULT 0` | :1625 |
| `users` | `fountain_used_day` | `TEXT DEFAULT NULL` | :1597 |
| `users` | `fountain_used_today` | `INTEGER DEFAULT 0` | :1598 |
| `users` | `frost_day` | `TEXT` | :1516 |
| `users` | `frost_hits` | `INTEGER DEFAULT 0` | :1515 |
| `users` | `gender` | `TEXT` | :1514 |
| `users` | `lang` | `TEXT DEFAULT 'ru'` | :1274 |
| `users` | `lantern_amber_at` | `TEXT DEFAULT NULL` | :1603 |
| `users` | `lantern_medit_day` | `TEXT DEFAULT NULL` | :1602 |
| `users` | `last_active` | `REAL DEFAULT 0` | :1433 |
| `users` | `last_salary_date` | `TIMESTAMP` | :1300 |
| `users` | `legioner` | `INTEGER DEFAULT 0` | :1942 |
| `users` | `logging_attempts_since_owl` | `INTEGER DEFAULT 0` | :1621 |
| `users` | `logging_attempts_since_snake` | `INTEGER DEFAULT 0` | :1620 |
| `users` | `market_license_expires` | `TEXT DEFAULT NULL` | :1732 |
| `users` | `mine_attempts_since_bat` | `INTEGER DEFAULT 0` | :1617 |
| `users` | `notify_enabled` | `INTEGER DEFAULT 1` | :1294 |
| `users` | `profile_public` | `INTEGER DEFAULT 1` | :1295 |
| `users` | `promoted_rank` | `TEXT` | :1273 |
| `users` | `salary` | `INTEGER DEFAULT 0` | :1298 |
| `users` | `salary_debt` | `INTEGER DEFAULT 0` | :1301 |
| `users` | `salary_period_days` | `INTEGER DEFAULT 7` | :1299 |
| `users` | `seaweed_used_day` | `TEXT DEFAULT NULL` | :1571 |
| `users` | `seaweed_used_today` | `INTEGER DEFAULT 0` | :1570 |
| `users` | `shower_used_day` | `TEXT DEFAULT NULL` | :1600 |
| `users` | `shower_used_today` | `INTEGER DEFAULT 0` | :1607 |
| `users` | `snow_misses` | `INTEGER DEFAULT 0` | :1517 |
| `users` | `special_blocked_until` | `TEXT DEFAULT NULL` | :1585 |
| `users` | `special_fails_today` | `INTEGER DEFAULT 0` | :1584 |
| `users` | `wing` | `TEXT` | :1939 |
| `users` | `xp_balance` | `INTEGER DEFAULT 0` | :1278 |
| `water_fish` | `excluded` | `INTEGER DEFAULT 0` | :1509 |
| `water_fish` | `kind` | `TEXT DEFAULT 'fish'` | :1757 |
| `water_fish` | `super_rare` | `INTEGER DEFAULT 0` | :1760 |
| `wings` | `abbr` | `TEXT DEFAULT ''` | :1564 |
| `wings` | `callsign` | `TEXT DEFAULT ''` | :1566 |
| `wings` | `emoji` | `TEXT DEFAULT ''` | :1567 |
| `wings` | `name` | `TEXT DEFAULT ''` | :1565 |
| `wings` | `num` | `TEXT DEFAULT ''` | :1563 |
| `wings` | `sort_order` | `INTEGER DEFAULT 0` | :1568 |

## 2. Идемпотентные засевы и миграции данных

| Функция | Вызывается из main.py | Назначение (первая строка docstring) | db.py |
|---|---|---|---|
| `backfill_rank_statuses` | — | Разово выдать статусы по текущим званиям всех пилотов (войска и админ-звания). | :7675 |
| `ensure_achievements` | ✅ | Идемпотентно засевает награды-уровни достижений и синхронизирует их. | :16785 |
| `ensure_base_status` | — | Базовый статус «Турист» для каждого нового игрока. | :8058 |
| `ensure_base_statuses` | — | Создаёт базовые статусы иерархии, если их нет. | :8013 |
| `ensure_berry_candy_recipe` | — | Рецепт «Леденец из ягод»: черника + малина + сахар. Создаётся скрытым: | :12622 |
| `ensure_bookshelf_item` | ✅ | Книжный шкаф — расширение жилья (покупается в магазине, идемпотентно). | :19112 |
| `ensure_clan_building` | — | — | :19754 |
| `ensure_clan_cape_item` | — | Клановая накидка: экипировка слота «Клановая накидка». Продаётся в клановой | :12604 |
| `ensure_cooked_base_dishes` | ✅ | Создаёт предметы шести базовых блюд и синхронизирует лечение и цены с COOKED_BASE_DISHES. | :12212 |
| `ensure_cutting_book` | ✅ | Книга разделки для клановой библиотеки + эксклюзивный рецепт «Рыбный стейк с грибным соусом». | :19249 |
| `ensure_cutting_items` | ✅ | Продукты разделки (требуха, ломтики, филе) — ресурсы вне магазина (идемпотентно). | :19008 |
| `ensure_cutting_recipes` | ✅ | Создаёт рецепты разделки как товары магазина (идемпотентно). | :18994 |
| `ensure_duel_items` | ✅ | Товары Дома Дуэлей: дуэльные перчатки (отдельный слот) и клубная карта. | :14107 |
| `ensure_dungeon_enemy_drops` | ✅ | Синхронизирует врагов существующего данжа с DEFAULT_DUNGEON (дропы, HP, награды, | :16211 |
| `ensure_dungeon_reservoir_items` | ✅ | Идемпотентно добавляет предметы водохранилища подземелья (v0.12.0). | :16155 |
| `ensure_dungeon_shop_items` | ✅ | Идемпотентно добавляет предметы данжа (зелье в магазин, трофеи) — для существующих БД. | :15773 |
| `ensure_fire_mushroom_pool` | — | Огненный гриб — на прогалину с весом 15; по 1 снимаем с пяти самых редких грибов. Один раз. | :12460 |
| `ensure_fire_tree_items` | — | Предметы пожертвования и талисмана: скрыты, без цены продажи, не на рынке. | :12392 |
| `ensure_firelab_enemies` | ✅ | Идемпотентно засевает врагов Огненного Лабиринта (4 обычных + босс). | :12727 |
| `ensure_firelab_items` | ✅ | Идемпотентно создаёт предметы Фазы 3 «Дней Пламенного Круговорота». | :12775 |
| `ensure_fishing_enemies` | ✅ | Идемпотентно засевает врагов рыбалки (мутировавший моллюск) из MOLLUSK_SEED. | :13049 |
| `ensure_forest_berry_items` | — | Ягоды (горсть) и шкура медведя: предметы-ресурсы вне магазина. Идемпотентно. | :12584 |
| `ensure_forest_berry_pool` | — | Таблица ягод поиска по зонам (как у грибов): шансы правит админ. Засев — один раз. | :12430 |
| `ensure_forest_enemies` | ✅ | Идемпотентно засевает врагов леса (кабан и Белый Волк Севера). | :12695 |
| `ensure_forest_items` | ✅ | Идемпотентно создаёт предметы леса (грибы, добыча кабана, жареные блюда, яд). | :11245 |
| `ensure_forest_mushrooms` | ✅ | Идемпотентно засевает пул грибов леса из FOREST_DEFAULTS. | :11411 |
| `ensure_forest_zones` | ✅ | Разовый перенос старого пула леса в зону поляны и засев пула опушки. | :11717 |
| `ensure_fried_firewood_v1` | ✅ | Однократно: жареные блюда требуют пак дров, лечат на 15% сильнее и продаются на +10 НМ. | :12043 |
| `ensure_frost_location_blocks` | — | Добавляет «ледяную глыбу» в блокирующие состояния нужных мест (разово, идемпотентно). | :9051 |
| `ensure_gandalf_achievement` | ✅ | Ачивка «Гендальф»: переносит старую награду, один раз выдаёт по «Мука», ведёт user_achievements. | :14477 |
| `ensure_glade_basic_only` | ✅ | Однократно: опушка — только базовые грибы и ягоды, без ядовитого. | :12007 |
| `ensure_item_rarity_unified` | ✅ | Идемпотентно применяет единую градацию редкости (v0.43.10). | :2538 |
| `ensure_kitchen_recipes_v2` | ✅ | Однократно: пак дров в рецептах кухни (пироги, настойки, энергетик, леденец). | :12083 |
| `ensure_kvp_award` | ✅ | — | :14366 |
| `ensure_kvp_items` | ✅ | Обеспечивает эксклюзивный предмет К.В.П. — «Сержантскую трость». | :14080 |
| `ensure_kvp_user` | — | Гарантирует наличие строки прогресса К.В.П. для игрока. | :14736 |
| `ensure_life_items` | ✅ | Идемпотентно добавляет предметы жилья, мебели, семян, ресурсов и продовольствия. | :15990 |
| `ensure_logging_enemies` | ✅ | Идемпотентно засевает врагов Лесозаготовки (Змея и Неясыть). | :11400 |
| `ensure_logging_items` | ✅ | Идемпотентно создаёт предметы Лесозаготовки (топор, бревна, дропы). | :11357 |
| `ensure_market_license_item` | ✅ | Идемпотентно добавляет «Торговую лицензию» в магазин. | :13630 |
| `ensure_mine_enemies` | ✅ | Идемпотентно засевает врагов копи (Летучая мышь) из MINE_BAT_SEED. | :11346 |
| `ensure_mine_items` | ✅ | Идемпотентно создаёт предметы Железной копи (кирка, руда, самоцветы). | :11314 |
| `ensure_mollusk_items` | ✅ | Идемпотентно создаёт предметы моллюска (из его добычи и готового блюда). | :13055 |
| `ensure_mushroom_book` | ✅ | Книга «Основы грибной кухни Том 1»: три блюда из грибных расходников и эксклюзивное соте. | :19319 |
| `ensure_passport_item` | ✅ | Создаёт предмет «Паспорт Нордхайма» (категория «Документы»), если его нет. | :14530 |
| `ensure_player_housing` | — | Возвращает жильё игрока, создавая муниципальную квартиру для пилота при первом обращении. | :16356 |
| `ensure_processing_book` | ✅ | Создаёт книгу переработки, эксклюзивный рецепт настоя и предмет настоя (идемпотентно). | :19070 |
| `ensure_processing_recipes` | ✅ | Создаёт четыре рецепта переработки как товары магазина (идемпотентно). | :19041 |
| `ensure_rank_statuses_for_troops` | — | Выдать статус по текущему званию игрока (по войскам или админ-назначению). | :7663 |
| `ensure_recipe_shop_item` | — | Синхронизирует товар-рецепт «Рецепт: <name>» с рецептом (менеджер). | :17299 |
| `ensure_recipe_shop_items` | ✅ | Создаёт в магазине предметы-рецепты категории 'recipes'. | :18832 |
| `ensure_recipes` | ✅ | Идемпотентно засевает рецепты и синхронизирует уже существующие. | :17149 |
| `ensure_snake_meat_v1` | ✅ | Однократно: змея лесозаготовки даёт мясо как кабан (50%) — дописываем дроп в уже засеянную базу. | :19021 |
| `ensure_themed_books` | ✅ | Книги «Основы рыбной/мясной кухни Севера»: три базовых блюда и эксклюзивное блюдо с регенерацией. | :19390 |
| `ensure_tourist_booklet` | ✅ | Создаёт предмет «Буклет туриста» и награду «Опытный турист», если их нет. | :14402 |
| `ensure_user_recipes_backfill` | ✅ | Разово открывает все рецепты существующим игрокам. | :19580 |
| `ensure_water_fish` | ✅ | Идемпотентно засевает water_fish из дефолтов. Правившие админом строки | :10781 |
| `ensure_winter_forest` | ✅ | Создаёт зимние грибы, ягоды и ингредиенты переработки и кладёт их в зимние пулы. | :11966 |
| `migrate_legacy_junk` | ✅ | Переносит старые копии мусора (сапог, водоросли) из инвентаря в улов. | :10574 |
| `seed_default_items` | ✅ | Заполняет магазин базовым набором товаров, если он пуст и не было своих товаров. | :13803 |
| `seed_dungeon` | ✅ | — | :13958 |
| `seed_kvp` | ✅ | Создаёт тренировочный данж К.В.П. с врагами (Ефрейтор, Старший сержант), если его нет. | :14029 |
| `seed_locations` | — | Засеивает базовые локации города (Ратуша, Библиотека) как пример управляемого доступа. | :2307 |

## 3. Отдельные скрипты миграций

- `migrate_113.py` — Проверка миграций 0.19.0 на чистой БД: колонки polls, таблица rep_speeches.
- `migrate_113_old.py` — Миграция 0.19.0 поверх БД со старой схемой polls (без closes_at/is_archived).

