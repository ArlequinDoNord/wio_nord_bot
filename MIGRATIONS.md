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

Всего вызовов: **229**; таблиц: **36**.

| Таблица | Колонка | Тип / значение по умолчанию | db.py |
|---|---|---|---|
| `awards` | `achievement_key` | `TEXT DEFAULT NULL` | :1576 |
| `awards` | `achievement_level` | `INTEGER DEFAULT 0` | :1577 |
| `awards` | `bonus_attack` | `INTEGER DEFAULT 0` | :1555 |
| `awards` | `bonus_crit` | `INTEGER DEFAULT 0` | :1562 |
| `awards` | `bonus_defense` | `INTEGER DEFAULT 0` | :1556 |
| `awards` | `bonus_dodge` | `INTEGER DEFAULT 0` | :1557 |
| `awards` | `bonus_fishing` | `INTEGER DEFAULT 0` | :1558 |
| `awards` | `bonus_hp` | `INTEGER DEFAULT 0` | :1559 |
| `awards` | `bonus_json` | `TEXT DEFAULT '{}'` | :1578 |
| `awards` | `bonus_report_tax` | `INTEGER DEFAULT 0` | :1566 |
| `awards` | `bonus_shop_discount` | `INTEGER DEFAULT 0` | :1565 |
| `awards` | `image` | `TEXT` | :1554 |
| `awards` | `monthly_nm` | `INTEGER DEFAULT 0` | :1570 |
| `awards` | `reward_nm` | `INTEGER DEFAULT 0` | :1569 |
| `buildings` | `required_status` | `TEXT` | :1284 |
| `city_storage_log` | `item_name` | `TEXT DEFAULT NULL` | :1915 |
| `clan_buildings` | `building_photo_file_id` | `TEXT` | :2140 |
| `clan_buildings` | `land_tax_last_check` | `TEXT DEFAULT NULL` | :2144 |
| `clan_buildings` | `land_tax_unpaid` | `INTEGER DEFAULT 0` | :2145 |
| `clan_members` | `role` | `TEXT NOT NULL DEFAULT 'member'` | :1286 |
| `clans` | `tree_amber_at` | `TEXT DEFAULT NULL` | :1625 |
| `cube_progress` | `entry_intro_shown` | `INTEGER NOT NULL DEFAULT 0` | :1657 |
| `dungeon_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1463 |
| `dungeon_enemies` | `admin_tuned` | `INTEGER DEFAULT 0` | :1501 |
| `dungeon_enemies` | `armor` | `INTEGER DEFAULT 0` | :1459 |
| `dungeon_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1811 |
| `dungeon_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1812 |
| `dungeon_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1461 |
| `dungeon_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1462 |
| `dungeon_enemies` | `damage_max` | `INTEGER DEFAULT 0` | :1458 |
| `dungeon_enemies` | `damage_min` | `INTEGER DEFAULT 0` | :1457 |
| `dungeon_enemies` | `description` | `TEXT` | :1455 |
| `dungeon_enemies` | `dodge` | `INTEGER DEFAULT 0` | :1456 |
| `dungeon_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1460 |
| `dungeon_enemies` | `drops` | `TEXT DEFAULT '[]'` | :1451 |
| `dungeon_enemies` | `effect_resist` | `TEXT DEFAULT NULL` | :1498 |
| `dungeon_enemies` | `frostbite_chance` | `INTEGER DEFAULT 0` | :1813 |
| `dungeon_enemies` | `image` | `TEXT` | :1452 |
| `dungeon_enemies` | `poison_chance` | `INTEGER DEFAULT 0` | :1453 |
| `dungeon_enemies` | `poison_dmg` | `INTEGER DEFAULT 0` | :1454 |
| `dungeons` | `is_training` | `INTEGER DEFAULT 0` | :1799 |
| `dungeons` | `photo_dawn` | `TEXT` | :1514 |
| `dungeons` | `photo_day` | `TEXT` | :1515 |
| `dungeons` | `photo_night` | `TEXT` | :1517 |
| `dungeons` | `photo_rope` | `TEXT` | :1520 |
| `dungeons` | `photo_sunset` | `TEXT` | :1516 |
| `dungeons` | `photo_water` | `TEXT` | :1519 |
| `dungeons` | `rooms_map` | `TEXT` | :1820 |
| `fire_lab_sessions` | `boss_encounters` | `INTEGER DEFAULT 0` | :2150 |
| `fire_lab_sessions` | `effects_json` | `TEXT DEFAULT NULL` | :2149 |
| `fire_lab_sessions` | `enemy_json` | `TEXT DEFAULT NULL` | :2148 |
| `fire_lab_sessions` | `fish_used` | `INTEGER DEFAULT 0` | :2151 |
| `fire_lab_sessions` | `last_active_at` | `TIMESTAMP` | :2157 |
| `fire_lab_sessions` | `tree_open` | `INTEGER DEFAULT 0` | :2155 |
| `fire_lab_sessions` | `well_open` | `INTEGER DEFAULT 0` | :2153 |
| `firelab_enemies` | `armor` | `INTEGER DEFAULT 0` | :2147 |
| `firelab_enemies` | `on_hit_effects` | `TEXT DEFAULT NULL` | :2146 |
| `fish_catches` | `expires_at` | `TIMESTAMP` | :1615 |
| `fish_catches` | `kind` | `TEXT DEFAULT 'fish'` | :1826 |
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
| `forest_mushrooms` | `zone` | `TEXT DEFAULT 'clearing'` | :1717 |
| `housing_slots` | `embedded` | `INTEGER DEFAULT 0` | :1750 |
| `inventory` | `expires_at` | `TIMESTAMP` | :1610 |
| `inventory` | `plant_data` | `TEXT` | :1612 |
| `inventory` | `shop_qty` | `INTEGER DEFAULT 0` | :1866 |
| `item_transfers` | `item_name` | `TEXT DEFAULT NULL` | :1914 |
| `items` | `armor` | `INTEGER DEFAULT 0` | :1317 |
| `items` | `battle_dodge_pct` | `INTEGER DEFAULT 0` | :1817 |
| `items` | `crit_chance` | `INTEGER DEFAULT 0` | :1320 |
| `items` | `crit_mult` | `REAL DEFAULT 0` | :1321 |
| `items` | `cure_frostbite` | `INTEGER DEFAULT 0` | :1815 |
| `items` | `cure_poison` | `INTEGER DEFAULT 0` | :1502 |
| `items` | `damage` | `INTEGER DEFAULT 0` | :1449 |
| `items` | `dodge_bonus` | `INTEGER DEFAULT 0` | :1854 |
| `items` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1858 |
| `items` | `drink_effect` | `TEXT DEFAULT NULL` | :1598 |
| `items` | `equip_slot` | `TEXT` | :1323 |
| `items` | `heal` | `INTEGER DEFAULT 0` | :1450 |
| `items` | `heal_bonus_pct` | `INTEGER DEFAULT 0` | :1853 |
| `items` | `housing_slots` | `INTEGER` | :2083 |
| `items` | `housing_type` | `TEXT` | :2082 |
| `items` | `loot_only` | `INTEGER DEFAULT 0` | :2088 |
| `items` | `market_ok` | `INTEGER DEFAULT 0` | :1823 |
| `items` | `plant_name` | `TEXT` | :1833 |
| `items` | `regen` | `INTEGER DEFAULT 0` | :1512 |
| `items` | `regen_turns` | `INTEGER DEFAULT 0` | :1857 |
| `items` | `required_status` | `TEXT` | :1283 |
| `items` | `restock_enabled` | `INTEGER DEFAULT 0` | :1861 |
| `items` | `restock_target` | `INTEGER DEFAULT 0` | :1862 |
| `items` | `shop_limit` | `INTEGER DEFAULT 0` | :1865 |
| `items` | `weapon_effect` | `TEXT` | :1844 |
| `items` | `weapon_effect2` | `TEXT` | :1848 |
| `items` | `weapon_effect2_chance` | `INTEGER DEFAULT 0` | :1849 |
| `items` | `weapon_effect2_dmg` | `INTEGER DEFAULT 0` | :1850 |
| `items` | `weapon_effect_chance` | `INTEGER DEFAULT 0` | :1845 |
| `items` | `weapon_effect_dmg` | `INTEGER DEFAULT 0` | :1846 |
| `locations` | `artel_photo` | `TEXT DEFAULT NULL` | :1712 |
| `locations` | `clearing_photo` | `TEXT DEFAULT NULL` | :1700 |
| `locations` | `fire_photo` | `TEXT DEFAULT NULL` | :1651 |
| `locations` | `glade_photo` | `TEXT DEFAULT NULL` | :1699 |
| `locations` | `logging_photo` | `TEXT DEFAULT NULL` | :1711 |
| `locations` | `mine_level2_photo` | `TEXT DEFAULT NULL` | :1704 |
| `locations` | `mine_level3_photo` | `TEXT DEFAULT NULL` | :1705 |
| `locations` | `mine_level_photo` | `TEXT DEFAULT NULL` | :1703 |
| `locations` | `newyear_photo` | `TEXT DEFAULT NULL` | :1652 |
| `locations` | `photo_dawn` | `TEXT` | :1504 |
| `locations` | `photo_day` | `TEXT` | :1505 |
| `locations` | `photo_night` | `TEXT` | :1507 |
| `locations` | `photo_sunset` | `TEXT` | :1506 |
| `locations` | `preview_photo` | `TEXT` | :1503 |
| `locations` | `season_photos` | `TEXT DEFAULT NULL` | :1648 |
| `locations` | `storage_photo` | `TEXT DEFAULT NULL` | :1707 |
| `locations` | `visits` | `INTEGER DEFAULT 0` | :1509 |
| `logging_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1489 |
| `logging_enemies` | `armor` | `INTEGER DEFAULT 0` | :1485 |
| `logging_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1487 |
| `logging_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1488 |
| `logging_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1486 |
| `market_fish` | `base_price` | `INTEGER DEFAULT 0` | :1802 |
| `market_items` | `qty` | `INTEGER DEFAULT 1` | :1805 |
| `market_items` | `shop_qty` | `INTEGER DEFAULT 0` | :1807 |
| `mine_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1480 |
| `mine_enemies` | `armor` | `INTEGER DEFAULT 0` | :1476 |
| `mine_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1481 |
| `mine_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1482 |
| `mine_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1478 |
| `mine_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1479 |
| `mine_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1477 |
| `nii_reports` | `photo2_file_id` | `TEXT DEFAULT NULL` | :1580 |
| `park_statues` | `season_images` | `TEXT` | :1521 |
| `player_dungeon_run` | `loot_nm` | `INTEGER DEFAULT 0` | :1436 |
| `player_dungeon_run` | `started_at` | `TIMESTAMP DEFAULT CURRENT_TIMESTAMP` | :1437 |
| `player_housing` | `expansions_installed` | `INTEGER DEFAULT 0` | :1752 |
| `player_housing` | `housing_label` | `TEXT` | :2084 |
| `player_housing` | `housing_slots` | `INTEGER` | :2085 |
| `player_housing` | `tax_last_check` | `TEXT DEFAULT NULL` | :1803 |
| `player_housing` | `tax_unpaid_months` | `INTEGER DEFAULT 0` | :1804 |
| `polls` | `archived_day` | `TEXT DEFAULT ''` | :1768 |
| `polls` | `closed_at` | `TIMESTAMP` | :1608 |
| `polls` | `closed_by` | `INTEGER` | :1607 |
| `polls` | `closes_at` | `TIMESTAMP` | :1757 |
| `polls` | `is_archived` | `INTEGER DEFAULT 0` | :1767 |
| `reports` | `credited_troops` | `INTEGER` | :1328 |
| `reports` | `paid` | `INTEGER DEFAULT 0` | :1335 |
| `reports` | `reject_reason` | `TEXT` | :1341 |
| `reports` | `reviewed_at` | `TEXT` | :1345 |
| `reports` | `reviewed_by_name` | `TEXT` | :1342 |
| `reports` | `total_troops` | `INTEGER DEFAULT 0` | :1326 |
| `snow_defense` | `fort_icy` | `INTEGER NOT NULL DEFAULT 0` | :1533 |
| `snow_rating` | `reached_at` | `TEXT` | :1537 |
| `statuses` | `sort_order` | `INTEGER DEFAULT 0` | :1285 |
| `users` | `about` | `TEXT DEFAULT ''` | :1311 |
| `users` | `active_buff_day` | `TEXT` | :1538 |
| `users` | `alcohol_strong_used_day` | `TEXT DEFAULT NULL` | :1602 |
| `users` | `alcohol_strong_used_today` | `INTEGER DEFAULT 0` | :1601 |
| `users` | `alcohol_weak_used_day` | `TEXT DEFAULT NULL` | :1600 |
| `users` | `alcohol_weak_used_today` | `INTEGER DEFAULT 0` | :1599 |
| `users` | `ap_recovery_day` | `TEXT DEFAULT NULL` | :1594 |
| `users` | `ap_restored_day` | `TEXT DEFAULT NULL` | :1440 |
| `users` | `ap_restored_today` | `INTEGER DEFAULT 0` | :1441 |
| `users` | `arm_hurt_left` | `INTEGER DEFAULT 0` | :1540 |
| `users` | `artel_quest_done` | `INTEGER NOT NULL DEFAULT 0` | :1534 |
| `users` | `axe_quest_done` | `INTEGER NOT NULL DEFAULT 0` | :1536 |
| `users` | `beer_used_day` | `TEXT DEFAULT NULL` | :1597 |
| `users` | `beer_used_today` | `INTEGER DEFAULT 0` | :1596 |
| `users` | `callsign` | `TEXT` | :1528 |
| `users` | `callsign_free_used` | `INTEGER DEFAULT 0` | :1801 |
| `users` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1979 |
| `users` | `dodge_buff_until` | `TEXT DEFAULT NULL` | :1978 |
| `users` | `duel_losses` | `INTEGER DEFAULT 0` | :1445 |
| `users` | `duel_rating` | `INTEGER DEFAULT 0` | :1443 |
| `users` | `duel_wins` | `INTEGER DEFAULT 0` | :1444 |
| `users` | `equipment` | `TEXT DEFAULT '{}'` | :1312 |
| `users` | `fish_sold_day` | `TEXT DEFAULT NULL` | :1629 |
| `users` | `fish_sold_today` | `INTEGER DEFAULT 0` | :1630 |
| `users` | `fishing_bait` | `TEXT DEFAULT ''` | :1526 |
| `users` | `forest_attempts_since_boar` | `INTEGER DEFAULT 0` | :1632 |
| `users` | `forest_attempts_since_wolf` | `INTEGER DEFAULT 0` | :1634 |
| `users` | `forest_sold_day` | `TEXT DEFAULT NULL` | :1644 |
| `users` | `forest_sold_today` | `INTEGER DEFAULT 0` | :1645 |
| `users` | `fountain_used_day` | `TEXT DEFAULT NULL` | :1617 |
| `users` | `fountain_used_today` | `INTEGER DEFAULT 0` | :1618 |
| `users` | `frost_day` | `TEXT` | :1531 |
| `users` | `frost_hits` | `INTEGER DEFAULT 0` | :1530 |
| `users` | `gather_buff_left` | `INTEGER NOT NULL DEFAULT 0` | :1535 |
| `users` | `gender` | `TEXT` | :1529 |
| `users` | `lang` | `TEXT DEFAULT 'ru'` | :1289 |
| `users` | `lantern_amber_at` | `TEXT DEFAULT NULL` | :1623 |
| `users` | `lantern_medit_day` | `TEXT DEFAULT NULL` | :1622 |
| `users` | `last_active` | `REAL DEFAULT 0` | :1448 |
| `users` | `last_salary_date` | `TIMESTAMP` | :1315 |
| `users` | `legioner` | `INTEGER DEFAULT 0` | :2025 |
| `users` | `logging_attempts_since_owl` | `INTEGER DEFAULT 0` | :1641 |
| `users` | `logging_attempts_since_snake` | `INTEGER DEFAULT 0` | :1640 |
| `users` | `market_license_expires` | `TEXT DEFAULT NULL` | :1800 |
| `users` | `mine_attempts_since_bat` | `INTEGER DEFAULT 0` | :1637 |
| `users` | `notify_enabled` | `INTEGER DEFAULT 1` | :1309 |
| `users` | `profile_public` | `INTEGER DEFAULT 1` | :1310 |
| `users` | `promoted_rank` | `TEXT` | :1288 |
| `users` | `salary` | `INTEGER DEFAULT 0` | :1313 |
| `users` | `salary_debt` | `INTEGER DEFAULT 0` | :1316 |
| `users` | `salary_period_days` | `INTEGER DEFAULT 7` | :1314 |
| `users` | `seaweed_used_day` | `TEXT DEFAULT NULL` | :1591 |
| `users` | `seaweed_used_today` | `INTEGER DEFAULT 0` | :1590 |
| `users` | `shower_used_day` | `TEXT DEFAULT NULL` | :1620 |
| `users` | `shower_used_today` | `INTEGER DEFAULT 0` | :1627 |
| `users` | `snow_misses` | `INTEGER DEFAULT 0` | :1532 |
| `users` | `special_blocked_until` | `TEXT DEFAULT NULL` | :1605 |
| `users` | `special_fails_today` | `INTEGER DEFAULT 0` | :1604 |
| `users` | `wing` | `TEXT` | :2022 |
| `users` | `xp_balance` | `INTEGER DEFAULT 0` | :1293 |
| `water_fish` | `excluded` | `INTEGER DEFAULT 0` | :1524 |
| `water_fish` | `kind` | `TEXT DEFAULT 'fish'` | :1827 |
| `water_fish` | `super_rare` | `INTEGER DEFAULT 0` | :1830 |
| `wings` | `abbr` | `TEXT DEFAULT ''` | :1584 |
| `wings` | `callsign` | `TEXT DEFAULT ''` | :1586 |
| `wings` | `emoji` | `TEXT DEFAULT ''` | :1587 |
| `wings` | `name` | `TEXT DEFAULT ''` | :1585 |
| `wings` | `num` | `TEXT DEFAULT ''` | :1583 |
| `wings` | `sort_order` | `INTEGER DEFAULT 0` | :1588 |

## 2. Идемпотентные засевы и миграции данных

| Функция | Вызывается из main.py | Назначение (первая строка docstring) | db.py |
|---|---|---|---|
| `backfill_rank_statuses` | — | Разово выдать статусы по текущим званиям всех пилотов (войска и админ-звания). | :7849 |
| `ensure_achievements` | ✅ | Идемпотентно засевает награды-уровни достижений и синхронизирует их. | :17905 |
| `ensure_base_status` | — | Базовый статус «Турист» для каждого нового игрока. | :8232 |
| `ensure_base_statuses` | — | Создаёт базовые статусы иерархии, если их нет. | :8187 |
| `ensure_battle_potion_slots` | ✅ | Снимает из слотов зелий предметы без боевого эффекта (старый энергетик). Сам предмет остаётся в инвентаре. | :16433 |
| `ensure_berry_candy_recipe` | — | Рецепт «Леденец из ягод»: черника + малина + сахар. Создаётся скрытым: | :13277 |
| `ensure_bookshelf_item` | ✅ | Книжный шкаф — расширение жилья (покупается в магазине, идемпотентно). | :20336 |
| `ensure_clan_building` | — | — | :20978 |
| `ensure_clan_cape_item` | — | Клановая накидка: экипировка слота «Клановая накидка». Продаётся в клановой | :13259 |
| `ensure_cooked_base_dishes` | ✅ | Создаёт предметы шести базовых блюд и синхронизирует лечение и цены с COOKED_BASE_DISHES. | :12860 |
| `ensure_cube_items` | ✅ | Ресурсы полянки куба: снежная костяника (ягода), мерцающий костяной порошок, потусторонняя эссенция. | :16980 |
| `ensure_cube_placeholder_enemies` | ✅ | Заглушки врагов ледяного куба (3 базовых, 3 сильных, саб-босс, главный босс). | :16966 |
| `ensure_cube_pool` | — | Пул комнат куба (коды и типы) — один раз, дальше не меняется. Возвращает число добавленных. | :10405 |
| `ensure_cutting_book` | ✅ | Книга разделки для клановой библиотеки + эксклюзивный рецепт «Рыбный стейк с грибным соусом». | :20473 |
| `ensure_cutting_items` | ✅ | Продукты разделки (требуха, ломтики, филе) — ресурсы вне магазина (идемпотентно). | :20232 |
| `ensure_cutting_recipes` | ✅ | Создаёт рецепты разделки как товары магазина (идемпотентно). | :20218 |
| `ensure_duel_items` | ✅ | Товары Дома Дуэлей: дуэльные перчатки (отдельный слот) и клубная карта. | :14763 |
| `ensure_dungeon_enemy_drops` | ✅ | Синхронизирует врагов существующего данжа с DEFAULT_DUNGEON (дропы, HP, награды, | :17331 |
| `ensure_dungeon_reservoir_items` | ✅ | Идемпотентно добавляет предметы водохранилища подземелья (v0.12.0). | :16849 |
| `ensure_dungeon_shop_items` | ✅ | Идемпотентно добавляет предметы данжа (зелье в магазин, трофеи) — для существующих БД. | :16467 |
| `ensure_fire_mushroom_pool` | — | Огненный гриб — на прогалину с весом 15; по 1 снимаем с пяти самых редких грибов. Один раз. | :13115 |
| `ensure_fire_tree_items` | — | Предметы пожертвования и талисмана: скрыты, без цены продажи, не на рынке. | :13047 |
| `ensure_firelab_enemies` | ✅ | Идемпотентно засевает врагов Огненного Лабиринта (4 обычных + босс). | :13382 |
| `ensure_firelab_items` | ✅ | Идемпотентно создаёт предметы Фазы 3 «Дней Пламенного Круговорота». | :13430 |
| `ensure_fishing_enemies` | ✅ | Идемпотентно засевает врагов рыбалки (мутировавший моллюск) из MOLLUSK_SEED. | :13704 |
| `ensure_forest_berry_items` | — | Ягоды (горсть) и шкура медведя: предметы-ресурсы вне магазина. Идемпотентно. | :13239 |
| `ensure_forest_berry_pool` | — | Таблица ягод поиска по зонам (как у грибов): шансы правит админ. Засев — один раз. | :13085 |
| `ensure_forest_enemies` | ✅ | Идемпотентно засевает врагов леса (кабан и Белый Волк Севера). | :13350 |
| `ensure_forest_items` | ✅ | Идемпотентно создаёт предметы леса (грибы, добыча кабана, жареные блюда, яд). | :11893 |
| `ensure_forest_mushrooms` | ✅ | Идемпотентно засевает пул грибов леса из FOREST_DEFAULTS. | :12059 |
| `ensure_forest_zones` | ✅ | Разовый перенос старого пула леса в зону поляны и засев пула опушки. | :12365 |
| `ensure_fried_firewood_v1` | ✅ | Однократно: жареные блюда требуют пак дров, лечат на 15% сильнее и продаются на +10 НМ. | :12691 |
| `ensure_frost_location_blocks` | — | Добавляет «ледяную глыбу» в блокирующие состояния нужных мест (разово, идемпотентно). | :9225 |
| `ensure_gandalf_achievement` | ✅ | Ачивка «Гендальф»: переносит старую награду, один раз выдаёт по «Мука», ведёт user_achievements. | :15133 |
| `ensure_glade_basic_only` | ✅ | Однократно: опушка — только базовые грибы и ягоды, без ядовитого. | :12655 |
| `ensure_item_rarity_unified` | ✅ | Идемпотентно применяет единую градацию редкости (v0.43.10). | :2624 |
| `ensure_kitchen_recipes_v2` | ✅ | Однократно: пак дров в рецептах кухни (пироги, настойки, энергетик, леденец). | :12731 |
| `ensure_knights_items` | ✅ | Предметы лавки рыцарей «Походный оплот РП»: бальзам (расходник, снимает обморожение, | :16905 |
| `ensure_kvp_award` | ✅ | — | :15022 |
| `ensure_kvp_items` | ✅ | Обеспечивает эксклюзивный предмет К.В.П. — «Сержантскую трость». | :14736 |
| `ensure_kvp_user` | — | Гарантирует наличие строки прогресса К.В.П. для игрока. | :15392 |
| `ensure_life_items` | ✅ | Идемпотентно добавляет предметы жилья, мебели, семян, ресурсов и продовольствия. | :16684 |
| `ensure_logging_enemies` | ✅ | Идемпотентно засевает врагов Лесозаготовки (Змея и Неясыть). | :12048 |
| `ensure_logging_items` | ✅ | Идемпотентно создаёт предметы Лесозаготовки (топор, бревна, дропы). | :12005 |
| `ensure_market_license_item` | ✅ | Идемпотентно добавляет «Торговую лицензию» в магазин. | :14286 |
| `ensure_mine_enemies` | ✅ | Идемпотентно засевает врагов копи (Летучая мышь) из MINE_BAT_SEED. | :11994 |
| `ensure_mine_items` | ✅ | Идемпотентно создаёт предметы Железной копи (кирка, руда, самоцветы). | :11962 |
| `ensure_mollusk_items` | ✅ | Идемпотентно создаёт предметы моллюска (из его добычи и готового блюда). | :13710 |
| `ensure_mushroom_book` | ✅ | Книга «Основы грибной кухни Том 1»: три блюда из грибных расходников и эксклюзивное соте. | :20543 |
| `ensure_newyear_event_items` | ✅ | Заглушки праздничной рыбы и елочных игрушек (A11). Создаются скрытыми, названия | :17257 |
| `ensure_newyear_forge_items` | ✅ | Ингредиенты кузни ордена и бумага-разрешение (A2, кузня 2026-12-24). Всё скрыто (is_available = 0). | :17100 |
| `ensure_newyear_gift_items` | ✅ | Предметы подарка новогоднего ивента, которых ещё нет в базе (мандарин, шампанское, | :17001 |
| `ensure_newyear_outfit_items` | ✅ | Комплекты «Ледяной Прецептор» и «Морозный Сенешаль», супер-глефа и фейерверк (A2). | :17056 |
| `ensure_passport_item` | ✅ | Создаёт предмет «Паспорт Нордхайма» (категория «Документы»), если его нет. | :15186 |
| `ensure_player_housing` | — | Возвращает жильё игрока, создавая муниципальную квартиру для пилота при первом обращении. | :17476 |
| `ensure_processing_book` | ✅ | Создаёт книгу переработки, эксклюзивный рецепт настоя и предмет настоя (идемпотентно). | :20294 |
| `ensure_processing_recipes` | ✅ | Создаёт четыре рецепта переработки как товары магазина (идемпотентно). | :20265 |
| `ensure_rank_statuses_for_troops` | — | Выдать статус по текущему званию игрока (по войскам или админ-назначению). | :7837 |
| `ensure_recipe_shop_item` | — | Синхронизирует товар-рецепт «Рецепт: <name>» с рецептом (менеджер). | :18476 |
| `ensure_recipe_shop_items` | ✅ | Создаёт в магазине предметы-рецепты категории 'recipes'. | :20051 |
| `ensure_recipes` | ✅ | Идемпотентно засевает рецепты и синхронизирует уже существующие. | :18326 |
| `ensure_snake_meat_v1` | ✅ | Однократно: змея лесозаготовки даёт мясо как кабан (50%) — дописываем дроп в уже засеянную базу. | :20245 |
| `ensure_themed_books` | ✅ | Книги «Основы рыбной/мясной кухни Севера»: три базовых блюда и эксклюзивное блюдо с регенерацией. | :20614 |
| `ensure_tourist_booklet` | ✅ | Создаёт предмет «Буклет туриста» и награду «Опытный турист», если их нет. | :15058 |
| `ensure_user_recipes_backfill` | ✅ | Разово открывает все рецепты существующим игрокам. | :20804 |
| `ensure_water_fish` | ✅ | Идемпотентно засевает water_fish из дефолтов. Правившие админом строки | :11429 |
| `ensure_weapon_upgrade_items` | ✅ | Гравировальный инструмент (магазин, на руках не больше одного) и «Боевые северные вилы». | :20013 |
| `ensure_winter_forest` | ✅ | Создаёт зимние грибы, ягоды и ингредиенты переработки и кладёт их в зимние пулы. | :12614 |
| `migrate_legacy_junk` | ✅ | Переносит старые копии мусора (сапог, водоросли) из инвентаря в улов. | :11222 |
| `seed_default_items` | ✅ | Заполняет магазин базовым набором товаров, если он пуст и не было своих товаров. | :14459 |
| `seed_dungeon` | ✅ | — | :14614 |
| `seed_kvp` | ✅ | Создаёт тренировочный данж К.В.П. с врагами (Ефрейтор, Старший сержант), если его нет. | :14685 |
| `seed_locations` | — | Засеивает базовые локации города (Ратуша, Библиотека) как пример управляемого доступа. | :2393 |

## 3. Отдельные скрипты миграций

- `migrate_113.py` — Проверка миграций 0.19.0 на чистой БД: колонки polls, таблица rep_speeches.
- `migrate_113_old.py` — Миграция 0.19.0 поверх БД со старой схемой polls (без closes_at/is_archived).

