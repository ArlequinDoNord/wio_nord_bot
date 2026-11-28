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

Всего вызовов: **203**; таблиц: **30**.

| Таблица | Колонка | Тип / значение по умолчанию | db.py |
|---|---|---|---|
| `awards` | `achievement_key` | `TEXT DEFAULT NULL` | :1496 |
| `awards` | `achievement_level` | `INTEGER DEFAULT 0` | :1497 |
| `awards` | `bonus_attack` | `INTEGER DEFAULT 0` | :1475 |
| `awards` | `bonus_crit` | `INTEGER DEFAULT 0` | :1482 |
| `awards` | `bonus_defense` | `INTEGER DEFAULT 0` | :1476 |
| `awards` | `bonus_dodge` | `INTEGER DEFAULT 0` | :1477 |
| `awards` | `bonus_fishing` | `INTEGER DEFAULT 0` | :1478 |
| `awards` | `bonus_hp` | `INTEGER DEFAULT 0` | :1479 |
| `awards` | `bonus_json` | `TEXT DEFAULT '{}'` | :1498 |
| `awards` | `bonus_report_tax` | `INTEGER DEFAULT 0` | :1486 |
| `awards` | `bonus_shop_discount` | `INTEGER DEFAULT 0` | :1485 |
| `awards` | `image` | `TEXT` | :1474 |
| `awards` | `monthly_nm` | `INTEGER DEFAULT 0` | :1490 |
| `awards` | `reward_nm` | `INTEGER DEFAULT 0` | :1489 |
| `buildings` | `required_status` | `TEXT` | :1217 |
| `clan_buildings` | `building_photo_file_id` | `TEXT` | :1898 |
| `clan_members` | `role` | `TEXT NOT NULL DEFAULT 'member'` | :1219 |
| `clans` | `tree_amber_at` | `TEXT DEFAULT NULL` | :1545 |
| `dungeon_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1396 |
| `dungeon_enemies` | `admin_tuned` | `INTEGER DEFAULT 0` | :1434 |
| `dungeon_enemies` | `armor` | `INTEGER DEFAULT 0` | :1392 |
| `dungeon_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1677 |
| `dungeon_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1678 |
| `dungeon_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1394 |
| `dungeon_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1395 |
| `dungeon_enemies` | `damage_max` | `INTEGER DEFAULT 0` | :1391 |
| `dungeon_enemies` | `damage_min` | `INTEGER DEFAULT 0` | :1390 |
| `dungeon_enemies` | `description` | `TEXT` | :1388 |
| `dungeon_enemies` | `dodge` | `INTEGER DEFAULT 0` | :1389 |
| `dungeon_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1393 |
| `dungeon_enemies` | `drops` | `TEXT DEFAULT '[]'` | :1384 |
| `dungeon_enemies` | `effect_resist` | `TEXT DEFAULT NULL` | :1431 |
| `dungeon_enemies` | `frostbite_chance` | `INTEGER DEFAULT 0` | :1679 |
| `dungeon_enemies` | `image` | `TEXT` | :1385 |
| `dungeon_enemies` | `poison_chance` | `INTEGER DEFAULT 0` | :1386 |
| `dungeon_enemies` | `poison_dmg` | `INTEGER DEFAULT 0` | :1387 |
| `dungeons` | `is_training` | `INTEGER DEFAULT 0` | :1667 |
| `dungeons` | `photo_dawn` | `TEXT` | :1447 |
| `dungeons` | `photo_day` | `TEXT` | :1448 |
| `dungeons` | `photo_night` | `TEXT` | :1450 |
| `dungeons` | `photo_rope` | `TEXT` | :1453 |
| `dungeons` | `photo_sunset` | `TEXT` | :1449 |
| `dungeons` | `photo_water` | `TEXT` | :1452 |
| `dungeons` | `rooms_map` | `TEXT` | :1684 |
| `fire_lab_sessions` | `boss_encounters` | `INTEGER DEFAULT 0` | :1905 |
| `fire_lab_sessions` | `effects_json` | `TEXT DEFAULT NULL` | :1904 |
| `fire_lab_sessions` | `enemy_json` | `TEXT DEFAULT NULL` | :1903 |
| `fire_lab_sessions` | `fish_used` | `INTEGER DEFAULT 0` | :1906 |
| `fire_lab_sessions` | `last_active_at` | `TIMESTAMP` | :1912 |
| `fire_lab_sessions` | `tree_open` | `INTEGER DEFAULT 0` | :1910 |
| `fire_lab_sessions` | `well_open` | `INTEGER DEFAULT 0` | :1908 |
| `firelab_enemies` | `armor` | `INTEGER DEFAULT 0` | :1902 |
| `firelab_enemies` | `on_hit_effects` | `TEXT DEFAULT NULL` | :1901 |
| `fish_catches` | `expires_at` | `TIMESTAMP` | :1535 |
| `fish_catches` | `kind` | `TEXT DEFAULT 'fish'` | :1690 |
| `fishing_enemies` | `armor` | `INTEGER DEFAULT 0` | :1407 |
| `fishing_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1405 |
| `fishing_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1406 |
| `forest_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1401 |
| `forest_enemies` | `armor` | `INTEGER DEFAULT 0` | :1397 |
| `forest_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1403 |
| `forest_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1404 |
| `forest_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1399 |
| `forest_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1400 |
| `forest_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1398 |
| `forest_mushrooms` | `zone` | `TEXT DEFAULT 'clearing'` | :1587 |
| `housing_slots` | `embedded` | `INTEGER DEFAULT 0` | :1618 |
| `inventory` | `expires_at` | `TIMESTAMP` | :1530 |
| `inventory` | `plant_data` | `TEXT` | :1532 |
| `inventory` | `shop_qty` | `INTEGER DEFAULT 0` | :1726 |
| `items` | `armor` | `INTEGER DEFAULT 0` | :1250 |
| `items` | `crit_chance` | `INTEGER DEFAULT 0` | :1253 |
| `items` | `crit_mult` | `REAL DEFAULT 0` | :1254 |
| `items` | `cure_frostbite` | `INTEGER DEFAULT 0` | :1681 |
| `items` | `cure_poison` | `INTEGER DEFAULT 0` | :1435 |
| `items` | `damage` | `INTEGER DEFAULT 0` | :1382 |
| `items` | `dodge_bonus` | `INTEGER DEFAULT 0` | :1714 |
| `items` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1718 |
| `items` | `drink_effect` | `TEXT DEFAULT NULL` | :1518 |
| `items` | `equip_slot` | `TEXT` | :1256 |
| `items` | `heal` | `INTEGER DEFAULT 0` | :1383 |
| `items` | `heal_bonus_pct` | `INTEGER DEFAULT 0` | :1713 |
| `items` | `housing_slots` | `INTEGER` | :1845 |
| `items` | `housing_type` | `TEXT` | :1844 |
| `items` | `loot_only` | `INTEGER DEFAULT 0` | :1850 |
| `items` | `market_ok` | `INTEGER DEFAULT 0` | :1687 |
| `items` | `plant_name` | `TEXT` | :1697 |
| `items` | `regen` | `INTEGER DEFAULT 0` | :1445 |
| `items` | `regen_turns` | `INTEGER DEFAULT 0` | :1717 |
| `items` | `required_status` | `TEXT` | :1216 |
| `items` | `restock_enabled` | `INTEGER DEFAULT 0` | :1721 |
| `items` | `restock_target` | `INTEGER DEFAULT 0` | :1722 |
| `items` | `shop_limit` | `INTEGER DEFAULT 0` | :1725 |
| `items` | `weapon_effect` | `TEXT` | :1708 |
| `items` | `weapon_effect_chance` | `INTEGER DEFAULT 0` | :1709 |
| `items` | `weapon_effect_dmg` | `INTEGER DEFAULT 0` | :1710 |
| `locations` | `clearing_photo` | `TEXT DEFAULT NULL` | :1573 |
| `locations` | `fire_photo` | `TEXT DEFAULT NULL` | :1571 |
| `locations` | `glade_photo` | `TEXT DEFAULT NULL` | :1572 |
| `locations` | `logging_photo` | `TEXT DEFAULT NULL` | :1582 |
| `locations` | `mine_level_photo` | `TEXT DEFAULT NULL` | :1576 |
| `locations` | `photo_dawn` | `TEXT` | :1437 |
| `locations` | `photo_day` | `TEXT` | :1438 |
| `locations` | `photo_night` | `TEXT` | :1440 |
| `locations` | `photo_sunset` | `TEXT` | :1439 |
| `locations` | `preview_photo` | `TEXT` | :1436 |
| `locations` | `season_photos` | `TEXT DEFAULT NULL` | :1568 |
| `locations` | `storage_photo` | `TEXT DEFAULT NULL` | :1578 |
| `locations` | `visits` | `INTEGER DEFAULT 0` | :1442 |
| `logging_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1422 |
| `logging_enemies` | `armor` | `INTEGER DEFAULT 0` | :1418 |
| `logging_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1420 |
| `logging_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1421 |
| `logging_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1419 |
| `market_fish` | `base_price` | `INTEGER DEFAULT 0` | :1670 |
| `market_items` | `qty` | `INTEGER DEFAULT 1` | :1673 |
| `mine_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1413 |
| `mine_enemies` | `armor` | `INTEGER DEFAULT 0` | :1409 |
| `mine_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1414 |
| `mine_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1415 |
| `mine_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1411 |
| `mine_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1412 |
| `mine_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1410 |
| `nii_reports` | `photo2_file_id` | `TEXT DEFAULT NULL` | :1500 |
| `player_dungeon_run` | `loot_nm` | `INTEGER DEFAULT 0` | :1369 |
| `player_dungeon_run` | `started_at` | `TIMESTAMP DEFAULT CURRENT_TIMESTAMP` | :1370 |
| `player_housing` | `expansions_installed` | `INTEGER DEFAULT 0` | :1620 |
| `player_housing` | `housing_label` | `TEXT` | :1846 |
| `player_housing` | `housing_slots` | `INTEGER` | :1847 |
| `player_housing` | `tax_last_check` | `TEXT DEFAULT NULL` | :1671 |
| `player_housing` | `tax_unpaid_months` | `INTEGER DEFAULT 0` | :1672 |
| `polls` | `archived_day` | `TEXT DEFAULT ''` | :1636 |
| `polls` | `closed_at` | `TIMESTAMP` | :1528 |
| `polls` | `closed_by` | `INTEGER` | :1527 |
| `polls` | `closes_at` | `TIMESTAMP` | :1625 |
| `polls` | `is_archived` | `INTEGER DEFAULT 0` | :1635 |
| `reports` | `credited_troops` | `INTEGER` | :1261 |
| `reports` | `paid` | `INTEGER DEFAULT 0` | :1268 |
| `reports` | `reject_reason` | `TEXT` | :1274 |
| `reports` | `reviewed_at` | `TEXT` | :1278 |
| `reports` | `reviewed_by_name` | `TEXT` | :1275 |
| `reports` | `total_troops` | `INTEGER DEFAULT 0` | :1259 |
| `statuses` | `sort_order` | `INTEGER DEFAULT 0` | :1218 |
| `users` | `about` | `TEXT DEFAULT ''` | :1244 |
| `users` | `alcohol_strong_used_day` | `TEXT DEFAULT NULL` | :1522 |
| `users` | `alcohol_strong_used_today` | `INTEGER DEFAULT 0` | :1521 |
| `users` | `alcohol_weak_used_day` | `TEXT DEFAULT NULL` | :1520 |
| `users` | `alcohol_weak_used_today` | `INTEGER DEFAULT 0` | :1519 |
| `users` | `ap_recovery_day` | `TEXT DEFAULT NULL` | :1514 |
| `users` | `ap_restored_day` | `TEXT DEFAULT NULL` | :1373 |
| `users` | `ap_restored_today` | `INTEGER DEFAULT 0` | :1374 |
| `users` | `beer_used_day` | `TEXT DEFAULT NULL` | :1517 |
| `users` | `beer_used_today` | `INTEGER DEFAULT 0` | :1516 |
| `users` | `callsign` | `TEXT` | :1460 |
| `users` | `callsign_free_used` | `INTEGER DEFAULT 0` | :1669 |
| `users` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1741 |
| `users` | `dodge_buff_until` | `TEXT DEFAULT NULL` | :1740 |
| `users` | `duel_losses` | `INTEGER DEFAULT 0` | :1378 |
| `users` | `duel_rating` | `INTEGER DEFAULT 0` | :1376 |
| `users` | `duel_wins` | `INTEGER DEFAULT 0` | :1377 |
| `users` | `equipment` | `TEXT DEFAULT '{}'` | :1245 |
| `users` | `fish_sold_day` | `TEXT DEFAULT NULL` | :1549 |
| `users` | `fish_sold_today` | `INTEGER DEFAULT 0` | :1550 |
| `users` | `fishing_bait` | `TEXT DEFAULT ''` | :1458 |
| `users` | `forest_attempts_since_boar` | `INTEGER DEFAULT 0` | :1552 |
| `users` | `forest_attempts_since_wolf` | `INTEGER DEFAULT 0` | :1554 |
| `users` | `forest_sold_day` | `TEXT DEFAULT NULL` | :1564 |
| `users` | `forest_sold_today` | `INTEGER DEFAULT 0` | :1565 |
| `users` | `fountain_used_day` | `TEXT DEFAULT NULL` | :1537 |
| `users` | `fountain_used_today` | `INTEGER DEFAULT 0` | :1538 |
| `users` | `lang` | `TEXT DEFAULT 'ru'` | :1222 |
| `users` | `lantern_amber_at` | `TEXT DEFAULT NULL` | :1543 |
| `users` | `lantern_medit_day` | `TEXT DEFAULT NULL` | :1542 |
| `users` | `last_active` | `REAL DEFAULT 0` | :1381 |
| `users` | `last_salary_date` | `TIMESTAMP` | :1248 |
| `users` | `legioner` | `INTEGER DEFAULT 0` | :1787 |
| `users` | `logging_attempts_since_owl` | `INTEGER DEFAULT 0` | :1561 |
| `users` | `logging_attempts_since_snake` | `INTEGER DEFAULT 0` | :1560 |
| `users` | `market_license_expires` | `TEXT DEFAULT NULL` | :1668 |
| `users` | `mine_attempts_since_bat` | `INTEGER DEFAULT 0` | :1557 |
| `users` | `notify_enabled` | `INTEGER DEFAULT 1` | :1242 |
| `users` | `profile_public` | `INTEGER DEFAULT 1` | :1243 |
| `users` | `promoted_rank` | `TEXT` | :1221 |
| `users` | `salary` | `INTEGER DEFAULT 0` | :1246 |
| `users` | `salary_debt` | `INTEGER DEFAULT 0` | :1249 |
| `users` | `salary_period_days` | `INTEGER DEFAULT 7` | :1247 |
| `users` | `seaweed_used_day` | `TEXT DEFAULT NULL` | :1511 |
| `users` | `seaweed_used_today` | `INTEGER DEFAULT 0` | :1510 |
| `users` | `shower_used_day` | `TEXT DEFAULT NULL` | :1540 |
| `users` | `shower_used_today` | `INTEGER DEFAULT 0` | :1547 |
| `users` | `special_blocked_until` | `TEXT DEFAULT NULL` | :1525 |
| `users` | `special_fails_today` | `INTEGER DEFAULT 0` | :1524 |
| `users` | `wing` | `TEXT` | :1784 |
| `users` | `xp_balance` | `INTEGER DEFAULT 0` | :1226 |
| `water_fish` | `excluded` | `INTEGER DEFAULT 0` | :1456 |
| `water_fish` | `kind` | `TEXT DEFAULT 'fish'` | :1691 |
| `water_fish` | `super_rare` | `INTEGER DEFAULT 0` | :1694 |
| `wings` | `abbr` | `TEXT DEFAULT ''` | :1504 |
| `wings` | `callsign` | `TEXT DEFAULT ''` | :1506 |
| `wings` | `emoji` | `TEXT DEFAULT ''` | :1507 |
| `wings` | `name` | `TEXT DEFAULT ''` | :1505 |
| `wings` | `num` | `TEXT DEFAULT ''` | :1503 |
| `wings` | `sort_order` | `INTEGER DEFAULT 0` | :1508 |

## 2. Идемпотентные засевы и миграции данных

| Функция | Вызывается из main.py | Назначение (первая строка docstring) | db.py |
|---|---|---|---|
| `backfill_rank_statuses` | — | Разово выдать статусы по текущим званиям всех пилотов (войска и админ-звания). | :6923 |
| `ensure_achievements` | ✅ | Идемпотентно засевает награды-уровни достижений и синхронизирует их. | :15008 |
| `ensure_base_status` | — | Базовый статус «Турист» для каждого нового игрока. | :7306 |
| `ensure_base_statuses` | — | Создаёт базовые статусы иерархии, если их нет. | :7261 |
| `ensure_berry_candy_recipe` | — | Рецепт «Леденец из ягод»: черника + малина + сахар. Создаётся скрытым: | :10976 |
| `ensure_clan_building` | — | — | :17121 |
| `ensure_clan_cape_item` | — | Клановая накидка: экипировка слота «Клановая накидка». Продаётся в клановой | :10958 |
| `ensure_duel_items` | ✅ | Товары Дома Дуэлей: дуэльные перчатки (отдельный слот) и клубная карта. | :12460 |
| `ensure_dungeon_enemy_drops` | ✅ | Синхронизирует врагов существующего данжа с DEFAULT_DUNGEON (дропы, HP, награды, | :14459 |
| `ensure_dungeon_reservoir_items` | ✅ | Идемпотентно добавляет предметы водохранилища подземелья (v0.12.0). | :14382 |
| `ensure_dungeon_shop_items` | ✅ | Идемпотентно добавляет предметы данжа (зелье в магазин, трофеи) — для существующих БД. | :13990 |
| `ensure_fire_mushroom_pool` | — | Огненный гриб — на прогалину с весом 15; по 1 снимаем с пяти самых редких грибов. Один раз. | :10834 |
| `ensure_fire_tree_items` | — | Предметы пожертвования и талисмана: скрыты, без цены продажи, не на рынке. | :10767 |
| `ensure_firelab_enemies` | ✅ | Идемпотентно засевает врагов Огненного Лабиринта (4 обычных + босс). | :11081 |
| `ensure_firelab_items` | ✅ | Идемпотентно создаёт предметы Фазы 3 «Дней Пламенного Круговорота». | :11129 |
| `ensure_fishing_enemies` | ✅ | Идемпотентно засевает врагов рыбалки (мутировавший моллюск) из MOLLUSK_SEED. | :11403 |
| `ensure_forest_berry_items` | — | Ягоды (горсть) и шкура медведя: предметы-ресурсы вне магазина. Идемпотентно. | :10938 |
| `ensure_forest_berry_pool` | — | Таблица ягод поиска по зонам (как у грибов): шансы правит админ. Засев — один раз. | :10805 |
| `ensure_forest_enemies` | ✅ | Идемпотентно засевает врагов леса (кабан и Белый Волк Севера). | :11049 |
| `ensure_forest_items` | ✅ | Идемпотентно создаёт предметы леса (грибы, добыча кабана, жареные блюда, яд). | :9994 |
| `ensure_forest_mushrooms` | ✅ | Идемпотентно засевает пул грибов леса из FOREST_DEFAULTS. | :10167 |
| `ensure_forest_zones` | ✅ | Разовый перенос старого пула леса в зону поляны и засев пула опушки. | :10410 |
| `ensure_item_rarity_unified` | ✅ | Идемпотентно применяет единую градацию редкости (v0.43.10). | :2296 |
| `ensure_kvp_award` | ✅ | — | :12719 |
| `ensure_kvp_items` | ✅ | Обеспечивает эксклюзивный предмет К.В.П. — «Сержантскую трость». | :12433 |
| `ensure_kvp_user` | — | Гарантирует наличие строки прогресса К.В.П. для игрока. | :12998 |
| `ensure_life_items` | ✅ | Идемпотентно добавляет предметы жилья, мебели, семян, ресурсов и продовольствия. | :14206 |
| `ensure_logging_enemies` | ✅ | Идемпотентно засевает врагов Лесозаготовки (Змея и Неясыть). | :10156 |
| `ensure_logging_items` | ✅ | Идемпотентно создаёт предметы Лесозаготовки (топор, бревна, дропы). | :10113 |
| `ensure_market_license_item` | ✅ | Идемпотентно добавляет «Торговую лицензию» в магазин. | :11983 |
| `ensure_mine_enemies` | ✅ | Идемпотентно засевает врагов копи (Летучая мышь) из MINE_BAT_SEED. | :10104 |
| `ensure_mine_items` | ✅ | Идемпотентно создаёт предметы Железной копи (кирка, руда, самоцветы). | :10072 |
| `ensure_mollusk_items` | ✅ | Идемпотентно создаёт предметы моллюска (из его добычи и готового блюда). | :11409 |
| `ensure_passport_item` | ✅ | Создаёт предмет «Паспорт Нордхайма» (категория «Документы»), если его нет. | :12792 |
| `ensure_player_housing` | — | Возвращает жильё игрока, создавая муниципальную квартиру для пилота при первом обращении. | :14604 |
| `ensure_rank_statuses_for_troops` | — | Выдать статус по текущему званию игрока (по войскам или админ-назначению). | :6911 |
| `ensure_recipe_shop_item` | — | Синхронизирует товар-рецепт «Рецепт: <name>» с рецептом (менеджер). | :15443 |
| `ensure_recipe_shop_items` | ✅ | Создаёт в магазине предметы-рецепты категории 'recipes'. | :16797 |
| `ensure_recipes` | ✅ | Идемпотентно засевает рецепты и синхронизирует уже существующие. | :15293 |
| `ensure_tourist_booklet` | ✅ | Создаёт предмет «Буклет туриста» и награду «Опытный турист», если их нет. | :12755 |
| `ensure_user_recipes_backfill` | ✅ | Разово открывает все рецепты существующим игрокам. | :16947 |
| `ensure_water_fish` | ✅ | Идемпотентно засевает water_fish из дефолтов. Правившие админом строки | :9504 |
| `migrate_legacy_junk` | ✅ | Переносит старые копии мусора (сапог, водоросли) из инвентаря в улов. | :9346 |
| `seed_default_items` | ✅ | Заполняет магазин базовым набором товаров, если он пуст и не было своих товаров. | :12156 |
| `seed_dungeon` | ✅ | — | :12311 |
| `seed_kvp` | ✅ | Создаёт тренировочный данж К.В.П. с врагами (Ефрейтор, Старший сержант), если его нет. | :12382 |
| `seed_locations` | — | Засеивает базовые локации города (Ратуша, Библиотека) как пример управляемого доступа. | :2088 |

## 3. Отдельные скрипты миграций

- `migrate_113.py` — Проверка миграций 0.19.0 на чистой БД: колонки polls, таблица rep_speeches.
- `migrate_113_old.py` — Миграция 0.19.0 поверх БД со старой схемой polls (без closes_at/is_archived).

