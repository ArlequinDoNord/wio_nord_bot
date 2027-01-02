# Схема базы данных

> **Сгенерировано** `tools/export_db_schema.py`. Перегенерация:
> `.venv\Scripts\python.exe tools/export_db_schema.py`.
>
> Дата генерации: 2027-01-02.
> Источник: `init_db()` из `database/db.py` (CREATE TABLE IF NOT EXISTS и миграции
> `_ensure_column`) на временной пустой базе. Структура читается из `sqlite_master`
> и `PRAGMA table_info / index_list / index_info`. Данные не выгружаются.

Таблиц в схеме (после `init_db()`): **133**; уникальных `CREATE TABLE IF NOT EXISTS` в `database/db.py`: **140**; индексов (включая автоиндексы PK/UNIQUE): **90**.

Не входят в `init_db()` (7): создаются отдельными функциями `database/db.py` при старте, в схеме временной базы их нет: `cube_unique_drops`, `fines`, `fire_cook_crafts`, `fire_souvenirs`, `fire_tree_ledger`, `fire_tree_talisman`, `forest_berry_zone`.

## Таблицы

- [`activity_log`](#activity_log) — колонок: 5, индексов: 1
- [`activity_xp_daily`](#activity_xp_daily) — колонок: 4, индексов: 1
- [`admin_logs`](#admin_logs) — колонок: 6, индексов: 0
- [`ap_log`](#ap_log) — колонок: 7, индексов: 1
- [`award_monthly_paid`](#award_monthly_paid) — колонок: 4, индексов: 1
- [`awards`](#awards) — колонок: 20, индексов: 1
- [`booklet_claims`](#booklet_claims) — колонок: 2, индексов: 0
- [`booklet_visits`](#booklet_visits) — колонок: 3, индексов: 1
- [`buildings`](#buildings) — колонок: 12, индексов: 0
- [`city_storage`](#city_storage) — колонок: 3, индексов: 0
- [`city_storage_log`](#city_storage_log) — колонок: 6, индексов: 0
- [`clan_build_contrib`](#clan_build_contrib) — колонок: 6, индексов: 1
- [`clan_buildings`](#clan_buildings) — колонок: 17, индексов: 0
- [`clan_expansions`](#clan_expansions) — колонок: 5, индексов: 2
- [`clan_garden`](#clan_garden) — колонок: 8, индексов: 1
- [`clan_library_books`](#clan_library_books) — колонок: 4, индексов: 1
- [`clan_members`](#clan_members) — колонок: 4, индексов: 1
- [`clan_recipes`](#clan_recipes) — колонок: 4, индексов: 2
- [`clan_requests`](#clan_requests) — колонок: 3, индексов: 1
- [`clan_shop_items`](#clan_shop_items) — колонок: 5, индексов: 2
- [`clan_shop_purchases`](#clan_shop_purchases) — колонок: 4, индексов: 1
- [`clan_storage`](#clan_storage) — колонок: 4, индексов: 2
- [`clan_tree_medit`](#clan_tree_medit) — колонок: 3, индексов: 1
- [`clans`](#clans) — колонок: 9, индексов: 0
- [`combat_log`](#combat_log) — колонок: 18, индексов: 2
- [`craft_log`](#craft_log) — колонок: 9, индексов: 1
- [`cube_daily`](#cube_daily) — колонок: 4, индексов: 1
- [`cube_pool`](#cube_pool) — колонок: 2, индексов: 1
- [`cube_power`](#cube_power) — колонок: 2, индексов: 0
- [`cube_progress`](#cube_progress) — колонок: 4, индексов: 0
- [`cube_runs`](#cube_runs) — колонок: 31, индексов: 0
- [`cube_sharpen`](#cube_sharpen) — колонок: 4, индексов: 0
- [`daily_limits`](#daily_limits) — колонок: 3, индексов: 1
- [`duel_runs`](#duel_runs) — колонок: 17, индексов: 2
- [`dungeon_enemies`](#dungeon_enemies) — колонок: 27, индексов: 0
- [`dungeon_items`](#dungeon_items) — колонок: 5, индексов: 0
- [`dungeon_progress`](#dungeon_progress) — колонок: 5, индексов: 1
- [`dungeon_rewards`](#dungeon_rewards) — колонок: 5, индексов: 0
- [`dungeons`](#dungeons) — колонок: 14, индексов: 0
- [`economy_snapshot`](#economy_snapshot) — колонок: 5, индексов: 1
- [`encounters_log`](#encounters_log) — колонок: 6, индексов: 1
- [`fire_lab_entries`](#fire_lab_entries) — колонок: 3, индексов: 1
- [`fire_lab_sessions`](#fire_lab_sessions) — колонок: 21, индексов: 1
- [`fire_lab_tier`](#fire_lab_tier) — колонок: 4, индексов: 0
- [`firelab_enemies`](#firelab_enemies) — колонок: 22, индексов: 0
- [`fish_catches`](#fish_catches) — колонок: 8, индексов: 1
- [`fish_kind_daily`](#fish_kind_daily) — колонок: 4, индексов: 1
- [`fishing_enemies`](#fishing_enemies) — колонок: 22, индексов: 0
- [`forest_enemies`](#forest_enemies) — колонок: 26, индексов: 0
- [`forest_mushrooms`](#forest_mushrooms) — колонок: 8, индексов: 1
- [`forest_settings`](#forest_settings) — колонок: 2, индексов: 1
- [`forest_zone_pool`](#forest_zone_pool) — колонок: 4, индексов: 1
- [`forest_zones`](#forest_zones) — колонок: 8, индексов: 1
- [`gather_bags`](#gather_bags) — колонок: 4, индексов: 1
- [`housing_slots`](#housing_slots) — колонок: 7, индексов: 1
- [`interactions`](#interactions) — колонок: 6, индексов: 0
- [`inventory`](#inventory) — колонок: 7, индексов: 1
- [`inventory_moves`](#inventory_moves) — колонок: 6, индексов: 1
- [`item_transfers`](#item_transfers) — колонок: 9, индексов: 2
- [`items`](#items) — колонок: 45, индексов: 1
- [`library_books`](#library_books) — колонок: 11, индексов: 0
- [`library_cards`](#library_cards) — колонок: 3, индексов: 1
- [`location_visits`](#location_visits) — колонок: 4, индексов: 2
- [`locations`](#locations) — колонок: 26, индексов: 1
- [`logging_enemies`](#logging_enemies) — колонок: 26, индексов: 0
- [`lottery_tickets`](#lottery_tickets) — колонок: 3, индексов: 0
- [`lottery_winners`](#lottery_winners) — колонок: 4, индексов: 0
- [`market_contracts`](#market_contracts) — колонок: 12, индексов: 1
- [`market_fish`](#market_fish) — колонок: 8, индексов: 1
- [`market_items`](#market_items) — колонок: 7, индексов: 1
- [`mine_enemies`](#mine_enemies) — колонок: 26, индексов: 0
- [`news_pub_paid`](#news_pub_paid) — колонок: 3, индексов: 1
- [`news_releases`](#news_releases) — колонок: 8, индексов: 0
- [`newyear_enemies`](#newyear_enemies) — колонок: 22, индексов: 0
- [`newyear_forge_access`](#newyear_forge_access) — колонок: 2, индексов: 0
- [`newyear_forge_deposits`](#newyear_forge_deposits) — колонок: 3, индексов: 1
- [`newyear_forge_paper`](#newyear_forge_paper) — колонок: 2, индексов: 0
- [`newyear_gifts`](#newyear_gifts) — колонок: 2, индексов: 0
- [`nii_reports`](#nii_reports) — колонок: 7, индексов: 2
- [`park_statues`](#park_statues) — колонок: 11, индексов: 0
- [`passport_history`](#passport_history) — колонок: 7, индексов: 0
- [`passports`](#passports) — колонок: 14, индексов: 1
- [`player_dungeon_inventory`](#player_dungeon_inventory) — колонок: 4, индексов: 1
- [`player_dungeon_run`](#player_dungeon_run) — колонок: 10, индексов: 1
- [`player_housing`](#player_housing) — колонок: 8, индексов: 0
- [`player_kvp`](#player_kvp) — колонок: 4, индексов: 0
- [`poll_votes`](#poll_votes) — колонок: 5, индексов: 1
- [`polls`](#polls) — колонок: 11, индексов: 0
- [`production_queue`](#production_queue) — колонок: 9, индексов: 0
- [`recipe_book_items`](#recipe_book_items) — колонок: 2, индексов: 1
- [`recipes`](#recipes) — колонок: 13, индексов: 0
- [`region_stats`](#region_stats) — колонок: 4, индексов: 1
- [`rep_speeches`](#rep_speeches) — колонок: 6, индексов: 0
- [`report_notify_tiers`](#report_notify_tiers) — колонок: 4, индексов: 1
- [`reports`](#reports) — колонок: 14, индексов: 1
- [`reputation`](#reputation) — колонок: 3, индексов: 1
- [`resource_sources`](#resource_sources) — колонок: 6, индексов: 0
- [`role_dismissal_paid`](#role_dismissal_paid) — колонок: 5, индексов: 1
- [`role_salaries`](#role_salaries) — колонок: 2, индексов: 1
- [`role_salary_paid`](#role_salary_paid) — колонок: 4, индексов: 1
- [`sale_daily`](#sale_daily) — колонок: 4, индексов: 1
- [`sale_log`](#sale_log) — колонок: 10, индексов: 1
- [`settings`](#settings) — колонок: 2, индексов: 1
- [`shop_buy_cooldown`](#shop_buy_cooldown) — колонок: 3, индексов: 1
- [`snow_defense`](#snow_defense) — колонок: 5, индексов: 0
- [`snow_focus`](#snow_focus) — колонок: 4, индексов: 0
- [`snow_rating`](#snow_rating) — колонок: 3, индексов: 0
- [`snowballs`](#snowballs) — колонок: 4, индексов: 0
- [`state_log`](#state_log) — колонок: 7, индексов: 0
- [`statuses`](#statuses) — колонок: 7, индексов: 1
- [`trades`](#trades) — колонок: 11, индексов: 0
- [`transactions`](#transactions) — колонок: 7, индексов: 0
- [`treasury`](#treasury) — колонок: 2, индексов: 0
- [`user_achievements`](#user_achievements) — колонок: 5, индексов: 1
- [`user_awards`](#user_awards) — колонок: 6, индексов: 0
- [`user_bookshelf`](#user_bookshelf) — колонок: 3, индексов: 1
- [`user_buildings`](#user_buildings) — колонок: 5, индексов: 1
- [`user_fire_fish`](#user_fire_fish) — колонок: 3, индексов: 1
- [`user_message_blocks`](#user_message_blocks) — колонок: 3, индексов: 1
- [`user_processing_skills`](#user_processing_skills) — колонок: 2, индексов: 1
- [`user_recipes`](#user_recipes) — колонок: 3, индексов: 1
- [`user_roles`](#user_roles) — колонок: 5, индексов: 1
- [`user_statuses`](#user_statuses) — колонок: 6, индексов: 1
- [`users`](#users) — колонок: 73, индексов: 0
- [`wall_archive_posts`](#wall_archive_posts) — колонок: 9, индексов: 0
- [`wall_archives`](#wall_archives) — колонок: 6, индексов: 0
- [`wall_posts`](#wall_posts) — колонок: 7, индексов: 0
- [`water_fish`](#water_fish) — колонок: 10, индексов: 1
- [`water_junk`](#water_junk) — колонок: 6, индексов: 1
- [`weapon_poison`](#weapon_poison) — колонок: 5, индексов: 1
- [`wing_commanders`](#wing_commanders) — колонок: 3, индексов: 1
- [`wing_deputies`](#wing_deputies) — колонок: 3, индексов: 1
- [`wings`](#wings) — колонок: 7, индексов: 1

## activity_log

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `action` | TEXT | да | — |  |
| `details` | TEXT |  | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `idx_activity_user` (origin: c): `user_id`, `id`

## activity_xp_daily

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER | да | — | 1 |
| `day` | TEXT | да | — | 2 |
| `amount` | INTEGER |  | 0 |  |
| `limit_notified` | INTEGER |  | 0 |  |

Индексы:

- `sqlite_autoindex_activity_xp_daily_1` (UNIQUE, origin: pk): `user_id`, `day`

## admin_logs

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `admin_id` | INTEGER | да | — |  |
| `action` | TEXT | да | — |  |
| `target_id` | INTEGER |  | — |  |
| `details` | TEXT |  | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексов нет.

## ap_log

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `delta` | INTEGER | да | — |  |
| `ap_before` | INTEGER | да | — |  |
| `ap_after` | INTEGER | да | — |  |
| `reason` | TEXT |  | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `idx_ap_user` (origin: c): `user_id`, `id`

## award_monthly_paid

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER | да | — | 1 |
| `award_id` | INTEGER | да | — | 2 |
| `month` | TEXT | да | — | 3 |
| `paid_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `sqlite_autoindex_award_monthly_paid_1` (UNIQUE, origin: pk): `user_id`, `award_id`, `month`

## awards

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `name` | TEXT | да | — |  |
| `description` | TEXT |  | — |  |
| `emoji` | TEXT |  | '🏅' |  |
| `created_by` | INTEGER |  | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |
| `image` | TEXT |  | — |  |
| `bonus_attack` | INTEGER |  | 0 |  |
| `bonus_defense` | INTEGER |  | 0 |  |
| `bonus_dodge` | INTEGER |  | 0 |  |
| `bonus_fishing` | INTEGER |  | 0 |  |
| `bonus_hp` | INTEGER |  | 0 |  |
| `bonus_crit` | INTEGER |  | 0 |  |
| `bonus_shop_discount` | INTEGER |  | 0 |  |
| `bonus_report_tax` | INTEGER |  | 0 |  |
| `reward_nm` | INTEGER |  | 0 |  |
| `monthly_nm` | INTEGER |  | 0 |  |
| `achievement_key` | TEXT |  | NULL |  |
| `achievement_level` | INTEGER |  | 0 |  |
| `bonus_json` | TEXT |  | '{}' |  |

Индексы:

- `sqlite_autoindex_awards_1` (UNIQUE, origin: u): `name`

## booklet_claims

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER |  | — | 1 |
| `claimed_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексов нет.

## booklet_visits

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER | да | — | 1 |
| `location_key` | TEXT | да | — | 2 |
| `visited_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `sqlite_autoindex_booklet_visits_1` (UNIQUE, origin: pk): `user_id`, `location_key`

## buildings

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `name` | TEXT | да | — |  |
| `description` | TEXT |  | — |  |
| `photo_file_id` | TEXT |  | — |  |
| `price` | INTEGER | да | — |  |
| `category` | TEXT |  | 'production' |  |
| `production_type` | TEXT |  | — |  |
| `production_item_id` | INTEGER |  | — |  |
| `production_time_hours` | INTEGER |  | 24 |  |
| `requires_resources` | INTEGER |  | 0 |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |
| `required_status` | TEXT |  | — |  |

Индексов нет.

## city_storage

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `item_id` | INTEGER |  | — | 1 |
| `qty` | INTEGER | да | 0 |  |
| `updated_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексов нет.

## city_storage_log

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `item_id` | INTEGER | да | — |  |
| `qty` | INTEGER | да | — |  |
| `source` | TEXT |  | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |
| `item_name` | TEXT |  | NULL |  |

Индексов нет.

## clan_build_contrib

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `clan_id` | INTEGER | да | — |  |
| `user_id` | INTEGER | да | — |  |
| `item_id` | INTEGER | да | — |  |
| `qty` | INTEGER | да | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `idx_clan_contrib_clan` (origin: c): `clan_id`

## clan_buildings

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `clan_id` | INTEGER |  | — | 1 |
| `building_type` | TEXT |  | — |  |
| `target_type` | TEXT |  | — |  |
| `status` | TEXT | да | 'choosing' |  |
| `required_json` | TEXT |  | — |  |
| `price_nm` | INTEGER |  | 0 |  |
| `chosen_at` | TIMESTAMP |  | — |  |
| `started_at` | TIMESTAMP |  | — |  |
| `completes_at` | TIMESTAMP |  | — |  |
| `updated_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |
| `building_photo_file_id` | TEXT |  | — |  |
| `photo_dawn` | TEXT |  | — |  |
| `photo_day` | TEXT |  | — |  |
| `photo_sunset` | TEXT |  | — |  |
| `photo_night` | TEXT |  | — |  |
| `land_tax_last_check` | TEXT |  | NULL |  |
| `land_tax_unpaid` | INTEGER |  | 0 |  |

Индексов нет.

## clan_expansions

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `clan_id` | INTEGER | да | — | 1 |
| `slot_index` | INTEGER | да | — | 2 |
| `expansion_type` | TEXT | да | — |  |
| `expansion_level` | INTEGER |  | 1 |  |
| `installed_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `idx_clan_expansion_type` (UNIQUE, origin: c): `clan_id`, `expansion_type`
- `sqlite_autoindex_clan_expansions_1` (UNIQUE, origin: pk): `clan_id`, `slot_index`

## clan_garden

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `clan_id` | INTEGER | да | — | 1 |
| `plot_index` | INTEGER | да | — | 2 |
| `seed_name` | TEXT | да | — |  |
| `plant_name` | TEXT |  | — |  |
| `planted_by` | INTEGER |  | — |  |
| `stage_started_at` | REAL |  | — |  |
| `last_harvest_at` | REAL |  | — |  |
| `planted_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `sqlite_autoindex_clan_garden_1` (UNIQUE, origin: pk): `clan_id`, `plot_index`

## clan_library_books

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `clan_id` | INTEGER | да | — | 1 |
| `book_item_id` | INTEGER | да | — | 2 |
| `added_by` | INTEGER |  | — |  |
| `added_at` | REAL | да | — |  |

Индексы:

- `sqlite_autoindex_clan_library_books_1` (UNIQUE, origin: pk): `clan_id`, `book_item_id`

## clan_members

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `clan_id` | INTEGER | да | — | 1 |
| `user_id` | INTEGER | да | — | 2 |
| `role` | TEXT | да | 'member' |  |
| `joined_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `sqlite_autoindex_clan_members_1` (UNIQUE, origin: pk): `clan_id`, `user_id`

## clan_recipes

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `clan_id` | INTEGER | да | — | 1 |
| `recipe_id` | INTEGER | да | — | 2 |
| `donated_by` | INTEGER |  | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `idx_clan_recipes_clan` (origin: c): `clan_id`
- `sqlite_autoindex_clan_recipes_1` (UNIQUE, origin: pk): `clan_id`, `recipe_id`

## clan_requests

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `clan_id` | INTEGER | да | — | 1 |
| `user_id` | INTEGER | да | — | 2 |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `sqlite_autoindex_clan_requests_1` (UNIQUE, origin: pk): `clan_id`, `user_id`

## clan_shop_items

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `clan_id` | INTEGER | да | — | 1 |
| `item_id` | INTEGER | да | — | 2 |
| `price` | INTEGER | да | — |  |
| `stock` | INTEGER |  | -1 |  |
| `is_active` | INTEGER |  | 1 |  |

Индексы:

- `idx_clan_shop_clan` (origin: c): `clan_id`
- `sqlite_autoindex_clan_shop_items_1` (UNIQUE, origin: pk): `clan_id`, `item_id`

## clan_shop_purchases

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `clan_id` | INTEGER | да | — | 1 |
| `user_id` | INTEGER | да | — | 2 |
| `buy_day` | TEXT | да | '' | 3 |
| `qty` | INTEGER |  | 0 |  |

Индексы:

- `sqlite_autoindex_clan_shop_purchases_1` (UNIQUE, origin: pk): `clan_id`, `user_id`, `buy_day`

## clan_storage

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `clan_id` | INTEGER | да | — | 1 |
| `item_id` | INTEGER | да | — | 2 |
| `qty` | INTEGER | да | 0 |  |
| `updated_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `idx_clan_storage_clan` (origin: c): `clan_id`
- `sqlite_autoindex_clan_storage_1` (UNIQUE, origin: pk): `clan_id`, `item_id`

## clan_tree_medit

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `clan_id` | INTEGER | да | — | 1 |
| `user_id` | INTEGER | да | — | 2 |
| `medit_day` | TEXT | да | '' |  |

Индексы:

- `sqlite_autoindex_clan_tree_medit_1` (UNIQUE, origin: pk): `clan_id`, `user_id`

## clans

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `kind` | TEXT | да | 'clan' |  |
| `name` | TEXT | да | — |  |
| `description` | TEXT |  | '' |  |
| `photo_file_id` | TEXT |  | — |  |
| `leader_id` | INTEGER |  | — |  |
| `created_by` | INTEGER |  | — |  |
| `tree_amber_at` | TEXT |  | NULL |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексов нет.

## combat_log

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `source` | TEXT | да | — |  |
| `enemy_key` | TEXT |  | — |  |
| `enemy_name` | TEXT |  | — |  |
| `outcome` | TEXT | да | — |  |
| `rounds` | INTEGER |  | 0 |  |
| `pilot_hp_start` | INTEGER |  | — |  |
| `pilot_hp_end` | INTEGER |  | — |  |
| `enemy_hp_start` | INTEGER |  | — |  |
| `enemy_hp_end` | INTEGER |  | — |  |
| `dmg_dealt` | INTEGER |  | 0 |  |
| `dmg_taken` | INTEGER |  | 0 |  |
| `ap_spent` | INTEGER |  | 0 |  |
| `nm_delta` | INTEGER |  | 0 |  |
| `loot` | TEXT |  | — |  |
| `onhit_json` | TEXT |  | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `idx_combat_log_enemy` (origin: c): `enemy_key`, `created_at`
- `idx_combat_log_user` (origin: c): `user_id`, `id`

## craft_log

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `recipe_id` | INTEGER |  | — |  |
| `recipe_name` | TEXT |  | — |  |
| `result_item_name` | TEXT |  | — |  |
| `result_qty` | INTEGER |  | — |  |
| `ap_cost` | INTEGER |  | — |  |
| `station` | TEXT |  | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `idx_craft_log_user` (origin: c): `user_id`, `created_at`

## cube_daily

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER | да | — | 1 |
| `day` | TEXT | да | — | 2 |
| `attempts` | INTEGER | да | 0 |  |
| `free_used` | INTEGER | да | 0 |  |

Индексы:

- `sqlite_autoindex_cube_daily_1` (UNIQUE, origin: pk): `user_id`, `day`

## cube_pool

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `code` | TEXT |  | — | 1 |
| `room_type` | TEXT | да | — |  |

Индексы:

- `sqlite_autoindex_cube_pool_1` (UNIQUE, origin: pk): `code`

## cube_power

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER |  | — | 1 |
| `power` | INTEGER | да | 0 |  |

Индексов нет.

## cube_progress

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER |  | — | 1 |
| `deaths` | INTEGER | да | 0 |  |
| `intro_seen` | INTEGER | да | 0 |  |
| `entry_intro_shown` | INTEGER | да | 0 |  |

Индексов нет.

## cube_runs

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER |  | — | 1 |
| `codes` | TEXT | да | — |  |
| `types` | TEXT | да | — |  |
| `pos` | INTEGER | да | 0 |  |
| `hp` | INTEGER | да | — |  |
| `hp_max_delta` | INTEGER | да | 0 |  |
| `armor_bonus` | INTEGER | да | 0 |  |
| `sub_boss_defeated` | INTEGER | да | 0 |  |
| `normal_since_charge` | INTEGER | да | 0 |  |
| `enemy_key` | TEXT |  | — |  |
| `enemy_hp` | INTEGER | да | 0 |  |
| `glade_used` | INTEGER | да | 0 |  |
| `forge_left` | INTEGER | да | 0 |  |
| `tree_left` | INTEGER | да | 0 |  |
| `cave_left` | INTEGER | да | 0 |  |
| `forge_dmg` | INTEGER | да | 0 |  |
| `tree_regen` | INTEGER | да | 0 |  |
| `cave_dodge` | INTEGER | да | 0 |  |
| `bars_left` | INTEGER | да | 0 |  |
| `bars_cd` | INTEGER | да | 0 |  |
| `loadout` | TEXT | да | '[]' |  |
| `mine_left` | INTEGER | да | 0 |  |
| `choices` | TEXT | да | '[]' |  |
| `water_used` | INTEGER | да | 0 |  |
| `flask_filled` | INTEGER | да | 0 |  |
| `bars_atk` | INTEGER | да | 0 |  |
| `bars_next` | INTEGER | да | 0 |  |
| `enemy_bleed` | INTEGER | да | 0 |  |
| `frost_left` | INTEGER | да | 0 |  |
| `enemy_round` | INTEGER | да | 0 |  |
| `shock_left` | INTEGER | да | 0 |  |

Индексов нет.

## cube_sharpen

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER |  | — | 1 |
| `battles_left` | INTEGER | да | 0 |  |
| `power` | INTEGER | да | 0 |  |
| `free_used` | INTEGER | да | 0 |  |

Индексов нет.

## daily_limits

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `admin_id` | INTEGER | да | — | 1 |
| `date` | TEXT | да | — | 2 |
| `spent` | INTEGER |  | 0 |  |

Индексы:

- `sqlite_autoindex_daily_limits_1` (UNIQUE, origin: pk): `admin_id`, `date`

## duel_runs

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `challenger_id` | INTEGER | да | — |  |
| `opponent_id` | INTEGER | да | — |  |
| `status` | TEXT | да | 'invited' |  |
| `challenger_hp` | INTEGER | да | 0 |  |
| `opponent_hp` | INTEGER | да | 0 |  |
| `challenger_hp_max` | INTEGER | да | 0 |  |
| `opponent_hp_max` | INTEGER | да | 0 |  |
| `turn` | INTEGER | да | 1 |  |
| `challenger_atk` | TEXT |  | — |  |
| `challenger_def` | TEXT |  | — |  |
| `opponent_atk` | TEXT |  | — |  |
| `opponent_def` | TEXT |  | — |  |
| `winner_id` | INTEGER |  | — |  |
| `rating_delta` | INTEGER |  | 0 |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |
| `updated_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `idx_duel_runs_opponent` (origin: c): `opponent_id`, `status`
- `idx_duel_runs_challenger` (origin: c): `challenger_id`, `status`

## dungeon_enemies

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `dungeon_id` | INTEGER | да | — |  |
| `floor` | INTEGER | да | — |  |
| `name` | TEXT | да | — |  |
| `hp` | INTEGER | да | — |  |
| `attack` | INTEGER | да | — |  |
| `reward_nm` | INTEGER |  | 5 |  |
| `is_boss` | INTEGER |  | 0 |  |
| `drops` | TEXT |  | '[]' |  |
| `dodge` | INTEGER |  | 0 |  |
| `image` | TEXT |  | — |  |
| `poison_chance` | INTEGER |  | 0 |  |
| `poison_dmg` | INTEGER |  | 0 |  |
| `description` | TEXT |  | — |  |
| `damage_min` | INTEGER |  | 0 |  |
| `damage_max` | INTEGER |  | 0 |  |
| `armor` | INTEGER |  | 0 |  |
| `dodge_chance` | INTEGER |  | 0 |  |
| `crit_chance` | INTEGER |  | 0 |  |
| `crit_mult` | REAL |  | 1.5 |  |
| `abilities` | TEXT |  | '[]' |  |
| `on_hit_effects` | TEXT |  | NULL |  |
| `effect_resist` | TEXT |  | NULL |  |
| `admin_tuned` | INTEGER |  | 0 |  |
| `bleed_chance` | INTEGER |  | 0 |  |
| `bleed_dmg` | INTEGER |  | 0 |  |
| `frostbite_chance` | INTEGER |  | 0 |  |

Индексов нет.

## dungeon_items

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `dungeon_id` | INTEGER | да | — |  |
| `floor` | INTEGER | да | — |  |
| `item_id` | INTEGER | да | — |  |
| `drop_chance` | REAL |  | 0.1 |  |

Индексов нет.

## dungeon_progress

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `floor` | INTEGER |  | 1 |  |
| `enemies_defeated` | INTEGER |  | 0 |  |
| `items_found` | TEXT |  | '[]' |  |

Индексы:

- `sqlite_autoindex_dungeon_progress_1` (UNIQUE, origin: u): `user_id`

## dungeon_rewards

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `item_id` | INTEGER | да | — |  |
| `floor` | INTEGER | да | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексов нет.

## dungeons

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `name` | TEXT | да | — |  |
| `description` | TEXT |  | — |  |
| `floors_count` | INTEGER |  | 1 |  |
| `rooms_per_floor` | INTEGER |  | 10 |  |
| `is_active` | INTEGER |  | 1 |  |
| `photo_dawn` | TEXT |  | — |  |
| `photo_day` | TEXT |  | — |  |
| `photo_sunset` | TEXT |  | — |  |
| `photo_night` | TEXT |  | — |  |
| `photo_water` | TEXT |  | — |  |
| `photo_rope` | TEXT |  | — |  |
| `is_training` | INTEGER |  | 0 |  |
| `rooms_map` | TEXT |  | — |  |

Индексов нет.

## economy_snapshot

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `day` | TEXT |  | — | 1 |
| `treasury_balance` | INTEGER |  | — |  |
| `players_nm` | INTEGER |  | — |  |
| `players` | INTEGER |  | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `sqlite_autoindex_economy_snapshot_1` (UNIQUE, origin: pk): `day`

## encounters_log

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `location_key` | TEXT |  | — |  |
| `encounter_key` | TEXT |  | — |  |
| `outcome` | TEXT |  | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `idx_enc_user` (origin: c): `user_id`, `created_at`

## fire_lab_entries

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER | да | — | 1 |
| `day` | TEXT | да | '' | 2 |
| `qty` | INTEGER |  | 0 |  |

Индексы:

- `sqlite_autoindex_fire_lab_entries_1` (UNIQUE, origin: pk): `user_id`, `day`

## fire_lab_sessions

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `status` | TEXT | да | 'active' |  |
| `hp` | INTEGER | да | 0 |  |
| `hp_max` | INTEGER | да | 0 |  |
| `steps` | INTEGER | да | 0 |  |
| `path_history` | TEXT | да | '[]' |  |
| `blessing` | INTEGER | да | 0 |  |
| `well_visits` | INTEGER | да | 0 |  |
| `tree_visits` | INTEGER | да | 0 |  |
| `chest_visits` | INTEGER | да | 0 |  |
| `boss_defeated` | INTEGER | да | 0 |  |
| `entered_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |
| `last_active_at` | TIMESTAMP |  | — |  |
| `ended_at` | TIMESTAMP |  | — |  |
| `enemy_json` | TEXT |  | NULL |  |
| `effects_json` | TEXT |  | NULL |  |
| `boss_encounters` | INTEGER |  | 0 |  |
| `fish_used` | INTEGER |  | 0 |  |
| `well_open` | INTEGER |  | 0 |  |
| `tree_open` | INTEGER |  | 0 |  |

Индексы:

- `idx_fire_lab_user` (origin: c): `user_id`, `status`

## fire_lab_tier

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER |  | — | 1 |
| `tier` | INTEGER | да | 0 |  |
| `runs` | INTEGER | да | 0 |  |
| `updated_at` | TIMESTAMP |  | — |  |

Индексов нет.

## firelab_enemies

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `key` | TEXT |  | — |  |
| `spot` | TEXT |  | 'firelab' |  |
| `name` | TEXT | да | — |  |
| `hp` | INTEGER |  | 30 |  |
| `dmg_min` | INTEGER |  | 5 |  |
| `dmg_max` | INTEGER |  | 9 |  |
| `armor` | INTEGER |  | 0 |  |
| `dodge` | INTEGER |  | 0 |  |
| `loss_ap` | INTEGER |  | 0 |  |
| `bleed_chance` | INTEGER |  | 0 |  |
| `bleed_dmg` | INTEGER |  | 0 |  |
| `chance` | REAL |  | 0 |  |
| `pity_target` | INTEGER |  | 0 |  |
| `reward_nm` | INTEGER |  | 0 |  |
| `drops` | TEXT |  | '[]' |  |
| `description` | TEXT |  | — |  |
| `image` | TEXT |  | — |  |
| `photo_key` | TEXT |  | — |  |
| `enabled` | INTEGER |  | 1 |  |
| `admin_tuned` | INTEGER |  | 0 |  |
| `on_hit_effects` | TEXT |  | NULL |  |

Индексов нет.

## fish_catches

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `item_id` | INTEGER | да | — |  |
| `weight` | INTEGER | да | 1 |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |
| `sold_at` | TIMESTAMP |  | — |  |
| `expires_at` | TIMESTAMP |  | — |  |
| `kind` | TEXT |  | 'fish' |  |

Индексы:

- `idx_fish_catches_user` (origin: c): `user_id`, `sold_at`

## fish_kind_daily

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER | да | — | 1 |
| `day` | TEXT | да | — | 2 |
| `item_id` | INTEGER | да | — | 3 |
| `qty` | INTEGER |  | 0 |  |

Индексы:

- `sqlite_autoindex_fish_kind_daily_1` (UNIQUE, origin: pk): `user_id`, `day`, `item_id`

## fishing_enemies

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `key` | TEXT |  | — |  |
| `spot` | TEXT |  | 'reservoir' |  |
| `name` | TEXT | да | — |  |
| `hp` | INTEGER |  | 30 |  |
| `dmg_min` | INTEGER |  | 5 |  |
| `dmg_max` | INTEGER |  | 9 |  |
| `dodge` | INTEGER |  | 0 |  |
| `loss_ap` | INTEGER |  | 0 |  |
| `bleed_chance` | INTEGER |  | 0 |  |
| `bleed_dmg` | INTEGER |  | 0 |  |
| `chance` | REAL |  | 0 |  |
| `pity_target` | INTEGER |  | 0 |  |
| `reward_nm` | INTEGER |  | 0 |  |
| `drops` | TEXT |  | '[]' |  |
| `description` | TEXT |  | — |  |
| `image` | TEXT |  | — |  |
| `photo_key` | TEXT |  | — |  |
| `enabled` | INTEGER |  | 1 |  |
| `admin_tuned` | INTEGER |  | 0 |  |
| `armor` | INTEGER |  | 0 |  |
| `on_hit_effects` | TEXT |  | NULL |  |

Индексов нет.

## forest_enemies

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `key` | TEXT |  | — |  |
| `spot` | TEXT |  | 'forest' |  |
| `name` | TEXT | да | — |  |
| `hp` | INTEGER |  | 30 |  |
| `dmg_min` | INTEGER |  | 5 |  |
| `dmg_max` | INTEGER |  | 9 |  |
| `dodge` | INTEGER |  | 0 |  |
| `loss_ap` | INTEGER |  | 0 |  |
| `bleed_chance` | INTEGER |  | 0 |  |
| `bleed_dmg` | INTEGER |  | 0 |  |
| `chance` | REAL |  | 0 |  |
| `pity_target` | INTEGER |  | 0 |  |
| `reward_nm` | INTEGER |  | 0 |  |
| `drops` | TEXT |  | '[]' |  |
| `description` | TEXT |  | — |  |
| `image` | TEXT |  | — |  |
| `photo_key` | TEXT |  | — |  |
| `enabled` | INTEGER |  | 1 |  |
| `admin_tuned` | INTEGER |  | 0 |  |
| `armor` | INTEGER |  | 0 |  |
| `dodge_chance` | INTEGER |  | 0 |  |
| `crit_chance` | INTEGER |  | 0 |  |
| `crit_mult` | REAL |  | 1.5 |  |
| `abilities` | TEXT |  | '[]' |  |
| `on_hit_effects` | TEXT |  | NULL |  |

Индексов нет.

## forest_mushrooms

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `item_id` | INTEGER | да | — |  |
| `chance` | INTEGER |  | 10 |  |
| `kind` | TEXT |  | 'edible' |  |
| `photo_file_id` | TEXT |  | — |  |
| `admin_tuned` | INTEGER |  | 0 |  |
| `excluded` | INTEGER |  | 0 |  |
| `zone` | TEXT |  | 'clearing' |  |

Индексы:

- `sqlite_autoindex_forest_mushrooms_1` (UNIQUE, origin: u): `item_id`

## forest_settings

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `key` | TEXT |  | — | 1 |
| `value` | TEXT |  | — |  |

Индексы:

- `sqlite_autoindex_forest_settings_1` (UNIQUE, origin: pk): `key`

## forest_zone_pool

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `area` | TEXT | да | 'clearing' | 1 |
| `season` | TEXT | да | 'all' | 2 |
| `mushroom_id` | INTEGER | да | — | 3 |
| `chance` | INTEGER |  | 10 |  |

Индексы:

- `sqlite_autoindex_forest_zone_pool_1` (UNIQUE, origin: pk): `area`, `season`, `mushroom_id`

## forest_zones

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `key` | TEXT |  | — | 1 |
| `title` | TEXT |  | — |  |
| `ap_cost` | INTEGER |  | 4 |  |
| `allow_tourists` | INTEGER |  | 0 |  |
| `boar_enabled` | INTEGER |  | 0 |  |
| `boar_chance` | INTEGER |  | 8 |  |
| `boar_every` | INTEGER |  | 12 |  |
| `enabled` | INTEGER |  | 1 |  |

Индексы:

- `sqlite_autoindex_forest_zones_1` (UNIQUE, origin: pk): `key`

## gather_bags

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER | да | — | 1 |
| `activity` | TEXT | да | — | 2 |
| `cards` | TEXT | да | — |  |
| `comp_key` | TEXT | да | — |  |

Индексы:

- `sqlite_autoindex_gather_bags_1` (UNIQUE, origin: pk): `user_id`, `activity`

## housing_slots

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `slot_index` | INTEGER | да | — |  |
| `expansion_type` | TEXT |  | — |  |
| `expansion_level` | INTEGER |  | 1 |  |
| `plant_data` | TEXT |  | '{}' |  |
| `embedded` | INTEGER |  | 0 |  |

Индексы:

- `sqlite_autoindex_housing_slots_1` (UNIQUE, origin: u): `user_id`, `slot_index`

## interactions

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `from_user` | INTEGER | да | — |  |
| `to_user` | INTEGER | да | — |  |
| `interaction_type` | TEXT | да | — |  |
| `state_change` | TEXT |  | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексов нет.

## inventory

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `item_id` | INTEGER | да | — |  |
| `quantity` | INTEGER |  | 1 |  |
| `expires_at` | TIMESTAMP |  | — |  |
| `plant_data` | TEXT |  | — |  |
| `shop_qty` | INTEGER |  | 0 |  |

Индексы:

- `sqlite_autoindex_inventory_1` (UNIQUE, origin: u): `user_id`, `item_id`

## inventory_moves

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `item_id` | INTEGER | да | — |  |
| `delta` | INTEGER | да | — |  |
| `qty_after` | INTEGER | да | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `idx_inventory_moves_user` (origin: c): `user_id`, `created_at`

## item_transfers

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `from_user` | INTEGER | да | — |  |
| `to_user` | INTEGER | да | — |  |
| `item_id` | INTEGER | да | — |  |
| `qty` | INTEGER | да | — |  |
| `shop_units` | INTEGER | да | 0 |  |
| `source` | TEXT | да | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |
| `item_name` | TEXT |  | NULL |  |

Индексы:

- `idx_item_transfers_to` (origin: c): `to_user`, `id`
- `idx_item_transfers_from` (origin: c): `from_user`, `id`

## items

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `name` | TEXT | да | — |  |
| `description` | TEXT |  | — |  |
| `photo_file_id` | TEXT |  | — |  |
| `price` | INTEGER | да | — |  |
| `sell_price` | INTEGER | да | — |  |
| `rarity` | INTEGER |  | 1 |  |
| `category` | TEXT |  | 'special' |  |
| `is_available` | INTEGER |  | 1 |  |
| `stock` | INTEGER |  | -1 |  |
| `added_by` | INTEGER |  | — |  |
| `produced_by` | INTEGER |  | — |  |
| `production_time_hours` | INTEGER |  | 0 |  |
| `ap_cost` | INTEGER |  | 0 |  |
| `heal` | INTEGER |  | 0 |  |
| `armor` | INTEGER |  | 0 |  |
| `drink_effect` | TEXT |  | NULL |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |
| `required_status` | TEXT |  | — |  |
| `crit_chance` | INTEGER |  | 0 |  |
| `crit_mult` | REAL |  | 0 |  |
| `equip_slot` | TEXT |  | — |  |
| `damage` | INTEGER |  | 0 |  |
| `cure_poison` | INTEGER |  | 0 |  |
| `regen` | INTEGER |  | 0 |  |
| `cure_frostbite` | INTEGER |  | 0 |  |
| `battle_dodge_pct` | INTEGER |  | 0 |  |
| `market_ok` | INTEGER |  | 0 |  |
| `plant_name` | TEXT |  | — |  |
| `weapon_effect` | TEXT |  | — |  |
| `weapon_effect_chance` | INTEGER |  | 0 |  |
| `weapon_effect_dmg` | INTEGER |  | 0 |  |
| `weapon_effect2` | TEXT |  | — |  |
| `weapon_effect2_chance` | INTEGER |  | 0 |  |
| `weapon_effect2_dmg` | INTEGER |  | 0 |  |
| `heal_bonus_pct` | INTEGER |  | 0 |  |
| `dodge_bonus` | INTEGER |  | 0 |  |
| `regen_turns` | INTEGER |  | 0 |  |
| `dodge_buff_pct` | INTEGER |  | 0 |  |
| `restock_enabled` | INTEGER |  | 0 |  |
| `restock_target` | INTEGER |  | 0 |  |
| `shop_limit` | INTEGER |  | 0 |  |
| `housing_type` | TEXT |  | — |  |
| `housing_slots` | INTEGER |  | — |  |
| `loot_only` | INTEGER |  | 0 |  |

Индексы:

- `idx_items_name` (origin: c): `name`

## library_books

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `section` | TEXT | да | — |  |
| `title` | TEXT | да | — |  |
| `author` | TEXT |  | '' |  |
| `description` | TEXT |  | '' |  |
| `cover_file_id` | TEXT |  | — |  |
| `file_id` | TEXT |  | — |  |
| `file_type` | TEXT |  | — |  |
| `url` | TEXT |  | — |  |
| `added_by` | INTEGER |  | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексов нет.

## library_cards

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER | да | — | 1 |
| `card_type` | TEXT | да | — | 2 |
| `expires_at` | TEXT | да | — |  |

Индексы:

- `sqlite_autoindex_library_cards_1` (UNIQUE, origin: pk): `user_id`, `card_type`

## location_visits

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `location_key` | TEXT | да | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `idx_locvis_loc` (origin: c): `location_key`, `created_at`
- `idx_locvis_user` (origin: c): `user_id`, `id`

## locations

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `key` | TEXT | да | — |  |
| `name` | TEXT | да | — |  |
| `description` | TEXT |  | — |  |
| `access_mode` | TEXT | да | 'all' |  |
| `required_status` | TEXT |  | — |  |
| `blocking_states` | TEXT |  | '[]' |  |
| `preview_photo` | TEXT |  | — |  |
| `photo_dawn` | TEXT |  | — |  |
| `photo_day` | TEXT |  | — |  |
| `photo_sunset` | TEXT |  | — |  |
| `photo_night` | TEXT |  | — |  |
| `sort_order` | INTEGER |  | 0 |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |
| `visits` | INTEGER |  | 0 |  |
| `season_photos` | TEXT |  | NULL |  |
| `fire_photo` | TEXT |  | NULL |  |
| `newyear_photo` | TEXT |  | NULL |  |
| `glade_photo` | TEXT |  | NULL |  |
| `clearing_photo` | TEXT |  | NULL |  |
| `mine_level_photo` | TEXT |  | NULL |  |
| `mine_level2_photo` | TEXT |  | NULL |  |
| `mine_level3_photo` | TEXT |  | NULL |  |
| `storage_photo` | TEXT |  | NULL |  |
| `logging_photo` | TEXT |  | NULL |  |
| `artel_photo` | TEXT |  | NULL |  |

Индексы:

- `sqlite_autoindex_locations_1` (UNIQUE, origin: u): `key`

## logging_enemies

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `key` | TEXT |  | — |  |
| `spot` | TEXT |  | 'logging' |  |
| `name` | TEXT | да | — |  |
| `hp` | INTEGER |  | 30 |  |
| `dmg_min` | INTEGER |  | 5 |  |
| `dmg_max` | INTEGER |  | 9 |  |
| `dodge` | INTEGER |  | 0 |  |
| `loss_ap` | INTEGER |  | 0 |  |
| `bleed_chance` | INTEGER |  | 0 |  |
| `bleed_dmg` | INTEGER |  | 0 |  |
| `chance` | REAL |  | 0 |  |
| `pity_target` | INTEGER |  | 0 |  |
| `reward_nm` | INTEGER |  | 0 |  |
| `drops` | TEXT |  | '[]' |  |
| `description` | TEXT |  | — |  |
| `image` | TEXT |  | — |  |
| `photo_key` | TEXT |  | — |  |
| `enabled` | INTEGER |  | 1 |  |
| `admin_tuned` | INTEGER |  | 0 |  |
| `armor` | INTEGER |  | 0 |  |
| `dodge_chance` | INTEGER |  | 0 |  |
| `crit_chance` | INTEGER |  | 0 |  |
| `crit_mult` | REAL |  | 1.5 |  |
| `abilities` | TEXT |  | '[]' |  |
| `on_hit_effects` | TEXT |  | NULL |  |

Индексов нет.

## lottery_tickets

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `number` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `bought_at` | TEXT | да | — |  |

Индексов нет.

## lottery_winners

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER |  | — | 1 |
| `number` | INTEGER | да | — |  |
| `prize` | INTEGER | да | — |  |
| `draw_at` | TEXT | да | — |  |

Индексов нет.

## market_contracts

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `buyer_id` | INTEGER | да | — |  |
| `item_id` | INTEGER | да | — |  |
| `qty` | INTEGER | да | — |  |
| `unit_price` | INTEGER | да | — |  |
| `total` | INTEGER | да | — |  |
| `tax` | INTEGER | да | — |  |
| `status` | TEXT | да | 'open' |  |
| `supplier_id` | INTEGER |  | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |
| `expires_at` | TIMESTAMP | да | — |  |
| `closed_at` | TIMESTAMP |  | — |  |

Индексы:

- `idx_market_contracts_status` (origin: c): `status`

## market_fish

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `seller_id` | INTEGER | да | — |  |
| `item_id` | INTEGER | да | — |  |
| `weight` | INTEGER | да | 1 |  |
| `price` | INTEGER | да | — |  |
| `remaining_sec` | INTEGER | да | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |
| `base_price` | INTEGER |  | 0 |  |

Индексы:

- `idx_market_fish` (origin: c): `created_at`

## market_items

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `seller_id` | INTEGER | да | — |  |
| `item_id` | INTEGER | да | — |  |
| `price` | INTEGER | да | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |
| `qty` | INTEGER |  | 1 |  |
| `shop_qty` | INTEGER |  | 0 |  |

Индексы:

- `idx_market_items` (origin: c): `created_at`

## mine_enemies

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `key` | TEXT |  | — |  |
| `spot` | TEXT |  | 'iron' |  |
| `name` | TEXT | да | — |  |
| `hp` | INTEGER |  | 30 |  |
| `dmg_min` | INTEGER |  | 5 |  |
| `dmg_max` | INTEGER |  | 9 |  |
| `dodge` | INTEGER |  | 0 |  |
| `loss_ap` | INTEGER |  | 0 |  |
| `bleed_chance` | INTEGER |  | 0 |  |
| `bleed_dmg` | INTEGER |  | 0 |  |
| `chance` | REAL |  | 0 |  |
| `pity_target` | INTEGER |  | 0 |  |
| `reward_nm` | INTEGER |  | 0 |  |
| `drops` | TEXT |  | '[]' |  |
| `description` | TEXT |  | — |  |
| `image` | TEXT |  | — |  |
| `photo_key` | TEXT |  | — |  |
| `enabled` | INTEGER |  | 1 |  |
| `admin_tuned` | INTEGER |  | 0 |  |
| `armor` | INTEGER |  | 0 |  |
| `dodge_chance` | INTEGER |  | 0 |  |
| `crit_chance` | INTEGER |  | 0 |  |
| `crit_mult` | REAL |  | 1.5 |  |
| `abilities` | TEXT |  | '[]' |  |
| `on_hit_effects` | TEXT |  | NULL |  |

Индексов нет.

## news_pub_paid

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER | да | — | 1 |
| `month` | TEXT | да | — | 2 |
| `count` | INTEGER |  | 0 |  |

Индексы:

- `sqlite_autoindex_news_pub_paid_1` (UNIQUE, origin: pk): `user_id`, `month`

## news_releases

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `title` | TEXT | да | — |  |
| `body` | TEXT |  | '' |  |
| `photo_file_id` | TEXT |  | — |  |
| `author_id` | INTEGER | да | — |  |
| `author_name` | TEXT |  | '' |  |
| `created_at` | TEXT | да | '' |  |
| `edited` | INTEGER |  | 0 |  |

Индексов нет.

## newyear_enemies

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `key` | TEXT |  | — |  |
| `spot` | TEXT |  | 'newyear' |  |
| `name` | TEXT | да | — |  |
| `hp` | INTEGER |  | 30 |  |
| `dmg_min` | INTEGER |  | 5 |  |
| `dmg_max` | INTEGER |  | 9 |  |
| `armor` | INTEGER |  | 0 |  |
| `dodge` | INTEGER |  | 0 |  |
| `loss_ap` | INTEGER |  | 0 |  |
| `bleed_chance` | INTEGER |  | 0 |  |
| `bleed_dmg` | INTEGER |  | 0 |  |
| `chance` | REAL |  | 0 |  |
| `pity_target` | INTEGER |  | 0 |  |
| `reward_nm` | INTEGER |  | 0 |  |
| `drops` | TEXT |  | '[]' |  |
| `description` | TEXT |  | — |  |
| `image` | TEXT |  | — |  |
| `photo_key` | TEXT |  | — |  |
| `enabled` | INTEGER |  | 1 |  |
| `admin_tuned` | INTEGER |  | 0 |  |
| `on_hit_effects` | TEXT |  | NULL |  |

Индексов нет.

## newyear_forge_access

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER |  | — | 1 |
| `opened_at` | TEXT | да | — |  |

Индексов нет.

## newyear_forge_deposits

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER | да | — | 1 |
| `item_name` | TEXT | да | — | 2 |
| `qty` | INTEGER | да | 0 |  |

Индексы:

- `sqlite_autoindex_newyear_forge_deposits_1` (UNIQUE, origin: pk): `user_id`, `item_name`

## newyear_forge_paper

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER |  | — | 1 |
| `granted_at` | TEXT | да | — |  |

Индексов нет.

## newyear_gifts

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER |  | — | 1 |
| `claimed_at` | TEXT | да | — |  |

Индексов нет.

## nii_reports

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `text` | TEXT | да | — |  |
| `photo_file_id` | TEXT |  | — |  |
| `photo2_file_id` | TEXT |  | — |  |
| `status` | TEXT |  | 'open' |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `idx_nii_created` (origin: c): `created_at`
- `idx_nii_user` (origin: c): `user_id`, `id`

## park_statues

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `name` | TEXT | да | — |  |
| `description` | TEXT |  | — |  |
| `image_dawn` | TEXT |  | — |  |
| `image_day` | TEXT |  | — |  |
| `image_sunset` | TEXT |  | — |  |
| `image_night` | TEXT |  | — |  |
| `created_by` | INTEGER |  | — |  |
| `sort_order` | INTEGER |  | 0 |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |
| `season_images` | TEXT |  | — |  |

Индексов нет.

## passport_history

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `series` | TEXT | да | — |  |
| `number` | TEXT | да | — |  |
| `issue_date` | TEXT | да | — |  |
| `replaced_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |
| `replaced_by` | INTEGER |  | — |  |

Индексов нет.

## passports

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER |  | — | 1 |
| `series` | TEXT | да | — |  |
| `number` | TEXT | да | — |  |
| `full_name` | TEXT | да | — |  |
| `position` | TEXT | да | — |  |
| `rank` | TEXT | да | — |  |
| `sex` | TEXT | да | — |  |
| `marital_status` | TEXT | да | — |  |
| `birth_date` | TEXT | да | — |  |
| `issue_date` | TEXT | да | — |  |
| `distinguishing_marks` | TEXT | да | — |  |
| `photo_file_id` | TEXT |  | — |  |
| `issued_by` | INTEGER |  | — |  |
| `issued_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `sqlite_autoindex_passports_1` (UNIQUE, origin: u): `series`, `number`

## player_dungeon_inventory

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `run_id` | INTEGER | да | — |  |
| `item_id` | INTEGER | да | — |  |
| `quantity` | INTEGER |  | 1 |  |

Индексы:

- `sqlite_autoindex_player_dungeon_inventory_1` (UNIQUE, origin: u): `run_id`, `item_id`

## player_dungeon_run

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `dungeon_id` | INTEGER | да | — |  |
| `floor` | INTEGER |  | 1 |  |
| `room_number` | INTEGER |  | 0 |  |
| `hp` | INTEGER |  | 100 |  |
| `hp_max` | INTEGER |  | 100 |  |
| `is_active` | INTEGER |  | 1 |  |
| `started_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |
| `loot_nm` | INTEGER |  | 0 |  |

Индексы:

- `sqlite_autoindex_player_dungeon_run_1` (UNIQUE, origin: u): `user_id`

## player_housing

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER |  | — | 1 |
| `housing_type` | TEXT |  | 'municipal' |  |
| `purchased_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |
| `expansions_installed` | INTEGER |  | 0 |  |
| `tax_last_check` | TEXT |  | NULL |  |
| `tax_unpaid_months` | INTEGER |  | 0 |  |
| `housing_label` | TEXT |  | — |  |
| `housing_slots` | INTEGER |  | — |  |

Индексов нет.

## player_kvp

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER |  | — | 1 |
| `completions` | INTEGER |  | 0 |  |
| `badge_awarded` | INTEGER |  | 0 |  |
| `stick_dropped` | INTEGER |  | 0 |  |

Индексов нет.

## poll_votes

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `poll_id` | INTEGER | да | — |  |
| `user_id` | INTEGER | да | — |  |
| `option_index` | INTEGER | да | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `sqlite_autoindex_poll_votes_1` (UNIQUE, origin: u): `poll_id`, `user_id`

## polls

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `admin_id` | INTEGER | да | — |  |
| `question` | TEXT | да | — |  |
| `options` | TEXT | да | — |  |
| `is_active` | INTEGER |  | 1 |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |
| `closed_by` | INTEGER |  | — |  |
| `closed_at` | TIMESTAMP |  | — |  |
| `closes_at` | TIMESTAMP |  | — |  |
| `is_archived` | INTEGER |  | 0 |  |
| `archived_day` | TEXT |  | '' |  |

Индексов нет.

## production_queue

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `building_id` | INTEGER | да | — |  |
| `recipe_item_id` | INTEGER | да | — |  |
| `ap_cost` | INTEGER | да | — |  |
| `resources_used` | TEXT |  | '{}' |  |
| `started_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |
| `completes_at` | TIMESTAMP | да | — |  |
| `status` | TEXT |  | 'active' |  |

Индексов нет.

## recipe_book_items

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `book_item_id` | INTEGER | да | — | 1 |
| `recipe_id` | INTEGER | да | — | 2 |

Индексы:

- `sqlite_autoindex_recipe_book_items_1` (UNIQUE, origin: pk): `book_item_id`, `recipe_id`

## recipes

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `name` | TEXT | да | — |  |
| `description` | TEXT |  | — |  |
| `result_item_name` | TEXT | да | — |  |
| `result_quantity` | INTEGER |  | 1 |  |
| `required_expansion` | TEXT |  | — |  |
| `required_level` | INTEGER |  | 1 |  |
| `ingredients` | TEXT | да | '[]' |  |
| `ap_cost` | INTEGER |  | 0 |  |
| `production_time` | INTEGER |  | 30 |  |
| `rarity` | INTEGER |  | 1 |  |
| `is_available` | INTEGER |  | 1 |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексов нет.

## region_stats

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `region` | TEXT |  | — | 1 |
| `troops_total` | INTEGER |  | 0 |  |
| `pilots_count` | INTEGER |  | 0 |  |
| `computed_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `sqlite_autoindex_region_stats_1` (UNIQUE, origin: pk): `region`

## rep_speeches

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `text` | TEXT | да | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |
| `created_day` | TEXT | да | '' |  |
| `edited` | INTEGER |  | 0 |  |

Индексов нет.

## report_notify_tiers

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER | да | — | 1 |
| `day` | TEXT | да | — | 2 |
| `tier` | INTEGER | да | 0 |  |
| `updated_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `sqlite_autoindex_report_notify_tiers_1` (UNIQUE, origin: pk): `user_id`, `day`

## reports

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `screenshot_file_id` | TEXT |  | — |  |
| `troops_reported` | INTEGER | да | — |  |
| `region` | TEXT |  | — |  |
| `status` | TEXT |  | 'pending' |  |
| `reviewed_by` | INTEGER |  | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |
| `total_troops` | INTEGER |  | 0 |  |
| `credited_troops` | INTEGER |  | — |  |
| `paid` | INTEGER |  | 0 |  |
| `reject_reason` | TEXT |  | — |  |
| `reviewed_by_name` | TEXT |  | — |  |
| `reviewed_at` | TEXT |  | — |  |

Индексы:

- `idx_reports_created` (origin: c): `created_at`

## reputation

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER | да | — | 1 |
| `faction` | TEXT | да | — | 2 |
| `points` | INTEGER | да | 0 |  |

Индексы:

- `sqlite_autoindex_reputation_1` (UNIQUE, origin: pk): `user_id`, `faction`

## resource_sources

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `item_id` | INTEGER | да | — |  |
| `building_id` | INTEGER |  | — |  |
| `interval_days` | INTEGER |  | 3 |  |
| `last_harvest` | TIMESTAMP |  | — |  |

Индексов нет.

## role_dismissal_paid

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER | да | — | 1 |
| `role` | TEXT | да | — | 2 |
| `month` | TEXT | да | — | 3 |
| `amount` | INTEGER |  | 0 |  |
| `paid_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `sqlite_autoindex_role_dismissal_paid_1` (UNIQUE, origin: pk): `user_id`, `role`, `month`

## role_salaries

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `role` | TEXT |  | — | 1 |
| `amount` | INTEGER | да | 0 |  |

Индексы:

- `sqlite_autoindex_role_salaries_1` (UNIQUE, origin: pk): `role`

## role_salary_paid

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER | да | — | 1 |
| `month` | TEXT | да | — | 2 |
| `amount` | INTEGER |  | 0 |  |
| `paid_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `sqlite_autoindex_role_salary_paid_1` (UNIQUE, origin: pk): `user_id`, `month`

## sale_daily

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER | да | — | 1 |
| `bucket` | TEXT | да | — | 2 |
| `day` | TEXT | да | — | 3 |
| `amount` | INTEGER |  | 0 |  |

Индексы:

- `sqlite_autoindex_sale_daily_1` (UNIQUE, origin: pk): `user_id`, `bucket`, `day`

## sale_log

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `item_id` | INTEGER |  | — |  |
| `qty` | INTEGER |  | — |  |
| `unit_price` | INTEGER |  | — |  |
| `total` | INTEGER |  | — |  |
| `tax` | INTEGER |  | 0 |  |
| `bucket` | TEXT |  | — |  |
| `source` | TEXT |  | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `idx_sale_log_user` (origin: c): `user_id`, `created_at`

## settings

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `key` | TEXT |  | — | 1 |
| `value` | TEXT | да | '' |  |

Индексы:

- `sqlite_autoindex_settings_1` (UNIQUE, origin: pk): `key`

## shop_buy_cooldown

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER | да | — | 1 |
| `item_id` | INTEGER | да | — | 2 |
| `last_at` | REAL | да | — |  |

Индексы:

- `sqlite_autoindex_shop_buy_cooldown_1` (UNIQUE, origin: pk): `user_id`, `item_id`

## snow_defense

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER |  | — | 1 |
| `snowmen` | INTEGER | да | 0 |  |
| `fort` | INTEGER | да | 0 |  |
| `fort_absorb` | INTEGER | да | 0 |  |
| `fort_icy` | INTEGER | да | 0 |  |

Индексов нет.

## snow_focus

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `thrower_id` | INTEGER |  | — | 1 |
| `target_id` | INTEGER | да | — |  |
| `fort_announced` | INTEGER | да | 0 |  |
| `pilot_announced` | INTEGER | да | 0 |  |

Индексов нет.

## snow_rating

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER |  | — | 1 |
| `points` | INTEGER | да | 0 |  |
| `reached_at` | TEXT |  | — |  |

Индексов нет.

## snowballs

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `power` | INTEGER | да | 1 |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексов нет.

## state_log

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `old_state` | TEXT |  | — |  |
| `new_state` | TEXT |  | — |  |
| `reason` | TEXT |  | — |  |
| `caused_by` | INTEGER |  | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексов нет.

## statuses

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `name` | TEXT | да | — |  |
| `access_tag` | TEXT |  | — |  |
| `description` | TEXT |  | — |  |
| `sort_order` | INTEGER |  | 0 |  |
| `created_by` | INTEGER |  | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `sqlite_autoindex_statuses_1` (UNIQUE, origin: u): `name`

## trades

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `from_user` | INTEGER | да | — |  |
| `to_user` | INTEGER | да | — |  |
| `from_item_id` | INTEGER |  | — |  |
| `from_item_qty` | INTEGER |  | 0 |  |
| `from_nordmarks` | INTEGER |  | 0 |  |
| `to_item_id` | INTEGER |  | — |  |
| `to_item_qty` | INTEGER |  | 0 |  |
| `to_nordmarks` | INTEGER |  | 0 |  |
| `status` | TEXT |  | 'pending' |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексов нет.

## transactions

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `from_user` | INTEGER |  | — |  |
| `to_user` | INTEGER |  | — |  |
| `amount` | INTEGER | да | — |  |
| `tx_type` | TEXT | да | — |  |
| `description` | TEXT |  | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексов нет.

## treasury

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `balance` | INTEGER |  | 0 |  |

Индексов нет.

## user_achievements

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER | да | — | 1 |
| `akey` | TEXT | да | — | 2 |
| `level` | INTEGER | да | 0 |  |
| `progress` | INTEGER | да | 0 |  |
| `updated_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `sqlite_autoindex_user_achievements_1` (UNIQUE, origin: pk): `user_id`, `akey`

## user_awards

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `award_id` | INTEGER | да | — |  |
| `granted_by` | INTEGER |  | — |  |
| `comment` | TEXT |  | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексов нет.

## user_bookshelf

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER | да | — | 1 |
| `book_item_id` | INTEGER | да | — | 2 |
| `placed_at` | REAL | да | — |  |

Индексы:

- `sqlite_autoindex_user_bookshelf_1` (UNIQUE, origin: pk): `user_id`, `book_item_id`

## user_buildings

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `building_id` | INTEGER | да | — |  |
| `level` | INTEGER |  | 1 |  |
| `purchased_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `sqlite_autoindex_user_buildings_1` (UNIQUE, origin: u): `user_id`, `building_id`

## user_fire_fish

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER | да | — |  |
| `item_id` | INTEGER | да | — |  |
| `marked_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `sqlite_autoindex_user_fire_fish_1` (UNIQUE, origin: u): `user_id`, `item_id`

## user_message_blocks

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `owner_id` | INTEGER | да | — | 1 |
| `blocked_id` | INTEGER | да | — | 2 |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `sqlite_autoindex_user_message_blocks_1` (UNIQUE, origin: pk): `owner_id`, `blocked_id`

## user_processing_skills

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER | да | — | 1 |
| `skill` | TEXT | да | — | 2 |

Индексы:

- `sqlite_autoindex_user_processing_skills_1` (UNIQUE, origin: pk): `user_id`, `skill`

## user_recipes

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER | да | — | 1 |
| `recipe_id` | INTEGER | да | — | 2 |
| `learned_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `sqlite_autoindex_user_recipes_1` (UNIQUE, origin: pk): `user_id`, `recipe_id`

## user_roles

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `telegram_id` | INTEGER | да | — |  |
| `role` | TEXT | да | — |  |
| `granted_by` | INTEGER |  | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `sqlite_autoindex_user_roles_1` (UNIQUE, origin: u): `telegram_id`, `role`

## user_statuses

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `status_id` | INTEGER | да | — |  |
| `granted_by` | INTEGER |  | — |  |
| `is_selected` | INTEGER |  | 0 |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `sqlite_autoindex_user_statuses_1` (UNIQUE, origin: u): `user_id`, `status_id`

## users

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER |  | — | 1 |
| `username` | TEXT |  | — |  |
| `first_name` | TEXT |  | — |  |
| `last_name` | TEXT |  | — |  |
| `photo_file_id` | TEXT |  | — |  |
| `troops` | INTEGER |  | 0 |  |
| `nordmarks` | INTEGER |  | 10 |  |
| `ap` | INTEGER |  | 100 |  |
| `ap_max` | INTEGER |  | 150 |  |
| `state` | TEXT |  | 'нормально' |  |
| `state_effects` | TEXT |  | '{}' |  |
| `promoted_rank` | TEXT |  | — |  |
| `status_text` | TEXT |  | 'Боевой пилот' |  |
| `about` | TEXT |  | '' |  |
| `notify_enabled` | INTEGER |  | 1 |  |
| `profile_public` | INTEGER |  | 1 |  |
| `equipment` | TEXT |  | '{}' |  |
| `salary` | INTEGER |  | 0 |  |
| `salary_period_days` | INTEGER |  | 7 |  |
| `last_salary_date` | TIMESTAMP |  | — |  |
| `salary_debt` | INTEGER |  | 0 |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |
| `lang` | TEXT |  | 'ru' |  |
| `xp_balance` | INTEGER |  | 0 |  |
| `ap_restored_day` | TEXT |  | NULL |  |
| `ap_restored_today` | INTEGER |  | 0 |  |
| `duel_rating` | INTEGER |  | 0 |  |
| `duel_wins` | INTEGER |  | 0 |  |
| `duel_losses` | INTEGER |  | 0 |  |
| `last_active` | REAL |  | 0 |  |
| `fishing_bait` | TEXT |  | '' |  |
| `callsign` | TEXT |  | — |  |
| `gender` | TEXT |  | — |  |
| `frost_hits` | INTEGER |  | 0 |  |
| `frost_day` | TEXT |  | — |  |
| `snow_misses` | INTEGER |  | 0 |  |
| `artel_quest_done` | INTEGER | да | 0 |  |
| `gather_buff_left` | INTEGER | да | 0 |  |
| `axe_quest_done` | INTEGER | да | 0 |  |
| `active_buff_day` | TEXT |  | — |  |
| `arm_hurt_left` | INTEGER |  | 0 |  |
| `seaweed_used_today` | INTEGER |  | 0 |  |
| `seaweed_used_day` | TEXT |  | NULL |  |
| `ap_recovery_day` | TEXT |  | NULL |  |
| `beer_used_today` | INTEGER |  | 0 |  |
| `beer_used_day` | TEXT |  | NULL |  |
| `alcohol_weak_used_today` | INTEGER |  | 0 |  |
| `alcohol_weak_used_day` | TEXT |  | NULL |  |
| `alcohol_strong_used_today` | INTEGER |  | 0 |  |
| `alcohol_strong_used_day` | TEXT |  | NULL |  |
| `special_fails_today` | INTEGER |  | 0 |  |
| `special_blocked_until` | TEXT |  | NULL |  |
| `fountain_used_day` | TEXT |  | NULL |  |
| `fountain_used_today` | INTEGER |  | 0 |  |
| `shower_used_day` | TEXT |  | NULL |  |
| `lantern_medit_day` | TEXT |  | NULL |  |
| `lantern_amber_at` | TEXT |  | NULL |  |
| `shower_used_today` | INTEGER |  | 0 |  |
| `fish_sold_day` | TEXT |  | NULL |  |
| `fish_sold_today` | INTEGER |  | 0 |  |
| `forest_attempts_since_boar` | INTEGER |  | 0 |  |
| `forest_attempts_since_wolf` | INTEGER |  | 0 |  |
| `mine_attempts_since_bat` | INTEGER |  | 0 |  |
| `logging_attempts_since_snake` | INTEGER |  | 0 |  |
| `logging_attempts_since_owl` | INTEGER |  | 0 |  |
| `forest_sold_day` | TEXT |  | NULL |  |
| `forest_sold_today` | INTEGER |  | 0 |  |
| `market_license_expires` | TEXT |  | NULL |  |
| `callsign_free_used` | INTEGER |  | 0 |  |
| `dodge_buff_until` | TEXT |  | NULL |  |
| `dodge_buff_pct` | INTEGER |  | 0 |  |
| `wing` | TEXT |  | — |  |
| `legioner` | INTEGER |  | 0 |  |

Индексов нет.

## wall_archive_posts

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `archive_id` | INTEGER | да | — |  |
| `post_id` | INTEGER | да | — |  |
| `user_id` | INTEGER | да | — |  |
| `text` | TEXT | да | — |  |
| `created_at` | TEXT | да | '' |  |
| `created_day` | TEXT | да | '' |  |
| `cost` | INTEGER |  | 0 |  |
| `tier` | INTEGER |  | 0 |  |

Индексов нет.

## wall_archives

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `title` | TEXT | да | — |  |
| `period_start` | TEXT | да | '' |  |
| `period_end` | TEXT | да | '' |  |
| `post_count` | INTEGER |  | 0 |  |
| `archived_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексов нет.

## wall_posts

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `text` | TEXT | да | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |
| `created_day` | TEXT | да | '' |  |
| `tier` | INTEGER |  | 0 |  |
| `cost` | INTEGER |  | 0 |  |

Индексов нет.

## water_fish

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `water` | TEXT | да | — |  |
| `item_id` | INTEGER | да | — |  |
| `day_weight` | INTEGER |  | 0 |  |
| `night_weight` | INTEGER |  | 0 |  |
| `photo_file_id` | TEXT |  | — |  |
| `admin_tuned` | INTEGER |  | 0 |  |
| `super_rare` | INTEGER |  | 0 |  |
| `excluded` | INTEGER |  | 0 |  |
| `kind` | TEXT |  | 'fish' |  |

Индексы:

- `sqlite_autoindex_water_fish_1` (UNIQUE, origin: u): `water`, `item_id`

## water_junk

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `id` | INTEGER |  | — | 1 |
| `water` | TEXT | да | — |  |
| `name` | TEXT | да | — |  |
| `chance` | INTEGER |  | 15 |  |
| `photo_file_id` | TEXT |  | — |  |
| `admin_tuned` | INTEGER |  | 0 |  |

Индексы:

- `sqlite_autoindex_water_junk_1` (UNIQUE, origin: u): `water`, `name`

## weapon_poison

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `user_id` | INTEGER | да | — | 1 |
| `item_id` | INTEGER | да | — | 2 |
| `chance` | INTEGER | да | — |  |
| `dmg` | INTEGER | да | — |  |
| `fights_left` | INTEGER | да | — |  |

Индексы:

- `sqlite_autoindex_weapon_poison_1` (UNIQUE, origin: pk): `user_id`, `item_id`

## wing_commanders

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `wing` | TEXT |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `sqlite_autoindex_wing_commanders_1` (UNIQUE, origin: pk): `wing`

## wing_deputies

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `wing` | TEXT |  | — | 1 |
| `user_id` | INTEGER | да | — |  |
| `created_at` | TIMESTAMP |  | CURRENT_TIMESTAMP |  |

Индексы:

- `sqlite_autoindex_wing_deputies_1` (UNIQUE, origin: pk): `wing`

## wings

| Колонка | Тип | NOT NULL | Default | PK |
|---|---|---|---|---|
| `key` | TEXT |  | — | 1 |
| `num` | TEXT | да | '' |  |
| `abbr` | TEXT | да | '' |  |
| `name` | TEXT | да | '' |  |
| `callsign` | TEXT | да | '' |  |
| `emoji` | TEXT | да | '' |  |
| `sort_order` | INTEGER |  | 0 |  |

Индексы:

- `sqlite_autoindex_wings_1` (UNIQUE, origin: pk): `key`

## Примечания: LEGACY-колонки

Учёт продаж рыбы и леса по суткам ведётся в таблице `sale_daily` (и `fish_kind_daily`).
Колонки ниже — старый счётчик, в учёте продаж больше не пишутся. Сутки сброса
(`daily_ap_recovery`) их ещё обнуляют. Колонки остаются в схеме, SQLite их не удаляет.

- `users.fish_sold_today` — есть в схеме
- `users.fish_sold_day` — есть в схеме
- `users.forest_sold_today` — есть в схеме
- `users.forest_sold_day` — есть в схеме
