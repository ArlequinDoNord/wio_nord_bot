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
| `awards` | `achievement_key` | `TEXT DEFAULT NULL` | :1534 |
| `awards` | `achievement_level` | `INTEGER DEFAULT 0` | :1535 |
| `awards` | `bonus_attack` | `INTEGER DEFAULT 0` | :1513 |
| `awards` | `bonus_crit` | `INTEGER DEFAULT 0` | :1520 |
| `awards` | `bonus_defense` | `INTEGER DEFAULT 0` | :1514 |
| `awards` | `bonus_dodge` | `INTEGER DEFAULT 0` | :1515 |
| `awards` | `bonus_fishing` | `INTEGER DEFAULT 0` | :1516 |
| `awards` | `bonus_hp` | `INTEGER DEFAULT 0` | :1517 |
| `awards` | `bonus_json` | `TEXT DEFAULT '{}'` | :1536 |
| `awards` | `bonus_report_tax` | `INTEGER DEFAULT 0` | :1524 |
| `awards` | `bonus_shop_discount` | `INTEGER DEFAULT 0` | :1523 |
| `awards` | `image` | `TEXT` | :1512 |
| `awards` | `monthly_nm` | `INTEGER DEFAULT 0` | :1528 |
| `awards` | `reward_nm` | `INTEGER DEFAULT 0` | :1527 |
| `buildings` | `required_status` | `TEXT` | :1249 |
| `clan_buildings` | `building_photo_file_id` | `TEXT` | :1978 |
| `clan_members` | `role` | `TEXT NOT NULL DEFAULT 'member'` | :1251 |
| `clans` | `tree_amber_at` | `TEXT DEFAULT NULL` | :1583 |
| `dungeon_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1428 |
| `dungeon_enemies` | `admin_tuned` | `INTEGER DEFAULT 0` | :1466 |
| `dungeon_enemies` | `armor` | `INTEGER DEFAULT 0` | :1424 |
| `dungeon_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1719 |
| `dungeon_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1720 |
| `dungeon_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1426 |
| `dungeon_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1427 |
| `dungeon_enemies` | `damage_max` | `INTEGER DEFAULT 0` | :1423 |
| `dungeon_enemies` | `damage_min` | `INTEGER DEFAULT 0` | :1422 |
| `dungeon_enemies` | `description` | `TEXT` | :1420 |
| `dungeon_enemies` | `dodge` | `INTEGER DEFAULT 0` | :1421 |
| `dungeon_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1425 |
| `dungeon_enemies` | `drops` | `TEXT DEFAULT '[]'` | :1416 |
| `dungeon_enemies` | `effect_resist` | `TEXT DEFAULT NULL` | :1463 |
| `dungeon_enemies` | `frostbite_chance` | `INTEGER DEFAULT 0` | :1721 |
| `dungeon_enemies` | `image` | `TEXT` | :1417 |
| `dungeon_enemies` | `poison_chance` | `INTEGER DEFAULT 0` | :1418 |
| `dungeon_enemies` | `poison_dmg` | `INTEGER DEFAULT 0` | :1419 |
| `dungeons` | `is_training` | `INTEGER DEFAULT 0` | :1709 |
| `dungeons` | `photo_dawn` | `TEXT` | :1479 |
| `dungeons` | `photo_day` | `TEXT` | :1480 |
| `dungeons` | `photo_night` | `TEXT` | :1482 |
| `dungeons` | `photo_rope` | `TEXT` | :1485 |
| `dungeons` | `photo_sunset` | `TEXT` | :1481 |
| `dungeons` | `photo_water` | `TEXT` | :1484 |
| `dungeons` | `rooms_map` | `TEXT` | :1726 |
| `fire_lab_sessions` | `boss_encounters` | `INTEGER DEFAULT 0` | :1985 |
| `fire_lab_sessions` | `effects_json` | `TEXT DEFAULT NULL` | :1984 |
| `fire_lab_sessions` | `enemy_json` | `TEXT DEFAULT NULL` | :1983 |
| `fire_lab_sessions` | `fish_used` | `INTEGER DEFAULT 0` | :1986 |
| `fire_lab_sessions` | `last_active_at` | `TIMESTAMP` | :1992 |
| `fire_lab_sessions` | `tree_open` | `INTEGER DEFAULT 0` | :1990 |
| `fire_lab_sessions` | `well_open` | `INTEGER DEFAULT 0` | :1988 |
| `firelab_enemies` | `armor` | `INTEGER DEFAULT 0` | :1982 |
| `firelab_enemies` | `on_hit_effects` | `TEXT DEFAULT NULL` | :1981 |
| `fish_catches` | `expires_at` | `TIMESTAMP` | :1573 |
| `fish_catches` | `kind` | `TEXT DEFAULT 'fish'` | :1732 |
| `fishing_enemies` | `armor` | `INTEGER DEFAULT 0` | :1439 |
| `fishing_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1437 |
| `fishing_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1438 |
| `forest_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1433 |
| `forest_enemies` | `armor` | `INTEGER DEFAULT 0` | :1429 |
| `forest_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1435 |
| `forest_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1436 |
| `forest_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1431 |
| `forest_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1432 |
| `forest_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1430 |
| `forest_mushrooms` | `zone` | `TEXT DEFAULT 'clearing'` | :1627 |
| `housing_slots` | `embedded` | `INTEGER DEFAULT 0` | :1660 |
| `inventory` | `expires_at` | `TIMESTAMP` | :1568 |
| `inventory` | `plant_data` | `TEXT` | :1570 |
| `inventory` | `shop_qty` | `INTEGER DEFAULT 0` | :1768 |
| `items` | `armor` | `INTEGER DEFAULT 0` | :1282 |
| `items` | `crit_chance` | `INTEGER DEFAULT 0` | :1285 |
| `items` | `crit_mult` | `REAL DEFAULT 0` | :1286 |
| `items` | `cure_frostbite` | `INTEGER DEFAULT 0` | :1723 |
| `items` | `cure_poison` | `INTEGER DEFAULT 0` | :1467 |
| `items` | `damage` | `INTEGER DEFAULT 0` | :1414 |
| `items` | `dodge_bonus` | `INTEGER DEFAULT 0` | :1756 |
| `items` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1760 |
| `items` | `drink_effect` | `TEXT DEFAULT NULL` | :1556 |
| `items` | `equip_slot` | `TEXT` | :1288 |
| `items` | `heal` | `INTEGER DEFAULT 0` | :1415 |
| `items` | `heal_bonus_pct` | `INTEGER DEFAULT 0` | :1755 |
| `items` | `housing_slots` | `INTEGER` | :1924 |
| `items` | `housing_type` | `TEXT` | :1923 |
| `items` | `loot_only` | `INTEGER DEFAULT 0` | :1929 |
| `items` | `market_ok` | `INTEGER DEFAULT 0` | :1729 |
| `items` | `plant_name` | `TEXT` | :1739 |
| `items` | `regen` | `INTEGER DEFAULT 0` | :1477 |
| `items` | `regen_turns` | `INTEGER DEFAULT 0` | :1759 |
| `items` | `required_status` | `TEXT` | :1248 |
| `items` | `restock_enabled` | `INTEGER DEFAULT 0` | :1763 |
| `items` | `restock_target` | `INTEGER DEFAULT 0` | :1764 |
| `items` | `shop_limit` | `INTEGER DEFAULT 0` | :1767 |
| `items` | `weapon_effect` | `TEXT` | :1750 |
| `items` | `weapon_effect_chance` | `INTEGER DEFAULT 0` | :1751 |
| `items` | `weapon_effect_dmg` | `INTEGER DEFAULT 0` | :1752 |
| `locations` | `clearing_photo` | `TEXT DEFAULT NULL` | :1611 |
| `locations` | `fire_photo` | `TEXT DEFAULT NULL` | :1609 |
| `locations` | `glade_photo` | `TEXT DEFAULT NULL` | :1610 |
| `locations` | `logging_photo` | `TEXT DEFAULT NULL` | :1622 |
| `locations` | `mine_level2_photo` | `TEXT DEFAULT NULL` | :1615 |
| `locations` | `mine_level3_photo` | `TEXT DEFAULT NULL` | :1616 |
| `locations` | `mine_level_photo` | `TEXT DEFAULT NULL` | :1614 |
| `locations` | `photo_dawn` | `TEXT` | :1469 |
| `locations` | `photo_day` | `TEXT` | :1470 |
| `locations` | `photo_night` | `TEXT` | :1472 |
| `locations` | `photo_sunset` | `TEXT` | :1471 |
| `locations` | `preview_photo` | `TEXT` | :1468 |
| `locations` | `season_photos` | `TEXT DEFAULT NULL` | :1606 |
| `locations` | `storage_photo` | `TEXT DEFAULT NULL` | :1618 |
| `locations` | `visits` | `INTEGER DEFAULT 0` | :1474 |
| `logging_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1454 |
| `logging_enemies` | `armor` | `INTEGER DEFAULT 0` | :1450 |
| `logging_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1452 |
| `logging_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1453 |
| `logging_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1451 |
| `market_fish` | `base_price` | `INTEGER DEFAULT 0` | :1712 |
| `market_items` | `qty` | `INTEGER DEFAULT 1` | :1715 |
| `mine_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1445 |
| `mine_enemies` | `armor` | `INTEGER DEFAULT 0` | :1441 |
| `mine_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1446 |
| `mine_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1447 |
| `mine_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1443 |
| `mine_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1444 |
| `mine_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1442 |
| `nii_reports` | `photo2_file_id` | `TEXT DEFAULT NULL` | :1538 |
| `park_statues` | `season_images` | `TEXT` | :1486 |
| `player_dungeon_run` | `loot_nm` | `INTEGER DEFAULT 0` | :1401 |
| `player_dungeon_run` | `started_at` | `TIMESTAMP DEFAULT CURRENT_TIMESTAMP` | :1402 |
| `player_housing` | `expansions_installed` | `INTEGER DEFAULT 0` | :1662 |
| `player_housing` | `housing_label` | `TEXT` | :1925 |
| `player_housing` | `housing_slots` | `INTEGER` | :1926 |
| `player_housing` | `tax_last_check` | `TEXT DEFAULT NULL` | :1713 |
| `player_housing` | `tax_unpaid_months` | `INTEGER DEFAULT 0` | :1714 |
| `polls` | `archived_day` | `TEXT DEFAULT ''` | :1678 |
| `polls` | `closed_at` | `TIMESTAMP` | :1566 |
| `polls` | `closed_by` | `INTEGER` | :1565 |
| `polls` | `closes_at` | `TIMESTAMP` | :1667 |
| `polls` | `is_archived` | `INTEGER DEFAULT 0` | :1677 |
| `reports` | `credited_troops` | `INTEGER` | :1293 |
| `reports` | `paid` | `INTEGER DEFAULT 0` | :1300 |
| `reports` | `reject_reason` | `TEXT` | :1306 |
| `reports` | `reviewed_at` | `TEXT` | :1310 |
| `reports` | `reviewed_by_name` | `TEXT` | :1307 |
| `reports` | `total_troops` | `INTEGER DEFAULT 0` | :1291 |
| `statuses` | `sort_order` | `INTEGER DEFAULT 0` | :1250 |
| `users` | `about` | `TEXT DEFAULT ''` | :1276 |
| `users` | `active_buff_day` | `TEXT` | :1498 |
| `users` | `alcohol_strong_used_day` | `TEXT DEFAULT NULL` | :1560 |
| `users` | `alcohol_strong_used_today` | `INTEGER DEFAULT 0` | :1559 |
| `users` | `alcohol_weak_used_day` | `TEXT DEFAULT NULL` | :1558 |
| `users` | `alcohol_weak_used_today` | `INTEGER DEFAULT 0` | :1557 |
| `users` | `ap_recovery_day` | `TEXT DEFAULT NULL` | :1552 |
| `users` | `ap_restored_day` | `TEXT DEFAULT NULL` | :1405 |
| `users` | `ap_restored_today` | `INTEGER DEFAULT 0` | :1406 |
| `users` | `beer_used_day` | `TEXT DEFAULT NULL` | :1555 |
| `users` | `beer_used_today` | `INTEGER DEFAULT 0` | :1554 |
| `users` | `callsign` | `TEXT` | :1493 |
| `users` | `callsign_free_used` | `INTEGER DEFAULT 0` | :1711 |
| `users` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1820 |
| `users` | `dodge_buff_until` | `TEXT DEFAULT NULL` | :1819 |
| `users` | `duel_losses` | `INTEGER DEFAULT 0` | :1410 |
| `users` | `duel_rating` | `INTEGER DEFAULT 0` | :1408 |
| `users` | `duel_wins` | `INTEGER DEFAULT 0` | :1409 |
| `users` | `equipment` | `TEXT DEFAULT '{}'` | :1277 |
| `users` | `fish_sold_day` | `TEXT DEFAULT NULL` | :1587 |
| `users` | `fish_sold_today` | `INTEGER DEFAULT 0` | :1588 |
| `users` | `fishing_bait` | `TEXT DEFAULT ''` | :1491 |
| `users` | `forest_attempts_since_boar` | `INTEGER DEFAULT 0` | :1590 |
| `users` | `forest_attempts_since_wolf` | `INTEGER DEFAULT 0` | :1592 |
| `users` | `forest_sold_day` | `TEXT DEFAULT NULL` | :1602 |
| `users` | `forest_sold_today` | `INTEGER DEFAULT 0` | :1603 |
| `users` | `fountain_used_day` | `TEXT DEFAULT NULL` | :1575 |
| `users` | `fountain_used_today` | `INTEGER DEFAULT 0` | :1576 |
| `users` | `frost_day` | `TEXT` | :1496 |
| `users` | `frost_hits` | `INTEGER DEFAULT 0` | :1495 |
| `users` | `gender` | `TEXT` | :1494 |
| `users` | `lang` | `TEXT DEFAULT 'ru'` | :1254 |
| `users` | `lantern_amber_at` | `TEXT DEFAULT NULL` | :1581 |
| `users` | `lantern_medit_day` | `TEXT DEFAULT NULL` | :1580 |
| `users` | `last_active` | `REAL DEFAULT 0` | :1413 |
| `users` | `last_salary_date` | `TIMESTAMP` | :1280 |
| `users` | `legioner` | `INTEGER DEFAULT 0` | :1866 |
| `users` | `logging_attempts_since_owl` | `INTEGER DEFAULT 0` | :1599 |
| `users` | `logging_attempts_since_snake` | `INTEGER DEFAULT 0` | :1598 |
| `users` | `market_license_expires` | `TEXT DEFAULT NULL` | :1710 |
| `users` | `mine_attempts_since_bat` | `INTEGER DEFAULT 0` | :1595 |
| `users` | `notify_enabled` | `INTEGER DEFAULT 1` | :1274 |
| `users` | `profile_public` | `INTEGER DEFAULT 1` | :1275 |
| `users` | `promoted_rank` | `TEXT` | :1253 |
| `users` | `salary` | `INTEGER DEFAULT 0` | :1278 |
| `users` | `salary_debt` | `INTEGER DEFAULT 0` | :1281 |
| `users` | `salary_period_days` | `INTEGER DEFAULT 7` | :1279 |
| `users` | `seaweed_used_day` | `TEXT DEFAULT NULL` | :1549 |
| `users` | `seaweed_used_today` | `INTEGER DEFAULT 0` | :1548 |
| `users` | `shower_used_day` | `TEXT DEFAULT NULL` | :1578 |
| `users` | `shower_used_today` | `INTEGER DEFAULT 0` | :1585 |
| `users` | `snow_misses` | `INTEGER DEFAULT 0` | :1497 |
| `users` | `special_blocked_until` | `TEXT DEFAULT NULL` | :1563 |
| `users` | `special_fails_today` | `INTEGER DEFAULT 0` | :1562 |
| `users` | `wing` | `TEXT` | :1863 |
| `users` | `xp_balance` | `INTEGER DEFAULT 0` | :1258 |
| `water_fish` | `excluded` | `INTEGER DEFAULT 0` | :1489 |
| `water_fish` | `kind` | `TEXT DEFAULT 'fish'` | :1733 |
| `water_fish` | `super_rare` | `INTEGER DEFAULT 0` | :1736 |
| `wings` | `abbr` | `TEXT DEFAULT ''` | :1542 |
| `wings` | `callsign` | `TEXT DEFAULT ''` | :1544 |
| `wings` | `emoji` | `TEXT DEFAULT ''` | :1545 |
| `wings` | `name` | `TEXT DEFAULT ''` | :1543 |
| `wings` | `num` | `TEXT DEFAULT ''` | :1541 |
| `wings` | `sort_order` | `INTEGER DEFAULT 0` | :1546 |

## 2. Идемпотентные засевы и миграции данных

| Функция | Вызывается из main.py | Назначение (первая строка docstring) | db.py |
|---|---|---|---|
| `backfill_rank_statuses` | — | Разово выдать статусы по текущим званиям всех пилотов (войска и админ-звания). | :7183 |
| `ensure_achievements` | ✅ | Идемпотентно засевает награды-уровни достижений и синхронизирует их. | :16111 |
| `ensure_base_status` | — | Базовый статус «Турист» для каждого нового игрока. | :7566 |
| `ensure_base_statuses` | — | Создаёт базовые статусы иерархии, если их нет. | :7521 |
| `ensure_berry_candy_recipe` | — | Рецепт «Леденец из ягод»: черника + малина + сахар. Создаётся скрытым: | :12083 |
| `ensure_bookshelf_item` | ✅ | Книжный шкаф — расширение жилья (покупается в магазине, идемпотентно). | :18248 |
| `ensure_clan_building` | — | — | :18890 |
| `ensure_clan_cape_item` | — | Клановая накидка: экипировка слота «Клановая накидка». Продаётся в клановой | :12065 |
| `ensure_cooked_base_dishes` | ✅ | Создаёт предметы шести базовых блюд и синхронизирует лечение и цены с COOKED_BASE_DISHES. | :11673 |
| `ensure_cutting_book` | ✅ | Книга разделки для клановой библиотеки + эксклюзивный рецепт «Рыбный стейк с грибным соусом». | :18385 |
| `ensure_cutting_items` | ✅ | Продукты разделки (требуха, ломтики, филе) — ресурсы вне магазина (идемпотентно). | :18145 |
| `ensure_cutting_recipes` | ✅ | Создаёт рецепты разделки как товары магазина (идемпотентно). | :18132 |
| `ensure_duel_items` | ✅ | Товары Дома Дуэлей: дуэльные перчатки (отдельный слот) и клубная карта. | :13568 |
| `ensure_dungeon_enemy_drops` | ✅ | Синхронизирует врагов существующего данжа с DEFAULT_DUNGEON (дропы, HP, награды, | :15547 |
| `ensure_dungeon_reservoir_items` | ✅ | Идемпотентно добавляет предметы водохранилища подземелья (v0.12.0). | :15491 |
| `ensure_dungeon_shop_items` | ✅ | Идемпотентно добавляет предметы данжа (зелье в магазин, трофеи) — для существующих БД. | :15109 |
| `ensure_fire_mushroom_pool` | — | Огненный гриб — на прогалину с весом 15; по 1 снимаем с пяти самых редких грибов. Один раз. | :11921 |
| `ensure_fire_tree_items` | — | Предметы пожертвования и талисмана: скрыты, без цены продажи, не на рынке. | :11853 |
| `ensure_firelab_enemies` | ✅ | Идемпотентно засевает врагов Огненного Лабиринта (4 обычных + босс). | :12188 |
| `ensure_firelab_items` | ✅ | Идемпотентно создаёт предметы Фазы 3 «Дней Пламенного Круговорота». | :12236 |
| `ensure_fishing_enemies` | ✅ | Идемпотентно засевает врагов рыбалки (мутировавший моллюск) из MOLLUSK_SEED. | :12510 |
| `ensure_forest_berry_items` | — | Ягоды (горсть) и шкура медведя: предметы-ресурсы вне магазина. Идемпотентно. | :12045 |
| `ensure_forest_berry_pool` | — | Таблица ягод поиска по зонам (как у грибов): шансы правит админ. Засев — один раз. | :11891 |
| `ensure_forest_enemies` | ✅ | Идемпотентно засевает врагов леса (кабан и Белый Волк Севера). | :12156 |
| `ensure_forest_items` | ✅ | Идемпотентно создаёт предметы леса (грибы, добыча кабана, жареные блюда, яд). | :10721 |
| `ensure_forest_mushrooms` | ✅ | Идемпотентно засевает пул грибов леса из FOREST_DEFAULTS. | :10887 |
| `ensure_forest_zones` | ✅ | Разовый перенос старого пула леса в зону поляны и засев пула опушки. | :11193 |
| `ensure_fried_firewood_v1` | ✅ | Однократно: жареные блюда требуют пак дров, лечат на 15% сильнее и продаются на +10 НМ. | :11519 |
| `ensure_frost_location_blocks` | — | Добавляет «ледяную глыбу» в блокирующие состояния нужных мест (разово, идемпотентно). | :8577 |
| `ensure_glade_basic_only` | ✅ | Однократно: опушка — только базовые грибы и ягоды, без ядовитого. | :11483 |
| `ensure_item_rarity_unified` | ✅ | Идемпотентно применяет единую градацию редкости (v0.43.10). | :2399 |
| `ensure_kitchen_recipes_v2` | ✅ | Однократно: пак дров в рецептах кухни (пироги, настойки, энергетик, леденец). | :11559 |
| `ensure_kvp_award` | ✅ | — | :13827 |
| `ensure_kvp_items` | ✅ | Обеспечивает эксклюзивный предмет К.В.П. — «Сержантскую трость». | :13541 |
| `ensure_kvp_user` | — | Гарантирует наличие строки прогресса К.В.П. для игрока. | :14106 |
| `ensure_life_items` | ✅ | Идемпотентно добавляет предметы жилья, мебели, семян, ресурсов и продовольствия. | :15326 |
| `ensure_logging_enemies` | ✅ | Идемпотентно засевает врагов Лесозаготовки (Змея и Неясыть). | :10876 |
| `ensure_logging_items` | ✅ | Идемпотентно создаёт предметы Лесозаготовки (топор, бревна, дропы). | :10833 |
| `ensure_market_license_item` | ✅ | Идемпотентно добавляет «Торговую лицензию» в магазин. | :13091 |
| `ensure_mine_enemies` | ✅ | Идемпотентно засевает врагов копи (Летучая мышь) из MINE_BAT_SEED. | :10822 |
| `ensure_mine_items` | ✅ | Идемпотентно создаёт предметы Железной копи (кирка, руда, самоцветы). | :10790 |
| `ensure_mollusk_items` | ✅ | Идемпотентно создаёт предметы моллюска (из его добычи и готового блюда). | :12516 |
| `ensure_mushroom_book` | ✅ | Книга «Основы грибной кухни Том 1»: три блюда из грибных расходников и эксклюзивное соте. | :18455 |
| `ensure_passport_item` | ✅ | Создаёт предмет «Паспорт Нордхайма» (категория «Документы»), если его нет. | :13900 |
| `ensure_player_housing` | — | Возвращает жильё игрока, создавая муниципальную квартиру для пилота при первом обращении. | :15692 |
| `ensure_processing_book` | ✅ | Создаёт книгу переработки, эксклюзивный рецепт настоя и предмет настоя (идемпотентно). | :18206 |
| `ensure_processing_recipes` | ✅ | Создаёт четыре рецепта переработки как товары магазина (идемпотентно). | :18178 |
| `ensure_rank_statuses_for_troops` | — | Выдать статус по текущему званию игрока (по войскам или админ-назначению). | :7171 |
| `ensure_recipe_shop_item` | — | Синхронизирует товар-рецепт «Рецепт: <name>» с рецептом (менеджер). | :16588 |
| `ensure_recipe_shop_items` | ✅ | Создаёт в магазине предметы-рецепты категории 'recipes'. | :18019 |
| `ensure_recipes` | ✅ | Идемпотентно засевает рецепты и синхронизирует уже существующие. | :16438 |
| `ensure_snake_meat_v1` | ✅ | Однократно: змея лесозаготовки даёт мясо как кабан (50%) — дописываем дроп в уже засеянную базу. | :18158 |
| `ensure_themed_books` | ✅ | Книги «Основы рыбной/мясной кухни Севера»: три базовых блюда и эксклюзивное блюдо с регенерацией. | :18526 |
| `ensure_tourist_booklet` | ✅ | Создаёт предмет «Буклет туриста» и награду «Опытный турист», если их нет. | :13863 |
| `ensure_user_recipes_backfill` | ✅ | Разово открывает все рецепты существующим игрокам. | :18716 |
| `ensure_water_fish` | ✅ | Идемпотентно засевает water_fish из дефолтов. Правившие админом строки | :10257 |
| `ensure_winter_forest` | ✅ | Создаёт зимние грибы, ягоды и ингредиенты переработки и кладёт их в зимние пулы. | :11442 |
| `migrate_legacy_junk` | ✅ | Переносит старые копии мусора (сапог, водоросли) из инвентаря в улов. | :10099 |
| `seed_default_items` | ✅ | Заполняет магазин базовым набором товаров, если он пуст и не было своих товаров. | :13264 |
| `seed_dungeon` | ✅ | — | :13419 |
| `seed_kvp` | ✅ | Создаёт тренировочный данж К.В.П. с врагами (Ефрейтор, Старший сержант), если его нет. | :13490 |
| `seed_locations` | — | Засеивает базовые локации города (Ратуша, Библиотека) как пример управляемого доступа. | :2168 |

## 3. Отдельные скрипты миграций

- `migrate_113.py` — Проверка миграций 0.19.0 на чистой БД: колонки polls, таблица rep_speeches.
- `migrate_113_old.py` — Миграция 0.19.0 поверх БД со старой схемой polls (без closes_at/is_archived).

