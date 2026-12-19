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

Всего вызовов: **214**; таблиц: **32**.

| Таблица | Колонка | Тип / значение по умолчанию | db.py |
|---|---|---|---|
| `awards` | `achievement_key` | `TEXT DEFAULT NULL` | :1558 |
| `awards` | `achievement_level` | `INTEGER DEFAULT 0` | :1559 |
| `awards` | `bonus_attack` | `INTEGER DEFAULT 0` | :1537 |
| `awards` | `bonus_crit` | `INTEGER DEFAULT 0` | :1544 |
| `awards` | `bonus_defense` | `INTEGER DEFAULT 0` | :1538 |
| `awards` | `bonus_dodge` | `INTEGER DEFAULT 0` | :1539 |
| `awards` | `bonus_fishing` | `INTEGER DEFAULT 0` | :1540 |
| `awards` | `bonus_hp` | `INTEGER DEFAULT 0` | :1541 |
| `awards` | `bonus_json` | `TEXT DEFAULT '{}'` | :1560 |
| `awards` | `bonus_report_tax` | `INTEGER DEFAULT 0` | :1548 |
| `awards` | `bonus_shop_discount` | `INTEGER DEFAULT 0` | :1547 |
| `awards` | `image` | `TEXT` | :1536 |
| `awards` | `monthly_nm` | `INTEGER DEFAULT 0` | :1552 |
| `awards` | `reward_nm` | `INTEGER DEFAULT 0` | :1551 |
| `buildings` | `required_status` | `TEXT` | :1270 |
| `clan_buildings` | `building_photo_file_id` | `TEXT` | :2059 |
| `clan_members` | `role` | `TEXT NOT NULL DEFAULT 'member'` | :1272 |
| `clans` | `tree_amber_at` | `TEXT DEFAULT NULL` | :1607 |
| `dungeon_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1449 |
| `dungeon_enemies` | `admin_tuned` | `INTEGER DEFAULT 0` | :1487 |
| `dungeon_enemies` | `armor` | `INTEGER DEFAULT 0` | :1445 |
| `dungeon_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1745 |
| `dungeon_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1746 |
| `dungeon_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1447 |
| `dungeon_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1448 |
| `dungeon_enemies` | `damage_max` | `INTEGER DEFAULT 0` | :1444 |
| `dungeon_enemies` | `damage_min` | `INTEGER DEFAULT 0` | :1443 |
| `dungeon_enemies` | `description` | `TEXT` | :1441 |
| `dungeon_enemies` | `dodge` | `INTEGER DEFAULT 0` | :1442 |
| `dungeon_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1446 |
| `dungeon_enemies` | `drops` | `TEXT DEFAULT '[]'` | :1437 |
| `dungeon_enemies` | `effect_resist` | `TEXT DEFAULT NULL` | :1484 |
| `dungeon_enemies` | `frostbite_chance` | `INTEGER DEFAULT 0` | :1747 |
| `dungeon_enemies` | `image` | `TEXT` | :1438 |
| `dungeon_enemies` | `poison_chance` | `INTEGER DEFAULT 0` | :1439 |
| `dungeon_enemies` | `poison_dmg` | `INTEGER DEFAULT 0` | :1440 |
| `dungeons` | `is_training` | `INTEGER DEFAULT 0` | :1733 |
| `dungeons` | `photo_dawn` | `TEXT` | :1500 |
| `dungeons` | `photo_day` | `TEXT` | :1501 |
| `dungeons` | `photo_night` | `TEXT` | :1503 |
| `dungeons` | `photo_rope` | `TEXT` | :1506 |
| `dungeons` | `photo_sunset` | `TEXT` | :1502 |
| `dungeons` | `photo_water` | `TEXT` | :1505 |
| `dungeons` | `rooms_map` | `TEXT` | :1752 |
| `fire_lab_sessions` | `boss_encounters` | `INTEGER DEFAULT 0` | :2066 |
| `fire_lab_sessions` | `effects_json` | `TEXT DEFAULT NULL` | :2065 |
| `fire_lab_sessions` | `enemy_json` | `TEXT DEFAULT NULL` | :2064 |
| `fire_lab_sessions` | `fish_used` | `INTEGER DEFAULT 0` | :2067 |
| `fire_lab_sessions` | `last_active_at` | `TIMESTAMP` | :2073 |
| `fire_lab_sessions` | `tree_open` | `INTEGER DEFAULT 0` | :2071 |
| `fire_lab_sessions` | `well_open` | `INTEGER DEFAULT 0` | :2069 |
| `firelab_enemies` | `armor` | `INTEGER DEFAULT 0` | :2063 |
| `firelab_enemies` | `on_hit_effects` | `TEXT DEFAULT NULL` | :2062 |
| `fish_catches` | `expires_at` | `TIMESTAMP` | :1597 |
| `fish_catches` | `kind` | `TEXT DEFAULT 'fish'` | :1758 |
| `fishing_enemies` | `armor` | `INTEGER DEFAULT 0` | :1460 |
| `fishing_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1458 |
| `fishing_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1459 |
| `forest_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1454 |
| `forest_enemies` | `armor` | `INTEGER DEFAULT 0` | :1450 |
| `forest_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1456 |
| `forest_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1457 |
| `forest_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1452 |
| `forest_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1453 |
| `forest_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1451 |
| `forest_mushrooms` | `zone` | `TEXT DEFAULT 'clearing'` | :1651 |
| `housing_slots` | `embedded` | `INTEGER DEFAULT 0` | :1684 |
| `inventory` | `expires_at` | `TIMESTAMP` | :1592 |
| `inventory` | `plant_data` | `TEXT` | :1594 |
| `inventory` | `shop_qty` | `INTEGER DEFAULT 0` | :1794 |
| `items` | `armor` | `INTEGER DEFAULT 0` | :1303 |
| `items` | `crit_chance` | `INTEGER DEFAULT 0` | :1306 |
| `items` | `crit_mult` | `REAL DEFAULT 0` | :1307 |
| `items` | `cure_frostbite` | `INTEGER DEFAULT 0` | :1749 |
| `items` | `cure_poison` | `INTEGER DEFAULT 0` | :1488 |
| `items` | `damage` | `INTEGER DEFAULT 0` | :1435 |
| `items` | `dodge_bonus` | `INTEGER DEFAULT 0` | :1782 |
| `items` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1786 |
| `items` | `drink_effect` | `TEXT DEFAULT NULL` | :1580 |
| `items` | `equip_slot` | `TEXT` | :1309 |
| `items` | `heal` | `INTEGER DEFAULT 0` | :1436 |
| `items` | `heal_bonus_pct` | `INTEGER DEFAULT 0` | :1781 |
| `items` | `housing_slots` | `INTEGER` | :2002 |
| `items` | `housing_type` | `TEXT` | :2001 |
| `items` | `loot_only` | `INTEGER DEFAULT 0` | :2007 |
| `items` | `market_ok` | `INTEGER DEFAULT 0` | :1755 |
| `items` | `plant_name` | `TEXT` | :1765 |
| `items` | `regen` | `INTEGER DEFAULT 0` | :1498 |
| `items` | `regen_turns` | `INTEGER DEFAULT 0` | :1785 |
| `items` | `required_status` | `TEXT` | :1269 |
| `items` | `restock_enabled` | `INTEGER DEFAULT 0` | :1789 |
| `items` | `restock_target` | `INTEGER DEFAULT 0` | :1790 |
| `items` | `shop_limit` | `INTEGER DEFAULT 0` | :1793 |
| `items` | `weapon_effect` | `TEXT` | :1776 |
| `items` | `weapon_effect_chance` | `INTEGER DEFAULT 0` | :1777 |
| `items` | `weapon_effect_dmg` | `INTEGER DEFAULT 0` | :1778 |
| `locations` | `clearing_photo` | `TEXT DEFAULT NULL` | :1635 |
| `locations` | `fire_photo` | `TEXT DEFAULT NULL` | :1633 |
| `locations` | `glade_photo` | `TEXT DEFAULT NULL` | :1634 |
| `locations` | `logging_photo` | `TEXT DEFAULT NULL` | :1646 |
| `locations` | `mine_level2_photo` | `TEXT DEFAULT NULL` | :1639 |
| `locations` | `mine_level3_photo` | `TEXT DEFAULT NULL` | :1640 |
| `locations` | `mine_level_photo` | `TEXT DEFAULT NULL` | :1638 |
| `locations` | `photo_dawn` | `TEXT` | :1490 |
| `locations` | `photo_day` | `TEXT` | :1491 |
| `locations` | `photo_night` | `TEXT` | :1493 |
| `locations` | `photo_sunset` | `TEXT` | :1492 |
| `locations` | `preview_photo` | `TEXT` | :1489 |
| `locations` | `season_photos` | `TEXT DEFAULT NULL` | :1630 |
| `locations` | `storage_photo` | `TEXT DEFAULT NULL` | :1642 |
| `locations` | `visits` | `INTEGER DEFAULT 0` | :1495 |
| `logging_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1475 |
| `logging_enemies` | `armor` | `INTEGER DEFAULT 0` | :1471 |
| `logging_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1473 |
| `logging_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1474 |
| `logging_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1472 |
| `market_fish` | `base_price` | `INTEGER DEFAULT 0` | :1736 |
| `market_items` | `qty` | `INTEGER DEFAULT 1` | :1739 |
| `market_items` | `shop_qty` | `INTEGER DEFAULT 0` | :1741 |
| `mine_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1466 |
| `mine_enemies` | `armor` | `INTEGER DEFAULT 0` | :1462 |
| `mine_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1467 |
| `mine_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1468 |
| `mine_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1464 |
| `mine_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1465 |
| `mine_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1463 |
| `nii_reports` | `photo2_file_id` | `TEXT DEFAULT NULL` | :1562 |
| `park_statues` | `season_images` | `TEXT` | :1507 |
| `player_dungeon_run` | `loot_nm` | `INTEGER DEFAULT 0` | :1422 |
| `player_dungeon_run` | `started_at` | `TIMESTAMP DEFAULT CURRENT_TIMESTAMP` | :1423 |
| `player_housing` | `expansions_installed` | `INTEGER DEFAULT 0` | :1686 |
| `player_housing` | `housing_label` | `TEXT` | :2003 |
| `player_housing` | `housing_slots` | `INTEGER` | :2004 |
| `player_housing` | `tax_last_check` | `TEXT DEFAULT NULL` | :1737 |
| `player_housing` | `tax_unpaid_months` | `INTEGER DEFAULT 0` | :1738 |
| `polls` | `archived_day` | `TEXT DEFAULT ''` | :1702 |
| `polls` | `closed_at` | `TIMESTAMP` | :1590 |
| `polls` | `closed_by` | `INTEGER` | :1589 |
| `polls` | `closes_at` | `TIMESTAMP` | :1691 |
| `polls` | `is_archived` | `INTEGER DEFAULT 0` | :1701 |
| `reports` | `credited_troops` | `INTEGER` | :1314 |
| `reports` | `paid` | `INTEGER DEFAULT 0` | :1321 |
| `reports` | `reject_reason` | `TEXT` | :1327 |
| `reports` | `reviewed_at` | `TEXT` | :1331 |
| `reports` | `reviewed_by_name` | `TEXT` | :1328 |
| `reports` | `total_troops` | `INTEGER DEFAULT 0` | :1312 |
| `snow_defense` | `fort_icy` | `INTEGER NOT NULL DEFAULT 0` | :1519 |
| `statuses` | `sort_order` | `INTEGER DEFAULT 0` | :1271 |
| `users` | `about` | `TEXT DEFAULT ''` | :1297 |
| `users` | `active_buff_day` | `TEXT` | :1520 |
| `users` | `alcohol_strong_used_day` | `TEXT DEFAULT NULL` | :1584 |
| `users` | `alcohol_strong_used_today` | `INTEGER DEFAULT 0` | :1583 |
| `users` | `alcohol_weak_used_day` | `TEXT DEFAULT NULL` | :1582 |
| `users` | `alcohol_weak_used_today` | `INTEGER DEFAULT 0` | :1581 |
| `users` | `ap_recovery_day` | `TEXT DEFAULT NULL` | :1576 |
| `users` | `ap_restored_day` | `TEXT DEFAULT NULL` | :1426 |
| `users` | `ap_restored_today` | `INTEGER DEFAULT 0` | :1427 |
| `users` | `arm_hurt_left` | `INTEGER DEFAULT 0` | :1522 |
| `users` | `beer_used_day` | `TEXT DEFAULT NULL` | :1579 |
| `users` | `beer_used_today` | `INTEGER DEFAULT 0` | :1578 |
| `users` | `callsign` | `TEXT` | :1514 |
| `users` | `callsign_free_used` | `INTEGER DEFAULT 0` | :1735 |
| `users` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1898 |
| `users` | `dodge_buff_until` | `TEXT DEFAULT NULL` | :1897 |
| `users` | `duel_losses` | `INTEGER DEFAULT 0` | :1431 |
| `users` | `duel_rating` | `INTEGER DEFAULT 0` | :1429 |
| `users` | `duel_wins` | `INTEGER DEFAULT 0` | :1430 |
| `users` | `equipment` | `TEXT DEFAULT '{}'` | :1298 |
| `users` | `fish_sold_day` | `TEXT DEFAULT NULL` | :1611 |
| `users` | `fish_sold_today` | `INTEGER DEFAULT 0` | :1612 |
| `users` | `fishing_bait` | `TEXT DEFAULT ''` | :1512 |
| `users` | `forest_attempts_since_boar` | `INTEGER DEFAULT 0` | :1614 |
| `users` | `forest_attempts_since_wolf` | `INTEGER DEFAULT 0` | :1616 |
| `users` | `forest_sold_day` | `TEXT DEFAULT NULL` | :1626 |
| `users` | `forest_sold_today` | `INTEGER DEFAULT 0` | :1627 |
| `users` | `fountain_used_day` | `TEXT DEFAULT NULL` | :1599 |
| `users` | `fountain_used_today` | `INTEGER DEFAULT 0` | :1600 |
| `users` | `frost_day` | `TEXT` | :1517 |
| `users` | `frost_hits` | `INTEGER DEFAULT 0` | :1516 |
| `users` | `gender` | `TEXT` | :1515 |
| `users` | `lang` | `TEXT DEFAULT 'ru'` | :1275 |
| `users` | `lantern_amber_at` | `TEXT DEFAULT NULL` | :1605 |
| `users` | `lantern_medit_day` | `TEXT DEFAULT NULL` | :1604 |
| `users` | `last_active` | `REAL DEFAULT 0` | :1434 |
| `users` | `last_salary_date` | `TIMESTAMP` | :1301 |
| `users` | `legioner` | `INTEGER DEFAULT 0` | :1944 |
| `users` | `logging_attempts_since_owl` | `INTEGER DEFAULT 0` | :1623 |
| `users` | `logging_attempts_since_snake` | `INTEGER DEFAULT 0` | :1622 |
| `users` | `market_license_expires` | `TEXT DEFAULT NULL` | :1734 |
| `users` | `mine_attempts_since_bat` | `INTEGER DEFAULT 0` | :1619 |
| `users` | `notify_enabled` | `INTEGER DEFAULT 1` | :1295 |
| `users` | `profile_public` | `INTEGER DEFAULT 1` | :1296 |
| `users` | `promoted_rank` | `TEXT` | :1274 |
| `users` | `salary` | `INTEGER DEFAULT 0` | :1299 |
| `users` | `salary_debt` | `INTEGER DEFAULT 0` | :1302 |
| `users` | `salary_period_days` | `INTEGER DEFAULT 7` | :1300 |
| `users` | `seaweed_used_day` | `TEXT DEFAULT NULL` | :1573 |
| `users` | `seaweed_used_today` | `INTEGER DEFAULT 0` | :1572 |
| `users` | `shower_used_day` | `TEXT DEFAULT NULL` | :1602 |
| `users` | `shower_used_today` | `INTEGER DEFAULT 0` | :1609 |
| `users` | `snow_misses` | `INTEGER DEFAULT 0` | :1518 |
| `users` | `special_blocked_until` | `TEXT DEFAULT NULL` | :1587 |
| `users` | `special_fails_today` | `INTEGER DEFAULT 0` | :1586 |
| `users` | `wing` | `TEXT` | :1941 |
| `users` | `xp_balance` | `INTEGER DEFAULT 0` | :1279 |
| `water_fish` | `excluded` | `INTEGER DEFAULT 0` | :1510 |
| `water_fish` | `kind` | `TEXT DEFAULT 'fish'` | :1759 |
| `water_fish` | `super_rare` | `INTEGER DEFAULT 0` | :1762 |
| `wings` | `abbr` | `TEXT DEFAULT ''` | :1566 |
| `wings` | `callsign` | `TEXT DEFAULT ''` | :1568 |
| `wings` | `emoji` | `TEXT DEFAULT ''` | :1569 |
| `wings` | `name` | `TEXT DEFAULT ''` | :1567 |
| `wings` | `num` | `TEXT DEFAULT ''` | :1565 |
| `wings` | `sort_order` | `INTEGER DEFAULT 0` | :1570 |

## 2. Идемпотентные засевы и миграции данных

| Функция | Вызывается из main.py | Назначение (первая строка docstring) | db.py |
|---|---|---|---|
| `backfill_rank_statuses` | — | Разово выдать статусы по текущим званиям всех пилотов (войска и админ-звания). | :7677 |
| `ensure_achievements` | ✅ | Идемпотентно засевает награды-уровни достижений и синхронизирует их. | :16804 |
| `ensure_base_status` | — | Базовый статус «Турист» для каждого нового игрока. | :8060 |
| `ensure_base_statuses` | — | Создаёт базовые статусы иерархии, если их нет. | :8015 |
| `ensure_berry_candy_recipe` | — | Рецепт «Леденец из ягод»: черника + малина + сахар. Создаётся скрытым: | :12641 |
| `ensure_bookshelf_item` | ✅ | Книжный шкаф — расширение жилья (покупается в магазине, идемпотентно). | :19131 |
| `ensure_clan_building` | — | — | :19773 |
| `ensure_clan_cape_item` | — | Клановая накидка: экипировка слота «Клановая накидка». Продаётся в клановой | :12623 |
| `ensure_cooked_base_dishes` | ✅ | Создаёт предметы шести базовых блюд и синхронизирует лечение и цены с COOKED_BASE_DISHES. | :12231 |
| `ensure_cutting_book` | ✅ | Книга разделки для клановой библиотеки + эксклюзивный рецепт «Рыбный стейк с грибным соусом». | :19268 |
| `ensure_cutting_items` | ✅ | Продукты разделки (требуха, ломтики, филе) — ресурсы вне магазина (идемпотентно). | :19027 |
| `ensure_cutting_recipes` | ✅ | Создаёт рецепты разделки как товары магазина (идемпотентно). | :19013 |
| `ensure_duel_items` | ✅ | Товары Дома Дуэлей: дуэльные перчатки (отдельный слот) и клубная карта. | :14126 |
| `ensure_dungeon_enemy_drops` | ✅ | Синхронизирует врагов существующего данжа с DEFAULT_DUNGEON (дропы, HP, награды, | :16230 |
| `ensure_dungeon_reservoir_items` | ✅ | Идемпотентно добавляет предметы водохранилища подземелья (v0.12.0). | :16174 |
| `ensure_dungeon_shop_items` | ✅ | Идемпотентно добавляет предметы данжа (зелье в магазин, трофеи) — для существующих БД. | :15792 |
| `ensure_fire_mushroom_pool` | — | Огненный гриб — на прогалину с весом 15; по 1 снимаем с пяти самых редких грибов. Один раз. | :12479 |
| `ensure_fire_tree_items` | — | Предметы пожертвования и талисмана: скрыты, без цены продажи, не на рынке. | :12411 |
| `ensure_firelab_enemies` | ✅ | Идемпотентно засевает врагов Огненного Лабиринта (4 обычных + босс). | :12746 |
| `ensure_firelab_items` | ✅ | Идемпотентно создаёт предметы Фазы 3 «Дней Пламенного Круговорота». | :12794 |
| `ensure_fishing_enemies` | ✅ | Идемпотентно засевает врагов рыбалки (мутировавший моллюск) из MOLLUSK_SEED. | :13068 |
| `ensure_forest_berry_items` | — | Ягоды (горсть) и шкура медведя: предметы-ресурсы вне магазина. Идемпотентно. | :12603 |
| `ensure_forest_berry_pool` | — | Таблица ягод поиска по зонам (как у грибов): шансы правит админ. Засев — один раз. | :12449 |
| `ensure_forest_enemies` | ✅ | Идемпотентно засевает врагов леса (кабан и Белый Волк Севера). | :12714 |
| `ensure_forest_items` | ✅ | Идемпотентно создаёт предметы леса (грибы, добыча кабана, жареные блюда, яд). | :11264 |
| `ensure_forest_mushrooms` | ✅ | Идемпотентно засевает пул грибов леса из FOREST_DEFAULTS. | :11430 |
| `ensure_forest_zones` | ✅ | Разовый перенос старого пула леса в зону поляны и засев пула опушки. | :11736 |
| `ensure_fried_firewood_v1` | ✅ | Однократно: жареные блюда требуют пак дров, лечат на 15% сильнее и продаются на +10 НМ. | :12062 |
| `ensure_frost_location_blocks` | — | Добавляет «ледяную глыбу» в блокирующие состояния нужных мест (разово, идемпотентно). | :9053 |
| `ensure_gandalf_achievement` | ✅ | Ачивка «Гендальф»: переносит старую награду, один раз выдаёт по «Мука», ведёт user_achievements. | :14496 |
| `ensure_glade_basic_only` | ✅ | Однократно: опушка — только базовые грибы и ягоды, без ядовитого. | :12026 |
| `ensure_item_rarity_unified` | ✅ | Идемпотентно применяет единую градацию редкости (v0.43.10). | :2540 |
| `ensure_kitchen_recipes_v2` | ✅ | Однократно: пак дров в рецептах кухни (пироги, настойки, энергетик, леденец). | :12102 |
| `ensure_kvp_award` | ✅ | — | :14385 |
| `ensure_kvp_items` | ✅ | Обеспечивает эксклюзивный предмет К.В.П. — «Сержантскую трость». | :14099 |
| `ensure_kvp_user` | — | Гарантирует наличие строки прогресса К.В.П. для игрока. | :14755 |
| `ensure_life_items` | ✅ | Идемпотентно добавляет предметы жилья, мебели, семян, ресурсов и продовольствия. | :16009 |
| `ensure_logging_enemies` | ✅ | Идемпотентно засевает врагов Лесозаготовки (Змея и Неясыть). | :11419 |
| `ensure_logging_items` | ✅ | Идемпотентно создаёт предметы Лесозаготовки (топор, бревна, дропы). | :11376 |
| `ensure_market_license_item` | ✅ | Идемпотентно добавляет «Торговую лицензию» в магазин. | :13649 |
| `ensure_mine_enemies` | ✅ | Идемпотентно засевает врагов копи (Летучая мышь) из MINE_BAT_SEED. | :11365 |
| `ensure_mine_items` | ✅ | Идемпотентно создаёт предметы Железной копи (кирка, руда, самоцветы). | :11333 |
| `ensure_mollusk_items` | ✅ | Идемпотентно создаёт предметы моллюска (из его добычи и готового блюда). | :13074 |
| `ensure_mushroom_book` | ✅ | Книга «Основы грибной кухни Том 1»: три блюда из грибных расходников и эксклюзивное соте. | :19338 |
| `ensure_passport_item` | ✅ | Создаёт предмет «Паспорт Нордхайма» (категория «Документы»), если его нет. | :14549 |
| `ensure_player_housing` | — | Возвращает жильё игрока, создавая муниципальную квартиру для пилота при первом обращении. | :16375 |
| `ensure_processing_book` | ✅ | Создаёт книгу переработки, эксклюзивный рецепт настоя и предмет настоя (идемпотентно). | :19089 |
| `ensure_processing_recipes` | ✅ | Создаёт четыре рецепта переработки как товары магазина (идемпотентно). | :19060 |
| `ensure_rank_statuses_for_troops` | — | Выдать статус по текущему званию игрока (по войскам или админ-назначению). | :7665 |
| `ensure_recipe_shop_item` | — | Синхронизирует товар-рецепт «Рецепт: <name>» с рецептом (менеджер). | :17318 |
| `ensure_recipe_shop_items` | ✅ | Создаёт в магазине предметы-рецепты категории 'recipes'. | :18851 |
| `ensure_recipes` | ✅ | Идемпотентно засевает рецепты и синхронизирует уже существующие. | :17168 |
| `ensure_snake_meat_v1` | ✅ | Однократно: змея лесозаготовки даёт мясо как кабан (50%) — дописываем дроп в уже засеянную базу. | :19040 |
| `ensure_themed_books` | ✅ | Книги «Основы рыбной/мясной кухни Севера»: три базовых блюда и эксклюзивное блюдо с регенерацией. | :19409 |
| `ensure_tourist_booklet` | ✅ | Создаёт предмет «Буклет туриста» и награду «Опытный турист», если их нет. | :14421 |
| `ensure_user_recipes_backfill` | ✅ | Разово открывает все рецепты существующим игрокам. | :19599 |
| `ensure_water_fish` | ✅ | Идемпотентно засевает water_fish из дефолтов. Правившие админом строки | :10800 |
| `ensure_winter_forest` | ✅ | Создаёт зимние грибы, ягоды и ингредиенты переработки и кладёт их в зимние пулы. | :11985 |
| `migrate_legacy_junk` | ✅ | Переносит старые копии мусора (сапог, водоросли) из инвентаря в улов. | :10593 |
| `seed_default_items` | ✅ | Заполняет магазин базовым набором товаров, если он пуст и не было своих товаров. | :13822 |
| `seed_dungeon` | ✅ | — | :13977 |
| `seed_kvp` | ✅ | Создаёт тренировочный данж К.В.П. с врагами (Ефрейтор, Старший сержант), если его нет. | :14048 |
| `seed_locations` | — | Засеивает базовые локации города (Ратуша, Библиотека) как пример управляемого доступа. | :2309 |

## 3. Отдельные скрипты миграций

- `migrate_113.py` — Проверка миграций 0.19.0 на чистой БД: колонки polls, таблица rep_speeches.
- `migrate_113_old.py` — Миграция 0.19.0 поверх БД со старой схемой polls (без closes_at/is_archived).

