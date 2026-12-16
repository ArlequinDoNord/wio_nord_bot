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
| `awards` | `achievement_key` | `TEXT DEFAULT NULL` | :1542 |
| `awards` | `achievement_level` | `INTEGER DEFAULT 0` | :1543 |
| `awards` | `bonus_attack` | `INTEGER DEFAULT 0` | :1521 |
| `awards` | `bonus_crit` | `INTEGER DEFAULT 0` | :1528 |
| `awards` | `bonus_defense` | `INTEGER DEFAULT 0` | :1522 |
| `awards` | `bonus_dodge` | `INTEGER DEFAULT 0` | :1523 |
| `awards` | `bonus_fishing` | `INTEGER DEFAULT 0` | :1524 |
| `awards` | `bonus_hp` | `INTEGER DEFAULT 0` | :1525 |
| `awards` | `bonus_json` | `TEXT DEFAULT '{}'` | :1544 |
| `awards` | `bonus_report_tax` | `INTEGER DEFAULT 0` | :1532 |
| `awards` | `bonus_shop_discount` | `INTEGER DEFAULT 0` | :1531 |
| `awards` | `image` | `TEXT` | :1520 |
| `awards` | `monthly_nm` | `INTEGER DEFAULT 0` | :1536 |
| `awards` | `reward_nm` | `INTEGER DEFAULT 0` | :1535 |
| `buildings` | `required_status` | `TEXT` | :1257 |
| `clan_buildings` | `building_photo_file_id` | `TEXT` | :1988 |
| `clan_members` | `role` | `TEXT NOT NULL DEFAULT 'member'` | :1259 |
| `clans` | `tree_amber_at` | `TEXT DEFAULT NULL` | :1591 |
| `dungeon_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1436 |
| `dungeon_enemies` | `admin_tuned` | `INTEGER DEFAULT 0` | :1474 |
| `dungeon_enemies` | `armor` | `INTEGER DEFAULT 0` | :1432 |
| `dungeon_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1727 |
| `dungeon_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1728 |
| `dungeon_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1434 |
| `dungeon_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1435 |
| `dungeon_enemies` | `damage_max` | `INTEGER DEFAULT 0` | :1431 |
| `dungeon_enemies` | `damage_min` | `INTEGER DEFAULT 0` | :1430 |
| `dungeon_enemies` | `description` | `TEXT` | :1428 |
| `dungeon_enemies` | `dodge` | `INTEGER DEFAULT 0` | :1429 |
| `dungeon_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1433 |
| `dungeon_enemies` | `drops` | `TEXT DEFAULT '[]'` | :1424 |
| `dungeon_enemies` | `effect_resist` | `TEXT DEFAULT NULL` | :1471 |
| `dungeon_enemies` | `frostbite_chance` | `INTEGER DEFAULT 0` | :1729 |
| `dungeon_enemies` | `image` | `TEXT` | :1425 |
| `dungeon_enemies` | `poison_chance` | `INTEGER DEFAULT 0` | :1426 |
| `dungeon_enemies` | `poison_dmg` | `INTEGER DEFAULT 0` | :1427 |
| `dungeons` | `is_training` | `INTEGER DEFAULT 0` | :1717 |
| `dungeons` | `photo_dawn` | `TEXT` | :1487 |
| `dungeons` | `photo_day` | `TEXT` | :1488 |
| `dungeons` | `photo_night` | `TEXT` | :1490 |
| `dungeons` | `photo_rope` | `TEXT` | :1493 |
| `dungeons` | `photo_sunset` | `TEXT` | :1489 |
| `dungeons` | `photo_water` | `TEXT` | :1492 |
| `dungeons` | `rooms_map` | `TEXT` | :1734 |
| `fire_lab_sessions` | `boss_encounters` | `INTEGER DEFAULT 0` | :1995 |
| `fire_lab_sessions` | `effects_json` | `TEXT DEFAULT NULL` | :1994 |
| `fire_lab_sessions` | `enemy_json` | `TEXT DEFAULT NULL` | :1993 |
| `fire_lab_sessions` | `fish_used` | `INTEGER DEFAULT 0` | :1996 |
| `fire_lab_sessions` | `last_active_at` | `TIMESTAMP` | :2002 |
| `fire_lab_sessions` | `tree_open` | `INTEGER DEFAULT 0` | :2000 |
| `fire_lab_sessions` | `well_open` | `INTEGER DEFAULT 0` | :1998 |
| `firelab_enemies` | `armor` | `INTEGER DEFAULT 0` | :1992 |
| `firelab_enemies` | `on_hit_effects` | `TEXT DEFAULT NULL` | :1991 |
| `fish_catches` | `expires_at` | `TIMESTAMP` | :1581 |
| `fish_catches` | `kind` | `TEXT DEFAULT 'fish'` | :1740 |
| `fishing_enemies` | `armor` | `INTEGER DEFAULT 0` | :1447 |
| `fishing_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1445 |
| `fishing_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1446 |
| `forest_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1441 |
| `forest_enemies` | `armor` | `INTEGER DEFAULT 0` | :1437 |
| `forest_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1443 |
| `forest_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1444 |
| `forest_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1439 |
| `forest_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1440 |
| `forest_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1438 |
| `forest_mushrooms` | `zone` | `TEXT DEFAULT 'clearing'` | :1635 |
| `housing_slots` | `embedded` | `INTEGER DEFAULT 0` | :1668 |
| `inventory` | `expires_at` | `TIMESTAMP` | :1576 |
| `inventory` | `plant_data` | `TEXT` | :1578 |
| `inventory` | `shop_qty` | `INTEGER DEFAULT 0` | :1776 |
| `items` | `armor` | `INTEGER DEFAULT 0` | :1290 |
| `items` | `crit_chance` | `INTEGER DEFAULT 0` | :1293 |
| `items` | `crit_mult` | `REAL DEFAULT 0` | :1294 |
| `items` | `cure_frostbite` | `INTEGER DEFAULT 0` | :1731 |
| `items` | `cure_poison` | `INTEGER DEFAULT 0` | :1475 |
| `items` | `damage` | `INTEGER DEFAULT 0` | :1422 |
| `items` | `dodge_bonus` | `INTEGER DEFAULT 0` | :1764 |
| `items` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1768 |
| `items` | `drink_effect` | `TEXT DEFAULT NULL` | :1564 |
| `items` | `equip_slot` | `TEXT` | :1296 |
| `items` | `heal` | `INTEGER DEFAULT 0` | :1423 |
| `items` | `heal_bonus_pct` | `INTEGER DEFAULT 0` | :1763 |
| `items` | `housing_slots` | `INTEGER` | :1932 |
| `items` | `housing_type` | `TEXT` | :1931 |
| `items` | `loot_only` | `INTEGER DEFAULT 0` | :1937 |
| `items` | `market_ok` | `INTEGER DEFAULT 0` | :1737 |
| `items` | `plant_name` | `TEXT` | :1747 |
| `items` | `regen` | `INTEGER DEFAULT 0` | :1485 |
| `items` | `regen_turns` | `INTEGER DEFAULT 0` | :1767 |
| `items` | `required_status` | `TEXT` | :1256 |
| `items` | `restock_enabled` | `INTEGER DEFAULT 0` | :1771 |
| `items` | `restock_target` | `INTEGER DEFAULT 0` | :1772 |
| `items` | `shop_limit` | `INTEGER DEFAULT 0` | :1775 |
| `items` | `weapon_effect` | `TEXT` | :1758 |
| `items` | `weapon_effect_chance` | `INTEGER DEFAULT 0` | :1759 |
| `items` | `weapon_effect_dmg` | `INTEGER DEFAULT 0` | :1760 |
| `locations` | `clearing_photo` | `TEXT DEFAULT NULL` | :1619 |
| `locations` | `fire_photo` | `TEXT DEFAULT NULL` | :1617 |
| `locations` | `glade_photo` | `TEXT DEFAULT NULL` | :1618 |
| `locations` | `logging_photo` | `TEXT DEFAULT NULL` | :1630 |
| `locations` | `mine_level2_photo` | `TEXT DEFAULT NULL` | :1623 |
| `locations` | `mine_level3_photo` | `TEXT DEFAULT NULL` | :1624 |
| `locations` | `mine_level_photo` | `TEXT DEFAULT NULL` | :1622 |
| `locations` | `photo_dawn` | `TEXT` | :1477 |
| `locations` | `photo_day` | `TEXT` | :1478 |
| `locations` | `photo_night` | `TEXT` | :1480 |
| `locations` | `photo_sunset` | `TEXT` | :1479 |
| `locations` | `preview_photo` | `TEXT` | :1476 |
| `locations` | `season_photos` | `TEXT DEFAULT NULL` | :1614 |
| `locations` | `storage_photo` | `TEXT DEFAULT NULL` | :1626 |
| `locations` | `visits` | `INTEGER DEFAULT 0` | :1482 |
| `logging_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1462 |
| `logging_enemies` | `armor` | `INTEGER DEFAULT 0` | :1458 |
| `logging_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1460 |
| `logging_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1461 |
| `logging_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1459 |
| `market_fish` | `base_price` | `INTEGER DEFAULT 0` | :1720 |
| `market_items` | `qty` | `INTEGER DEFAULT 1` | :1723 |
| `mine_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1453 |
| `mine_enemies` | `armor` | `INTEGER DEFAULT 0` | :1449 |
| `mine_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1454 |
| `mine_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1455 |
| `mine_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1451 |
| `mine_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1452 |
| `mine_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1450 |
| `nii_reports` | `photo2_file_id` | `TEXT DEFAULT NULL` | :1546 |
| `park_statues` | `season_images` | `TEXT` | :1494 |
| `player_dungeon_run` | `loot_nm` | `INTEGER DEFAULT 0` | :1409 |
| `player_dungeon_run` | `started_at` | `TIMESTAMP DEFAULT CURRENT_TIMESTAMP` | :1410 |
| `player_housing` | `expansions_installed` | `INTEGER DEFAULT 0` | :1670 |
| `player_housing` | `housing_label` | `TEXT` | :1933 |
| `player_housing` | `housing_slots` | `INTEGER` | :1934 |
| `player_housing` | `tax_last_check` | `TEXT DEFAULT NULL` | :1721 |
| `player_housing` | `tax_unpaid_months` | `INTEGER DEFAULT 0` | :1722 |
| `polls` | `archived_day` | `TEXT DEFAULT ''` | :1686 |
| `polls` | `closed_at` | `TIMESTAMP` | :1574 |
| `polls` | `closed_by` | `INTEGER` | :1573 |
| `polls` | `closes_at` | `TIMESTAMP` | :1675 |
| `polls` | `is_archived` | `INTEGER DEFAULT 0` | :1685 |
| `reports` | `credited_troops` | `INTEGER` | :1301 |
| `reports` | `paid` | `INTEGER DEFAULT 0` | :1308 |
| `reports` | `reject_reason` | `TEXT` | :1314 |
| `reports` | `reviewed_at` | `TEXT` | :1318 |
| `reports` | `reviewed_by_name` | `TEXT` | :1315 |
| `reports` | `total_troops` | `INTEGER DEFAULT 0` | :1299 |
| `statuses` | `sort_order` | `INTEGER DEFAULT 0` | :1258 |
| `users` | `about` | `TEXT DEFAULT ''` | :1284 |
| `users` | `active_buff_day` | `TEXT` | :1506 |
| `users` | `alcohol_strong_used_day` | `TEXT DEFAULT NULL` | :1568 |
| `users` | `alcohol_strong_used_today` | `INTEGER DEFAULT 0` | :1567 |
| `users` | `alcohol_weak_used_day` | `TEXT DEFAULT NULL` | :1566 |
| `users` | `alcohol_weak_used_today` | `INTEGER DEFAULT 0` | :1565 |
| `users` | `ap_recovery_day` | `TEXT DEFAULT NULL` | :1560 |
| `users` | `ap_restored_day` | `TEXT DEFAULT NULL` | :1413 |
| `users` | `ap_restored_today` | `INTEGER DEFAULT 0` | :1414 |
| `users` | `beer_used_day` | `TEXT DEFAULT NULL` | :1563 |
| `users` | `beer_used_today` | `INTEGER DEFAULT 0` | :1562 |
| `users` | `callsign` | `TEXT` | :1501 |
| `users` | `callsign_free_used` | `INTEGER DEFAULT 0` | :1719 |
| `users` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1828 |
| `users` | `dodge_buff_until` | `TEXT DEFAULT NULL` | :1827 |
| `users` | `duel_losses` | `INTEGER DEFAULT 0` | :1418 |
| `users` | `duel_rating` | `INTEGER DEFAULT 0` | :1416 |
| `users` | `duel_wins` | `INTEGER DEFAULT 0` | :1417 |
| `users` | `equipment` | `TEXT DEFAULT '{}'` | :1285 |
| `users` | `fish_sold_day` | `TEXT DEFAULT NULL` | :1595 |
| `users` | `fish_sold_today` | `INTEGER DEFAULT 0` | :1596 |
| `users` | `fishing_bait` | `TEXT DEFAULT ''` | :1499 |
| `users` | `forest_attempts_since_boar` | `INTEGER DEFAULT 0` | :1598 |
| `users` | `forest_attempts_since_wolf` | `INTEGER DEFAULT 0` | :1600 |
| `users` | `forest_sold_day` | `TEXT DEFAULT NULL` | :1610 |
| `users` | `forest_sold_today` | `INTEGER DEFAULT 0` | :1611 |
| `users` | `fountain_used_day` | `TEXT DEFAULT NULL` | :1583 |
| `users` | `fountain_used_today` | `INTEGER DEFAULT 0` | :1584 |
| `users` | `frost_day` | `TEXT` | :1504 |
| `users` | `frost_hits` | `INTEGER DEFAULT 0` | :1503 |
| `users` | `gender` | `TEXT` | :1502 |
| `users` | `lang` | `TEXT DEFAULT 'ru'` | :1262 |
| `users` | `lantern_amber_at` | `TEXT DEFAULT NULL` | :1589 |
| `users` | `lantern_medit_day` | `TEXT DEFAULT NULL` | :1588 |
| `users` | `last_active` | `REAL DEFAULT 0` | :1421 |
| `users` | `last_salary_date` | `TIMESTAMP` | :1288 |
| `users` | `legioner` | `INTEGER DEFAULT 0` | :1874 |
| `users` | `logging_attempts_since_owl` | `INTEGER DEFAULT 0` | :1607 |
| `users` | `logging_attempts_since_snake` | `INTEGER DEFAULT 0` | :1606 |
| `users` | `market_license_expires` | `TEXT DEFAULT NULL` | :1718 |
| `users` | `mine_attempts_since_bat` | `INTEGER DEFAULT 0` | :1603 |
| `users` | `notify_enabled` | `INTEGER DEFAULT 1` | :1282 |
| `users` | `profile_public` | `INTEGER DEFAULT 1` | :1283 |
| `users` | `promoted_rank` | `TEXT` | :1261 |
| `users` | `salary` | `INTEGER DEFAULT 0` | :1286 |
| `users` | `salary_debt` | `INTEGER DEFAULT 0` | :1289 |
| `users` | `salary_period_days` | `INTEGER DEFAULT 7` | :1287 |
| `users` | `seaweed_used_day` | `TEXT DEFAULT NULL` | :1557 |
| `users` | `seaweed_used_today` | `INTEGER DEFAULT 0` | :1556 |
| `users` | `shower_used_day` | `TEXT DEFAULT NULL` | :1586 |
| `users` | `shower_used_today` | `INTEGER DEFAULT 0` | :1593 |
| `users` | `snow_misses` | `INTEGER DEFAULT 0` | :1505 |
| `users` | `special_blocked_until` | `TEXT DEFAULT NULL` | :1571 |
| `users` | `special_fails_today` | `INTEGER DEFAULT 0` | :1570 |
| `users` | `wing` | `TEXT` | :1871 |
| `users` | `xp_balance` | `INTEGER DEFAULT 0` | :1266 |
| `water_fish` | `excluded` | `INTEGER DEFAULT 0` | :1497 |
| `water_fish` | `kind` | `TEXT DEFAULT 'fish'` | :1741 |
| `water_fish` | `super_rare` | `INTEGER DEFAULT 0` | :1744 |
| `wings` | `abbr` | `TEXT DEFAULT ''` | :1550 |
| `wings` | `callsign` | `TEXT DEFAULT ''` | :1552 |
| `wings` | `emoji` | `TEXT DEFAULT ''` | :1553 |
| `wings` | `name` | `TEXT DEFAULT ''` | :1551 |
| `wings` | `num` | `TEXT DEFAULT ''` | :1549 |
| `wings` | `sort_order` | `INTEGER DEFAULT 0` | :1554 |

## 2. Идемпотентные засевы и миграции данных

| Функция | Вызывается из main.py | Назначение (первая строка docstring) | db.py |
|---|---|---|---|
| `backfill_rank_statuses` | — | Разово выдать статусы по текущим званиям всех пилотов (войска и админ-звания). | :7345 |
| `ensure_achievements` | ✅ | Идемпотентно засевает награды-уровни достижений и синхронизирует их. | :16289 |
| `ensure_base_status` | — | Базовый статус «Турист» для каждого нового игрока. | :7728 |
| `ensure_base_statuses` | — | Создаёт базовые статусы иерархии, если их нет. | :7683 |
| `ensure_berry_candy_recipe` | — | Рецепт «Леденец из ягод»: черника + малина + сахар. Создаётся скрытым: | :12261 |
| `ensure_bookshelf_item` | ✅ | Книжный шкаф — расширение жилья (покупается в магазине, идемпотентно). | :18527 |
| `ensure_clan_building` | — | — | :19169 |
| `ensure_clan_cape_item` | — | Клановая накидка: экипировка слота «Клановая накидка». Продаётся в клановой | :12243 |
| `ensure_cooked_base_dishes` | ✅ | Создаёт предметы шести базовых блюд и синхронизирует лечение и цены с COOKED_BASE_DISHES. | :11851 |
| `ensure_cutting_book` | ✅ | Книга разделки для клановой библиотеки + эксклюзивный рецепт «Рыбный стейк с грибным соусом». | :18664 |
| `ensure_cutting_items` | ✅ | Продукты разделки (требуха, ломтики, филе) — ресурсы вне магазина (идемпотентно). | :18423 |
| `ensure_cutting_recipes` | ✅ | Создаёт рецепты разделки как товары магазина (идемпотентно). | :18409 |
| `ensure_duel_items` | ✅ | Товары Дома Дуэлей: дуэльные перчатки (отдельный слот) и клубная карта. | :13746 |
| `ensure_dungeon_enemy_drops` | ✅ | Синхронизирует врагов существующего данжа с DEFAULT_DUNGEON (дропы, HP, награды, | :15725 |
| `ensure_dungeon_reservoir_items` | ✅ | Идемпотентно добавляет предметы водохранилища подземелья (v0.12.0). | :15669 |
| `ensure_dungeon_shop_items` | ✅ | Идемпотентно добавляет предметы данжа (зелье в магазин, трофеи) — для существующих БД. | :15287 |
| `ensure_fire_mushroom_pool` | — | Огненный гриб — на прогалину с весом 15; по 1 снимаем с пяти самых редких грибов. Один раз. | :12099 |
| `ensure_fire_tree_items` | — | Предметы пожертвования и талисмана: скрыты, без цены продажи, не на рынке. | :12031 |
| `ensure_firelab_enemies` | ✅ | Идемпотентно засевает врагов Огненного Лабиринта (4 обычных + босс). | :12366 |
| `ensure_firelab_items` | ✅ | Идемпотентно создаёт предметы Фазы 3 «Дней Пламенного Круговорота». | :12414 |
| `ensure_fishing_enemies` | ✅ | Идемпотентно засевает врагов рыбалки (мутировавший моллюск) из MOLLUSK_SEED. | :12688 |
| `ensure_forest_berry_items` | — | Ягоды (горсть) и шкура медведя: предметы-ресурсы вне магазина. Идемпотентно. | :12223 |
| `ensure_forest_berry_pool` | — | Таблица ягод поиска по зонам (как у грибов): шансы правит админ. Засев — один раз. | :12069 |
| `ensure_forest_enemies` | ✅ | Идемпотентно засевает врагов леса (кабан и Белый Волк Севера). | :12334 |
| `ensure_forest_items` | ✅ | Идемпотентно создаёт предметы леса (грибы, добыча кабана, жареные блюда, яд). | :10884 |
| `ensure_forest_mushrooms` | ✅ | Идемпотентно засевает пул грибов леса из FOREST_DEFAULTS. | :11050 |
| `ensure_forest_zones` | ✅ | Разовый перенос старого пула леса в зону поляны и засев пула опушки. | :11356 |
| `ensure_fried_firewood_v1` | ✅ | Однократно: жареные блюда требуют пак дров, лечат на 15% сильнее и продаются на +10 НМ. | :11682 |
| `ensure_frost_location_blocks` | — | Добавляет «ледяную глыбу» в блокирующие состояния нужных мест (разово, идемпотентно). | :8739 |
| `ensure_glade_basic_only` | ✅ | Однократно: опушка — только базовые грибы и ягоды, без ядовитого. | :11646 |
| `ensure_item_rarity_unified` | ✅ | Идемпотентно применяет единую градацию редкости (v0.43.10). | :2450 |
| `ensure_kitchen_recipes_v2` | ✅ | Однократно: пак дров в рецептах кухни (пироги, настойки, энергетик, леденец). | :11722 |
| `ensure_kvp_award` | ✅ | — | :14005 |
| `ensure_kvp_items` | ✅ | Обеспечивает эксклюзивный предмет К.В.П. — «Сержантскую трость». | :13719 |
| `ensure_kvp_user` | — | Гарантирует наличие строки прогресса К.В.П. для игрока. | :14284 |
| `ensure_life_items` | ✅ | Идемпотентно добавляет предметы жилья, мебели, семян, ресурсов и продовольствия. | :15504 |
| `ensure_logging_enemies` | ✅ | Идемпотентно засевает врагов Лесозаготовки (Змея и Неясыть). | :11039 |
| `ensure_logging_items` | ✅ | Идемпотентно создаёт предметы Лесозаготовки (топор, бревна, дропы). | :10996 |
| `ensure_market_license_item` | ✅ | Идемпотентно добавляет «Торговую лицензию» в магазин. | :13269 |
| `ensure_mine_enemies` | ✅ | Идемпотентно засевает врагов копи (Летучая мышь) из MINE_BAT_SEED. | :10985 |
| `ensure_mine_items` | ✅ | Идемпотентно создаёт предметы Железной копи (кирка, руда, самоцветы). | :10953 |
| `ensure_mollusk_items` | ✅ | Идемпотентно создаёт предметы моллюска (из его добычи и готового блюда). | :12694 |
| `ensure_mushroom_book` | ✅ | Книга «Основы грибной кухни Том 1»: три блюда из грибных расходников и эксклюзивное соте. | :18734 |
| `ensure_passport_item` | ✅ | Создаёт предмет «Паспорт Нордхайма» (категория «Документы»), если его нет. | :14078 |
| `ensure_player_housing` | — | Возвращает жильё игрока, создавая муниципальную квартиру для пилота при первом обращении. | :15870 |
| `ensure_processing_book` | ✅ | Создаёт книгу переработки, эксклюзивный рецепт настоя и предмет настоя (идемпотентно). | :18485 |
| `ensure_processing_recipes` | ✅ | Создаёт четыре рецепта переработки как товары магазина (идемпотентно). | :18456 |
| `ensure_rank_statuses_for_troops` | — | Выдать статус по текущему званию игрока (по войскам или админ-назначению). | :7333 |
| `ensure_recipe_shop_item` | — | Синхронизирует товар-рецепт «Рецепт: <name>» с рецептом (менеджер). | :16766 |
| `ensure_recipe_shop_items` | ✅ | Создаёт в магазине предметы-рецепты категории 'recipes'. | :18247 |
| `ensure_recipes` | ✅ | Идемпотентно засевает рецепты и синхронизирует уже существующие. | :16616 |
| `ensure_snake_meat_v1` | ✅ | Однократно: змея лесозаготовки даёт мясо как кабан (50%) — дописываем дроп в уже засеянную базу. | :18436 |
| `ensure_themed_books` | ✅ | Книги «Основы рыбной/мясной кухни Севера»: три базовых блюда и эксклюзивное блюдо с регенерацией. | :18805 |
| `ensure_tourist_booklet` | ✅ | Создаёт предмет «Буклет туриста» и награду «Опытный турист», если их нет. | :14041 |
| `ensure_user_recipes_backfill` | ✅ | Разово открывает все рецепты существующим игрокам. | :18995 |
| `ensure_water_fish` | ✅ | Идемпотентно засевает water_fish из дефолтов. Правившие админом строки | :10420 |
| `ensure_winter_forest` | ✅ | Создаёт зимние грибы, ягоды и ингредиенты переработки и кладёт их в зимние пулы. | :11605 |
| `migrate_legacy_junk` | ✅ | Переносит старые копии мусора (сапог, водоросли) из инвентаря в улов. | :10262 |
| `seed_default_items` | ✅ | Заполняет магазин базовым набором товаров, если он пуст и не было своих товаров. | :13442 |
| `seed_dungeon` | ✅ | — | :13597 |
| `seed_kvp` | ✅ | Создаёт тренировочный данж К.В.П. с врагами (Ефрейтор, Старший сержант), если его нет. | :13668 |
| `seed_locations` | — | Засеивает базовые локации города (Ратуша, Библиотека) как пример управляемого доступа. | :2219 |

## 3. Отдельные скрипты миграций

- `migrate_113.py` — Проверка миграций 0.19.0 на чистой БД: колонки polls, таблица rep_speeches.
- `migrate_113_old.py` — Миграция 0.19.0 поверх БД со старой схемой polls (без closes_at/is_archived).

