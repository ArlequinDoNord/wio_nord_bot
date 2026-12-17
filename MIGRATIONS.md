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

Всего вызовов: **212**; таблиц: **31**.

| Таблица | Колонка | Тип / значение по умолчанию | db.py |
|---|---|---|---|
| `awards` | `achievement_key` | `TEXT DEFAULT NULL` | :1554 |
| `awards` | `achievement_level` | `INTEGER DEFAULT 0` | :1555 |
| `awards` | `bonus_attack` | `INTEGER DEFAULT 0` | :1533 |
| `awards` | `bonus_crit` | `INTEGER DEFAULT 0` | :1540 |
| `awards` | `bonus_defense` | `INTEGER DEFAULT 0` | :1534 |
| `awards` | `bonus_dodge` | `INTEGER DEFAULT 0` | :1535 |
| `awards` | `bonus_fishing` | `INTEGER DEFAULT 0` | :1536 |
| `awards` | `bonus_hp` | `INTEGER DEFAULT 0` | :1537 |
| `awards` | `bonus_json` | `TEXT DEFAULT '{}'` | :1556 |
| `awards` | `bonus_report_tax` | `INTEGER DEFAULT 0` | :1544 |
| `awards` | `bonus_shop_discount` | `INTEGER DEFAULT 0` | :1543 |
| `awards` | `image` | `TEXT` | :1532 |
| `awards` | `monthly_nm` | `INTEGER DEFAULT 0` | :1548 |
| `awards` | `reward_nm` | `INTEGER DEFAULT 0` | :1547 |
| `buildings` | `required_status` | `TEXT` | :1269 |
| `clan_buildings` | `building_photo_file_id` | `TEXT` | :2035 |
| `clan_members` | `role` | `TEXT NOT NULL DEFAULT 'member'` | :1271 |
| `clans` | `tree_amber_at` | `TEXT DEFAULT NULL` | :1603 |
| `dungeon_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1448 |
| `dungeon_enemies` | `admin_tuned` | `INTEGER DEFAULT 0` | :1486 |
| `dungeon_enemies` | `armor` | `INTEGER DEFAULT 0` | :1444 |
| `dungeon_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1741 |
| `dungeon_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1742 |
| `dungeon_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1446 |
| `dungeon_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1447 |
| `dungeon_enemies` | `damage_max` | `INTEGER DEFAULT 0` | :1443 |
| `dungeon_enemies` | `damage_min` | `INTEGER DEFAULT 0` | :1442 |
| `dungeon_enemies` | `description` | `TEXT` | :1440 |
| `dungeon_enemies` | `dodge` | `INTEGER DEFAULT 0` | :1441 |
| `dungeon_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1445 |
| `dungeon_enemies` | `drops` | `TEXT DEFAULT '[]'` | :1436 |
| `dungeon_enemies` | `effect_resist` | `TEXT DEFAULT NULL` | :1483 |
| `dungeon_enemies` | `frostbite_chance` | `INTEGER DEFAULT 0` | :1743 |
| `dungeon_enemies` | `image` | `TEXT` | :1437 |
| `dungeon_enemies` | `poison_chance` | `INTEGER DEFAULT 0` | :1438 |
| `dungeon_enemies` | `poison_dmg` | `INTEGER DEFAULT 0` | :1439 |
| `dungeons` | `is_training` | `INTEGER DEFAULT 0` | :1729 |
| `dungeons` | `photo_dawn` | `TEXT` | :1499 |
| `dungeons` | `photo_day` | `TEXT` | :1500 |
| `dungeons` | `photo_night` | `TEXT` | :1502 |
| `dungeons` | `photo_rope` | `TEXT` | :1505 |
| `dungeons` | `photo_sunset` | `TEXT` | :1501 |
| `dungeons` | `photo_water` | `TEXT` | :1504 |
| `dungeons` | `rooms_map` | `TEXT` | :1748 |
| `fire_lab_sessions` | `boss_encounters` | `INTEGER DEFAULT 0` | :2042 |
| `fire_lab_sessions` | `effects_json` | `TEXT DEFAULT NULL` | :2041 |
| `fire_lab_sessions` | `enemy_json` | `TEXT DEFAULT NULL` | :2040 |
| `fire_lab_sessions` | `fish_used` | `INTEGER DEFAULT 0` | :2043 |
| `fire_lab_sessions` | `last_active_at` | `TIMESTAMP` | :2049 |
| `fire_lab_sessions` | `tree_open` | `INTEGER DEFAULT 0` | :2047 |
| `fire_lab_sessions` | `well_open` | `INTEGER DEFAULT 0` | :2045 |
| `firelab_enemies` | `armor` | `INTEGER DEFAULT 0` | :2039 |
| `firelab_enemies` | `on_hit_effects` | `TEXT DEFAULT NULL` | :2038 |
| `fish_catches` | `expires_at` | `TIMESTAMP` | :1593 |
| `fish_catches` | `kind` | `TEXT DEFAULT 'fish'` | :1754 |
| `fishing_enemies` | `armor` | `INTEGER DEFAULT 0` | :1459 |
| `fishing_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1457 |
| `fishing_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1458 |
| `forest_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1453 |
| `forest_enemies` | `armor` | `INTEGER DEFAULT 0` | :1449 |
| `forest_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1455 |
| `forest_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1456 |
| `forest_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1451 |
| `forest_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1452 |
| `forest_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1450 |
| `forest_mushrooms` | `zone` | `TEXT DEFAULT 'clearing'` | :1647 |
| `housing_slots` | `embedded` | `INTEGER DEFAULT 0` | :1680 |
| `inventory` | `expires_at` | `TIMESTAMP` | :1588 |
| `inventory` | `plant_data` | `TEXT` | :1590 |
| `inventory` | `shop_qty` | `INTEGER DEFAULT 0` | :1790 |
| `items` | `armor` | `INTEGER DEFAULT 0` | :1302 |
| `items` | `crit_chance` | `INTEGER DEFAULT 0` | :1305 |
| `items` | `crit_mult` | `REAL DEFAULT 0` | :1306 |
| `items` | `cure_frostbite` | `INTEGER DEFAULT 0` | :1745 |
| `items` | `cure_poison` | `INTEGER DEFAULT 0` | :1487 |
| `items` | `damage` | `INTEGER DEFAULT 0` | :1434 |
| `items` | `dodge_bonus` | `INTEGER DEFAULT 0` | :1778 |
| `items` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1782 |
| `items` | `drink_effect` | `TEXT DEFAULT NULL` | :1576 |
| `items` | `equip_slot` | `TEXT` | :1308 |
| `items` | `heal` | `INTEGER DEFAULT 0` | :1435 |
| `items` | `heal_bonus_pct` | `INTEGER DEFAULT 0` | :1777 |
| `items` | `housing_slots` | `INTEGER` | :1979 |
| `items` | `housing_type` | `TEXT` | :1978 |
| `items` | `loot_only` | `INTEGER DEFAULT 0` | :1984 |
| `items` | `market_ok` | `INTEGER DEFAULT 0` | :1751 |
| `items` | `plant_name` | `TEXT` | :1761 |
| `items` | `regen` | `INTEGER DEFAULT 0` | :1497 |
| `items` | `regen_turns` | `INTEGER DEFAULT 0` | :1781 |
| `items` | `required_status` | `TEXT` | :1268 |
| `items` | `restock_enabled` | `INTEGER DEFAULT 0` | :1785 |
| `items` | `restock_target` | `INTEGER DEFAULT 0` | :1786 |
| `items` | `shop_limit` | `INTEGER DEFAULT 0` | :1789 |
| `items` | `weapon_effect` | `TEXT` | :1772 |
| `items` | `weapon_effect_chance` | `INTEGER DEFAULT 0` | :1773 |
| `items` | `weapon_effect_dmg` | `INTEGER DEFAULT 0` | :1774 |
| `locations` | `clearing_photo` | `TEXT DEFAULT NULL` | :1631 |
| `locations` | `fire_photo` | `TEXT DEFAULT NULL` | :1629 |
| `locations` | `glade_photo` | `TEXT DEFAULT NULL` | :1630 |
| `locations` | `logging_photo` | `TEXT DEFAULT NULL` | :1642 |
| `locations` | `mine_level2_photo` | `TEXT DEFAULT NULL` | :1635 |
| `locations` | `mine_level3_photo` | `TEXT DEFAULT NULL` | :1636 |
| `locations` | `mine_level_photo` | `TEXT DEFAULT NULL` | :1634 |
| `locations` | `photo_dawn` | `TEXT` | :1489 |
| `locations` | `photo_day` | `TEXT` | :1490 |
| `locations` | `photo_night` | `TEXT` | :1492 |
| `locations` | `photo_sunset` | `TEXT` | :1491 |
| `locations` | `preview_photo` | `TEXT` | :1488 |
| `locations` | `season_photos` | `TEXT DEFAULT NULL` | :1626 |
| `locations` | `storage_photo` | `TEXT DEFAULT NULL` | :1638 |
| `locations` | `visits` | `INTEGER DEFAULT 0` | :1494 |
| `logging_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1474 |
| `logging_enemies` | `armor` | `INTEGER DEFAULT 0` | :1470 |
| `logging_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1472 |
| `logging_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1473 |
| `logging_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1471 |
| `market_fish` | `base_price` | `INTEGER DEFAULT 0` | :1732 |
| `market_items` | `qty` | `INTEGER DEFAULT 1` | :1735 |
| `market_items` | `shop_qty` | `INTEGER DEFAULT 0` | :1737 |
| `mine_enemies` | `abilities` | `TEXT DEFAULT '[]'` | :1465 |
| `mine_enemies` | `armor` | `INTEGER DEFAULT 0` | :1461 |
| `mine_enemies` | `bleed_chance` | `INTEGER DEFAULT 0` | :1466 |
| `mine_enemies` | `bleed_dmg` | `INTEGER DEFAULT 0` | :1467 |
| `mine_enemies` | `crit_chance` | `INTEGER DEFAULT 0` | :1463 |
| `mine_enemies` | `crit_mult` | `REAL DEFAULT 1.5` | :1464 |
| `mine_enemies` | `dodge_chance` | `INTEGER DEFAULT 0` | :1462 |
| `nii_reports` | `photo2_file_id` | `TEXT DEFAULT NULL` | :1558 |
| `park_statues` | `season_images` | `TEXT` | :1506 |
| `player_dungeon_run` | `loot_nm` | `INTEGER DEFAULT 0` | :1421 |
| `player_dungeon_run` | `started_at` | `TIMESTAMP DEFAULT CURRENT_TIMESTAMP` | :1422 |
| `player_housing` | `expansions_installed` | `INTEGER DEFAULT 0` | :1682 |
| `player_housing` | `housing_label` | `TEXT` | :1980 |
| `player_housing` | `housing_slots` | `INTEGER` | :1981 |
| `player_housing` | `tax_last_check` | `TEXT DEFAULT NULL` | :1733 |
| `player_housing` | `tax_unpaid_months` | `INTEGER DEFAULT 0` | :1734 |
| `polls` | `archived_day` | `TEXT DEFAULT ''` | :1698 |
| `polls` | `closed_at` | `TIMESTAMP` | :1586 |
| `polls` | `closed_by` | `INTEGER` | :1585 |
| `polls` | `closes_at` | `TIMESTAMP` | :1687 |
| `polls` | `is_archived` | `INTEGER DEFAULT 0` | :1697 |
| `reports` | `credited_troops` | `INTEGER` | :1313 |
| `reports` | `paid` | `INTEGER DEFAULT 0` | :1320 |
| `reports` | `reject_reason` | `TEXT` | :1326 |
| `reports` | `reviewed_at` | `TEXT` | :1330 |
| `reports` | `reviewed_by_name` | `TEXT` | :1327 |
| `reports` | `total_troops` | `INTEGER DEFAULT 0` | :1311 |
| `statuses` | `sort_order` | `INTEGER DEFAULT 0` | :1270 |
| `users` | `about` | `TEXT DEFAULT ''` | :1296 |
| `users` | `active_buff_day` | `TEXT` | :1518 |
| `users` | `alcohol_strong_used_day` | `TEXT DEFAULT NULL` | :1580 |
| `users` | `alcohol_strong_used_today` | `INTEGER DEFAULT 0` | :1579 |
| `users` | `alcohol_weak_used_day` | `TEXT DEFAULT NULL` | :1578 |
| `users` | `alcohol_weak_used_today` | `INTEGER DEFAULT 0` | :1577 |
| `users` | `ap_recovery_day` | `TEXT DEFAULT NULL` | :1572 |
| `users` | `ap_restored_day` | `TEXT DEFAULT NULL` | :1425 |
| `users` | `ap_restored_today` | `INTEGER DEFAULT 0` | :1426 |
| `users` | `beer_used_day` | `TEXT DEFAULT NULL` | :1575 |
| `users` | `beer_used_today` | `INTEGER DEFAULT 0` | :1574 |
| `users` | `callsign` | `TEXT` | :1513 |
| `users` | `callsign_free_used` | `INTEGER DEFAULT 0` | :1731 |
| `users` | `dodge_buff_pct` | `INTEGER DEFAULT 0` | :1875 |
| `users` | `dodge_buff_until` | `TEXT DEFAULT NULL` | :1874 |
| `users` | `duel_losses` | `INTEGER DEFAULT 0` | :1430 |
| `users` | `duel_rating` | `INTEGER DEFAULT 0` | :1428 |
| `users` | `duel_wins` | `INTEGER DEFAULT 0` | :1429 |
| `users` | `equipment` | `TEXT DEFAULT '{}'` | :1297 |
| `users` | `fish_sold_day` | `TEXT DEFAULT NULL` | :1607 |
| `users` | `fish_sold_today` | `INTEGER DEFAULT 0` | :1608 |
| `users` | `fishing_bait` | `TEXT DEFAULT ''` | :1511 |
| `users` | `forest_attempts_since_boar` | `INTEGER DEFAULT 0` | :1610 |
| `users` | `forest_attempts_since_wolf` | `INTEGER DEFAULT 0` | :1612 |
| `users` | `forest_sold_day` | `TEXT DEFAULT NULL` | :1622 |
| `users` | `forest_sold_today` | `INTEGER DEFAULT 0` | :1623 |
| `users` | `fountain_used_day` | `TEXT DEFAULT NULL` | :1595 |
| `users` | `fountain_used_today` | `INTEGER DEFAULT 0` | :1596 |
| `users` | `frost_day` | `TEXT` | :1516 |
| `users` | `frost_hits` | `INTEGER DEFAULT 0` | :1515 |
| `users` | `gender` | `TEXT` | :1514 |
| `users` | `lang` | `TEXT DEFAULT 'ru'` | :1274 |
| `users` | `lantern_amber_at` | `TEXT DEFAULT NULL` | :1601 |
| `users` | `lantern_medit_day` | `TEXT DEFAULT NULL` | :1600 |
| `users` | `last_active` | `REAL DEFAULT 0` | :1433 |
| `users` | `last_salary_date` | `TIMESTAMP` | :1300 |
| `users` | `legioner` | `INTEGER DEFAULT 0` | :1921 |
| `users` | `logging_attempts_since_owl` | `INTEGER DEFAULT 0` | :1619 |
| `users` | `logging_attempts_since_snake` | `INTEGER DEFAULT 0` | :1618 |
| `users` | `market_license_expires` | `TEXT DEFAULT NULL` | :1730 |
| `users` | `mine_attempts_since_bat` | `INTEGER DEFAULT 0` | :1615 |
| `users` | `notify_enabled` | `INTEGER DEFAULT 1` | :1294 |
| `users` | `profile_public` | `INTEGER DEFAULT 1` | :1295 |
| `users` | `promoted_rank` | `TEXT` | :1273 |
| `users` | `salary` | `INTEGER DEFAULT 0` | :1298 |
| `users` | `salary_debt` | `INTEGER DEFAULT 0` | :1301 |
| `users` | `salary_period_days` | `INTEGER DEFAULT 7` | :1299 |
| `users` | `seaweed_used_day` | `TEXT DEFAULT NULL` | :1569 |
| `users` | `seaweed_used_today` | `INTEGER DEFAULT 0` | :1568 |
| `users` | `shower_used_day` | `TEXT DEFAULT NULL` | :1598 |
| `users` | `shower_used_today` | `INTEGER DEFAULT 0` | :1605 |
| `users` | `snow_misses` | `INTEGER DEFAULT 0` | :1517 |
| `users` | `special_blocked_until` | `TEXT DEFAULT NULL` | :1583 |
| `users` | `special_fails_today` | `INTEGER DEFAULT 0` | :1582 |
| `users` | `wing` | `TEXT` | :1918 |
| `users` | `xp_balance` | `INTEGER DEFAULT 0` | :1278 |
| `water_fish` | `excluded` | `INTEGER DEFAULT 0` | :1509 |
| `water_fish` | `kind` | `TEXT DEFAULT 'fish'` | :1755 |
| `water_fish` | `super_rare` | `INTEGER DEFAULT 0` | :1758 |
| `wings` | `abbr` | `TEXT DEFAULT ''` | :1562 |
| `wings` | `callsign` | `TEXT DEFAULT ''` | :1564 |
| `wings` | `emoji` | `TEXT DEFAULT ''` | :1565 |
| `wings` | `name` | `TEXT DEFAULT ''` | :1563 |
| `wings` | `num` | `TEXT DEFAULT ''` | :1561 |
| `wings` | `sort_order` | `INTEGER DEFAULT 0` | :1566 |

## 2. Идемпотентные засевы и миграции данных

| Функция | Вызывается из main.py | Назначение (первая строка docstring) | db.py |
|---|---|---|---|
| `backfill_rank_statuses` | — | Разово выдать статусы по текущим званиям всех пилотов (войска и админ-звания). | :7590 |
| `ensure_achievements` | ✅ | Идемпотентно засевает награды-уровни достижений и синхронизирует их. | :16664 |
| `ensure_base_status` | — | Базовый статус «Турист» для каждого нового игрока. | :7973 |
| `ensure_base_statuses` | — | Создаёт базовые статусы иерархии, если их нет. | :7928 |
| `ensure_berry_candy_recipe` | — | Рецепт «Леденец из ягод»: черника + малина + сахар. Создаётся скрытым: | :12555 |
| `ensure_bookshelf_item` | ✅ | Книжный шкаф — расширение жилья (покупается в магазине, идемпотентно). | :18954 |
| `ensure_clan_building` | — | — | :19596 |
| `ensure_clan_cape_item` | — | Клановая накидка: экипировка слота «Клановая накидка». Продаётся в клановой | :12537 |
| `ensure_cooked_base_dishes` | ✅ | Создаёт предметы шести базовых блюд и синхронизирует лечение и цены с COOKED_BASE_DISHES. | :12145 |
| `ensure_cutting_book` | ✅ | Книга разделки для клановой библиотеки + эксклюзивный рецепт «Рыбный стейк с грибным соусом». | :19091 |
| `ensure_cutting_items` | ✅ | Продукты разделки (требуха, ломтики, филе) — ресурсы вне магазина (идемпотентно). | :18850 |
| `ensure_cutting_recipes` | ✅ | Создаёт рецепты разделки как товары магазина (идемпотентно). | :18836 |
| `ensure_duel_items` | ✅ | Товары Дома Дуэлей: дуэльные перчатки (отдельный слот) и клубная карта. | :14040 |
| `ensure_dungeon_enemy_drops` | ✅ | Синхронизирует врагов существующего данжа с DEFAULT_DUNGEON (дропы, HP, награды, | :16100 |
| `ensure_dungeon_reservoir_items` | ✅ | Идемпотентно добавляет предметы водохранилища подземелья (v0.12.0). | :16044 |
| `ensure_dungeon_shop_items` | ✅ | Идемпотентно добавляет предметы данжа (зелье в магазин, трофеи) — для существующих БД. | :15662 |
| `ensure_fire_mushroom_pool` | — | Огненный гриб — на прогалину с весом 15; по 1 снимаем с пяти самых редких грибов. Один раз. | :12393 |
| `ensure_fire_tree_items` | — | Предметы пожертвования и талисмана: скрыты, без цены продажи, не на рынке. | :12325 |
| `ensure_firelab_enemies` | ✅ | Идемпотентно засевает врагов Огненного Лабиринта (4 обычных + босс). | :12660 |
| `ensure_firelab_items` | ✅ | Идемпотентно создаёт предметы Фазы 3 «Дней Пламенного Круговорота». | :12708 |
| `ensure_fishing_enemies` | ✅ | Идемпотентно засевает врагов рыбалки (мутировавший моллюск) из MOLLUSK_SEED. | :12982 |
| `ensure_forest_berry_items` | — | Ягоды (горсть) и шкура медведя: предметы-ресурсы вне магазина. Идемпотентно. | :12517 |
| `ensure_forest_berry_pool` | — | Таблица ягод поиска по зонам (как у грибов): шансы правит админ. Засев — один раз. | :12363 |
| `ensure_forest_enemies` | ✅ | Идемпотентно засевает врагов леса (кабан и Белый Волк Севера). | :12628 |
| `ensure_forest_items` | ✅ | Идемпотентно создаёт предметы леса (грибы, добыча кабана, жареные блюда, яд). | :11178 |
| `ensure_forest_mushrooms` | ✅ | Идемпотентно засевает пул грибов леса из FOREST_DEFAULTS. | :11344 |
| `ensure_forest_zones` | ✅ | Разовый перенос старого пула леса в зону поляны и засев пула опушки. | :11650 |
| `ensure_fried_firewood_v1` | ✅ | Однократно: жареные блюда требуют пак дров, лечат на 15% сильнее и продаются на +10 НМ. | :11976 |
| `ensure_frost_location_blocks` | — | Добавляет «ледяную глыбу» в блокирующие состояния нужных мест (разово, идемпотентно). | :8984 |
| `ensure_gandalf_award` | ✅ | Создаёт награду «Гендальф» (если её нет) и один раз выдаёт её по старым использованиям «Мука». | :14412 |
| `ensure_glade_basic_only` | ✅ | Однократно: опушка — только базовые грибы и ягоды, без ядовитого. | :11940 |
| `ensure_item_rarity_unified` | ✅ | Идемпотентно применяет единую градацию редкости (v0.43.10). | :2497 |
| `ensure_kitchen_recipes_v2` | ✅ | Однократно: пак дров в рецептах кухни (пироги, настойки, энергетик, леденец). | :12016 |
| `ensure_kvp_award` | ✅ | — | :14299 |
| `ensure_kvp_items` | ✅ | Обеспечивает эксклюзивный предмет К.В.П. — «Сержантскую трость». | :14013 |
| `ensure_kvp_user` | — | Гарантирует наличие строки прогресса К.В.П. для игрока. | :14659 |
| `ensure_life_items` | ✅ | Идемпотентно добавляет предметы жилья, мебели, семян, ресурсов и продовольствия. | :15879 |
| `ensure_logging_enemies` | ✅ | Идемпотентно засевает врагов Лесозаготовки (Змея и Неясыть). | :11333 |
| `ensure_logging_items` | ✅ | Идемпотентно создаёт предметы Лесозаготовки (топор, бревна, дропы). | :11290 |
| `ensure_market_license_item` | ✅ | Идемпотентно добавляет «Торговую лицензию» в магазин. | :13563 |
| `ensure_mine_enemies` | ✅ | Идемпотентно засевает врагов копи (Летучая мышь) из MINE_BAT_SEED. | :11279 |
| `ensure_mine_items` | ✅ | Идемпотентно создаёт предметы Железной копи (кирка, руда, самоцветы). | :11247 |
| `ensure_mollusk_items` | ✅ | Идемпотентно создаёт предметы моллюска (из его добычи и готового блюда). | :12988 |
| `ensure_mushroom_book` | ✅ | Книга «Основы грибной кухни Том 1»: три блюда из грибных расходников и эксклюзивное соте. | :19161 |
| `ensure_passport_item` | ✅ | Создаёт предмет «Паспорт Нордхайма» (категория «Документы»), если его нет. | :14453 |
| `ensure_player_housing` | — | Возвращает жильё игрока, создавая муниципальную квартиру для пилота при первом обращении. | :16245 |
| `ensure_processing_book` | ✅ | Создаёт книгу переработки, эксклюзивный рецепт настоя и предмет настоя (идемпотентно). | :18912 |
| `ensure_processing_recipes` | ✅ | Создаёт четыре рецепта переработки как товары магазина (идемпотентно). | :18883 |
| `ensure_rank_statuses_for_troops` | — | Выдать статус по текущему званию игрока (по войскам или админ-назначению). | :7578 |
| `ensure_recipe_shop_item` | — | Синхронизирует товар-рецепт «Рецепт: <name>» с рецептом (менеджер). | :17141 |
| `ensure_recipe_shop_items` | ✅ | Создаёт в магазине предметы-рецепты категории 'recipes'. | :18674 |
| `ensure_recipes` | ✅ | Идемпотентно засевает рецепты и синхронизирует уже существующие. | :16991 |
| `ensure_snake_meat_v1` | ✅ | Однократно: змея лесозаготовки даёт мясо как кабан (50%) — дописываем дроп в уже засеянную базу. | :18863 |
| `ensure_themed_books` | ✅ | Книги «Основы рыбной/мясной кухни Севера»: три базовых блюда и эксклюзивное блюдо с регенерацией. | :19232 |
| `ensure_tourist_booklet` | ✅ | Создаёт предмет «Буклет туриста» и награду «Опытный турист», если их нет. | :14335 |
| `ensure_user_recipes_backfill` | ✅ | Разово открывает все рецепты существующим игрокам. | :19422 |
| `ensure_water_fish` | ✅ | Идемпотентно засевает water_fish из дефолтов. Правившие админом строки | :10714 |
| `ensure_winter_forest` | ✅ | Создаёт зимние грибы, ягоды и ингредиенты переработки и кладёт их в зимние пулы. | :11899 |
| `migrate_legacy_junk` | ✅ | Переносит старые копии мусора (сапог, водоросли) из инвентаря в улов. | :10507 |
| `seed_default_items` | ✅ | Заполняет магазин базовым набором товаров, если он пуст и не было своих товаров. | :13736 |
| `seed_dungeon` | ✅ | — | :13891 |
| `seed_kvp` | ✅ | Создаёт тренировочный данж К.В.П. с врагами (Ефрейтор, Старший сержант), если его нет. | :13962 |
| `seed_locations` | — | Засеивает базовые локации города (Ратуша, Библиотека) как пример управляемого доступа. | :2266 |

## 3. Отдельные скрипты миграций

- `migrate_113.py` — Проверка миграций 0.19.0 на чистой БД: колонки polls, таблица rep_speeches.
- `migrate_113_old.py` — Миграция 0.19.0 поверх БД со старой схемой polls (без closes_at/is_archived).

