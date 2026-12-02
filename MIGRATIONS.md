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

Всего вызовов: **208**; таблиц: **30**.

| Таблица | Колонка | Тип / значение по умолчанию | db.py |
|---|---|---|---|
| `awards` | `achievement_key` | `TEXT DEFAULT NULL` | :1515 |
| `awards` | `achievement_level` | `INTEGER DEFAULT 0` | :1516 |
| `awards` | `bonus_attack` | `INTEGER DEFAULT 0` | :1494 |
| `awards` | `bonus_crit` | `INTEGER DEFAULT 0` | :1501 |
| `awards` | `bonus_defense` | `INTEGER DEFAULT 0` | :1495 |
| `awards` | `bonus_dodge` | `INTEGER DEFAULT 0` | :1496 |
| `awards` | `bonus_fishing` | `INTEGER DEFAULT 0` | :1497 |
| `awards` | `bonus_hp` | `INTEGER DEFAULT 0` | :1498 |
| `awards` | `bonus_json` | `TEXT DEFAULT '{}'` | :1517 |
| `awards` | `bonus_report_tax` | `INTEGER DEFAULT 0` | :1505 |
| `awards` | `bonus_shop_discount` | `INTEGER DEFAULT 0` | :1504 |
| `awards` | `image` | `TEXT` | :1493 |
| `awards` | `monthly_nm` | `INTEGER DEFAULT 0` | :1509 |
| `awards` | `reward_nm` | `INTEGER DEFAULT 0` | :1508 |
| `buildings` | `required_status` | `TEXT` | :1231 |
| `clan_buildings` | `building_photo_file_id` | `TEXT` | :1918 |
| `clan_members` | `role` | `TEXT NOT NULL DEFAULT 'member'` | :1233 |
| `clans` | `tree_amber_at` | `TEXT DEFAULT NULL` | :1564 |
| `dungeon_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1410 |
| `dungeon_enemies` | `admin_tuned` | `INTEGER DEFAULT 0` | :1448 |
| `dungeon_enemies` | `armor` | `INTEGER DEFAULT 0` | :1406 |
| `dungeon_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1696 |
| `dungeon_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1697 |
| `dungeon_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1408 |
| `dungeon_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1409 |
| `dungeon_enemies` | `damage_max` | `INTEGER DEFAULT 0` | :1405 |
| `dungeon_enemies` | `damage_min` | `INTEGER DEFAULT 0` | :1404 |
| `dungeon_enemies` | `description` | `TEXT` | :1402 |
| `dungeon_enemies` | `dodge` | `INTEGER DEFAULT 0` | :1403 |
| `dungeon_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1407 |
| `dungeon_enemies` | `drops` | `TEXT DEFAULT '[]'` | :1398 |
| `dungeon_enemies` | `effect_resist` | `TEXT DEFAULT NULL` | :1445 |
| `dungeon_enemies` | `frostbite_chance` | `INTEGER DEFAULT 0` | :1698 |
| `dungeon_enemies` | `image` | `TEXT` | :1399 |
| `dungeon_enemies` | `poison_chance` | `INTEGER DEFAULT 0` | :1400 |
| `dungeon_enemies` | `poison_dmg` | `INTEGER DEFAULT 0` | :1401 |
| `dungeons` | `is_training` | `INTEGER DEFAULT 0` | :1686 |
| `dungeons` | `photo_dawn` | `TEXT` | :1461 |
| `dungeons` | `photo_day` | `TEXT` | :1462 |
| `dungeons` | `photo_night` | `TEXT` | :1464 |
| `dungeons` | `photo_rope` | `TEXT` | :1467 |
| `dungeons` | `photo_sunset` | `TEXT` | :1463 |
| `dungeons` | `photo_water` | `TEXT` | :1466 |
| `dungeons` | `rooms_map` | `TEXT` | :1703 |
| `fire_lab_sessions` | `boss_encounters` | `INTEGER DEFAULT 0` | :1925 |
| `fire_lab_sessions` | `effects_json` | `TEXT DEFAULT NULL` | :1924 |
| `fire_lab_sessions` | `enemy_json` | `TEXT DEFAULT NULL` | :1923 |
| `fire_lab_sessions` | `fish_used` | `INTEGER DEFAULT 0` | :1926 |
| `fire_lab_sessions` | `last_active_at` | `TIMESTAMP` | :1932 |
| `fire_lab_sessions` | `tree_open` | `INTEGER DEFAULT 0` | :1930 |
| `fire_lab_sessions` | `well_open` | `INTEGER DEFAULT 0` | :1928 |
| `firelab_enemies` | `armor` | `INTEGER DEFAULT 0` | :1922 |
| `firelab_enemies` | `on_hit_effects` | `TEXT DEFAULT NULL` | :1921 |
| `fish_catches` | `expires_at` | `TIMESTAMP` | :1554 |
| `fish_catches` | `kind` | `TEXT DEFAULT 'fish'` | :1709 |
| `fishing_enemies` | `armor` | `INTEGER DEFAULT 0` | :1421 |
| `fishing_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1419 |
| `fishing_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1420 |
| `forest_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1415 |
| `forest_enemies` | `armor` | `INTEGER DEFAULT 0` | :1411 |
| `forest_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1417 |
| `forest_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1418 |
| `forest_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1413 |
| `forest_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1414 |
| `forest_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1412 |
| `forest_mushrooms` | `zone` | `TEXT DEFAULT 'clearing'` | :1606 |
| `housing_slots` | `embedded` | `INTEGER DEFAULT 0` | :1637 |
| `inventory` | `expires_at` | `TIMESTAMP` | :1549 |
| `inventory` | `plant_data` | `TEXT` | :1551 |
| `inventory` | `shop_qty` | `INTEGER DEFAULT 0` | :1745 |
| `items` | `armor` | `INTEGER DEFAULT 0` | :1264 |
| `items` | `crit_chance` | `INTEGER DEFAULT 0` | :1267 |
| `items` | `crit_mult` | `REAL DEFAULT 0` | :1268 |
| `items` | `cure_frostbite` | `INTEGER DEFAULT 0` | :1700 |
| `items` | `cure_poison` | `INTEGER DEFAULT 0` | :1449 |
| `items` | `damage` | `INTEGER DEFAULT 0` | :1396 |
| `items` | `dodge_bonus` | `INTEGER DEFAULT 0` | :1733 |
| `items` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1737 |
| `items` | `drink_effect` | `TEXT DEFAULT NULL` | :1537 |
| `items` | `equip_slot` | `TEXT` | :1270 |
| `items` | `heal` | `INTEGER DEFAULT 0` | :1397 |
| `items` | `heal_bonus_pct` | `INTEGER DEFAULT 0` | :1732 |
| `items` | `housing_slots` | `INTEGER` | :1864 |
| `items` | `housing_type` | `TEXT` | :1863 |
| `items` | `loot_only` | `INTEGER DEFAULT 0` | :1869 |
| `items` | `market_ok` | `INTEGER DEFAULT 0` | :1706 |
| `items` | `plant_name` | `TEXT` | :1716 |
| `items` | `regen` | `INTEGER DEFAULT 0` | :1459 |
| `items` | `regen_turns` | `INTEGER DEFAULT 0` | :1736 |
| `items` | `required_status` | `TEXT` | :1230 |
| `items` | `restock_enabled` | `INTEGER DEFAULT 0` | :1740 |
| `items` | `restock_target` | `INTEGER DEFAULT 0` | :1741 |
| `items` | `shop_limit` | `INTEGER DEFAULT 0` | :1744 |
| `items` | `weapon_effect` | `TEXT` | :1727 |
| `items` | `weapon_effect_chance` | `INTEGER DEFAULT 0` | :1728 |
| `items` | `weapon_effect_dmg` | `INTEGER DEFAULT 0` | :1729 |
| `locations` | `clearing_photo` | `TEXT DEFAULT NULL` | :1592 |
| `locations` | `fire_photo` | `TEXT DEFAULT NULL` | :1590 |
| `locations` | `glade_photo` | `TEXT DEFAULT NULL` | :1591 |
| `locations` | `logging_photo` | `TEXT DEFAULT NULL` | :1601 |
| `locations` | `mine_level_photo` | `TEXT DEFAULT NULL` | :1595 |
| `locations` | `photo_dawn` | `TEXT` | :1451 |
| `locations` | `photo_day` | `TEXT` | :1452 |
| `locations` | `photo_night` | `TEXT` | :1454 |
| `locations` | `photo_sunset` | `TEXT` | :1453 |
| `locations` | `preview_photo` | `TEXT` | :1450 |
| `locations` | `season_photos` | `TEXT DEFAULT NULL` | :1587 |
| `locations` | `storage_photo` | `TEXT DEFAULT NULL` | :1597 |
| `locations` | `visits` | `INTEGER DEFAULT 0` | :1456 |
| `logging_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1436 |
| `logging_enemies` | `armor` | `INTEGER DEFAULT 0` | :1432 |
| `logging_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1434 |
| `logging_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1435 |
| `logging_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1433 |
| `market_fish` | `base_price` | `INTEGER DEFAULT 0` | :1689 |
| `market_items` | `qty` | `INTEGER DEFAULT 1` | :1692 |
| `mine_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1427 |
| `mine_enemies` | `armor` | `INTEGER DEFAULT 0` | :1423 |
| `mine_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1428 |
| `mine_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1429 |
| `mine_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1425 |
| `mine_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1426 |
| `mine_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1424 |
| `nii_reports` | `photo2_file_id` | `TEXT DEFAULT NULL` | :1519 |
| `player_dungeon_run` | `loot_nm` | `INTEGER DEFAULT 0` | :1383 |
| `player_dungeon_run` | `started_at` | `TIMESTAMP DEFAULT CURRENT_TIMESTAMP` | :1384 |
| `player_housing` | `expansions_installed` | `INTEGER DEFAULT 0` | :1639 |
| `player_housing` | `housing_label` | `TEXT` | :1865 |
| `player_housing` | `housing_slots` | `INTEGER` | :1866 |
| `player_housing` | `tax_last_check` | `TEXT DEFAULT NULL` | :1690 |
| `player_housing` | `tax_unpaid_months` | `INTEGER DEFAULT 0` | :1691 |
| `polls` | `archived_day` | `TEXT DEFAULT ''` | :1655 |
| `polls` | `closed_at` | `TIMESTAMP` | :1547 |
| `polls` | `closed_by` | `INTEGER` | :1546 |
| `polls` | `closes_at` | `TIMESTAMP` | :1644 |
| `polls` | `is_archived` | `INTEGER DEFAULT 0` | :1654 |
| `reports` | `credited_troops` | `INTEGER` | :1275 |
| `reports` | `paid` | `INTEGER DEFAULT 0` | :1282 |
| `reports` | `reject_reason` | `TEXT` | :1288 |
| `reports` | `reviewed_at` | `TEXT` | :1292 |
| `reports` | `reviewed_by_name` | `TEXT` | :1289 |
| `reports` | `total_troops` | `INTEGER DEFAULT 0` | :1273 |
| `statuses` | `sort_order` | `INTEGER DEFAULT 0` | :1232 |
| `users` | `about` | `TEXT DEFAULT ''` | :1258 |
| `users` | `active_buff_day` | `TEXT` | :1479 |
| `users` | `alcohol_strong_used_day` | `TEXT DEFAULT NULL` | :1541 |
| `users` | `alcohol_strong_used_today` | `INTEGER DEFAULT 0` | :1540 |
| `users` | `alcohol_weak_used_day` | `TEXT DEFAULT NULL` | :1539 |
| `users` | `alcohol_weak_used_today` | `INTEGER DEFAULT 0` | :1538 |
| `users` | `ap_recovery_day` | `TEXT DEFAULT NULL` | :1533 |
| `users` | `ap_restored_day` | `TEXT DEFAULT NULL` | :1387 |
| `users` | `ap_restored_today` | `INTEGER DEFAULT 0` | :1388 |
| `users` | `beer_used_day` | `TEXT DEFAULT NULL` | :1536 |
| `users` | `beer_used_today` | `INTEGER DEFAULT 0` | :1535 |
| `users` | `callsign` | `TEXT` | :1474 |
| `users` | `callsign_free_used` | `INTEGER DEFAULT 0` | :1688 |
| `users` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1760 |
| `users` | `dodge_buff_until` | `TEXT DEFAULT NULL` | :1759 |
| `users` | `duel_losses` | `INTEGER DEFAULT 0` | :1392 |
| `users` | `duel_rating` | `INTEGER DEFAULT 0` | :1390 |
| `users` | `duel_wins` | `INTEGER DEFAULT 0` | :1391 |
| `users` | `equipment` | `TEXT DEFAULT '{}'` | :1259 |
| `users` | `fish_sold_day` | `TEXT DEFAULT NULL` | :1568 |
| `users` | `fish_sold_today` | `INTEGER DEFAULT 0` | :1569 |
| `users` | `fishing_bait` | `TEXT DEFAULT ''` | :1472 |
| `users` | `forest_attempts_since_boar` | `INTEGER DEFAULT 0` | :1571 |
| `users` | `forest_attempts_since_wolf` | `INTEGER DEFAULT 0` | :1573 |
| `users` | `forest_sold_day` | `TEXT DEFAULT NULL` | :1583 |
| `users` | `forest_sold_today` | `INTEGER DEFAULT 0` | :1584 |
| `users` | `fountain_used_day` | `TEXT DEFAULT NULL` | :1556 |
| `users` | `fountain_used_today` | `INTEGER DEFAULT 0` | :1557 |
| `users` | `frost_day` | `TEXT` | :1477 |
| `users` | `frost_hits` | `INTEGER DEFAULT 0` | :1476 |
| `users` | `gender` | `TEXT` | :1475 |
| `users` | `lang` | `TEXT DEFAULT 'ru'` | :1236 |
| `users` | `lantern_amber_at` | `TEXT DEFAULT NULL` | :1562 |
| `users` | `lantern_medit_day` | `TEXT DEFAULT NULL` | :1561 |
| `users` | `last_active` | `REAL DEFAULT 0` | :1395 |
| `users` | `last_salary_date` | `TIMESTAMP` | :1262 |
| `users` | `legioner` | `INTEGER DEFAULT 0` | :1806 |
| `users` | `logging_attempts_since_owl` | `INTEGER DEFAULT 0` | :1580 |
| `users` | `logging_attempts_since_snake` | `INTEGER DEFAULT 0` | :1579 |
| `users` | `market_license_expires` | `TEXT DEFAULT NULL` | :1687 |
| `users` | `mine_attempts_since_bat` | `INTEGER DEFAULT 0` | :1576 |
| `users` | `notify_enabled` | `INTEGER DEFAULT 1` | :1256 |
| `users` | `profile_public` | `INTEGER DEFAULT 1` | :1257 |
| `users` | `promoted_rank` | `TEXT` | :1235 |
| `users` | `salary` | `INTEGER DEFAULT 0` | :1260 |
| `users` | `salary_debt` | `INTEGER DEFAULT 0` | :1263 |
| `users` | `salary_period_days` | `INTEGER DEFAULT 7` | :1261 |
| `users` | `seaweed_used_day` | `TEXT DEFAULT NULL` | :1530 |
| `users` | `seaweed_used_today` | `INTEGER DEFAULT 0` | :1529 |
| `users` | `shower_used_day` | `TEXT DEFAULT NULL` | :1559 |
| `users` | `shower_used_today` | `INTEGER DEFAULT 0` | :1566 |
| `users` | `snow_misses` | `INTEGER DEFAULT 0` | :1478 |
| `users` | `special_blocked_until` | `TEXT DEFAULT NULL` | :1544 |
| `users` | `special_fails_today` | `INTEGER DEFAULT 0` | :1543 |
| `users` | `wing` | `TEXT` | :1803 |
| `users` | `xp_balance` | `INTEGER DEFAULT 0` | :1240 |
| `water_fish` | `excluded` | `INTEGER DEFAULT 0` | :1470 |
| `water_fish` | `kind` | `TEXT DEFAULT 'fish'` | :1710 |
| `water_fish` | `super_rare` | `INTEGER DEFAULT 0` | :1713 |
| `wings` | `abbr` | `TEXT DEFAULT ''` | :1523 |
| `wings` | `callsign` | `TEXT DEFAULT ''` | :1525 |
| `wings` | `emoji` | `TEXT DEFAULT ''` | :1526 |
| `wings` | `name` | `TEXT DEFAULT ''` | :1524 |
| `wings` | `num` | `TEXT DEFAULT ''` | :1522 |
| `wings` | `sort_order` | `INTEGER DEFAULT 0` | :1527 |

## 2. Идемпотентные засевы и миграции данных

| Функция | Вызывается из main.py | Назначение (первая строка docstring) | db.py |
|---|---|---|---|
| `backfill_rank_statuses` | — | Разово выдать статусы по текущим званиям всех пилотов (войска и админ-звания). | :7032 |
| `ensure_achievements` | ✅ | Идемпотентно засевает награды-уровни достижений и синхронизирует их. | :15485 |
| `ensure_base_status` | — | Базовый статус «Турист» для каждого нового игрока. | :7415 |
| `ensure_base_statuses` | — | Создаёт базовые статусы иерархии, если их нет. | :7370 |
| `ensure_berry_candy_recipe` | — | Рецепт «Леденец из ягод»: черника + малина + сахар. Создаётся скрытым: | :11437 |
| `ensure_clan_building` | — | — | :17669 |
| `ensure_clan_cape_item` | — | Клановая накидка: экипировка слота «Клановая накидка». Продаётся в клановой | :11419 |
| `ensure_duel_items` | ✅ | Товары Дома Дуэлей: дуэльные перчатки (отдельный слот) и клубная карта. | :12921 |
| `ensure_dungeon_enemy_drops` | ✅ | Синхронизирует врагов существующего данжа с DEFAULT_DUNGEON (дропы, HP, награды, | :14921 |
| `ensure_dungeon_reservoir_items` | ✅ | Идемпотентно добавляет предметы водохранилища подземелья (v0.12.0). | :14844 |
| `ensure_dungeon_shop_items` | ✅ | Идемпотентно добавляет предметы данжа (зелье в магазин, трофеи) — для существующих БД. | :14451 |
| `ensure_fire_mushroom_pool` | — | Огненный гриб — на прогалину с весом 15; по 1 снимаем с пяти самых редких грибов. Один раз. | :11295 |
| `ensure_fire_tree_items` | — | Предметы пожертвования и талисмана: скрыты, без цены продажи, не на рынке. | :11228 |
| `ensure_firelab_enemies` | ✅ | Идемпотентно засевает врагов Огненного Лабиринта (4 обычных + босс). | :11542 |
| `ensure_firelab_items` | ✅ | Идемпотентно создаёт предметы Фазы 3 «Дней Пламенного Круговорота». | :11590 |
| `ensure_fishing_enemies` | ✅ | Идемпотентно засевает врагов рыбалки (мутировавший моллюск) из MOLLUSK_SEED. | :11864 |
| `ensure_forest_berry_items` | — | Ягоды (горсть) и шкура медведя: предметы-ресурсы вне магазина. Идемпотентно. | :11399 |
| `ensure_forest_berry_pool` | — | Таблица ягод поиска по зонам (как у грибов): шансы правит админ. Засев — один раз. | :11266 |
| `ensure_forest_enemies` | ✅ | Идемпотентно засевает врагов леса (кабан и Белый Волк Севера). | :11510 |
| `ensure_forest_items` | ✅ | Идемпотентно создаёт предметы леса (грибы, добыча кабана, жареные блюда, яд). | :10455 |
| `ensure_forest_mushrooms` | ✅ | Идемпотентно засевает пул грибов леса из FOREST_DEFAULTS. | :10628 |
| `ensure_forest_zones` | ✅ | Разовый перенос старого пула леса в зону поляны и засев пула опушки. | :10871 |
| `ensure_frost_location_blocks` | — | Добавляет «ледяную глыбу» в блокирующие состояния нужных мест (разово, идемпотентно). | :8384 |
| `ensure_item_rarity_unified` | ✅ | Идемпотентно применяет единую градацию редкости (v0.43.10). | :2320 |
| `ensure_kvp_award` | ✅ | — | :13180 |
| `ensure_kvp_items` | ✅ | Обеспечивает эксклюзивный предмет К.В.П. — «Сержантскую трость». | :12894 |
| `ensure_kvp_user` | — | Гарантирует наличие строки прогресса К.В.П. для игрока. | :13459 |
| `ensure_life_items` | ✅ | Идемпотентно добавляет предметы жилья, мебели, семян, ресурсов и продовольствия. | :14668 |
| `ensure_logging_enemies` | ✅ | Идемпотентно засевает врагов Лесозаготовки (Змея и Неясыть). | :10617 |
| `ensure_logging_items` | ✅ | Идемпотентно создаёт предметы Лесозаготовки (топор, бревна, дропы). | :10574 |
| `ensure_market_license_item` | ✅ | Идемпотентно добавляет «Торговую лицензию» в магазин. | :12444 |
| `ensure_mine_enemies` | ✅ | Идемпотентно засевает врагов копи (Летучая мышь) из MINE_BAT_SEED. | :10565 |
| `ensure_mine_items` | ✅ | Идемпотентно создаёт предметы Железной копи (кирка, руда, самоцветы). | :10533 |
| `ensure_mollusk_items` | ✅ | Идемпотентно создаёт предметы моллюска (из его добычи и готового блюда). | :11870 |
| `ensure_passport_item` | ✅ | Создаёт предмет «Паспорт Нордхайма» (категория «Документы»), если его нет. | :13253 |
| `ensure_player_housing` | — | Возвращает жильё игрока, создавая муниципальную квартиру для пилота при первом обращении. | :15066 |
| `ensure_rank_statuses_for_troops` | — | Выдать статус по текущему званию игрока (по войскам или админ-назначению). | :7020 |
| `ensure_recipe_shop_item` | — | Синхронизирует товар-рецепт «Рецепт: <name>» с рецептом (менеджер). | :15963 |
| `ensure_recipe_shop_items` | ✅ | Создаёт в магазине предметы-рецепты категории 'recipes'. | :17345 |
| `ensure_recipes` | ✅ | Идемпотентно засевает рецепты и синхронизирует уже существующие. | :15813 |
| `ensure_tourist_booklet` | ✅ | Создаёт предмет «Буклет туриста» и награду «Опытный турист», если их нет. | :13216 |
| `ensure_user_recipes_backfill` | ✅ | Разово открывает все рецепты существующим игрокам. | :17495 |
| `ensure_water_fish` | ✅ | Идемпотентно засевает water_fish из дефолтов. Правившие админом строки | :9965 |
| `migrate_legacy_junk` | ✅ | Переносит старые копии мусора (сапог, водоросли) из инвентаря в улов. | :9807 |
| `seed_default_items` | ✅ | Заполняет магазин базовым набором товаров, если он пуст и не было своих товаров. | :12617 |
| `seed_dungeon` | ✅ | — | :12772 |
| `seed_kvp` | ✅ | Создаёт тренировочный данж К.В.П. с врагами (Ефрейтор, Старший сержант), если его нет. | :12843 |
| `seed_locations` | — | Засеивает базовые локации города (Ратуша, Библиотека) как пример управляемого доступа. | :2108 |

## 3. Отдельные скрипты миграций

- `migrate_113.py` — Проверка миграций 0.19.0 на чистой БД: колонки polls, таблица rep_speeches.
- `migrate_113_old.py` — Миграция 0.19.0 поверх БД со старой схемой polls (без closes_at/is_archived).

