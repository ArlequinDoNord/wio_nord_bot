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

Всего вызовов: **214**; таблиц: **32**.

| Таблица | Колонка | Тип / значение по умолчанию | db.py |
|---|---|---|---|
| `awards` | `achievement_key` | `TEXT DEFAULT NULL` | :1566 |
| `awards` | `achievement_level` | `INTEGER DEFAULT 0` | :1567 |
| `awards` | `bonus_attack` | `INTEGER DEFAULT 0` | :1545 |
| `awards` | `bonus_crit` | `INTEGER DEFAULT 0` | :1552 |
| `awards` | `bonus_defense` | `INTEGER DEFAULT 0` | :1546 |
| `awards` | `bonus_dodge` | `INTEGER DEFAULT 0` | :1547 |
| `awards` | `bonus_fishing` | `INTEGER DEFAULT 0` | :1548 |
| `awards` | `bonus_hp` | `INTEGER DEFAULT 0` | :1549 |
| `awards` | `bonus_json` | `TEXT DEFAULT '{}'` | :1568 |
| `awards` | `bonus_report_tax` | `INTEGER DEFAULT 0` | :1556 |
| `awards` | `bonus_shop_discount` | `INTEGER DEFAULT 0` | :1555 |
| `awards` | `image` | `TEXT` | :1544 |
| `awards` | `monthly_nm` | `INTEGER DEFAULT 0` | :1560 |
| `awards` | `reward_nm` | `INTEGER DEFAULT 0` | :1559 |
| `buildings` | `required_status` | `TEXT` | :1278 |
| `clan_buildings` | `building_photo_file_id` | `TEXT` | :2067 |
| `clan_members` | `role` | `TEXT NOT NULL DEFAULT 'member'` | :1280 |
| `clans` | `tree_amber_at` | `TEXT DEFAULT NULL` | :1615 |
| `dungeon_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1457 |
| `dungeon_enemies` | `admin_tuned` | `INTEGER DEFAULT 0` | :1495 |
| `dungeon_enemies` | `armor` | `INTEGER DEFAULT 0` | :1453 |
| `dungeon_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1753 |
| `dungeon_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1754 |
| `dungeon_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1455 |
| `dungeon_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1456 |
| `dungeon_enemies` | `damage_max` | `INTEGER DEFAULT 0` | :1452 |
| `dungeon_enemies` | `damage_min` | `INTEGER DEFAULT 0` | :1451 |
| `dungeon_enemies` | `description` | `TEXT` | :1449 |
| `dungeon_enemies` | `dodge` | `INTEGER DEFAULT 0` | :1450 |
| `dungeon_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1454 |
| `dungeon_enemies` | `drops` | `TEXT DEFAULT '[]'` | :1445 |
| `dungeon_enemies` | `effect_resist` | `TEXT DEFAULT NULL` | :1492 |
| `dungeon_enemies` | `frostbite_chance` | `INTEGER DEFAULT 0` | :1755 |
| `dungeon_enemies` | `image` | `TEXT` | :1446 |
| `dungeon_enemies` | `poison_chance` | `INTEGER DEFAULT 0` | :1447 |
| `dungeon_enemies` | `poison_dmg` | `INTEGER DEFAULT 0` | :1448 |
| `dungeons` | `is_training` | `INTEGER DEFAULT 0` | :1741 |
| `dungeons` | `photo_dawn` | `TEXT` | :1508 |
| `dungeons` | `photo_day` | `TEXT` | :1509 |
| `dungeons` | `photo_night` | `TEXT` | :1511 |
| `dungeons` | `photo_rope` | `TEXT` | :1514 |
| `dungeons` | `photo_sunset` | `TEXT` | :1510 |
| `dungeons` | `photo_water` | `TEXT` | :1513 |
| `dungeons` | `rooms_map` | `TEXT` | :1760 |
| `fire_lab_sessions` | `boss_encounters` | `INTEGER DEFAULT 0` | :2074 |
| `fire_lab_sessions` | `effects_json` | `TEXT DEFAULT NULL` | :2073 |
| `fire_lab_sessions` | `enemy_json` | `TEXT DEFAULT NULL` | :2072 |
| `fire_lab_sessions` | `fish_used` | `INTEGER DEFAULT 0` | :2075 |
| `fire_lab_sessions` | `last_active_at` | `TIMESTAMP` | :2081 |
| `fire_lab_sessions` | `tree_open` | `INTEGER DEFAULT 0` | :2079 |
| `fire_lab_sessions` | `well_open` | `INTEGER DEFAULT 0` | :2077 |
| `firelab_enemies` | `armor` | `INTEGER DEFAULT 0` | :2071 |
| `firelab_enemies` | `on_hit_effects` | `TEXT DEFAULT NULL` | :2070 |
| `fish_catches` | `expires_at` | `TIMESTAMP` | :1605 |
| `fish_catches` | `kind` | `TEXT DEFAULT 'fish'` | :1766 |
| `fishing_enemies` | `armor` | `INTEGER DEFAULT 0` | :1468 |
| `fishing_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1466 |
| `fishing_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1467 |
| `forest_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1462 |
| `forest_enemies` | `armor` | `INTEGER DEFAULT 0` | :1458 |
| `forest_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1464 |
| `forest_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1465 |
| `forest_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1460 |
| `forest_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1461 |
| `forest_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1459 |
| `forest_mushrooms` | `zone` | `TEXT DEFAULT 'clearing'` | :1659 |
| `housing_slots` | `embedded` | `INTEGER DEFAULT 0` | :1692 |
| `inventory` | `expires_at` | `TIMESTAMP` | :1600 |
| `inventory` | `plant_data` | `TEXT` | :1602 |
| `inventory` | `shop_qty` | `INTEGER DEFAULT 0` | :1802 |
| `items` | `armor` | `INTEGER DEFAULT 0` | :1311 |
| `items` | `crit_chance` | `INTEGER DEFAULT 0` | :1314 |
| `items` | `crit_mult` | `REAL DEFAULT 0` | :1315 |
| `items` | `cure_frostbite` | `INTEGER DEFAULT 0` | :1757 |
| `items` | `cure_poison` | `INTEGER DEFAULT 0` | :1496 |
| `items` | `damage` | `INTEGER DEFAULT 0` | :1443 |
| `items` | `dodge_bonus` | `INTEGER DEFAULT 0` | :1790 |
| `items` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1794 |
| `items` | `drink_effect` | `TEXT DEFAULT NULL` | :1588 |
| `items` | `equip_slot` | `TEXT` | :1317 |
| `items` | `heal` | `INTEGER DEFAULT 0` | :1444 |
| `items` | `heal_bonus_pct` | `INTEGER DEFAULT 0` | :1789 |
| `items` | `housing_slots` | `INTEGER` | :2010 |
| `items` | `housing_type` | `TEXT` | :2009 |
| `items` | `loot_only` | `INTEGER DEFAULT 0` | :2015 |
| `items` | `market_ok` | `INTEGER DEFAULT 0` | :1763 |
| `items` | `plant_name` | `TEXT` | :1773 |
| `items` | `regen` | `INTEGER DEFAULT 0` | :1506 |
| `items` | `regen_turns` | `INTEGER DEFAULT 0` | :1793 |
| `items` | `required_status` | `TEXT` | :1277 |
| `items` | `restock_enabled` | `INTEGER DEFAULT 0` | :1797 |
| `items` | `restock_target` | `INTEGER DEFAULT 0` | :1798 |
| `items` | `shop_limit` | `INTEGER DEFAULT 0` | :1801 |
| `items` | `weapon_effect` | `TEXT` | :1784 |
| `items` | `weapon_effect_chance` | `INTEGER DEFAULT 0` | :1785 |
| `items` | `weapon_effect_dmg` | `INTEGER DEFAULT 0` | :1786 |
| `locations` | `clearing_photo` | `TEXT DEFAULT NULL` | :1643 |
| `locations` | `fire_photo` | `TEXT DEFAULT NULL` | :1641 |
| `locations` | `glade_photo` | `TEXT DEFAULT NULL` | :1642 |
| `locations` | `logging_photo` | `TEXT DEFAULT NULL` | :1654 |
| `locations` | `mine_level2_photo` | `TEXT DEFAULT NULL` | :1647 |
| `locations` | `mine_level3_photo` | `TEXT DEFAULT NULL` | :1648 |
| `locations` | `mine_level_photo` | `TEXT DEFAULT NULL` | :1646 |
| `locations` | `photo_dawn` | `TEXT` | :1498 |
| `locations` | `photo_day` | `TEXT` | :1499 |
| `locations` | `photo_night` | `TEXT` | :1501 |
| `locations` | `photo_sunset` | `TEXT` | :1500 |
| `locations` | `preview_photo` | `TEXT` | :1497 |
| `locations` | `season_photos` | `TEXT DEFAULT NULL` | :1638 |
| `locations` | `storage_photo` | `TEXT DEFAULT NULL` | :1650 |
| `locations` | `visits` | `INTEGER DEFAULT 0` | :1503 |
| `logging_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1483 |
| `logging_enemies` | `armor` | `INTEGER DEFAULT 0` | :1479 |
| `logging_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1481 |
| `logging_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1482 |
| `logging_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1480 |
| `market_fish` | `base_price` | `INTEGER DEFAULT 0` | :1744 |
| `market_items` | `qty` | `INTEGER DEFAULT 1` | :1747 |
| `market_items` | `shop_qty` | `INTEGER DEFAULT 0` | :1749 |
| `mine_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1474 |
| `mine_enemies` | `armor` | `INTEGER DEFAULT 0` | :1470 |
| `mine_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1475 |
| `mine_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1476 |
| `mine_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1472 |
| `mine_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1473 |
| `mine_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1471 |
| `nii_reports` | `photo2_file_id` | `TEXT DEFAULT NULL` | :1570 |
| `park_statues` | `season_images` | `TEXT` | :1515 |
| `player_dungeon_run` | `loot_nm` | `INTEGER DEFAULT 0` | :1430 |
| `player_dungeon_run` | `started_at` | `TIMESTAMP DEFAULT CURRENT_TIMESTAMP` | :1431 |
| `player_housing` | `expansions_installed` | `INTEGER DEFAULT 0` | :1694 |
| `player_housing` | `housing_label` | `TEXT` | :2011 |
| `player_housing` | `housing_slots` | `INTEGER` | :2012 |
| `player_housing` | `tax_last_check` | `TEXT DEFAULT NULL` | :1745 |
| `player_housing` | `tax_unpaid_months` | `INTEGER DEFAULT 0` | :1746 |
| `polls` | `archived_day` | `TEXT DEFAULT ''` | :1710 |
| `polls` | `closed_at` | `TIMESTAMP` | :1598 |
| `polls` | `closed_by` | `INTEGER` | :1597 |
| `polls` | `closes_at` | `TIMESTAMP` | :1699 |
| `polls` | `is_archived` | `INTEGER DEFAULT 0` | :1709 |
| `reports` | `credited_troops` | `INTEGER` | :1322 |
| `reports` | `paid` | `INTEGER DEFAULT 0` | :1329 |
| `reports` | `reject_reason` | `TEXT` | :1335 |
| `reports` | `reviewed_at` | `TEXT` | :1339 |
| `reports` | `reviewed_by_name` | `TEXT` | :1336 |
| `reports` | `total_troops` | `INTEGER DEFAULT 0` | :1320 |
| `snow_defense` | `fort_icy` | `INTEGER NOT NULL DEFAULT 0` | :1527 |
| `statuses` | `sort_order` | `INTEGER DEFAULT 0` | :1279 |
| `users` | `about` | `TEXT DEFAULT ''` | :1305 |
| `users` | `active_buff_day` | `TEXT` | :1528 |
| `users` | `alcohol_strong_used_day` | `TEXT DEFAULT NULL` | :1592 |
| `users` | `alcohol_strong_used_today` | `INTEGER DEFAULT 0` | :1591 |
| `users` | `alcohol_weak_used_day` | `TEXT DEFAULT NULL` | :1590 |
| `users` | `alcohol_weak_used_today` | `INTEGER DEFAULT 0` | :1589 |
| `users` | `ap_recovery_day` | `TEXT DEFAULT NULL` | :1584 |
| `users` | `ap_restored_day` | `TEXT DEFAULT NULL` | :1434 |
| `users` | `ap_restored_today` | `INTEGER DEFAULT 0` | :1435 |
| `users` | `arm_hurt_left` | `INTEGER DEFAULT 0` | :1530 |
| `users` | `beer_used_day` | `TEXT DEFAULT NULL` | :1587 |
| `users` | `beer_used_today` | `INTEGER DEFAULT 0` | :1586 |
| `users` | `callsign` | `TEXT` | :1522 |
| `users` | `callsign_free_used` | `INTEGER DEFAULT 0` | :1743 |
| `users` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1906 |
| `users` | `dodge_buff_until` | `TEXT DEFAULT NULL` | :1905 |
| `users` | `duel_losses` | `INTEGER DEFAULT 0` | :1439 |
| `users` | `duel_rating` | `INTEGER DEFAULT 0` | :1437 |
| `users` | `duel_wins` | `INTEGER DEFAULT 0` | :1438 |
| `users` | `equipment` | `TEXT DEFAULT '{}'` | :1306 |
| `users` | `fish_sold_day` | `TEXT DEFAULT NULL` | :1619 |
| `users` | `fish_sold_today` | `INTEGER DEFAULT 0` | :1620 |
| `users` | `fishing_bait` | `TEXT DEFAULT ''` | :1520 |
| `users` | `forest_attempts_since_boar` | `INTEGER DEFAULT 0` | :1622 |
| `users` | `forest_attempts_since_wolf` | `INTEGER DEFAULT 0` | :1624 |
| `users` | `forest_sold_day` | `TEXT DEFAULT NULL` | :1634 |
| `users` | `forest_sold_today` | `INTEGER DEFAULT 0` | :1635 |
| `users` | `fountain_used_day` | `TEXT DEFAULT NULL` | :1607 |
| `users` | `fountain_used_today` | `INTEGER DEFAULT 0` | :1608 |
| `users` | `frost_day` | `TEXT` | :1525 |
| `users` | `frost_hits` | `INTEGER DEFAULT 0` | :1524 |
| `users` | `gender` | `TEXT` | :1523 |
| `users` | `lang` | `TEXT DEFAULT 'ru'` | :1283 |
| `users` | `lantern_amber_at` | `TEXT DEFAULT NULL` | :1613 |
| `users` | `lantern_medit_day` | `TEXT DEFAULT NULL` | :1612 |
| `users` | `last_active` | `REAL DEFAULT 0` | :1442 |
| `users` | `last_salary_date` | `TIMESTAMP` | :1309 |
| `users` | `legioner` | `INTEGER DEFAULT 0` | :1952 |
| `users` | `logging_attempts_since_owl` | `INTEGER DEFAULT 0` | :1631 |
| `users` | `logging_attempts_since_snake` | `INTEGER DEFAULT 0` | :1630 |
| `users` | `market_license_expires` | `TEXT DEFAULT NULL` | :1742 |
| `users` | `mine_attempts_since_bat` | `INTEGER DEFAULT 0` | :1627 |
| `users` | `notify_enabled` | `INTEGER DEFAULT 1` | :1303 |
| `users` | `profile_public` | `INTEGER DEFAULT 1` | :1304 |
| `users` | `promoted_rank` | `TEXT` | :1282 |
| `users` | `salary` | `INTEGER DEFAULT 0` | :1307 |
| `users` | `salary_debt` | `INTEGER DEFAULT 0` | :1310 |
| `users` | `salary_period_days` | `INTEGER DEFAULT 7` | :1308 |
| `users` | `seaweed_used_day` | `TEXT DEFAULT NULL` | :1581 |
| `users` | `seaweed_used_today` | `INTEGER DEFAULT 0` | :1580 |
| `users` | `shower_used_day` | `TEXT DEFAULT NULL` | :1610 |
| `users` | `shower_used_today` | `INTEGER DEFAULT 0` | :1617 |
| `users` | `snow_misses` | `INTEGER DEFAULT 0` | :1526 |
| `users` | `special_blocked_until` | `TEXT DEFAULT NULL` | :1595 |
| `users` | `special_fails_today` | `INTEGER DEFAULT 0` | :1594 |
| `users` | `wing` | `TEXT` | :1949 |
| `users` | `xp_balance` | `INTEGER DEFAULT 0` | :1287 |
| `water_fish` | `excluded` | `INTEGER DEFAULT 0` | :1518 |
| `water_fish` | `kind` | `TEXT DEFAULT 'fish'` | :1767 |
| `water_fish` | `super_rare` | `INTEGER DEFAULT 0` | :1770 |
| `wings` | `abbr` | `TEXT DEFAULT ''` | :1574 |
| `wings` | `callsign` | `TEXT DEFAULT ''` | :1576 |
| `wings` | `emoji` | `TEXT DEFAULT ''` | :1577 |
| `wings` | `name` | `TEXT DEFAULT ''` | :1575 |
| `wings` | `num` | `TEXT DEFAULT ''` | :1573 |
| `wings` | `sort_order` | `INTEGER DEFAULT 0` | :1578 |

## 2. Идемпотентные засевы и миграции данных

| Функция | Вызывается из main.py | Назначение (первая строка docstring) | db.py |
|---|---|---|---|
| `backfill_rank_statuses` | — | Разово выдать статусы по текущим званиям всех пилотов (войска и админ-звания). | :7685 |
| `ensure_achievements` | ✅ | Идемпотентно засевает награды-уровни достижений и синхронизирует их. | :16856 |
| `ensure_base_status` | — | Базовый статус «Турист» для каждого нового игрока. | :8068 |
| `ensure_base_statuses` | — | Создаёт базовые статусы иерархии, если их нет. | :8023 |
| `ensure_berry_candy_recipe` | — | Рецепт «Леденец из ягод»: черника + малина + сахар. Создаётся скрытым: | :12693 |
| `ensure_bookshelf_item` | ✅ | Книжный шкаф — расширение жилья (покупается в магазине, идемпотентно). | :19183 |
| `ensure_clan_building` | — | — | :19825 |
| `ensure_clan_cape_item` | — | Клановая накидка: экипировка слота «Клановая накидка». Продаётся в клановой | :12675 |
| `ensure_cooked_base_dishes` | ✅ | Создаёт предметы шести базовых блюд и синхронизирует лечение и цены с COOKED_BASE_DISHES. | :12283 |
| `ensure_cutting_book` | ✅ | Книга разделки для клановой библиотеки + эксклюзивный рецепт «Рыбный стейк с грибным соусом». | :19320 |
| `ensure_cutting_items` | ✅ | Продукты разделки (требуха, ломтики, филе) — ресурсы вне магазина (идемпотентно). | :19079 |
| `ensure_cutting_recipes` | ✅ | Создаёт рецепты разделки как товары магазина (идемпотентно). | :19065 |
| `ensure_duel_items` | ✅ | Товары Дома Дуэлей: дуэльные перчатки (отдельный слот) и клубная карта. | :14178 |
| `ensure_dungeon_enemy_drops` | ✅ | Синхронизирует врагов существующего данжа с DEFAULT_DUNGEON (дропы, HP, награды, | :16282 |
| `ensure_dungeon_reservoir_items` | ✅ | Идемпотентно добавляет предметы водохранилища подземелья (v0.12.0). | :16226 |
| `ensure_dungeon_shop_items` | ✅ | Идемпотентно добавляет предметы данжа (зелье в магазин, трофеи) — для существующих БД. | :15844 |
| `ensure_fire_mushroom_pool` | — | Огненный гриб — на прогалину с весом 15; по 1 снимаем с пяти самых редких грибов. Один раз. | :12531 |
| `ensure_fire_tree_items` | — | Предметы пожертвования и талисмана: скрыты, без цены продажи, не на рынке. | :12463 |
| `ensure_firelab_enemies` | ✅ | Идемпотентно засевает врагов Огненного Лабиринта (4 обычных + босс). | :12798 |
| `ensure_firelab_items` | ✅ | Идемпотентно создаёт предметы Фазы 3 «Дней Пламенного Круговорота». | :12846 |
| `ensure_fishing_enemies` | ✅ | Идемпотентно засевает врагов рыбалки (мутировавший моллюск) из MOLLUSK_SEED. | :13120 |
| `ensure_forest_berry_items` | — | Ягоды (горсть) и шкура медведя: предметы-ресурсы вне магазина. Идемпотентно. | :12655 |
| `ensure_forest_berry_pool` | — | Таблица ягод поиска по зонам (как у грибов): шансы правит админ. Засев — один раз. | :12501 |
| `ensure_forest_enemies` | ✅ | Идемпотентно засевает врагов леса (кабан и Белый Волк Севера). | :12766 |
| `ensure_forest_items` | ✅ | Идемпотентно создаёт предметы леса (грибы, добыча кабана, жареные блюда, яд). | :11316 |
| `ensure_forest_mushrooms` | ✅ | Идемпотентно засевает пул грибов леса из FOREST_DEFAULTS. | :11482 |
| `ensure_forest_zones` | ✅ | Разовый перенос старого пула леса в зону поляны и засев пула опушки. | :11788 |
| `ensure_fried_firewood_v1` | ✅ | Однократно: жареные блюда требуют пак дров, лечат на 15% сильнее и продаются на +10 НМ. | :12114 |
| `ensure_frost_location_blocks` | — | Добавляет «ледяную глыбу» в блокирующие состояния нужных мест (разово, идемпотентно). | :9061 |
| `ensure_gandalf_achievement` | ✅ | Ачивка «Гендальф»: переносит старую награду, один раз выдаёт по «Мука», ведёт user_achievements. | :14548 |
| `ensure_glade_basic_only` | ✅ | Однократно: опушка — только базовые грибы и ягоды, без ядовитого. | :12078 |
| `ensure_item_rarity_unified` | ✅ | Идемпотентно применяет единую градацию редкости (v0.43.10). | :2548 |
| `ensure_kitchen_recipes_v2` | ✅ | Однократно: пак дров в рецептах кухни (пироги, настойки, энергетик, леденец). | :12154 |
| `ensure_kvp_award` | ✅ | — | :14437 |
| `ensure_kvp_items` | ✅ | Обеспечивает эксклюзивный предмет К.В.П. — «Сержантскую трость». | :14151 |
| `ensure_kvp_user` | — | Гарантирует наличие строки прогресса К.В.П. для игрока. | :14807 |
| `ensure_life_items` | ✅ | Идемпотентно добавляет предметы жилья, мебели, семян, ресурсов и продовольствия. | :16061 |
| `ensure_logging_enemies` | ✅ | Идемпотентно засевает врагов Лесозаготовки (Змея и Неясыть). | :11471 |
| `ensure_logging_items` | ✅ | Идемпотентно создаёт предметы Лесозаготовки (топор, бревна, дропы). | :11428 |
| `ensure_market_license_item` | ✅ | Идемпотентно добавляет «Торговую лицензию» в магазин. | :13701 |
| `ensure_mine_enemies` | ✅ | Идемпотентно засевает врагов копи (Летучая мышь) из MINE_BAT_SEED. | :11417 |
| `ensure_mine_items` | ✅ | Идемпотентно создаёт предметы Железной копи (кирка, руда, самоцветы). | :11385 |
| `ensure_mollusk_items` | ✅ | Идемпотентно создаёт предметы моллюска (из его добычи и готового блюда). | :13126 |
| `ensure_mushroom_book` | ✅ | Книга «Основы грибной кухни Том 1»: три блюда из грибных расходников и эксклюзивное соте. | :19390 |
| `ensure_passport_item` | ✅ | Создаёт предмет «Паспорт Нордхайма» (категория «Документы»), если его нет. | :14601 |
| `ensure_player_housing` | — | Возвращает жильё игрока, создавая муниципальную квартиру для пилота при первом обращении. | :16427 |
| `ensure_processing_book` | ✅ | Создаёт книгу переработки, эксклюзивный рецепт настоя и предмет настоя (идемпотентно). | :19141 |
| `ensure_processing_recipes` | ✅ | Создаёт четыре рецепта переработки как товары магазина (идемпотентно). | :19112 |
| `ensure_rank_statuses_for_troops` | — | Выдать статус по текущему званию игрока (по войскам или админ-назначению). | :7673 |
| `ensure_recipe_shop_item` | — | Синхронизирует товар-рецепт «Рецепт: <name>» с рецептом (менеджер). | :17370 |
| `ensure_recipe_shop_items` | ✅ | Создаёт в магазине предметы-рецепты категории 'recipes'. | :18903 |
| `ensure_recipes` | ✅ | Идемпотентно засевает рецепты и синхронизирует уже существующие. | :17220 |
| `ensure_snake_meat_v1` | ✅ | Однократно: змея лесозаготовки даёт мясо как кабан (50%) — дописываем дроп в уже засеянную базу. | :19092 |
| `ensure_themed_books` | ✅ | Книги «Основы рыбной/мясной кухни Севера»: три базовых блюда и эксклюзивное блюдо с регенерацией. | :19461 |
| `ensure_tourist_booklet` | ✅ | Создаёт предмет «Буклет туриста» и награду «Опытный турист», если их нет. | :14473 |
| `ensure_user_recipes_backfill` | ✅ | Разово открывает все рецепты существующим игрокам. | :19651 |
| `ensure_water_fish` | ✅ | Идемпотентно засевает water_fish из дефолтов. Правившие админом строки | :10852 |
| `ensure_winter_forest` | ✅ | Создаёт зимние грибы, ягоды и ингредиенты переработки и кладёт их в зимние пулы. | :12037 |
| `migrate_legacy_junk` | ✅ | Переносит старые копии мусора (сапог, водоросли) из инвентаря в улов. | :10645 |
| `seed_default_items` | ✅ | Заполняет магазин базовым набором товаров, если он пуст и не было своих товаров. | :13874 |
| `seed_dungeon` | ✅ | — | :14029 |
| `seed_kvp` | ✅ | Создаёт тренировочный данж К.В.П. с врагами (Ефрейтор, Старший сержант), если его нет. | :14100 |
| `seed_locations` | — | Засеивает базовые локации города (Ратуша, Библиотека) как пример управляемого доступа. | :2317 |

## 3. Отдельные скрипты миграций

- `migrate_113.py` — Проверка миграций 0.19.0 на чистой БД: колонки polls, таблица rep_speeches.
- `migrate_113_old.py` — Миграция 0.19.0 поверх БД со старой схемой polls (без closes_at/is_archived).

