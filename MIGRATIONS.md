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
| `awards` | `achievement_key` | `TEXT DEFAULT NULL` | :1574 |
| `awards` | `achievement_level` | `INTEGER DEFAULT 0` | :1575 |
| `awards` | `bonus_attack` | `INTEGER DEFAULT 0` | :1553 |
| `awards` | `bonus_crit` | `INTEGER DEFAULT 0` | :1560 |
| `awards` | `bonus_defense` | `INTEGER DEFAULT 0` | :1554 |
| `awards` | `bonus_dodge` | `INTEGER DEFAULT 0` | :1555 |
| `awards` | `bonus_fishing` | `INTEGER DEFAULT 0` | :1556 |
| `awards` | `bonus_hp` | `INTEGER DEFAULT 0` | :1557 |
| `awards` | `bonus_json` | `TEXT DEFAULT '{}'` | :1576 |
| `awards` | `bonus_report_tax` | `INTEGER DEFAULT 0` | :1564 |
| `awards` | `bonus_shop_discount` | `INTEGER DEFAULT 0` | :1563 |
| `awards` | `image` | `TEXT` | :1552 |
| `awards` | `monthly_nm` | `INTEGER DEFAULT 0` | :1568 |
| `awards` | `reward_nm` | `INTEGER DEFAULT 0` | :1567 |
| `buildings` | `required_status` | `TEXT` | :1284 |
| `clan_buildings` | `building_photo_file_id` | `TEXT` | :2075 |
| `clan_members` | `role` | `TEXT NOT NULL DEFAULT 'member'` | :1286 |
| `clans` | `tree_amber_at` | `TEXT DEFAULT NULL` | :1623 |
| `dungeon_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1463 |
| `dungeon_enemies` | `admin_tuned` | `INTEGER DEFAULT 0` | :1501 |
| `dungeon_enemies` | `armor` | `INTEGER DEFAULT 0` | :1459 |
| `dungeon_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1761 |
| `dungeon_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1762 |
| `dungeon_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1461 |
| `dungeon_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1462 |
| `dungeon_enemies` | `damage_max` | `INTEGER DEFAULT 0` | :1458 |
| `dungeon_enemies` | `damage_min` | `INTEGER DEFAULT 0` | :1457 |
| `dungeon_enemies` | `description` | `TEXT` | :1455 |
| `dungeon_enemies` | `dodge` | `INTEGER DEFAULT 0` | :1456 |
| `dungeon_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1460 |
| `dungeon_enemies` | `drops` | `TEXT DEFAULT '[]'` | :1451 |
| `dungeon_enemies` | `effect_resist` | `TEXT DEFAULT NULL` | :1498 |
| `dungeon_enemies` | `frostbite_chance` | `INTEGER DEFAULT 0` | :1763 |
| `dungeon_enemies` | `image` | `TEXT` | :1452 |
| `dungeon_enemies` | `poison_chance` | `INTEGER DEFAULT 0` | :1453 |
| `dungeon_enemies` | `poison_dmg` | `INTEGER DEFAULT 0` | :1454 |
| `dungeons` | `is_training` | `INTEGER DEFAULT 0` | :1749 |
| `dungeons` | `photo_dawn` | `TEXT` | :1514 |
| `dungeons` | `photo_day` | `TEXT` | :1515 |
| `dungeons` | `photo_night` | `TEXT` | :1517 |
| `dungeons` | `photo_rope` | `TEXT` | :1520 |
| `dungeons` | `photo_sunset` | `TEXT` | :1516 |
| `dungeons` | `photo_water` | `TEXT` | :1519 |
| `dungeons` | `rooms_map` | `TEXT` | :1768 |
| `fire_lab_sessions` | `boss_encounters` | `INTEGER DEFAULT 0` | :2082 |
| `fire_lab_sessions` | `effects_json` | `TEXT DEFAULT NULL` | :2081 |
| `fire_lab_sessions` | `enemy_json` | `TEXT DEFAULT NULL` | :2080 |
| `fire_lab_sessions` | `fish_used` | `INTEGER DEFAULT 0` | :2083 |
| `fire_lab_sessions` | `last_active_at` | `TIMESTAMP` | :2089 |
| `fire_lab_sessions` | `tree_open` | `INTEGER DEFAULT 0` | :2087 |
| `fire_lab_sessions` | `well_open` | `INTEGER DEFAULT 0` | :2085 |
| `firelab_enemies` | `armor` | `INTEGER DEFAULT 0` | :2079 |
| `firelab_enemies` | `on_hit_effects` | `TEXT DEFAULT NULL` | :2078 |
| `fish_catches` | `expires_at` | `TIMESTAMP` | :1613 |
| `fish_catches` | `kind` | `TEXT DEFAULT 'fish'` | :1774 |
| `fishing_enemies` | `armor` | `INTEGER DEFAULT 0` | :1474 |
| `fishing_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1472 |
| `fishing_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1473 |
| `forest_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1468 |
| `forest_enemies` | `armor` | `INTEGER DEFAULT 0` | :1464 |
| `forest_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1470 |
| `forest_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1471 |
| `forest_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1466 |
| `forest_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1467 |
| `forest_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1465 |
| `forest_mushrooms` | `zone` | `TEXT DEFAULT 'clearing'` | :1667 |
| `housing_slots` | `embedded` | `INTEGER DEFAULT 0` | :1700 |
| `inventory` | `expires_at` | `TIMESTAMP` | :1608 |
| `inventory` | `plant_data` | `TEXT` | :1610 |
| `inventory` | `shop_qty` | `INTEGER DEFAULT 0` | :1810 |
| `items` | `armor` | `INTEGER DEFAULT 0` | :1317 |
| `items` | `crit_chance` | `INTEGER DEFAULT 0` | :1320 |
| `items` | `crit_mult` | `REAL DEFAULT 0` | :1321 |
| `items` | `cure_frostbite` | `INTEGER DEFAULT 0` | :1765 |
| `items` | `cure_poison` | `INTEGER DEFAULT 0` | :1502 |
| `items` | `damage` | `INTEGER DEFAULT 0` | :1449 |
| `items` | `dodge_bonus` | `INTEGER DEFAULT 0` | :1798 |
| `items` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1802 |
| `items` | `drink_effect` | `TEXT DEFAULT NULL` | :1596 |
| `items` | `equip_slot` | `TEXT` | :1323 |
| `items` | `heal` | `INTEGER DEFAULT 0` | :1450 |
| `items` | `heal_bonus_pct` | `INTEGER DEFAULT 0` | :1797 |
| `items` | `housing_slots` | `INTEGER` | :2018 |
| `items` | `housing_type` | `TEXT` | :2017 |
| `items` | `loot_only` | `INTEGER DEFAULT 0` | :2023 |
| `items` | `market_ok` | `INTEGER DEFAULT 0` | :1771 |
| `items` | `plant_name` | `TEXT` | :1781 |
| `items` | `regen` | `INTEGER DEFAULT 0` | :1512 |
| `items` | `regen_turns` | `INTEGER DEFAULT 0` | :1801 |
| `items` | `required_status` | `TEXT` | :1283 |
| `items` | `restock_enabled` | `INTEGER DEFAULT 0` | :1805 |
| `items` | `restock_target` | `INTEGER DEFAULT 0` | :1806 |
| `items` | `shop_limit` | `INTEGER DEFAULT 0` | :1809 |
| `items` | `weapon_effect` | `TEXT` | :1792 |
| `items` | `weapon_effect_chance` | `INTEGER DEFAULT 0` | :1793 |
| `items` | `weapon_effect_dmg` | `INTEGER DEFAULT 0` | :1794 |
| `locations` | `clearing_photo` | `TEXT DEFAULT NULL` | :1651 |
| `locations` | `fire_photo` | `TEXT DEFAULT NULL` | :1649 |
| `locations` | `glade_photo` | `TEXT DEFAULT NULL` | :1650 |
| `locations` | `logging_photo` | `TEXT DEFAULT NULL` | :1662 |
| `locations` | `mine_level2_photo` | `TEXT DEFAULT NULL` | :1655 |
| `locations` | `mine_level3_photo` | `TEXT DEFAULT NULL` | :1656 |
| `locations` | `mine_level_photo` | `TEXT DEFAULT NULL` | :1654 |
| `locations` | `photo_dawn` | `TEXT` | :1504 |
| `locations` | `photo_day` | `TEXT` | :1505 |
| `locations` | `photo_night` | `TEXT` | :1507 |
| `locations` | `photo_sunset` | `TEXT` | :1506 |
| `locations` | `preview_photo` | `TEXT` | :1503 |
| `locations` | `season_photos` | `TEXT DEFAULT NULL` | :1646 |
| `locations` | `storage_photo` | `TEXT DEFAULT NULL` | :1658 |
| `locations` | `visits` | `INTEGER DEFAULT 0` | :1509 |
| `logging_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1489 |
| `logging_enemies` | `armor` | `INTEGER DEFAULT 0` | :1485 |
| `logging_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1487 |
| `logging_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1488 |
| `logging_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1486 |
| `market_fish` | `base_price` | `INTEGER DEFAULT 0` | :1752 |
| `market_items` | `qty` | `INTEGER DEFAULT 1` | :1755 |
| `market_items` | `shop_qty` | `INTEGER DEFAULT 0` | :1757 |
| `mine_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1480 |
| `mine_enemies` | `armor` | `INTEGER DEFAULT 0` | :1476 |
| `mine_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1481 |
| `mine_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1482 |
| `mine_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1478 |
| `mine_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1479 |
| `mine_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1477 |
| `nii_reports` | `photo2_file_id` | `TEXT DEFAULT NULL` | :1578 |
| `park_statues` | `season_images` | `TEXT` | :1521 |
| `player_dungeon_run` | `loot_nm` | `INTEGER DEFAULT 0` | :1436 |
| `player_dungeon_run` | `started_at` | `TIMESTAMP DEFAULT CURRENT_TIMESTAMP` | :1437 |
| `player_housing` | `expansions_installed` | `INTEGER DEFAULT 0` | :1702 |
| `player_housing` | `housing_label` | `TEXT` | :2019 |
| `player_housing` | `housing_slots` | `INTEGER` | :2020 |
| `player_housing` | `tax_last_check` | `TEXT DEFAULT NULL` | :1753 |
| `player_housing` | `tax_unpaid_months` | `INTEGER DEFAULT 0` | :1754 |
| `polls` | `archived_day` | `TEXT DEFAULT ''` | :1718 |
| `polls` | `closed_at` | `TIMESTAMP` | :1606 |
| `polls` | `closed_by` | `INTEGER` | :1605 |
| `polls` | `closes_at` | `TIMESTAMP` | :1707 |
| `polls` | `is_archived` | `INTEGER DEFAULT 0` | :1717 |
| `reports` | `credited_troops` | `INTEGER` | :1328 |
| `reports` | `paid` | `INTEGER DEFAULT 0` | :1335 |
| `reports` | `reject_reason` | `TEXT` | :1341 |
| `reports` | `reviewed_at` | `TEXT` | :1345 |
| `reports` | `reviewed_by_name` | `TEXT` | :1342 |
| `reports` | `total_troops` | `INTEGER DEFAULT 0` | :1326 |
| `snow_defense` | `fort_icy` | `INTEGER NOT NULL DEFAULT 0` | :1533 |
| `statuses` | `sort_order` | `INTEGER DEFAULT 0` | :1285 |
| `users` | `about` | `TEXT DEFAULT ''` | :1311 |
| `users` | `active_buff_day` | `TEXT` | :1536 |
| `users` | `alcohol_strong_used_day` | `TEXT DEFAULT NULL` | :1600 |
| `users` | `alcohol_strong_used_today` | `INTEGER DEFAULT 0` | :1599 |
| `users` | `alcohol_weak_used_day` | `TEXT DEFAULT NULL` | :1598 |
| `users` | `alcohol_weak_used_today` | `INTEGER DEFAULT 0` | :1597 |
| `users` | `ap_recovery_day` | `TEXT DEFAULT NULL` | :1592 |
| `users` | `ap_restored_day` | `TEXT DEFAULT NULL` | :1440 |
| `users` | `ap_restored_today` | `INTEGER DEFAULT 0` | :1441 |
| `users` | `arm_hurt_left` | `INTEGER DEFAULT 0` | :1538 |
| `users` | `artel_quest_done` | `INTEGER NOT NULL DEFAULT 0` | :1534 |
| `users` | `beer_used_day` | `TEXT DEFAULT NULL` | :1595 |
| `users` | `beer_used_today` | `INTEGER DEFAULT 0` | :1594 |
| `users` | `callsign` | `TEXT` | :1528 |
| `users` | `callsign_free_used` | `INTEGER DEFAULT 0` | :1751 |
| `users` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1914 |
| `users` | `dodge_buff_until` | `TEXT DEFAULT NULL` | :1913 |
| `users` | `duel_losses` | `INTEGER DEFAULT 0` | :1445 |
| `users` | `duel_rating` | `INTEGER DEFAULT 0` | :1443 |
| `users` | `duel_wins` | `INTEGER DEFAULT 0` | :1444 |
| `users` | `equipment` | `TEXT DEFAULT '{}'` | :1312 |
| `users` | `fish_sold_day` | `TEXT DEFAULT NULL` | :1627 |
| `users` | `fish_sold_today` | `INTEGER DEFAULT 0` | :1628 |
| `users` | `fishing_bait` | `TEXT DEFAULT ''` | :1526 |
| `users` | `forest_attempts_since_boar` | `INTEGER DEFAULT 0` | :1630 |
| `users` | `forest_attempts_since_wolf` | `INTEGER DEFAULT 0` | :1632 |
| `users` | `forest_sold_day` | `TEXT DEFAULT NULL` | :1642 |
| `users` | `forest_sold_today` | `INTEGER DEFAULT 0` | :1643 |
| `users` | `fountain_used_day` | `TEXT DEFAULT NULL` | :1615 |
| `users` | `fountain_used_today` | `INTEGER DEFAULT 0` | :1616 |
| `users` | `frost_day` | `TEXT` | :1531 |
| `users` | `frost_hits` | `INTEGER DEFAULT 0` | :1530 |
| `users` | `gather_buff_left` | `INTEGER NOT NULL DEFAULT 0` | :1535 |
| `users` | `gender` | `TEXT` | :1529 |
| `users` | `lang` | `TEXT DEFAULT 'ru'` | :1289 |
| `users` | `lantern_amber_at` | `TEXT DEFAULT NULL` | :1621 |
| `users` | `lantern_medit_day` | `TEXT DEFAULT NULL` | :1620 |
| `users` | `last_active` | `REAL DEFAULT 0` | :1448 |
| `users` | `last_salary_date` | `TIMESTAMP` | :1315 |
| `users` | `legioner` | `INTEGER DEFAULT 0` | :1960 |
| `users` | `logging_attempts_since_owl` | `INTEGER DEFAULT 0` | :1639 |
| `users` | `logging_attempts_since_snake` | `INTEGER DEFAULT 0` | :1638 |
| `users` | `market_license_expires` | `TEXT DEFAULT NULL` | :1750 |
| `users` | `mine_attempts_since_bat` | `INTEGER DEFAULT 0` | :1635 |
| `users` | `notify_enabled` | `INTEGER DEFAULT 1` | :1309 |
| `users` | `profile_public` | `INTEGER DEFAULT 1` | :1310 |
| `users` | `promoted_rank` | `TEXT` | :1288 |
| `users` | `salary` | `INTEGER DEFAULT 0` | :1313 |
| `users` | `salary_debt` | `INTEGER DEFAULT 0` | :1316 |
| `users` | `salary_period_days` | `INTEGER DEFAULT 7` | :1314 |
| `users` | `seaweed_used_day` | `TEXT DEFAULT NULL` | :1589 |
| `users` | `seaweed_used_today` | `INTEGER DEFAULT 0` | :1588 |
| `users` | `shower_used_day` | `TEXT DEFAULT NULL` | :1618 |
| `users` | `shower_used_today` | `INTEGER DEFAULT 0` | :1625 |
| `users` | `snow_misses` | `INTEGER DEFAULT 0` | :1532 |
| `users` | `special_blocked_until` | `TEXT DEFAULT NULL` | :1603 |
| `users` | `special_fails_today` | `INTEGER DEFAULT 0` | :1602 |
| `users` | `wing` | `TEXT` | :1957 |
| `users` | `xp_balance` | `INTEGER DEFAULT 0` | :1293 |
| `water_fish` | `excluded` | `INTEGER DEFAULT 0` | :1524 |
| `water_fish` | `kind` | `TEXT DEFAULT 'fish'` | :1775 |
| `water_fish` | `super_rare` | `INTEGER DEFAULT 0` | :1778 |
| `wings` | `abbr` | `TEXT DEFAULT ''` | :1582 |
| `wings` | `callsign` | `TEXT DEFAULT ''` | :1584 |
| `wings` | `emoji` | `TEXT DEFAULT ''` | :1585 |
| `wings` | `name` | `TEXT DEFAULT ''` | :1583 |
| `wings` | `num` | `TEXT DEFAULT ''` | :1581 |
| `wings` | `sort_order` | `INTEGER DEFAULT 0` | :1586 |

## 2. Идемпотентные засевы и миграции данных

| Функция | Вызывается из main.py | Назначение (первая строка docstring) | db.py |
|---|---|---|---|
| `backfill_rank_statuses` | — | Разово выдать статусы по текущим званиям всех пилотов (войска и админ-звания). | :7703 |
| `ensure_achievements` | ✅ | Идемпотентно засевает награды-уровни достижений и синхронизирует их. | :16969 |
| `ensure_base_status` | — | Базовый статус «Турист» для каждого нового игрока. | :8086 |
| `ensure_base_statuses` | — | Создаёт базовые статусы иерархии, если их нет. | :8041 |
| `ensure_berry_candy_recipe` | — | Рецепт «Леденец из ягод»: черника + малина + сахар. Создаётся скрытым: | :12806 |
| `ensure_bookshelf_item` | ✅ | Книжный шкаф — расширение жилья (покупается в магазине, идемпотентно). | :19343 |
| `ensure_clan_building` | — | — | :19985 |
| `ensure_clan_cape_item` | — | Клановая накидка: экипировка слота «Клановая накидка». Продаётся в клановой | :12788 |
| `ensure_cooked_base_dishes` | ✅ | Создаёт предметы шести базовых блюд и синхронизирует лечение и цены с COOKED_BASE_DISHES. | :12389 |
| `ensure_cutting_book` | ✅ | Книга разделки для клановой библиотеки + эксклюзивный рецепт «Рыбный стейк с грибным соусом». | :19480 |
| `ensure_cutting_items` | ✅ | Продукты разделки (требуха, ломтики, филе) — ресурсы вне магазина (идемпотентно). | :19239 |
| `ensure_cutting_recipes` | ✅ | Создаёт рецепты разделки как товары магазина (идемпотентно). | :19225 |
| `ensure_duel_items` | ✅ | Товары Дома Дуэлей: дуэльные перчатки (отдельный слот) и клубная карта. | :14291 |
| `ensure_dungeon_enemy_drops` | ✅ | Синхронизирует врагов существующего данжа с DEFAULT_DUNGEON (дропы, HP, награды, | :16395 |
| `ensure_dungeon_reservoir_items` | ✅ | Идемпотентно добавляет предметы водохранилища подземелья (v0.12.0). | :16339 |
| `ensure_dungeon_shop_items` | ✅ | Идемпотентно добавляет предметы данжа (зелье в магазин, трофеи) — для существующих БД. | :15957 |
| `ensure_fire_mushroom_pool` | — | Огненный гриб — на прогалину с весом 15; по 1 снимаем с пяти самых редких грибов. Один раз. | :12644 |
| `ensure_fire_tree_items` | — | Предметы пожертвования и талисмана: скрыты, без цены продажи, не на рынке. | :12576 |
| `ensure_firelab_enemies` | ✅ | Идемпотентно засевает врагов Огненного Лабиринта (4 обычных + босс). | :12911 |
| `ensure_firelab_items` | ✅ | Идемпотентно создаёт предметы Фазы 3 «Дней Пламенного Круговорота». | :12959 |
| `ensure_fishing_enemies` | ✅ | Идемпотентно засевает врагов рыбалки (мутировавший моллюск) из MOLLUSK_SEED. | :13233 |
| `ensure_forest_berry_items` | — | Ягоды (горсть) и шкура медведя: предметы-ресурсы вне магазина. Идемпотентно. | :12768 |
| `ensure_forest_berry_pool` | — | Таблица ягод поиска по зонам (как у грибов): шансы правит админ. Засев — один раз. | :12614 |
| `ensure_forest_enemies` | ✅ | Идемпотентно засевает врагов леса (кабан и Белый Волк Севера). | :12879 |
| `ensure_forest_items` | ✅ | Идемпотентно создаёт предметы леса (грибы, добыча кабана, жареные блюда, яд). | :11422 |
| `ensure_forest_mushrooms` | ✅ | Идемпотентно засевает пул грибов леса из FOREST_DEFAULTS. | :11588 |
| `ensure_forest_zones` | ✅ | Разовый перенос старого пула леса в зону поляны и засев пула опушки. | :11894 |
| `ensure_fried_firewood_v1` | ✅ | Однократно: жареные блюда требуют пак дров, лечат на 15% сильнее и продаются на +10 НМ. | :12220 |
| `ensure_frost_location_blocks` | — | Добавляет «ледяную глыбу» в блокирующие состояния нужных мест (разово, идемпотентно). | :9079 |
| `ensure_gandalf_achievement` | ✅ | Ачивка «Гендальф»: переносит старую награду, один раз выдаёт по «Мука», ведёт user_achievements. | :14661 |
| `ensure_glade_basic_only` | ✅ | Однократно: опушка — только базовые грибы и ягоды, без ядовитого. | :12184 |
| `ensure_item_rarity_unified` | ✅ | Идемпотентно применяет единую градацию редкости (v0.43.10). | :2556 |
| `ensure_kitchen_recipes_v2` | ✅ | Однократно: пак дров в рецептах кухни (пироги, настойки, энергетик, леденец). | :12260 |
| `ensure_kvp_award` | ✅ | — | :14550 |
| `ensure_kvp_items` | ✅ | Обеспечивает эксклюзивный предмет К.В.П. — «Сержантскую трость». | :14264 |
| `ensure_kvp_user` | — | Гарантирует наличие строки прогресса К.В.П. для игрока. | :14920 |
| `ensure_life_items` | ✅ | Идемпотентно добавляет предметы жилья, мебели, семян, ресурсов и продовольствия. | :16174 |
| `ensure_logging_enemies` | ✅ | Идемпотентно засевает врагов Лесозаготовки (Змея и Неясыть). | :11577 |
| `ensure_logging_items` | ✅ | Идемпотентно создаёт предметы Лесозаготовки (топор, бревна, дропы). | :11534 |
| `ensure_market_license_item` | ✅ | Идемпотентно добавляет «Торговую лицензию» в магазин. | :13814 |
| `ensure_mine_enemies` | ✅ | Идемпотентно засевает врагов копи (Летучая мышь) из MINE_BAT_SEED. | :11523 |
| `ensure_mine_items` | ✅ | Идемпотентно создаёт предметы Железной копи (кирка, руда, самоцветы). | :11491 |
| `ensure_mollusk_items` | ✅ | Идемпотентно создаёт предметы моллюска (из его добычи и готового блюда). | :13239 |
| `ensure_mushroom_book` | ✅ | Книга «Основы грибной кухни Том 1»: три блюда из грибных расходников и эксклюзивное соте. | :19550 |
| `ensure_passport_item` | ✅ | Создаёт предмет «Паспорт Нордхайма» (категория «Документы»), если его нет. | :14714 |
| `ensure_player_housing` | — | Возвращает жильё игрока, создавая муниципальную квартиру для пилота при первом обращении. | :16540 |
| `ensure_processing_book` | ✅ | Создаёт книгу переработки, эксклюзивный рецепт настоя и предмет настоя (идемпотентно). | :19301 |
| `ensure_processing_recipes` | ✅ | Создаёт четыре рецепта переработки как товары магазина (идемпотентно). | :19272 |
| `ensure_rank_statuses_for_troops` | — | Выдать статус по текущему званию игрока (по войскам или админ-назначению). | :7691 |
| `ensure_recipe_shop_item` | — | Синхронизирует товар-рецепт «Рецепт: <name>» с рецептом (менеджер). | :17523 |
| `ensure_recipe_shop_items` | ✅ | Создаёт в магазине предметы-рецепты категории 'recipes'. | :19058 |
| `ensure_recipes` | ✅ | Идемпотентно засевает рецепты и синхронизирует уже существующие. | :17373 |
| `ensure_snake_meat_v1` | ✅ | Однократно: змея лесозаготовки даёт мясо как кабан (50%) — дописываем дроп в уже засеянную базу. | :19252 |
| `ensure_themed_books` | ✅ | Книги «Основы рыбной/мясной кухни Севера»: три базовых блюда и эксклюзивное блюдо с регенерацией. | :19621 |
| `ensure_tourist_booklet` | ✅ | Создаёт предмет «Буклет туриста» и награду «Опытный турист», если их нет. | :14586 |
| `ensure_user_recipes_backfill` | ✅ | Разово открывает все рецепты существующим игрокам. | :19811 |
| `ensure_water_fish` | ✅ | Идемпотентно засевает water_fish из дефолтов. Правившие админом строки | :10958 |
| `ensure_winter_forest` | ✅ | Создаёт зимние грибы, ягоды и ингредиенты переработки и кладёт их в зимние пулы. | :12143 |
| `migrate_legacy_junk` | ✅ | Переносит старые копии мусора (сапог, водоросли) из инвентаря в улов. | :10751 |
| `seed_default_items` | ✅ | Заполняет магазин базовым набором товаров, если он пуст и не было своих товаров. | :13987 |
| `seed_dungeon` | ✅ | — | :14142 |
| `seed_kvp` | ✅ | Создаёт тренировочный данж К.В.П. с врагами (Ефрейтор, Старший сержант), если его нет. | :14213 |
| `seed_locations` | — | Засеивает базовые локации города (Ратуша, Библиотека) как пример управляемого доступа. | :2325 |

## 3. Отдельные скрипты миграций

- `migrate_113.py` — Проверка миграций 0.19.0 на чистой БД: колонки polls, таблица rep_speeches.
- `migrate_113_old.py` — Миграция 0.19.0 поверх БД со старой схемой polls (без closes_at/is_archived).

