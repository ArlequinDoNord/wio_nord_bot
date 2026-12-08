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

Всего вызовов: **211**; таблиц: **31**.

| Таблица | Колонка | Тип / значение по умолчанию | db.py |
|---|---|---|---|
| `awards` | `achievement_key` | `TEXT DEFAULT NULL` | :1517 |
| `awards` | `achievement_level` | `INTEGER DEFAULT 0` | :1518 |
| `awards` | `bonus_attack` | `INTEGER DEFAULT 0` | :1496 |
| `awards` | `bonus_crit` | `INTEGER DEFAULT 0` | :1503 |
| `awards` | `bonus_defense` | `INTEGER DEFAULT 0` | :1497 |
| `awards` | `bonus_dodge` | `INTEGER DEFAULT 0` | :1498 |
| `awards` | `bonus_fishing` | `INTEGER DEFAULT 0` | :1499 |
| `awards` | `bonus_hp` | `INTEGER DEFAULT 0` | :1500 |
| `awards` | `bonus_json` | `TEXT DEFAULT '{}'` | :1519 |
| `awards` | `bonus_report_tax` | `INTEGER DEFAULT 0` | :1507 |
| `awards` | `bonus_shop_discount` | `INTEGER DEFAULT 0` | :1506 |
| `awards` | `image` | `TEXT` | :1495 |
| `awards` | `monthly_nm` | `INTEGER DEFAULT 0` | :1511 |
| `awards` | `reward_nm` | `INTEGER DEFAULT 0` | :1510 |
| `buildings` | `required_status` | `TEXT` | :1232 |
| `clan_buildings` | `building_photo_file_id` | `TEXT` | :1961 |
| `clan_members` | `role` | `TEXT NOT NULL DEFAULT 'member'` | :1234 |
| `clans` | `tree_amber_at` | `TEXT DEFAULT NULL` | :1566 |
| `dungeon_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1411 |
| `dungeon_enemies` | `admin_tuned` | `INTEGER DEFAULT 0` | :1449 |
| `dungeon_enemies` | `armor` | `INTEGER DEFAULT 0` | :1407 |
| `dungeon_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1702 |
| `dungeon_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1703 |
| `dungeon_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1409 |
| `dungeon_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1410 |
| `dungeon_enemies` | `damage_max` | `INTEGER DEFAULT 0` | :1406 |
| `dungeon_enemies` | `damage_min` | `INTEGER DEFAULT 0` | :1405 |
| `dungeon_enemies` | `description` | `TEXT` | :1403 |
| `dungeon_enemies` | `dodge` | `INTEGER DEFAULT 0` | :1404 |
| `dungeon_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1408 |
| `dungeon_enemies` | `drops` | `TEXT DEFAULT '[]'` | :1399 |
| `dungeon_enemies` | `effect_resist` | `TEXT DEFAULT NULL` | :1446 |
| `dungeon_enemies` | `frostbite_chance` | `INTEGER DEFAULT 0` | :1704 |
| `dungeon_enemies` | `image` | `TEXT` | :1400 |
| `dungeon_enemies` | `poison_chance` | `INTEGER DEFAULT 0` | :1401 |
| `dungeon_enemies` | `poison_dmg` | `INTEGER DEFAULT 0` | :1402 |
| `dungeons` | `is_training` | `INTEGER DEFAULT 0` | :1692 |
| `dungeons` | `photo_dawn` | `TEXT` | :1462 |
| `dungeons` | `photo_day` | `TEXT` | :1463 |
| `dungeons` | `photo_night` | `TEXT` | :1465 |
| `dungeons` | `photo_rope` | `TEXT` | :1468 |
| `dungeons` | `photo_sunset` | `TEXT` | :1464 |
| `dungeons` | `photo_water` | `TEXT` | :1467 |
| `dungeons` | `rooms_map` | `TEXT` | :1709 |
| `fire_lab_sessions` | `boss_encounters` | `INTEGER DEFAULT 0` | :1968 |
| `fire_lab_sessions` | `effects_json` | `TEXT DEFAULT NULL` | :1967 |
| `fire_lab_sessions` | `enemy_json` | `TEXT DEFAULT NULL` | :1966 |
| `fire_lab_sessions` | `fish_used` | `INTEGER DEFAULT 0` | :1969 |
| `fire_lab_sessions` | `last_active_at` | `TIMESTAMP` | :1975 |
| `fire_lab_sessions` | `tree_open` | `INTEGER DEFAULT 0` | :1973 |
| `fire_lab_sessions` | `well_open` | `INTEGER DEFAULT 0` | :1971 |
| `firelab_enemies` | `armor` | `INTEGER DEFAULT 0` | :1965 |
| `firelab_enemies` | `on_hit_effects` | `TEXT DEFAULT NULL` | :1964 |
| `fish_catches` | `expires_at` | `TIMESTAMP` | :1556 |
| `fish_catches` | `kind` | `TEXT DEFAULT 'fish'` | :1715 |
| `fishing_enemies` | `armor` | `INTEGER DEFAULT 0` | :1422 |
| `fishing_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1420 |
| `fishing_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1421 |
| `forest_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1416 |
| `forest_enemies` | `armor` | `INTEGER DEFAULT 0` | :1412 |
| `forest_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1418 |
| `forest_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1419 |
| `forest_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1414 |
| `forest_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1415 |
| `forest_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1413 |
| `forest_mushrooms` | `zone` | `TEXT DEFAULT 'clearing'` | :1610 |
| `housing_slots` | `embedded` | `INTEGER DEFAULT 0` | :1643 |
| `inventory` | `expires_at` | `TIMESTAMP` | :1551 |
| `inventory` | `plant_data` | `TEXT` | :1553 |
| `inventory` | `shop_qty` | `INTEGER DEFAULT 0` | :1751 |
| `items` | `armor` | `INTEGER DEFAULT 0` | :1265 |
| `items` | `crit_chance` | `INTEGER DEFAULT 0` | :1268 |
| `items` | `crit_mult` | `REAL DEFAULT 0` | :1269 |
| `items` | `cure_frostbite` | `INTEGER DEFAULT 0` | :1706 |
| `items` | `cure_poison` | `INTEGER DEFAULT 0` | :1450 |
| `items` | `damage` | `INTEGER DEFAULT 0` | :1397 |
| `items` | `dodge_bonus` | `INTEGER DEFAULT 0` | :1739 |
| `items` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1743 |
| `items` | `drink_effect` | `TEXT DEFAULT NULL` | :1539 |
| `items` | `equip_slot` | `TEXT` | :1271 |
| `items` | `heal` | `INTEGER DEFAULT 0` | :1398 |
| `items` | `heal_bonus_pct` | `INTEGER DEFAULT 0` | :1738 |
| `items` | `housing_slots` | `INTEGER` | :1907 |
| `items` | `housing_type` | `TEXT` | :1906 |
| `items` | `loot_only` | `INTEGER DEFAULT 0` | :1912 |
| `items` | `market_ok` | `INTEGER DEFAULT 0` | :1712 |
| `items` | `plant_name` | `TEXT` | :1722 |
| `items` | `regen` | `INTEGER DEFAULT 0` | :1460 |
| `items` | `regen_turns` | `INTEGER DEFAULT 0` | :1742 |
| `items` | `required_status` | `TEXT` | :1231 |
| `items` | `restock_enabled` | `INTEGER DEFAULT 0` | :1746 |
| `items` | `restock_target` | `INTEGER DEFAULT 0` | :1747 |
| `items` | `shop_limit` | `INTEGER DEFAULT 0` | :1750 |
| `items` | `weapon_effect` | `TEXT` | :1733 |
| `items` | `weapon_effect_chance` | `INTEGER DEFAULT 0` | :1734 |
| `items` | `weapon_effect_dmg` | `INTEGER DEFAULT 0` | :1735 |
| `locations` | `clearing_photo` | `TEXT DEFAULT NULL` | :1594 |
| `locations` | `fire_photo` | `TEXT DEFAULT NULL` | :1592 |
| `locations` | `glade_photo` | `TEXT DEFAULT NULL` | :1593 |
| `locations` | `logging_photo` | `TEXT DEFAULT NULL` | :1605 |
| `locations` | `mine_level2_photo` | `TEXT DEFAULT NULL` | :1598 |
| `locations` | `mine_level3_photo` | `TEXT DEFAULT NULL` | :1599 |
| `locations` | `mine_level_photo` | `TEXT DEFAULT NULL` | :1597 |
| `locations` | `photo_dawn` | `TEXT` | :1452 |
| `locations` | `photo_day` | `TEXT` | :1453 |
| `locations` | `photo_night` | `TEXT` | :1455 |
| `locations` | `photo_sunset` | `TEXT` | :1454 |
| `locations` | `preview_photo` | `TEXT` | :1451 |
| `locations` | `season_photos` | `TEXT DEFAULT NULL` | :1589 |
| `locations` | `storage_photo` | `TEXT DEFAULT NULL` | :1601 |
| `locations` | `visits` | `INTEGER DEFAULT 0` | :1457 |
| `logging_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1437 |
| `logging_enemies` | `armor` | `INTEGER DEFAULT 0` | :1433 |
| `logging_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1435 |
| `logging_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1436 |
| `logging_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1434 |
| `market_fish` | `base_price` | `INTEGER DEFAULT 0` | :1695 |
| `market_items` | `qty` | `INTEGER DEFAULT 1` | :1698 |
| `mine_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1428 |
| `mine_enemies` | `armor` | `INTEGER DEFAULT 0` | :1424 |
| `mine_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1429 |
| `mine_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1430 |
| `mine_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1426 |
| `mine_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1427 |
| `mine_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1425 |
| `nii_reports` | `photo2_file_id` | `TEXT DEFAULT NULL` | :1521 |
| `park_statues` | `season_images` | `TEXT` | :1469 |
| `player_dungeon_run` | `loot_nm` | `INTEGER DEFAULT 0` | :1384 |
| `player_dungeon_run` | `started_at` | `TIMESTAMP DEFAULT CURRENT_TIMESTAMP` | :1385 |
| `player_housing` | `expansions_installed` | `INTEGER DEFAULT 0` | :1645 |
| `player_housing` | `housing_label` | `TEXT` | :1908 |
| `player_housing` | `housing_slots` | `INTEGER` | :1909 |
| `player_housing` | `tax_last_check` | `TEXT DEFAULT NULL` | :1696 |
| `player_housing` | `tax_unpaid_months` | `INTEGER DEFAULT 0` | :1697 |
| `polls` | `archived_day` | `TEXT DEFAULT ''` | :1661 |
| `polls` | `closed_at` | `TIMESTAMP` | :1549 |
| `polls` | `closed_by` | `INTEGER` | :1548 |
| `polls` | `closes_at` | `TIMESTAMP` | :1650 |
| `polls` | `is_archived` | `INTEGER DEFAULT 0` | :1660 |
| `reports` | `credited_troops` | `INTEGER` | :1276 |
| `reports` | `paid` | `INTEGER DEFAULT 0` | :1283 |
| `reports` | `reject_reason` | `TEXT` | :1289 |
| `reports` | `reviewed_at` | `TEXT` | :1293 |
| `reports` | `reviewed_by_name` | `TEXT` | :1290 |
| `reports` | `total_troops` | `INTEGER DEFAULT 0` | :1274 |
| `statuses` | `sort_order` | `INTEGER DEFAULT 0` | :1233 |
| `users` | `about` | `TEXT DEFAULT ''` | :1259 |
| `users` | `active_buff_day` | `TEXT` | :1481 |
| `users` | `alcohol_strong_used_day` | `TEXT DEFAULT NULL` | :1543 |
| `users` | `alcohol_strong_used_today` | `INTEGER DEFAULT 0` | :1542 |
| `users` | `alcohol_weak_used_day` | `TEXT DEFAULT NULL` | :1541 |
| `users` | `alcohol_weak_used_today` | `INTEGER DEFAULT 0` | :1540 |
| `users` | `ap_recovery_day` | `TEXT DEFAULT NULL` | :1535 |
| `users` | `ap_restored_day` | `TEXT DEFAULT NULL` | :1388 |
| `users` | `ap_restored_today` | `INTEGER DEFAULT 0` | :1389 |
| `users` | `beer_used_day` | `TEXT DEFAULT NULL` | :1538 |
| `users` | `beer_used_today` | `INTEGER DEFAULT 0` | :1537 |
| `users` | `callsign` | `TEXT` | :1476 |
| `users` | `callsign_free_used` | `INTEGER DEFAULT 0` | :1694 |
| `users` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1803 |
| `users` | `dodge_buff_until` | `TEXT DEFAULT NULL` | :1802 |
| `users` | `duel_losses` | `INTEGER DEFAULT 0` | :1393 |
| `users` | `duel_rating` | `INTEGER DEFAULT 0` | :1391 |
| `users` | `duel_wins` | `INTEGER DEFAULT 0` | :1392 |
| `users` | `equipment` | `TEXT DEFAULT '{}'` | :1260 |
| `users` | `fish_sold_day` | `TEXT DEFAULT NULL` | :1570 |
| `users` | `fish_sold_today` | `INTEGER DEFAULT 0` | :1571 |
| `users` | `fishing_bait` | `TEXT DEFAULT ''` | :1474 |
| `users` | `forest_attempts_since_boar` | `INTEGER DEFAULT 0` | :1573 |
| `users` | `forest_attempts_since_wolf` | `INTEGER DEFAULT 0` | :1575 |
| `users` | `forest_sold_day` | `TEXT DEFAULT NULL` | :1585 |
| `users` | `forest_sold_today` | `INTEGER DEFAULT 0` | :1586 |
| `users` | `fountain_used_day` | `TEXT DEFAULT NULL` | :1558 |
| `users` | `fountain_used_today` | `INTEGER DEFAULT 0` | :1559 |
| `users` | `frost_day` | `TEXT` | :1479 |
| `users` | `frost_hits` | `INTEGER DEFAULT 0` | :1478 |
| `users` | `gender` | `TEXT` | :1477 |
| `users` | `lang` | `TEXT DEFAULT 'ru'` | :1237 |
| `users` | `lantern_amber_at` | `TEXT DEFAULT NULL` | :1564 |
| `users` | `lantern_medit_day` | `TEXT DEFAULT NULL` | :1563 |
| `users` | `last_active` | `REAL DEFAULT 0` | :1396 |
| `users` | `last_salary_date` | `TIMESTAMP` | :1263 |
| `users` | `legioner` | `INTEGER DEFAULT 0` | :1849 |
| `users` | `logging_attempts_since_owl` | `INTEGER DEFAULT 0` | :1582 |
| `users` | `logging_attempts_since_snake` | `INTEGER DEFAULT 0` | :1581 |
| `users` | `market_license_expires` | `TEXT DEFAULT NULL` | :1693 |
| `users` | `mine_attempts_since_bat` | `INTEGER DEFAULT 0` | :1578 |
| `users` | `notify_enabled` | `INTEGER DEFAULT 1` | :1257 |
| `users` | `profile_public` | `INTEGER DEFAULT 1` | :1258 |
| `users` | `promoted_rank` | `TEXT` | :1236 |
| `users` | `salary` | `INTEGER DEFAULT 0` | :1261 |
| `users` | `salary_debt` | `INTEGER DEFAULT 0` | :1264 |
| `users` | `salary_period_days` | `INTEGER DEFAULT 7` | :1262 |
| `users` | `seaweed_used_day` | `TEXT DEFAULT NULL` | :1532 |
| `users` | `seaweed_used_today` | `INTEGER DEFAULT 0` | :1531 |
| `users` | `shower_used_day` | `TEXT DEFAULT NULL` | :1561 |
| `users` | `shower_used_today` | `INTEGER DEFAULT 0` | :1568 |
| `users` | `snow_misses` | `INTEGER DEFAULT 0` | :1480 |
| `users` | `special_blocked_until` | `TEXT DEFAULT NULL` | :1546 |
| `users` | `special_fails_today` | `INTEGER DEFAULT 0` | :1545 |
| `users` | `wing` | `TEXT` | :1846 |
| `users` | `xp_balance` | `INTEGER DEFAULT 0` | :1241 |
| `water_fish` | `excluded` | `INTEGER DEFAULT 0` | :1472 |
| `water_fish` | `kind` | `TEXT DEFAULT 'fish'` | :1716 |
| `water_fish` | `super_rare` | `INTEGER DEFAULT 0` | :1719 |
| `wings` | `abbr` | `TEXT DEFAULT ''` | :1525 |
| `wings` | `callsign` | `TEXT DEFAULT ''` | :1527 |
| `wings` | `emoji` | `TEXT DEFAULT ''` | :1528 |
| `wings` | `name` | `TEXT DEFAULT ''` | :1526 |
| `wings` | `num` | `TEXT DEFAULT ''` | :1524 |
| `wings` | `sort_order` | `INTEGER DEFAULT 0` | :1529 |

## 2. Идемпотентные засевы и миграции данных

| Функция | Вызывается из main.py | Назначение (первая строка docstring) | db.py |
|---|---|---|---|
| `backfill_rank_statuses` | — | Разово выдать статусы по текущим званиям всех пилотов (войска и админ-звания). | :7132 |
| `ensure_achievements` | ✅ | Идемпотентно засевает награды-уровни достижений и синхронизирует их. | :15982 |
| `ensure_base_status` | — | Базовый статус «Турист» для каждого нового игрока. | :7515 |
| `ensure_base_statuses` | — | Создаёт базовые статусы иерархии, если их нет. | :7470 |
| `ensure_berry_candy_recipe` | — | Рецепт «Леденец из ягод»: черника + малина + сахар. Создаётся скрытым: | :11922 |
| `ensure_bookshelf_item` | ✅ | Книжный шкаф — расширение жилья (покупается в магазине, идемпотентно). | :18070 |
| `ensure_clan_building` | — | — | :18466 |
| `ensure_clan_cape_item` | — | Клановая накидка: экипировка слота «Клановая накидка». Продаётся в клановой | :11904 |
| `ensure_cutting_items` | ✅ | Продукты разделки (требуха, ломтики, филе) — ресурсы вне магазина (идемпотентно). | :17967 |
| `ensure_cutting_recipes` | ✅ | Создаёт рецепты разделки как товары магазина (идемпотентно). | :17954 |
| `ensure_duel_items` | ✅ | Товары Дома Дуэлей: дуэльные перчатки (отдельный слот) и клубная карта. | :13407 |
| `ensure_dungeon_enemy_drops` | ✅ | Синхронизирует врагов существующего данжа с DEFAULT_DUNGEON (дропы, HP, награды, | :15418 |
| `ensure_dungeon_reservoir_items` | ✅ | Идемпотентно добавляет предметы водохранилища подземелья (v0.12.0). | :15341 |
| `ensure_dungeon_shop_items` | ✅ | Идемпотентно добавляет предметы данжа (зелье в магазин, трофеи) — для существующих БД. | :14948 |
| `ensure_fire_mushroom_pool` | — | Огненный гриб — на прогалину с весом 15; по 1 снимаем с пяти самых редких грибов. Один раз. | :11760 |
| `ensure_fire_tree_items` | — | Предметы пожертвования и талисмана: скрыты, без цены продажи, не на рынке. | :11692 |
| `ensure_firelab_enemies` | ✅ | Идемпотентно засевает врагов Огненного Лабиринта (4 обычных + босс). | :12027 |
| `ensure_firelab_items` | ✅ | Идемпотентно создаёт предметы Фазы 3 «Дней Пламенного Круговорота». | :12075 |
| `ensure_fishing_enemies` | ✅ | Идемпотентно засевает врагов рыбалки (мутировавший моллюск) из MOLLUSK_SEED. | :12349 |
| `ensure_forest_berry_items` | — | Ягоды (горсть) и шкура медведя: предметы-ресурсы вне магазина. Идемпотентно. | :11884 |
| `ensure_forest_berry_pool` | — | Таблица ягод поиска по зонам (как у грибов): шансы правит админ. Засев — один раз. | :11730 |
| `ensure_forest_enemies` | ✅ | Идемпотентно засевает врагов леса (кабан и Белый Волк Севера). | :11995 |
| `ensure_forest_items` | ✅ | Идемпотентно создаёт предметы леса (грибы, добыча кабана, жареные блюда, яд). | :10656 |
| `ensure_forest_mushrooms` | ✅ | Идемпотентно засевает пул грибов леса из FOREST_DEFAULTS. | :10831 |
| `ensure_forest_zones` | ✅ | Разовый перенос старого пула леса в зону поляны и засев пула опушки. | :11137 |
| `ensure_fried_firewood_v1` | ✅ | Однократно: жареные блюда требуют пак дров, лечат на 15% сильнее и продаются на +10 НМ. | :11463 |
| `ensure_frost_location_blocks` | — | Добавляет «ледяную глыбу» в блокирующие состояния нужных мест (разово, идемпотентно). | :8526 |
| `ensure_glade_basic_only` | ✅ | Однократно: опушка — только базовые грибы и ягоды, без ядовитого. | :11427 |
| `ensure_item_rarity_unified` | ✅ | Идемпотентно применяет единую градацию редкости (v0.43.10). | :2363 |
| `ensure_kitchen_recipes_v2` | ✅ | Однократно: пак дров в рецептах кухни (пироги, настойки, энергетик, леденец). | :11503 |
| `ensure_kvp_award` | ✅ | — | :13666 |
| `ensure_kvp_items` | ✅ | Обеспечивает эксклюзивный предмет К.В.П. — «Сержантскую трость». | :13380 |
| `ensure_kvp_user` | — | Гарантирует наличие строки прогресса К.В.П. для игрока. | :13945 |
| `ensure_life_items` | ✅ | Идемпотентно добавляет предметы жилья, мебели, семян, ресурсов и продовольствия. | :15165 |
| `ensure_logging_enemies` | ✅ | Идемпотентно засевает врагов Лесозаготовки (Змея и Неясыть). | :10820 |
| `ensure_logging_items` | ✅ | Идемпотентно создаёт предметы Лесозаготовки (топор, бревна, дропы). | :10777 |
| `ensure_market_license_item` | ✅ | Идемпотентно добавляет «Торговую лицензию» в магазин. | :12930 |
| `ensure_mine_enemies` | ✅ | Идемпотентно засевает врагов копи (Летучая мышь) из MINE_BAT_SEED. | :10766 |
| `ensure_mine_items` | ✅ | Идемпотентно создаёт предметы Железной копи (кирка, руда, самоцветы). | :10734 |
| `ensure_mollusk_items` | ✅ | Идемпотентно создаёт предметы моллюска (из его добычи и готового блюда). | :12355 |
| `ensure_passport_item` | ✅ | Создаёт предмет «Паспорт Нордхайма» (категория «Документы»), если его нет. | :13739 |
| `ensure_player_housing` | — | Возвращает жильё игрока, создавая муниципальную квартиру для пилота при первом обращении. | :15563 |
| `ensure_processing_book` | ✅ | Создаёт книгу переработки, эксклюзивный рецепт настоя и предмет настоя (идемпотентно). | :18028 |
| `ensure_processing_recipes` | ✅ | Создаёт четыре рецепта переработки как товары магазина (идемпотентно). | :18000 |
| `ensure_rank_statuses_for_troops` | — | Выдать статус по текущему званию игрока (по войскам или админ-назначению). | :7120 |
| `ensure_recipe_shop_item` | — | Синхронизирует товар-рецепт «Рецепт: <name>» с рецептом (менеджер). | :16460 |
| `ensure_recipe_shop_items` | ✅ | Создаёт в магазине предметы-рецепты категории 'recipes'. | :17848 |
| `ensure_recipes` | ✅ | Идемпотентно засевает рецепты и синхронизирует уже существующие. | :16310 |
| `ensure_snake_meat_v1` | ✅ | Однократно: змея лесозаготовки даёт мясо как кабан (50%) — дописываем дроп в уже засеянную базу. | :17980 |
| `ensure_tourist_booklet` | ✅ | Создаёт предмет «Буклет туриста» и награду «Опытный турист», если их нет. | :13702 |
| `ensure_user_recipes_backfill` | ✅ | Разово открывает все рецепты существующим игрокам. | :18292 |
| `ensure_water_fish` | ✅ | Идемпотентно засевает water_fish из дефолтов. Правившие админом строки | :10160 |
| `ensure_winter_forest` | ✅ | Создаёт зимние грибы, ягоды и ингредиенты переработки и кладёт их в зимние пулы. | :11386 |
| `migrate_legacy_junk` | ✅ | Переносит старые копии мусора (сапог, водоросли) из инвентаря в улов. | :10002 |
| `seed_default_items` | ✅ | Заполняет магазин базовым набором товаров, если он пуст и не было своих товаров. | :13103 |
| `seed_dungeon` | ✅ | — | :13258 |
| `seed_kvp` | ✅ | Создаёт тренировочный данж К.В.П. с врагами (Ефрейтор, Старший сержант), если его нет. | :13329 |
| `seed_locations` | — | Засеивает базовые локации города (Ратуша, Библиотека) как пример управляемого доступа. | :2151 |

## 3. Отдельные скрипты миграций

- `migrate_113.py` — Проверка миграций 0.19.0 на чистой БД: колонки polls, таблица rep_speeches.
- `migrate_113_old.py` — Миграция 0.19.0 поверх БД со старой схемой polls (без closes_at/is_archived).

