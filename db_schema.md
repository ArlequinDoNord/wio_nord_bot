# Схема базы данных WIO Nord Bot

> Написано вручную и может отставать от кода. Источник правды: `database/db.py` (`init_db()`, CREATE TABLE / CREATE INDEX и `_ensure_column`). Колонки `shop_qty`, `shop_limit`, `restock_*` см. MIGRATIONS.md.

Всего таблиц: **117**: 111 создаёт `init_db()` на чистой БД (проверено 2026-12-10 прогоном `init_db()` на временной базе), ещё 6 создаются лениво при первом обращении (`fines`, `forest_berry_zone`, `fire_tree_ledger`, `fire_tree_talisman`, `fire_cook_crafts`, `fire_souvenirs`) — в конце файла.

> **LEGACY** — колонка или таблица остаётся в БД, но новый код её не пишет (или пишет только сброс суток).

- **Миграции** — колонки, которых нет в исходном `CREATE TABLE`, но которые добавляются в существующие БД через `_ensure_column`.
- **UNIQUE** у индекса помечает уникальный индекс.

## `users`

| Колонка |
|---|
| `user_id INTEGER PRIMARY KEY` |
| `username TEXT` |
| `first_name TEXT` |
| `last_name TEXT` |
| `photo_file_id TEXT` |
| `troops INTEGER DEFAULT 0` |
| `nordmarks INTEGER DEFAULT 10` |
| `ap INTEGER DEFAULT 100` |
| `ap_max INTEGER DEFAULT 150` |
| `state TEXT DEFAULT 'нормально'` |
| `state_effects TEXT DEFAULT '{}'` |
| `promoted_rank TEXT` |
| `status_text TEXT DEFAULT 'Боевой пилот'` |
| `about TEXT DEFAULT ''` |
| `notify_enabled INTEGER DEFAULT 1` |
| `profile_public INTEGER DEFAULT 1` |
| `equipment TEXT DEFAULT '{}'` |
| `salary INTEGER DEFAULT 0` |
| `salary_period_days INTEGER DEFAULT 7` |
| `last_salary_date TIMESTAMP` |
| `salary_debt INTEGER DEFAULT 0` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Добавлено миграциями (`_ensure_column`):**

| Колонка | Тип |
|---|---|
| `xp_balance` | `INTEGER DEFAULT 0` |
| `ap_restored_day` | `TEXT DEFAULT NULL` |
| `ap_restored_today` | `INTEGER DEFAULT 0` |
| `duel_rating` | `INTEGER DEFAULT 0` |
| `duel_wins` | `INTEGER DEFAULT 0` |
| `duel_losses` | `INTEGER DEFAULT 0` |
| `last_active` | `REAL DEFAULT 0` |
| `fishing_bait` | `TEXT DEFAULT ''` |
| `callsign` | `TEXT` |
| `seaweed_used_today` | `INTEGER DEFAULT 0` |
| `seaweed_used_day` | `TEXT DEFAULT NULL` |
| `ap_recovery_day` | `TEXT DEFAULT NULL` |
| `beer_used_today` | `INTEGER DEFAULT 0` |
| `beer_used_day` | `TEXT DEFAULT NULL` |
| `alcohol_weak_used_today` | `INTEGER DEFAULT 0` |
| `alcohol_weak_used_day` | `TEXT DEFAULT NULL` |
| `alcohol_strong_used_today` | `INTEGER DEFAULT 0` |
| `alcohol_strong_used_day` | `TEXT DEFAULT NULL` |
| `special_fails_today` | `INTEGER DEFAULT 0` |
| `special_blocked_until` | `TEXT DEFAULT NULL` |
| `fountain_used_day` | `TEXT DEFAULT NULL` |
| `fountain_used_today` | `INTEGER DEFAULT 0` |
| `shower_used_day` | `TEXT DEFAULT NULL` |
| `shower_used_today` | `INTEGER DEFAULT 0` |
| `fish_sold_day` | `TEXT DEFAULT NULL` — **LEGACY** (с v0.48 не растёт; суточный лимит — `sale_daily`, bucket `fish`) |
| `fish_sold_today` | `INTEGER DEFAULT 0` — **LEGACY** (см. выше; daily-сброс только обнуляет) |
| `forest_attempts_since_boar` | `INTEGER DEFAULT 0` |
| `forest_attempts_since_wolf` | `INTEGER DEFAULT 0` |
| `mine_attempts_since_bat` | `INTEGER DEFAULT 0` |
| `logging_attempts_since_snake` | `INTEGER DEFAULT 0` |
| `logging_attempts_since_owl` | `INTEGER DEFAULT 0` |
| `forest_sold_day` | `TEXT DEFAULT NULL` — **LEGACY** (лимит грибов/ягод — `sale_daily`, bucket `mush`) |
| `forest_sold_today` | `INTEGER DEFAULT 0` — **LEGACY** (см. выше) |
| `lang` | `TEXT DEFAULT 'ru'` |
| `gender` | `TEXT` |
| `frost_hits` | `INTEGER DEFAULT 0` |
| `frost_day` | `TEXT` |
| `snow_misses` | `INTEGER DEFAULT 0` |
| `active_buff_day` | `TEXT` |
| `lantern_medit_day` | `TEXT DEFAULT NULL` |
| `lantern_amber_at` | `TEXT DEFAULT NULL` |
| `dodge_buff_until` | `TEXT DEFAULT NULL` |
| `dodge_buff_pct` | `INTEGER DEFAULT 0` |
| `market_license_expires` | `TEXT DEFAULT NULL` |
| `callsign_free_used` | `INTEGER DEFAULT 0` |
| `wing` | `TEXT` |
| `legioner` | `INTEGER DEFAULT 0` |

## `items`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `name TEXT NOT NULL` |
| `description TEXT` |
| `photo_file_id TEXT` |
| `price INTEGER NOT NULL` |
| `sell_price INTEGER NOT NULL` |
| `rarity INTEGER DEFAULT 1` |
| `category TEXT DEFAULT 'special'` |
| `is_available INTEGER DEFAULT 1` |
| `stock INTEGER DEFAULT -1` |
| `added_by INTEGER` |
| `produced_by INTEGER` |
| `production_time_hours INTEGER DEFAULT 0` |
| `ap_cost INTEGER DEFAULT 0` |
| `heal INTEGER DEFAULT 0` |
| `armor INTEGER DEFAULT 0` |
| `drink_effect TEXT DEFAULT NULL` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Добавлено миграциями (`_ensure_column`):**

| Колонка | Тип |
|---|---|
| `required_status` | `TEXT` |
| `crit_chance` | `INTEGER DEFAULT 0` |
| `crit_mult` | `REAL DEFAULT 0` |
| `equip_slot` | `TEXT` |
| `damage` | `INTEGER DEFAULT 0` |
| `cure_poison` | `INTEGER DEFAULT 0` |
| `regen` | `INTEGER DEFAULT 0` |
| `cure_frostbite` | `INTEGER DEFAULT 0` |
| `market_ok` | `INTEGER DEFAULT 0` |
| `plant_name` | `TEXT` |
| `weapon_effect` | `TEXT` |
| `weapon_effect_chance` | `INTEGER DEFAULT 0` |
| `weapon_effect_dmg` | `INTEGER DEFAULT 0` |
| `housing_type` | `TEXT` |
| `housing_slots` | `INTEGER` |
| `loot_only` | `INTEGER DEFAULT 0` |
| `weapon_effect_dmg` | `INTEGER DEFAULT 0` |
| `heal_bonus_pct` | `INTEGER DEFAULT 0` |
| `dodge_bonus` | `INTEGER DEFAULT 0` |
| `regen_turns` | `INTEGER DEFAULT 0` |
| `dodge_buff_pct` | `INTEGER DEFAULT 0` |
| `restock_enabled` | `INTEGER DEFAULT 0` |
| `restock_target` | `INTEGER DEFAULT 0` |
| `shop_limit` | `INTEGER DEFAULT 0` |

## `inventory`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `user_id INTEGER NOT NULL` |
| `item_id INTEGER NOT NULL` |
| `quantity INTEGER DEFAULT 1` |

**Добавлено миграциями (`_ensure_column`):**

| Колонка | Тип |
|---|---|
| `expires_at` | `TIMESTAMP` |
| `plant_data` | `TEXT` |
| `shop_qty` | `INTEGER DEFAULT 0` (сколько из quantity куплено в магазине; клампится триггером `trg_inventory_shop_clamp`) |

**Триггеры:** `trg_inventory_move_insert/update/delete` пишут каждое изменение количества в `inventory_moves` (журнал движений).

## `transactions`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `from_user INTEGER` |
| `to_user INTEGER` |
| `amount INTEGER NOT NULL` |
| `tx_type TEXT NOT NULL` |
| `description TEXT` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

## `trades`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `from_user INTEGER NOT NULL` |
| `to_user INTEGER NOT NULL` |
| `from_item_id INTEGER` |
| `from_item_qty INTEGER DEFAULT 0` |
| `from_nordmarks INTEGER DEFAULT 0` |
| `to_item_id INTEGER` |
| `to_item_qty INTEGER DEFAULT 0` |
| `to_nordmarks INTEGER DEFAULT 0` |
| `status TEXT DEFAULT 'pending'` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

## `polls`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `admin_id INTEGER NOT NULL` |
| `question TEXT NOT NULL` |
| `options TEXT NOT NULL` |
| `is_active INTEGER DEFAULT 1` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Добавлено миграциями (`_ensure_column`):**

| Колонка | Тип |
|---|---|
| `closed_by` | `INTEGER` |
| `closed_at` | `TIMESTAMP` |
| `closes_at` | `TIMESTAMP` |
| `is_archived` | `INTEGER DEFAULT 0` |
| `archived_day` | `TEXT DEFAULT ''` |

## `poll_votes`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `poll_id INTEGER NOT NULL` |
| `user_id INTEGER NOT NULL` |
| `option_index INTEGER NOT NULL` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

## `news_releases`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `title TEXT NOT NULL` |
| `body TEXT DEFAULT ''` |
| `photo_file_id TEXT` |
| `author_id INTEGER NOT NULL` |
| `author_name TEXT DEFAULT ''` |
| `created_at TEXT NOT NULL DEFAULT ''` |
| `edited INTEGER DEFAULT 0` |

## `daily_limits`

| Колонка |
|---|
| `admin_id INTEGER NOT NULL` |
| `date TEXT NOT NULL` |
| `spent INTEGER DEFAULT 0` |

**Составной PRIMARY KEY:** (admin_id, date)

## `treasury`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `balance INTEGER DEFAULT 0` |

## `award_monthly_paid`

| Колонка |
|---|
| `user_id INTEGER NOT NULL` |
| `award_id INTEGER NOT NULL` |
| `month TEXT NOT NULL` |
| `paid_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Составной PRIMARY KEY:** (user_id, award_id, month)

## `role_salaries`

| Колонка |
|---|
| `role TEXT PRIMARY KEY` |
| `amount INTEGER NOT NULL DEFAULT 0` |

## `role_salary_paid`

| Колонка |
|---|
| `user_id INTEGER NOT NULL` |
| `month TEXT NOT NULL` |
| `amount INTEGER DEFAULT 0` |
| `paid_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Составной PRIMARY KEY:** (user_id, month)

## `role_dismissal_paid`

| Колонка |
|---|
| `user_id INTEGER NOT NULL` |
| `role TEXT NOT NULL` |
| `month TEXT NOT NULL` |
| `amount INTEGER DEFAULT 0` |
| `paid_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Составной PRIMARY KEY:** (user_id, role, month)

## `news_pub_paid`

| Колонка |
|---|
| `user_id INTEGER NOT NULL` |
| `month TEXT NOT NULL` |
| `count INTEGER DEFAULT 0` |

**Составной PRIMARY KEY:** (user_id, month)

## `settings`

| Колонка |
|---|
| `key TEXT PRIMARY KEY` |
| `value TEXT NOT NULL DEFAULT ''` |

## `library_cards`

| Колонка |
|---|
| `user_id INTEGER NOT NULL` |
| `card_type TEXT NOT NULL` |
| `expires_at TEXT NOT NULL` |

**Составной PRIMARY KEY:** (user_id, card_type)

## `library_books`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `section TEXT NOT NULL` |
| `title TEXT NOT NULL` |
| `author TEXT DEFAULT ''` |
| `description TEXT DEFAULT ''` |
| `cover_file_id TEXT` |
| `file_id TEXT` |
| `file_type TEXT` |
| `url TEXT` |
| `added_by INTEGER` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

## `interactions`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `from_user INTEGER NOT NULL` |
| `to_user INTEGER NOT NULL` |
| `interaction_type TEXT NOT NULL` |
| `state_change TEXT` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

## `duel_runs`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `challenger_id INTEGER NOT NULL` |
| `opponent_id INTEGER NOT NULL` |
| `status TEXT NOT NULL DEFAULT 'invited'` |
| `challenger_hp INTEGER NOT NULL DEFAULT 0` |
| `opponent_hp INTEGER NOT NULL DEFAULT 0` |
| `challenger_hp_max INTEGER NOT NULL DEFAULT 0` |
| `opponent_hp_max INTEGER NOT NULL DEFAULT 0` |
| `turn INTEGER NOT NULL DEFAULT 1` |
| `challenger_atk TEXT` |
| `challenger_def TEXT` |
| `opponent_atk TEXT` |
| `opponent_def TEXT` |
| `winner_id INTEGER` |
| `rating_delta INTEGER DEFAULT 0` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |
| `updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Индексы:**

- `idx_duel_runs_challenger` по (challenger_id, status)
- `idx_duel_runs_opponent` по (opponent_id, status)

## `buildings`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `name TEXT NOT NULL` |
| `description TEXT` |
| `photo_file_id TEXT` |
| `price INTEGER NOT NULL` |
| `category TEXT DEFAULT 'production'` |
| `production_type TEXT` |
| `production_item_id INTEGER` |
| `production_time_hours INTEGER DEFAULT 24` |
| `requires_resources INTEGER DEFAULT 0` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Добавлено миграциями (`_ensure_column`):**

| Колонка | Тип |
|---|---|
| `required_status` | `TEXT` |

## `user_buildings`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `user_id INTEGER NOT NULL` |
| `building_id INTEGER NOT NULL` |
| `level INTEGER DEFAULT 1` |
| `purchased_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

## `production_queue`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `user_id INTEGER NOT NULL` |
| `building_id INTEGER NOT NULL` |
| `recipe_item_id INTEGER NOT NULL` |
| `ap_cost INTEGER NOT NULL` |
| `resources_used TEXT DEFAULT '{}'` |
| `started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |
| `completes_at TIMESTAMP NOT NULL` |
| `status TEXT DEFAULT 'active'` |

## `dungeon_progress`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `user_id INTEGER NOT NULL` |
| `floor INTEGER DEFAULT 1` |
| `enemies_defeated INTEGER DEFAULT 0` |
| `items_found TEXT DEFAULT '[]'` |

## `dungeon_rewards`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `user_id INTEGER NOT NULL` |
| `item_id INTEGER NOT NULL` |
| `floor INTEGER NOT NULL` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

## `dungeons`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `name TEXT NOT NULL` |
| `description TEXT` |
| `floors_count INTEGER DEFAULT 1` |
| `rooms_per_floor INTEGER DEFAULT 10` |
| `is_active INTEGER DEFAULT 1` |
| `photo_dawn TEXT` |
| `photo_day TEXT` |
| `photo_sunset TEXT` |
| `photo_night TEXT` |

**Добавлено миграциями (`_ensure_column`):**

| Колонка | Тип |
|---|---|
| `photo_water` | `TEXT` |
| `photo_rope` | `TEXT` |
| `is_training` | `INTEGER DEFAULT 0` |
| `rooms_map` | `TEXT` |

## `dungeon_enemies`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `dungeon_id INTEGER NOT NULL` |
| `floor INTEGER NOT NULL` |
| `name TEXT NOT NULL` |
| `hp INTEGER NOT NULL` |
| `attack INTEGER NOT NULL` |
| `reward_nm INTEGER DEFAULT 5` |
| `is_boss INTEGER DEFAULT 0` |
| `drops TEXT DEFAULT '[]'` |
| `dodge INTEGER DEFAULT 0` |

**Добавлено миграциями (`_ensure_column`):**

| Колонка | Тип |
|---|---|
| `image` | `TEXT` |
| `poison_chance` | `INTEGER DEFAULT 0` |
| `poison_dmg` | `INTEGER DEFAULT 0` |
| `description` | `TEXT` |
| `damage_min` | `INTEGER DEFAULT 0` |
| `damage_max` | `INTEGER DEFAULT 0` |
| `armor` | `INTEGER DEFAULT 0` |
| `dodge_chance` | `INTEGER DEFAULT 0` |
| `crit_chance` | `INTEGER DEFAULT 0` |
| `crit_mult` | `REAL DEFAULT 1.5` |
| `abilities` | `TEXT DEFAULT '[]'` |
| `admin_tuned` | `INTEGER DEFAULT 0` |
| `bleed_chance` | `INTEGER DEFAULT 0` |
| `bleed_dmg` | `INTEGER DEFAULT 0` |
| `frostbite_chance` | `INTEGER DEFAULT 0` |
| `on_hit_effects` | `TEXT DEFAULT NULL` (v0.38.0, JSON-массив эффектов при ударе) |

## `dungeon_items`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `dungeon_id INTEGER NOT NULL` |
| `floor INTEGER NOT NULL` |
| `item_id INTEGER NOT NULL` |
| `drop_chance REAL DEFAULT 0.1` |

## `player_dungeon_run`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `user_id INTEGER NOT NULL` |
| `dungeon_id INTEGER NOT NULL` |
| `floor INTEGER DEFAULT 1` |
| `room_number INTEGER DEFAULT 0` |
| `hp INTEGER DEFAULT 100` |
| `hp_max INTEGER DEFAULT 100` |
| `is_active INTEGER DEFAULT 1` |
| `started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Добавлено миграциями (`_ensure_column`):**

| Колонка | Тип |
|---|---|
| `loot_nm` | `INTEGER DEFAULT 0` |

## `player_dungeon_inventory`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `run_id INTEGER NOT NULL` |
| `item_id INTEGER NOT NULL` |
| `quantity INTEGER DEFAULT 1` |

## `player_kvp`

| Колонка |
|---|
| `user_id INTEGER PRIMARY KEY` |
| `completions INTEGER DEFAULT 0` |
| `badge_awarded INTEGER DEFAULT 0` |
| `stick_dropped INTEGER DEFAULT 0` |

## `reports`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `user_id INTEGER NOT NULL` |
| `screenshot_file_id TEXT` |
| `troops_reported INTEGER NOT NULL` |
| `region TEXT` |
| `status TEXT DEFAULT 'pending'` |
| `reviewed_by INTEGER` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Добавлено миграциями (`_ensure_column`):**

| Колонка | Тип |
|---|---|
| `total_troops` | `INTEGER DEFAULT 0` |
| `credited_troops` | `INTEGER` |
| `paid` | `INTEGER DEFAULT 0` |

**Индексы:**

- `idx_reports_created` по (created_at)

## `resource_sources`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `user_id INTEGER NOT NULL` |
| `item_id INTEGER NOT NULL` |
| `building_id INTEGER` |
| `interval_days INTEGER DEFAULT 3` |
| `last_harvest TIMESTAMP` |

## `region_stats`

| Колонка |
|---|
| `region TEXT PRIMARY KEY` |
| `troops_total INTEGER DEFAULT 0` |
| `pilots_count INTEGER DEFAULT 0` |
| `computed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

## `state_log`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `user_id INTEGER NOT NULL` |
| `old_state TEXT` |
| `new_state TEXT` |
| `reason TEXT` |
| `caused_by INTEGER` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

## `user_roles`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `telegram_id INTEGER NOT NULL` |
| `role TEXT NOT NULL` |
| `granted_by INTEGER` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

## `wing_commanders`

| Колонка |
|---|
| `wing TEXT PRIMARY KEY` |
| `user_id INTEGER NOT NULL` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

## `wing_deputies`

| Колонка |
|---|
| `wing TEXT PRIMARY KEY` |
| `user_id INTEGER NOT NULL` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

## `wings`

| Колонка |
|---|
| `key TEXT PRIMARY KEY` |
| `num TEXT NOT NULL DEFAULT ''` |
| `abbr TEXT NOT NULL DEFAULT ''` |
| `name TEXT NOT NULL DEFAULT ''` |
| `callsign TEXT NOT NULL DEFAULT ''` |
| `emoji TEXT NOT NULL DEFAULT ''` |
| `sort_order INTEGER DEFAULT 0` |

Сид (в коде): `1`–`4` (крылья/спецотряд) + `reserve` («🪖 Резерв», sort_order 99) —
пилоты без формирования (`users.wing` NULL → `reserve`, миграция `mig_reserve_wing`).

## `admin_logs`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `admin_id INTEGER NOT NULL` |
| `action TEXT NOT NULL` |
| `target_id INTEGER` |
| `details TEXT` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

## `report_notify_tiers`

| Колонка |
|---|
| `user_id INTEGER NOT NULL` |
| `day TEXT NOT NULL` |
| `tier INTEGER NOT NULL DEFAULT 0` |
| `updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Составной PRIMARY KEY:** (user_id, day)

## `activity_log`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `user_id INTEGER NOT NULL` |
| `action TEXT NOT NULL` |
| `details TEXT` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Индексы:**

- `idx_activity_user` по (user_id, id)

## `ap_log`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `user_id INTEGER NOT NULL` |
| `delta INTEGER NOT NULL` |
| `ap_before INTEGER NOT NULL` |
| `ap_after INTEGER NOT NULL` |
| `reason TEXT` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Индексы:**

- `idx_ap_user` по (user_id, id)

## `location_visits`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `user_id INTEGER NOT NULL` |
| `location_key TEXT NOT NULL` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Индексы:**

- `idx_locvis_user` по (user_id, id)
- `idx_locvis_loc` по (location_key, created_at)

## `booklet_visits`

| Колонка |
|---|
| `user_id INTEGER NOT NULL` |
| `location_key TEXT NOT NULL` |
| `visited_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Составной PRIMARY KEY:** (user_id, location_key)

## `booklet_claims`

| Колонка |
|---|
| `user_id INTEGER PRIMARY KEY` |
| `claimed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

## `nii_reports`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `user_id INTEGER NOT NULL` |
| `text TEXT NOT NULL` |
| `photo_file_id TEXT` |
| `status TEXT DEFAULT 'open'` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Индексы:**

- `idx_nii_user` по (user_id, id)
- `idx_nii_created` по (created_at)

## `locations`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `key TEXT NOT NULL` |
| `name TEXT NOT NULL` |
| `description TEXT` |
| `access_mode TEXT NOT NULL DEFAULT 'all'` |
| `required_status TEXT` |
| `blocking_states TEXT DEFAULT '[]'` |
| `preview_photo TEXT` |
| `photo_dawn TEXT` |
| `photo_day TEXT` |
| `photo_sunset TEXT` |
| `photo_night TEXT` |
| `sort_order INTEGER DEFAULT 0` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Добавлено миграциями (`_ensure_column`):**

| Колонка | Тип |
|---|---|
| `visits` | `INTEGER DEFAULT 0` |
| `season_photos` | `TEXT DEFAULT NULL` |
| `glade_photo` | `TEXT DEFAULT NULL` |
| `clearing_photo` | `TEXT DEFAULT NULL` |
| `mine_level_photo` | `TEXT DEFAULT NULL` |
| `storage_photo` | `TEXT DEFAULT NULL` |
| `logging_photo` | `TEXT DEFAULT NULL` |

## `park_statues`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `name TEXT NOT NULL` |
| `description TEXT` |
| `image_dawn TEXT` |
| `image_day TEXT` |
| `image_sunset TEXT` |
| `image_night TEXT` |
| `created_by INTEGER` |
| `sort_order INTEGER DEFAULT 0` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

## `fish_catches`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `user_id INTEGER NOT NULL` |
| `item_id INTEGER NOT NULL` |
| `weight INTEGER NOT NULL DEFAULT 1` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |
| `sold_at TIMESTAMP` |

**Добавлено миграциями (`_ensure_column`):**

| Колонка | Тип |
|---|---|
| `expires_at` | `TIMESTAMP` |
| `kind` | `TEXT DEFAULT 'fish'` |

Улов (свежая рыба с порчей по `expires_at`). Поле `weight` — **LEGACY**: цена за штуку от веса не зависит (`fish_sell_price`), новые уловы пишутся с `weight = 1`; старые значения 1–3 в БД остались.

**Индексы:**

- `idx_fish_catches_user` по (user_id, sold_at)

## `market_fish`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `seller_id INTEGER NOT NULL` |
| `item_id INTEGER NOT NULL` |
| `weight INTEGER NOT NULL DEFAULT 1` |
| `price INTEGER NOT NULL` |
| `remaining_sec INTEGER NOT NULL` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Добавлено миграциями (`_ensure_column`):**

| Колонка | Тип |
|---|---|
| `base_price` | `INTEGER DEFAULT 0` |

**Индексы:**

- `idx_market_fish` по (created_at)

## `market_items`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `seller_id INTEGER NOT NULL` |
| `item_id INTEGER NOT NULL` |
| `price INTEGER NOT NULL` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Индексы:**

- `idx_market_items` по (created_at)

## `statuses`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `name TEXT NOT NULL` |
| `access_tag TEXT` |
| `description TEXT` |
| `sort_order INTEGER DEFAULT 0` |
| `created_by INTEGER` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

## `user_statuses`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `user_id INTEGER NOT NULL` |
| `status_id INTEGER NOT NULL` |
| `granted_by INTEGER` |
| `is_selected INTEGER DEFAULT 0` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

## `awards`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `name TEXT NOT NULL` |
| `description TEXT` |
| `emoji TEXT DEFAULT '🏅'` |
| `created_by INTEGER` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Добавлено миграциями (`_ensure_column`):**

| Колонка | Тип |
|---|---|
| `image` | `TEXT` |
| `bonus_attack` | `INTEGER DEFAULT 0` |
| `bonus_defense` | `INTEGER DEFAULT 0` |
| `bonus_dodge` | `INTEGER DEFAULT 0` |
| `bonus_fishing` | `INTEGER DEFAULT 0` |
| `bonus_hp` | `INTEGER DEFAULT 0` |
| `bonus_crit` | `INTEGER DEFAULT 0` |
| `bonus_shop_discount` | `INTEGER DEFAULT 0` |
| `bonus_report_tax` | `INTEGER DEFAULT 0` |
| `reward_nm` | `INTEGER DEFAULT 0` |
| `monthly_nm` | `INTEGER DEFAULT 0` |
| `achievement_key` | `TEXT DEFAULT NULL` |
| `achievement_level` | `INTEGER DEFAULT 0` |
| `bonus_json` | `TEXT DEFAULT '{}'` |

## `user_awards`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `user_id INTEGER NOT NULL` |
| `award_id INTEGER NOT NULL` |
| `granted_by INTEGER` |
| `comment TEXT` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

## `user_achievements`

| Колонка |
|---|
| `user_id INTEGER NOT NULL` |
| `akey TEXT NOT NULL` |
| `level INTEGER NOT NULL DEFAULT 0` |
| `progress INTEGER NOT NULL DEFAULT 0` |
| `updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Составной PRIMARY KEY:** (user_id, akey)

## `city_storage`

| Колонка |
|---|
| `item_id INTEGER PRIMARY KEY` |
| `qty INTEGER NOT NULL DEFAULT 0` |
| `updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**FOREIGN KEY:** item_id → items(id)

## `player_housing`

| Колонка |
|---|
| `user_id INTEGER PRIMARY KEY` |
| `housing_type TEXT DEFAULT 'municipal'` |
| `purchased_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Добавлено миграциями (`_ensure_column`):**

| Колонка | Тип |
|---|---|
| `expansions_installed` | `INTEGER DEFAULT 0` |
| `tax_last_check` | `TEXT DEFAULT NULL` |
| `tax_unpaid_months` | `INTEGER DEFAULT 0` |
| `housing_label` | `TEXT` |
| `housing_slots` | `INTEGER` |

## `housing_slots`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `user_id INTEGER NOT NULL` |
| `slot_index INTEGER NOT NULL` |
| `expansion_type TEXT` |
| `expansion_level INTEGER DEFAULT 1` |
| `plant_data TEXT DEFAULT '{}'` |

**Добавлено миграциями (`_ensure_column`):**

| Колонка | Тип |
|---|---|
| `embedded` | `INTEGER DEFAULT 0` |

## `recipes`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `name TEXT NOT NULL` |
| `description TEXT` |
| `result_item_name TEXT NOT NULL` |
| `result_quantity INTEGER DEFAULT 1` |
| `required_expansion TEXT` |
| `required_level INTEGER DEFAULT 1` |
| `ingredients TEXT NOT NULL DEFAULT '[]'` |
| `ap_cost INTEGER DEFAULT 0` |
| `production_time INTEGER DEFAULT 30` |
| `rarity INTEGER DEFAULT 1` |
| `is_available INTEGER DEFAULT 1` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

## `recipe_book_items`

Связка «предмет-книга → рецепты». Книга — обычный предмет категории
`recipes` с именем `Книга рецептов: <название>`; при использовании открывает
все свои доступные рецепты (`learn_recipe_from_item`).

| Колонка |
|---|
| `book_item_id INTEGER NOT NULL` |
| `recipe_id INTEGER NOT NULL` |

**Составной PRIMARY KEY:** (book_item_id, recipe_id)

## `water_fish`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `water TEXT NOT NULL` |
| `item_id INTEGER NOT NULL` |
| `day_weight INTEGER DEFAULT 0` |
| `night_weight INTEGER DEFAULT 0` |
| `photo_file_id TEXT` |
| `admin_tuned INTEGER DEFAULT 0` |
| `super_rare INTEGER DEFAULT 0` |

**Добавлено миграциями (`_ensure_column`):**

| Колонка | Тип |
|---|---|
| `excluded` | `INTEGER DEFAULT 0` |
| `kind` | `TEXT DEFAULT 'fish'` |

## `water_junk`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `water TEXT NOT NULL` |
| `name TEXT NOT NULL` |
| `chance INTEGER DEFAULT 15` |
| `photo_file_id TEXT` |
| `admin_tuned INTEGER DEFAULT 0` |

## `forest_mushrooms`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `item_id INTEGER NOT NULL` |
| `chance INTEGER DEFAULT 10` |
| `kind TEXT DEFAULT 'edible'` |
| `photo_file_id TEXT` |
| `admin_tuned INTEGER DEFAULT 0` |
| `excluded INTEGER DEFAULT 0` |
| `zone TEXT DEFAULT 'clearing'` |

## `forest_enemies`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `key TEXT` |
| `spot TEXT DEFAULT 'forest'` |
| `name TEXT NOT NULL` |
| `hp INTEGER DEFAULT 30` |
| `dmg_min INTEGER DEFAULT 5` |
| `dmg_max INTEGER DEFAULT 9` |
| `dodge INTEGER DEFAULT 0` |
| `loss_ap INTEGER DEFAULT 0` |
| `bleed_chance INTEGER DEFAULT 0` |
| `bleed_dmg INTEGER DEFAULT 0` |
| `chance REAL DEFAULT 0` |
| `pity_target INTEGER DEFAULT 0` |
| `reward_nm INTEGER DEFAULT 0` |
| `drops TEXT DEFAULT '[]'` |
| `description TEXT` |
| `image TEXT` |
| `photo_key TEXT` |
| `enabled INTEGER DEFAULT 1` |
| `admin_tuned INTEGER DEFAULT 0` |

**Добавлено миграциями (`_ensure_column`):**

| Колонка | Тип |
|---|---|
| `armor` | `INTEGER DEFAULT 0` |
| `dodge_chance` | `INTEGER DEFAULT 0` |
| `crit_chance` | `INTEGER DEFAULT 0` |
| `crit_mult` | `REAL DEFAULT 1.5` |
| `abilities` | `TEXT DEFAULT '[]'` |
| `on_hit_effects` | `TEXT DEFAULT NULL` (v0.38.0, JSON-массив эффектов при ударе) |

## `fishing_enemies`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `key TEXT` |
| `spot TEXT DEFAULT 'reservoir'` |
| `name TEXT NOT NULL` |
| `hp INTEGER DEFAULT 30` |
| `dmg_min INTEGER DEFAULT 5` |
| `dmg_max INTEGER DEFAULT 9` |
| `dodge INTEGER DEFAULT 0` |
| `loss_ap INTEGER DEFAULT 0` |
| `bleed_chance INTEGER DEFAULT 0` |
| `bleed_dmg INTEGER DEFAULT 0` |
| `chance REAL DEFAULT 0` |
| `pity_target INTEGER DEFAULT 0` |
| `reward_nm INTEGER DEFAULT 0` |
| `drops TEXT DEFAULT '[]'` |
| `description TEXT` |
| `image TEXT` |
| `photo_key TEXT` |
| `enabled INTEGER DEFAULT 1` |
| `admin_tuned INTEGER DEFAULT 0` |

**Добавлено миграциями (`_ensure_column`):**

| Колонка | Тип |
|---|---|
| `on_hit_effects` | `TEXT DEFAULT NULL` (v0.38.0, JSON-массив эффектов при ударе) |

## `mine_enemies`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `key TEXT` |
| `spot TEXT DEFAULT 'iron'` |
| `name TEXT NOT NULL` |
| `hp INTEGER DEFAULT 30` |
| `dmg_min INTEGER DEFAULT 5` |
| `dmg_max INTEGER DEFAULT 9` |
| `dodge INTEGER DEFAULT 0` |
| `loss_ap INTEGER DEFAULT 0` |
| `bleed_chance INTEGER DEFAULT 0` |
| `bleed_dmg INTEGER DEFAULT 0` |
| `chance REAL DEFAULT 0` |
| `pity_target INTEGER DEFAULT 0` |
| `reward_nm INTEGER DEFAULT 0` |
| `drops TEXT DEFAULT '[]'` |
| `description TEXT` |
| `image TEXT` |
| `photo_key TEXT` |
| `enabled INTEGER DEFAULT 1` |
| `admin_tuned INTEGER DEFAULT 0` |

**Добавлено миграциями (`_ensure_column`):**

| Колонка | Тип |
|---|---|
| `armor` | `INTEGER DEFAULT 0` |
| `dodge_chance` | `INTEGER DEFAULT 0` |
| `crit_chance` | `INTEGER DEFAULT 0` |
| `crit_mult` | `REAL DEFAULT 1.5` |
| `abilities` | `TEXT DEFAULT '[]'` |
| `on_hit_effects` | `TEXT DEFAULT NULL` (v0.38.0, JSON-массив эффектов при ударе) |

## `logging_enemies`

Враги Лесозаготовки (v0.37.0): Лесная змея (`snake`) и Неясыть (`owl`).
Набор колонок повторяет `mine_enemies`; миграции добавляют те же колонки,
что и у копи (`armor`, `dodge_chance`, `crit_chance`, `crit_mult`, `abilities`).
v0.38.0: колонка `on_hit_effects` (у `snake` — яд, у `owl` — «ослеплён»).

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `key TEXT` |
| `spot TEXT DEFAULT 'logging'` |
| `name TEXT NOT NULL` |
| `hp INTEGER DEFAULT 30` |
| `dmg_min INTEGER DEFAULT 5` |
| `dmg_max INTEGER DEFAULT 9` |
| `dodge INTEGER DEFAULT 0` |
| `loss_ap INTEGER DEFAULT 0` |
| `bleed_chance INTEGER DEFAULT 0` |
| `bleed_dmg INTEGER DEFAULT 0` |
| `chance REAL DEFAULT 0` |
| `pity_target INTEGER DEFAULT 0` |
| `reward_nm INTEGER DEFAULT 0` |
| `drops TEXT DEFAULT '[]'` |
| `description TEXT` |
| `image TEXT` |
| `photo_key TEXT` |
| `enabled INTEGER DEFAULT 1` |
| `admin_tuned INTEGER DEFAULT 0` |

## `wall_posts`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `user_id INTEGER NOT NULL` |
| `text TEXT NOT NULL` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |
| `created_day TEXT NOT NULL DEFAULT ''` |
| `tier INTEGER DEFAULT 0` |
| `cost INTEGER DEFAULT 0` |

## `wall_archives`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `title TEXT NOT NULL` |
| `period_start TEXT NOT NULL DEFAULT ''` |
| `period_end TEXT NOT NULL DEFAULT ''` |
| `post_count INTEGER DEFAULT 0` |
| `archived_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

## `wall_archive_posts`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `archive_id INTEGER NOT NULL` |
| `post_id INTEGER NOT NULL` |
| `user_id INTEGER NOT NULL` |
| `text TEXT NOT NULL` |
| `created_at TEXT NOT NULL DEFAULT ''` |
| `created_day TEXT NOT NULL DEFAULT ''` |
| `cost INTEGER DEFAULT 0` |
| `tier INTEGER DEFAULT 0` |

## `clans`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY` |
| `kind TEXT NOT NULL DEFAULT 'clan'` |
| `name TEXT NOT NULL` |
| `description TEXT DEFAULT ''` |
| `photo_file_id TEXT` |
| `leader_id INTEGER` |
| `created_by INTEGER` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

## `clan_members`

| Колонка |
|---|
| `clan_id INTEGER NOT NULL` |
| `user_id INTEGER NOT NULL` |
| `joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Составной PRIMARY KEY:** (clan_id, user_id)

**Добавлено миграциями (`_ensure_column`):**

| Колонка | Тип |
|---|---|
| `role` | `TEXT NOT NULL DEFAULT 'member'` (v0.39.x иерархия: `leader`/`seneschal`/`banner`/`elder`/`member`, `CLAN_ROLES` в config) |

## `clan_requests`

| Колонка |
|---|
| `clan_id INTEGER NOT NULL` |
| `user_id INTEGER NOT NULL` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Составной PRIMARY KEY:** (clan_id, user_id)

## `clan_storage`

| Колонка |
|---|
| `clan_id INTEGER NOT NULL` |
| `item_id INTEGER NOT NULL` |
| `qty INTEGER NOT NULL DEFAULT 0` |
| `updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Составной PRIMARY KEY:** (clan_id, item_id)

**Индексы:**

- `idx_clan_storage_clan` по (clan_id)

## `clan_build_contrib`

| Колонка |
|---|
| `id INTEGER PRIMARY KEY AUTOINCREMENT` |
| `clan_id INTEGER NOT NULL` |
| `user_id INTEGER NOT NULL` |
| `item_id INTEGER NOT NULL` |
| `qty INTEGER NOT NULL` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Индексы:**

- `idx_clan_contrib_clan` по (clan_id)

## `clan_buildings`

| Колонка |
|---|
| `clan_id INTEGER PRIMARY KEY` |
| `building_type TEXT` |
| `target_type TEXT` |
| `status TEXT NOT NULL DEFAULT 'choosing'` |
| `required_json TEXT` |
| `price_nm INTEGER DEFAULT 0` |
| `chosen_at TIMESTAMP` |
| `started_at TIMESTAMP` |
| `completes_at TIMESTAMP` |
| `updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |
| `building_photo_file_id TEXT` |

**Статусы:** `choosing` (проект не выбран), `funding` (сбор на первый дом),
`building` (идёт стройка), `built` (готово), `upgrade_funding` (сбор на
улучшение), `upgrading` (идёт улучшение). При апгрейде `building_type` —
текущий уровень, `target_type` — цель.

## `clan_expansions`

Слоты расширений клан-холла (Фаза 3).

| Колонка |
|---|
| `clan_id INTEGER NOT NULL` |
| `slot_index INTEGER NOT NULL` |
| `expansion_type TEXT NOT NULL` |
| `expansion_level INTEGER DEFAULT 1` |
| `installed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Составной PRIMARY KEY:** (clan_id, slot_index)

**Индексы:**

- `idx_clan_expansion_type` — UNIQUE по (clan_id, expansion_type): один тип
  расширения не может стоять в клане дважды.

Лимит слотов и максимальный уровень берутся из `CLAN_BUILDING_TYPES`
(`slots`/`max_level`), причём 7-й слот резиденции — резерв и не устанавливается.

## `user_recipes`

| Колонка |
|---|
| `user_id INTEGER NOT NULL` |
| `recipe_id INTEGER NOT NULL` |
| `learned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Составной PRIMARY KEY:** (user_id, recipe_id)

---

## Таблицы, добавленные после первой версии схемы (v0.41–v0.48)

Раньше не были описаны в этом файле. Колонки — по `CREATE TABLE` в `database/db.py`.

## `sale_daily`

Суточный лимит выкупа казной по корзинам (v0.48). Один счётчик на `(пилот, корзина, игровые сутки МСК)`.
Корзины: `fish` (сырая и жареная рыба), `meat` (мясо), `mush` (грибы и ягоды), `sub` (субпродукты разделки/переработки), `dish` (готовые блюда). Лимиты: `config.FISH_TREASURY_DAILY_LIMIT` 500, `MEAT_…` 300, `SUBPRODUCT_…` 300, `DISH_…` 400; для `mush` — `forest_settings.sold_daily_limit` (по умолчанию `FOREST_SOLD_DAILY_LIMIT` 250, правится в админке). Функции: `sale_bucket`, `sale_limit`, `sale_amount`, `sale_left`, `add_sale_amount`.

| Колонка |
|---|
| `user_id INTEGER NOT NULL` |
| `bucket TEXT NOT NULL` |
| `day TEXT NOT NULL` |
| `amount INTEGER DEFAULT 0` |

**Составной PRIMARY KEY:** (user_id, bucket, day)

## `fish_kind_daily`

Сколько штук каждого вида рыбы пилот уже продал казне за сутки (правило «одна штука сверх лимита в сутки на вид»).

| Колонка |
|---|
| `user_id INTEGER NOT NULL` |
| `day TEXT NOT NULL` |
| `item_id INTEGER NOT NULL` |
| `qty INTEGER DEFAULT 0` |

**Составной PRIMARY KEY:** (user_id, day, item_id)

## `passports`

Паспорт пилота (`series`/`number` уникальны).

| Колонка |
|---|
| `user_id INTEGER PRIMARY KEY` |
| `series TEXT NOT NULL` |
| `number TEXT NOT NULL` |
| `full_name TEXT NOT NULL` |
| `position TEXT NOT NULL` |
| `rank TEXT NOT NULL` |
| `sex TEXT NOT NULL` |
| `marital_status TEXT NOT NULL` |
| `birth_date TEXT NOT NULL` |
| `issue_date TEXT NOT NULL` |
| `distinguishing_marks TEXT NOT NULL` |
| `photo_file_id TEXT` |
| `issued_by INTEGER` |
| `issued_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**UNIQUE:** (series, number)

## `passport_history`

Замененные паспорта.

| Колонка |
|---|
| `id INTEGER PRIMARY KEY AUTOINCREMENT` |
| `user_id INTEGER NOT NULL` |
| `series TEXT NOT NULL` |
| `number TEXT NOT NULL` |
| `issue_date TEXT NOT NULL` |
| `replaced_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |
| `replaced_by INTEGER` |

## `activity_xp_daily`

Дневной лимит опыта за активность (`FK user_id → users`).

| Колонка |
|---|
| `user_id INTEGER NOT NULL` |
| `day TEXT NOT NULL` |
| `amount INTEGER DEFAULT 0` |
| `limit_notified INTEGER DEFAULT 0` |

**Составной PRIMARY KEY:** (user_id, day)

## `city_storage_log`

Журнал поступлений на городской склад (`city_storage`): сколько, откуда.

| Колонка |
|---|
| `id INTEGER PRIMARY KEY AUTOINCREMENT` |
| `item_id INTEGER NOT NULL` |
| `qty INTEGER NOT NULL` |
| `source TEXT` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

## `market_contracts`

Контракты на закупку (заявки покупателя). Индекс `idx_market_contracts_status` по (status).

| Колонка |
|---|
| `id INTEGER PRIMARY KEY AUTOINCREMENT` |
| `buyer_id INTEGER NOT NULL` |
| `item_id INTEGER NOT NULL` |
| `qty INTEGER NOT NULL` |
| `unit_price INTEGER NOT NULL` |
| `total INTEGER NOT NULL` |
| `tax INTEGER NOT NULL` |
| `status TEXT NOT NULL DEFAULT 'open'` |
| `supplier_id INTEGER` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |
| `expires_at TIMESTAMP NOT NULL` |
| `closed_at TIMESTAMP` |

## `snowballs`, `snow_defense`, `snow_focus`

Зимняя снежковая активность (бой снежками).

- `snowballs`: `id` (AUTOINCREMENT), `user_id`, `power INTEGER DEFAULT 1`, `created_at`.
- `snow_defense`: `user_id` PRIMARY KEY, `snowmen`, `fort`, `fort_absorb` (INTEGER DEFAULT 0).
- `snow_focus`: `thrower_id` PRIMARY KEY, `target_id NOT NULL`, `fort_announced`, `pilot_announced` (текущая цель метателя и что уже объявлено в чат; сбрасывается при смене цели).

## `user_message_blocks`

Блокировка личных сообщений между пилотами.

| Колонка |
|---|
| `owner_id INTEGER NOT NULL` |
| `blocked_id INTEGER NOT NULL` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Составной PRIMARY KEY:** (owner_id, blocked_id)

## `rep_speeches`

Речи представителя (обращения к городу). Лимит — `REP_SPEECH_PER_DAY` в сутки по `created_day` (МСК).

| Колонка |
|---|
| `id INTEGER PRIMARY KEY AUTOINCREMENT` |
| `user_id INTEGER NOT NULL` |
| `text TEXT NOT NULL` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |
| `created_day TEXT NOT NULL DEFAULT ''` |
| `edited INTEGER DEFAULT 0` |

`FOREIGN KEY user_id → users(user_id)`.

## `forest_zones`, `forest_zone_pool`, `forest_settings`

Лес на окраине (админка леса).

- `forest_zones` — настройки зон: `key` PRIMARY KEY, `title`, `ap_cost INTEGER DEFAULT 4`, `allow_tourists`, `boar_enabled`, `boar_chance DEFAULT 8`, `boar_every DEFAULT 12`, `enabled DEFAULT 1`.
- `forest_zone_pool` — грибы по зонам и сезонам: `area DEFAULT 'clearing'`, `season DEFAULT 'all'`, `mushroom_id NOT NULL`, `chance DEFAULT 10`. **PRIMARY KEY:** (area, season, mushroom_id).
- `forest_settings` — общие настройки леса, key/value: `key` PRIMARY KEY, `value TEXT`. Ключ `sold_daily_limit` — лимит выкупа грибов и ягод казной (см. `sale_daily`).

## `forest_berry_zone` *(ленивая)*

Пул ягод по зонам (создаётся при первом вызове, в чистой схеме её нет).

| Колонка |
|---|
| `area TEXT NOT NULL` |
| `season TEXT NOT NULL DEFAULT 'all'` |
| `ref TEXT NOT NULL` |
| `item_id INTEGER` |
| `chance INTEGER NOT NULL DEFAULT 0` |
| `admin_tuned INTEGER NOT NULL DEFAULT 0` |

**PRIMARY KEY:** (area, season, ref)

## `firelab_enemies`

Враги Огненного Лабиринта (событие «Дни Пламенного Круговорота», `spot='firelab'`). Набор колонок — как у `logging_enemies` (см. выше), включая `on_hit_effects`.

## `fire_lab_sessions`, `fire_lab_entries`, `fire_lab_tier`

Огненный Лабиринт (событие).

- `fire_lab_sessions` — сессии: `id` (AUTOINCREMENT), `user_id`, `status DEFAULT 'active'` (`active`/`dead`/`left`/`finished`/`expired`/`event_closed`), `hp`, `hp_max`, `steps`, `path_history TEXT DEFAULT '[]'`, `blessing`, `well_visits`, `tree_visits`, `chest_visits`, `boss_defeated`, `entered_at`, `last_active_at`, `ended_at`. Индекс `idx_fire_lab_user` по (user_id, status).
- `fire_lab_entries` — дневной лимит входов: `user_id`, `day`, `qty DEFAULT 0`. **PRIMARY KEY:** (user_id, day).
- `fire_lab_tier` — тир сложности у пилота: `user_id` PRIMARY KEY, `tier DEFAULT 0`, `runs DEFAULT 0`, `updated_at`.

## `fire_tree_ledger`, `fire_tree_talisman`, `fire_cook_crafts`, `fire_souvenirs` *(ленивые)*

Создаются при первом вызове соответствующей функции (в чистой схеме их нет).

- `fire_tree_ledger` — учёт предметов Древа: `user_id`, `item_name`, `collected DEFAULT 0`, `donated DEFAULT 0`. **PRIMARY KEY:** (user_id, item_name).
- `fire_tree_talisman` — `user_id` PRIMARY KEY.
- `fire_cook_crafts` — рецепты «праздничной» готовки: `user_id`, `result`. **PRIMARY KEY:** (user_id, result).
- `fire_souvenirs` — выданные праздничные сувениры: `user_id` PRIMARY KEY, `granted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP`.

## `fines`  *(ленивая)*

Штрафы МВД (`_ensure_fines_table`). Суточное списание — 10% от исходной суммы, минимум 1.

| Колонка |
|---|
| `id INTEGER PRIMARY KEY AUTOINCREMENT` |
| `user_id INTEGER NOT NULL` |
| `amount_total INTEGER NOT NULL` |
| `amount_left INTEGER NOT NULL` |
| `reason TEXT NOT NULL` |
| `issued_by INTEGER` |
| `status TEXT NOT NULL DEFAULT 'active'` |
| `created_at TEXT DEFAULT (datetime('now'))` |
| `last_charge_day TEXT` |

## `gather_bags`

Мешок добычи: остаток карточек пилота по активности (рубка, руда). `comp_key` — состав, на котором собран мешок; при изменении шансов мешок пересобирается.

| Колонка |
|---|
| `user_id INTEGER NOT NULL` |
| `activity TEXT NOT NULL` |
| `cards TEXT NOT NULL` |
| `comp_key TEXT NOT NULL` |

**Составной PRIMARY KEY:** (user_id, activity)

## `inventory_moves`

Журнал движений инвентаря. Заполняется триггерами `trg_inventory_move_insert/update/delete` на `inventory`, поэтому ни один путь изменения количества не обходит журнал.

| Колонка |
|---|
| `id INTEGER PRIMARY KEY AUTOINCREMENT` |
| `user_id INTEGER NOT NULL` |
| `item_id INTEGER NOT NULL` |
| `delta INTEGER NOT NULL` |
| `qty_after INTEGER NOT NULL` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Индексы:** `idx_inventory_moves_user` по (user_id, created_at)

## `shop_buy_cooldown`

Кулдаун покупки одного товара в магазине.

| Колонка |
|---|
| `user_id INTEGER NOT NULL` |
| `item_id INTEGER NOT NULL` |
| `last_at REAL NOT NULL` |

**Составной PRIMARY KEY:** (user_id, item_id)

## `user_processing_skills`

Изученные рецепты разделки и переработки (ключи навыков: `fish_cut`, `meat_cut`, `mush_cut` и др.).

| Колонка |
|---|
| `user_id INTEGER NOT NULL` |
| `skill TEXT NOT NULL` |

**Составной PRIMARY KEY:** (user_id, skill)

## `user_bookshelf`

Книги, поставленные на полку в жилье.

| Колонка |
|---|
| `user_id INTEGER NOT NULL` |
| `book_item_id INTEGER NOT NULL` |
| `placed_at REAL NOT NULL` |

**Составной PRIMARY KEY:** (user_id, book_item_id)

## `user_fire_fish`

Отмеченные виды рыбы пилота для праздничной рыбалки (Колодец).

| Колонка |
|---|
| `user_id INTEGER NOT NULL` |
| `item_id INTEGER NOT NULL` |
| `marked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**UNIQUE:** (user_id, item_id)

## Клановые таблицы, добавленные в клан-холле (Фазы 5–7 и древо)

Описаны в [CLAN_HALL.md](CLAN_HALL.md) (раздел 3 и фазы).

## `clan_garden`

Общий сад клана: одна строка на занятую грядку (пустых строк нет).

| Колонка |
|---|
| `clan_id INTEGER NOT NULL` |
| `plot_index INTEGER NOT NULL` |
| `seed_name TEXT NOT NULL` |
| `plant_name TEXT` |
| `planted_by INTEGER` |
| `stage_started_at REAL` |
| `last_harvest_at REAL` |
| `planted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Составной PRIMARY KEY:** (clan_id, plot_index)

## `clan_recipes`

Библиотека рецептов клана (сданные рецепты, доступны всем членам).

| Колонка |
|---|
| `clan_id INTEGER NOT NULL` |
| `recipe_id INTEGER NOT NULL` |
| `donated_by INTEGER` |
| `created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP` |

**Составной PRIMARY KEY:** (clan_id, recipe_id). Индекс `idx_clan_recipes_clan` по (clan_id).

## `clan_library_books`

Книги клана (предмет-книга `book_item_id`), вложены в клановую библиотеку.

| Колонка |
|---|
| `clan_id INTEGER NOT NULL` |
| `book_item_id INTEGER NOT NULL` |
| `added_by INTEGER` |
| `added_at REAL NOT NULL` |

**Составной PRIMARY KEY:** (clan_id, book_item_id)

## `clan_shop_items`

Витрина клановой лавки.

| Колонка |
|---|
| `clan_id INTEGER NOT NULL` |
| `item_id INTEGER NOT NULL` |
| `price INTEGER NOT NULL` |
| `stock INTEGER DEFAULT -1` |
| `is_active INTEGER DEFAULT 1` |

**Составной PRIMARY KEY:** (clan_id, item_id). Индекс `idx_clan_shop_clan` по (clan_id).

## `clan_shop_purchases`

Счётчик покупок за сутки: лимит `CLAN_SHOP_DAILY_LIMIT` на пилота.

| Колонка |
|---|
| `clan_id INTEGER NOT NULL` |
| `user_id INTEGER NOT NULL` |
| `buy_day TEXT NOT NULL DEFAULT ''` |
| `qty INTEGER DEFAULT 0` |

**Составной PRIMARY KEY:** (clan_id, user_id, buy_day)

## `clan_tree_medit`

Медитация у Древа Пламенного Круговорота: один раз в сутки на члена клана (в дополнение к домашней Лампе).

| Колонка |
|---|
| `clan_id INTEGER NOT NULL` |
| `user_id INTEGER NOT NULL` |
| `medit_day TEXT NOT NULL DEFAULT ''` |

**Составной PRIMARY KEY:** (clan_id, user_id)
