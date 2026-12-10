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
| `awards` | `achievement_key` | `TEXT DEFAULT NULL` | :1535 |
| `awards` | `achievement_level` | `INTEGER DEFAULT 0` | :1536 |
| `awards` | `bonus_attack` | `INTEGER DEFAULT 0` | :1514 |
| `awards` | `bonus_crit` | `INTEGER DEFAULT 0` | :1521 |
| `awards` | `bonus_defense` | `INTEGER DEFAULT 0` | :1515 |
| `awards` | `bonus_dodge` | `INTEGER DEFAULT 0` | :1516 |
| `awards` | `bonus_fishing` | `INTEGER DEFAULT 0` | :1517 |
| `awards` | `bonus_hp` | `INTEGER DEFAULT 0` | :1518 |
| `awards` | `bonus_json` | `TEXT DEFAULT '{}'` | :1537 |
| `awards` | `bonus_report_tax` | `INTEGER DEFAULT 0` | :1525 |
| `awards` | `bonus_shop_discount` | `INTEGER DEFAULT 0` | :1524 |
| `awards` | `image` | `TEXT` | :1513 |
| `awards` | `monthly_nm` | `INTEGER DEFAULT 0` | :1529 |
| `awards` | `reward_nm` | `INTEGER DEFAULT 0` | :1528 |
| `buildings` | `required_status` | `TEXT` | :1250 |
| `clan_buildings` | `building_photo_file_id` | `TEXT` | :1979 |
| `clan_members` | `role` | `TEXT NOT NULL DEFAULT 'member'` | :1252 |
| `clans` | `tree_amber_at` | `TEXT DEFAULT NULL` | :1584 |
| `dungeon_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1429 |
| `dungeon_enemies` | `admin_tuned` | `INTEGER DEFAULT 0` | :1467 |
| `dungeon_enemies` | `armor` | `INTEGER DEFAULT 0` | :1425 |
| `dungeon_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1720 |
| `dungeon_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1721 |
| `dungeon_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1427 |
| `dungeon_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1428 |
| `dungeon_enemies` | `damage_max` | `INTEGER DEFAULT 0` | :1424 |
| `dungeon_enemies` | `damage_min` | `INTEGER DEFAULT 0` | :1423 |
| `dungeon_enemies` | `description` | `TEXT` | :1421 |
| `dungeon_enemies` | `dodge` | `INTEGER DEFAULT 0` | :1422 |
| `dungeon_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1426 |
| `dungeon_enemies` | `drops` | `TEXT DEFAULT '[]'` | :1417 |
| `dungeon_enemies` | `effect_resist` | `TEXT DEFAULT NULL` | :1464 |
| `dungeon_enemies` | `frostbite_chance` | `INTEGER DEFAULT 0` | :1722 |
| `dungeon_enemies` | `image` | `TEXT` | :1418 |
| `dungeon_enemies` | `poison_chance` | `INTEGER DEFAULT 0` | :1419 |
| `dungeon_enemies` | `poison_dmg` | `INTEGER DEFAULT 0` | :1420 |
| `dungeons` | `is_training` | `INTEGER DEFAULT 0` | :1710 |
| `dungeons` | `photo_dawn` | `TEXT` | :1480 |
| `dungeons` | `photo_day` | `TEXT` | :1481 |
| `dungeons` | `photo_night` | `TEXT` | :1483 |
| `dungeons` | `photo_rope` | `TEXT` | :1486 |
| `dungeons` | `photo_sunset` | `TEXT` | :1482 |
| `dungeons` | `photo_water` | `TEXT` | :1485 |
| `dungeons` | `rooms_map` | `TEXT` | :1727 |
| `fire_lab_sessions` | `boss_encounters` | `INTEGER DEFAULT 0` | :1986 |
| `fire_lab_sessions` | `effects_json` | `TEXT DEFAULT NULL` | :1985 |
| `fire_lab_sessions` | `enemy_json` | `TEXT DEFAULT NULL` | :1984 |
| `fire_lab_sessions` | `fish_used` | `INTEGER DEFAULT 0` | :1987 |
| `fire_lab_sessions` | `last_active_at` | `TIMESTAMP` | :1993 |
| `fire_lab_sessions` | `tree_open` | `INTEGER DEFAULT 0` | :1991 |
| `fire_lab_sessions` | `well_open` | `INTEGER DEFAULT 0` | :1989 |
| `firelab_enemies` | `armor` | `INTEGER DEFAULT 0` | :1983 |
| `firelab_enemies` | `on_hit_effects` | `TEXT DEFAULT NULL` | :1982 |
| `fish_catches` | `expires_at` | `TIMESTAMP` | :1574 |
| `fish_catches` | `kind` | `TEXT DEFAULT 'fish'` | :1733 |
| `fishing_enemies` | `armor` | `INTEGER DEFAULT 0` | :1440 |
| `fishing_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1438 |
| `fishing_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1439 |
| `forest_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1434 |
| `forest_enemies` | `armor` | `INTEGER DEFAULT 0` | :1430 |
| `forest_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1436 |
| `forest_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1437 |
| `forest_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1432 |
| `forest_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1433 |
| `forest_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1431 |
| `forest_mushrooms` | `zone` | `TEXT DEFAULT 'clearing'` | :1628 |
| `housing_slots` | `embedded` | `INTEGER DEFAULT 0` | :1661 |
| `inventory` | `expires_at` | `TIMESTAMP` | :1569 |
| `inventory` | `plant_data` | `TEXT` | :1571 |
| `inventory` | `shop_qty` | `INTEGER DEFAULT 0` | :1769 |
| `items` | `armor` | `INTEGER DEFAULT 0` | :1283 |
| `items` | `crit_chance` | `INTEGER DEFAULT 0` | :1286 |
| `items` | `crit_mult` | `REAL DEFAULT 0` | :1287 |
| `items` | `cure_frostbite` | `INTEGER DEFAULT 0` | :1724 |
| `items` | `cure_poison` | `INTEGER DEFAULT 0` | :1468 |
| `items` | `damage` | `INTEGER DEFAULT 0` | :1415 |
| `items` | `dodge_bonus` | `INTEGER DEFAULT 0` | :1757 |
| `items` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1761 |
| `items` | `drink_effect` | `TEXT DEFAULT NULL` | :1557 |
| `items` | `equip_slot` | `TEXT` | :1289 |
| `items` | `heal` | `INTEGER DEFAULT 0` | :1416 |
| `items` | `heal_bonus_pct` | `INTEGER DEFAULT 0` | :1756 |
| `items` | `housing_slots` | `INTEGER` | :1925 |
| `items` | `housing_type` | `TEXT` | :1924 |
| `items` | `loot_only` | `INTEGER DEFAULT 0` | :1930 |
| `items` | `market_ok` | `INTEGER DEFAULT 0` | :1730 |
| `items` | `plant_name` | `TEXT` | :1740 |
| `items` | `regen` | `INTEGER DEFAULT 0` | :1478 |
| `items` | `regen_turns` | `INTEGER DEFAULT 0` | :1760 |
| `items` | `required_status` | `TEXT` | :1249 |
| `items` | `restock_enabled` | `INTEGER DEFAULT 0` | :1764 |
| `items` | `restock_target` | `INTEGER DEFAULT 0` | :1765 |
| `items` | `shop_limit` | `INTEGER DEFAULT 0` | :1768 |
| `items` | `weapon_effect` | `TEXT` | :1751 |
| `items` | `weapon_effect_chance` | `INTEGER DEFAULT 0` | :1752 |
| `items` | `weapon_effect_dmg` | `INTEGER DEFAULT 0` | :1753 |
| `locations` | `clearing_photo` | `TEXT DEFAULT NULL` | :1612 |
| `locations` | `fire_photo` | `TEXT DEFAULT NULL` | :1610 |
| `locations` | `glade_photo` | `TEXT DEFAULT NULL` | :1611 |
| `locations` | `logging_photo` | `TEXT DEFAULT NULL` | :1623 |
| `locations` | `mine_level2_photo` | `TEXT DEFAULT NULL` | :1616 |
| `locations` | `mine_level3_photo` | `TEXT DEFAULT NULL` | :1617 |
| `locations` | `mine_level_photo` | `TEXT DEFAULT NULL` | :1615 |
| `locations` | `photo_dawn` | `TEXT` | :1470 |
| `locations` | `photo_day` | `TEXT` | :1471 |
| `locations` | `photo_night` | `TEXT` | :1473 |
| `locations` | `photo_sunset` | `TEXT` | :1472 |
| `locations` | `preview_photo` | `TEXT` | :1469 |
| `locations` | `season_photos` | `TEXT DEFAULT NULL` | :1607 |
| `locations` | `storage_photo` | `TEXT DEFAULT NULL` | :1619 |
| `locations` | `visits` | `INTEGER DEFAULT 0` | :1475 |
| `logging_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1455 |
| `logging_enemies` | `armor` | `INTEGER DEFAULT 0` | :1451 |
| `logging_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1453 |
| `logging_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1454 |
| `logging_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1452 |
| `market_fish` | `base_price` | `INTEGER DEFAULT 0` | :1713 |
| `market_items` | `qty` | `INTEGER DEFAULT 1` | :1716 |
| `mine_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1446 |
| `mine_enemies` | `armor` | `INTEGER DEFAULT 0` | :1442 |
| `mine_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1447 |
| `mine_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1448 |
| `mine_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1444 |
| `mine_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1445 |
| `mine_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1443 |
| `nii_reports` | `photo2_file_id` | `TEXT DEFAULT NULL` | :1539 |
| `park_statues` | `season_images` | `TEXT` | :1487 |
| `player_dungeon_run` | `loot_nm` | `INTEGER DEFAULT 0` | :1402 |
| `player_dungeon_run` | `started_at` | `TIMESTAMP DEFAULT CURRENT_TIMESTAMP` | :1403 |
| `player_housing` | `expansions_installed` | `INTEGER DEFAULT 0` | :1663 |
| `player_housing` | `housing_label` | `TEXT` | :1926 |
| `player_housing` | `housing_slots` | `INTEGER` | :1927 |
| `player_housing` | `tax_last_check` | `TEXT DEFAULT NULL` | :1714 |
| `player_housing` | `tax_unpaid_months` | `INTEGER DEFAULT 0` | :1715 |
| `polls` | `archived_day` | `TEXT DEFAULT ''` | :1679 |
| `polls` | `closed_at` | `TIMESTAMP` | :1567 |
| `polls` | `closed_by` | `INTEGER` | :1566 |
| `polls` | `closes_at` | `TIMESTAMP` | :1668 |
| `polls` | `is_archived` | `INTEGER DEFAULT 0` | :1678 |
| `reports` | `credited_troops` | `INTEGER` | :1294 |
| `reports` | `paid` | `INTEGER DEFAULT 0` | :1301 |
| `reports` | `reject_reason` | `TEXT` | :1307 |
| `reports` | `reviewed_at` | `TEXT` | :1311 |
| `reports` | `reviewed_by_name` | `TEXT` | :1308 |
| `reports` | `total_troops` | `INTEGER DEFAULT 0` | :1292 |
| `statuses` | `sort_order` | `INTEGER DEFAULT 0` | :1251 |
| `users` | `about` | `TEXT DEFAULT ''` | :1277 |
| `users` | `active_buff_day` | `TEXT` | :1499 |
| `users` | `alcohol_strong_used_day` | `TEXT DEFAULT NULL` | :1561 |
| `users` | `alcohol_strong_used_today` | `INTEGER DEFAULT 0` | :1560 |
| `users` | `alcohol_weak_used_day` | `TEXT DEFAULT NULL` | :1559 |
| `users` | `alcohol_weak_used_today` | `INTEGER DEFAULT 0` | :1558 |
| `users` | `ap_recovery_day` | `TEXT DEFAULT NULL` | :1553 |
| `users` | `ap_restored_day` | `TEXT DEFAULT NULL` | :1406 |
| `users` | `ap_restored_today` | `INTEGER DEFAULT 0` | :1407 |
| `users` | `beer_used_day` | `TEXT DEFAULT NULL` | :1556 |
| `users` | `beer_used_today` | `INTEGER DEFAULT 0` | :1555 |
| `users` | `callsign` | `TEXT` | :1494 |
| `users` | `callsign_free_used` | `INTEGER DEFAULT 0` | :1712 |
| `users` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1821 |
| `users` | `dodge_buff_until` | `TEXT DEFAULT NULL` | :1820 |
| `users` | `duel_losses` | `INTEGER DEFAULT 0` | :1411 |
| `users` | `duel_rating` | `INTEGER DEFAULT 0` | :1409 |
| `users` | `duel_wins` | `INTEGER DEFAULT 0` | :1410 |
| `users` | `equipment` | `TEXT DEFAULT '{}'` | :1278 |
| `users` | `fish_sold_day` | `TEXT DEFAULT NULL` | :1588 |
| `users` | `fish_sold_today` | `INTEGER DEFAULT 0` | :1589 |
| `users` | `fishing_bait` | `TEXT DEFAULT ''` | :1492 |
| `users` | `forest_attempts_since_boar` | `INTEGER DEFAULT 0` | :1591 |
| `users` | `forest_attempts_since_wolf` | `INTEGER DEFAULT 0` | :1593 |
| `users` | `forest_sold_day` | `TEXT DEFAULT NULL` | :1603 |
| `users` | `forest_sold_today` | `INTEGER DEFAULT 0` | :1604 |
| `users` | `fountain_used_day` | `TEXT DEFAULT NULL` | :1576 |
| `users` | `fountain_used_today` | `INTEGER DEFAULT 0` | :1577 |
| `users` | `frost_day` | `TEXT` | :1497 |
| `users` | `frost_hits` | `INTEGER DEFAULT 0` | :1496 |
| `users` | `gender` | `TEXT` | :1495 |
| `users` | `lang` | `TEXT DEFAULT 'ru'` | :1255 |
| `users` | `lantern_amber_at` | `TEXT DEFAULT NULL` | :1582 |
| `users` | `lantern_medit_day` | `TEXT DEFAULT NULL` | :1581 |
| `users` | `last_active` | `REAL DEFAULT 0` | :1414 |
| `users` | `last_salary_date` | `TIMESTAMP` | :1281 |
| `users` | `legioner` | `INTEGER DEFAULT 0` | :1867 |
| `users` | `logging_attempts_since_owl` | `INTEGER DEFAULT 0` | :1600 |
| `users` | `logging_attempts_since_snake` | `INTEGER DEFAULT 0` | :1599 |
| `users` | `market_license_expires` | `TEXT DEFAULT NULL` | :1711 |
| `users` | `mine_attempts_since_bat` | `INTEGER DEFAULT 0` | :1596 |
| `users` | `notify_enabled` | `INTEGER DEFAULT 1` | :1275 |
| `users` | `profile_public` | `INTEGER DEFAULT 1` | :1276 |
| `users` | `promoted_rank` | `TEXT` | :1254 |
| `users` | `salary` | `INTEGER DEFAULT 0` | :1279 |
| `users` | `salary_debt` | `INTEGER DEFAULT 0` | :1282 |
| `users` | `salary_period_days` | `INTEGER DEFAULT 7` | :1280 |
| `users` | `seaweed_used_day` | `TEXT DEFAULT NULL` | :1550 |
| `users` | `seaweed_used_today` | `INTEGER DEFAULT 0` | :1549 |
| `users` | `shower_used_day` | `TEXT DEFAULT NULL` | :1579 |
| `users` | `shower_used_today` | `INTEGER DEFAULT 0` | :1586 |
| `users` | `snow_misses` | `INTEGER DEFAULT 0` | :1498 |
| `users` | `special_blocked_until` | `TEXT DEFAULT NULL` | :1564 |
| `users` | `special_fails_today` | `INTEGER DEFAULT 0` | :1563 |
| `users` | `wing` | `TEXT` | :1864 |
| `users` | `xp_balance` | `INTEGER DEFAULT 0` | :1259 |
| `water_fish` | `excluded` | `INTEGER DEFAULT 0` | :1490 |
| `water_fish` | `kind` | `TEXT DEFAULT 'fish'` | :1734 |
| `water_fish` | `super_rare` | `INTEGER DEFAULT 0` | :1737 |
| `wings` | `abbr` | `TEXT DEFAULT ''` | :1543 |
| `wings` | `callsign` | `TEXT DEFAULT ''` | :1545 |
| `wings` | `emoji` | `TEXT DEFAULT ''` | :1546 |
| `wings` | `name` | `TEXT DEFAULT ''` | :1544 |
| `wings` | `num` | `TEXT DEFAULT ''` | :1542 |
| `wings` | `sort_order` | `INTEGER DEFAULT 0` | :1547 |

## 2. Идемпотентные засевы и миграции данных

| Функция | Вызывается из main.py | Назначение (первая строка docstring) | db.py |
|---|---|---|---|
| `backfill_rank_statuses` | — | Разово выдать статусы по текущим званиям всех пилотов (войска и админ-звания). | :7176 |
| `ensure_achievements` | ✅ | Идемпотентно засевает награды-уровни достижений и синхронизирует их. | :16121 |
| `ensure_base_status` | — | Базовый статус «Турист» для каждого нового игрока. | :7559 |
| `ensure_base_statuses` | — | Создаёт базовые статусы иерархии, если их нет. | :7514 |
| `ensure_berry_candy_recipe` | — | Рецепт «Леденец из ягод»: черника + малина + сахар. Создаётся скрытым: | :12093 |
| `ensure_bookshelf_item` | ✅ | Книжный шкаф — расширение жилья (покупается в магазине, идемпотентно). | :18277 |
| `ensure_clan_building` | — | — | :18919 |
| `ensure_clan_cape_item` | — | Клановая накидка: экипировка слота «Клановая накидка». Продаётся в клановой | :12075 |
| `ensure_cooked_base_dishes` | ✅ | Создаёт предметы шести базовых блюд и синхронизирует лечение и цены с COOKED_BASE_DISHES. | :11683 |
| `ensure_cutting_book` | ✅ | Книга разделки для клановой библиотеки + эксклюзивный рецепт «Рыбный стейк с грибным соусом». | :18414 |
| `ensure_cutting_items` | ✅ | Продукты разделки (требуха, ломтики, филе) — ресурсы вне магазина (идемпотентно). | :18174 |
| `ensure_cutting_recipes` | ✅ | Создаёт рецепты разделки как товары магазина (идемпотентно). | :18161 |
| `ensure_duel_items` | ✅ | Товары Дома Дуэлей: дуэльные перчатки (отдельный слот) и клубная карта. | :13578 |
| `ensure_dungeon_enemy_drops` | ✅ | Синхронизирует врагов существующего данжа с DEFAULT_DUNGEON (дропы, HP, награды, | :15557 |
| `ensure_dungeon_reservoir_items` | ✅ | Идемпотентно добавляет предметы водохранилища подземелья (v0.12.0). | :15501 |
| `ensure_dungeon_shop_items` | ✅ | Идемпотентно добавляет предметы данжа (зелье в магазин, трофеи) — для существующих БД. | :15119 |
| `ensure_fire_mushroom_pool` | — | Огненный гриб — на прогалину с весом 15; по 1 снимаем с пяти самых редких грибов. Один раз. | :11931 |
| `ensure_fire_tree_items` | — | Предметы пожертвования и талисмана: скрыты, без цены продажи, не на рынке. | :11863 |
| `ensure_firelab_enemies` | ✅ | Идемпотентно засевает врагов Огненного Лабиринта (4 обычных + босс). | :12198 |
| `ensure_firelab_items` | ✅ | Идемпотентно создаёт предметы Фазы 3 «Дней Пламенного Круговорота». | :12246 |
| `ensure_fishing_enemies` | ✅ | Идемпотентно засевает врагов рыбалки (мутировавший моллюск) из MOLLUSK_SEED. | :12520 |
| `ensure_forest_berry_items` | — | Ягоды (горсть) и шкура медведя: предметы-ресурсы вне магазина. Идемпотентно. | :12055 |
| `ensure_forest_berry_pool` | — | Таблица ягод поиска по зонам (как у грибов): шансы правит админ. Засев — один раз. | :11901 |
| `ensure_forest_enemies` | ✅ | Идемпотентно засевает врагов леса (кабан и Белый Волк Севера). | :12166 |
| `ensure_forest_items` | ✅ | Идемпотентно создаёт предметы леса (грибы, добыча кабана, жареные блюда, яд). | :10716 |
| `ensure_forest_mushrooms` | ✅ | Идемпотентно засевает пул грибов леса из FOREST_DEFAULTS. | :10882 |
| `ensure_forest_zones` | ✅ | Разовый перенос старого пула леса в зону поляны и засев пула опушки. | :11188 |
| `ensure_fried_firewood_v1` | ✅ | Однократно: жареные блюда требуют пак дров, лечат на 15% сильнее и продаются на +10 НМ. | :11514 |
| `ensure_frost_location_blocks` | — | Добавляет «ледяную глыбу» в блокирующие состояния нужных мест (разово, идемпотентно). | :8570 |
| `ensure_glade_basic_only` | ✅ | Однократно: опушка — только базовые грибы и ягоды, без ядовитого. | :11478 |
| `ensure_item_rarity_unified` | ✅ | Идемпотентно применяет единую градацию редкости (v0.43.10). | :2400 |
| `ensure_kitchen_recipes_v2` | ✅ | Однократно: пак дров в рецептах кухни (пироги, настойки, энергетик, леденец). | :11554 |
| `ensure_kvp_award` | ✅ | — | :13837 |
| `ensure_kvp_items` | ✅ | Обеспечивает эксклюзивный предмет К.В.П. — «Сержантскую трость». | :13551 |
| `ensure_kvp_user` | — | Гарантирует наличие строки прогресса К.В.П. для игрока. | :14116 |
| `ensure_life_items` | ✅ | Идемпотентно добавляет предметы жилья, мебели, семян, ресурсов и продовольствия. | :15336 |
| `ensure_logging_enemies` | ✅ | Идемпотентно засевает врагов Лесозаготовки (Змея и Неясыть). | :10871 |
| `ensure_logging_items` | ✅ | Идемпотентно создаёт предметы Лесозаготовки (топор, бревна, дропы). | :10828 |
| `ensure_market_license_item` | ✅ | Идемпотентно добавляет «Торговую лицензию» в магазин. | :13101 |
| `ensure_mine_enemies` | ✅ | Идемпотентно засевает врагов копи (Летучая мышь) из MINE_BAT_SEED. | :10817 |
| `ensure_mine_items` | ✅ | Идемпотентно создаёт предметы Железной копи (кирка, руда, самоцветы). | :10785 |
| `ensure_mollusk_items` | ✅ | Идемпотентно создаёт предметы моллюска (из его добычи и готового блюда). | :12526 |
| `ensure_mushroom_book` | ✅ | Книга «Основы грибной кухни Том 1»: три блюда из грибных расходников и эксклюзивное соте. | :18484 |
| `ensure_passport_item` | ✅ | Создаёт предмет «Паспорт Нордхайма» (категория «Документы»), если его нет. | :13910 |
| `ensure_player_housing` | — | Возвращает жильё игрока, создавая муниципальную квартиру для пилота при первом обращении. | :15702 |
| `ensure_processing_book` | ✅ | Создаёт книгу переработки, эксклюзивный рецепт настоя и предмет настоя (идемпотентно). | :18235 |
| `ensure_processing_recipes` | ✅ | Создаёт четыре рецепта переработки как товары магазина (идемпотентно). | :18207 |
| `ensure_rank_statuses_for_troops` | — | Выдать статус по текущему званию игрока (по войскам или админ-назначению). | :7164 |
| `ensure_recipe_shop_item` | — | Синхронизирует товар-рецепт «Рецепт: <name>» с рецептом (менеджер). | :16598 |
| `ensure_recipe_shop_items` | ✅ | Создаёт в магазине предметы-рецепты категории 'recipes'. | :18048 |
| `ensure_recipes` | ✅ | Идемпотентно засевает рецепты и синхронизирует уже существующие. | :16448 |
| `ensure_snake_meat_v1` | ✅ | Однократно: змея лесозаготовки даёт мясо как кабан (50%) — дописываем дроп в уже засеянную базу. | :18187 |
| `ensure_themed_books` | ✅ | Книги «Основы рыбной/мясной кухни Севера»: три базовых блюда и эксклюзивное блюдо с регенерацией. | :18555 |
| `ensure_tourist_booklet` | ✅ | Создаёт предмет «Буклет туриста» и награду «Опытный турист», если их нет. | :13873 |
| `ensure_user_recipes_backfill` | ✅ | Разово открывает все рецепты существующим игрокам. | :18745 |
| `ensure_water_fish` | ✅ | Идемпотентно засевает water_fish из дефолтов. Правившие админом строки | :10252 |
| `ensure_winter_forest` | ✅ | Создаёт зимние грибы, ягоды и ингредиенты переработки и кладёт их в зимние пулы. | :11437 |
| `migrate_legacy_junk` | ✅ | Переносит старые копии мусора (сапог, водоросли) из инвентаря в улов. | :10094 |
| `seed_default_items` | ✅ | Заполняет магазин базовым набором товаров, если он пуст и не было своих товаров. | :13274 |
| `seed_dungeon` | ✅ | — | :13429 |
| `seed_kvp` | ✅ | Создаёт тренировочный данж К.В.П. с врагами (Ефрейтор, Старший сержант), если его нет. | :13500 |
| `seed_locations` | — | Засеивает базовые локации города (Ратуша, Библиотека) как пример управляемого доступа. | :2169 |

## 3. Отдельные скрипты миграций

- `migrate_113.py` — Проверка миграций 0.19.0 на чистой БД: колонки polls, таблица rep_speeches.
- `migrate_113_old.py` — Миграция 0.19.0 поверх БД со старой схемой polls (без closes_at/is_archived).

