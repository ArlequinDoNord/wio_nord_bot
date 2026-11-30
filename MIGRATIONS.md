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

Всего вызовов: **204**; таблиц: **30**.

| Таблица | Колонка | Тип / значение по умолчанию | db.py |
|---|---|---|---|
| `awards` | `achievement_key` | `TEXT DEFAULT NULL` | :1504 |
| `awards` | `achievement_level` | `INTEGER DEFAULT 0` | :1505 |
| `awards` | `bonus_attack` | `INTEGER DEFAULT 0` | :1483 |
| `awards` | `bonus_crit` | `INTEGER DEFAULT 0` | :1490 |
| `awards` | `bonus_defense` | `INTEGER DEFAULT 0` | :1484 |
| `awards` | `bonus_dodge` | `INTEGER DEFAULT 0` | :1485 |
| `awards` | `bonus_fishing` | `INTEGER DEFAULT 0` | :1486 |
| `awards` | `bonus_hp` | `INTEGER DEFAULT 0` | :1487 |
| `awards` | `bonus_json` | `TEXT DEFAULT '{}'` | :1506 |
| `awards` | `bonus_report_tax` | `INTEGER DEFAULT 0` | :1494 |
| `awards` | `bonus_shop_discount` | `INTEGER DEFAULT 0` | :1493 |
| `awards` | `image` | `TEXT` | :1482 |
| `awards` | `monthly_nm` | `INTEGER DEFAULT 0` | :1498 |
| `awards` | `reward_nm` | `INTEGER DEFAULT 0` | :1497 |
| `buildings` | `required_status` | `TEXT` | :1224 |
| `clan_buildings` | `building_photo_file_id` | `TEXT` | :1906 |
| `clan_members` | `role` | `TEXT NOT NULL DEFAULT 'member'` | :1226 |
| `clans` | `tree_amber_at` | `TEXT DEFAULT NULL` | :1553 |
| `dungeon_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1403 |
| `dungeon_enemies` | `admin_tuned` | `INTEGER DEFAULT 0` | :1441 |
| `dungeon_enemies` | `armor` | `INTEGER DEFAULT 0` | :1399 |
| `dungeon_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1685 |
| `dungeon_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1686 |
| `dungeon_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1401 |
| `dungeon_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1402 |
| `dungeon_enemies` | `damage_max` | `INTEGER DEFAULT 0` | :1398 |
| `dungeon_enemies` | `damage_min` | `INTEGER DEFAULT 0` | :1397 |
| `dungeon_enemies` | `description` | `TEXT` | :1395 |
| `dungeon_enemies` | `dodge` | `INTEGER DEFAULT 0` | :1396 |
| `dungeon_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1400 |
| `dungeon_enemies` | `drops` | `TEXT DEFAULT '[]'` | :1391 |
| `dungeon_enemies` | `effect_resist` | `TEXT DEFAULT NULL` | :1438 |
| `dungeon_enemies` | `frostbite_chance` | `INTEGER DEFAULT 0` | :1687 |
| `dungeon_enemies` | `image` | `TEXT` | :1392 |
| `dungeon_enemies` | `poison_chance` | `INTEGER DEFAULT 0` | :1393 |
| `dungeon_enemies` | `poison_dmg` | `INTEGER DEFAULT 0` | :1394 |
| `dungeons` | `is_training` | `INTEGER DEFAULT 0` | :1675 |
| `dungeons` | `photo_dawn` | `TEXT` | :1454 |
| `dungeons` | `photo_day` | `TEXT` | :1455 |
| `dungeons` | `photo_night` | `TEXT` | :1457 |
| `dungeons` | `photo_rope` | `TEXT` | :1460 |
| `dungeons` | `photo_sunset` | `TEXT` | :1456 |
| `dungeons` | `photo_water` | `TEXT` | :1459 |
| `dungeons` | `rooms_map` | `TEXT` | :1692 |
| `fire_lab_sessions` | `boss_encounters` | `INTEGER DEFAULT 0` | :1913 |
| `fire_lab_sessions` | `effects_json` | `TEXT DEFAULT NULL` | :1912 |
| `fire_lab_sessions` | `enemy_json` | `TEXT DEFAULT NULL` | :1911 |
| `fire_lab_sessions` | `fish_used` | `INTEGER DEFAULT 0` | :1914 |
| `fire_lab_sessions` | `last_active_at` | `TIMESTAMP` | :1920 |
| `fire_lab_sessions` | `tree_open` | `INTEGER DEFAULT 0` | :1918 |
| `fire_lab_sessions` | `well_open` | `INTEGER DEFAULT 0` | :1916 |
| `firelab_enemies` | `armor` | `INTEGER DEFAULT 0` | :1910 |
| `firelab_enemies` | `on_hit_effects` | `TEXT DEFAULT NULL` | :1909 |
| `fish_catches` | `expires_at` | `TIMESTAMP` | :1543 |
| `fish_catches` | `kind` | `TEXT DEFAULT 'fish'` | :1698 |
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
| `forest_mushrooms` | `zone` | `TEXT DEFAULT 'clearing'` | :1595 |
| `housing_slots` | `embedded` | `INTEGER DEFAULT 0` | :1626 |
| `inventory` | `expires_at` | `TIMESTAMP` | :1538 |
| `inventory` | `plant_data` | `TEXT` | :1540 |
| `inventory` | `shop_qty` | `INTEGER DEFAULT 0` | :1734 |
| `items` | `armor` | `INTEGER DEFAULT 0` | :1257 |
| `items` | `crit_chance` | `INTEGER DEFAULT 0` | :1260 |
| `items` | `crit_mult` | `REAL DEFAULT 0` | :1261 |
| `items` | `cure_frostbite` | `INTEGER DEFAULT 0` | :1689 |
| `items` | `cure_poison` | `INTEGER DEFAULT 0` | :1442 |
| `items` | `damage` | `INTEGER DEFAULT 0` | :1389 |
| `items` | `dodge_bonus` | `INTEGER DEFAULT 0` | :1722 |
| `items` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1726 |
| `items` | `drink_effect` | `TEXT DEFAULT NULL` | :1526 |
| `items` | `equip_slot` | `TEXT` | :1263 |
| `items` | `heal` | `INTEGER DEFAULT 0` | :1390 |
| `items` | `heal_bonus_pct` | `INTEGER DEFAULT 0` | :1721 |
| `items` | `housing_slots` | `INTEGER` | :1853 |
| `items` | `housing_type` | `TEXT` | :1852 |
| `items` | `loot_only` | `INTEGER DEFAULT 0` | :1858 |
| `items` | `market_ok` | `INTEGER DEFAULT 0` | :1695 |
| `items` | `plant_name` | `TEXT` | :1705 |
| `items` | `regen` | `INTEGER DEFAULT 0` | :1452 |
| `items` | `regen_turns` | `INTEGER DEFAULT 0` | :1725 |
| `items` | `required_status` | `TEXT` | :1223 |
| `items` | `restock_enabled` | `INTEGER DEFAULT 0` | :1729 |
| `items` | `restock_target` | `INTEGER DEFAULT 0` | :1730 |
| `items` | `shop_limit` | `INTEGER DEFAULT 0` | :1733 |
| `items` | `weapon_effect` | `TEXT` | :1716 |
| `items` | `weapon_effect_chance` | `INTEGER DEFAULT 0` | :1717 |
| `items` | `weapon_effect_dmg` | `INTEGER DEFAULT 0` | :1718 |
| `locations` | `clearing_photo` | `TEXT DEFAULT NULL` | :1581 |
| `locations` | `fire_photo` | `TEXT DEFAULT NULL` | :1579 |
| `locations` | `glade_photo` | `TEXT DEFAULT NULL` | :1580 |
| `locations` | `logging_photo` | `TEXT DEFAULT NULL` | :1590 |
| `locations` | `mine_level_photo` | `TEXT DEFAULT NULL` | :1584 |
| `locations` | `photo_dawn` | `TEXT` | :1444 |
| `locations` | `photo_day` | `TEXT` | :1445 |
| `locations` | `photo_night` | `TEXT` | :1447 |
| `locations` | `photo_sunset` | `TEXT` | :1446 |
| `locations` | `preview_photo` | `TEXT` | :1443 |
| `locations` | `season_photos` | `TEXT DEFAULT NULL` | :1576 |
| `locations` | `storage_photo` | `TEXT DEFAULT NULL` | :1586 |
| `locations` | `visits` | `INTEGER DEFAULT 0` | :1449 |
| `logging_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1429 |
| `logging_enemies` | `armor` | `INTEGER DEFAULT 0` | :1425 |
| `logging_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1427 |
| `logging_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1428 |
| `logging_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1426 |
| `market_fish` | `base_price` | `INTEGER DEFAULT 0` | :1678 |
| `market_items` | `qty` | `INTEGER DEFAULT 1` | :1681 |
| `mine_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1420 |
| `mine_enemies` | `armor` | `INTEGER DEFAULT 0` | :1416 |
| `mine_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1421 |
| `mine_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1422 |
| `mine_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1418 |
| `mine_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1419 |
| `mine_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1417 |
| `nii_reports` | `photo2_file_id` | `TEXT DEFAULT NULL` | :1508 |
| `player_dungeon_run` | `loot_nm` | `INTEGER DEFAULT 0` | :1376 |
| `player_dungeon_run` | `started_at` | `TIMESTAMP DEFAULT CURRENT_TIMESTAMP` | :1377 |
| `player_housing` | `expansions_installed` | `INTEGER DEFAULT 0` | :1628 |
| `player_housing` | `housing_label` | `TEXT` | :1854 |
| `player_housing` | `housing_slots` | `INTEGER` | :1855 |
| `player_housing` | `tax_last_check` | `TEXT DEFAULT NULL` | :1679 |
| `player_housing` | `tax_unpaid_months` | `INTEGER DEFAULT 0` | :1680 |
| `polls` | `archived_day` | `TEXT DEFAULT ''` | :1644 |
| `polls` | `closed_at` | `TIMESTAMP` | :1536 |
| `polls` | `closed_by` | `INTEGER` | :1535 |
| `polls` | `closes_at` | `TIMESTAMP` | :1633 |
| `polls` | `is_archived` | `INTEGER DEFAULT 0` | :1643 |
| `reports` | `credited_troops` | `INTEGER` | :1268 |
| `reports` | `paid` | `INTEGER DEFAULT 0` | :1275 |
| `reports` | `reject_reason` | `TEXT` | :1281 |
| `reports` | `reviewed_at` | `TEXT` | :1285 |
| `reports` | `reviewed_by_name` | `TEXT` | :1282 |
| `reports` | `total_troops` | `INTEGER DEFAULT 0` | :1266 |
| `statuses` | `sort_order` | `INTEGER DEFAULT 0` | :1225 |
| `users` | `about` | `TEXT DEFAULT ''` | :1251 |
| `users` | `alcohol_strong_used_day` | `TEXT DEFAULT NULL` | :1530 |
| `users` | `alcohol_strong_used_today` | `INTEGER DEFAULT 0` | :1529 |
| `users` | `alcohol_weak_used_day` | `TEXT DEFAULT NULL` | :1528 |
| `users` | `alcohol_weak_used_today` | `INTEGER DEFAULT 0` | :1527 |
| `users` | `ap_recovery_day` | `TEXT DEFAULT NULL` | :1522 |
| `users` | `ap_restored_day` | `TEXT DEFAULT NULL` | :1380 |
| `users` | `ap_restored_today` | `INTEGER DEFAULT 0` | :1381 |
| `users` | `beer_used_day` | `TEXT DEFAULT NULL` | :1525 |
| `users` | `beer_used_today` | `INTEGER DEFAULT 0` | :1524 |
| `users` | `callsign` | `TEXT` | :1467 |
| `users` | `callsign_free_used` | `INTEGER DEFAULT 0` | :1677 |
| `users` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1749 |
| `users` | `dodge_buff_until` | `TEXT DEFAULT NULL` | :1748 |
| `users` | `duel_losses` | `INTEGER DEFAULT 0` | :1385 |
| `users` | `duel_rating` | `INTEGER DEFAULT 0` | :1383 |
| `users` | `duel_wins` | `INTEGER DEFAULT 0` | :1384 |
| `users` | `equipment` | `TEXT DEFAULT '{}'` | :1252 |
| `users` | `fish_sold_day` | `TEXT DEFAULT NULL` | :1557 |
| `users` | `fish_sold_today` | `INTEGER DEFAULT 0` | :1558 |
| `users` | `fishing_bait` | `TEXT DEFAULT ''` | :1465 |
| `users` | `forest_attempts_since_boar` | `INTEGER DEFAULT 0` | :1560 |
| `users` | `forest_attempts_since_wolf` | `INTEGER DEFAULT 0` | :1562 |
| `users` | `forest_sold_day` | `TEXT DEFAULT NULL` | :1572 |
| `users` | `forest_sold_today` | `INTEGER DEFAULT 0` | :1573 |
| `users` | `fountain_used_day` | `TEXT DEFAULT NULL` | :1545 |
| `users` | `fountain_used_today` | `INTEGER DEFAULT 0` | :1546 |
| `users` | `gender` | `TEXT` | :1468 |
| `users` | `lang` | `TEXT DEFAULT 'ru'` | :1229 |
| `users` | `lantern_amber_at` | `TEXT DEFAULT NULL` | :1551 |
| `users` | `lantern_medit_day` | `TEXT DEFAULT NULL` | :1550 |
| `users` | `last_active` | `REAL DEFAULT 0` | :1388 |
| `users` | `last_salary_date` | `TIMESTAMP` | :1255 |
| `users` | `legioner` | `INTEGER DEFAULT 0` | :1795 |
| `users` | `logging_attempts_since_owl` | `INTEGER DEFAULT 0` | :1569 |
| `users` | `logging_attempts_since_snake` | `INTEGER DEFAULT 0` | :1568 |
| `users` | `market_license_expires` | `TEXT DEFAULT NULL` | :1676 |
| `users` | `mine_attempts_since_bat` | `INTEGER DEFAULT 0` | :1565 |
| `users` | `notify_enabled` | `INTEGER DEFAULT 1` | :1249 |
| `users` | `profile_public` | `INTEGER DEFAULT 1` | :1250 |
| `users` | `promoted_rank` | `TEXT` | :1228 |
| `users` | `salary` | `INTEGER DEFAULT 0` | :1253 |
| `users` | `salary_debt` | `INTEGER DEFAULT 0` | :1256 |
| `users` | `salary_period_days` | `INTEGER DEFAULT 7` | :1254 |
| `users` | `seaweed_used_day` | `TEXT DEFAULT NULL` | :1519 |
| `users` | `seaweed_used_today` | `INTEGER DEFAULT 0` | :1518 |
| `users` | `shower_used_day` | `TEXT DEFAULT NULL` | :1548 |
| `users` | `shower_used_today` | `INTEGER DEFAULT 0` | :1555 |
| `users` | `special_blocked_until` | `TEXT DEFAULT NULL` | :1533 |
| `users` | `special_fails_today` | `INTEGER DEFAULT 0` | :1532 |
| `users` | `wing` | `TEXT` | :1792 |
| `users` | `xp_balance` | `INTEGER DEFAULT 0` | :1233 |
| `water_fish` | `excluded` | `INTEGER DEFAULT 0` | :1463 |
| `water_fish` | `kind` | `TEXT DEFAULT 'fish'` | :1699 |
| `water_fish` | `super_rare` | `INTEGER DEFAULT 0` | :1702 |
| `wings` | `abbr` | `TEXT DEFAULT ''` | :1512 |
| `wings` | `callsign` | `TEXT DEFAULT ''` | :1514 |
| `wings` | `emoji` | `TEXT DEFAULT ''` | :1515 |
| `wings` | `name` | `TEXT DEFAULT ''` | :1513 |
| `wings` | `num` | `TEXT DEFAULT ''` | :1511 |
| `wings` | `sort_order` | `INTEGER DEFAULT 0` | :1516 |

## 2. Идемпотентные засевы и миграции данных

| Функция | Вызывается из main.py | Назначение (первая строка docstring) | db.py |
|---|---|---|---|
| `backfill_rank_statuses` | — | Разово выдать статусы по текущим званиям всех пилотов (войска и админ-звания). | :6931 |
| `ensure_achievements` | ✅ | Идемпотентно засевает награды-уровни достижений и синхронизирует их. | :15150 |
| `ensure_base_status` | — | Базовый статус «Турист» для каждого нового игрока. | :7314 |
| `ensure_base_statuses` | — | Создаёт базовые статусы иерархии, если их нет. | :7269 |
| `ensure_berry_candy_recipe` | — | Рецепт «Леденец из ягод»: черника + малина + сахар. Создаётся скрытым: | :11103 |
| `ensure_clan_building` | — | — | :17291 |
| `ensure_clan_cape_item` | — | Клановая накидка: экипировка слота «Клановая накидка». Продаётся в клановой | :11085 |
| `ensure_duel_items` | ✅ | Товары Дома Дуэлей: дуэльные перчатки (отдельный слот) и клубная карта. | :12587 |
| `ensure_dungeon_enemy_drops` | ✅ | Синхронизирует врагов существующего данжа с DEFAULT_DUNGEON (дропы, HP, награды, | :14586 |
| `ensure_dungeon_reservoir_items` | ✅ | Идемпотентно добавляет предметы водохранилища подземелья (v0.12.0). | :14509 |
| `ensure_dungeon_shop_items` | ✅ | Идемпотентно добавляет предметы данжа (зелье в магазин, трофеи) — для существующих БД. | :14117 |
| `ensure_fire_mushroom_pool` | — | Огненный гриб — на прогалину с весом 15; по 1 снимаем с пяти самых редких грибов. Один раз. | :10961 |
| `ensure_fire_tree_items` | — | Предметы пожертвования и талисмана: скрыты, без цены продажи, не на рынке. | :10894 |
| `ensure_firelab_enemies` | ✅ | Идемпотентно засевает врагов Огненного Лабиринта (4 обычных + босс). | :11208 |
| `ensure_firelab_items` | ✅ | Идемпотентно создаёт предметы Фазы 3 «Дней Пламенного Круговорота». | :11256 |
| `ensure_fishing_enemies` | ✅ | Идемпотентно засевает врагов рыбалки (мутировавший моллюск) из MOLLUSK_SEED. | :11530 |
| `ensure_forest_berry_items` | — | Ягоды (горсть) и шкура медведя: предметы-ресурсы вне магазина. Идемпотентно. | :11065 |
| `ensure_forest_berry_pool` | — | Таблица ягод поиска по зонам (как у грибов): шансы правит админ. Засев — один раз. | :10932 |
| `ensure_forest_enemies` | ✅ | Идемпотентно засевает врагов леса (кабан и Белый Волк Севера). | :11176 |
| `ensure_forest_items` | ✅ | Идемпотентно создаёт предметы леса (грибы, добыча кабана, жареные блюда, яд). | :10121 |
| `ensure_forest_mushrooms` | ✅ | Идемпотентно засевает пул грибов леса из FOREST_DEFAULTS. | :10294 |
| `ensure_forest_zones` | ✅ | Разовый перенос старого пула леса в зону поляны и засев пула опушки. | :10537 |
| `ensure_item_rarity_unified` | ✅ | Идемпотентно применяет единую градацию редкости (v0.43.10). | :2304 |
| `ensure_kvp_award` | ✅ | — | :12846 |
| `ensure_kvp_items` | ✅ | Обеспечивает эксклюзивный предмет К.В.П. — «Сержантскую трость». | :12560 |
| `ensure_kvp_user` | — | Гарантирует наличие строки прогресса К.В.П. для игрока. | :13125 |
| `ensure_life_items` | ✅ | Идемпотентно добавляет предметы жилья, мебели, семян, ресурсов и продовольствия. | :14333 |
| `ensure_logging_enemies` | ✅ | Идемпотентно засевает врагов Лесозаготовки (Змея и Неясыть). | :10283 |
| `ensure_logging_items` | ✅ | Идемпотентно создаёт предметы Лесозаготовки (топор, бревна, дропы). | :10240 |
| `ensure_market_license_item` | ✅ | Идемпотентно добавляет «Торговую лицензию» в магазин. | :12110 |
| `ensure_mine_enemies` | ✅ | Идемпотентно засевает врагов копи (Летучая мышь) из MINE_BAT_SEED. | :10231 |
| `ensure_mine_items` | ✅ | Идемпотентно создаёт предметы Железной копи (кирка, руда, самоцветы). | :10199 |
| `ensure_mollusk_items` | ✅ | Идемпотентно создаёт предметы моллюска (из его добычи и готового блюда). | :11536 |
| `ensure_passport_item` | ✅ | Создаёт предмет «Паспорт Нордхайма» (категория «Документы»), если его нет. | :12919 |
| `ensure_player_housing` | — | Возвращает жильё игрока, создавая муниципальную квартиру для пилота при первом обращении. | :14731 |
| `ensure_rank_statuses_for_troops` | — | Выдать статус по текущему званию игрока (по войскам или админ-назначению). | :6919 |
| `ensure_recipe_shop_item` | — | Синхронизирует товар-рецепт «Рецепт: <name>» с рецептом (менеджер). | :15585 |
| `ensure_recipe_shop_items` | ✅ | Создаёт в магазине предметы-рецепты категории 'recipes'. | :16967 |
| `ensure_recipes` | ✅ | Идемпотентно засевает рецепты и синхронизирует уже существующие. | :15435 |
| `ensure_tourist_booklet` | ✅ | Создаёт предмет «Буклет туриста» и награду «Опытный турист», если их нет. | :12882 |
| `ensure_user_recipes_backfill` | ✅ | Разово открывает все рецепты существующим игрокам. | :17117 |
| `ensure_water_fish` | ✅ | Идемпотентно засевает water_fish из дефолтов. Правившие админом строки | :9631 |
| `migrate_legacy_junk` | ✅ | Переносит старые копии мусора (сапог, водоросли) из инвентаря в улов. | :9473 |
| `seed_default_items` | ✅ | Заполняет магазин базовым набором товаров, если он пуст и не было своих товаров. | :12283 |
| `seed_dungeon` | ✅ | — | :12438 |
| `seed_kvp` | ✅ | Создаёт тренировочный данж К.В.П. с врагами (Ефрейтор, Старший сержант), если его нет. | :12509 |
| `seed_locations` | — | Засеивает базовые локации города (Ратуша, Библиотека) как пример управляемого доступа. | :2096 |

## 3. Отдельные скрипты миграций

- `migrate_113.py` — Проверка миграций 0.19.0 на чистой БД: колонки polls, таблица rep_speeches.
- `migrate_113_old.py` — Миграция 0.19.0 поверх БД со старой схемой polls (без closes_at/is_archived).

