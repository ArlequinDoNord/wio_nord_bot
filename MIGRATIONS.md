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

Всего вызовов: **207**; таблиц: **30**.

| Таблица | Колонка | Тип / значение по умолчанию | db.py |
|---|---|---|---|
| `awards` | `achievement_key` | `TEXT DEFAULT NULL` | :1514 |
| `awards` | `achievement_level` | `INTEGER DEFAULT 0` | :1515 |
| `awards` | `bonus_attack` | `INTEGER DEFAULT 0` | :1493 |
| `awards` | `bonus_crit` | `INTEGER DEFAULT 0` | :1500 |
| `awards` | `bonus_defense` | `INTEGER DEFAULT 0` | :1494 |
| `awards` | `bonus_dodge` | `INTEGER DEFAULT 0` | :1495 |
| `awards` | `bonus_fishing` | `INTEGER DEFAULT 0` | :1496 |
| `awards` | `bonus_hp` | `INTEGER DEFAULT 0` | :1497 |
| `awards` | `bonus_json` | `TEXT DEFAULT '{}'` | :1516 |
| `awards` | `bonus_report_tax` | `INTEGER DEFAULT 0` | :1504 |
| `awards` | `bonus_shop_discount` | `INTEGER DEFAULT 0` | :1503 |
| `awards` | `image` | `TEXT` | :1492 |
| `awards` | `monthly_nm` | `INTEGER DEFAULT 0` | :1508 |
| `awards` | `reward_nm` | `INTEGER DEFAULT 0` | :1507 |
| `buildings` | `required_status` | `TEXT` | :1231 |
| `clan_buildings` | `building_photo_file_id` | `TEXT` | :1917 |
| `clan_members` | `role` | `TEXT NOT NULL DEFAULT 'member'` | :1233 |
| `clans` | `tree_amber_at` | `TEXT DEFAULT NULL` | :1563 |
| `dungeon_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1410 |
| `dungeon_enemies` | `admin_tuned` | `INTEGER DEFAULT 0` | :1448 |
| `dungeon_enemies` | `armor` | `INTEGER DEFAULT 0` | :1406 |
| `dungeon_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1695 |
| `dungeon_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1696 |
| `dungeon_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1408 |
| `dungeon_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1409 |
| `dungeon_enemies` | `damage_max` | `INTEGER DEFAULT 0` | :1405 |
| `dungeon_enemies` | `damage_min` | `INTEGER DEFAULT 0` | :1404 |
| `dungeon_enemies` | `description` | `TEXT` | :1402 |
| `dungeon_enemies` | `dodge` | `INTEGER DEFAULT 0` | :1403 |
| `dungeon_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1407 |
| `dungeon_enemies` | `drops` | `TEXT DEFAULT '[]'` | :1398 |
| `dungeon_enemies` | `effect_resist` | `TEXT DEFAULT NULL` | :1445 |
| `dungeon_enemies` | `frostbite_chance` | `INTEGER DEFAULT 0` | :1697 |
| `dungeon_enemies` | `image` | `TEXT` | :1399 |
| `dungeon_enemies` | `poison_chance` | `INTEGER DEFAULT 0` | :1400 |
| `dungeon_enemies` | `poison_dmg` | `INTEGER DEFAULT 0` | :1401 |
| `dungeons` | `is_training` | `INTEGER DEFAULT 0` | :1685 |
| `dungeons` | `photo_dawn` | `TEXT` | :1461 |
| `dungeons` | `photo_day` | `TEXT` | :1462 |
| `dungeons` | `photo_night` | `TEXT` | :1464 |
| `dungeons` | `photo_rope` | `TEXT` | :1467 |
| `dungeons` | `photo_sunset` | `TEXT` | :1463 |
| `dungeons` | `photo_water` | `TEXT` | :1466 |
| `dungeons` | `rooms_map` | `TEXT` | :1702 |
| `fire_lab_sessions` | `boss_encounters` | `INTEGER DEFAULT 0` | :1924 |
| `fire_lab_sessions` | `effects_json` | `TEXT DEFAULT NULL` | :1923 |
| `fire_lab_sessions` | `enemy_json` | `TEXT DEFAULT NULL` | :1922 |
| `fire_lab_sessions` | `fish_used` | `INTEGER DEFAULT 0` | :1925 |
| `fire_lab_sessions` | `last_active_at` | `TIMESTAMP` | :1931 |
| `fire_lab_sessions` | `tree_open` | `INTEGER DEFAULT 0` | :1929 |
| `fire_lab_sessions` | `well_open` | `INTEGER DEFAULT 0` | :1927 |
| `firelab_enemies` | `armor` | `INTEGER DEFAULT 0` | :1921 |
| `firelab_enemies` | `on_hit_effects` | `TEXT DEFAULT NULL` | :1920 |
| `fish_catches` | `expires_at` | `TIMESTAMP` | :1553 |
| `fish_catches` | `kind` | `TEXT DEFAULT 'fish'` | :1708 |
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
| `forest_mushrooms` | `zone` | `TEXT DEFAULT 'clearing'` | :1605 |
| `housing_slots` | `embedded` | `INTEGER DEFAULT 0` | :1636 |
| `inventory` | `expires_at` | `TIMESTAMP` | :1548 |
| `inventory` | `plant_data` | `TEXT` | :1550 |
| `inventory` | `shop_qty` | `INTEGER DEFAULT 0` | :1744 |
| `items` | `armor` | `INTEGER DEFAULT 0` | :1264 |
| `items` | `crit_chance` | `INTEGER DEFAULT 0` | :1267 |
| `items` | `crit_mult` | `REAL DEFAULT 0` | :1268 |
| `items` | `cure_frostbite` | `INTEGER DEFAULT 0` | :1699 |
| `items` | `cure_poison` | `INTEGER DEFAULT 0` | :1449 |
| `items` | `damage` | `INTEGER DEFAULT 0` | :1396 |
| `items` | `dodge_bonus` | `INTEGER DEFAULT 0` | :1732 |
| `items` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1736 |
| `items` | `drink_effect` | `TEXT DEFAULT NULL` | :1536 |
| `items` | `equip_slot` | `TEXT` | :1270 |
| `items` | `heal` | `INTEGER DEFAULT 0` | :1397 |
| `items` | `heal_bonus_pct` | `INTEGER DEFAULT 0` | :1731 |
| `items` | `housing_slots` | `INTEGER` | :1863 |
| `items` | `housing_type` | `TEXT` | :1862 |
| `items` | `loot_only` | `INTEGER DEFAULT 0` | :1868 |
| `items` | `market_ok` | `INTEGER DEFAULT 0` | :1705 |
| `items` | `plant_name` | `TEXT` | :1715 |
| `items` | `regen` | `INTEGER DEFAULT 0` | :1459 |
| `items` | `regen_turns` | `INTEGER DEFAULT 0` | :1735 |
| `items` | `required_status` | `TEXT` | :1230 |
| `items` | `restock_enabled` | `INTEGER DEFAULT 0` | :1739 |
| `items` | `restock_target` | `INTEGER DEFAULT 0` | :1740 |
| `items` | `shop_limit` | `INTEGER DEFAULT 0` | :1743 |
| `items` | `weapon_effect` | `TEXT` | :1726 |
| `items` | `weapon_effect_chance` | `INTEGER DEFAULT 0` | :1727 |
| `items` | `weapon_effect_dmg` | `INTEGER DEFAULT 0` | :1728 |
| `locations` | `clearing_photo` | `TEXT DEFAULT NULL` | :1591 |
| `locations` | `fire_photo` | `TEXT DEFAULT NULL` | :1589 |
| `locations` | `glade_photo` | `TEXT DEFAULT NULL` | :1590 |
| `locations` | `logging_photo` | `TEXT DEFAULT NULL` | :1600 |
| `locations` | `mine_level_photo` | `TEXT DEFAULT NULL` | :1594 |
| `locations` | `photo_dawn` | `TEXT` | :1451 |
| `locations` | `photo_day` | `TEXT` | :1452 |
| `locations` | `photo_night` | `TEXT` | :1454 |
| `locations` | `photo_sunset` | `TEXT` | :1453 |
| `locations` | `preview_photo` | `TEXT` | :1450 |
| `locations` | `season_photos` | `TEXT DEFAULT NULL` | :1586 |
| `locations` | `storage_photo` | `TEXT DEFAULT NULL` | :1596 |
| `locations` | `visits` | `INTEGER DEFAULT 0` | :1456 |
| `logging_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1436 |
| `logging_enemies` | `armor` | `INTEGER DEFAULT 0` | :1432 |
| `logging_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1434 |
| `logging_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1435 |
| `logging_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1433 |
| `market_fish` | `base_price` | `INTEGER DEFAULT 0` | :1688 |
| `market_items` | `qty` | `INTEGER DEFAULT 1` | :1691 |
| `mine_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1427 |
| `mine_enemies` | `armor` | `INTEGER DEFAULT 0` | :1423 |
| `mine_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1428 |
| `mine_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1429 |
| `mine_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1425 |
| `mine_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1426 |
| `mine_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1424 |
| `nii_reports` | `photo2_file_id` | `TEXT DEFAULT NULL` | :1518 |
| `player_dungeon_run` | `loot_nm` | `INTEGER DEFAULT 0` | :1383 |
| `player_dungeon_run` | `started_at` | `TIMESTAMP DEFAULT CURRENT_TIMESTAMP` | :1384 |
| `player_housing` | `expansions_installed` | `INTEGER DEFAULT 0` | :1638 |
| `player_housing` | `housing_label` | `TEXT` | :1864 |
| `player_housing` | `housing_slots` | `INTEGER` | :1865 |
| `player_housing` | `tax_last_check` | `TEXT DEFAULT NULL` | :1689 |
| `player_housing` | `tax_unpaid_months` | `INTEGER DEFAULT 0` | :1690 |
| `polls` | `archived_day` | `TEXT DEFAULT ''` | :1654 |
| `polls` | `closed_at` | `TIMESTAMP` | :1546 |
| `polls` | `closed_by` | `INTEGER` | :1545 |
| `polls` | `closes_at` | `TIMESTAMP` | :1643 |
| `polls` | `is_archived` | `INTEGER DEFAULT 0` | :1653 |
| `reports` | `credited_troops` | `INTEGER` | :1275 |
| `reports` | `paid` | `INTEGER DEFAULT 0` | :1282 |
| `reports` | `reject_reason` | `TEXT` | :1288 |
| `reports` | `reviewed_at` | `TEXT` | :1292 |
| `reports` | `reviewed_by_name` | `TEXT` | :1289 |
| `reports` | `total_troops` | `INTEGER DEFAULT 0` | :1273 |
| `statuses` | `sort_order` | `INTEGER DEFAULT 0` | :1232 |
| `users` | `about` | `TEXT DEFAULT ''` | :1258 |
| `users` | `alcohol_strong_used_day` | `TEXT DEFAULT NULL` | :1540 |
| `users` | `alcohol_strong_used_today` | `INTEGER DEFAULT 0` | :1539 |
| `users` | `alcohol_weak_used_day` | `TEXT DEFAULT NULL` | :1538 |
| `users` | `alcohol_weak_used_today` | `INTEGER DEFAULT 0` | :1537 |
| `users` | `ap_recovery_day` | `TEXT DEFAULT NULL` | :1532 |
| `users` | `ap_restored_day` | `TEXT DEFAULT NULL` | :1387 |
| `users` | `ap_restored_today` | `INTEGER DEFAULT 0` | :1388 |
| `users` | `beer_used_day` | `TEXT DEFAULT NULL` | :1535 |
| `users` | `beer_used_today` | `INTEGER DEFAULT 0` | :1534 |
| `users` | `callsign` | `TEXT` | :1474 |
| `users` | `callsign_free_used` | `INTEGER DEFAULT 0` | :1687 |
| `users` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1759 |
| `users` | `dodge_buff_until` | `TEXT DEFAULT NULL` | :1758 |
| `users` | `duel_losses` | `INTEGER DEFAULT 0` | :1392 |
| `users` | `duel_rating` | `INTEGER DEFAULT 0` | :1390 |
| `users` | `duel_wins` | `INTEGER DEFAULT 0` | :1391 |
| `users` | `equipment` | `TEXT DEFAULT '{}'` | :1259 |
| `users` | `fish_sold_day` | `TEXT DEFAULT NULL` | :1567 |
| `users` | `fish_sold_today` | `INTEGER DEFAULT 0` | :1568 |
| `users` | `fishing_bait` | `TEXT DEFAULT ''` | :1472 |
| `users` | `forest_attempts_since_boar` | `INTEGER DEFAULT 0` | :1570 |
| `users` | `forest_attempts_since_wolf` | `INTEGER DEFAULT 0` | :1572 |
| `users` | `forest_sold_day` | `TEXT DEFAULT NULL` | :1582 |
| `users` | `forest_sold_today` | `INTEGER DEFAULT 0` | :1583 |
| `users` | `fountain_used_day` | `TEXT DEFAULT NULL` | :1555 |
| `users` | `fountain_used_today` | `INTEGER DEFAULT 0` | :1556 |
| `users` | `frost_day` | `TEXT` | :1477 |
| `users` | `frost_hits` | `INTEGER DEFAULT 0` | :1476 |
| `users` | `gender` | `TEXT` | :1475 |
| `users` | `lang` | `TEXT DEFAULT 'ru'` | :1236 |
| `users` | `lantern_amber_at` | `TEXT DEFAULT NULL` | :1561 |
| `users` | `lantern_medit_day` | `TEXT DEFAULT NULL` | :1560 |
| `users` | `last_active` | `REAL DEFAULT 0` | :1395 |
| `users` | `last_salary_date` | `TIMESTAMP` | :1262 |
| `users` | `legioner` | `INTEGER DEFAULT 0` | :1805 |
| `users` | `logging_attempts_since_owl` | `INTEGER DEFAULT 0` | :1579 |
| `users` | `logging_attempts_since_snake` | `INTEGER DEFAULT 0` | :1578 |
| `users` | `market_license_expires` | `TEXT DEFAULT NULL` | :1686 |
| `users` | `mine_attempts_since_bat` | `INTEGER DEFAULT 0` | :1575 |
| `users` | `notify_enabled` | `INTEGER DEFAULT 1` | :1256 |
| `users` | `profile_public` | `INTEGER DEFAULT 1` | :1257 |
| `users` | `promoted_rank` | `TEXT` | :1235 |
| `users` | `salary` | `INTEGER DEFAULT 0` | :1260 |
| `users` | `salary_debt` | `INTEGER DEFAULT 0` | :1263 |
| `users` | `salary_period_days` | `INTEGER DEFAULT 7` | :1261 |
| `users` | `seaweed_used_day` | `TEXT DEFAULT NULL` | :1529 |
| `users` | `seaweed_used_today` | `INTEGER DEFAULT 0` | :1528 |
| `users` | `shower_used_day` | `TEXT DEFAULT NULL` | :1558 |
| `users` | `shower_used_today` | `INTEGER DEFAULT 0` | :1565 |
| `users` | `snow_misses` | `INTEGER DEFAULT 0` | :1478 |
| `users` | `special_blocked_until` | `TEXT DEFAULT NULL` | :1543 |
| `users` | `special_fails_today` | `INTEGER DEFAULT 0` | :1542 |
| `users` | `wing` | `TEXT` | :1802 |
| `users` | `xp_balance` | `INTEGER DEFAULT 0` | :1240 |
| `water_fish` | `excluded` | `INTEGER DEFAULT 0` | :1470 |
| `water_fish` | `kind` | `TEXT DEFAULT 'fish'` | :1709 |
| `water_fish` | `super_rare` | `INTEGER DEFAULT 0` | :1712 |
| `wings` | `abbr` | `TEXT DEFAULT ''` | :1522 |
| `wings` | `callsign` | `TEXT DEFAULT ''` | :1524 |
| `wings` | `emoji` | `TEXT DEFAULT ''` | :1525 |
| `wings` | `name` | `TEXT DEFAULT ''` | :1523 |
| `wings` | `num` | `TEXT DEFAULT ''` | :1521 |
| `wings` | `sort_order` | `INTEGER DEFAULT 0` | :1526 |

## 2. Идемпотентные засевы и миграции данных

| Функция | Вызывается из main.py | Назначение (первая строка docstring) | db.py |
|---|---|---|---|
| `backfill_rank_statuses` | — | Разово выдать статусы по текущим званиям всех пилотов (войска и админ-звания). | :7007 |
| `ensure_achievements` | ✅ | Идемпотентно засевает награды-уровни достижений и синхронизирует их. | :15416 |
| `ensure_base_status` | — | Базовый статус «Турист» для каждого нового игрока. | :7390 |
| `ensure_base_statuses` | — | Создаёт базовые статусы иерархии, если их нет. | :7345 |
| `ensure_berry_candy_recipe` | — | Рецепт «Леденец из ягод»: черника + малина + сахар. Создаётся скрытым: | :11369 |
| `ensure_clan_building` | — | — | :17557 |
| `ensure_clan_cape_item` | — | Клановая накидка: экипировка слота «Клановая накидка». Продаётся в клановой | :11351 |
| `ensure_duel_items` | ✅ | Товары Дома Дуэлей: дуэльные перчатки (отдельный слот) и клубная карта. | :12853 |
| `ensure_dungeon_enemy_drops` | ✅ | Синхронизирует врагов существующего данжа с DEFAULT_DUNGEON (дропы, HP, награды, | :14852 |
| `ensure_dungeon_reservoir_items` | ✅ | Идемпотентно добавляет предметы водохранилища подземелья (v0.12.0). | :14775 |
| `ensure_dungeon_shop_items` | ✅ | Идемпотентно добавляет предметы данжа (зелье в магазин, трофеи) — для существующих БД. | :14383 |
| `ensure_fire_mushroom_pool` | — | Огненный гриб — на прогалину с весом 15; по 1 снимаем с пяти самых редких грибов. Один раз. | :11227 |
| `ensure_fire_tree_items` | — | Предметы пожертвования и талисмана: скрыты, без цены продажи, не на рынке. | :11160 |
| `ensure_firelab_enemies` | ✅ | Идемпотентно засевает врагов Огненного Лабиринта (4 обычных + босс). | :11474 |
| `ensure_firelab_items` | ✅ | Идемпотентно создаёт предметы Фазы 3 «Дней Пламенного Круговорота». | :11522 |
| `ensure_fishing_enemies` | ✅ | Идемпотентно засевает врагов рыбалки (мутировавший моллюск) из MOLLUSK_SEED. | :11796 |
| `ensure_forest_berry_items` | — | Ягоды (горсть) и шкура медведя: предметы-ресурсы вне магазина. Идемпотентно. | :11331 |
| `ensure_forest_berry_pool` | — | Таблица ягод поиска по зонам (как у грибов): шансы правит админ. Засев — один раз. | :11198 |
| `ensure_forest_enemies` | ✅ | Идемпотентно засевает врагов леса (кабан и Белый Волк Севера). | :11442 |
| `ensure_forest_items` | ✅ | Идемпотентно создаёт предметы леса (грибы, добыча кабана, жареные блюда, яд). | :10387 |
| `ensure_forest_mushrooms` | ✅ | Идемпотентно засевает пул грибов леса из FOREST_DEFAULTS. | :10560 |
| `ensure_forest_zones` | ✅ | Разовый перенос старого пула леса в зону поляны и засев пула опушки. | :10803 |
| `ensure_frost_location_blocks` | — | Добавляет «ледяную глыбу» в блокирующие состояния нужных мест (разово, идемпотентно). | :8359 |
| `ensure_item_rarity_unified` | ✅ | Идемпотентно применяет единую градацию редкости (v0.43.10). | :2315 |
| `ensure_kvp_award` | ✅ | — | :13112 |
| `ensure_kvp_items` | ✅ | Обеспечивает эксклюзивный предмет К.В.П. — «Сержантскую трость». | :12826 |
| `ensure_kvp_user` | — | Гарантирует наличие строки прогресса К.В.П. для игрока. | :13391 |
| `ensure_life_items` | ✅ | Идемпотентно добавляет предметы жилья, мебели, семян, ресурсов и продовольствия. | :14599 |
| `ensure_logging_enemies` | ✅ | Идемпотентно засевает врагов Лесозаготовки (Змея и Неясыть). | :10549 |
| `ensure_logging_items` | ✅ | Идемпотентно создаёт предметы Лесозаготовки (топор, бревна, дропы). | :10506 |
| `ensure_market_license_item` | ✅ | Идемпотентно добавляет «Торговую лицензию» в магазин. | :12376 |
| `ensure_mine_enemies` | ✅ | Идемпотентно засевает врагов копи (Летучая мышь) из MINE_BAT_SEED. | :10497 |
| `ensure_mine_items` | ✅ | Идемпотентно создаёт предметы Железной копи (кирка, руда, самоцветы). | :10465 |
| `ensure_mollusk_items` | ✅ | Идемпотентно создаёт предметы моллюска (из его добычи и готового блюда). | :11802 |
| `ensure_passport_item` | ✅ | Создаёт предмет «Паспорт Нордхайма» (категория «Документы»), если его нет. | :13185 |
| `ensure_player_housing` | — | Возвращает жильё игрока, создавая муниципальную квартиру для пилота при первом обращении. | :14997 |
| `ensure_rank_statuses_for_troops` | — | Выдать статус по текущему званию игрока (по войскам или админ-назначению). | :6995 |
| `ensure_recipe_shop_item` | — | Синхронизирует товар-рецепт «Рецепт: <name>» с рецептом (менеджер). | :15851 |
| `ensure_recipe_shop_items` | ✅ | Создаёт в магазине предметы-рецепты категории 'recipes'. | :17233 |
| `ensure_recipes` | ✅ | Идемпотентно засевает рецепты и синхронизирует уже существующие. | :15701 |
| `ensure_tourist_booklet` | ✅ | Создаёт предмет «Буклет туриста» и награду «Опытный турист», если их нет. | :13148 |
| `ensure_user_recipes_backfill` | ✅ | Разово открывает все рецепты существующим игрокам. | :17383 |
| `ensure_water_fish` | ✅ | Идемпотентно засевает water_fish из дефолтов. Правившие админом строки | :9897 |
| `migrate_legacy_junk` | ✅ | Переносит старые копии мусора (сапог, водоросли) из инвентаря в улов. | :9739 |
| `seed_default_items` | ✅ | Заполняет магазин базовым набором товаров, если он пуст и не было своих товаров. | :12549 |
| `seed_dungeon` | ✅ | — | :12704 |
| `seed_kvp` | ✅ | Создаёт тренировочный данж К.В.П. с врагами (Ефрейтор, Старший сержант), если его нет. | :12775 |
| `seed_locations` | — | Засеивает базовые локации города (Ратуша, Библиотека) как пример управляемого доступа. | :2107 |

## 3. Отдельные скрипты миграций

- `migrate_113.py` — Проверка миграций 0.19.0 на чистой БД: колонки polls, таблица rep_speeches.
- `migrate_113_old.py` — Миграция 0.19.0 поверх БД со старой схемой polls (без closes_at/is_archived).

