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

Всего вызовов: **216**; таблиц: **32**.

| Таблица | Колонка | Тип / значение по умолчанию | db.py |
|---|---|---|---|
| `awards` | `achievement_key` | `TEXT DEFAULT NULL` | :1568 |
| `awards` | `achievement_level` | `INTEGER DEFAULT 0` | :1569 |
| `awards` | `bonus_attack` | `INTEGER DEFAULT 0` | :1547 |
| `awards` | `bonus_crit` | `INTEGER DEFAULT 0` | :1554 |
| `awards` | `bonus_defense` | `INTEGER DEFAULT 0` | :1548 |
| `awards` | `bonus_dodge` | `INTEGER DEFAULT 0` | :1549 |
| `awards` | `bonus_fishing` | `INTEGER DEFAULT 0` | :1550 |
| `awards` | `bonus_hp` | `INTEGER DEFAULT 0` | :1551 |
| `awards` | `bonus_json` | `TEXT DEFAULT '{}'` | :1570 |
| `awards` | `bonus_report_tax` | `INTEGER DEFAULT 0` | :1558 |
| `awards` | `bonus_shop_discount` | `INTEGER DEFAULT 0` | :1557 |
| `awards` | `image` | `TEXT` | :1546 |
| `awards` | `monthly_nm` | `INTEGER DEFAULT 0` | :1562 |
| `awards` | `reward_nm` | `INTEGER DEFAULT 0` | :1561 |
| `buildings` | `required_status` | `TEXT` | :1278 |
| `clan_buildings` | `building_photo_file_id` | `TEXT` | :2069 |
| `clan_members` | `role` | `TEXT NOT NULL DEFAULT 'member'` | :1280 |
| `clans` | `tree_amber_at` | `TEXT DEFAULT NULL` | :1617 |
| `dungeon_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1457 |
| `dungeon_enemies` | `admin_tuned` | `INTEGER DEFAULT 0` | :1495 |
| `dungeon_enemies` | `armor` | `INTEGER DEFAULT 0` | :1453 |
| `dungeon_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1755 |
| `dungeon_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1756 |
| `dungeon_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1455 |
| `dungeon_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1456 |
| `dungeon_enemies` | `damage_max` | `INTEGER DEFAULT 0` | :1452 |
| `dungeon_enemies` | `damage_min` | `INTEGER DEFAULT 0` | :1451 |
| `dungeon_enemies` | `description` | `TEXT` | :1449 |
| `dungeon_enemies` | `dodge` | `INTEGER DEFAULT 0` | :1450 |
| `dungeon_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1454 |
| `dungeon_enemies` | `drops` | `TEXT DEFAULT '[]'` | :1445 |
| `dungeon_enemies` | `effect_resist` | `TEXT DEFAULT NULL` | :1492 |
| `dungeon_enemies` | `frostbite_chance` | `INTEGER DEFAULT 0` | :1757 |
| `dungeon_enemies` | `image` | `TEXT` | :1446 |
| `dungeon_enemies` | `poison_chance` | `INTEGER DEFAULT 0` | :1447 |
| `dungeon_enemies` | `poison_dmg` | `INTEGER DEFAULT 0` | :1448 |
| `dungeons` | `is_training` | `INTEGER DEFAULT 0` | :1743 |
| `dungeons` | `photo_dawn` | `TEXT` | :1508 |
| `dungeons` | `photo_day` | `TEXT` | :1509 |
| `dungeons` | `photo_night` | `TEXT` | :1511 |
| `dungeons` | `photo_rope` | `TEXT` | :1514 |
| `dungeons` | `photo_sunset` | `TEXT` | :1510 |
| `dungeons` | `photo_water` | `TEXT` | :1513 |
| `dungeons` | `rooms_map` | `TEXT` | :1762 |
| `fire_lab_sessions` | `boss_encounters` | `INTEGER DEFAULT 0` | :2076 |
| `fire_lab_sessions` | `effects_json` | `TEXT DEFAULT NULL` | :2075 |
| `fire_lab_sessions` | `enemy_json` | `TEXT DEFAULT NULL` | :2074 |
| `fire_lab_sessions` | `fish_used` | `INTEGER DEFAULT 0` | :2077 |
| `fire_lab_sessions` | `last_active_at` | `TIMESTAMP` | :2083 |
| `fire_lab_sessions` | `tree_open` | `INTEGER DEFAULT 0` | :2081 |
| `fire_lab_sessions` | `well_open` | `INTEGER DEFAULT 0` | :2079 |
| `firelab_enemies` | `armor` | `INTEGER DEFAULT 0` | :2073 |
| `firelab_enemies` | `on_hit_effects` | `TEXT DEFAULT NULL` | :2072 |
| `fish_catches` | `expires_at` | `TIMESTAMP` | :1607 |
| `fish_catches` | `kind` | `TEXT DEFAULT 'fish'` | :1768 |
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
| `forest_mushrooms` | `zone` | `TEXT DEFAULT 'clearing'` | :1661 |
| `housing_slots` | `embedded` | `INTEGER DEFAULT 0` | :1694 |
| `inventory` | `expires_at` | `TIMESTAMP` | :1602 |
| `inventory` | `plant_data` | `TEXT` | :1604 |
| `inventory` | `shop_qty` | `INTEGER DEFAULT 0` | :1804 |
| `items` | `armor` | `INTEGER DEFAULT 0` | :1311 |
| `items` | `crit_chance` | `INTEGER DEFAULT 0` | :1314 |
| `items` | `crit_mult` | `REAL DEFAULT 0` | :1315 |
| `items` | `cure_frostbite` | `INTEGER DEFAULT 0` | :1759 |
| `items` | `cure_poison` | `INTEGER DEFAULT 0` | :1496 |
| `items` | `damage` | `INTEGER DEFAULT 0` | :1443 |
| `items` | `dodge_bonus` | `INTEGER DEFAULT 0` | :1792 |
| `items` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1796 |
| `items` | `drink_effect` | `TEXT DEFAULT NULL` | :1590 |
| `items` | `equip_slot` | `TEXT` | :1317 |
| `items` | `heal` | `INTEGER DEFAULT 0` | :1444 |
| `items` | `heal_bonus_pct` | `INTEGER DEFAULT 0` | :1791 |
| `items` | `housing_slots` | `INTEGER` | :2012 |
| `items` | `housing_type` | `TEXT` | :2011 |
| `items` | `loot_only` | `INTEGER DEFAULT 0` | :2017 |
| `items` | `market_ok` | `INTEGER DEFAULT 0` | :1765 |
| `items` | `plant_name` | `TEXT` | :1775 |
| `items` | `regen` | `INTEGER DEFAULT 0` | :1506 |
| `items` | `regen_turns` | `INTEGER DEFAULT 0` | :1795 |
| `items` | `required_status` | `TEXT` | :1277 |
| `items` | `restock_enabled` | `INTEGER DEFAULT 0` | :1799 |
| `items` | `restock_target` | `INTEGER DEFAULT 0` | :1800 |
| `items` | `shop_limit` | `INTEGER DEFAULT 0` | :1803 |
| `items` | `weapon_effect` | `TEXT` | :1786 |
| `items` | `weapon_effect_chance` | `INTEGER DEFAULT 0` | :1787 |
| `items` | `weapon_effect_dmg` | `INTEGER DEFAULT 0` | :1788 |
| `locations` | `clearing_photo` | `TEXT DEFAULT NULL` | :1645 |
| `locations` | `fire_photo` | `TEXT DEFAULT NULL` | :1643 |
| `locations` | `glade_photo` | `TEXT DEFAULT NULL` | :1644 |
| `locations` | `logging_photo` | `TEXT DEFAULT NULL` | :1656 |
| `locations` | `mine_level2_photo` | `TEXT DEFAULT NULL` | :1649 |
| `locations` | `mine_level3_photo` | `TEXT DEFAULT NULL` | :1650 |
| `locations` | `mine_level_photo` | `TEXT DEFAULT NULL` | :1648 |
| `locations` | `photo_dawn` | `TEXT` | :1498 |
| `locations` | `photo_day` | `TEXT` | :1499 |
| `locations` | `photo_night` | `TEXT` | :1501 |
| `locations` | `photo_sunset` | `TEXT` | :1500 |
| `locations` | `preview_photo` | `TEXT` | :1497 |
| `locations` | `season_photos` | `TEXT DEFAULT NULL` | :1640 |
| `locations` | `storage_photo` | `TEXT DEFAULT NULL` | :1652 |
| `locations` | `visits` | `INTEGER DEFAULT 0` | :1503 |
| `logging_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1483 |
| `logging_enemies` | `armor` | `INTEGER DEFAULT 0` | :1479 |
| `logging_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1481 |
| `logging_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1482 |
| `logging_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1480 |
| `market_fish` | `base_price` | `INTEGER DEFAULT 0` | :1746 |
| `market_items` | `qty` | `INTEGER DEFAULT 1` | :1749 |
| `market_items` | `shop_qty` | `INTEGER DEFAULT 0` | :1751 |
| `mine_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1474 |
| `mine_enemies` | `armor` | `INTEGER DEFAULT 0` | :1470 |
| `mine_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1475 |
| `mine_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1476 |
| `mine_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1472 |
| `mine_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1473 |
| `mine_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1471 |
| `nii_reports` | `photo2_file_id` | `TEXT DEFAULT NULL` | :1572 |
| `park_statues` | `season_images` | `TEXT` | :1515 |
| `player_dungeon_run` | `loot_nm` | `INTEGER DEFAULT 0` | :1430 |
| `player_dungeon_run` | `started_at` | `TIMESTAMP DEFAULT CURRENT_TIMESTAMP` | :1431 |
| `player_housing` | `expansions_installed` | `INTEGER DEFAULT 0` | :1696 |
| `player_housing` | `housing_label` | `TEXT` | :2013 |
| `player_housing` | `housing_slots` | `INTEGER` | :2014 |
| `player_housing` | `tax_last_check` | `TEXT DEFAULT NULL` | :1747 |
| `player_housing` | `tax_unpaid_months` | `INTEGER DEFAULT 0` | :1748 |
| `polls` | `archived_day` | `TEXT DEFAULT ''` | :1712 |
| `polls` | `closed_at` | `TIMESTAMP` | :1600 |
| `polls` | `closed_by` | `INTEGER` | :1599 |
| `polls` | `closes_at` | `TIMESTAMP` | :1701 |
| `polls` | `is_archived` | `INTEGER DEFAULT 0` | :1711 |
| `reports` | `credited_troops` | `INTEGER` | :1322 |
| `reports` | `paid` | `INTEGER DEFAULT 0` | :1329 |
| `reports` | `reject_reason` | `TEXT` | :1335 |
| `reports` | `reviewed_at` | `TEXT` | :1339 |
| `reports` | `reviewed_by_name` | `TEXT` | :1336 |
| `reports` | `total_troops` | `INTEGER DEFAULT 0` | :1320 |
| `snow_defense` | `fort_icy` | `INTEGER NOT NULL DEFAULT 0` | :1527 |
| `statuses` | `sort_order` | `INTEGER DEFAULT 0` | :1279 |
| `users` | `about` | `TEXT DEFAULT ''` | :1305 |
| `users` | `active_buff_day` | `TEXT` | :1530 |
| `users` | `alcohol_strong_used_day` | `TEXT DEFAULT NULL` | :1594 |
| `users` | `alcohol_strong_used_today` | `INTEGER DEFAULT 0` | :1593 |
| `users` | `alcohol_weak_used_day` | `TEXT DEFAULT NULL` | :1592 |
| `users` | `alcohol_weak_used_today` | `INTEGER DEFAULT 0` | :1591 |
| `users` | `ap_recovery_day` | `TEXT DEFAULT NULL` | :1586 |
| `users` | `ap_restored_day` | `TEXT DEFAULT NULL` | :1434 |
| `users` | `ap_restored_today` | `INTEGER DEFAULT 0` | :1435 |
| `users` | `arm_hurt_left` | `INTEGER DEFAULT 0` | :1532 |
| `users` | `artel_quest_done` | `INTEGER NOT NULL DEFAULT 0` | :1528 |
| `users` | `beer_used_day` | `TEXT DEFAULT NULL` | :1589 |
| `users` | `beer_used_today` | `INTEGER DEFAULT 0` | :1588 |
| `users` | `callsign` | `TEXT` | :1522 |
| `users` | `callsign_free_used` | `INTEGER DEFAULT 0` | :1745 |
| `users` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1908 |
| `users` | `dodge_buff_until` | `TEXT DEFAULT NULL` | :1907 |
| `users` | `duel_losses` | `INTEGER DEFAULT 0` | :1439 |
| `users` | `duel_rating` | `INTEGER DEFAULT 0` | :1437 |
| `users` | `duel_wins` | `INTEGER DEFAULT 0` | :1438 |
| `users` | `equipment` | `TEXT DEFAULT '{}'` | :1306 |
| `users` | `fish_sold_day` | `TEXT DEFAULT NULL` | :1621 |
| `users` | `fish_sold_today` | `INTEGER DEFAULT 0` | :1622 |
| `users` | `fishing_bait` | `TEXT DEFAULT ''` | :1520 |
| `users` | `forest_attempts_since_boar` | `INTEGER DEFAULT 0` | :1624 |
| `users` | `forest_attempts_since_wolf` | `INTEGER DEFAULT 0` | :1626 |
| `users` | `forest_sold_day` | `TEXT DEFAULT NULL` | :1636 |
| `users` | `forest_sold_today` | `INTEGER DEFAULT 0` | :1637 |
| `users` | `fountain_used_day` | `TEXT DEFAULT NULL` | :1609 |
| `users` | `fountain_used_today` | `INTEGER DEFAULT 0` | :1610 |
| `users` | `frost_day` | `TEXT` | :1525 |
| `users` | `frost_hits` | `INTEGER DEFAULT 0` | :1524 |
| `users` | `gather_buff_left` | `INTEGER NOT NULL DEFAULT 0` | :1529 |
| `users` | `gender` | `TEXT` | :1523 |
| `users` | `lang` | `TEXT DEFAULT 'ru'` | :1283 |
| `users` | `lantern_amber_at` | `TEXT DEFAULT NULL` | :1615 |
| `users` | `lantern_medit_day` | `TEXT DEFAULT NULL` | :1614 |
| `users` | `last_active` | `REAL DEFAULT 0` | :1442 |
| `users` | `last_salary_date` | `TIMESTAMP` | :1309 |
| `users` | `legioner` | `INTEGER DEFAULT 0` | :1954 |
| `users` | `logging_attempts_since_owl` | `INTEGER DEFAULT 0` | :1633 |
| `users` | `logging_attempts_since_snake` | `INTEGER DEFAULT 0` | :1632 |
| `users` | `market_license_expires` | `TEXT DEFAULT NULL` | :1744 |
| `users` | `mine_attempts_since_bat` | `INTEGER DEFAULT 0` | :1629 |
| `users` | `notify_enabled` | `INTEGER DEFAULT 1` | :1303 |
| `users` | `profile_public` | `INTEGER DEFAULT 1` | :1304 |
| `users` | `promoted_rank` | `TEXT` | :1282 |
| `users` | `salary` | `INTEGER DEFAULT 0` | :1307 |
| `users` | `salary_debt` | `INTEGER DEFAULT 0` | :1310 |
| `users` | `salary_period_days` | `INTEGER DEFAULT 7` | :1308 |
| `users` | `seaweed_used_day` | `TEXT DEFAULT NULL` | :1583 |
| `users` | `seaweed_used_today` | `INTEGER DEFAULT 0` | :1582 |
| `users` | `shower_used_day` | `TEXT DEFAULT NULL` | :1612 |
| `users` | `shower_used_today` | `INTEGER DEFAULT 0` | :1619 |
| `users` | `snow_misses` | `INTEGER DEFAULT 0` | :1526 |
| `users` | `special_blocked_until` | `TEXT DEFAULT NULL` | :1597 |
| `users` | `special_fails_today` | `INTEGER DEFAULT 0` | :1596 |
| `users` | `wing` | `TEXT` | :1951 |
| `users` | `xp_balance` | `INTEGER DEFAULT 0` | :1287 |
| `water_fish` | `excluded` | `INTEGER DEFAULT 0` | :1518 |
| `water_fish` | `kind` | `TEXT DEFAULT 'fish'` | :1769 |
| `water_fish` | `super_rare` | `INTEGER DEFAULT 0` | :1772 |
| `wings` | `abbr` | `TEXT DEFAULT ''` | :1576 |
| `wings` | `callsign` | `TEXT DEFAULT ''` | :1578 |
| `wings` | `emoji` | `TEXT DEFAULT ''` | :1579 |
| `wings` | `name` | `TEXT DEFAULT ''` | :1577 |
| `wings` | `num` | `TEXT DEFAULT ''` | :1575 |
| `wings` | `sort_order` | `INTEGER DEFAULT 0` | :1580 |

## 2. Идемпотентные засевы и миграции данных

| Функция | Вызывается из main.py | Назначение (первая строка docstring) | db.py |
|---|---|---|---|
| `backfill_rank_statuses` | — | Разово выдать статусы по текущим званиям всех пилотов (войска и админ-звания). | :7697 |
| `ensure_achievements` | ✅ | Идемпотентно засевает награды-уровни достижений и синхронизирует их. | :16914 |
| `ensure_base_status` | — | Базовый статус «Турист» для каждого нового игрока. | :8080 |
| `ensure_base_statuses` | — | Создаёт базовые статусы иерархии, если их нет. | :8035 |
| `ensure_berry_candy_recipe` | — | Рецепт «Леденец из ягод»: черника + малина + сахар. Создаётся скрытым: | :12751 |
| `ensure_bookshelf_item` | ✅ | Книжный шкаф — расширение жилья (покупается в магазине, идемпотентно). | :19271 |
| `ensure_clan_building` | — | — | :19913 |
| `ensure_clan_cape_item` | — | Клановая накидка: экипировка слота «Клановая накидка». Продаётся в клановой | :12733 |
| `ensure_cooked_base_dishes` | ✅ | Создаёт предметы шести базовых блюд и синхронизирует лечение и цены с COOKED_BASE_DISHES. | :12334 |
| `ensure_cutting_book` | ✅ | Книга разделки для клановой библиотеки + эксклюзивный рецепт «Рыбный стейк с грибным соусом». | :19408 |
| `ensure_cutting_items` | ✅ | Продукты разделки (требуха, ломтики, филе) — ресурсы вне магазина (идемпотентно). | :19167 |
| `ensure_cutting_recipes` | ✅ | Создаёт рецепты разделки как товары магазина (идемпотентно). | :19153 |
| `ensure_duel_items` | ✅ | Товары Дома Дуэлей: дуэльные перчатки (отдельный слот) и клубная карта. | :14236 |
| `ensure_dungeon_enemy_drops` | ✅ | Синхронизирует врагов существующего данжа с DEFAULT_DUNGEON (дропы, HP, награды, | :16340 |
| `ensure_dungeon_reservoir_items` | ✅ | Идемпотентно добавляет предметы водохранилища подземелья (v0.12.0). | :16284 |
| `ensure_dungeon_shop_items` | ✅ | Идемпотентно добавляет предметы данжа (зелье в магазин, трофеи) — для существующих БД. | :15902 |
| `ensure_fire_mushroom_pool` | — | Огненный гриб — на прогалину с весом 15; по 1 снимаем с пяти самых редких грибов. Один раз. | :12589 |
| `ensure_fire_tree_items` | — | Предметы пожертвования и талисмана: скрыты, без цены продажи, не на рынке. | :12521 |
| `ensure_firelab_enemies` | ✅ | Идемпотентно засевает врагов Огненного Лабиринта (4 обычных + босс). | :12856 |
| `ensure_firelab_items` | ✅ | Идемпотентно создаёт предметы Фазы 3 «Дней Пламенного Круговорота». | :12904 |
| `ensure_fishing_enemies` | ✅ | Идемпотентно засевает врагов рыбалки (мутировавший моллюск) из MOLLUSK_SEED. | :13178 |
| `ensure_forest_berry_items` | — | Ягоды (горсть) и шкура медведя: предметы-ресурсы вне магазина. Идемпотентно. | :12713 |
| `ensure_forest_berry_pool` | — | Таблица ягод поиска по зонам (как у грибов): шансы правит админ. Засев — один раз. | :12559 |
| `ensure_forest_enemies` | ✅ | Идемпотентно засевает врагов леса (кабан и Белый Волк Севера). | :12824 |
| `ensure_forest_items` | ✅ | Идемпотентно создаёт предметы леса (грибы, добыча кабана, жареные блюда, яд). | :11367 |
| `ensure_forest_mushrooms` | ✅ | Идемпотентно засевает пул грибов леса из FOREST_DEFAULTS. | :11533 |
| `ensure_forest_zones` | ✅ | Разовый перенос старого пула леса в зону поляны и засев пула опушки. | :11839 |
| `ensure_fried_firewood_v1` | ✅ | Однократно: жареные блюда требуют пак дров, лечат на 15% сильнее и продаются на +10 НМ. | :12165 |
| `ensure_frost_location_blocks` | — | Добавляет «ледяную глыбу» в блокирующие состояния нужных мест (разово, идемпотентно). | :9073 |
| `ensure_gandalf_achievement` | ✅ | Ачивка «Гендальф»: переносит старую награду, один раз выдаёт по «Мука», ведёт user_achievements. | :14606 |
| `ensure_glade_basic_only` | ✅ | Однократно: опушка — только базовые грибы и ягоды, без ядовитого. | :12129 |
| `ensure_item_rarity_unified` | ✅ | Идемпотентно применяет единую градацию редкости (v0.43.10). | :2550 |
| `ensure_kitchen_recipes_v2` | ✅ | Однократно: пак дров в рецептах кухни (пироги, настойки, энергетик, леденец). | :12205 |
| `ensure_kvp_award` | ✅ | — | :14495 |
| `ensure_kvp_items` | ✅ | Обеспечивает эксклюзивный предмет К.В.П. — «Сержантскую трость». | :14209 |
| `ensure_kvp_user` | — | Гарантирует наличие строки прогресса К.В.П. для игрока. | :14865 |
| `ensure_life_items` | ✅ | Идемпотентно добавляет предметы жилья, мебели, семян, ресурсов и продовольствия. | :16119 |
| `ensure_logging_enemies` | ✅ | Идемпотентно засевает врагов Лесозаготовки (Змея и Неясыть). | :11522 |
| `ensure_logging_items` | ✅ | Идемпотентно создаёт предметы Лесозаготовки (топор, бревна, дропы). | :11479 |
| `ensure_market_license_item` | ✅ | Идемпотентно добавляет «Торговую лицензию» в магазин. | :13759 |
| `ensure_mine_enemies` | ✅ | Идемпотентно засевает врагов копи (Летучая мышь) из MINE_BAT_SEED. | :11468 |
| `ensure_mine_items` | ✅ | Идемпотентно создаёт предметы Железной копи (кирка, руда, самоцветы). | :11436 |
| `ensure_mollusk_items` | ✅ | Идемпотентно создаёт предметы моллюска (из его добычи и готового блюда). | :13184 |
| `ensure_mushroom_book` | ✅ | Книга «Основы грибной кухни Том 1»: три блюда из грибных расходников и эксклюзивное соте. | :19478 |
| `ensure_passport_item` | ✅ | Создаёт предмет «Паспорт Нордхайма» (категория «Документы»), если его нет. | :14659 |
| `ensure_player_housing` | — | Возвращает жильё игрока, создавая муниципальную квартиру для пилота при первом обращении. | :16485 |
| `ensure_processing_book` | ✅ | Создаёт книгу переработки, эксклюзивный рецепт настоя и предмет настоя (идемпотентно). | :19229 |
| `ensure_processing_recipes` | ✅ | Создаёт четыре рецепта переработки как товары магазина (идемпотентно). | :19200 |
| `ensure_rank_statuses_for_troops` | — | Выдать статус по текущему званию игрока (по войскам или админ-назначению). | :7685 |
| `ensure_recipe_shop_item` | — | Синхронизирует товар-рецепт «Рецепт: <name>» с рецептом (менеджер). | :17456 |
| `ensure_recipe_shop_items` | ✅ | Создаёт в магазине предметы-рецепты категории 'recipes'. | :18989 |
| `ensure_recipes` | ✅ | Идемпотентно засевает рецепты и синхронизирует уже существующие. | :17306 |
| `ensure_snake_meat_v1` | ✅ | Однократно: змея лесозаготовки даёт мясо как кабан (50%) — дописываем дроп в уже засеянную базу. | :19180 |
| `ensure_themed_books` | ✅ | Книги «Основы рыбной/мясной кухни Севера»: три базовых блюда и эксклюзивное блюдо с регенерацией. | :19549 |
| `ensure_tourist_booklet` | ✅ | Создаёт предмет «Буклет туриста» и награду «Опытный турист», если их нет. | :14531 |
| `ensure_user_recipes_backfill` | ✅ | Разово открывает все рецепты существующим игрокам. | :19739 |
| `ensure_water_fish` | ✅ | Идемпотентно засевает water_fish из дефолтов. Правившие админом строки | :10903 |
| `ensure_winter_forest` | ✅ | Создаёт зимние грибы, ягоды и ингредиенты переработки и кладёт их в зимние пулы. | :12088 |
| `migrate_legacy_junk` | ✅ | Переносит старые копии мусора (сапог, водоросли) из инвентаря в улов. | :10696 |
| `seed_default_items` | ✅ | Заполняет магазин базовым набором товаров, если он пуст и не было своих товаров. | :13932 |
| `seed_dungeon` | ✅ | — | :14087 |
| `seed_kvp` | ✅ | Создаёт тренировочный данж К.В.П. с врагами (Ефрейтор, Старший сержант), если его нет. | :14158 |
| `seed_locations` | — | Засеивает базовые локации города (Ратуша, Библиотека) как пример управляемого доступа. | :2319 |

## 3. Отдельные скрипты миграций

- `migrate_113.py` — Проверка миграций 0.19.0 на чистой БД: колонки polls, таблица rep_speeches.
- `migrate_113_old.py` — Миграция 0.19.0 поверх БД со старой схемой polls (без closes_at/is_archived).

