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
| `awards` | `achievement_key` | `TEXT DEFAULT NULL` | :1543 |
| `awards` | `achievement_level` | `INTEGER DEFAULT 0` | :1544 |
| `awards` | `bonus_attack` | `INTEGER DEFAULT 0` | :1522 |
| `awards` | `bonus_crit` | `INTEGER DEFAULT 0` | :1529 |
| `awards` | `bonus_defense` | `INTEGER DEFAULT 0` | :1523 |
| `awards` | `bonus_dodge` | `INTEGER DEFAULT 0` | :1524 |
| `awards` | `bonus_fishing` | `INTEGER DEFAULT 0` | :1525 |
| `awards` | `bonus_hp` | `INTEGER DEFAULT 0` | :1526 |
| `awards` | `bonus_json` | `TEXT DEFAULT '{}'` | :1545 |
| `awards` | `bonus_report_tax` | `INTEGER DEFAULT 0` | :1533 |
| `awards` | `bonus_shop_discount` | `INTEGER DEFAULT 0` | :1532 |
| `awards` | `image` | `TEXT` | :1521 |
| `awards` | `monthly_nm` | `INTEGER DEFAULT 0` | :1537 |
| `awards` | `reward_nm` | `INTEGER DEFAULT 0` | :1536 |
| `buildings` | `required_status` | `TEXT` | :1258 |
| `clan_buildings` | `building_photo_file_id` | `TEXT` | :1987 |
| `clan_members` | `role` | `TEXT NOT NULL DEFAULT 'member'` | :1260 |
| `clans` | `tree_amber_at` | `TEXT DEFAULT NULL` | :1592 |
| `dungeon_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1437 |
| `dungeon_enemies` | `admin_tuned` | `INTEGER DEFAULT 0` | :1475 |
| `dungeon_enemies` | `armor` | `INTEGER DEFAULT 0` | :1433 |
| `dungeon_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1728 |
| `dungeon_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1729 |
| `dungeon_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1435 |
| `dungeon_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1436 |
| `dungeon_enemies` | `damage_max` | `INTEGER DEFAULT 0` | :1432 |
| `dungeon_enemies` | `damage_min` | `INTEGER DEFAULT 0` | :1431 |
| `dungeon_enemies` | `description` | `TEXT` | :1429 |
| `dungeon_enemies` | `dodge` | `INTEGER DEFAULT 0` | :1430 |
| `dungeon_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1434 |
| `dungeon_enemies` | `drops` | `TEXT DEFAULT '[]'` | :1425 |
| `dungeon_enemies` | `effect_resist` | `TEXT DEFAULT NULL` | :1472 |
| `dungeon_enemies` | `frostbite_chance` | `INTEGER DEFAULT 0` | :1730 |
| `dungeon_enemies` | `image` | `TEXT` | :1426 |
| `dungeon_enemies` | `poison_chance` | `INTEGER DEFAULT 0` | :1427 |
| `dungeon_enemies` | `poison_dmg` | `INTEGER DEFAULT 0` | :1428 |
| `dungeons` | `is_training` | `INTEGER DEFAULT 0` | :1718 |
| `dungeons` | `photo_dawn` | `TEXT` | :1488 |
| `dungeons` | `photo_day` | `TEXT` | :1489 |
| `dungeons` | `photo_night` | `TEXT` | :1491 |
| `dungeons` | `photo_rope` | `TEXT` | :1494 |
| `dungeons` | `photo_sunset` | `TEXT` | :1490 |
| `dungeons` | `photo_water` | `TEXT` | :1493 |
| `dungeons` | `rooms_map` | `TEXT` | :1735 |
| `fire_lab_sessions` | `boss_encounters` | `INTEGER DEFAULT 0` | :1994 |
| `fire_lab_sessions` | `effects_json` | `TEXT DEFAULT NULL` | :1993 |
| `fire_lab_sessions` | `enemy_json` | `TEXT DEFAULT NULL` | :1992 |
| `fire_lab_sessions` | `fish_used` | `INTEGER DEFAULT 0` | :1995 |
| `fire_lab_sessions` | `last_active_at` | `TIMESTAMP` | :2001 |
| `fire_lab_sessions` | `tree_open` | `INTEGER DEFAULT 0` | :1999 |
| `fire_lab_sessions` | `well_open` | `INTEGER DEFAULT 0` | :1997 |
| `firelab_enemies` | `armor` | `INTEGER DEFAULT 0` | :1991 |
| `firelab_enemies` | `on_hit_effects` | `TEXT DEFAULT NULL` | :1990 |
| `fish_catches` | `expires_at` | `TIMESTAMP` | :1582 |
| `fish_catches` | `kind` | `TEXT DEFAULT 'fish'` | :1741 |
| `fishing_enemies` | `armor` | `INTEGER DEFAULT 0` | :1448 |
| `fishing_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1446 |
| `fishing_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1447 |
| `forest_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1442 |
| `forest_enemies` | `armor` | `INTEGER DEFAULT 0` | :1438 |
| `forest_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1444 |
| `forest_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1445 |
| `forest_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1440 |
| `forest_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1441 |
| `forest_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1439 |
| `forest_mushrooms` | `zone` | `TEXT DEFAULT 'clearing'` | :1636 |
| `housing_slots` | `embedded` | `INTEGER DEFAULT 0` | :1669 |
| `inventory` | `expires_at` | `TIMESTAMP` | :1577 |
| `inventory` | `plant_data` | `TEXT` | :1579 |
| `inventory` | `shop_qty` | `INTEGER DEFAULT 0` | :1777 |
| `items` | `armor` | `INTEGER DEFAULT 0` | :1291 |
| `items` | `crit_chance` | `INTEGER DEFAULT 0` | :1294 |
| `items` | `crit_mult` | `REAL DEFAULT 0` | :1295 |
| `items` | `cure_frostbite` | `INTEGER DEFAULT 0` | :1732 |
| `items` | `cure_poison` | `INTEGER DEFAULT 0` | :1476 |
| `items` | `damage` | `INTEGER DEFAULT 0` | :1423 |
| `items` | `dodge_bonus` | `INTEGER DEFAULT 0` | :1765 |
| `items` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1769 |
| `items` | `drink_effect` | `TEXT DEFAULT NULL` | :1565 |
| `items` | `equip_slot` | `TEXT` | :1297 |
| `items` | `heal` | `INTEGER DEFAULT 0` | :1424 |
| `items` | `heal_bonus_pct` | `INTEGER DEFAULT 0` | :1764 |
| `items` | `housing_slots` | `INTEGER` | :1933 |
| `items` | `housing_type` | `TEXT` | :1932 |
| `items` | `loot_only` | `INTEGER DEFAULT 0` | :1938 |
| `items` | `market_ok` | `INTEGER DEFAULT 0` | :1738 |
| `items` | `plant_name` | `TEXT` | :1748 |
| `items` | `regen` | `INTEGER DEFAULT 0` | :1486 |
| `items` | `regen_turns` | `INTEGER DEFAULT 0` | :1768 |
| `items` | `required_status` | `TEXT` | :1257 |
| `items` | `restock_enabled` | `INTEGER DEFAULT 0` | :1772 |
| `items` | `restock_target` | `INTEGER DEFAULT 0` | :1773 |
| `items` | `shop_limit` | `INTEGER DEFAULT 0` | :1776 |
| `items` | `weapon_effect` | `TEXT` | :1759 |
| `items` | `weapon_effect_chance` | `INTEGER DEFAULT 0` | :1760 |
| `items` | `weapon_effect_dmg` | `INTEGER DEFAULT 0` | :1761 |
| `locations` | `clearing_photo` | `TEXT DEFAULT NULL` | :1620 |
| `locations` | `fire_photo` | `TEXT DEFAULT NULL` | :1618 |
| `locations` | `glade_photo` | `TEXT DEFAULT NULL` | :1619 |
| `locations` | `logging_photo` | `TEXT DEFAULT NULL` | :1631 |
| `locations` | `mine_level2_photo` | `TEXT DEFAULT NULL` | :1624 |
| `locations` | `mine_level3_photo` | `TEXT DEFAULT NULL` | :1625 |
| `locations` | `mine_level_photo` | `TEXT DEFAULT NULL` | :1623 |
| `locations` | `photo_dawn` | `TEXT` | :1478 |
| `locations` | `photo_day` | `TEXT` | :1479 |
| `locations` | `photo_night` | `TEXT` | :1481 |
| `locations` | `photo_sunset` | `TEXT` | :1480 |
| `locations` | `preview_photo` | `TEXT` | :1477 |
| `locations` | `season_photos` | `TEXT DEFAULT NULL` | :1615 |
| `locations` | `storage_photo` | `TEXT DEFAULT NULL` | :1627 |
| `locations` | `visits` | `INTEGER DEFAULT 0` | :1483 |
| `logging_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1463 |
| `logging_enemies` | `armor` | `INTEGER DEFAULT 0` | :1459 |
| `logging_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1461 |
| `logging_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1462 |
| `logging_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1460 |
| `market_fish` | `base_price` | `INTEGER DEFAULT 0` | :1721 |
| `market_items` | `qty` | `INTEGER DEFAULT 1` | :1724 |
| `mine_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1454 |
| `mine_enemies` | `armor` | `INTEGER DEFAULT 0` | :1450 |
| `mine_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1455 |
| `mine_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1456 |
| `mine_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1452 |
| `mine_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1453 |
| `mine_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1451 |
| `nii_reports` | `photo2_file_id` | `TEXT DEFAULT NULL` | :1547 |
| `park_statues` | `season_images` | `TEXT` | :1495 |
| `player_dungeon_run` | `loot_nm` | `INTEGER DEFAULT 0` | :1410 |
| `player_dungeon_run` | `started_at` | `TIMESTAMP DEFAULT CURRENT_TIMESTAMP` | :1411 |
| `player_housing` | `expansions_installed` | `INTEGER DEFAULT 0` | :1671 |
| `player_housing` | `housing_label` | `TEXT` | :1934 |
| `player_housing` | `housing_slots` | `INTEGER` | :1935 |
| `player_housing` | `tax_last_check` | `TEXT DEFAULT NULL` | :1722 |
| `player_housing` | `tax_unpaid_months` | `INTEGER DEFAULT 0` | :1723 |
| `polls` | `archived_day` | `TEXT DEFAULT ''` | :1687 |
| `polls` | `closed_at` | `TIMESTAMP` | :1575 |
| `polls` | `closed_by` | `INTEGER` | :1574 |
| `polls` | `closes_at` | `TIMESTAMP` | :1676 |
| `polls` | `is_archived` | `INTEGER DEFAULT 0` | :1686 |
| `reports` | `credited_troops` | `INTEGER` | :1302 |
| `reports` | `paid` | `INTEGER DEFAULT 0` | :1309 |
| `reports` | `reject_reason` | `TEXT` | :1315 |
| `reports` | `reviewed_at` | `TEXT` | :1319 |
| `reports` | `reviewed_by_name` | `TEXT` | :1316 |
| `reports` | `total_troops` | `INTEGER DEFAULT 0` | :1300 |
| `statuses` | `sort_order` | `INTEGER DEFAULT 0` | :1259 |
| `users` | `about` | `TEXT DEFAULT ''` | :1285 |
| `users` | `active_buff_day` | `TEXT` | :1507 |
| `users` | `alcohol_strong_used_day` | `TEXT DEFAULT NULL` | :1569 |
| `users` | `alcohol_strong_used_today` | `INTEGER DEFAULT 0` | :1568 |
| `users` | `alcohol_weak_used_day` | `TEXT DEFAULT NULL` | :1567 |
| `users` | `alcohol_weak_used_today` | `INTEGER DEFAULT 0` | :1566 |
| `users` | `ap_recovery_day` | `TEXT DEFAULT NULL` | :1561 |
| `users` | `ap_restored_day` | `TEXT DEFAULT NULL` | :1414 |
| `users` | `ap_restored_today` | `INTEGER DEFAULT 0` | :1415 |
| `users` | `beer_used_day` | `TEXT DEFAULT NULL` | :1564 |
| `users` | `beer_used_today` | `INTEGER DEFAULT 0` | :1563 |
| `users` | `callsign` | `TEXT` | :1502 |
| `users` | `callsign_free_used` | `INTEGER DEFAULT 0` | :1720 |
| `users` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1829 |
| `users` | `dodge_buff_until` | `TEXT DEFAULT NULL` | :1828 |
| `users` | `duel_losses` | `INTEGER DEFAULT 0` | :1419 |
| `users` | `duel_rating` | `INTEGER DEFAULT 0` | :1417 |
| `users` | `duel_wins` | `INTEGER DEFAULT 0` | :1418 |
| `users` | `equipment` | `TEXT DEFAULT '{}'` | :1286 |
| `users` | `fish_sold_day` | `TEXT DEFAULT NULL` | :1596 |
| `users` | `fish_sold_today` | `INTEGER DEFAULT 0` | :1597 |
| `users` | `fishing_bait` | `TEXT DEFAULT ''` | :1500 |
| `users` | `forest_attempts_since_boar` | `INTEGER DEFAULT 0` | :1599 |
| `users` | `forest_attempts_since_wolf` | `INTEGER DEFAULT 0` | :1601 |
| `users` | `forest_sold_day` | `TEXT DEFAULT NULL` | :1611 |
| `users` | `forest_sold_today` | `INTEGER DEFAULT 0` | :1612 |
| `users` | `fountain_used_day` | `TEXT DEFAULT NULL` | :1584 |
| `users` | `fountain_used_today` | `INTEGER DEFAULT 0` | :1585 |
| `users` | `frost_day` | `TEXT` | :1505 |
| `users` | `frost_hits` | `INTEGER DEFAULT 0` | :1504 |
| `users` | `gender` | `TEXT` | :1503 |
| `users` | `lang` | `TEXT DEFAULT 'ru'` | :1263 |
| `users` | `lantern_amber_at` | `TEXT DEFAULT NULL` | :1590 |
| `users` | `lantern_medit_day` | `TEXT DEFAULT NULL` | :1589 |
| `users` | `last_active` | `REAL DEFAULT 0` | :1422 |
| `users` | `last_salary_date` | `TIMESTAMP` | :1289 |
| `users` | `legioner` | `INTEGER DEFAULT 0` | :1875 |
| `users` | `logging_attempts_since_owl` | `INTEGER DEFAULT 0` | :1608 |
| `users` | `logging_attempts_since_snake` | `INTEGER DEFAULT 0` | :1607 |
| `users` | `market_license_expires` | `TEXT DEFAULT NULL` | :1719 |
| `users` | `mine_attempts_since_bat` | `INTEGER DEFAULT 0` | :1604 |
| `users` | `notify_enabled` | `INTEGER DEFAULT 1` | :1283 |
| `users` | `profile_public` | `INTEGER DEFAULT 1` | :1284 |
| `users` | `promoted_rank` | `TEXT` | :1262 |
| `users` | `salary` | `INTEGER DEFAULT 0` | :1287 |
| `users` | `salary_debt` | `INTEGER DEFAULT 0` | :1290 |
| `users` | `salary_period_days` | `INTEGER DEFAULT 7` | :1288 |
| `users` | `seaweed_used_day` | `TEXT DEFAULT NULL` | :1558 |
| `users` | `seaweed_used_today` | `INTEGER DEFAULT 0` | :1557 |
| `users` | `shower_used_day` | `TEXT DEFAULT NULL` | :1587 |
| `users` | `shower_used_today` | `INTEGER DEFAULT 0` | :1594 |
| `users` | `snow_misses` | `INTEGER DEFAULT 0` | :1506 |
| `users` | `special_blocked_until` | `TEXT DEFAULT NULL` | :1572 |
| `users` | `special_fails_today` | `INTEGER DEFAULT 0` | :1571 |
| `users` | `wing` | `TEXT` | :1872 |
| `users` | `xp_balance` | `INTEGER DEFAULT 0` | :1267 |
| `water_fish` | `excluded` | `INTEGER DEFAULT 0` | :1498 |
| `water_fish` | `kind` | `TEXT DEFAULT 'fish'` | :1742 |
| `water_fish` | `super_rare` | `INTEGER DEFAULT 0` | :1745 |
| `wings` | `abbr` | `TEXT DEFAULT ''` | :1551 |
| `wings` | `callsign` | `TEXT DEFAULT ''` | :1553 |
| `wings` | `emoji` | `TEXT DEFAULT ''` | :1554 |
| `wings` | `name` | `TEXT DEFAULT ''` | :1552 |
| `wings` | `num` | `TEXT DEFAULT ''` | :1550 |
| `wings` | `sort_order` | `INTEGER DEFAULT 0` | :1555 |

## 2. Идемпотентные засевы и миграции данных

| Функция | Вызывается из main.py | Назначение (первая строка docstring) | db.py |
|---|---|---|---|
| `backfill_rank_statuses` | — | Разово выдать статусы по текущим званиям всех пилотов (войска и админ-звания). | :7184 |
| `ensure_achievements` | ✅ | Идемпотентно засевает награды-уровни достижений и синхронизирует их. | :16128 |
| `ensure_base_status` | — | Базовый статус «Турист» для каждого нового игрока. | :7567 |
| `ensure_base_statuses` | — | Создаёт базовые статусы иерархии, если их нет. | :7522 |
| `ensure_berry_candy_recipe` | — | Рецепт «Леденец из ягод»: черника + малина + сахар. Создаётся скрытым: | :12100 |
| `ensure_bookshelf_item` | ✅ | Книжный шкаф — расширение жилья (покупается в магазине, идемпотентно). | :18306 |
| `ensure_clan_building` | — | — | :18948 |
| `ensure_clan_cape_item` | — | Клановая накидка: экипировка слота «Клановая накидка». Продаётся в клановой | :12082 |
| `ensure_cooked_base_dishes` | ✅ | Создаёт предметы шести базовых блюд и синхронизирует лечение и цены с COOKED_BASE_DISHES. | :11690 |
| `ensure_cutting_book` | ✅ | Книга разделки для клановой библиотеки + эксклюзивный рецепт «Рыбный стейк с грибным соусом». | :18443 |
| `ensure_cutting_items` | ✅ | Продукты разделки (требуха, ломтики, филе) — ресурсы вне магазина (идемпотентно). | :18203 |
| `ensure_cutting_recipes` | ✅ | Создаёт рецепты разделки как товары магазина (идемпотентно). | :18190 |
| `ensure_duel_items` | ✅ | Товары Дома Дуэлей: дуэльные перчатки (отдельный слот) и клубная карта. | :13585 |
| `ensure_dungeon_enemy_drops` | ✅ | Синхронизирует врагов существующего данжа с DEFAULT_DUNGEON (дропы, HP, награды, | :15564 |
| `ensure_dungeon_reservoir_items` | ✅ | Идемпотентно добавляет предметы водохранилища подземелья (v0.12.0). | :15508 |
| `ensure_dungeon_shop_items` | ✅ | Идемпотентно добавляет предметы данжа (зелье в магазин, трофеи) — для существующих БД. | :15126 |
| `ensure_fire_mushroom_pool` | — | Огненный гриб — на прогалину с весом 15; по 1 снимаем с пяти самых редких грибов. Один раз. | :11938 |
| `ensure_fire_tree_items` | — | Предметы пожертвования и талисмана: скрыты, без цены продажи, не на рынке. | :11870 |
| `ensure_firelab_enemies` | ✅ | Идемпотентно засевает врагов Огненного Лабиринта (4 обычных + босс). | :12205 |
| `ensure_firelab_items` | ✅ | Идемпотентно создаёт предметы Фазы 3 «Дней Пламенного Круговорота». | :12253 |
| `ensure_fishing_enemies` | ✅ | Идемпотентно засевает врагов рыбалки (мутировавший моллюск) из MOLLUSK_SEED. | :12527 |
| `ensure_forest_berry_items` | — | Ягоды (горсть) и шкура медведя: предметы-ресурсы вне магазина. Идемпотентно. | :12062 |
| `ensure_forest_berry_pool` | — | Таблица ягод поиска по зонам (как у грибов): шансы правит админ. Засев — один раз. | :11908 |
| `ensure_forest_enemies` | ✅ | Идемпотентно засевает врагов леса (кабан и Белый Волк Севера). | :12173 |
| `ensure_forest_items` | ✅ | Идемпотентно создаёт предметы леса (грибы, добыча кабана, жареные блюда, яд). | :10723 |
| `ensure_forest_mushrooms` | ✅ | Идемпотентно засевает пул грибов леса из FOREST_DEFAULTS. | :10889 |
| `ensure_forest_zones` | ✅ | Разовый перенос старого пула леса в зону поляны и засев пула опушки. | :11195 |
| `ensure_fried_firewood_v1` | ✅ | Однократно: жареные блюда требуют пак дров, лечат на 15% сильнее и продаются на +10 НМ. | :11521 |
| `ensure_frost_location_blocks` | — | Добавляет «ледяную глыбу» в блокирующие состояния нужных мест (разово, идемпотентно). | :8578 |
| `ensure_glade_basic_only` | ✅ | Однократно: опушка — только базовые грибы и ягоды, без ядовитого. | :11485 |
| `ensure_item_rarity_unified` | ✅ | Идемпотентно применяет единую градацию редкости (v0.43.10). | :2408 |
| `ensure_kitchen_recipes_v2` | ✅ | Однократно: пак дров в рецептах кухни (пироги, настойки, энергетик, леденец). | :11561 |
| `ensure_kvp_award` | ✅ | — | :13844 |
| `ensure_kvp_items` | ✅ | Обеспечивает эксклюзивный предмет К.В.П. — «Сержантскую трость». | :13558 |
| `ensure_kvp_user` | — | Гарантирует наличие строки прогресса К.В.П. для игрока. | :14123 |
| `ensure_life_items` | ✅ | Идемпотентно добавляет предметы жилья, мебели, семян, ресурсов и продовольствия. | :15343 |
| `ensure_logging_enemies` | ✅ | Идемпотентно засевает врагов Лесозаготовки (Змея и Неясыть). | :10878 |
| `ensure_logging_items` | ✅ | Идемпотентно создаёт предметы Лесозаготовки (топор, бревна, дропы). | :10835 |
| `ensure_market_license_item` | ✅ | Идемпотентно добавляет «Торговую лицензию» в магазин. | :13108 |
| `ensure_mine_enemies` | ✅ | Идемпотентно засевает врагов копи (Летучая мышь) из MINE_BAT_SEED. | :10824 |
| `ensure_mine_items` | ✅ | Идемпотентно создаёт предметы Железной копи (кирка, руда, самоцветы). | :10792 |
| `ensure_mollusk_items` | ✅ | Идемпотентно создаёт предметы моллюска (из его добычи и готового блюда). | :12533 |
| `ensure_mushroom_book` | ✅ | Книга «Основы грибной кухни Том 1»: три блюда из грибных расходников и эксклюзивное соте. | :18513 |
| `ensure_passport_item` | ✅ | Создаёт предмет «Паспорт Нордхайма» (категория «Документы»), если его нет. | :13917 |
| `ensure_player_housing` | — | Возвращает жильё игрока, создавая муниципальную квартиру для пилота при первом обращении. | :15709 |
| `ensure_processing_book` | ✅ | Создаёт книгу переработки, эксклюзивный рецепт настоя и предмет настоя (идемпотентно). | :18264 |
| `ensure_processing_recipes` | ✅ | Создаёт четыре рецепта переработки как товары магазина (идемпотентно). | :18236 |
| `ensure_rank_statuses_for_troops` | — | Выдать статус по текущему званию игрока (по войскам или админ-назначению). | :7172 |
| `ensure_recipe_shop_item` | — | Синхронизирует товар-рецепт «Рецепт: <name>» с рецептом (менеджер). | :16605 |
| `ensure_recipe_shop_items` | ✅ | Создаёт в магазине предметы-рецепты категории 'recipes'. | :18077 |
| `ensure_recipes` | ✅ | Идемпотентно засевает рецепты и синхронизирует уже существующие. | :16455 |
| `ensure_snake_meat_v1` | ✅ | Однократно: змея лесозаготовки даёт мясо как кабан (50%) — дописываем дроп в уже засеянную базу. | :18216 |
| `ensure_themed_books` | ✅ | Книги «Основы рыбной/мясной кухни Севера»: три базовых блюда и эксклюзивное блюдо с регенерацией. | :18584 |
| `ensure_tourist_booklet` | ✅ | Создаёт предмет «Буклет туриста» и награду «Опытный турист», если их нет. | :13880 |
| `ensure_user_recipes_backfill` | ✅ | Разово открывает все рецепты существующим игрокам. | :18774 |
| `ensure_water_fish` | ✅ | Идемпотентно засевает water_fish из дефолтов. Правившие админом строки | :10259 |
| `ensure_winter_forest` | ✅ | Создаёт зимние грибы, ягоды и ингредиенты переработки и кладёт их в зимние пулы. | :11444 |
| `migrate_legacy_junk` | ✅ | Переносит старые копии мусора (сапог, водоросли) из инвентаря в улов. | :10101 |
| `seed_default_items` | ✅ | Заполняет магазин базовым набором товаров, если он пуст и не было своих товаров. | :13281 |
| `seed_dungeon` | ✅ | — | :13436 |
| `seed_kvp` | ✅ | Создаёт тренировочный данж К.В.П. с врагами (Ефрейтор, Старший сержант), если его нет. | :13507 |
| `seed_locations` | — | Засеивает базовые локации города (Ратуша, Библиотека) как пример управляемого доступа. | :2177 |

## 3. Отдельные скрипты миграций

- `migrate_113.py` — Проверка миграций 0.19.0 на чистой БД: колонки polls, таблица rep_speeches.
- `migrate_113_old.py` — Миграция 0.19.0 поверх БД со старой схемой polls (без closes_at/is_archived).

