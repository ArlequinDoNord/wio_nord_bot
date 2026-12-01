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

Всего вызовов: **206**; таблиц: **30**.

| Таблица | Колонка | Тип / значение по умолчанию | db.py |
|---|---|---|---|
| `awards` | `achievement_key` | `TEXT DEFAULT NULL` | :1506 |
| `awards` | `achievement_level` | `INTEGER DEFAULT 0` | :1507 |
| `awards` | `bonus_attack` | `INTEGER DEFAULT 0` | :1485 |
| `awards` | `bonus_crit` | `INTEGER DEFAULT 0` | :1492 |
| `awards` | `bonus_defense` | `INTEGER DEFAULT 0` | :1486 |
| `awards` | `bonus_dodge` | `INTEGER DEFAULT 0` | :1487 |
| `awards` | `bonus_fishing` | `INTEGER DEFAULT 0` | :1488 |
| `awards` | `bonus_hp` | `INTEGER DEFAULT 0` | :1489 |
| `awards` | `bonus_json` | `TEXT DEFAULT '{}'` | :1508 |
| `awards` | `bonus_report_tax` | `INTEGER DEFAULT 0` | :1496 |
| `awards` | `bonus_shop_discount` | `INTEGER DEFAULT 0` | :1495 |
| `awards` | `image` | `TEXT` | :1484 |
| `awards` | `monthly_nm` | `INTEGER DEFAULT 0` | :1500 |
| `awards` | `reward_nm` | `INTEGER DEFAULT 0` | :1499 |
| `buildings` | `required_status` | `TEXT` | :1224 |
| `clan_buildings` | `building_photo_file_id` | `TEXT` | :1909 |
| `clan_members` | `role` | `TEXT NOT NULL DEFAULT 'member'` | :1226 |
| `clans` | `tree_amber_at` | `TEXT DEFAULT NULL` | :1555 |
| `dungeon_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1403 |
| `dungeon_enemies` | `admin_tuned` | `INTEGER DEFAULT 0` | :1441 |
| `dungeon_enemies` | `armor` | `INTEGER DEFAULT 0` | :1399 |
| `dungeon_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1687 |
| `dungeon_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1688 |
| `dungeon_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1401 |
| `dungeon_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1402 |
| `dungeon_enemies` | `damage_max` | `INTEGER DEFAULT 0` | :1398 |
| `dungeon_enemies` | `damage_min` | `INTEGER DEFAULT 0` | :1397 |
| `dungeon_enemies` | `description` | `TEXT` | :1395 |
| `dungeon_enemies` | `dodge` | `INTEGER DEFAULT 0` | :1396 |
| `dungeon_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1400 |
| `dungeon_enemies` | `drops` | `TEXT DEFAULT '[]'` | :1391 |
| `dungeon_enemies` | `effect_resist` | `TEXT DEFAULT NULL` | :1438 |
| `dungeon_enemies` | `frostbite_chance` | `INTEGER DEFAULT 0` | :1689 |
| `dungeon_enemies` | `image` | `TEXT` | :1392 |
| `dungeon_enemies` | `poison_chance` | `INTEGER DEFAULT 0` | :1393 |
| `dungeon_enemies` | `poison_dmg` | `INTEGER DEFAULT 0` | :1394 |
| `dungeons` | `is_training` | `INTEGER DEFAULT 0` | :1677 |
| `dungeons` | `photo_dawn` | `TEXT` | :1454 |
| `dungeons` | `photo_day` | `TEXT` | :1455 |
| `dungeons` | `photo_night` | `TEXT` | :1457 |
| `dungeons` | `photo_rope` | `TEXT` | :1460 |
| `dungeons` | `photo_sunset` | `TEXT` | :1456 |
| `dungeons` | `photo_water` | `TEXT` | :1459 |
| `dungeons` | `rooms_map` | `TEXT` | :1694 |
| `fire_lab_sessions` | `boss_encounters` | `INTEGER DEFAULT 0` | :1916 |
| `fire_lab_sessions` | `effects_json` | `TEXT DEFAULT NULL` | :1915 |
| `fire_lab_sessions` | `enemy_json` | `TEXT DEFAULT NULL` | :1914 |
| `fire_lab_sessions` | `fish_used` | `INTEGER DEFAULT 0` | :1917 |
| `fire_lab_sessions` | `last_active_at` | `TIMESTAMP` | :1923 |
| `fire_lab_sessions` | `tree_open` | `INTEGER DEFAULT 0` | :1921 |
| `fire_lab_sessions` | `well_open` | `INTEGER DEFAULT 0` | :1919 |
| `firelab_enemies` | `armor` | `INTEGER DEFAULT 0` | :1913 |
| `firelab_enemies` | `on_hit_effects` | `TEXT DEFAULT NULL` | :1912 |
| `fish_catches` | `expires_at` | `TIMESTAMP` | :1545 |
| `fish_catches` | `kind` | `TEXT DEFAULT 'fish'` | :1700 |
| `fishing_enemies` | `armor` | `INTEGER DEFAULT 0` | :1414 |
| `fishing_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1412 |
| `fishing_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1413 |
| `forest_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1408 |
| `forest_enemies` | `armor` | `INTEGER DEFAULT 0` | :1404 |
| `forest_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1410 |
| `forest_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1411 |
| `forest_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1406 |
| `forest_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1407 |
| `forest_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1405 |
| `forest_mushrooms` | `zone` | `TEXT DEFAULT 'clearing'` | :1597 |
| `housing_slots` | `embedded` | `INTEGER DEFAULT 0` | :1628 |
| `inventory` | `expires_at` | `TIMESTAMP` | :1540 |
| `inventory` | `plant_data` | `TEXT` | :1542 |
| `inventory` | `shop_qty` | `INTEGER DEFAULT 0` | :1736 |
| `items` | `armor` | `INTEGER DEFAULT 0` | :1257 |
| `items` | `crit_chance` | `INTEGER DEFAULT 0` | :1260 |
| `items` | `crit_mult` | `REAL DEFAULT 0` | :1261 |
| `items` | `cure_frostbite` | `INTEGER DEFAULT 0` | :1691 |
| `items` | `cure_poison` | `INTEGER DEFAULT 0` | :1442 |
| `items` | `damage` | `INTEGER DEFAULT 0` | :1389 |
| `items` | `dodge_bonus` | `INTEGER DEFAULT 0` | :1724 |
| `items` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1728 |
| `items` | `drink_effect` | `TEXT DEFAULT NULL` | :1528 |
| `items` | `equip_slot` | `TEXT` | :1263 |
| `items` | `heal` | `INTEGER DEFAULT 0` | :1390 |
| `items` | `heal_bonus_pct` | `INTEGER DEFAULT 0` | :1723 |
| `items` | `housing_slots` | `INTEGER` | :1855 |
| `items` | `housing_type` | `TEXT` | :1854 |
| `items` | `loot_only` | `INTEGER DEFAULT 0` | :1860 |
| `items` | `market_ok` | `INTEGER DEFAULT 0` | :1697 |
| `items` | `plant_name` | `TEXT` | :1707 |
| `items` | `regen` | `INTEGER DEFAULT 0` | :1452 |
| `items` | `regen_turns` | `INTEGER DEFAULT 0` | :1727 |
| `items` | `required_status` | `TEXT` | :1223 |
| `items` | `restock_enabled` | `INTEGER DEFAULT 0` | :1731 |
| `items` | `restock_target` | `INTEGER DEFAULT 0` | :1732 |
| `items` | `shop_limit` | `INTEGER DEFAULT 0` | :1735 |
| `items` | `weapon_effect` | `TEXT` | :1718 |
| `items` | `weapon_effect_chance` | `INTEGER DEFAULT 0` | :1719 |
| `items` | `weapon_effect_dmg` | `INTEGER DEFAULT 0` | :1720 |
| `locations` | `clearing_photo` | `TEXT DEFAULT NULL` | :1583 |
| `locations` | `fire_photo` | `TEXT DEFAULT NULL` | :1581 |
| `locations` | `glade_photo` | `TEXT DEFAULT NULL` | :1582 |
| `locations` | `logging_photo` | `TEXT DEFAULT NULL` | :1592 |
| `locations` | `mine_level_photo` | `TEXT DEFAULT NULL` | :1586 |
| `locations` | `photo_dawn` | `TEXT` | :1444 |
| `locations` | `photo_day` | `TEXT` | :1445 |
| `locations` | `photo_night` | `TEXT` | :1447 |
| `locations` | `photo_sunset` | `TEXT` | :1446 |
| `locations` | `preview_photo` | `TEXT` | :1443 |
| `locations` | `season_photos` | `TEXT DEFAULT NULL` | :1578 |
| `locations` | `storage_photo` | `TEXT DEFAULT NULL` | :1588 |
| `locations` | `visits` | `INTEGER DEFAULT 0` | :1449 |
| `logging_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1429 |
| `logging_enemies` | `armor` | `INTEGER DEFAULT 0` | :1425 |
| `logging_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1427 |
| `logging_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1428 |
| `logging_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1426 |
| `market_fish` | `base_price` | `INTEGER DEFAULT 0` | :1680 |
| `market_items` | `qty` | `INTEGER DEFAULT 1` | :1683 |
| `mine_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1420 |
| `mine_enemies` | `armor` | `INTEGER DEFAULT 0` | :1416 |
| `mine_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1421 |
| `mine_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1422 |
| `mine_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1418 |
| `mine_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1419 |
| `mine_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1417 |
| `nii_reports` | `photo2_file_id` | `TEXT DEFAULT NULL` | :1510 |
| `player_dungeon_run` | `loot_nm` | `INTEGER DEFAULT 0` | :1376 |
| `player_dungeon_run` | `started_at` | `TIMESTAMP DEFAULT CURRENT_TIMESTAMP` | :1377 |
| `player_housing` | `expansions_installed` | `INTEGER DEFAULT 0` | :1630 |
| `player_housing` | `housing_label` | `TEXT` | :1856 |
| `player_housing` | `housing_slots` | `INTEGER` | :1857 |
| `player_housing` | `tax_last_check` | `TEXT DEFAULT NULL` | :1681 |
| `player_housing` | `tax_unpaid_months` | `INTEGER DEFAULT 0` | :1682 |
| `polls` | `archived_day` | `TEXT DEFAULT ''` | :1646 |
| `polls` | `closed_at` | `TIMESTAMP` | :1538 |
| `polls` | `closed_by` | `INTEGER` | :1537 |
| `polls` | `closes_at` | `TIMESTAMP` | :1635 |
| `polls` | `is_archived` | `INTEGER DEFAULT 0` | :1645 |
| `reports` | `credited_troops` | `INTEGER` | :1268 |
| `reports` | `paid` | `INTEGER DEFAULT 0` | :1275 |
| `reports` | `reject_reason` | `TEXT` | :1281 |
| `reports` | `reviewed_at` | `TEXT` | :1285 |
| `reports` | `reviewed_by_name` | `TEXT` | :1282 |
| `reports` | `total_troops` | `INTEGER DEFAULT 0` | :1266 |
| `statuses` | `sort_order` | `INTEGER DEFAULT 0` | :1225 |
| `users` | `about` | `TEXT DEFAULT ''` | :1251 |
| `users` | `alcohol_strong_used_day` | `TEXT DEFAULT NULL` | :1532 |
| `users` | `alcohol_strong_used_today` | `INTEGER DEFAULT 0` | :1531 |
| `users` | `alcohol_weak_used_day` | `TEXT DEFAULT NULL` | :1530 |
| `users` | `alcohol_weak_used_today` | `INTEGER DEFAULT 0` | :1529 |
| `users` | `ap_recovery_day` | `TEXT DEFAULT NULL` | :1524 |
| `users` | `ap_restored_day` | `TEXT DEFAULT NULL` | :1380 |
| `users` | `ap_restored_today` | `INTEGER DEFAULT 0` | :1381 |
| `users` | `beer_used_day` | `TEXT DEFAULT NULL` | :1527 |
| `users` | `beer_used_today` | `INTEGER DEFAULT 0` | :1526 |
| `users` | `callsign` | `TEXT` | :1467 |
| `users` | `callsign_free_used` | `INTEGER DEFAULT 0` | :1679 |
| `users` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1751 |
| `users` | `dodge_buff_until` | `TEXT DEFAULT NULL` | :1750 |
| `users` | `duel_losses` | `INTEGER DEFAULT 0` | :1385 |
| `users` | `duel_rating` | `INTEGER DEFAULT 0` | :1383 |
| `users` | `duel_wins` | `INTEGER DEFAULT 0` | :1384 |
| `users` | `equipment` | `TEXT DEFAULT '{}'` | :1252 |
| `users` | `fish_sold_day` | `TEXT DEFAULT NULL` | :1559 |
| `users` | `fish_sold_today` | `INTEGER DEFAULT 0` | :1560 |
| `users` | `fishing_bait` | `TEXT DEFAULT ''` | :1465 |
| `users` | `forest_attempts_since_boar` | `INTEGER DEFAULT 0` | :1562 |
| `users` | `forest_attempts_since_wolf` | `INTEGER DEFAULT 0` | :1564 |
| `users` | `forest_sold_day` | `TEXT DEFAULT NULL` | :1574 |
| `users` | `forest_sold_today` | `INTEGER DEFAULT 0` | :1575 |
| `users` | `fountain_used_day` | `TEXT DEFAULT NULL` | :1547 |
| `users` | `fountain_used_today` | `INTEGER DEFAULT 0` | :1548 |
| `users` | `frost_day` | `TEXT` | :1470 |
| `users` | `frost_hits` | `INTEGER DEFAULT 0` | :1469 |
| `users` | `gender` | `TEXT` | :1468 |
| `users` | `lang` | `TEXT DEFAULT 'ru'` | :1229 |
| `users` | `lantern_amber_at` | `TEXT DEFAULT NULL` | :1553 |
| `users` | `lantern_medit_day` | `TEXT DEFAULT NULL` | :1552 |
| `users` | `last_active` | `REAL DEFAULT 0` | :1388 |
| `users` | `last_salary_date` | `TIMESTAMP` | :1255 |
| `users` | `legioner` | `INTEGER DEFAULT 0` | :1797 |
| `users` | `logging_attempts_since_owl` | `INTEGER DEFAULT 0` | :1571 |
| `users` | `logging_attempts_since_snake` | `INTEGER DEFAULT 0` | :1570 |
| `users` | `market_license_expires` | `TEXT DEFAULT NULL` | :1678 |
| `users` | `mine_attempts_since_bat` | `INTEGER DEFAULT 0` | :1567 |
| `users` | `notify_enabled` | `INTEGER DEFAULT 1` | :1249 |
| `users` | `profile_public` | `INTEGER DEFAULT 1` | :1250 |
| `users` | `promoted_rank` | `TEXT` | :1228 |
| `users` | `salary` | `INTEGER DEFAULT 0` | :1253 |
| `users` | `salary_debt` | `INTEGER DEFAULT 0` | :1256 |
| `users` | `salary_period_days` | `INTEGER DEFAULT 7` | :1254 |
| `users` | `seaweed_used_day` | `TEXT DEFAULT NULL` | :1521 |
| `users` | `seaweed_used_today` | `INTEGER DEFAULT 0` | :1520 |
| `users` | `shower_used_day` | `TEXT DEFAULT NULL` | :1550 |
| `users` | `shower_used_today` | `INTEGER DEFAULT 0` | :1557 |
| `users` | `special_blocked_until` | `TEXT DEFAULT NULL` | :1535 |
| `users` | `special_fails_today` | `INTEGER DEFAULT 0` | :1534 |
| `users` | `wing` | `TEXT` | :1794 |
| `users` | `xp_balance` | `INTEGER DEFAULT 0` | :1233 |
| `water_fish` | `excluded` | `INTEGER DEFAULT 0` | :1463 |
| `water_fish` | `kind` | `TEXT DEFAULT 'fish'` | :1701 |
| `water_fish` | `super_rare` | `INTEGER DEFAULT 0` | :1704 |
| `wings` | `abbr` | `TEXT DEFAULT ''` | :1514 |
| `wings` | `callsign` | `TEXT DEFAULT ''` | :1516 |
| `wings` | `emoji` | `TEXT DEFAULT ''` | :1517 |
| `wings` | `name` | `TEXT DEFAULT ''` | :1515 |
| `wings` | `num` | `TEXT DEFAULT ''` | :1513 |
| `wings` | `sort_order` | `INTEGER DEFAULT 0` | :1518 |

## 2. Идемпотентные засевы и миграции данных

| Функция | Вызывается из main.py | Назначение (первая строка docstring) | db.py |
|---|---|---|---|
| `backfill_rank_statuses` | — | Разово выдать статусы по текущим званиям всех пилотов (войска и админ-звания). | :6999 |
| `ensure_achievements` | ✅ | Идемпотентно засевает награды-уровни достижений и синхронизирует их. | :15288 |
| `ensure_base_status` | — | Базовый статус «Турист» для каждого нового игрока. | :7382 |
| `ensure_base_statuses` | — | Создаёт базовые статусы иерархии, если их нет. | :7337 |
| `ensure_berry_candy_recipe` | — | Рецепт «Леденец из ягод»: черника + малина + сахар. Создаётся скрытым: | :11241 |
| `ensure_clan_building` | — | — | :17429 |
| `ensure_clan_cape_item` | — | Клановая накидка: экипировка слота «Клановая накидка». Продаётся в клановой | :11223 |
| `ensure_duel_items` | ✅ | Товары Дома Дуэлей: дуэльные перчатки (отдельный слот) и клубная карта. | :12725 |
| `ensure_dungeon_enemy_drops` | ✅ | Синхронизирует врагов существующего данжа с DEFAULT_DUNGEON (дропы, HP, награды, | :14724 |
| `ensure_dungeon_reservoir_items` | ✅ | Идемпотентно добавляет предметы водохранилища подземелья (v0.12.0). | :14647 |
| `ensure_dungeon_shop_items` | ✅ | Идемпотентно добавляет предметы данжа (зелье в магазин, трофеи) — для существующих БД. | :14255 |
| `ensure_fire_mushroom_pool` | — | Огненный гриб — на прогалину с весом 15; по 1 снимаем с пяти самых редких грибов. Один раз. | :11099 |
| `ensure_fire_tree_items` | — | Предметы пожертвования и талисмана: скрыты, без цены продажи, не на рынке. | :11032 |
| `ensure_firelab_enemies` | ✅ | Идемпотентно засевает врагов Огненного Лабиринта (4 обычных + босс). | :11346 |
| `ensure_firelab_items` | ✅ | Идемпотентно создаёт предметы Фазы 3 «Дней Пламенного Круговорота». | :11394 |
| `ensure_fishing_enemies` | ✅ | Идемпотентно засевает врагов рыбалки (мутировавший моллюск) из MOLLUSK_SEED. | :11668 |
| `ensure_forest_berry_items` | — | Ягоды (горсть) и шкура медведя: предметы-ресурсы вне магазина. Идемпотентно. | :11203 |
| `ensure_forest_berry_pool` | — | Таблица ягод поиска по зонам (как у грибов): шансы правит админ. Засев — один раз. | :11070 |
| `ensure_forest_enemies` | ✅ | Идемпотентно засевает врагов леса (кабан и Белый Волк Севера). | :11314 |
| `ensure_forest_items` | ✅ | Идемпотентно создаёт предметы леса (грибы, добыча кабана, жареные блюда, яд). | :10259 |
| `ensure_forest_mushrooms` | ✅ | Идемпотентно засевает пул грибов леса из FOREST_DEFAULTS. | :10432 |
| `ensure_forest_zones` | ✅ | Разовый перенос старого пула леса в зону поляны и засев пула опушки. | :10675 |
| `ensure_frost_location_blocks` | — | Добавляет «ледяную глыбу» в блокирующие состояния нужных мест (разово, идемпотентно). | :8351 |
| `ensure_item_rarity_unified` | ✅ | Идемпотентно применяет единую градацию редкости (v0.43.10). | :2307 |
| `ensure_kvp_award` | ✅ | — | :12984 |
| `ensure_kvp_items` | ✅ | Обеспечивает эксклюзивный предмет К.В.П. — «Сержантскую трость». | :12698 |
| `ensure_kvp_user` | — | Гарантирует наличие строки прогресса К.В.П. для игрока. | :13263 |
| `ensure_life_items` | ✅ | Идемпотентно добавляет предметы жилья, мебели, семян, ресурсов и продовольствия. | :14471 |
| `ensure_logging_enemies` | ✅ | Идемпотентно засевает врагов Лесозаготовки (Змея и Неясыть). | :10421 |
| `ensure_logging_items` | ✅ | Идемпотентно создаёт предметы Лесозаготовки (топор, бревна, дропы). | :10378 |
| `ensure_market_license_item` | ✅ | Идемпотентно добавляет «Торговую лицензию» в магазин. | :12248 |
| `ensure_mine_enemies` | ✅ | Идемпотентно засевает врагов копи (Летучая мышь) из MINE_BAT_SEED. | :10369 |
| `ensure_mine_items` | ✅ | Идемпотентно создаёт предметы Железной копи (кирка, руда, самоцветы). | :10337 |
| `ensure_mollusk_items` | ✅ | Идемпотентно создаёт предметы моллюска (из его добычи и готового блюда). | :11674 |
| `ensure_passport_item` | ✅ | Создаёт предмет «Паспорт Нордхайма» (категория «Документы»), если его нет. | :13057 |
| `ensure_player_housing` | — | Возвращает жильё игрока, создавая муниципальную квартиру для пилота при первом обращении. | :14869 |
| `ensure_rank_statuses_for_troops` | — | Выдать статус по текущему званию игрока (по войскам или админ-назначению). | :6987 |
| `ensure_recipe_shop_item` | — | Синхронизирует товар-рецепт «Рецепт: <name>» с рецептом (менеджер). | :15723 |
| `ensure_recipe_shop_items` | ✅ | Создаёт в магазине предметы-рецепты категории 'recipes'. | :17105 |
| `ensure_recipes` | ✅ | Идемпотентно засевает рецепты и синхронизирует уже существующие. | :15573 |
| `ensure_tourist_booklet` | ✅ | Создаёт предмет «Буклет туриста» и награду «Опытный турист», если их нет. | :13020 |
| `ensure_user_recipes_backfill` | ✅ | Разово открывает все рецепты существующим игрокам. | :17255 |
| `ensure_water_fish` | ✅ | Идемпотентно засевает water_fish из дефолтов. Правившие админом строки | :9769 |
| `migrate_legacy_junk` | ✅ | Переносит старые копии мусора (сапог, водоросли) из инвентаря в улов. | :9611 |
| `seed_default_items` | ✅ | Заполняет магазин базовым набором товаров, если он пуст и не было своих товаров. | :12421 |
| `seed_dungeon` | ✅ | — | :12576 |
| `seed_kvp` | ✅ | Создаёт тренировочный данж К.В.П. с врагами (Ефрейтор, Старший сержант), если его нет. | :12647 |
| `seed_locations` | — | Засеивает базовые локации города (Ратуша, Библиотека) как пример управляемого доступа. | :2099 |

## 3. Отдельные скрипты миграций

- `migrate_113.py` — Проверка миграций 0.19.0 на чистой БД: колонки polls, таблица rep_speeches.
- `migrate_113_old.py` — Миграция 0.19.0 поверх БД со старой схемой polls (без closes_at/is_archived).

