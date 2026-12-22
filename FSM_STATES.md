# Карта FSM-состояний и callback-неймспейсов N.O.R.D.

> **Сгенерировано** `tools/export_states.py`. Не редактировать вручную —
> правь код и перегенерируй: `.venv\Scripts\python.exe tools/export_states.py`.
>
> Назначение: единый обзор всех `StatesGroup`, где они ставятся и где ловятся,
> а также реестр `callback_data` — чтобы не допускать конфликтов меню/хендлеров.

Всего классов состояний: **66**; полей-состояний: **266**; уникальных `callback_data`: **318**.

## 1. Классы состояний по модулям

### `AdminAddItem` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `name` | `bot/handlers/admin.py:1476` `shop_admin_add`<br>`bot/handlers/admin.py:7425` `enemy_drop_new_item` | `bot/handlers/admin.py:1484` `add_item_name` |
| `desc` | `bot/handlers/admin.py:1486` `add_item_name` | `bot/handlers/admin.py:1492` `add_item_desc` |
| `price` | `bot/handlers/admin.py:1495` `add_item_desc` | `bot/handlers/admin.py:1501` `add_item_price` |
| `sell_price` | `bot/handlers/admin.py:1511` `add_item_price` | `bot/handlers/admin.py:1517` `add_item_sell_price` |
| `rarity` | `bot/handlers/admin.py:1529` `add_item_sell_price` | — |
| `category` | `bot/handlers/admin.py:1538` `add_item_rarity` | — |
| `drink` | `bot/handlers/admin.py:1561` `add_item_category` | — |
| `plant_name` | `bot/handlers/admin.py:1550` `add_item_category` | `bot/handlers/admin.py:1586` `add_item_plant_name` |
| `stock` | `bot/handlers/admin.py:1570` `add_item_category`<br>`bot/handlers/admin.py:1580` `add_item_drink_choice`<br>`bot/handlers/admin.py:1589` `add_item_plant_name` | `bot/handlers/admin.py:1595` `add_item_stock` |
| `stats` | `bot/handlers/admin.py:1609` `add_item_stock`<br>`bot/handlers/admin.py:1614` `add_item_stock` | `bot/handlers/admin.py:1622` `add_item_stats`<br>`bot/handlers/admin.py:1662` `add_item_stats_bad` |
| `equip_slot` | `bot/handlers/admin.py:1639` `add_item_stats` | — |
| `weapon_effect` | `bot/handlers/admin.py:1627` `add_item_stats` | — |
| `weapon_effect_chance` | `bot/handlers/admin.py:1675` `add_item_weapon_effect_cb` | `bot/handlers/admin.py:1684` `add_item_weapon_effect_chance` |
| `weapon_effect_dmg` | `bot/handlers/admin.py:1696` `add_item_weapon_effect_chance` | `bot/handlers/admin.py:1708` `add_item_weapon_effect_dmg` |
| `producer` | `bot/handlers/admin.py:1723` `_go_add_item_producer` | — |
| `producer_user` | `bot/handlers/admin.py:1738` `add_item_producer` | `bot/handlers/admin.py:1750` `add_item_producer_user` |
| `market` | `bot/handlers/admin.py:1761` `_go_add_item_market` | — |
| `loot` | `bot/handlers/admin.py:1783` `_go_add_item_loot` | — |
| `status` | `bot/handlers/admin.py:1811` `_go_add_item_status` | — |
| `photo` | `bot/handlers/admin.py:1830` `add_item_status_cb` | `bot/handlers/admin.py:1838` `add_item_photo` |

### `AdminSaleTax` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `percent` | `bot/handlers/admin.py:2752` `admin_saletax_view` | `bot/handlers/admin.py:2766` `admin_saletax_set` |

### `AdminSpecialCode` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `code` | `bot/handlers/admin.py:2794` `admin_special_code_view` | `bot/handlers/admin.py:2809` `admin_special_code_set` |

### `AdminEditItem` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `item_id` | — | — |
| `field` | `bot/handlers/admin.py:2066` `edit_item_pick` | — |
| `value` | `bot/handlers/admin.py:2399` `edit_item_field` | `bot/handlers/admin.py:2410` `edit_item_value` |
| `photo` | `bot/handlers/admin.py:2160` `edit_item_field_photo` | `bot/handlers/admin.py:2229` `edit_item_photo` |

### `AdminFinance` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:2835` `finance_manual`<br>`bot/handlers/admin.py:2857` `finance_pick` | `bot/handlers/admin.py:3242` `finance_target` |
| `currency` | — | — |
| `amount` | `bot/handlers/admin.py:525` `pickuser_cb`<br>`bot/handlers/admin.py:2927` `finance_pick_user`<br>`bot/handlers/admin.py:3249` `finance_target` | `bot/handlers/admin.py:3257` `finance_amount` |

### `AdminTreasury` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `amount` | `bot/handlers/admin.py:2659` `treasury_give` | `bot/handlers/admin.py:2669` `treasury_amount` |
| `target` | `bot/handlers/admin.py:2685` `treasury_amount` | `bot/handlers/admin.py:2691` `treasury_target_manual` |

### `AdminStorageRestock` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `amount` | `bot/handlers/admin.py:1341` `storage_restock` | `bot/handlers/admin.py:1355` `storage_restock_amount` |

### `AdminRestockAuto` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:1270` `storage_auto_toggle`<br>`bot/handlers/admin.py:1293` `storage_auto_target` | `bot/handlers/admin.py:1301` `storage_auto_target_value` |

### `AdminShopLimit` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `value` | `bot/handlers/admin.py:1206` `storage_shop_limit_ask` | `bot/handlers/admin.py:1215` `storage_shop_limit_value` |

### `AdminStorageDelete` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `confirm` | `bot/handlers/admin.py:1410` `storage_purge` | `bot/handlers/admin.py:1424` `storage_purge_confirm` |

### `AdminTax` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `percent` | `bot/handlers/admin.py:2715` `admin_tax_view` | `bot/handlers/admin.py:2727` `admin_tax_set` |

### `AdminReportAutoApprove` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `value` | `bot/handlers/admin.py:5294` `report_auto_approve_edit_cb` | `bot/handlers/admin.py:5307` `report_auto_approve_edit_value` |

### `AdminReportPayCap` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `value` | `bot/handlers/admin.py:5333` `report_pay_cap_edit_cb` | `bot/handlers/admin.py:5348` `report_pay_cap_edit_value` |

### `AdminReportFix` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `daily` | `bot/handlers/admin.py:5534` `report_fix_start` | `bot/handlers/admin.py:5547` `report_fix_daily` |
| `total` | `bot/handlers/admin.py:5561` `report_fix_daily` | `bot/handlers/admin.py:5575` `report_fix_total` |

### `AdminReportReject` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `reason` | `bot/handlers/admin.py:5721` `report_reject` | `bot/handlers/admin.py:5729` `report_reject_reason` |

### `AdminRoles` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:3361` `admin_roles`<br>`bot/handlers/admin.py:3373` `roles_revoke_ask` | `bot/handlers/admin.py:3417` `roles_target` |
| `action` | `bot/handlers/admin.py:528` `pickuser_cb`<br>`bot/handlers/admin.py:3423` `roles_target` | — |
| `role` | `bot/handlers/admin.py:3441` `roles_action` | — |

### `AdminStatuses` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `name` | `bot/handlers/admin.py:3692` `status_create_start` | `bot/handlers/admin.py:3700` `status_create_name` |
| `tag` | `bot/handlers/admin.py:3702` `status_create_name` | `bot/handlers/admin.py:3711` `status_create_tag` |
| `level` | `bot/handlers/admin.py:3718` `status_create_tag` | `bot/handlers/admin.py:3728` `status_create_level` |
| `desc` | `bot/handlers/admin.py:3739` `status_create_level` | `bot/handlers/admin.py:3745` `status_create_desc` |
| `target` | `bot/handlers/admin.py:3969` `status_grant_target`<br>`bot/handlers/admin.py:4038` `status_revoke_target` | `bot/handlers/admin.py:3979` `status_grant_target_msg` |
| `grant_action` | — | — |
| `status_pick` | `bot/handlers/admin.py:551` `pickuser_cb`<br>`bot/handlers/admin.py:560` `pickuser_cb`<br>`bot/handlers/admin.py:3990` `status_grant_target_msg`<br>`bot/handlers/admin.py:4122` `status_grant_more` | — |
| `item_pick` | — | — |
| `item_status` | — | — |

### `AdminAwards` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `name` | `bot/handlers/admin.py:4266` `award_create_start` | `bot/handlers/admin.py:4327` `award_create_name` |
| `desc` | `bot/handlers/admin.py:4333` `award_create_name` | `bot/handlers/admin.py:4341` `award_create_desc` |
| `emoji` | `bot/handlers/admin.py:4344` `award_create_desc` | `bot/handlers/admin.py:4352` `award_create_emoji` |
| `image` | `bot/handlers/admin.py:4356` `award_create_emoji` | `bot/handlers/admin.py:4364` `award_create_image` |
| `bonus` | `bot/handlers/admin.py:4318` `_award_ask_bonus` | `bot/handlers/admin.py:4377` `award_create_bonus` |
| `preview` | `bot/handlers/admin.py:4303` `_award_ask_bonus` | — |
| `target` | `bot/handlers/admin.py:4803` `award_grant_target`<br>`bot/handlers/admin.py:4826` `_grant_add_target`<br>`bot/handlers/admin.py:4844` `award_grant_add_more`<br>`bot/handlers/admin.py:4855` `award_grant_back` | `bot/handlers/admin.py:4870` `award_grant_target_msg` |
| `award_pick` | `bot/handlers/admin.py:4976` `award_revoke_pick_user` | — |
| `comment` | `bot/handlers/admin.py:4883` `award_grant_pick` | `bot/handlers/admin.py:4900` `award_grant_comment` |
| `edit_value` | `bot/handlers/admin.py:4666` `award_edit_field_pick` | `bot/handlers/admin.py:4690` `award_edit_value` |

### `AdminFishing` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `water` | — | — |
| `wf_id` | — | — |
| `value` | `bot/handlers/admin.py:7993` `admin_fishing_junk_field_pick`<br>`bot/handlers/admin.py:8567` `admin_fishing_field_pick` | `bot/handlers/admin.py:8594` `admin_fishing_value` |
| `c_name` | `bot/handlers/admin.py:8404` `admin_fishing_new` | `bot/handlers/admin.py:8413` `admin_fishing_new_name` |
| `c_desc` | `bot/handlers/admin.py:8423` `admin_fishing_new_name` | `bot/handlers/admin.py:8429` `admin_fishing_new_desc` |
| `c_sell_price` | `bot/handlers/admin.py:8432` `admin_fishing_new_desc` | `bot/handlers/admin.py:8438` `admin_fishing_new_sell_price` |
| `c_day_weight` | `bot/handlers/admin.py:8446` `admin_fishing_new_sell_price` | `bot/handlers/admin.py:8454` `admin_fishing_new_day_weight` |
| `c_night_weight` | `bot/handlers/admin.py:8462` `admin_fishing_new_day_weight` | `bot/handlers/admin.py:8470` `admin_fishing_new_night_weight` |
| `c_photo` | `bot/handlers/admin.py:8502` `admin_fishing_new_super` | `bot/handlers/admin.py:8510` `admin_fishing_new_photo` |
| `c_super_rare` | `bot/handlers/admin.py:8478` `admin_fishing_new_night_weight` | — |
| `j_name` | `bot/handlers/admin.py:8108` `admin_fishing_junk_new` | `bot/handlers/admin.py:8116` `admin_fishing_junk_new_name` |
| `j_sell` | `bot/handlers/admin.py:8122` `admin_fishing_junk_new_name` | `bot/handlers/admin.py:8128` `admin_fishing_junk_new_sell` |
| `j_chance` | `bot/handlers/admin.py:8134` `admin_fishing_junk_new_sell` | `bot/handlers/admin.py:8140` `admin_fishing_junk_new_chance` |
| `j_photo` | `bot/handlers/admin.py:8146` `admin_fishing_junk_new_chance` | `bot/handlers/admin.py:8153` `admin_fishing_junk_new_photo` |

### `AdminForest` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `f_id` | — | — |
| `field` | — | — |
| `value` | `bot/handlers/admin.py:9195` `admin_forest_field_pick` | `bot/handlers/admin.py:9221` `admin_forest_value` |
| `c_name` | `bot/handlers/admin.py:9277` `admin_forest_new` | `bot/handlers/admin.py:9286` `admin_forest_new_name` |
| `c_desc` | `bot/handlers/admin.py:9296` `admin_forest_new_name` | `bot/handlers/admin.py:9302` `admin_forest_new_desc` |
| `c_sell_price` | `bot/handlers/admin.py:9305` `admin_forest_new_desc` | `bot/handlers/admin.py:9311` `admin_forest_new_sell_price` |
| `c_chance` | `bot/handlers/admin.py:9318` `admin_forest_new_sell_price` | `bot/handlers/admin.py:9327` `admin_forest_new_chance` |
| `c_kind` | `bot/handlers/admin.py:9335` `admin_forest_new_chance` | — |
| `c_photo` | `bot/handlers/admin.py:9358` `admin_forest_new_kind` | `bot/handlers/admin.py:9366` `admin_forest_new_photo` |
| `zone_value` | `bot/handlers/admin.py:8875` `admin_forest_zone_chance`<br>`bot/handlers/admin.py:8950` `admin_forest_zone_set_pick`<br>`bot/handlers/admin.py:8963` `admin_forest_limit_set` | `bot/handlers/admin.py:8970` `admin_forest_zone_value` |

### `AdminEnemy` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `field` | `bot/handlers/admin.py:11415` `admin_enemies_field_pick` | `bot/handlers/admin.py:11421` `admin_enemies_field_value` |
| `photo` | `bot/handlers/admin.py:11472` `admin_enemies_photo_pick` | `bot/handlers/admin.py:11478` `admin_enemies_photo_value` |
| `onhit_value` | `bot/handlers/admin.py:7222` `source_enemy_effect_toggle` | `bot/handlers/admin.py:7228` `source_enemy_onhit_value` |
| `drop_chance` | `bot/handlers/admin.py:11632` `admin_enemies_drop_edit_chance`<br>`bot/handlers/admin.py:11706` `admin_enemies_drop_add_pick` | `bot/handlers/admin.py:11712` `admin_enemies_drop_chance_value` |
| `drop_qty` | `bot/handlers/admin.py:11645` `admin_enemies_drop_edit_qty`<br>`bot/handlers/admin.py:11733` `admin_enemies_drop_chance_value` | `bot/handlers/admin.py:11739` `admin_enemies_drop_qty_value` |
| `c_name` | `bot/handlers/admin.py:11778` `admin_enemies_new` | `bot/handlers/admin.py:11783` `admin_enemies_new_name` |
| `c_hp` | `bot/handlers/admin.py:11789` `admin_enemies_new_name` | `bot/handlers/admin.py:11794` `admin_enemies_new_hp` |
| `c_dmg` | `bot/handlers/admin.py:11800` `admin_enemies_new_hp` | `bot/handlers/admin.py:11805` `admin_enemies_new_dmg` |
| `c_dodge` | `bot/handlers/admin.py:11818` `admin_enemies_new_dmg` | `bot/handlers/admin.py:11823` `admin_enemies_new_dodge` |
| `c_chance` | `bot/handlers/admin.py:11829` `admin_enemies_new_dodge` | `bot/handlers/admin.py:11835` `admin_enemies_new_chance` |
| `c_loss_ap` | `bot/handlers/admin.py:11841` `admin_enemies_new_chance` | `bot/handlers/admin.py:11847` `admin_enemies_new_done` |

### `AdminCallsign` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:834` `admin_callsign_start` | `bot/handlers/admin.py:855` `admin_callsign_target_msg` |
| `value` | `bot/handlers/admin.py:611` `pickuser_cb`<br>`bot/handlers/admin.py:865` `admin_callsign_target_msg` | `bot/handlers/admin.py:876` `admin_callsign_value_msg` |

### `AdminWing` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:847` `admin_wing_start` | — |
| `value` | `bot/handlers/admin.py:622` `pickuser_cb` | — |

### `AdminStates` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:6132` `admin_states_menu` | `bot/handlers/admin.py:6141` `admin_states_target_text` |
| `action` | `bot/handlers/admin.py:583` `pickuser_cb`<br>`bot/handlers/admin.py:6147` `admin_states_target_text` | — |
| `state_key` | `bot/handlers/admin.py:6176` `admin_states_op` | — |
| `minutes` | `bot/handlers/admin.py:6201` `admin_states_key` | `bot/handlers/admin.py:6210` `admin_states_minutes`<br>`bot/handlers/admin.py:6231` `admin_states_minutes_bad` |

### `AdminPlayerLog` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:820` `admin_player_log_start` | `bot/handlers/admin.py:683` `admin_player_log_manual_msg` |

### `AdminSalary` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `amount` | `bot/handlers/admin.py:596` `pickuser_cb` | `bot/handlers/admin.py:6331` `admin_salary_amount` |

### `AdminLocation` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `action` | — | — |
| `target_id` | — | — |
| `key` | `bot/handlers/admin.py:9421` `loc_create` | `bot/handlers/admin.py:9685` `loc_step_key` |
| `name` | `bot/handlers/admin.py:9691` `loc_step_key` | `bot/handlers/admin.py:9696` `loc_step_name` |
| `set_name` | `bot/handlers/admin.py:9713` `loc_set_name` | `bot/handlers/admin.py:9724` `loc_step_set_name` |
| `description` | `bot/handlers/admin.py:9698` `loc_step_name`<br>`bot/handlers/admin.py:9738` `loc_step_set_name`<br>`bot/handlers/admin.py:9752` `loc_set_desc` | `bot/handlers/admin.py:9983` `loc_step_desc` |
| `mode` | `bot/handlers/admin.py:9517` `loc_set_mode`<br>`bot/handlers/admin.py:9994` `loc_step_desc` | `bot/handlers/admin.py:9530` `loc_mode_chosen` |
| `req_status` | `bot/handlers/admin.py:9543` `loc_mode_chosen`<br>`bot/handlers/admin.py:9552` `loc_mode_chosen`<br>`bot/handlers/admin.py:9561` `loc_set_status` | `bot/handlers/admin.py:9566` `loc_req_status_chosen` |
| `blocking` | `bot/handlers/admin.py:9549` `loc_mode_chosen`<br>`bot/handlers/admin.py:9580` `loc_req_status_chosen`<br>`bot/handlers/admin.py:9596` `loc_set_blocking` | `bot/handlers/admin.py:9601` `loc_blocking_chosen` |
| `preview` | `bot/handlers/admin.py:10020` `loc_glade_set`<br>`bot/handlers/admin.py:10568` `loc_fire_set`<br>`bot/handlers/admin.py:10605` `loc_newyear_set`<br>`bot/handlers/admin.py:10653` `loc_clearing_set`<br>`bot/handlers/admin.py:10705` `loc_logging_set`<br>`bot/handlers/admin.py:10744` `loc_artel_set`<br>`bot/handlers/admin.py:10809` `loc_mine_set`<br>`bot/handlers/admin.py:10862` `loc_storage_set`<br>`bot/handlers/admin.py:10911` `loc_photo_set`<br>`bot/handlers/admin.py:10949` `loc_season_photo_set` | `bot/handlers/admin.py:10991` `loc_step_photo` |

### `AdminCityPhoto` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `photo` | `bot/handlers/admin.py:10052` `loc_city_fire` | `bot/handlers/admin.py:10533` `loc_city_fire_save` |

### `AdminCitySlotPhoto` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `photo` | `bot/handlers/admin.py:10122` `loc_city_slot` | `bot/handlers/admin.py:10132` `loc_city_slot_save` |

### `AdminLakeSlotPhoto` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `photo` | `bot/handlers/admin.py:10207` `loc_lake_slot` | `bot/handlers/admin.py:10217` `loc_lake_slot_save` |

### `AdminKindSlotPhoto` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `photo` | `bot/handlers/admin.py:10498` `loc_kind_seasons` | `bot/handlers/admin.py:10508` `loc_kind_slot_save` |

### `AdminFountainSlotPhoto` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `photo` | `bot/handlers/admin.py:10367` `loc_fountain_slot` | `bot/handlers/admin.py:10377` `loc_fountain_slot_save` |

### `AdminSnowDefPhoto` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `photo` | `bot/handlers/admin.py:10282` `loc_snowdef_slot` | `bot/handlers/admin.py:10292` `loc_snowdef_save` |

### `AdminDungeon` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target_id` | — | — |
| `photo_tod` | `bot/handlers/admin.py:6495` `dungeon_photo_set` | `bot/handlers/admin.py:6531` `dungeon_step_photo` |
| `enemy_id` | — | — |
| `enemy_field` | — | — |
| `enemy_value` | `bot/handlers/admin.py:6773` `dungeon_enemy_field_pick` | `bot/handlers/admin.py:6799` `dungeon_enemy_value` |
| `onhit_value` | `bot/handlers/admin.py:7146` `dungeon_enemy_effect_toggle` | `bot/handlers/admin.py:7152` `dungeon_enemy_onhit_value` |
| `drop_chance` | `bot/handlers/admin.py:1882` `add_item_photo`<br>`bot/handlers/admin.py:7402` `enemy_drop_pick_item`<br>`bot/handlers/admin.py:7485` `enemy_drop_set_chance` | `bot/handlers/admin.py:7807` `enemy_drop_chance_value` |
| `drop_qty` | `bot/handlers/admin.py:7508` `enemy_drop_set_qty`<br>`bot/handlers/admin.py:7816` `enemy_drop_chance_value` | `bot/handlers/admin.py:7822` `enemy_drop_qty_value` |
| `drop_item_photo` | `bot/handlers/admin.py:7553` `enemy_drop_item_photo` | `bot/handlers/admin.py:7562` `enemy_drop_item_photo_value` |
| `drop_item_desc` | `bot/handlers/admin.py:7607` `enemy_drop_item_desc` | `bot/handlers/admin.py:7616` `enemy_drop_item_desc_value` |
| `drop_item_field` | — | — |
| `drop_item_value` | `bot/handlers/admin.py:7705` `enemy_drop_item_stat_pick` | `bot/handlers/admin.py:7716` `enemy_drop_item_stat_value` |
| `pending_enemy_id` | — | — |

### `AdminFine` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `user_id` | `bot/handlers/admin.py:2976` `fines_new` | `bot/handlers/admin.py:2982` `fines_new_user` |
| `amount` | `bot/handlers/admin.py:544` `pickuser_cb`<br>`bot/handlers/admin.py:2998` `fines_new_user` | `bot/handlers/admin.py:3003` `fines_new_amount` |
| `reason` | `bot/handlers/admin.py:3010` `fines_new_amount` | `bot/handlers/admin.py:3015` `fines_new_reason` |

### `BerryAdmin` — `bot/handlers/admin_berries.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `chance` | `bot/handlers/admin_berries.py:123` `berry_chance` | `bot/handlers/admin_berries.py:130` `berry_chance_msg` |
| `c_name` | `bot/handlers/admin_berries.py:192` `berry_new` | `bot/handlers/admin_berries.py:198` `berry_new_name` |
| `c_sell` | `bot/handlers/admin_berries.py:204` `berry_new_name` | `bot/handlers/admin_berries.py:210` `berry_new_sell` |
| `c_chance` | `bot/handlers/admin_berries.py:216` `berry_new_sell` | `bot/handlers/admin_berries.py:221` `berry_new_chance` |

### `ClanPhotosAdmin` — `bot/handlers/admin_clanphotos.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `wait_exp_photo` | `bot/handlers/admin_clanphotos.py:142` `clanph_exp_cb` | `bot/handlers/admin_clanphotos.py:154` `clanph_exp_photo_save` |
| `wait_building_photo` | `bot/handlers/admin_clanphotos.py:361` `clanph_bset_cb` | `bot/handlers/admin_clanphotos.py:369` `clanph_building_photo_save` |
| `wait_construction_photo` | `bot/handlers/admin_clanphotos.py:186` `clanph_construction_cb` | `bot/handlers/admin_clanphotos.py:197` `clanph_construction_photo_save` |

### `FirePhotosAdmin` — `bot/handlers/admin_firephotos.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `wait_photo` | `bot/handlers/admin_firephotos.py:92` `fire_photo_pick_cb` | `bot/handlers/admin_firephotos.py:104` `fire_photo_save` |

### `NewYearPhotosAdmin` — `bot/handlers/admin_newyear.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `wait_photo` | `bot/handlers/admin_newyear.py:120` `newyear_pick_cb` | `bot/handlers/admin_newyear.py:132` `newyear_photo_save` |

### `RecipeManager` — `bot/handlers/admin_recipes.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `c_kind` | `bot/handlers/admin_recipes.py:686` `recadm_create` | — |
| `c_name` | `bot/handlers/admin_recipes.py:716` `recadm_kind` | `bot/handlers/admin_recipes.py:725` `recadm_c_name` |
| `c_desc` | `bot/handlers/admin_recipes.py:742` `recadm_c_name` | `bot/handlers/admin_recipes.py:750` `recadm_c_desc` |
| `c_ing_cat` | `bot/handlers/admin_recipes.py:759` `recadm_c_desc`<br>`bot/handlers/admin_recipes.py:775` `recadm_ing_cat`<br>`bot/handlers/admin_recipes.py:783` `recadm_ing_cats`<br>`bot/handlers/admin_recipes.py:791` `recadm_ing_more`<br>`bot/handlers/admin_recipes.py:856` `recadm_c_ing_qty`<br>`bot/handlers/admin_recipes.py:1720` `recadm_ei` | — |
| `c_ing_qty` | `bot/handlers/admin_recipes.py:809` `recadm_ing_pick` | `bot/handlers/admin_recipes.py:822` `recadm_c_ing_qty` |
| `c_book` | `bot/handlers/admin_recipes.py:756` `recadm_c_desc`<br>`bot/handlers/admin_recipes.py:963` `recadm_book_page`<br>`bot/handlers/admin_recipes.py:986` `recadm_book_pick` | — |
| `c_book_price` | `bot/handlers/admin_recipes.py:1004` `recadm_book_done` | `bot/handlers/admin_recipes.py:1013` `recadm_c_book_price` |
| `res_mode` | `bot/handlers/admin_recipes.py:890` `recadm_ing_done`<br>`bot/handlers/admin_recipes.py:1746` `recadm_er` | — |
| `c_res_cat` | `bot/handlers/admin_recipes.py:909` `recadm_res_existing`<br>`bot/handlers/admin_recipes.py:923` `recadm_res_cat`<br>`bot/handlers/admin_recipes.py:931` `recadm_res_cats` | — |
| `n_name` | `bot/handlers/admin_recipes.py:1064` `recadm_res_new` | `bot/handlers/admin_recipes.py:1072` `recadm_n_name` |
| `n_desc` | `bot/handlers/admin_recipes.py:1092` `recadm_n_name` | `bot/handlers/admin_recipes.py:1098` `recadm_n_desc` |
| `n_cat` | `bot/handlers/admin_recipes.py:1105` `recadm_n_desc` | — |
| `n_heal` | `bot/handlers/admin_recipes.py:1127` `recadm_n_cat` | `bot/handlers/admin_recipes.py:1135` `recadm_n_heal` |
| `n_regen` | `bot/handlers/admin_recipes.py:1145` `recadm_n_heal` | `bot/handlers/admin_recipes.py:1154` `recadm_n_regen` |
| `n_ap` | `bot/handlers/admin_recipes.py:1164` `recadm_n_regen` | `bot/handlers/admin_recipes.py:1172` `recadm_n_ap` |
| `n_armor` | `bot/handlers/admin_recipes.py:1182` `recadm_n_ap` | `bot/handlers/admin_recipes.py:1187` `recadm_n_armor` |
| `n_dmg` | `bot/handlers/admin_recipes.py:1197` `recadm_n_armor` | `bot/handlers/admin_recipes.py:1202` `recadm_n_dmg` |
| `n_drink` | `bot/handlers/admin_recipes.py:1212` `recadm_n_dmg` | `bot/handlers/admin_recipes.py:1220` `recadm_n_drink` |
| `n_price` | `bot/handlers/admin_recipes.py:1227` `recadm_n_drink` | `bot/handlers/admin_recipes.py:1235` `recadm_n_price` |
| `n_rarity` | `bot/handlers/admin_recipes.py:1245` `recadm_n_price` | — |
| `n_photo` | `bot/handlers/admin_recipes.py:1266` `recadm_n_rarity` | `bot/handlers/admin_recipes.py:1277` `recadm_n_photo` |
| `c_exp` | `bot/handlers/admin_recipes.py:468` `_resolve_result`<br>`bot/handlers/admin_recipes.py:512` `_newitem_done` | — |
| `c_lvl` | `bot/handlers/admin_recipes.py:1301` `recadm_exp` | — |
| `c_ap` | `bot/handlers/admin_recipes.py:1321` `recadm_lvl` | `bot/handlers/admin_recipes.py:1326` `recadm_c_ap` |
| `c_time` | `bot/handlers/admin_recipes.py:1334` `recadm_c_ap` | `bot/handlers/admin_recipes.py:1339` `recadm_c_time` |
| `c_rarity` | `bot/handlers/admin_recipes.py:1347` `recadm_c_time` | — |
| `c_qty` | `bot/handlers/admin_recipes.py:1366` `recadm_rar` | `bot/handlers/admin_recipes.py:1374` `recadm_c_qty` |
| `c_shop` | `bot/handlers/admin_recipes.py:1382` `recadm_c_qty` | `bot/handlers/admin_recipes.py:1391` `recadm_c_shop` |
| `c_confirm` | `bot/handlers/admin_recipes.py:1399` `recadm_c_shop` | — |
| `e_value` | `bot/handlers/admin_recipes.py:1509` `recadm_ef` | `bot/handlers/admin_recipes.py:1515` `recadm_e_value` |

### `ClanShopAdmin` — `bot/handlers/admin_shop_clan.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `wait_item` | `bot/handlers/admin_shop_clan.py:142` `clanshopadm_add_cb` | `bot/handlers/admin_shop_clan.py:155` `clanshopadm_item_msg` |
| `wait_price` | `bot/handlers/admin_shop_clan.py:177` `clanshopadm_item_msg` | `bot/handlers/admin_shop_clan.py:185` `clanshopadm_price_msg` |
| `wait_stock` | `bot/handlers/admin_shop_clan.py:194` `clanshopadm_price_msg` | `bot/handlers/admin_shop_clan.py:201` `clanshopadm_stock_msg` |
| `edit_price` | `bot/handlers/admin_shop_clan.py:307` `clanshopadm_edit_price_cb` | `bot/handlers/admin_shop_clan.py:313` `clanshopadm_edit_price_msg` |
| `edit_stock` | `bot/handlers/admin_shop_clan.py:341` `clanshopadm_edit_stock_cb` | `bot/handlers/admin_shop_clan.py:347` `clanshopadm_edit_stock_msg` |

### `BankStates` — `bot/handlers/bank.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `waiting_recipient` | `bot/handlers/bank.py:157` `bank_transfer_manual` | `bot/handlers/bank.py:365` `process_recipient` |
| `waiting_amount` | `bot/handlers/bank.py:234` `set_recipient` | `bot/handlers/bank.py:387` `process_amount` |
| `waiting_message` | `bot/handlers/bank.py:430` `process_amount` | `bot/handlers/bank.py:439` `process_message` |
| `waiting_treasury_amount` | `bot/handlers/bank.py:316` `bank_treasury` | `bot/handlers/bank.py:326` `process_treasury_amount` |
| `waiting_fine_amount` | `bot/handlers/bank.py:579` `bank_fine_pay_part` | `bot/handlers/bank.py:585` `bank_fine_amount` |
| `waiting_blacklist_user` | `bot/handlers/bank.py:188` `bank_blacklist_add` | `bot/handlers/bank.py:202` `process_blacklist_user` |

### `ClanHallAdminPhoto` — `bot/handlers/clan_hall.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `wait_building_photo` | `bot/handlers/clan_hall.py:2395` `clan_hall_admphoto_cb` | `bot/handlers/clan_hall.py:2432` `clan_hall_admphoto_save` |
| `wait_construction_photo` | `bot/handlers/clan_hall.py:2425` `clan_hall_admconstphoto_cb` | `bot/handlers/clan_hall.py:2454` `clan_hall_admconstphoto_save` |
| `wait_expansion_photo` | `bot/handlers/clan_hall.py:2478` `clan_hall_admexphoto_cb` | `bot/handlers/clan_hall.py:2487` `clan_hall_admexphoto_save` |

### `ClansCreate` — `bot/handlers/clans.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `kind` | — | — |
| `wait_name` | `bot/handlers/clans.py:810` `clan_create_start` | `bot/handlers/clans.py:818` `clan_create_name` |
| `wait_desc` | `bot/handlers/clans.py:825` `clan_create_name` | `bot/handlers/clans.py:833` `clan_create_desc` |
| `wait_photo` | `bot/handlers/clans.py:843` `clan_create_desc` | `bot/handlers/clans.py:887` `clan_create_photo`<br>`bot/handlers/clans.py:894` `clan_create_photo_hint` |

### `ClansEdit` — `bot/handlers/clans.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `field` | — | — |
| `wait_value` | `bot/handlers/clans.py:958` `clan_edit_field_cb` | `bot/handlers/clans.py:964` `clan_edit_finish_photo`<br>`bot/handlers/clans.py:978` `clan_edit_finish_text` |

### `ClansMessage` — `bot/handlers/clans.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `wait_text` | `bot/handlers/clans.py:1015` `clan_msg_start` | `bot/handlers/clans.py:1023` `clan_msg_send` |

### `DungeonFSM` — `bot/handlers/dungeon.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `in_dungeon` | `bot/handlers/dungeon.py:942` `contract_enter_confirm`<br>`bot/handlers/dungeon.py:1013` `post_captain_menu`<br>`bot/handlers/dungeon.py:2479` `resv_deeper` | — |
| `in_combat` | — | — |
| `in_boss` | `bot/handlers/dungeon.py:2113` `show_boss` | — |
| `confirm_enter` | `bot/handlers/dungeon.py:877` `contract_enter` | — |
| `in_reservoir` | `bot/handlers/dungeon.py:2135` `resv_enter`<br>`bot/handlers/dungeon.py:2150` `resv_menu`<br>`bot/handlers/dungeon.py:2210` `resv_bait_set` | — |

### `HqOrder` — `bot/handlers/hq.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/hq.py:179` `hq_order_start`<br>`bot/handlers/hq.py:730` `hq_wingcmd_send_cb` | `bot/handlers/hq.py:188` `hq_order_text` |

### `HqWingCreate` — `bot/handlers/hq.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `num` | `bot/handlers/hq.py:1083` `hq_wing_add_start` | `bot/handlers/hq.py:1092` `hq_wing_add_num` |
| `abbr` | `bot/handlers/hq.py:1101` `hq_wing_add_num` | `bot/handlers/hq.py:1111` `hq_wing_add_abbr` |
| `name` | `bot/handlers/hq.py:1120` `hq_wing_add_abbr` | `bot/handlers/hq.py:1128` `hq_wing_add_name` |
| `callsign` | `bot/handlers/hq.py:1137` `hq_wing_add_name` | `bot/handlers/hq.py:1145` `hq_wing_add_callsign` |
| `emoji` | `bot/handlers/hq.py:1153` `hq_wing_add_callsign` | `bot/handlers/hq.py:1161` `hq_wing_add_emoji` |

### `HqWingEdit` — `bot/handlers/hq.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `field` | — | — |
| `value` | `bot/handlers/hq.py:1207` `hq_wing_edit_cb` | `bot/handlers/hq.py:1217` `hq_wing_edit_value` |

### `TransferItem` — `bot/handlers/inventory.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/inventory.py:1866` `inv_transfer_start` | `bot/handlers/inventory.py:1875` `inv_transfer_target` |
| `amount` | `bot/handlers/inventory.py:1882` `inv_transfer_target` | `bot/handlers/inventory.py:1890` `inv_transfer_amount` |
| `message` | `bot/handlers/inventory.py:1922` `inv_transfer_amount` | `bot/handlers/inventory.py:1931` `inv_transfer_message` |

### `KgbPassport` — `bot/handlers/kgb.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `photo` | `bot/handlers/kgb.py:396` `kgb_issue_go` | `bot/handlers/kgb.py:423` `kgb_photo_step`<br>`bot/handlers/kgb.py:432` `kgb_photo_wrong`<br>`bot/handlers/kgb.py:437` `kgb_photo_skip` |
| `series` | — | `bot/handlers/kgb.py:460` `kgb_text_step` |
| `number` | `bot/handlers/kgb.py:507` `kgb_confirm` | `bot/handlers/kgb.py:460` `kgb_text_step` |
| `full_name` | — | `bot/handlers/kgb.py:460` `kgb_text_step` |
| `position` | — | `bot/handlers/kgb.py:460` `kgb_text_step` |
| `rank` | — | `bot/handlers/kgb.py:460` `kgb_text_step` |
| `sex` | — | `bot/handlers/kgb.py:447` `kgb_sex_wrong`<br>`bot/handlers/kgb.py:482` `kgb_sex_step` |
| `marital` | — | `bot/handlers/kgb.py:460` `kgb_text_step` |
| `birth` | — | `bot/handlers/kgb.py:460` `kgb_text_step` |
| `issue` | — | `bot/handlers/kgb.py:460` `kgb_text_step` |
| `marks` | — | `bot/handlers/kgb.py:460` `kgb_text_step` |
| `confirm` | `bot/handlers/kgb.py:186` `_preview` | `bot/handlers/kgb.py:495` `kgb_confirm` |

### `KvpFSM` — `bot/handlers/kvp.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `in_course` | `bot/handlers/kvp.py:294` `kvp_start`<br>`bot/handlers/kvp.py:318` `kvp_resume` | — |

### `AdminAddBook` — `bot/handlers/library.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `section` | `bot/handlers/library.py:295` `book_add_section` | — |
| `title` | `bot/handlers/library.py:304` `book_section` | `bot/handlers/library.py:309` `book_title` |
| `author` | `bot/handlers/library.py:311` `book_title` | `bot/handlers/library.py:316` `book_author` |
| `description` | `bot/handlers/library.py:319` `book_author` | `bot/handlers/library.py:324` `book_description` |
| `cover` | `bot/handlers/library.py:326` `book_description` | `bot/handlers/library.py:335` `book_cover` |
| `content` | `bot/handlers/library.py:345` `book_cover` | `bot/handlers/library.py:353` `book_content` |

### `ContractNew` — `bot/handlers/market_contracts.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `qty` | `bot/handlers/market_contracts.py:215` `contract_pick` | `bot/handlers/market_contracts.py:222` `contract_qty` |
| `price` | `bot/handlers/market_contracts.py:232` `contract_qty` | `bot/handlers/market_contracts.py:240` `contract_price` |
| `confirm` | `bot/handlers/market_contracts.py:249` `contract_price` | `bot/handlers/market_contracts.py:263` `contract_confirm` |

### `NewsWrite` — `bot/handlers/news.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `title` | `bot/handlers/news.py:298` `news_write_start` | `bot/handlers/news.py:309` `news_write_title` |
| `body` | `bot/handlers/news.py:319` `news_write_title` | `bot/handlers/news.py:329` `news_write_body` |
| `photo` | `bot/handlers/news.py:342` `news_write_body` | `bot/handlers/news.py:360` `news_write_photo` |

### `NewsEdit` — `bot/handlers/news.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | — | — |
| `field` | `bot/handlers/news.py:415` `news_edit_start` | `bot/handlers/news.py:427` `news_edit_title` |
| `value` | `bot/handlers/news.py:445` `news_edit_title` | `bot/handlers/news.py:455` `news_edit_body` |

### `NiiWrite` — `bot/handlers/nii.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `text` | `bot/handlers/nii.py:89` `nii_write_start` | `bot/handlers/nii.py:103` `nii_write_text` |
| `photo` | `bot/handlers/nii.py:119` `nii_write_text` | `bot/handlers/nii.py:137` `nii_write_photo` |

### `AdminStatue` — `bot/handlers/park.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `name` | `bot/handlers/park.py:314` `statue_add_start` | `bot/handlers/park.py:319` `statue_name` |
| `description` | `bot/handlers/park.py:321` `statue_name` | `bot/handlers/park.py:326` `statue_description` |
| `image_dawn` | `bot/handlers/park.py:361` `statue_img_day` | `bot/handlers/park.py:366` `statue_img_dawn` |
| `image_day` | `bot/handlers/park.py:328` `statue_description` | `bot/handlers/park.py:358` `statue_img_day` |
| `image_sunset` | `bot/handlers/park.py:369` `statue_img_dawn` | `bot/handlers/park.py:374` `statue_img_sunset` |
| `image_night` | `bot/handlers/park.py:377` `statue_img_sunset` | `bot/handlers/park.py:382` `statue_img_night` |

### `AdminStatueEdit` — `bot/handlers/park.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `field` | `bot/handlers/park.py:520` `statue_admin_edit_start`<br>`bot/handlers/park.py:638` `statue_admin_edit_value` | — |
| `value` | `bot/handlers/park.py:573` `statue_admin_edit_field` | `bot/handlers/park.py:608` `statue_admin_edit_value` |

### `PollCreate` — `bot/handlers/polls.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `question` | `bot/handlers/polls.py:235` `vote_create` | `bot/handlers/polls.py:247` `poll_question_handler` |
| `options` | `bot/handlers/polls.py:249` `poll_question_handler` | `bot/handlers/polls.py:256` `poll_options_handler` |

### `ProfileStates` — `bot/handlers/profile.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `waiting_photo` | `bot/handlers/profile.py:285` `set_photo` | `bot/handlers/profile.py:293` `process_photo` |
| `waiting_about` | `bot/handlers/profile.py:306` `edit_about` | `bot/handlers/profile.py:314` `process_about` |
| `waiting_callsign` | `bot/handlers/profile.py:853` `profile_callsign`<br>`bot/handlers/profile.py:865` `profile_callsign`<br>`bot/handlers/profile.py:988` `profile_callsign_buy` | `bot/handlers/profile.py:902` `profile_callsign_input` |

### `ReportSubmit` — `bot/handlers/reports.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `waiting_photo` | `bot/handlers/reports.py:107` `report_submit_start` | `bot/handlers/reports.py:116` `report_receive_photo`<br>`bot/handlers/reports.py:131` `report_photo_expected` |
| `waiting_daily_troops` | `bot/handlers/reports.py:122` `report_receive_photo` | `bot/handlers/reports.py:136` `report_receive_daily_troops`<br>`bot/handlers/reports.py:160` `report_daily_troops_expected` |
| `waiting_total_troops` | `bot/handlers/reports.py:148` `report_receive_daily_troops` | `bot/handlers/reports.py:165` `report_receive_total_troops`<br>`bot/handlers/reports.py:196` `report_total_troops_expected` |
| `waiting_region` | `bot/handlers/reports.py:174` `report_receive_total_troops` | `bot/handlers/reports.py:201` `report_receive_region`<br>`bot/handlers/reports.py:295` `report_region_expected` |

### `RepSpeech` — `bot/handlers/representative.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `waiting_text` | `bot/handlers/representative.py:101` `rep_speech_write`<br>`bot/handlers/representative.py:128` `rep_speech_delete` | `bot/handlers/representative.py:177` `rep_speech_text` |

### `SpecialDeptBuy` — `bot/handlers/shop.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `code` | `bot/handlers/shop.py:597` `_start_special_dept_buy` | `bot/handlers/shop.py:609` `special_dept_enter_code` |

### `WallWrite` — `bot/handlers/wall.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `waiting_text` | `bot/handlers/wall.py:182` `wall_write_start` | `bot/handlers/wall.py:190` `wall_write_text` |

## 2. Реестр callback_data по неймспейсам

Все ключи, встречающиеся в фабриках кнопок (`callback_data=`), сгруппированы
по неймспейсу (текст до первого `:`). Это «занятые» префиксы: новый ключ
с таким же префиксом должен учитывать уже существующие фильтры (раздел 3).

| Неймспейс | Ключей | callback_data |
|---|---:|---|
| `addreq:` | 1 | `addreq:none` |
| `admin:` | 20 | `admin:awards`, `admin:dungeons`, `admin:enemies`, `admin:finance`, `admin:fishing`, `admin:forest`, `admin:locations`, `admin:menu`, `admin:ranks`, `admin:reports`, `admin:reports_done`, `admin:reports_pending`, `admin:reports_rejected`, `admin:salaries`, `admin:saletax`, `admin:shop`, `admin:statuses`, `admin:storage`, `admin:tax`, `admin:treasury` |
| `aw:` | 10 | `aw:ach`, `aw:create`, `aw:delete`, `aw:edit`, `aw:grant`, `aw:grant_add`, `aw:grant_confirm`, `aw:grant_next`, `aw:list`, `aw:revoke` |
| `aw_comment:` | 1 | `aw_comment:skip` |
| `aw_confirm:` | 1 | `aw_confirm` |
| `aw_kind:` | 2 | `aw_kind:ach`, `aw_kind:reg` |
| `back:` | 2 | `back:main`, `back:to_main` |
| `bank:` | 4 | `bank:bl:add`, `bank:menu`, `bank:noop`, `bank:transfer_manual` |
| `booklet:` | 1 | `booklet:claim` |
| `cancel:` | 1 | `cancel` |
| `city:` | 6 | `city:clans`, `city:menu`, `city:pilots`, `city:pilots:list`, `city:quarter`, `city:vote` |
| `clanh:` | 1 | `clanh:noop` |
| `clanhph:` | 4 | `clanhph:buildings`, `clanhph:construction`, `clanhph:exp:shower_lvl4`, `clanhph:menu` |
| `clans:` | 4 | `clans:create_skip`, `clans:list:clan`, `clans:list:party`, `clans:noop` |
| `contracts:` | 1 | `contracts:list` |
| `create:` | 2 | `create:cancel`, `create:skip` |
| `duel:` | 5 | `duel:card:buy`, `duel:help`, `duel:list`, `duel:menu`, `duel:top` |
| `dungeon:` | 6 | `dungeon:enemies`, `dungeon:exit`, `dungeon:exit:cancel`, `dungeon:exit:confirm`, `dungeon:photos`, `dungeon:photos:clear` |
| `enemy_field:` | 7 | `enemy_field:armor`, `enemy_field:attack`, `enemy_field:description`, `enemy_field:dodge`, `enemy_field:hp`, `enemy_field:image`, `enemy_field:reward_nm` |
| `eqlock:` | 2 | `eqlock:potion3`, `eqlock:weapon_aux` |
| `eqpart:` | 4 | `eqpart:body`, `eqpart:hands`, `eqpart:head`, `eqpart:legs` |
| `eqslot:` | 4 | `eqslot:clan_cape`, `eqslot:duel`, `eqslot:smoke`, `eqslot:talisman` |
| `field:` | 24 | `field:ap_cost`, `field:armor`, `field:category`, `field:damage`, `field:description`, `field:drink`, `field:heal`, `field:housing_slots`, `field:housing_type`, `field:is_available`, `field:loot_only`, `field:market_ok`, `field:name`, `field:photo`, `field:plant_name`, `field:price`, `field:rarity`, `field:regen`, `field:required_status`, `field:sell_price`, `field:stock`, `field:weapon_effect`, `field:weapon_effect_chance`, `field:weapon_effect_dmg` |
| `field_req:` | 1 | `field_req:none` |
| `fin:` | 3 | `fin:manual`, `fin:nord:add`, `fin:nord:sub` |
| `fines:` | 3 | `fines:list`, `fines:menu`, `fines:new` |
| `finh:` | 1 | `finh:open` |
| `fireevent:` | 5 | `fireevent:enter`, `fireevent:go`, `fireevent:potioncancel`, `fireevent:shop`, `fireevent:souvenir` |
| `fish:` | 1 | `fish:recover` |
| `fishing:` | 5 | `fishing:new_super:0`, `fishing:new_super:1`, `fishing:water:fire_well`, `fishing:water:lake`, `fishing:water:reservoir` |
| `fishing_field:` | 4 | `fishing_field:day_weight`, `fishing_field:night_weight`, `fishing_field:photo`, `fishing_field:sell_price` |
| `forest:` | 4 | `forest:new`, `forest:new_kind:edible`, `forest:new_kind:toxic`, `forest:zset:sold_daily_limit` |
| `forest_field:` | 3 | `forest_field:chance`, `forest_field:photo`, `forest_field:sell_price` |
| `hq:` | 19 | `hq:farms`, `hq:menu`, `hq:noop`, `hq:order:all`, `hq:region_stats`, `hq:region_stats_refresh`, `hq:roster:0`, `hq:send`, `hq:wing`, `hq:wingadd`, `hq:wingcmd`, `hq:wingcmd_send`, `hq:wingdrop:0`, `hq:wingedit:callsign`, `hq:wingedit:emoji`, `hq:wingedit:name`, `hq:wingfarm:0`, `hq:wings`, `hq:wingtake:0` |
| `inventory:` | 3 | `inventory:cat:documents`, `inventory:eq`, `inventory:list` |
| `kgb:` | 8 | `kgb:archive`, `kgb:cancel`, `kgb:confirm`, `kgb:issue`, `kgb:menu`, `kgb:nophoto`, `kgb:sex:f`, `kgb:sex:m` |
| `kvp:` | 3 | `kvp:exit`, `kvp:resume`, `kvp:start` |
| `lib:` | 2 | `lib:menu`, `lib:no_access` |
| `libadmin:` | 3 | `libadmin:add`, `libadmin:list`, `libadmin:menu` |
| `loc:` | 28 | `loc:blocking:done`, `loc:blocking:none`, `loc:building_pick`, `loc:city_fire`, `loc:city_seasons`, `loc:create`, `loc:edit_pick`, `loc:fire_set`, `loc:fountain_seasons`, `loc:inner:artel`, `loc:inner:clearing`, `loc:inner:glade`, `loc:inner:logging`, `loc:lake_seasons`, `loc:mode:all`, `loc:mode:exact`, `loc:mode:min`, `loc:newyear_set`, `loc:photos`, `loc:photos:clear`, `loc:photos:clear_seasons`, `loc:set_blocking`, `loc:set_desc`, `loc:set_mode`, `loc:set_name`, `loc:set_status`, `loc:snowdef`, `loc:storage_set` |
| `logsite:` | 2 | `logsite:back`, `logsite:enter` |
| `lootonly:` | 2 | `lootonly:no`, `lootonly:yes` |
| `marketok:` | 2 | `marketok:no`, `marketok:yes` |
| `mkt:` | 4 | `mkt:confirm`, `mkt:contracts`, `mkt:mine`, `mkt:new` |
| `mvd:` | 2 | `mvd:archive:0`, `mvd:menu` |
| `news:` | 5 | `news:archive`, `news:no_photo`, `news:off`, `news:tab`, `news:write` |
| `newyear:` | 1 | `newyear:toggle` |
| `nii:` | 5 | `nii:all`, `nii:menu_back`, `nii:mine`, `nii:no_photo`, `nii:write` |
| `noop:` | 1 | `noop` |
| `park:` | 9 | `park:admin`, `park:admin:add`, `park:admin:editlist`, `park:admin:list`, `park:fountain`, `park:fountain:drink`, `park:lake`, `park:menu`, `park:statues` |
| `pollarch:` | 1 | `pollarch:list` |
| `prod:` | 2 | `prod:player`, `prod:state` |
| `prof:` | 1 | `prof:back` |
| `profile:` | 9 | `profile`, `profile:awards:ach`, `profile:awards:awd`, `profile:callsign_buy`, `profile:callsign_cancel`, `profile:gender_set:f`, `profile:gender_set:m`, `profile:open`, `profile:recipes` |
| `recadm:` | 17 | `recadm:book_done`, `recadm:bookpage:0`, `recadm:books`, `recadm:cancel`, `recadm:create`, `recadm:ing_done`, `recadm:ing_more`, `recadm:ingcats`, `recadm:kind:book`, `recadm:kind:scroll`, `recadm:list`, `recadm:menu`, `recadm:no_photo`, `recadm:noop`, `recadm:res_existing`, `recadm:res_new`, `recadm:save` |
| `rep:` | 5 | `rep:auto_approve_edit`, `rep:pay_cap_edit`, `rep:speech`, `rep:speech:delete`, `rep:speech:write` |
| `report:` | 1 | `report:menu` |
| `resv:` | 1 | `resv:recover` |
| `rolop:` | 2 | `rolop:add`, `rolop:remove` |
| `rolrev:` | 2 | `rolrev:list`, `rolrev:pick` |
| `salary:` | 2 | `salary:choose`, `salary:pay` |
| `shop:` | 1 | `shop:catalog` |
| `shop_admin:` | 1 | `shop_admin:add` |
| `shopcat:` | 2 | `shopcat:license`, `shopcat:market` |
| `snow:` | 7 | `snow:def`, `snow:fort_build`, `snow:make`, `snow:menu`, `snow:rating`, `snow:snowman_build`, `snow:throw` |
| `st:` | 7 | `st:create`, `st:delete`, `st:grant`, `st:legioner`, `st:list`, `st:more`, `st:revoke` |
| `st_op:` | 2 | `st_op:clear`, `st_op:set` |
| `storage:` | 5 | `storage:cat:mine_ore:page:0`, `storage:cats`, `storage:create`, `storage:menu`, `storage:noop` |
| `treasury:` | 3 | `treasury:debts`, `treasury:give`, `treasury:stats` |
| `vote:` | 2 | `vote:close_cancel`, `vote:create` |
| `wall:` | 2 | `wall:archive`, `wall:write` |
| `wing_set:` | 1 | `wing_set:none` |

## 3. Фильтры хендлеров `F.data`

### Точное совпадение (`F.data == "..."`)

- `admin:awards`: `bot/handlers/admin.py:4128`
- `admin:callsign`: `bot/handlers/admin.py:828`
- `admin:del_photo`: `bot/handlers/admin.py:802`
- `admin:dungeons`: `bot/handlers/admin.py:6393`
- `admin:enemies`: `bot/handlers/admin.py:11220`
- `admin:finance`: `bot/handlers/admin.py:2478`
- `admin:fishing`: `bot/handlers/admin.py:8176`
- `admin:forest`: `bot/handlers/admin.py:8739`
- `admin:locations`: `bot/handlers/admin.py:6366`
- `admin:logs`: `bot/handlers/admin.py:5928`
- `admin:menu`: `bot/handlers/admin.py:792`
- `admin:player_log`: `bot/handlers/admin.py:814`
- `admin:ranks`: `bot/handlers/admin.py:5818`
- `admin:reports`: `bot/handlers/admin.py:4997`
- `admin:reports_done`: `bot/handlers/admin.py:5054`
- `admin:reports_pending`: `bot/handlers/admin.py:5006`
- `admin:reports_rejected`: `bot/handlers/admin.py:5098`
- `admin:roles`: `bot/handlers/admin.py:3351`
- `admin:salaries`: `bot/handlers/admin.py:6235`
- `admin:saletax`: `bot/handlers/admin.py:2745`
- `admin:shop`: `bot/handlers/admin.py:943`
- `admin:states`: `bot/handlers/admin.py:6126`
- `admin:statuses`: `bot/handlers/admin.py:3632`
- `admin:storage`: `bot/handlers/admin.py:1022`
- `admin:tax`: `bot/handlers/admin.py:2708`
- `admin:treasury`: `bot/handlers/admin.py:2521`
- `admin:wing`: `bot/handlers/admin.py:841`
- `aw:ach`: `bot/handlers/admin.py:4241`
- `aw:create`: `bot/handlers/admin.py:4259`
- `aw:delete`: `bot/handlers/admin.py:4429`
- `aw:edit`: `bot/handlers/admin.py:4619`
- `aw:grant`: `bot/handlers/admin.py:4800`
- `aw:grant_add`: `bot/handlers/admin.py:4841`
- `aw:grant_back`: `bot/handlers/admin.py:4849`
- `aw:grant_confirm`: `bot/handlers/admin.py:4936`
- `aw:grant_next`: `bot/handlers/admin.py:4859`
- `aw:list`: `bot/handlers/admin.py:4165`
- `aw:revoke`: `bot/handlers/admin.py:4973`
- `aw_comment:skip`: `bot/handlers/admin.py:4894`
- `aw_confirm`: `bot/handlers/admin.py:4397`
- `back:main`: `bot/handlers/admin.py:6101`
- `bank:balance`: `bot/handlers/bank.py:79`
- `bank:bl:add`: `bot/handlers/bank.py:185`
- `bank:blacklist`: `bot/handlers/bank.py:179`
- `bank:fines`: `bot/handlers/bank.py:550`
- `bank:menu`: `bot/handlers/bank.py:263`
- `bank:noop`: `bot/handlers/bank.py:655`
- `bank:taxes`: `bot/handlers/bank.py:299`
- `bank:transfer`: `bot/handlers/bank.py:138`
- `bank:transfer_manual`: `bot/handlers/bank.py:154`
- `bank:treasury`: `bot/handlers/bank.py:312`
- `booklet:claim`: `bot/handlers/tourist_booklet.py:71`
- `booklet:menu`: `bot/handlers/tourist_booklet.py:65`
- `cancel`: `bot/handlers/admin.py:6109`
- `city:business`: `bot/handlers/locations.py:282`
- `city:clans`: `bot/handlers/clans.py:97`
- `city:countryside`: `bot/handlers/locations.py:302`
- `city:dungeon`: `bot/handlers/dungeon.py:947`
- `city:library`: `bot/handlers/library.py:82`
- `city:menu`: `bot/handlers/start.py:173`
- `city:pilots`: `bot/handlers/pilots.py:102`
- `city:pilots:list`: `bot/handlers/pilots.py:131`
- `city:quarter`: `bot/handlers/locations.py:264`
- `city:vote`: `bot/handlers/polls.py:70`
- `clanh:noop`: `bot/handlers/clan_hall.py:2796`
- `clanhph:construction`: `bot/handlers/admin_clanphotos.py:180`
- `clanhph:menu`: `bot/handlers/admin_clanphotos.py:122`
- `clans:create_skip`: `bot/handlers/clans.py:898`
- `clans:noop`: `bot/handlers/clans.py:684`
- `clanshopadm:menu`: `bot/handlers/admin_shop_clan.py:103`
- `contracts:list`: `bot/handlers/dungeon.py:776`
- `create:cancel`: `bot/handlers/create_skip.py:41`
- `create:skip`: `bot/handlers/create_skip.py:30`
- `del_item:back`: `bot/handlers/admin.py:1958`
- `duel:card:buy`: `bot/handlers/duel.py:230`
- `duel:help`: `bot/handlers/duel.py:219`
- `duel:list`: `bot/handlers/duel.py:262`
- `duel:menu`: `bot/handlers/duel.py:213`
- `duel:top`: `bot/handlers/duel.py:282`
- `dungeon:exit`: `bot/handlers/dungeon.py:2614`
- `dungeon:exit:cancel`: `bot/handlers/dungeon.py:2695`
- `dungeon:exit:confirm`: `bot/handlers/dungeon.py:2657`
- `dungeon:photos`: `bot/handlers/admin.py:6476`
- `dungeon:photos:clear`: `bot/handlers/admin.py:6520`
- `enemy:fi`: `bot/handlers/admin.py:11258`
- `field:drink`: `bot/handlers/admin.py:2255`
- `field:loot_only`: `bot/handlers/admin.py:2321`
- `field:market_ok`: `bot/handlers/admin.py:2300`
- `field:photo`: `bot/handlers/admin.py:2155`
- `field:weapon_effect`: `bot/handlers/admin.py:2175`
- `fin:manual`: `bot/handlers/admin.py:2829`
- `fines:list`: `bot/handlers/admin.py:3039`
- `fines:menu`: `bot/handlers/admin.py:2958`
- `fines:new`: `bot/handlers/admin.py:2969`
- `finh:open`: `bot/handlers/admin.py:3168`
- `fireevent:enter`: `bot/handlers/fire_event.py:763`
- `fireevent:go`: `bot/handlers/fire_event.py:920`
- `fireevent:potioncancel`: `bot/handlers/fire_event.py:1349`
- `fireevent:shop`: `bot/handlers/fire_event.py:868`
- `fireevent:souvenir`: `bot/handlers/fire_event.py:794`
- `fireph:menu`: `bot/handlers/admin_firephotos.py:73`
- `fish:recover`: `bot/handlers/fishing.py:590`
- `forest:addlist`: `bot/handlers/admin.py:9116`
- `forest:new`: `bot/handlers/admin.py:9269`
- `forest:zset:sold_daily_limit`: `bot/handlers/admin.py:8955`
- `housing:menu`: `bot/handlers/housing.py:301`
- `housing:noop`: `bot/handlers/housing.py:1132`
- `housing:pay_debt`: `bot/handlers/housing.py:349`
- `housing:pay_tax`: `bot/handlers/housing.py:340`
- `hq:farms`: `bot/handlers/hq.py:483`
- `hq:menu`: `bot/handlers/hq.py:152`
- `hq:noop`: `bot/handlers/hq.py:575`
- `hq:region_stats`: `bot/handlers/hq.py:522`
- `hq:region_stats_refresh`: `bot/handlers/hq.py:531`
- `hq:send`: `bot/handlers/hq.py:159`
- `hq:wing`: `bot/handlers/hq.py:239`
- `hq:wingadd`: `bot/handlers/hq.py:1077`
- `hq:wingcmd`: `bot/handlers/hq.py:583`
- `hq:wingcmd_send`: `bot/handlers/hq.py:719`
- `hq:wings`: `bot/handlers/hq.py:1047`
- `inventory:eq`: `bot/handlers/inventory.py:522`
- `inventory:list`: `bot/handlers/inventory.py:616`
- `kgb:archive`: `bot/handlers/kgb.py:287`
- `kgb:cancel`: `bot/handlers/kgb.py:519`
- `kgb:confirm`: `bot/handlers/kgb.py:494`
- `kgb:issue`: `bot/handlers/kgb.py:255`
- `kgb:keep`: `bot/handlers/kgb.py:400`
- `kgb:menu`: `bot/handlers/kgb.py:246`
- `kgb:nophoto`: `bot/handlers/kgb.py:436`
- `kvp:exit`: `bot/handlers/kvp.py:781`
- `kvp:resume`: `bot/handlers/kvp.py:305`
- `kvp:start`: `bot/handlers/kvp.py:265`
- `lib:menu`: `bot/handlers/library.py:143`
- `lib:no_access`: `bot/handlers/library.py:138`
- `libadmin:add`: `bot/handlers/library.py:290`
- `libadmin:list`: `bot/handlers/library.py:386`
- `libadmin:menu`: `bot/handlers/library.py:273`
- `loc:artel_clear`: `bot/handlers/admin.py:10768`
- `loc:artel_set`: `bot/handlers/admin.py:10729`
- `loc:building_pick`: `bot/handlers/admin.py:9447`
- `loc:city_fire`: `bot/handlers/admin.py:10044`
- `loc:city_seasons`: `bot/handlers/admin.py:10070`
- `loc:clearing_clear`: `bot/handlers/admin.py:10677`
- `loc:clearing_set`: `bot/handlers/admin.py:10640`
- `loc:create`: `bot/handlers/admin.py:9415`
- `loc:edit_pick`: `bot/handlers/admin.py:9431`
- `loc:fire_set`: `bot/handlers/admin.py:10553`
- `loc:fountain_seasons`: `bot/handlers/admin.py:10315`
- `loc:glade_clear`: `bot/handlers/admin.py:10627`
- `loc:glade_set`: `bot/handlers/admin.py:10006`
- `loc:lake_seasons`: `bot/handlers/admin.py:10155`
- `loc:logging_clear`: `bot/handlers/admin.py:10781`
- `loc:logging_set`: `bot/handlers/admin.py:10690`
- `loc:newyear_set`: `bot/handlers/admin.py:10590`
- `loc:photos`: `bot/handlers/admin.py:9932`
- `loc:photos:clear`: `bot/handlers/admin.py:10977`
- `loc:photos:clear_seasons`: `bot/handlers/admin.py:9955`
- `loc:set_blocking`: `bot/handlers/admin.py:9584`
- `loc:set_desc`: `bot/handlers/admin.py:9742`
- `loc:set_mode`: `bot/handlers/admin.py:9513`
- `loc:set_name`: `bot/handlers/admin.py:9703`
- `loc:set_status`: `bot/handlers/admin.py:9556`
- `loc:snowdef`: `bot/handlers/admin.py:10253`
- `loc:storage_clear`: `bot/handlers/admin.py:10886`
- `loc:storage_set`: `bot/handlers/admin.py:10848`
- `logsite:back`: `bot/handlers/logging_site.py:483`
- `logsite:enter`: `bot/handlers/logging_site.py:434`
- `mkt:confirm`: `bot/handlers/market_contracts.py:262`
- `mkt:contracts`: `bot/handlers/market_contracts.py:57`
- `mkt:mine`: `bot/handlers/market_contracts.py:81`
- `mkt:new`: `bot/handlers/market_contracts.py:163`
- `mvd:menu`: `bot/handlers/mvd.py:29`
- `news:archive`: `bot/handlers/news.py:135`
- `news:no_photo`: `bot/handlers/news.py:353`
- `news:tab`: `bot/handlers/news.py:262`
- `news:write`: `bot/handlers/news.py:282`
- `newyear:menu`: `bot/handlers/admin_newyear.py:91`
- `newyear:toggle`: `bot/handlers/admin_newyear.py:100`
- `nii:all`: `bot/handlers/nii.py:253`
- `nii:menu_back`: `bot/handlers/nii.py:247`
- `nii:mine`: `bot/handlers/nii.py:228`
- `nii:no_photo`: `bot/handlers/nii.py:130`
- `nii:write`: `bot/handlers/nii.py:77`
- `noop`: `bot/handlers/admin.py:6096`
- `park:admin`: `bot/handlers/park.py:294`
- `park:admin:add`: `bot/handlers/park.py:309`
- `park:admin:editlist`: `bot/handlers/park.py:491`
- `park:admin:list`: `bot/handlers/park.py:397`
- `park:fountain`: `bot/handlers/park.py:156`
- `park:fountain:drink`: `bot/handlers/park.py:181`
- `park:lake`: `bot/handlers/park.py:123`
- `park:menu`: `bot/handlers/park.py:117`
- `park:statues`: `bot/handlers/park.py:262`
- `pollarch:list`: `bot/handlers/poll_archive.py:125`
- `prof:back`: `bot/handlers/profile.py:396`
- `profile`: `bot/handlers/profile.py:274`
- `profile:achievements`: `bot/handlers/profile.py:664`
- `profile:awards`: `bot/handlers/profile.py:610`
- `profile:callsign`: `bot/handlers/profile.py:838`
- `profile:callsign_buy`: `bot/handlers/profile.py:974`
- `profile:callsign_cancel`: `bot/handlers/profile.py:894`
- `profile:choose_status`: `bot/handlers/profile.py:332`
- `profile:edit_about`: `bot/handlers/profile.py:303`
- `profile:gender`: `bot/handlers/profile.py:372`
- `profile:notify_toggle`: `bot/handlers/profile.py:403`
- `profile:open`: `bot/handlers/profile.py:831`
- `profile:pilot_card`: `bot/handlers/profile.py:443`
- `profile:public_toggle`: `bot/handlers/profile.py:423`
- `profile:recipes`: `bot/handlers/profile.py:803`
- `profile:reputation`: `bot/handlers/profile.py:657`
- `profile:set_photo`: `bot/handlers/profile.py:282`
- `recadm:book_done`: `bot/handlers/admin_recipes.py:990`
- `recadm:books`: `bot/handlers/admin_recipes.py:569`
- `recadm:cancel`: `bot/handlers/admin_recipes.py:1473`
- `recadm:create`: `bot/handlers/admin_recipes.py:682`
- `recadm:ing_done`: `bot/handlers/admin_recipes.py:869`
- `recadm:ing_more`: `bot/handlers/admin_recipes.py:787`
- `recadm:ingcats`: `bot/handlers/admin_recipes.py:779`
- `recadm:list`: `bot/handlers/admin_recipes.py:561`
- `recadm:menu`: `bot/handlers/admin_recipes.py:541`
- `recadm:no_photo`: `bot/handlers/admin_recipes.py:1282`
- `recadm:noop`: `bot/handlers/admin_recipes.py:536`
- `recadm:res_existing`: `bot/handlers/admin_recipes.py:905`
- `recadm:res_new`: `bot/handlers/admin_recipes.py:1060`
- `recadm:rescats`: `bot/handlers/admin_recipes.py:927`
- `recadm:save`: `bot/handlers/admin_recipes.py:1420`
- `rep:auto_approve_edit`: `bot/handlers/admin.py:5287`
- `rep:next`: `bot/handlers/admin.py:5791`
- `rep:pay_cap_edit`: `bot/handlers/admin.py:5326`
- `rep:speech`: `bot/handlers/representative.py:77`
- `rep:speech:delete`: `bot/handlers/representative.py:109`
- `rep:speech:write`: `bot/handlers/representative.py:89`
- `report:menu`: `bot/handlers/reports.py:52`
- `report:my_reports`: `bot/handlers/reports.py:404`
- `report:submit`: `bot/handlers/reports.py:62`
- `resv:recover`: `bot/handlers/dungeon.py:2427`
- `salary:choose`: `bot/handlers/admin.py:6293`
- `salary:pay`: `bot/handlers/admin.py:6305`
- `shop:catalog`: `bot/handlers/shop.py:276`
- `shop_admin:add`: `bot/handlers/admin.py:1469`
- `shop_admin:delete`: `bot/handlers/admin.py:1929`
- `shop_admin:edit`: `bot/handlers/admin.py:2052`
- `shop_admin:special_code`: `bot/handlers/admin.py:2786`
- `shop_del:cats`: `bot/handlers/admin.py:2046`
- `shop_edit:cats`: `bot/handlers/admin.py:2031`
- `snow:def`: `bot/handlers/snow.py:245`
- `snow:fort_build`: `bot/handlers/snow.py:298`
- `snow:make`: `bot/handlers/snow.py:92`
- `snow:menu`: `bot/handlers/snow.py:77`
- `snow:snowman_build`: `bot/handlers/snow.py:309`
- `snow:throw`: `bot/handlers/snow.py:107`
- `st:create`: `bot/handlers/admin.py:3686`
- `st:delete`: `bot/handlers/admin.py:3760`
- `st:grant`: `bot/handlers/admin.py:3963`
- `st:legioner`: `bot/handlers/admin.py:3908`
- `st:list`: `bot/handlers/admin.py:3669`
- `st:more`: `bot/handlers/admin.py:4109`
- `st:revoke`: `bot/handlers/admin.py:4029`
- `storage:cats`: `bot/handlers/admin.py:1041`
- `storage:create`: `bot/handlers/admin.py:1470`
- `storage:menu`: `bot/handlers/storage.py:89`
- `storage:noop`: `bot/handlers/admin.py:1036`
- `treasury:debts`: `bot/handlers/admin.py:2554`
- `treasury:give`: `bot/handlers/admin.py:2653`
- `treasury:stats`: `bot/handlers/admin.py:2601`
- `vote:close_cancel`: `bot/handlers/polls.py:332`
- `vote:create`: `bot/handlers/polls.py:224`
- `wall:archive`: `bot/handlers/wall.py:318`
- `wall:view`: `bot/handlers/wall.py:152`
- `wall:write`: `bot/handlers/wall.py:173`

### По префиксу (`F.data.startswith("...")`)

- `\d+$`: `bot/handlers/admin.py:1621`; `bot/handlers/admin.py:6209`; `bot/handlers/admin.py:8969`; `bot/handlers/reports.py:200`
- `\d{1,4}$`: `bot/handlers/market_contracts.py:221`
- `\d{1,7}$`: `bot/handlers/market_contracts.py:239`; `bot/handlers/reports.py:135`; `bot/handlers/reports.py:164`
- `act:`: `bot/handlers/admin.py:6003`
- `addreq:`: `bot/handlers/admin.py:1820`
- `aw:recip:`: `bot/handlers/admin.py:4213`
- `aw_del:`: `bot/handlers/admin.py:4450`
- `aw_edit:`: `bot/handlers/admin.py:4639`
- `aw_ei:`: `bot/handlers/admin.py:4650`
- `aw_kind:`: `bot/handlers/admin.py:4772`
- `aw_pick:`: `bot/handlers/admin.py:4878`
- `awr_grant:`: `bot/handlers/admin.py:4981`
- `bait:set:`: `bot/handlers/fishing.py:198`
- `bank:bl:del:`: `bot/handlers/bank.py:192`
- `bank:history`: `bot/handlers/bank.py:605`
- `bank:pickrecipient:`: `bot/handlers/bank.py:249`
- `bank:transfer:list:`: `bot/handlers/bank.py:144`
- `berry:add:(glade|clearing)$`: `bot/handlers/admin_berries.py:152`
- `berry:chance:(glade|clearing):.+$`: `bot/handlers/admin_berries.py:117`
- `berry:del:(glade|clearing):.+$`: `bot/handlers/admin_berries.py:142`
- `berry:eseason:(glade|clearing):(all|winter|spring|summer|autumn)$`: `bot/handlers/admin_berries.py:85`
- `berry:new:(glade|clearing)$`: `bot/handlers/admin_berries.py:184`
- `berry:pick:(glade|clearing):\d+$`: `bot/handlers/admin_berries.py:170`
- `berry:row:(glade|clearing):.+$`: `bot/handlers/admin_berries.py:96`
- `berry:zone:(glade|clearing)$`: `bot/handlers/admin_berries.py:76`
- `buy5_nord:`: `bot/handlers/shop.py:564`
- `buy_housing:`: `bot/handlers/shop.py:1314`
- `buy_housing_cancel:`: `bot/handlers/shop.py:1305`
- `buy_nord:`: `bot/handlers/shop.py:554`
- `cat:`: `bot/handlers/admin.py:1542`
- `city/`: `bot/handlers/locations.py:105`
- `city:pilots:list:`: `bot/handlers/pilots.py:137`
- `clanh:admconstphoto:`: `bot/handlers/clan_hall.py:2417`
- `clanh:admexphoto:`: `bot/handlers/clan_hall.py:2464`
- `clanh:admnophoto:`: `bot/handlers/clan_hall.py:2402`
- `clanh:admphoto:`: `bot/handlers/clan_hall.py:2384`
- `clanh:berproc:`: `bot/handlers/clan_hall.py:2015`
- `clanh:bitem:`: `bot/handlers/clan_hall.py:1285`
- `clanh:buy:`: `bot/handlers/clan_hall.py:1325`
- `clanh:cancel:`: `bot/handlers/clan_hall.py:2258`
- `clanh:choose:`: `bot/handlers/clan_hall.py:2227`
- `clanh:craft:`: `bot/handlers/clan_hall.py:1814`
- `clanh:cut:`: `bot/handlers/clan_hall.py:1487`
- `clanh:cut_do:`: `bot/handlers/clan_hall.py:1498`
- `clanh:donate:`: `bot/handlers/clan_hall.py:2541`
- `clanh:expchoose:`: `bot/handlers/clan_hall.py:1681`
- `clanh:expinstall:`: `bot/handlers/clan_hall.py:1694`
- `clanh:expmanage:`: `bot/handlers/clan_hall.py:1670`
- `clanh:expup:`: `bot/handlers/clan_hall.py:1712`
- `clanh:give:`: `bot/handlers/clan_hall.py:2587`
- `clanh:grind:`: `bot/handlers/clan_hall.py:1457`
- `clanh:grind_do:`: `bot/handlers/clan_hall.py:1468`
- `clanh:hall:`: `bot/handlers/clan_hall.py:2211`
- `clanh:harvest:`: `bot/handlers/clan_hall.py:2152`
- `clanh:harvestall:`: `bot/handlers/clan_hall.py:2182`
- `clanh:inside:`: `bot/handlers/clan_hall.py:2328`
- `clanh:item:`: `bot/handlers/clan_hall.py:2556`
- `clanh:libbook:`: `bot/handlers/clan_hall.py:1522`
- `clanh:libgive:`: `bot/handlers/clan_hall.py:1550`
- `clanh:log:`: `bot/handlers/clan_hall.py:2637`
- `clanh:mushproc:`: `bot/handlers/clan_hall.py:1984`
- `clanh:mushrooms:`: `bot/handlers/clan_hall.py:1968`
- `clanh:plant:`: `bot/handlers/clan_hall.py:2128`
- `clanh:plantlist:`: `bot/handlers/clan_hall.py:2080`
- `clanh:recipe:`: `bot/handlers/clan_hall.py:1745`
- `clanh:shower:`: `bot/handlers/clan_hall.py:2044`
- `clanh:start:`: `bot/handlers/clan_hall.py:2272`
- `clanh:startfull:`: `bot/handlers/clan_hall.py:2299`
- `clanh:storage:`: `bot/handlers/clan_hall.py:2514`
- `clanh:tree_essence:`: `bot/handlers/clan_hall.py:1172`
- `clanh:tree_essence_inv:`: `bot/handlers/clan_hall.py:1206`
- `clanh:tree_essence_store:`: `bot/handlers/clan_hall.py:1234`
- `clanh:tree_medit:`: `bot/handlers/clan_hall.py:1157`
- `clanh:upgrade:`: `bot/handlers/clan_hall.py:2243`
- `clanh:use:`: `bot/handlers/clan_hall.py:1728`
- `clanh:wd:`: `bot/handlers/clan_hall.py:2695`
- `clanh:wditem:`: `bot/handlers/clan_hall.py:2713`
- `clanh:wdtake:`: `bot/handlers/clan_hall.py:2747`
- `clanhier:`: `bot/handlers/clans.py:297`
- `clanhph:bclan:`: `bot/handlers/admin_clanphotos.py:323`
- `clanhph:bclr:`: `bot/handlers/admin_clanphotos.py:334`
- `clanhph:bset:`: `bot/handlers/admin_clanphotos.py:347`
- `clanhph:buildings`: `bot/handlers/admin_clanphotos.py:244`
- `clanhph:exp:`: `bot/handlers/admin_clanphotos.py:131`
- `clans:add:`: `bot/handlers/clans.py:689`
- `clans:addset:`: `bot/handlers/clans.py:706`
- `clans:cancel:`: `bot/handlers/clans.py:418`
- `clans:create:`: `bot/handlers/clans.py:800`
- `clans:del:`: `bot/handlers/clans.py:1052`
- `clans:delyes:`: `bot/handlers/clans.py:1069`
- `clans:edit:`: `bot/handlers/clans.py:913`
- `clans:editf:`: `bot/handlers/clans.py:937`
- `clans:join:`: `bot/handlers/clans.py:381`
- `clans:kick:`: `bot/handlers/clans.py:639`
- `clans:leader:`: `bot/handlers/clans.py:730`
- `clans:leaderset:`: `bot/handlers/clans.py:747`
- `clans:leaderunset:`: `bot/handlers/clans.py:776`
- `clans:leave:`: `bot/handlers/clans.py:428`
- `clans:list:`: `bot/handlers/clans.py:138`
- `clans:manage:`: `bot/handlers/clans.py:507`
- `clans:msg:`: `bot/handlers/clans.py:1007`
- `clans:reqno:`: `bot/handlers/clans.py:490`
- `clans:reqok:`: `bot/handlers/clans.py:466`
- `clans:tax:`: `bot/handlers/clans.py:564`
- `clans:taxdebt:`: `bot/handlers/clans.py:626`
- `clans:taxpay:`: `bot/handlers/clans.py:616`
- `clans:view:`: `bot/handlers/clans.py:175`
- `clanshopadm:add:`: `bot/handlers/admin_shop_clan.py:134`
- `clanshopadm:clan:`: `bot/handlers/admin_shop_clan.py:121`
- `clanshopadm:del:`: `bot/handlers/admin_shop_clan.py:397`
- `clanshopadm:ep:`: `bot/handlers/admin_shop_clan.py:298`
- `clanshopadm:es:`: `bot/handlers/admin_shop_clan.py:332`
- `clanshopadm:hide:`: `bot/handlers/admin_shop_clan.py:369`
- `clanshopadm:it:`: `bot/handlers/admin_shop_clan.py:257`
- `clanshopadm:show:`: `bot/handlers/admin_shop_clan.py:383`
- `confirm_del_photo:`: `bot/handlers/admin.py:922`
- `contract:enter:\d+$`: `bot/handlers/dungeon.py:848`
- `contract:enter:confirm:`: `bot/handlers/dungeon.py:888`
- `contract:pick:`: `bot/handlers/dungeon.py:804`
- `del_item:`: `bot/handlers/admin.py:1943`
- `drinksel:`: `bot/handlers/admin.py:1575`
- `duel:accept:`: `bot/handlers/duel.py:388`
- `duel:atk:`: `bot/handlers/duel.py:525`
- `duel:cancel:`: `bot/handlers/duel.py:362`
- `duel:decline:`: `bot/handlers/duel.py:374`
- `duel:def:`: `bot/handlers/duel.py:540`
- `duel:invite:`: `bot/handlers/duel.py:300`
- `duel:leave:`: `bot/handlers/duel.py:447`
- `dungeon:attack:`: `bot/handlers/dungeon.py:1396`
- `dungeon:continue:`: `bot/handlers/dungeon.py:1176`
- `dungeon:edit:`: `bot/handlers/admin.py:6413`
- `dungeon:enemies`: `bot/handlers/admin.py:6711`
- `dungeon:enemy:`: `bot/handlers/admin.py:6747`
- `dungeon:escape:`: `bot/handlers/dungeon.py:2039`
- `dungeon:photo_set:`: `bot/handlers/admin.py:6485`
- `dungeon:use_slot:`: `bot/handlers/dungeon.py:1739`
- `eddrop:`: `bot/handlers/admin.py:7433`
- `eddrop_del:`: `bot/handlers/admin.py:7519`
- `eddrop_desc:`: `bot/handlers/admin.py:7591`
- `eddrop_photo:`: `bot/handlers/admin.py:7537`
- `eddrop_set_ch:`: `bot/handlers/admin.py:7474`
- `eddrop_set_q:`: `bot/handlers/admin.py:7497`
- `eddrop_stat:`: `bot/handlers/admin.py:7686`
- `eddrop_stats:`: `bot/handlers/admin.py:7647`
- `eddrop_weff:`: `bot/handlers/admin.py:7749`
- `eddrop_weff_set:`: `bot/handlers/admin.py:7771`
- `edit_item:`: `bot/handlers/admin.py:2061`
- `editem_add:`: `bot/handlers/admin.py:7385`
- `editem_new:`: `bot/handlers/admin.py:7410`
- `editem_pick:`: `bot/handlers/admin.py:7340`
- `editset:drink:`: `bot/handlers/admin.py:2278`
- `editset:weff:`: `bot/handlers/admin.py:2191`
- `encounter:continue:`: `bot/handlers/locations.py:258`
- `enemy:card:`: `bot/handlers/admin.py:11394`
- `enemy:dcard:`: `bot/handlers/admin.py:11321`
- `enemy:del:`: `bot/handlers/admin.py:11520`
- `enemy:dn:\d+$`: `bot/handlers/admin.py:11230`
- `enemy:dropadd:`: `bot/handlers/admin.py:11697`
- `enemy:dropch:`: `bot/handlers/admin.py:11624`
- `enemy:dropdel:`: `bot/handlers/admin.py:11650`
- `enemy:dropedit:`: `bot/handlers/admin.py:11586`
- `enemy:dropitem:`: `bot/handlers/admin.py:11662`
- `enemy:dropq:`: `bot/handlers/admin.py:11637`
- `enemy:drops:`: `bot/handlers/admin.py:11576`
- `enemy:effects:\d+$`: `bot/handlers/admin.py:7102`
- `enemy:fld:`: `bot/handlers/admin.py:11404`
- `enemy:fx:src:`: `bot/handlers/admin.py:7175`
- `enemy:fx:tog:\d+:\d+$`: `bot/handlers/admin.py:7121`
- `enemy:fxt:`: `bot/handlers/admin.py:7195`
- `enemy:list:[a-z]+:[\w-]+$`: `bot/handlers/admin.py:11278`
- `enemy:new:`: `bot/handlers/admin.py:11771`
- `enemy:photo:`: `bot/handlers/admin.py:11464`
- `enemy:res:\d+$`: `bot/handlers/admin.py:7048`
- `enemy:res:tog:\d+:\d+$`: `bot/handlers/admin.py:7064`
- `enemy:tog:`: `bot/handlers/admin.py:11501`
- `enemy_drops:`: `bot/handlers/admin.py:7327`
- `enemy_field:`: `bot/handlers/admin.py:6760`
- `eqequip:[a-z0-9_]+:\d+$`: `bot/handlers/inventory.py:540`
- `eqlock:[a-z0-9_]+$`: `bot/handlers/inventory.py:528`
- `eqpart:`: `bot/handlers/admin.py:1653`
- `eqslot:[a-z0-9_]+$`: `bot/handlers/inventory.py:533`
- `equnequip:[a-z0-9_]+$`: `bot/handlers/inventory.py:572`
- `f:`: `bot/handlers/dungeon.py:2326`; `bot/handlers/fishing.py:741`
- `field:`: `bot/handlers/admin.py:2386`
- `field:required_status`: `bot/handlers/admin.py:2100`
- `field_req:`: `bot/handlers/admin.py:2133`
- `fin:`: `bot/handlers/admin.py:2842`
- `fine:part:`: `bot/handlers/bank.py:574`
- `fine:payall:`: `bot/handlers/bank.py:563`
- `fines:cancel:`: `bot/handlers/admin.py:3064`
- `finh:h:`: `bot/handlers/admin.py:3203`
- `finh:list:`: `bot/handlers/admin.py:3179`
- `finh:u:`: `bot/handlers/admin.py:3191`
- `finuser:`: `bot/handlers/admin.py:2917`
- `fireevent:attack:`: `bot/handlers/fire_event.py:1127`
- `fireevent:backfork:`: `bot/handlers/fire_event.py:721`
- `fireevent:bait:`: `bot/handlers/fire_event.py:447`
- `fireevent:baitset:`: `bot/handlers/fire_event.py:466`
- `fireevent:cont:`: `bot/handlers/fire_event.py:362`
- `fireevent:dgive:`: `bot/handlers/fire_event.py:697`
- `fireevent:donate:`: `bot/handlers/fire_event.py:683`
- `fireevent:fishing:`: `bot/handlers/fire_event.py:529`
- `fireevent:leave:`: `bot/handlers/fire_event.py:734`
- `fireevent:potion:`: `bot/handlers/fire_event.py:1251`
- `fireevent:potionok:`: `bot/handlers/fire_event.py:1343`
- `fireevent:step:`: `bot/handlers/fire_event.py:292`
- `fireevent:wellback:`: `bot/handlers/fire_event.py:484`
- `fireevent:xchg:`: `bot/handlers/fire_event.py:880`
- `fireph:set:`: `bot/handlers/admin_firephotos.py:82`
- `fish:bait:\d+$`: `bot/handlers/fishing.py:604`
- `fish:bait:set:\d+:[a-z]+$`: `bot/handlers/fishing.py:646`
- `fish:cast:\d+$`: `bot/handlers/fishing.py:656`
- `fish:lake:\d+$`: `bot/handlers/fishing.py:583`
- `fishbuy:`: `bot/handlers/shop.py:963`
- `fishcatch:`: `bot/handlers/inventory.py:1488`
- `fishgo:`: `bot/handlers/inventory.py:1739`
- `fishing:addfish:`: `bot/handlers/admin.py:8344`
- `fishing:addlist:`: `bot/handlers/admin.py:8314`
- `fishing:del:`: `bot/handlers/admin.py:8367`
- `fishing:fish:`: `bot/handlers/admin.py:8234`
- `fishing:junk:`: `bot/handlers/admin.py:7923`
- `fishing:kind:`: `bot/handlers/admin.py:8248`
- `fishing:market:`: `bot/handlers/admin.py:8270`
- `fishing:new:`: `bot/handlers/admin.py:8392`
- `fishing:new_super:`: `bot/handlers/admin.py:8495`
- `fishing:super:`: `bot/handlers/admin.py:8292`
- `fishing:water:`: `bot/handlers/admin.py:8196`
- `fishing_field:`: `bot/handlers/admin.py:8554`
- `fishing_j:`: `bot/handlers/admin.py:7980`
- `fishing_jx:del:`: `bot/handlers/admin.py:8076`
- `fishing_jx:new:`: `bot/handlers/admin.py:8097`
- `fishing_jx:pick:`: `bot/handlers/admin.py:8049`
- `fishing_jx:pool:`: `bot/handlers/admin.py:8020`
- `fishmarket:`: `bot/handlers/inventory.py:1641`
- `fishoffer:`: `bot/handlers/shop.py:888`
- `fishprice:`: `bot/handlers/inventory.py:1721`
- `fishsell:`: `bot/handlers/inventory.py:1797`
- `fishuse:`: `bot/handlers/inventory.py:1496`
- `forest:add:`: `bot/handlers/admin.py:9141`
- `forest:area:\d+:(glade|clearing)$`: `bot/handlers/forest.py:505`
- `forest:battle:flee:\d+$`: `bot/handlers/forest.py:1304`
- `forest:battle:hit:\d+$`: `bot/handlers/forest.py:1086`
- `forest:berry:\d+:(glade|clearing)$`: `bot/handlers/forest.py:783`
- `forest:card:`: `bot/handlers/admin.py:9055`
- `forest:cast:\d+(?::(glade|clearing))?$`: `bot/handlers/forest.py:589`
- `forest:del:`: `bot/handlers/admin.py:9160`
- `forest:eseason:(glade|clearing):(all|winter|spring|summer|autumn)$`: `bot/handlers/admin.py:8767`
- `forest:kind:`: `bot/handlers/admin.py:9069`
- `forest:market:`: `bot/handlers/admin.py:9094`
- `forest:new_kind:`: `bot/handlers/admin.py:9349`
- `forest:zadd:(glade|clearing):\d+$`: `bot/handlers/admin.py:8921`
- `forest:zaddlist:(glade|clearing)$`: `bot/handlers/admin.py:8894`
- `forest:zchance:(glade|clearing):\d+$`: `bot/handlers/admin.py:8867`
- `forest:zdel:(glade|clearing):\d+$`: `bot/handlers/admin.py:8882`
- `forest:zone:(glade|clearing)$`: `bot/handlers/admin.py:8779`
- `forest:zset:(glade|clearing):(\w+)$`: `bot/handlers/admin.py:8933`
- `forest_field:`: `bot/handlers/admin.py:9181`
- `housing:berproc:`: `bot/handlers/housing.py:611`
- `housing:craft:`: `bot/handlers/housing.py:1073`
- `housing:cut:`: `bot/handlers/housing.py:509`
- `housing:cut_do:`: `bot/handlers/housing.py:516`
- `housing:grind:`: `bot/handlers/housing.py:916`
- `housing:grind_do:`: `bot/handlers/housing.py:946`
- `housing:harvest:`: `bot/handlers/housing.py:1415`
- `housing:install:`: `bot/handlers/housing.py:1139`
- `housing:install_item:`: `bot/handlers/housing.py:1177`
- `housing:kitchen:`: `bot/handlers/housing.py:420`
- `housing:lantern_medit:`: `bot/handlers/housing.py:816`
- `housing:move:`: `bot/handlers/housing.py:1436`
- `housing:mushproc:`: `bot/handlers/housing.py:658`
- `housing:mushrooms:`: `bot/handlers/housing.py:644`
- `housing:plant:`: `bot/handlers/housing.py:1394`
- `housing:recipe:`: `bot/handlers/housing.py:1028`
- `housing:room:`: `bot/handlers/housing.py:360`
- `housing:shelf_book:`: `bot/handlers/housing.py:857`
- `housing:shelf_do:`: `bot/handlers/housing.py:901`
- `housing:shelf_put:`: `bot/handlers/housing.py:879`
- `housing:shower:`: `bot/handlers/housing.py:741`
- `housing:uninstall:`: `bot/handlers/housing.py:1284`
- `housing:uninstall_confirm:`: `bot/handlers/housing.py:1356`
- `hq:farms:`: `bot/handlers/hq.py:499`
- `hq:order:`: `bot/handlers/hq.py:171`
- `hq:pilot:`: `bot/handlers/hq.py:354`
- `hq:roster:`: `bot/handlers/hq.py:294`
- `hq:wing:set:`: `bot/handlers/hq.py:383`
- `hq:wingcmd:assign:`: `bot/handlers/hq.py:647`
- `hq:wingcmd:pick:`: `bot/handlers/hq.py:624`
- `hq:wingcmd:unset:`: `bot/handlers/hq.py:691`
- `hq:wingdel:`: `bot/handlers/hq.py:1243`
- `hq:wingdep:`: `bot/handlers/hq.py:923`
- `hq:wingdrop:`: `bot/handlers/hq.py:839`
- `hq:wingedit:`: `bot/handlers/hq.py:1179`
- `hq:wingfarm:`: `bot/handlers/hq.py:463`
- `hq:wingtake:`: `bot/handlers/hq.py:765`
- `http`: `bot/handlers/library.py:362`
- `inv_equip:`: `bot/handlers/inventory.py:855`
- `inv_poison:`: `bot/handlers/inventory.py:993`
- `inv_poison_do:`: `bot/handlers/inventory.py:1020`
- `inv_sell:`: `bot/handlers/inventory.py:1047`
- `inv_sell_ask:`: `bot/handlers/inventory.py:1186`
- `inv_sell_keep1:`: `bot/handlers/inventory.py:1067`
- `inv_sell_ok:`: `bot/handlers/inventory.py:1208`
- `inv_sellall:`: `bot/handlers/inventory.py:1057`
- `inv_sellmore:`: `bot/handlers/inventory.py:1320`
- `inv_slot:`: `bot/handlers/inventory.py:909`
- `inv_transfer:`: `bot/handlers/inventory.py:1838`
- `inv_unequip:`: `bot/handlers/inventory.py:885`
- `inv_unslot:`: `bot/handlers/inventory.py:947`
- `inv_use:`: `bot/handlers/inventory.py:969`
- `inventory:cat:[^:]+$`: `bot/handlers/inventory.py:635`
- `invitem:`: `bot/handlers/inventory.py:848`
- `itembuy:`: `bot/handlers/shop.py:1109`
- `itemgo:`: `bot/handlers/inventory.py:1424`
- `itemmarket:`: `bot/handlers/inventory.py:1328`
- `itemoffer:`: `bot/handlers/shop.py:1041`
- `itemprice:`: `bot/handlers/inventory.py:1413`
- `j:`: `bot/handlers/dungeon.py:2390`; `bot/handlers/fishing.py:809`
- `kgb:arch:`: `bot/handlers/kgb.py:296`
- `kgb:archcard:`: `bot/handlers/kgb.py:325`
- `kgb:go:`: `bot/handlers/kgb.py:376`
- `kgb:pick:`: `bot/handlers/kgb.py:271`
- `kgb:sex:`: `bot/handlers/kgb.py:481`
- `kgb:user:`: `bot/handlers/kgb.py:354`
- `kvp:attack:`: `bot/handlers/kvp.py:533`
- `kvp:attempt:`: `bot/handlers/kvp.py:458`
- `kvp:continue:`: `bot/handlers/kvp.py:427`
- `libadmin_del:`: `bot/handlers/library.py:411`
- `libadmin_sec:`: `bot/handlers/library.py:299`
- `libbook:`: `bot/handlers/library.py:206`
- `libdl:`: `bot/handlers/library.py:251`
- `libsec:[a-z]+$`: `bot/handlers/library.py:180`
- `loc:blocking:`: `bot/handlers/admin.py:9600`
- `loc:building:`: `bot/handlers/admin.py:9489`
- `loc:city_season:`: `bot/handlers/admin.py:10092`
- `loc:city_slot:`: `bot/handlers/admin.py:10112`
- `loc:edit:`: `bot/handlers/admin.py:9463`
- `loc:fountain_season:`: `bot/handlers/admin.py:10337`
- `loc:fountain_slot:`: `bot/handlers/admin.py:10357`
- `loc:inner:(glade|clearing|logging|artel|mine[123]|fountain|lake)$`: `bot/handlers/admin.py:10424`
- `loc:lake_season:`: `bot/handlers/admin.py:10177`
- `loc:lake_slot:`: `bot/handlers/admin.py:10197`
- `loc:mine_clear(:[23])?$`: `bot/handlers/admin.py:10834`
- `loc:mine_set(:[23])?$`: `bot/handlers/admin.py:10794`
- `loc:mode:`: `bot/handlers/admin.py:9529`
- `loc:photo_set:`: `bot/handlers/admin.py:10899`
- `loc:req_status:`: `bot/handlers/admin.py:9565`
- `loc:season:(winter|spring|summer|autumn)$`: `bot/handlers/admin.py:9942`
- `loc:season_clear:(winter|spring|summer|autumn)$`: `bot/handlers/admin.py:9968`
- `loc:season_photo_set:(winter|spring|summer|autumn):(dawn|day|sunset|night)$`: `bot/handlers/admin.py:10936`
- `loc:sk:(glade|clearing|logging|fountain|lake)(?::(winter|spring|summer|autumn)(?::(dawn|day|sunset|night))?)?$`: `bot/handlers/admin.py:10458`
- `loc:snowdef_slot:`: `bot/handlers/admin.py:10271`
- `location:enter:`: `bot/handlers/locations.py:125`
- `location:preview:`: `bot/handlers/locations.py:43`
- `locstat:`: `bot/handlers/admin.py:6062`
- `logsite:artel:\d+$`: `bot/handlers/logging_site.py:764`
- `logsite:artel_accept:\d+$`: `bot/handlers/logging_site.py:792`
- `logsite:artel_turn:\d+$`: `bot/handlers/logging_site.py:823`
- `logsite:axe:\d+$`: `bot/handlers/logging_site.py:839`
- `logsite:axe_accept:\d+$`: `bot/handlers/logging_site.py:866`
- `logsite:axe_turn:\d+$`: `bot/handlers/logging_site.py:898`
- `logsite:battle:flee:\d+$`: `bot/handlers/logging_site.py:1292`
- `logsite:battle:hit:\d+$`: `bot/handlers/logging_site.py:1065`
- `logsite:chop:\d+$`: `bot/handlers/logging_site.py:491`
- `logsite:fire:(1|all):\d+$`: `bot/handlers/logging_site.py:914`
- `logsite:menu:\d+$`: `bot/handlers/logging_site.py:476`
- `logsite:mill:\d+$`: `bot/handlers/logging_site.py:639`
- `logsite:plank:(1|all):\d+$`: `bot/handlers/logging_site.py:696`
- `lootonly:`: `bot/handlers/admin.py:1795`
- `marketok:`: `bot/handlers/admin.py:1773`
- `mine:battle:flee:\d+$`: `bot/handlers/mine.py:955`
- `mine:battle:hit:\d+$`: `bot/handlers/mine.py:788`
- `mine:deeper:\d+$`: `bot/handlers/mine.py:462`
- `mine:dig2:\d+$`: `bot/handlers/mine.py:499`
- `mine:dig:\d+$`: `bot/handlers/mine.py:575`
- `mine:l3:\d+$`: `bot/handlers/mine.py:481`
- `mine:level:\d+$`: `bot/handlers/mine.py:396`
- `mine:menu:\d+$`: `bot/handlers/mine.py:389`
- `mkt:cancel:\d+$`: `bot/handlers/market_contracts.py:148`
- `mkt:close:\d+$`: `bot/handlers/market_contracts.py:137`
- `mkt:newcat:[^:]+:\d+$`: `bot/handlers/market_contracts.py:178`
- `mkt:pick:\d+$`: `bot/handlers/market_contracts.py:206`
- `mkt:view:\d+$`: `bot/handlers/market_contracts.py:103`
- `mollusk:flee:\d+$`: `bot/handlers/dungeon.py:538`
- `mollusk:hit:\d+$`: `bot/handlers/dungeon.py:411`
- `mvd:arch:`: `bot/handlers/mvd.py:95`
- `mvd:archive:`: `bot/handlers/mvd.py:45`
- `news:(?:off|(?:dis)?allow:-?\d+|chat:-?\d+:-?\d+|topic:-?\d+:-?\d+)$`: `bot/handlers/admin.py:3571`
- `news:arch:\d+$`: `bot/handlers/news.py:182`
- `news:del:`: `bot/handlers/news.py:476`
- `news:delconf:`: `bot/handlers/news.py:498`
- `news:edit:`: `bot/handlers/news.py:403`
- `news:view:`: `bot/handlers/news.py:199`
- `newyear:set:`: `bot/handlers/admin_newyear.py:110`
- `nii:set:`: `bot/handlers/nii.py:319`
- `nii:view:`: `bot/handlers/nii.py:284`
- `offercancel:fish:`: `bot/handlers/shop.py:1179`
- `offercancel:item:`: `bot/handlers/shop.py:1184`
- `page`: `bot/handlers/admin.py:477`
- `park:admin:del:`: `bot/handlers/park.py:411`
- `park:admin:delyes:`: `bot/handlers/park.py:431`
- `park:admin:edit:`: `bot/handlers/park.py:506`
- `park:adminedit:f:`: `bot/handlers/park.py:566`
- `park:adminedit:s:\d+(:(winter|spring|summer|autumn))?$`: `bot/handlers/park.py:532`
- `park:statue:`: `bot/handlers/park.py:277`
- `pickuser:`: `bot/handlers/admin.py:468`
- `pollarch:day:\d{4}-\d{2}-\d{2}(?::\d+)?$`: `bot/handlers/poll_archive.py:176`
- `pollarch:days:\d+$`: `bot/handlers/poll_archive.py:154`
- `prod:`: `bot/handlers/admin.py:1733`
- `prof_sel_status:`: `bot/handlers/profile.py:357`
- `profile:award:`: `bot/handlers/profile.py:672`
- `profile:awards:(ach|awd)$`: `bot/handlers/profile.py:618`
- `profile:gender_set:`: `bot/handlers/profile.py:385`
- `profile:recipe:\d+$`: `bot/handlers/profile.py:818`
- `profile:recipes:\d+$`: `bot/handlers/profile.py:810`
- `rank_pick:`: `bot/handlers/admin.py:5895`
- `rank_promote:`: `bot/handlers/admin.py:5854`
- `rar:`: `bot/handlers/admin.py:1533`
- `rathaus:`: `bot/handlers/pilots.py:176`
- `rathaus_prof:`: `bot/handlers/pilots.py:216`
- `recadm:bookdel:`: `bot/handlers/admin_recipes.py:617`
- `recadm:bookdel_yes:`: `bot/handlers/admin_recipes.py:641`
- `recadm:bookopen:`: `bot/handlers/admin_recipes.py:588`
- `recadm:bookpage:`: `bot/handlers/admin_recipes.py:955`
- `recadm:bookpick:`: `bot/handlers/admin_recipes.py:967`
- `recadm:bookspage:`: `bot/handlers/admin_recipes.py:577`
- `recadm:booktoggle:`: `bot/handlers/admin_recipes.py:599`
- `recadm:cat:`: `bot/handlers/admin_recipes.py:1115`
- `recadm:ed:`: `bot/handlers/admin_recipes.py:1779`
- `recadm:ed_yes:`: `bot/handlers/admin_recipes.py:1802`
- `recadm:ef:`: `bot/handlers/admin_recipes.py:1486`
- `recadm:ei:`: `bot/handlers/admin_recipes.py:1700`
- `recadm:eq:`: `bot/handlers/admin_recipes.py:1658`
- `recadm:er:`: `bot/handlers/admin_recipes.py:1731`
- `recadm:es:`: `bot/handlers/admin_recipes.py:1608`
- `recadm:et:`: `bot/handlers/admin_recipes.py:1760`
- `recadm:exp:`: `bot/handlers/admin_recipes.py:1291`
- `recadm:exv:`: `bot/handlers/admin_recipes.py:1624`
- `recadm:ingcat:`: `bot/handlers/admin_recipes.py:765`
- `recadm:ingpick:`: `bot/handlers/admin_recipes.py:795`
- `recadm:kind:`: `bot/handlers/admin_recipes.py:704`
- `recadm:lvl:`: `bot/handlers/admin_recipes.py:1311`
- `recadm:newrar:`: `bot/handlers/admin_recipes.py:1254`
- `recadm:open:`: `bot/handlers/admin_recipes.py:671`
- `recadm:page:`: `bot/handlers/admin_recipes.py:660`
- `recadm:rar:`: `bot/handlers/admin_recipes.py:1356`
- `recadm:rescat:`: `bot/handlers/admin_recipes.py:913`
- `recadm:respick:`: `bot/handlers/admin_recipes.py:935`
- `recadm:rxv:`: `bot/handlers/admin_recipes.py:1673`
- `rep:nav:`: `bot/handlers/admin.py:5780`
- `rep_fix:`: `bot/handlers/admin.py:5517`
- `rep_no:`: `bot/handlers/admin.py:5707`
- `rep_ok:`: `bot/handlers/admin.py:5634`
- `rep_rej_del:`: `bot/handlers/admin.py:5235`
- `rep_rej_del_ok:`: `bot/handlers/admin.py:5263`
- `rep_rej_list:`: `bot/handlers/admin.py:5186`
- `rep_rej_view:`: `bot/handlers/admin.py:5199`
- `report:my:`: `bot/handlers/reports.py:399`
- `report:view:`: `bot/handlers/reports.py:411`
- `resv:bait:\d+$`: `bot/handlers/dungeon.py:2154`
- `resv:bait:set:\d+:[a-z]+$`: `bot/handlers/dungeon.py:2195`
- `resv:cast:\d+$`: `bot/handlers/dungeon.py:2214`
- `resv:deeper:\d+$`: `bot/handlers/dungeon.py:2456`
- `resv:enter:\d+$`: `bot/handlers/dungeon.py:2116`
- `resv:eq:\d+$`: `bot/handlers/dungeon.py:2489`
- `resv:eqclear:[a-z0-9_]+:\d+$`: `bot/handlers/dungeon.py:2591`
- `resv:eqset:[a-z0-9_]+:\d+:\d+$`: `bot/handlers/dungeon.py:2568`
- `resv:eqslot:[a-z0-9_]+:\d+$`: `bot/handlers/dungeon.py:2522`
- `resv:menu:\d+$`: `bot/handlers/dungeon.py:2140`
- `roldo:`: `bot/handlers/admin.py:3397`
- `role:`: `bot/handlers/admin.py:3484`
- `rolop:`: `bot/handlers/admin.py:3435`
- `rolrev:`: `bot/handlers/admin.py:3366`
- `s:`: `bot/handlers/park.py:584`; `bot/handlers/park.py:626`
- `shop_del:cat:`: `bot/handlers/admin.py:2037`
- `shop_edit:cat:`: `bot/handlers/admin.py:2022`
- `shopcat:[^:]+$`: `bot/handlers/shop.py:296`
- `shopcat:[^:]+:\d+$`: `bot/handlers/shop.py:407`
- `shopitem:`: `bot/handlers/shop.py:420`
- `snow:pick:`: `bot/handlers/snow.py:129`
- `snow:rating(:\d+)?$`: `bot/handlers/snow.py:289`
- `st_del:`: `bot/handlers/admin.py:3779`
- `st_key:`: `bot/handlers/admin.py:6194`
- `st_op:`: `bot/handlers/admin.py:6161`
- `st_pick:`: `bot/handlers/admin.py:4064`
- `st_rev:`: `bot/handlers/admin.py:3994`
- `storage:auto:`: `bot/handlers/admin.py:1242`
- `storage:auto_target:`: `bot/handlers/admin.py:1283`
- `storage:auto_toggle:`: `bot/handlers/admin.py:1258`
- `storage:cat:`: `bot/handlers/admin.py:1054`
- `storage:item:`: `bot/handlers/admin.py:1105`
- `storage:purge:`: `bot/handlers/admin.py:1395`
- `storage:restock:`: `bot/handlers/admin.py:1330`
- `storage:shoplim:`: `bot/handlers/admin.py:1196`
- `toggle:`: `bot/handlers/admin.py:9605`
- `vote:cast:`: `bot/handlers/polls.py:163`
- `vote:close:`: `bot/handlers/polls.py:287`
- `vote:close_confirm:`: `bot/handlers/polls.py:310`
- `vote:results:`: `bot/handlers/polls.py:185`
- `vote:show:`: `bot/handlers/polls.py:109`
- `wall:archpage:\d+$`: `bot/handlers/wall.py:341`
- `wall:archread:\d+(?::\d+)?$`: `bot/handlers/wall.py:360`
- `wall:delete:\d+$`: `bot/handlers/wall.py:227`
- `wall:page:\d+$`: `bot/handlers/wall.py:159`
- `weff:`: `bot/handlers/admin.py:1666`
- `wing_set:`: `bot/handlers/admin.py:897`
- `Испорченн`: `bot/handlers/dungeon.py:1946`
- `⛔`: `bot/handlers/wall.py:179`

## 4. ⚠️ Возможные конфликты

- Дублей точных `F.data ==` фильтров не найдено.

**Префиксный фильтр перекрывает точный ключ** (проверь порядок регистрации):

- `startswith("field:")` ⇄ `== "field:weapon_effect"`
- `startswith("field:")` ⇄ `== "field:photo"`
- `startswith("field:")` ⇄ `== "field:drink"`
- `startswith("field:")` ⇄ `== "field:market_ok"`
- `startswith("field:")` ⇄ `== "field:loot_only"`
- `startswith("fin:")` ⇄ `== "fin:manual"`

