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
| `awards` | `achievement_key` | `TEXT DEFAULT NULL` | :1525 |
| `awards` | `achievement_level` | `INTEGER DEFAULT 0` | :1526 |
| `awards` | `bonus_attack` | `INTEGER DEFAULT 0` | :1504 |
| `awards` | `bonus_crit` | `INTEGER DEFAULT 0` | :1511 |
| `awards` | `bonus_defense` | `INTEGER DEFAULT 0` | :1505 |
| `awards` | `bonus_dodge` | `INTEGER DEFAULT 0` | :1506 |
| `awards` | `bonus_fishing` | `INTEGER DEFAULT 0` | :1507 |
| `awards` | `bonus_hp` | `INTEGER DEFAULT 0` | :1508 |
| `awards` | `bonus_json` | `TEXT DEFAULT '{}'` | :1527 |
| `awards` | `bonus_report_tax` | `INTEGER DEFAULT 0` | :1515 |
| `awards` | `bonus_shop_discount` | `INTEGER DEFAULT 0` | :1514 |
| `awards` | `image` | `TEXT` | :1503 |
| `awards` | `monthly_nm` | `INTEGER DEFAULT 0` | :1519 |
| `awards` | `reward_nm` | `INTEGER DEFAULT 0` | :1518 |
| `buildings` | `required_status` | `TEXT` | :1240 |
| `clan_buildings` | `building_photo_file_id` | `TEXT` | :1969 |
| `clan_members` | `role` | `TEXT NOT NULL DEFAULT 'member'` | :1242 |
| `clans` | `tree_amber_at` | `TEXT DEFAULT NULL` | :1574 |
| `dungeon_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1419 |
| `dungeon_enemies` | `admin_tuned` | `INTEGER DEFAULT 0` | :1457 |
| `dungeon_enemies` | `armor` | `INTEGER DEFAULT 0` | :1415 |
| `dungeon_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1710 |
| `dungeon_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1711 |
| `dungeon_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1417 |
| `dungeon_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1418 |
| `dungeon_enemies` | `damage_max` | `INTEGER DEFAULT 0` | :1414 |
| `dungeon_enemies` | `damage_min` | `INTEGER DEFAULT 0` | :1413 |
| `dungeon_enemies` | `description` | `TEXT` | :1411 |
| `dungeon_enemies` | `dodge` | `INTEGER DEFAULT 0` | :1412 |
| `dungeon_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1416 |
| `dungeon_enemies` | `drops` | `TEXT DEFAULT '[]'` | :1407 |
| `dungeon_enemies` | `effect_resist` | `TEXT DEFAULT NULL` | :1454 |
| `dungeon_enemies` | `frostbite_chance` | `INTEGER DEFAULT 0` | :1712 |
| `dungeon_enemies` | `image` | `TEXT` | :1408 |
| `dungeon_enemies` | `poison_chance` | `INTEGER DEFAULT 0` | :1409 |
| `dungeon_enemies` | `poison_dmg` | `INTEGER DEFAULT 0` | :1410 |
| `dungeons` | `is_training` | `INTEGER DEFAULT 0` | :1700 |
| `dungeons` | `photo_dawn` | `TEXT` | :1470 |
| `dungeons` | `photo_day` | `TEXT` | :1471 |
| `dungeons` | `photo_night` | `TEXT` | :1473 |
| `dungeons` | `photo_rope` | `TEXT` | :1476 |
| `dungeons` | `photo_sunset` | `TEXT` | :1472 |
| `dungeons` | `photo_water` | `TEXT` | :1475 |
| `dungeons` | `rooms_map` | `TEXT` | :1717 |
| `fire_lab_sessions` | `boss_encounters` | `INTEGER DEFAULT 0` | :1976 |
| `fire_lab_sessions` | `effects_json` | `TEXT DEFAULT NULL` | :1975 |
| `fire_lab_sessions` | `enemy_json` | `TEXT DEFAULT NULL` | :1974 |
| `fire_lab_sessions` | `fish_used` | `INTEGER DEFAULT 0` | :1977 |
| `fire_lab_sessions` | `last_active_at` | `TIMESTAMP` | :1983 |
| `fire_lab_sessions` | `tree_open` | `INTEGER DEFAULT 0` | :1981 |
| `fire_lab_sessions` | `well_open` | `INTEGER DEFAULT 0` | :1979 |
| `firelab_enemies` | `armor` | `INTEGER DEFAULT 0` | :1973 |
| `firelab_enemies` | `on_hit_effects` | `TEXT DEFAULT NULL` | :1972 |
| `fish_catches` | `expires_at` | `TIMESTAMP` | :1564 |
| `fish_catches` | `kind` | `TEXT DEFAULT 'fish'` | :1723 |
| `fishing_enemies` | `armor` | `INTEGER DEFAULT 0` | :1430 |
| `fishing_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1428 |
| `fishing_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1429 |
| `forest_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1424 |
| `forest_enemies` | `armor` | `INTEGER DEFAULT 0` | :1420 |
| `forest_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1426 |
| `forest_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1427 |
| `forest_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1422 |
| `forest_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1423 |
| `forest_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1421 |
| `forest_mushrooms` | `zone` | `TEXT DEFAULT 'clearing'` | :1618 |
| `housing_slots` | `embedded` | `INTEGER DEFAULT 0` | :1651 |
| `inventory` | `expires_at` | `TIMESTAMP` | :1559 |
| `inventory` | `plant_data` | `TEXT` | :1561 |
| `inventory` | `shop_qty` | `INTEGER DEFAULT 0` | :1759 |
| `items` | `armor` | `INTEGER DEFAULT 0` | :1273 |
| `items` | `crit_chance` | `INTEGER DEFAULT 0` | :1276 |
| `items` | `crit_mult` | `REAL DEFAULT 0` | :1277 |
| `items` | `cure_frostbite` | `INTEGER DEFAULT 0` | :1714 |
| `items` | `cure_poison` | `INTEGER DEFAULT 0` | :1458 |
| `items` | `damage` | `INTEGER DEFAULT 0` | :1405 |
| `items` | `dodge_bonus` | `INTEGER DEFAULT 0` | :1747 |
| `items` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1751 |
| `items` | `drink_effect` | `TEXT DEFAULT NULL` | :1547 |
| `items` | `equip_slot` | `TEXT` | :1279 |
| `items` | `heal` | `INTEGER DEFAULT 0` | :1406 |
| `items` | `heal_bonus_pct` | `INTEGER DEFAULT 0` | :1746 |
| `items` | `housing_slots` | `INTEGER` | :1915 |
| `items` | `housing_type` | `TEXT` | :1914 |
| `items` | `loot_only` | `INTEGER DEFAULT 0` | :1920 |
| `items` | `market_ok` | `INTEGER DEFAULT 0` | :1720 |
| `items` | `plant_name` | `TEXT` | :1730 |
| `items` | `regen` | `INTEGER DEFAULT 0` | :1468 |
| `items` | `regen_turns` | `INTEGER DEFAULT 0` | :1750 |
| `items` | `required_status` | `TEXT` | :1239 |
| `items` | `restock_enabled` | `INTEGER DEFAULT 0` | :1754 |
| `items` | `restock_target` | `INTEGER DEFAULT 0` | :1755 |
| `items` | `shop_limit` | `INTEGER DEFAULT 0` | :1758 |
| `items` | `weapon_effect` | `TEXT` | :1741 |
| `items` | `weapon_effect_chance` | `INTEGER DEFAULT 0` | :1742 |
| `items` | `weapon_effect_dmg` | `INTEGER DEFAULT 0` | :1743 |
| `locations` | `clearing_photo` | `TEXT DEFAULT NULL` | :1602 |
| `locations` | `fire_photo` | `TEXT DEFAULT NULL` | :1600 |
| `locations` | `glade_photo` | `TEXT DEFAULT NULL` | :1601 |
| `locations` | `logging_photo` | `TEXT DEFAULT NULL` | :1613 |
| `locations` | `mine_level2_photo` | `TEXT DEFAULT NULL` | :1606 |
| `locations` | `mine_level3_photo` | `TEXT DEFAULT NULL` | :1607 |
| `locations` | `mine_level_photo` | `TEXT DEFAULT NULL` | :1605 |
| `locations` | `photo_dawn` | `TEXT` | :1460 |
| `locations` | `photo_day` | `TEXT` | :1461 |
| `locations` | `photo_night` | `TEXT` | :1463 |
| `locations` | `photo_sunset` | `TEXT` | :1462 |
| `locations` | `preview_photo` | `TEXT` | :1459 |
| `locations` | `season_photos` | `TEXT DEFAULT NULL` | :1597 |
| `locations` | `storage_photo` | `TEXT DEFAULT NULL` | :1609 |
| `locations` | `visits` | `INTEGER DEFAULT 0` | :1465 |
| `logging_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1445 |
| `logging_enemies` | `armor` | `INTEGER DEFAULT 0` | :1441 |
| `logging_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1443 |
| `logging_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1444 |
| `logging_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1442 |
| `market_fish` | `base_price` | `INTEGER DEFAULT 0` | :1703 |
| `market_items` | `qty` | `INTEGER DEFAULT 1` | :1706 |
| `mine_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1436 |
| `mine_enemies` | `armor` | `INTEGER DEFAULT 0` | :1432 |
| `mine_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1437 |
| `mine_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1438 |
| `mine_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1434 |
| `mine_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1435 |
| `mine_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1433 |
| `nii_reports` | `photo2_file_id` | `TEXT DEFAULT NULL` | :1529 |
| `park_statues` | `season_images` | `TEXT` | :1477 |
| `player_dungeon_run` | `loot_nm` | `INTEGER DEFAULT 0` | :1392 |
| `player_dungeon_run` | `started_at` | `TIMESTAMP DEFAULT CURRENT_TIMESTAMP` | :1393 |
| `player_housing` | `expansions_installed` | `INTEGER DEFAULT 0` | :1653 |
| `player_housing` | `housing_label` | `TEXT` | :1916 |
| `player_housing` | `housing_slots` | `INTEGER` | :1917 |
| `player_housing` | `tax_last_check` | `TEXT DEFAULT NULL` | :1704 |
| `player_housing` | `tax_unpaid_months` | `INTEGER DEFAULT 0` | :1705 |
| `polls` | `archived_day` | `TEXT DEFAULT ''` | :1669 |
| `polls` | `closed_at` | `TIMESTAMP` | :1557 |
| `polls` | `closed_by` | `INTEGER` | :1556 |
| `polls` | `closes_at` | `TIMESTAMP` | :1658 |
| `polls` | `is_archived` | `INTEGER DEFAULT 0` | :1668 |
| `reports` | `credited_troops` | `INTEGER` | :1284 |
| `reports` | `paid` | `INTEGER DEFAULT 0` | :1291 |
| `reports` | `reject_reason` | `TEXT` | :1297 |
| `reports` | `reviewed_at` | `TEXT` | :1301 |
| `reports` | `reviewed_by_name` | `TEXT` | :1298 |
| `reports` | `total_troops` | `INTEGER DEFAULT 0` | :1282 |
| `statuses` | `sort_order` | `INTEGER DEFAULT 0` | :1241 |
| `users` | `about` | `TEXT DEFAULT ''` | :1267 |
| `users` | `active_buff_day` | `TEXT` | :1489 |
| `users` | `alcohol_strong_used_day` | `TEXT DEFAULT NULL` | :1551 |
| `users` | `alcohol_strong_used_today` | `INTEGER DEFAULT 0` | :1550 |
| `users` | `alcohol_weak_used_day` | `TEXT DEFAULT NULL` | :1549 |
| `users` | `alcohol_weak_used_today` | `INTEGER DEFAULT 0` | :1548 |
| `users` | `ap_recovery_day` | `TEXT DEFAULT NULL` | :1543 |
| `users` | `ap_restored_day` | `TEXT DEFAULT NULL` | :1396 |
| `users` | `ap_restored_today` | `INTEGER DEFAULT 0` | :1397 |
| `users` | `beer_used_day` | `TEXT DEFAULT NULL` | :1546 |
| `users` | `beer_used_today` | `INTEGER DEFAULT 0` | :1545 |
| `users` | `callsign` | `TEXT` | :1484 |
| `users` | `callsign_free_used` | `INTEGER DEFAULT 0` | :1702 |
| `users` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1811 |
| `users` | `dodge_buff_until` | `TEXT DEFAULT NULL` | :1810 |
| `users` | `duel_losses` | `INTEGER DEFAULT 0` | :1401 |
| `users` | `duel_rating` | `INTEGER DEFAULT 0` | :1399 |
| `users` | `duel_wins` | `INTEGER DEFAULT 0` | :1400 |
| `users` | `equipment` | `TEXT DEFAULT '{}'` | :1268 |
| `users` | `fish_sold_day` | `TEXT DEFAULT NULL` | :1578 |
| `users` | `fish_sold_today` | `INTEGER DEFAULT 0` | :1579 |
| `users` | `fishing_bait` | `TEXT DEFAULT ''` | :1482 |
| `users` | `forest_attempts_since_boar` | `INTEGER DEFAULT 0` | :1581 |
| `users` | `forest_attempts_since_wolf` | `INTEGER DEFAULT 0` | :1583 |
| `users` | `forest_sold_day` | `TEXT DEFAULT NULL` | :1593 |
| `users` | `forest_sold_today` | `INTEGER DEFAULT 0` | :1594 |
| `users` | `fountain_used_day` | `TEXT DEFAULT NULL` | :1566 |
| `users` | `fountain_used_today` | `INTEGER DEFAULT 0` | :1567 |
| `users` | `frost_day` | `TEXT` | :1487 |
| `users` | `frost_hits` | `INTEGER DEFAULT 0` | :1486 |
| `users` | `gender` | `TEXT` | :1485 |
| `users` | `lang` | `TEXT DEFAULT 'ru'` | :1245 |
| `users` | `lantern_amber_at` | `TEXT DEFAULT NULL` | :1572 |
| `users` | `lantern_medit_day` | `TEXT DEFAULT NULL` | :1571 |
| `users` | `last_active` | `REAL DEFAULT 0` | :1404 |
| `users` | `last_salary_date` | `TIMESTAMP` | :1271 |
| `users` | `legioner` | `INTEGER DEFAULT 0` | :1857 |
| `users` | `logging_attempts_since_owl` | `INTEGER DEFAULT 0` | :1590 |
| `users` | `logging_attempts_since_snake` | `INTEGER DEFAULT 0` | :1589 |
| `users` | `market_license_expires` | `TEXT DEFAULT NULL` | :1701 |
| `users` | `mine_attempts_since_bat` | `INTEGER DEFAULT 0` | :1586 |
| `users` | `notify_enabled` | `INTEGER DEFAULT 1` | :1265 |
| `users` | `profile_public` | `INTEGER DEFAULT 1` | :1266 |
| `users` | `promoted_rank` | `TEXT` | :1244 |
| `users` | `salary` | `INTEGER DEFAULT 0` | :1269 |
| `users` | `salary_debt` | `INTEGER DEFAULT 0` | :1272 |
| `users` | `salary_period_days` | `INTEGER DEFAULT 7` | :1270 |
| `users` | `seaweed_used_day` | `TEXT DEFAULT NULL` | :1540 |
| `users` | `seaweed_used_today` | `INTEGER DEFAULT 0` | :1539 |
| `users` | `shower_used_day` | `TEXT DEFAULT NULL` | :1569 |
| `users` | `shower_used_today` | `INTEGER DEFAULT 0` | :1576 |
| `users` | `snow_misses` | `INTEGER DEFAULT 0` | :1488 |
| `users` | `special_blocked_until` | `TEXT DEFAULT NULL` | :1554 |
| `users` | `special_fails_today` | `INTEGER DEFAULT 0` | :1553 |
| `users` | `wing` | `TEXT` | :1854 |
| `users` | `xp_balance` | `INTEGER DEFAULT 0` | :1249 |
| `water_fish` | `excluded` | `INTEGER DEFAULT 0` | :1480 |
| `water_fish` | `kind` | `TEXT DEFAULT 'fish'` | :1724 |
| `water_fish` | `super_rare` | `INTEGER DEFAULT 0` | :1727 |
| `wings` | `abbr` | `TEXT DEFAULT ''` | :1533 |
| `wings` | `callsign` | `TEXT DEFAULT ''` | :1535 |
| `wings` | `emoji` | `TEXT DEFAULT ''` | :1536 |
| `wings` | `name` | `TEXT DEFAULT ''` | :1534 |
| `wings` | `num` | `TEXT DEFAULT ''` | :1532 |
| `wings` | `sort_order` | `INTEGER DEFAULT 0` | :1537 |

## 2. Идемпотентные засевы и миграции данных

| Функция | Вызывается из main.py | Назначение (первая строка docstring) | db.py |
|---|---|---|---|
| `backfill_rank_statuses` | — | Разово выдать статусы по текущим званиям всех пилотов (войска и админ-звания). | :7140 |
| `ensure_achievements` | ✅ | Идемпотентно засевает награды-уровни достижений и синхронизирует их. | :16127 |
| `ensure_base_status` | — | Базовый статус «Турист» для каждого нового игрока. | :7523 |
| `ensure_base_statuses` | — | Создаёт базовые статусы иерархии, если их нет. | :7478 |
| `ensure_berry_candy_recipe` | — | Рецепт «Леденец из ягод»: черника + малина + сахар. Создаётся скрытым: | :12063 |
| `ensure_bookshelf_item` | ✅ | Книжный шкаф — расширение жилья (покупается в магазине, идемпотентно). | :18279 |
| `ensure_clan_building` | — | — | :18833 |
| `ensure_clan_cape_item` | — | Клановая накидка: экипировка слота «Клановая накидка». Продаётся в клановой | :12045 |
| `ensure_cooked_base_dishes` | ✅ | Создаёт предметы шести базовых блюд и синхронизирует лечение и цены с COOKED_BASE_DISHES. | :11653 |
| `ensure_cutting_book` | ✅ | Книга разделки для клановой библиотеки + эксклюзивный рецепт «Рыбный стейк с грибным соусом». | :18416 |
| `ensure_cutting_items` | ✅ | Продукты разделки (требуха, ломтики, филе) — ресурсы вне магазина (идемпотентно). | :18176 |
| `ensure_cutting_recipes` | ✅ | Создаёт рецепты разделки как товары магазина (идемпотентно). | :18163 |
| `ensure_duel_items` | ✅ | Товары Дома Дуэлей: дуэльные перчатки (отдельный слот) и клубная карта. | :13548 |
| `ensure_dungeon_enemy_drops` | ✅ | Синхронизирует врагов существующего данжа с DEFAULT_DUNGEON (дропы, HP, награды, | :15563 |
| `ensure_dungeon_reservoir_items` | ✅ | Идемпотентно добавляет предметы водохранилища подземелья (v0.12.0). | :15486 |
| `ensure_dungeon_shop_items` | ✅ | Идемпотентно добавляет предметы данжа (зелье в магазин, трофеи) — для существующих БД. | :15089 |
| `ensure_fire_mushroom_pool` | — | Огненный гриб — на прогалину с весом 15; по 1 снимаем с пяти самых редких грибов. Один раз. | :11901 |
| `ensure_fire_tree_items` | — | Предметы пожертвования и талисмана: скрыты, без цены продажи, не на рынке. | :11833 |
| `ensure_firelab_enemies` | ✅ | Идемпотентно засевает врагов Огненного Лабиринта (4 обычных + босс). | :12168 |
| `ensure_firelab_items` | ✅ | Идемпотентно создаёт предметы Фазы 3 «Дней Пламенного Круговорота». | :12216 |
| `ensure_fishing_enemies` | ✅ | Идемпотентно засевает врагов рыбалки (мутировавший моллюск) из MOLLUSK_SEED. | :12490 |
| `ensure_forest_berry_items` | — | Ягоды (горсть) и шкура медведя: предметы-ресурсы вне магазина. Идемпотентно. | :12025 |
| `ensure_forest_berry_pool` | — | Таблица ягод поиска по зонам (как у грибов): шансы правит админ. Засев — один раз. | :11871 |
| `ensure_forest_enemies` | ✅ | Идемпотентно засевает врагов леса (кабан и Белый Волк Севера). | :12136 |
| `ensure_forest_items` | ✅ | Идемпотентно создаёт предметы леса (грибы, добыча кабана, жареные блюда, яд). | :10692 |
| `ensure_forest_mushrooms` | ✅ | Идемпотентно засевает пул грибов леса из FOREST_DEFAULTS. | :10867 |
| `ensure_forest_zones` | ✅ | Разовый перенос старого пула леса в зону поляны и засев пула опушки. | :11173 |
| `ensure_fried_firewood_v1` | ✅ | Однократно: жареные блюда требуют пак дров, лечат на 15% сильнее и продаются на +10 НМ. | :11499 |
| `ensure_frost_location_blocks` | — | Добавляет «ледяную глыбу» в блокирующие состояния нужных мест (разово, идемпотентно). | :8534 |
| `ensure_glade_basic_only` | ✅ | Однократно: опушка — только базовые грибы и ягоды, без ядовитого. | :11463 |
| `ensure_item_rarity_unified` | ✅ | Идемпотентно применяет единую градацию редкости (v0.43.10). | :2371 |
| `ensure_kitchen_recipes_v2` | ✅ | Однократно: пак дров в рецептах кухни (пироги, настойки, энергетик, леденец). | :11539 |
| `ensure_kvp_award` | ✅ | — | :13807 |
| `ensure_kvp_items` | ✅ | Обеспечивает эксклюзивный предмет К.В.П. — «Сержантскую трость». | :13521 |
| `ensure_kvp_user` | — | Гарантирует наличие строки прогресса К.В.П. для игрока. | :14086 |
| `ensure_life_items` | ✅ | Идемпотентно добавляет предметы жилья, мебели, семян, ресурсов и продовольствия. | :15306 |
| `ensure_logging_enemies` | ✅ | Идемпотентно засевает врагов Лесозаготовки (Змея и Неясыть). | :10856 |
| `ensure_logging_items` | ✅ | Идемпотентно создаёт предметы Лесозаготовки (топор, бревна, дропы). | :10813 |
| `ensure_market_license_item` | ✅ | Идемпотентно добавляет «Торговую лицензию» в магазин. | :13071 |
| `ensure_mine_enemies` | ✅ | Идемпотентно засевает врагов копи (Летучая мышь) из MINE_BAT_SEED. | :10802 |
| `ensure_mine_items` | ✅ | Идемпотентно создаёт предметы Железной копи (кирка, руда, самоцветы). | :10770 |
| `ensure_mollusk_items` | ✅ | Идемпотентно создаёт предметы моллюска (из его добычи и готового блюда). | :12496 |
| `ensure_mushroom_book` | ✅ | Книга «Основы грибной кухни Том 1»: три блюда из грибных расходников и эксклюзивное соте. | :18482 |
| `ensure_passport_item` | ✅ | Создаёт предмет «Паспорт Нордхайма» (категория «Документы»), если его нет. | :13880 |
| `ensure_player_housing` | — | Возвращает жильё игрока, создавая муниципальную квартиру для пилота при первом обращении. | :15708 |
| `ensure_processing_book` | ✅ | Создаёт книгу переработки, эксклюзивный рецепт настоя и предмет настоя (идемпотентно). | :18237 |
| `ensure_processing_recipes` | ✅ | Создаёт четыре рецепта переработки как товары магазина (идемпотентно). | :18209 |
| `ensure_rank_statuses_for_troops` | — | Выдать статус по текущему званию игрока (по войскам или админ-назначению). | :7128 |
| `ensure_recipe_shop_item` | — | Синхронизирует товар-рецепт «Рецепт: <name>» с рецептом (менеджер). | :16649 |
| `ensure_recipe_shop_items` | ✅ | Создаёт в магазине предметы-рецепты категории 'recipes'. | :18050 |
| `ensure_recipes` | ✅ | Идемпотентно засевает рецепты и синхронизирует уже существующие. | :16499 |
| `ensure_snake_meat_v1` | ✅ | Однократно: змея лесозаготовки даёт мясо как кабан (50%) — дописываем дроп в уже засеянную базу. | :18189 |
| `ensure_tourist_booklet` | ✅ | Создаёт предмет «Буклет туриста» и награду «Опытный турист», если их нет. | :13843 |
| `ensure_user_recipes_backfill` | ✅ | Разово открывает все рецепты существующим игрокам. | :18659 |
| `ensure_water_fish` | ✅ | Идемпотентно засевает water_fish из дефолтов. Правившие админом строки | :10196 |
| `ensure_winter_forest` | ✅ | Создаёт зимние грибы, ягоды и ингредиенты переработки и кладёт их в зимние пулы. | :11422 |
| `migrate_legacy_junk` | ✅ | Переносит старые копии мусора (сапог, водоросли) из инвентаря в улов. | :10038 |
| `seed_default_items` | ✅ | Заполняет магазин базовым набором товаров, если он пуст и не было своих товаров. | :13244 |
| `seed_dungeon` | ✅ | — | :13399 |
| `seed_kvp` | ✅ | Создаёт тренировочный данж К.В.П. с врагами (Ефрейтор, Старший сержант), если его нет. | :13470 |
| `seed_locations` | — | Засеивает базовые локации города (Ратуша, Библиотека) как пример управляемого доступа. | :2159 |

## 3. Отдельные скрипты миграций

- `migrate_113.py` — Проверка миграций 0.19.0 на чистой БД: колонки polls, таблица rep_speeches.
- `migrate_113_old.py` — Миграция 0.19.0 поверх БД со старой схемой polls (без closes_at/is_archived).

