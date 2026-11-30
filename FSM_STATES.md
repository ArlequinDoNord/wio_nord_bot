# Карта FSM-состояний и callback-неймспейсов N.O.R.D.

> **Сгенерировано** `tools/export_states.py`. Не редактировать вручную —
> правь код и перегенерируй: `.venv\Scripts\python.exe tools/export_states.py`.
>
> Назначение: единый обзор всех `StatesGroup`, где они ставятся и где ловятся,
> а также реестр `callback_data` — чтобы не допускать конфликтов меню/хендлеров.

Всего классов состояний: **61**; полей-состояний: **261**; уникальных `callback_data`: **301**.

## 1. Классы состояний по модулям

### `AdminAddItem` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `name` | `bot/handlers/admin.py:1441` `shop_admin_add`<br>`bot/handlers/admin.py:7151` `enemy_drop_new_item` | `bot/handlers/admin.py:1449` `add_item_name` |
| `desc` | `bot/handlers/admin.py:1451` `add_item_name` | `bot/handlers/admin.py:1457` `add_item_desc` |
| `price` | `bot/handlers/admin.py:1460` `add_item_desc` | `bot/handlers/admin.py:1466` `add_item_price` |
| `sell_price` | `bot/handlers/admin.py:1476` `add_item_price` | `bot/handlers/admin.py:1482` `add_item_sell_price` |
| `rarity` | `bot/handlers/admin.py:1494` `add_item_sell_price` | — |
| `category` | `bot/handlers/admin.py:1503` `add_item_rarity` | — |
| `drink` | `bot/handlers/admin.py:1526` `add_item_category` | — |
| `plant_name` | `bot/handlers/admin.py:1515` `add_item_category` | `bot/handlers/admin.py:1551` `add_item_plant_name` |
| `stock` | `bot/handlers/admin.py:1535` `add_item_category`<br>`bot/handlers/admin.py:1545` `add_item_drink_choice`<br>`bot/handlers/admin.py:1554` `add_item_plant_name` | `bot/handlers/admin.py:1560` `add_item_stock` |
| `stats` | `bot/handlers/admin.py:1574` `add_item_stock`<br>`bot/handlers/admin.py:1579` `add_item_stock` | `bot/handlers/admin.py:1587` `add_item_stats`<br>`bot/handlers/admin.py:1627` `add_item_stats_bad` |
| `equip_slot` | `bot/handlers/admin.py:1604` `add_item_stats` | — |
| `weapon_effect` | `bot/handlers/admin.py:1592` `add_item_stats` | — |
| `weapon_effect_chance` | `bot/handlers/admin.py:1640` `add_item_weapon_effect_cb` | `bot/handlers/admin.py:1649` `add_item_weapon_effect_chance` |
| `weapon_effect_dmg` | `bot/handlers/admin.py:1661` `add_item_weapon_effect_chance` | `bot/handlers/admin.py:1673` `add_item_weapon_effect_dmg` |
| `producer` | `bot/handlers/admin.py:1688` `_go_add_item_producer` | — |
| `producer_user` | `bot/handlers/admin.py:1703` `add_item_producer` | `bot/handlers/admin.py:1715` `add_item_producer_user` |
| `market` | `bot/handlers/admin.py:1726` `_go_add_item_market` | — |
| `loot` | `bot/handlers/admin.py:1748` `_go_add_item_loot` | — |
| `status` | `bot/handlers/admin.py:1776` `_go_add_item_status` | — |
| `photo` | `bot/handlers/admin.py:1795` `add_item_status_cb` | `bot/handlers/admin.py:1803` `add_item_photo` |

### `AdminSaleTax` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `percent` | `bot/handlers/admin.py:2703` `admin_saletax_view` | `bot/handlers/admin.py:2717` `admin_saletax_set` |

### `AdminSpecialCode` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `code` | `bot/handlers/admin.py:2745` `admin_special_code_view` | `bot/handlers/admin.py:2760` `admin_special_code_set` |

### `AdminEditItem` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `item_id` | — | — |
| `field` | `bot/handlers/admin.py:2031` `edit_item_pick` | — |
| `value` | `bot/handlers/admin.py:2350` `edit_item_field` | `bot/handlers/admin.py:2361` `edit_item_value` |
| `photo` | `bot/handlers/admin.py:2120` `edit_item_field_photo` | `bot/handlers/admin.py:2183` `edit_item_photo` |

### `AdminFinance` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:2786` `finance_manual`<br>`bot/handlers/admin.py:2808` `finance_pick` | `bot/handlers/admin.py:3193` `finance_target` |
| `currency` | — | — |
| `amount` | `bot/handlers/admin.py:501` `pickuser_cb`<br>`bot/handlers/admin.py:2878` `finance_pick_user`<br>`bot/handlers/admin.py:3200` `finance_target` | `bot/handlers/admin.py:3208` `finance_amount` |

### `AdminTreasury` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `amount` | `bot/handlers/admin.py:2610` `treasury_give` | `bot/handlers/admin.py:2620` `treasury_amount` |
| `target` | `bot/handlers/admin.py:2636` `treasury_amount` | `bot/handlers/admin.py:2642` `treasury_target_manual` |

### `AdminStorageRestock` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `amount` | `bot/handlers/admin.py:1303` `storage_restock` | `bot/handlers/admin.py:1317` `storage_restock_amount` |

### `AdminRestockAuto` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:1232` `storage_auto_toggle`<br>`bot/handlers/admin.py:1255` `storage_auto_target` | `bot/handlers/admin.py:1263` `storage_auto_target_value` |

### `AdminShopLimit` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `value` | `bot/handlers/admin.py:1168` `storage_shop_limit_ask` | `bot/handlers/admin.py:1177` `storage_shop_limit_value` |

### `AdminStorageDelete` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `confirm` | `bot/handlers/admin.py:1375` `storage_purge` | `bot/handlers/admin.py:1389` `storage_purge_confirm` |

### `AdminTax` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `percent` | `bot/handlers/admin.py:2666` `admin_tax_view` | `bot/handlers/admin.py:2678` `admin_tax_set` |

### `AdminReportAutoApprove` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `value` | `bot/handlers/admin.py:5025` `report_auto_approve_edit_cb` | `bot/handlers/admin.py:5038` `report_auto_approve_edit_value` |

### `AdminReportPayCap` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `value` | `bot/handlers/admin.py:5064` `report_pay_cap_edit_cb` | `bot/handlers/admin.py:5079` `report_pay_cap_edit_value` |

### `AdminReportFix` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `daily` | `bot/handlers/admin.py:5265` `report_fix_start` | `bot/handlers/admin.py:5278` `report_fix_daily` |
| `total` | `bot/handlers/admin.py:5292` `report_fix_daily` | `bot/handlers/admin.py:5306` `report_fix_total` |

### `AdminReportReject` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `reason` | `bot/handlers/admin.py:5448` `report_reject` | `bot/handlers/admin.py:5456` `report_reject_reason` |

### `AdminRoles` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:3286` `admin_roles` | `bot/handlers/admin.py:3295` `roles_target` |
| `action` | `bot/handlers/admin.py:504` `pickuser_cb`<br>`bot/handlers/admin.py:3301` `roles_target` | — |
| `role` | `bot/handlers/admin.py:3319` `roles_action` | — |

### `AdminStatuses` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `name` | `bot/handlers/admin.py:3570` `status_create_start` | `bot/handlers/admin.py:3578` `status_create_name` |
| `tag` | `bot/handlers/admin.py:3580` `status_create_name` | `bot/handlers/admin.py:3589` `status_create_tag` |
| `level` | `bot/handlers/admin.py:3596` `status_create_tag` | `bot/handlers/admin.py:3606` `status_create_level` |
| `desc` | `bot/handlers/admin.py:3617` `status_create_level` | `bot/handlers/admin.py:3622` `status_create_desc` |
| `target` | `bot/handlers/admin.py:3846` `status_grant_target`<br>`bot/handlers/admin.py:3915` `status_revoke_target` | `bot/handlers/admin.py:3856` `status_grant_target_msg` |
| `grant_action` | — | — |
| `status_pick` | `bot/handlers/admin.py:527` `pickuser_cb`<br>`bot/handlers/admin.py:536` `pickuser_cb`<br>`bot/handlers/admin.py:3867` `status_grant_target_msg`<br>`bot/handlers/admin.py:3999` `status_grant_more` | — |
| `item_pick` | — | — |
| `item_status` | — | — |

### `AdminAwards` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `name` | `bot/handlers/admin.py:4088` `award_create_start` | `bot/handlers/admin.py:4149` `award_create_name` |
| `desc` | `bot/handlers/admin.py:4155` `award_create_name` | `bot/handlers/admin.py:4163` `award_create_desc` |
| `emoji` | `bot/handlers/admin.py:4166` `award_create_desc` | `bot/handlers/admin.py:4174` `award_create_emoji` |
| `image` | `bot/handlers/admin.py:4178` `award_create_emoji` | `bot/handlers/admin.py:4186` `award_create_image` |
| `bonus` | `bot/handlers/admin.py:4140` `_award_ask_bonus` | `bot/handlers/admin.py:4199` `award_create_bonus` |
| `preview` | `bot/handlers/admin.py:4125` `_award_ask_bonus` | — |
| `target` | `bot/handlers/admin.py:4626` `award_grant_target` | `bot/handlers/admin.py:4632` `award_grant_target_msg` |
| `award_pick` | `bot/handlers/admin.py:4707` `award_revoke_pick_user` | — |
| `comment` | `bot/handlers/admin.py:4650` `award_grant_pick` | `bot/handlers/admin.py:4667` `award_grant_comment` |
| `edit_value` | `bot/handlers/admin.py:4488` `award_edit_field_pick` | `bot/handlers/admin.py:4512` `award_edit_value` |

### `AdminFishing` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `water` | — | — |
| `wf_id` | — | — |
| `value` | `bot/handlers/admin.py:7719` `admin_fishing_junk_field_pick`<br>`bot/handlers/admin.py:8293` `admin_fishing_field_pick` | `bot/handlers/admin.py:8320` `admin_fishing_value` |
| `c_name` | `bot/handlers/admin.py:8130` `admin_fishing_new` | `bot/handlers/admin.py:8139` `admin_fishing_new_name` |
| `c_desc` | `bot/handlers/admin.py:8149` `admin_fishing_new_name` | `bot/handlers/admin.py:8155` `admin_fishing_new_desc` |
| `c_sell_price` | `bot/handlers/admin.py:8158` `admin_fishing_new_desc` | `bot/handlers/admin.py:8164` `admin_fishing_new_sell_price` |
| `c_day_weight` | `bot/handlers/admin.py:8172` `admin_fishing_new_sell_price` | `bot/handlers/admin.py:8180` `admin_fishing_new_day_weight` |
| `c_night_weight` | `bot/handlers/admin.py:8188` `admin_fishing_new_day_weight` | `bot/handlers/admin.py:8196` `admin_fishing_new_night_weight` |
| `c_photo` | `bot/handlers/admin.py:8228` `admin_fishing_new_super` | `bot/handlers/admin.py:8236` `admin_fishing_new_photo` |
| `c_super_rare` | `bot/handlers/admin.py:8204` `admin_fishing_new_night_weight` | — |
| `j_name` | `bot/handlers/admin.py:7834` `admin_fishing_junk_new` | `bot/handlers/admin.py:7842` `admin_fishing_junk_new_name` |
| `j_sell` | `bot/handlers/admin.py:7848` `admin_fishing_junk_new_name` | `bot/handlers/admin.py:7854` `admin_fishing_junk_new_sell` |
| `j_chance` | `bot/handlers/admin.py:7860` `admin_fishing_junk_new_sell` | `bot/handlers/admin.py:7866` `admin_fishing_junk_new_chance` |
| `j_photo` | `bot/handlers/admin.py:7872` `admin_fishing_junk_new_chance` | `bot/handlers/admin.py:7879` `admin_fishing_junk_new_photo` |

### `AdminForest` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `f_id` | — | — |
| `field` | — | — |
| `value` | `bot/handlers/admin.py:8877` `admin_forest_field_pick` | `bot/handlers/admin.py:8903` `admin_forest_value` |
| `c_name` | `bot/handlers/admin.py:8959` `admin_forest_new` | `bot/handlers/admin.py:8968` `admin_forest_new_name` |
| `c_desc` | `bot/handlers/admin.py:8978` `admin_forest_new_name` | `bot/handlers/admin.py:8984` `admin_forest_new_desc` |
| `c_sell_price` | `bot/handlers/admin.py:8987` `admin_forest_new_desc` | `bot/handlers/admin.py:8993` `admin_forest_new_sell_price` |
| `c_chance` | `bot/handlers/admin.py:9000` `admin_forest_new_sell_price` | `bot/handlers/admin.py:9009` `admin_forest_new_chance` |
| `c_kind` | `bot/handlers/admin.py:9017` `admin_forest_new_chance` | — |
| `c_photo` | `bot/handlers/admin.py:9040` `admin_forest_new_kind` | `bot/handlers/admin.py:9048` `admin_forest_new_photo` |
| `zone_value` | `bot/handlers/admin.py:8557` `admin_forest_zone_chance`<br>`bot/handlers/admin.py:8632` `admin_forest_zone_set_pick`<br>`bot/handlers/admin.py:8645` `admin_forest_limit_set` | `bot/handlers/admin.py:8652` `admin_forest_zone_value` |

### `AdminEnemy` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `field` | `bot/handlers/admin.py:10589` `admin_enemies_field_pick` | `bot/handlers/admin.py:10595` `admin_enemies_field_value` |
| `photo` | `bot/handlers/admin.py:10646` `admin_enemies_photo_pick` | `bot/handlers/admin.py:10652` `admin_enemies_photo_value` |
| `onhit_value` | `bot/handlers/admin.py:6948` `source_enemy_effect_toggle` | `bot/handlers/admin.py:6954` `source_enemy_onhit_value` |
| `drop_chance` | `bot/handlers/admin.py:10806` `admin_enemies_drop_edit_chance`<br>`bot/handlers/admin.py:10880` `admin_enemies_drop_add_pick` | `bot/handlers/admin.py:10886` `admin_enemies_drop_chance_value` |
| `drop_qty` | `bot/handlers/admin.py:10819` `admin_enemies_drop_edit_qty`<br>`bot/handlers/admin.py:10907` `admin_enemies_drop_chance_value` | `bot/handlers/admin.py:10913` `admin_enemies_drop_qty_value` |
| `c_name` | `bot/handlers/admin.py:10952` `admin_enemies_new` | `bot/handlers/admin.py:10957` `admin_enemies_new_name` |
| `c_hp` | `bot/handlers/admin.py:10963` `admin_enemies_new_name` | `bot/handlers/admin.py:10968` `admin_enemies_new_hp` |
| `c_dmg` | `bot/handlers/admin.py:10974` `admin_enemies_new_hp` | `bot/handlers/admin.py:10979` `admin_enemies_new_dmg` |
| `c_dodge` | `bot/handlers/admin.py:10992` `admin_enemies_new_dmg` | `bot/handlers/admin.py:10997` `admin_enemies_new_dodge` |
| `c_chance` | `bot/handlers/admin.py:11003` `admin_enemies_new_dodge` | `bot/handlers/admin.py:11009` `admin_enemies_new_chance` |
| `c_loss_ap` | `bot/handlers/admin.py:11015` `admin_enemies_new_chance` | `bot/handlers/admin.py:11021` `admin_enemies_new_done` |

### `AdminCallsign` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:817` `admin_callsign_start` | `bot/handlers/admin.py:838` `admin_callsign_target_msg` |
| `value` | `bot/handlers/admin.py:594` `pickuser_cb`<br>`bot/handlers/admin.py:848` `admin_callsign_target_msg` | `bot/handlers/admin.py:859` `admin_callsign_value_msg` |

### `AdminWing` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:830` `admin_wing_start` | — |
| `value` | `bot/handlers/admin.py:605` `pickuser_cb` | — |

### `AdminStates` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:5859` `admin_states_menu` | `bot/handlers/admin.py:5868` `admin_states_target_text` |
| `action` | `bot/handlers/admin.py:566` `pickuser_cb`<br>`bot/handlers/admin.py:5874` `admin_states_target_text` | — |
| `state_key` | `bot/handlers/admin.py:5903` `admin_states_op` | — |
| `minutes` | `bot/handlers/admin.py:5928` `admin_states_key` | `bot/handlers/admin.py:5937` `admin_states_minutes`<br>`bot/handlers/admin.py:5958` `admin_states_minutes_bad` |

### `AdminPlayerLog` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:803` `admin_player_log_start` | `bot/handlers/admin.py:666` `admin_player_log_manual_msg` |

### `AdminSalary` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `amount` | `bot/handlers/admin.py:579` `pickuser_cb` | `bot/handlers/admin.py:6058` `admin_salary_amount` |

### `AdminLocation` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `action` | — | — |
| `target_id` | — | — |
| `key` | `bot/handlers/admin.py:9103` `loc_create` | `bot/handlers/admin.py:9367` `loc_step_key` |
| `name` | `bot/handlers/admin.py:9373` `loc_step_key` | `bot/handlers/admin.py:9378` `loc_step_name` |
| `set_name` | `bot/handlers/admin.py:9394` `loc_set_name` | `bot/handlers/admin.py:9405` `loc_step_set_name` |
| `description` | `bot/handlers/admin.py:9380` `loc_step_name`<br>`bot/handlers/admin.py:9419` `loc_step_set_name`<br>`bot/handlers/admin.py:9433` `loc_set_desc` | `bot/handlers/admin.py:9644` `loc_step_desc` |
| `mode` | `bot/handlers/admin.py:9199` `loc_set_mode`<br>`bot/handlers/admin.py:9655` `loc_step_desc` | `bot/handlers/admin.py:9212` `loc_mode_chosen` |
| `req_status` | `bot/handlers/admin.py:9225` `loc_mode_chosen`<br>`bot/handlers/admin.py:9234` `loc_mode_chosen`<br>`bot/handlers/admin.py:9243` `loc_set_status` | `bot/handlers/admin.py:9248` `loc_req_status_chosen` |
| `blocking` | `bot/handlers/admin.py:9231` `loc_mode_chosen`<br>`bot/handlers/admin.py:9262` `loc_req_status_chosen`<br>`bot/handlers/admin.py:9278` `loc_set_blocking` | `bot/handlers/admin.py:9283` `loc_blocking_chosen` |
| `preview` | `bot/handlers/admin.py:9681` `loc_glade_set`<br>`bot/handlers/admin.py:9852` `loc_fire_set`<br>`bot/handlers/admin.py:9900` `loc_clearing_set`<br>`bot/handlers/admin.py:9952` `loc_logging_set`<br>`bot/handlers/admin.py:10003` `loc_mine_set`<br>`bot/handlers/admin.py:10054` `loc_storage_set`<br>`bot/handlers/admin.py:10103` `loc_photo_set`<br>`bot/handlers/admin.py:10141` `loc_season_photo_set` | `bot/handlers/admin.py:10183` `loc_step_photo` |

### `AdminCityPhoto` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `photo` | `bot/handlers/admin.py:9713` `loc_city_fire` | `bot/handlers/admin.py:9817` `loc_city_fire_save` |

### `AdminCitySlotPhoto` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `photo` | `bot/handlers/admin.py:9783` `loc_city_slot` | `bot/handlers/admin.py:9793` `loc_city_slot_save` |

### `AdminDungeon` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target_id` | — | — |
| `photo_tod` | `bot/handlers/admin.py:6221` `dungeon_photo_set` | `bot/handlers/admin.py:6257` `dungeon_step_photo` |
| `enemy_id` | — | — |
| `enemy_field` | — | — |
| `enemy_value` | `bot/handlers/admin.py:6499` `dungeon_enemy_field_pick` | `bot/handlers/admin.py:6525` `dungeon_enemy_value` |
| `onhit_value` | `bot/handlers/admin.py:6872` `dungeon_enemy_effect_toggle` | `bot/handlers/admin.py:6878` `dungeon_enemy_onhit_value` |
| `drop_chance` | `bot/handlers/admin.py:1847` `add_item_photo`<br>`bot/handlers/admin.py:7128` `enemy_drop_pick_item`<br>`bot/handlers/admin.py:7211` `enemy_drop_set_chance` | `bot/handlers/admin.py:7533` `enemy_drop_chance_value` |
| `drop_qty` | `bot/handlers/admin.py:7234` `enemy_drop_set_qty`<br>`bot/handlers/admin.py:7542` `enemy_drop_chance_value` | `bot/handlers/admin.py:7548` `enemy_drop_qty_value` |
| `drop_item_photo` | `bot/handlers/admin.py:7279` `enemy_drop_item_photo` | `bot/handlers/admin.py:7288` `enemy_drop_item_photo_value` |
| `drop_item_desc` | `bot/handlers/admin.py:7333` `enemy_drop_item_desc` | `bot/handlers/admin.py:7342` `enemy_drop_item_desc_value` |
| `drop_item_field` | — | — |
| `drop_item_value` | `bot/handlers/admin.py:7431` `enemy_drop_item_stat_pick` | `bot/handlers/admin.py:7442` `enemy_drop_item_stat_value` |
| `pending_enemy_id` | — | — |

### `AdminFine` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `user_id` | `bot/handlers/admin.py:2927` `fines_new` | `bot/handlers/admin.py:2933` `fines_new_user` |
| `amount` | `bot/handlers/admin.py:520` `pickuser_cb`<br>`bot/handlers/admin.py:2949` `fines_new_user` | `bot/handlers/admin.py:2954` `fines_new_amount` |
| `reason` | `bot/handlers/admin.py:2961` `fines_new_amount` | `bot/handlers/admin.py:2966` `fines_new_reason` |

### `BerryAdmin` — `bot/handlers/admin_berries.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `chance` | `bot/handlers/admin_berries.py:89` `berry_chance` | `bot/handlers/admin_berries.py:96` `berry_chance_msg` |
| `c_name` | `bot/handlers/admin_berries.py:157` `berry_new` | `bot/handlers/admin_berries.py:163` `berry_new_name` |
| `c_sell` | `bot/handlers/admin_berries.py:169` `berry_new_name` | `bot/handlers/admin_berries.py:175` `berry_new_sell` |
| `c_chance` | `bot/handlers/admin_berries.py:181` `berry_new_sell` | `bot/handlers/admin_berries.py:186` `berry_new_chance` |

### `ClanPhotosAdmin` — `bot/handlers/admin_clanphotos.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `wait_exp_photo` | `bot/handlers/admin_clanphotos.py:136` `clanph_exp_cb` | `bot/handlers/admin_clanphotos.py:148` `clanph_exp_photo_save` |
| `wait_building_photo` | `bot/handlers/admin_clanphotos.py:341` `clanph_bset_cb` | `bot/handlers/admin_clanphotos.py:349` `clanph_building_photo_save` |
| `wait_construction_photo` | `bot/handlers/admin_clanphotos.py:180` `clanph_construction_cb` | `bot/handlers/admin_clanphotos.py:191` `clanph_construction_photo_save` |

### `FirePhotosAdmin` — `bot/handlers/admin_firephotos.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `wait_photo` | `bot/handlers/admin_firephotos.py:92` `fire_photo_pick_cb` | `bot/handlers/admin_firephotos.py:104` `fire_photo_save` |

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
| `wait_building_photo` | `bot/handlers/clan_hall.py:2193` `clan_hall_admphoto_cb` | `bot/handlers/clan_hall.py:2231` `clan_hall_admphoto_save` |
| `wait_construction_photo` | `bot/handlers/clan_hall.py:2224` `clan_hall_admconstphoto_cb` | `bot/handlers/clan_hall.py:2253` `clan_hall_admconstphoto_save` |
| `wait_expansion_photo` | `bot/handlers/clan_hall.py:2277` `clan_hall_admexphoto_cb` | `bot/handlers/clan_hall.py:2289` `clan_hall_admexphoto_save` |

### `ClansCreate` — `bot/handlers/clans.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `kind` | — | — |
| `wait_name` | `bot/handlers/clans.py:728` `clan_create_start` | `bot/handlers/clans.py:736` `clan_create_name` |
| `wait_desc` | `bot/handlers/clans.py:743` `clan_create_name` | `bot/handlers/clans.py:751` `clan_create_desc` |
| `wait_photo` | `bot/handlers/clans.py:761` `clan_create_desc` | `bot/handlers/clans.py:805` `clan_create_photo`<br>`bot/handlers/clans.py:812` `clan_create_photo_hint` |

### `ClansEdit` — `bot/handlers/clans.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `field` | — | — |
| `wait_value` | `bot/handlers/clans.py:876` `clan_edit_field_cb` | `bot/handlers/clans.py:882` `clan_edit_finish_photo`<br>`bot/handlers/clans.py:896` `clan_edit_finish_text` |

### `ClansMessage` — `bot/handlers/clans.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `wait_text` | `bot/handlers/clans.py:933` `clan_msg_start` | `bot/handlers/clans.py:941` `clan_msg_send` |

### `DungeonFSM` — `bot/handlers/dungeon.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `in_dungeon` | `bot/handlers/dungeon.py:892` `contract_enter_confirm`<br>`bot/handlers/dungeon.py:963` `post_captain_menu`<br>`bot/handlers/dungeon.py:2358` `resv_deeper` | — |
| `in_combat` | — | — |
| `in_boss` | `bot/handlers/dungeon.py:1995` `show_boss` | — |
| `confirm_enter` | `bot/handlers/dungeon.py:827` `contract_enter` | — |
| `in_reservoir` | `bot/handlers/dungeon.py:2017` `resv_enter`<br>`bot/handlers/dungeon.py:2032` `resv_menu`<br>`bot/handlers/dungeon.py:2092` `resv_bait_set` | — |

### `HqOrder` — `bot/handlers/hq.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/hq.py:178` `hq_order_start`<br>`bot/handlers/hq.py:729` `hq_wingcmd_send_cb` | `bot/handlers/hq.py:187` `hq_order_text` |

### `HqWingCreate` — `bot/handlers/hq.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `num` | `bot/handlers/hq.py:1082` `hq_wing_add_start` | `bot/handlers/hq.py:1091` `hq_wing_add_num` |
| `abbr` | `bot/handlers/hq.py:1100` `hq_wing_add_num` | `bot/handlers/hq.py:1110` `hq_wing_add_abbr` |
| `name` | `bot/handlers/hq.py:1119` `hq_wing_add_abbr` | `bot/handlers/hq.py:1127` `hq_wing_add_name` |
| `callsign` | `bot/handlers/hq.py:1136` `hq_wing_add_name` | `bot/handlers/hq.py:1144` `hq_wing_add_callsign` |
| `emoji` | `bot/handlers/hq.py:1152` `hq_wing_add_callsign` | `bot/handlers/hq.py:1160` `hq_wing_add_emoji` |

### `HqWingEdit` — `bot/handlers/hq.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `field` | — | — |
| `value` | `bot/handlers/hq.py:1206` `hq_wing_edit_cb` | `bot/handlers/hq.py:1216` `hq_wing_edit_value` |

### `TransferItem` — `bot/handlers/inventory.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/inventory.py:1775` `inv_transfer_start` | `bot/handlers/inventory.py:1784` `inv_transfer_target` |
| `amount` | `bot/handlers/inventory.py:1791` `inv_transfer_target` | `bot/handlers/inventory.py:1799` `inv_transfer_amount` |
| `message` | `bot/handlers/inventory.py:1831` `inv_transfer_amount` | `bot/handlers/inventory.py:1840` `inv_transfer_message` |

### `KgbPassport` — `bot/handlers/kgb.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `photo` | `bot/handlers/kgb.py:317` `kgb_issue_target` | `bot/handlers/kgb.py:322` `kgb_photo_step`<br>`bot/handlers/kgb.py:332` `kgb_photo_wrong`<br>`bot/handlers/kgb.py:337` `kgb_photo_skip` |
| `series` | — | `bot/handlers/kgb.py:361` `kgb_text_step` |
| `number` | `bot/handlers/kgb.py:408` `kgb_confirm` | `bot/handlers/kgb.py:361` `kgb_text_step` |
| `full_name` | — | `bot/handlers/kgb.py:361` `kgb_text_step` |
| `position` | — | `bot/handlers/kgb.py:361` `kgb_text_step` |
| `rank` | — | `bot/handlers/kgb.py:361` `kgb_text_step` |
| `sex` | — | `bot/handlers/kgb.py:348` `kgb_sex_wrong`<br>`bot/handlers/kgb.py:383` `kgb_sex_step` |
| `marital` | — | `bot/handlers/kgb.py:361` `kgb_text_step` |
| `birth` | — | `bot/handlers/kgb.py:361` `kgb_text_step` |
| `issue` | — | `bot/handlers/kgb.py:361` `kgb_text_step` |
| `marks` | — | `bot/handlers/kgb.py:361` `kgb_text_step` |
| `confirm` | `bot/handlers/kgb.py:137` `_preview` | `bot/handlers/kgb.py:396` `kgb_confirm` |

### `KvpFSM` — `bot/handlers/kvp.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `in_course` | `bot/handlers/kvp.py:293` `kvp_start`<br>`bot/handlers/kvp.py:317` `kvp_resume` | — |

### `AdminAddBook` — `bot/handlers/library.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `section` | `bot/handlers/library.py:293` `book_add_section` | — |
| `title` | `bot/handlers/library.py:302` `book_section` | `bot/handlers/library.py:307` `book_title` |
| `author` | `bot/handlers/library.py:309` `book_title` | `bot/handlers/library.py:314` `book_author` |
| `description` | `bot/handlers/library.py:317` `book_author` | `bot/handlers/library.py:322` `book_description` |
| `cover` | `bot/handlers/library.py:324` `book_description` | `bot/handlers/library.py:333` `book_cover` |
| `content` | `bot/handlers/library.py:343` `book_cover` | `bot/handlers/library.py:351` `book_content` |

### `ContractNew` — `bot/handlers/market_contracts.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `qty` | `bot/handlers/market_contracts.py:212` `contract_pick` | `bot/handlers/market_contracts.py:219` `contract_qty` |
| `price` | `bot/handlers/market_contracts.py:229` `contract_qty` | `bot/handlers/market_contracts.py:237` `contract_price` |
| `confirm` | `bot/handlers/market_contracts.py:246` `contract_price` | `bot/handlers/market_contracts.py:260` `contract_confirm` |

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
| `name` | `bot/handlers/park.py:294` `statue_add_start` | `bot/handlers/park.py:299` `statue_name` |
| `description` | `bot/handlers/park.py:301` `statue_name` | `bot/handlers/park.py:306` `statue_description` |
| `image_dawn` | `bot/handlers/park.py:340` `statue_img_day` | `bot/handlers/park.py:345` `statue_img_dawn` |
| `image_day` | `bot/handlers/park.py:308` `statue_description` | `bot/handlers/park.py:337` `statue_img_day` |
| `image_sunset` | `bot/handlers/park.py:348` `statue_img_dawn` | `bot/handlers/park.py:353` `statue_img_sunset` |
| `image_night` | `bot/handlers/park.py:356` `statue_img_sunset` | `bot/handlers/park.py:361` `statue_img_night` |

### `AdminStatueEdit` — `bot/handlers/park.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `field` | `bot/handlers/park.py:492` `statue_admin_edit_start`<br>`bot/handlers/park.py:557` `statue_admin_edit_value` | — |
| `value` | `bot/handlers/park.py:503` `statue_admin_edit_field` | `bot/handlers/park.py:532` `statue_admin_edit_value` |

### `PollCreate` — `bot/handlers/polls.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `question` | `bot/handlers/polls.py:235` `vote_create` | `bot/handlers/polls.py:247` `poll_question_handler` |
| `options` | `bot/handlers/polls.py:249` `poll_question_handler` | `bot/handlers/polls.py:256` `poll_options_handler` |

### `ProfileStates` — `bot/handlers/profile.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `waiting_photo` | `bot/handlers/profile.py:267` `set_photo` | `bot/handlers/profile.py:275` `process_photo` |
| `waiting_about` | `bot/handlers/profile.py:288` `edit_about` | `bot/handlers/profile.py:296` `process_about` |
| `waiting_callsign` | `bot/handlers/profile.py:805` `profile_callsign`<br>`bot/handlers/profile.py:817` `profile_callsign`<br>`bot/handlers/profile.py:936` `profile_callsign_buy` | `bot/handlers/profile.py:854` `profile_callsign_input` |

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
| `code` | `bot/handlers/shop.py:535` `_start_special_dept_buy` | `bot/handlers/shop.py:547` `special_dept_enter_code` |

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
| `aw:` | 7 | `aw:ach`, `aw:create`, `aw:delete`, `aw:edit`, `aw:grant`, `aw:list`, `aw:revoke` |
| `aw_comment:` | 1 | `aw_comment:skip` |
| `aw_confirm:` | 1 | `aw_confirm` |
| `aw_kind:` | 2 | `aw_kind:ach`, `aw_kind:reg` |
| `back:` | 2 | `back:main`, `back:to_main` |
| `bank:` | 4 | `bank:bl:add`, `bank:menu`, `bank:noop`, `bank:transfer_manual` |
| `booklet:` | 1 | `booklet:claim` |
| `cancel:` | 1 | `cancel` |
| `city:` | 6 | `city:clans`, `city:menu`, `city:pilots`, `city:pilots:list`, `city:quarter`, `city:vote` |
| `clanh:` | 1 | `clanh:noop` |
| `clanhph:` | 3 | `clanhph:buildings`, `clanhph:construction`, `clanhph:menu` |
| `clans:` | 4 | `clans:create_skip`, `clans:list:clan`, `clans:list:party`, `clans:noop` |
| `contracts:` | 1 | `contracts:list` |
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
| `loc:` | 24 | `loc:blocking:done`, `loc:blocking:none`, `loc:building_pick`, `loc:city_fire`, `loc:city_seasons`, `loc:clearing_set`, `loc:create`, `loc:edit_pick`, `loc:fire_set`, `loc:glade_set`, `loc:logging_set`, `loc:mine_set`, `loc:mode:all`, `loc:mode:exact`, `loc:mode:min`, `loc:photos`, `loc:photos:clear`, `loc:photos:clear_seasons`, `loc:set_blocking`, `loc:set_desc`, `loc:set_mode`, `loc:set_name`, `loc:set_status`, `loc:storage_set` |
| `logsite:` | 2 | `logsite:back`, `logsite:enter` |
| `lootonly:` | 2 | `lootonly:no`, `lootonly:yes` |
| `marketok:` | 2 | `marketok:no`, `marketok:yes` |
| `mkt:` | 4 | `mkt:confirm`, `mkt:contracts`, `mkt:mine`, `mkt:new` |
| `mvd:` | 2 | `mvd:archive:0`, `mvd:menu` |
| `news:` | 5 | `news:archive`, `news:no_photo`, `news:off`, `news:tab`, `news:write` |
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
| `salary:` | 2 | `salary:choose`, `salary:pay` |
| `shop:` | 1 | `shop:catalog` |
| `shop_admin:` | 2 | `shop_admin:add`, `shop_admin:edit` |
| `shopcat:` | 2 | `shopcat:license`, `shopcat:market` |
| `snow:` | 3 | `snow:make`, `snow:menu`, `snow:throw` |
| `st:` | 7 | `st:create`, `st:delete`, `st:grant`, `st:legioner`, `st:list`, `st:more`, `st:revoke` |
| `st_op:` | 2 | `st_op:clear`, `st_op:set` |
| `storage:` | 4 | `storage:cats`, `storage:create`, `storage:menu`, `storage:noop` |
| `treasury:` | 3 | `treasury:debts`, `treasury:give`, `treasury:stats` |
| `vote:` | 2 | `vote:close_cancel`, `vote:create` |
| `wall:` | 2 | `wall:archive`, `wall:write` |
| `wing_set:` | 1 | `wing_set:none` |

## 3. Фильтры хендлеров `F.data`

### Точное совпадение (`F.data == "..."`)

- `admin:awards`: `bot/handlers/admin.py:4005`
- `admin:callsign`: `bot/handlers/admin.py:811`
- `admin:del_photo`: `bot/handlers/admin.py:785`
- `admin:dungeons`: `bot/handlers/admin.py:6119`
- `admin:enemies`: `bot/handlers/admin.py:10395`
- `admin:finance`: `bot/handlers/admin.py:2429`
- `admin:fishing`: `bot/handlers/admin.py:7902`
- `admin:forest`: `bot/handlers/admin.py:8465`
- `admin:locations`: `bot/handlers/admin.py:6093`
- `admin:logs`: `bot/handlers/admin.py:5655`
- `admin:menu`: `bot/handlers/admin.py:775`
- `admin:player_log`: `bot/handlers/admin.py:797`
- `admin:ranks`: `bot/handlers/admin.py:5545`
- `admin:reports`: `bot/handlers/admin.py:4728`
- `admin:reports_done`: `bot/handlers/admin.py:4785`
- `admin:reports_pending`: `bot/handlers/admin.py:4737`
- `admin:reports_rejected`: `bot/handlers/admin.py:4829`
- `admin:roles`: `bot/handlers/admin.py:3276`
- `admin:salaries`: `bot/handlers/admin.py:5962`
- `admin:saletax`: `bot/handlers/admin.py:2696`
- `admin:shop`: `bot/handlers/admin.py:926`
- `admin:states`: `bot/handlers/admin.py:5853`
- `admin:statuses`: `bot/handlers/admin.py:3510`
- `admin:storage`: `bot/handlers/admin.py:1001`
- `admin:tax`: `bot/handlers/admin.py:2659`
- `admin:treasury`: `bot/handlers/admin.py:2472`
- `admin:wing`: `bot/handlers/admin.py:824`
- `aw:ach`: `bot/handlers/admin.py:4063`
- `aw:create`: `bot/handlers/admin.py:4081`
- `aw:delete`: `bot/handlers/admin.py:4251`
- `aw:edit`: `bot/handlers/admin.py:4441`
- `aw:grant`: `bot/handlers/admin.py:4623`
- `aw:list`: `bot/handlers/admin.py:4042`
- `aw:revoke`: `bot/handlers/admin.py:4704`
- `aw_comment:skip`: `bot/handlers/admin.py:4661`
- `aw_confirm`: `bot/handlers/admin.py:4219`
- `back:main`: `bot/handlers/admin.py:5828`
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
- `cancel`: `bot/handlers/admin.py:5836`
- `city:business`: `bot/handlers/locations.py:262`
- `city:clans`: `bot/handlers/clans.py:92`
- `city:countryside`: `bot/handlers/locations.py:282`
- `city:dungeon`: `bot/handlers/dungeon.py:897`
- `city:library`: `bot/handlers/library.py:82`
- `city:menu`: `bot/handlers/start.py:189`
- `city:pilots`: `bot/handlers/pilots.py:102`
- `city:pilots:list`: `bot/handlers/pilots.py:129`
- `city:quarter`: `bot/handlers/locations.py:244`
- `city:vote`: `bot/handlers/polls.py:70`
- `clanh:noop`: `bot/handlers/clan_hall.py:2602`
- `clanhph:construction`: `bot/handlers/admin_clanphotos.py:174`
- `clanhph:menu`: `bot/handlers/admin_clanphotos.py:116`
- `clans:create_skip`: `bot/handlers/clans.py:816`
- `clans:noop`: `bot/handlers/clans.py:602`
- `clanshopadm:menu`: `bot/handlers/admin_shop_clan.py:103`
- `contracts:list`: `bot/handlers/dungeon.py:726`
- `del_item:back`: `bot/handlers/admin.py:1923`
- `duel:card:buy`: `bot/handlers/duel.py:229`
- `duel:help`: `bot/handlers/duel.py:218`
- `duel:list`: `bot/handlers/duel.py:261`
- `duel:menu`: `bot/handlers/duel.py:212`
- `duel:top`: `bot/handlers/duel.py:281`
- `dungeon:exit`: `bot/handlers/dungeon.py:2493`
- `dungeon:exit:cancel`: `bot/handlers/dungeon.py:2574`
- `dungeon:exit:confirm`: `bot/handlers/dungeon.py:2536`
- `dungeon:photos`: `bot/handlers/admin.py:6202`
- `dungeon:photos:clear`: `bot/handlers/admin.py:6246`
- `enemy:fi`: `bot/handlers/admin.py:10433`
- `field:drink`: `bot/handlers/admin.py:2209`
- `field:loot_only`: `bot/handlers/admin.py:2273`
- `field:market_ok`: `bot/handlers/admin.py:2253`
- `field:photo`: `bot/handlers/admin.py:2115`
- `field:weapon_effect`: `bot/handlers/admin.py:2135`
- `fin:manual`: `bot/handlers/admin.py:2780`
- `fines:list`: `bot/handlers/admin.py:2990`
- `fines:menu`: `bot/handlers/admin.py:2909`
- `fines:new`: `bot/handlers/admin.py:2920`
- `finh:open`: `bot/handlers/admin.py:3119`
- `fireevent:enter`: `bot/handlers/fire_event.py:763`
- `fireevent:go`: `bot/handlers/fire_event.py:920`
- `fireevent:potioncancel`: `bot/handlers/fire_event.py:1348`
- `fireevent:shop`: `bot/handlers/fire_event.py:868`
- `fireevent:souvenir`: `bot/handlers/fire_event.py:794`
- `fireph:menu`: `bot/handlers/admin_firephotos.py:73`
- `fish:recover`: `bot/handlers/fishing.py:507`
- `forest:addlist`: `bot/handlers/admin.py:8798`
- `forest:new`: `bot/handlers/admin.py:8951`
- `forest:zset:sold_daily_limit`: `bot/handlers/admin.py:8637`
- `housing:menu`: `bot/handlers/housing.py:292`
- `housing:noop`: `bot/handlers/housing.py:865`
- `housing:pay_debt`: `bot/handlers/housing.py:340`
- `housing:pay_tax`: `bot/handlers/housing.py:331`
- `hq:farms`: `bot/handlers/hq.py:482`
- `hq:menu`: `bot/handlers/hq.py:151`
- `hq:noop`: `bot/handlers/hq.py:574`
- `hq:region_stats`: `bot/handlers/hq.py:521`
- `hq:region_stats_refresh`: `bot/handlers/hq.py:530`
- `hq:send`: `bot/handlers/hq.py:158`
- `hq:wing`: `bot/handlers/hq.py:238`
- `hq:wingadd`: `bot/handlers/hq.py:1076`
- `hq:wingcmd`: `bot/handlers/hq.py:582`
- `hq:wingcmd_send`: `bot/handlers/hq.py:718`
- `hq:wings`: `bot/handlers/hq.py:1046`
- `inventory:eq`: `bot/handlers/inventory.py:517`
- `inventory:list`: `bot/handlers/inventory.py:611`
- `kgb:archive`: `bot/handlers/kgb.py:232`
- `kgb:cancel`: `bot/handlers/kgb.py:420`
- `kgb:confirm`: `bot/handlers/kgb.py:395`
- `kgb:issue`: `bot/handlers/kgb.py:200`
- `kgb:menu`: `bot/handlers/kgb.py:191`
- `kgb:nophoto`: `bot/handlers/kgb.py:336`
- `kvp:exit`: `bot/handlers/kvp.py:754`
- `kvp:resume`: `bot/handlers/kvp.py:304`
- `kvp:start`: `bot/handlers/kvp.py:264`
- `lib:menu`: `bot/handlers/library.py:141`
- `lib:no_access`: `bot/handlers/library.py:136`
- `libadmin:add`: `bot/handlers/library.py:288`
- `libadmin:list`: `bot/handlers/library.py:384`
- `libadmin:menu`: `bot/handlers/library.py:271`
- `loc:building_pick`: `bot/handlers/admin.py:9129`
- `loc:city_fire`: `bot/handlers/admin.py:9705`
- `loc:city_seasons`: `bot/handlers/admin.py:9731`
- `loc:clearing_clear`: `bot/handlers/admin.py:9924`
- `loc:clearing_set`: `bot/handlers/admin.py:9887`
- `loc:create`: `bot/handlers/admin.py:9097`
- `loc:edit_pick`: `bot/handlers/admin.py:9113`
- `loc:fire_set`: `bot/handlers/admin.py:9837`
- `loc:glade_clear`: `bot/handlers/admin.py:9874`
- `loc:glade_set`: `bot/handlers/admin.py:9667`
- `loc:logging_clear`: `bot/handlers/admin.py:9976`
- `loc:logging_set`: `bot/handlers/admin.py:9937`
- `loc:mine_clear`: `bot/handlers/admin.py:10027`
- `loc:mine_set`: `bot/handlers/admin.py:9989`
- `loc:photos`: `bot/handlers/admin.py:9593`
- `loc:photos:clear`: `bot/handlers/admin.py:10169`
- `loc:photos:clear_seasons`: `bot/handlers/admin.py:9616`
- `loc:set_blocking`: `bot/handlers/admin.py:9266`
- `loc:set_desc`: `bot/handlers/admin.py:9423`
- `loc:set_mode`: `bot/handlers/admin.py:9195`
- `loc:set_name`: `bot/handlers/admin.py:9384`
- `loc:set_status`: `bot/handlers/admin.py:9238`
- `loc:storage_clear`: `bot/handlers/admin.py:10078`
- `loc:storage_set`: `bot/handlers/admin.py:10040`
- `logsite:back`: `bot/handlers/logging_site.py:448`
- `logsite:enter`: `bot/handlers/logging_site.py:399`
- `mkt:confirm`: `bot/handlers/market_contracts.py:259`
- `mkt:contracts`: `bot/handlers/market_contracts.py:56`
- `mkt:mine`: `bot/handlers/market_contracts.py:80`
- `mkt:new`: `bot/handlers/market_contracts.py:160`
- `mvd:menu`: `bot/handlers/mvd.py:29`
- `news:archive`: `bot/handlers/news.py:135`
- `news:no_photo`: `bot/handlers/news.py:353`
- `news:tab`: `bot/handlers/news.py:262`
- `news:write`: `bot/handlers/news.py:282`
- `nii:all`: `bot/handlers/nii.py:253`
- `nii:menu_back`: `bot/handlers/nii.py:247`
- `nii:mine`: `bot/handlers/nii.py:228`
- `nii:no_photo`: `bot/handlers/nii.py:130`
- `nii:write`: `bot/handlers/nii.py:77`
- `noop`: `bot/handlers/admin.py:5823`
- `park:admin`: `bot/handlers/park.py:274`
- `park:admin:add`: `bot/handlers/park.py:289`
- `park:admin:editlist`: `bot/handlers/park.py:463`
- `park:admin:list`: `bot/handlers/park.py:376`
- `park:fountain`: `bot/handlers/park.py:136`
- `park:fountain:drink`: `bot/handlers/park.py:161`
- `park:lake`: `bot/handlers/park.py:107`
- `park:menu`: `bot/handlers/park.py:101`
- `park:statues`: `bot/handlers/park.py:242`
- `pollarch:list`: `bot/handlers/poll_archive.py:125`
- `prof:back`: `bot/handlers/profile.py:378`
- `profile`: `bot/handlers/profile.py:256`
- `profile:achievements`: `bot/handlers/profile.py:616`
- `profile:awards`: `bot/handlers/profile.py:592`
- `profile:callsign`: `bot/handlers/profile.py:790`
- `profile:callsign_buy`: `bot/handlers/profile.py:922`
- `profile:callsign_cancel`: `bot/handlers/profile.py:846`
- `profile:choose_status`: `bot/handlers/profile.py:314`
- `profile:edit_about`: `bot/handlers/profile.py:285`
- `profile:gender`: `bot/handlers/profile.py:354`
- `profile:notify_toggle`: `bot/handlers/profile.py:385`
- `profile:open`: `bot/handlers/profile.py:783`
- `profile:pilot_card`: `bot/handlers/profile.py:425`
- `profile:public_toggle`: `bot/handlers/profile.py:405`
- `profile:recipes`: `bot/handlers/profile.py:755`
- `profile:set_photo`: `bot/handlers/profile.py:264`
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
- `rep:auto_approve_edit`: `bot/handlers/admin.py:5018`
- `rep:next`: `bot/handlers/admin.py:5518`
- `rep:pay_cap_edit`: `bot/handlers/admin.py:5057`
- `rep:speech`: `bot/handlers/representative.py:77`
- `rep:speech:delete`: `bot/handlers/representative.py:109`
- `rep:speech:write`: `bot/handlers/representative.py:89`
- `report:menu`: `bot/handlers/reports.py:52`
- `report:my_reports`: `bot/handlers/reports.py:404`
- `report:submit`: `bot/handlers/reports.py:62`
- `resv:recover`: `bot/handlers/dungeon.py:2306`
- `salary:choose`: `bot/handlers/admin.py:6020`
- `salary:pay`: `bot/handlers/admin.py:6032`
- `shop:catalog`: `bot/handlers/shop.py:234`
- `shop_admin:add`: `bot/handlers/admin.py:1434`
- `shop_admin:delete`: `bot/handlers/admin.py:1894`
- `shop_admin:edit`: `bot/handlers/admin.py:2017`
- `shop_admin:special_code`: `bot/handlers/admin.py:2737`
- `shop_del:cats`: `bot/handlers/admin.py:2011`
- `shop_edit:cats`: `bot/handlers/admin.py:1996`
- `snow:make`: `bot/handlers/snow.py:45`
- `snow:menu`: `bot/handlers/snow.py:27`
- `snow:throw`: `bot/handlers/snow.py:58`
- `st:create`: `bot/handlers/admin.py:3564`
- `st:delete`: `bot/handlers/admin.py:3637`
- `st:grant`: `bot/handlers/admin.py:3840`
- `st:legioner`: `bot/handlers/admin.py:3785`
- `st:list`: `bot/handlers/admin.py:3547`
- `st:more`: `bot/handlers/admin.py:3986`
- `st:revoke`: `bot/handlers/admin.py:3906`
- `storage:cats`: `bot/handlers/admin.py:1020`
- `storage:create`: `bot/handlers/admin.py:1435`
- `storage:menu`: `bot/handlers/storage.py:89`
- `storage:noop`: `bot/handlers/admin.py:1015`
- `treasury:debts`: `bot/handlers/admin.py:2505`
- `treasury:give`: `bot/handlers/admin.py:2604`
- `treasury:stats`: `bot/handlers/admin.py:2552`
- `vote:close_cancel`: `bot/handlers/polls.py:332`
- `vote:create`: `bot/handlers/polls.py:224`
- `wall:archive`: `bot/handlers/wall.py:318`
- `wall:view`: `bot/handlers/wall.py:152`
- `wall:write`: `bot/handlers/wall.py:173`

### По префиксу (`F.data.startswith("...")`)

- `\d+$`: `bot/handlers/admin.py:1586`; `bot/handlers/admin.py:5936`; `bot/handlers/admin.py:8651`; `bot/handlers/reports.py:200`
- `\d{1,4}$`: `bot/handlers/market_contracts.py:218`
- `\d{1,7}$`: `bot/handlers/market_contracts.py:236`; `bot/handlers/reports.py:135`; `bot/handlers/reports.py:164`
- `act:`: `bot/handlers/admin.py:5730`
- `addreq:`: `bot/handlers/admin.py:1785`
- `aw_del:`: `bot/handlers/admin.py:4272`
- `aw_edit:`: `bot/handlers/admin.py:4461`
- `aw_ei:`: `bot/handlers/admin.py:4472`
- `aw_kind:`: `bot/handlers/admin.py:4594`
- `aw_pick:`: `bot/handlers/admin.py:4645`
- `awr_grant:`: `bot/handlers/admin.py:4712`
- `bait:set:`: `bot/handlers/fishing.py:183`
- `bank:bl:del:`: `bot/handlers/bank.py:192`
- `bank:history`: `bot/handlers/bank.py:605`
- `bank:pickrecipient:`: `bot/handlers/bank.py:249`
- `bank:transfer:list:`: `bot/handlers/bank.py:144`
- `berry:add:(glade|clearing)$`: `bot/handlers/admin_berries.py:117`
- `berry:chance:(glade|clearing):.+$`: `bot/handlers/admin_berries.py:83`
- `berry:del:(glade|clearing):.+$`: `bot/handlers/admin_berries.py:107`
- `berry:new:(glade|clearing)$`: `bot/handlers/admin_berries.py:149`
- `berry:pick:(glade|clearing):\d+$`: `bot/handlers/admin_berries.py:135`
- `berry:row:(glade|clearing):.+$`: `bot/handlers/admin_berries.py:63`
- `berry:zone:(glade|clearing)$`: `bot/handlers/admin_berries.py:54`
- `buy5_nord:`: `bot/handlers/shop.py:502`
- `buy_housing:`: `bot/handlers/shop.py:1145`
- `buy_housing_cancel:`: `bot/handlers/shop.py:1136`
- `buy_nord:`: `bot/handlers/shop.py:492`
- `cat:`: `bot/handlers/admin.py:1507`
- `city/`: `bot/handlers/locations.py:93`
- `city:pilots:list:`: `bot/handlers/pilots.py:135`
- `clanh:admconstphoto:`: `bot/handlers/clan_hall.py:2216`
- `clanh:admexphoto:`: `bot/handlers/clan_hall.py:2263`
- `clanh:admnophoto:`: `bot/handlers/clan_hall.py:2201`
- `clanh:admphoto:`: `bot/handlers/clan_hall.py:2182`
- `clanh:bitem:`: `bot/handlers/clan_hall.py:1268`
- `clanh:buy:`: `bot/handlers/clan_hall.py:1311`
- `clanh:cancel:`: `bot/handlers/clan_hall.py:2048`
- `clanh:choose:`: `bot/handlers/clan_hall.py:2017`
- `clanh:craft:`: `bot/handlers/clan_hall.py:1639`
- `clanh:donate:`: `bot/handlers/clan_hall.py:2343`
- `clanh:expchoose:`: `bot/handlers/clan_hall.py:1506`
- `clanh:expinstall:`: `bot/handlers/clan_hall.py:1519`
- `clanh:expmanage:`: `bot/handlers/clan_hall.py:1495`
- `clanh:expup:`: `bot/handlers/clan_hall.py:1537`
- `clanh:give:`: `bot/handlers/clan_hall.py:2389`
- `clanh:hall:`: `bot/handlers/clan_hall.py:1997`
- `clanh:harvest:`: `bot/handlers/clan_hall.py:1934`
- `clanh:harvestall:`: `bot/handlers/clan_hall.py:1966`
- `clanh:inside:`: `bot/handlers/clan_hall.py:2124`
- `clanh:item:`: `bot/handlers/clan_hall.py:2358`
- `clanh:libgive:`: `bot/handlers/clan_hall.py:1379`
- `clanh:log:`: `bot/handlers/clan_hall.py:2438`
- `clanh:mushproc:`: `bot/handlers/clan_hall.py:1791`
- `clanh:mushrooms:`: `bot/handlers/clan_hall.py:1774`
- `clanh:plant:`: `bot/handlers/clan_hall.py:1910`
- `clanh:plantlist:`: `bot/handlers/clan_hall.py:1862`
- `clanh:recipe:`: `bot/handlers/clan_hall.py:1570`
- `clanh:shower:`: `bot/handlers/clan_hall.py:1826`
- `clanh:start:`: `bot/handlers/clan_hall.py:2062`
- `clanh:startfull:`: `bot/handlers/clan_hall.py:2091`
- `clanh:storage:`: `bot/handlers/clan_hall.py:2316`
- `clanh:tree_essence:`: `bot/handlers/clan_hall.py:1153`
- `clanh:tree_essence_inv:`: `bot/handlers/clan_hall.py:1188`
- `clanh:tree_essence_store:`: `bot/handlers/clan_hall.py:1216`
- `clanh:tree_medit:`: `bot/handlers/clan_hall.py:1137`
- `clanh:upgrade:`: `bot/handlers/clan_hall.py:2033`
- `clanh:use:`: `bot/handlers/clan_hall.py:1553`
- `clanh:wd:`: `bot/handlers/clan_hall.py:2501`
- `clanh:wditem:`: `bot/handlers/clan_hall.py:2519`
- `clanh:wdtake:`: `bot/handlers/clan_hall.py:2553`
- `clanhier:`: `bot/handlers/clans.py:291`
- `clanhph:bclan:`: `bot/handlers/admin_clanphotos.py:303`
- `clanhph:bclr:`: `bot/handlers/admin_clanphotos.py:314`
- `clanhph:bset:`: `bot/handlers/admin_clanphotos.py:327`
- `clanhph:buildings`: `bot/handlers/admin_clanphotos.py:227`
- `clanhph:exp:`: `bot/handlers/admin_clanphotos.py:125`
- `clans:add:`: `bot/handlers/clans.py:607`
- `clans:addset:`: `bot/handlers/clans.py:624`
- `clans:cancel:`: `bot/handlers/clans.py:412`
- `clans:create:`: `bot/handlers/clans.py:718`
- `clans:del:`: `bot/handlers/clans.py:970`
- `clans:delyes:`: `bot/handlers/clans.py:987`
- `clans:edit:`: `bot/handlers/clans.py:831`
- `clans:editf:`: `bot/handlers/clans.py:855`
- `clans:join:`: `bot/handlers/clans.py:375`
- `clans:kick:`: `bot/handlers/clans.py:557`
- `clans:leader:`: `bot/handlers/clans.py:648`
- `clans:leaderset:`: `bot/handlers/clans.py:665`
- `clans:leaderunset:`: `bot/handlers/clans.py:694`
- `clans:leave:`: `bot/handlers/clans.py:422`
- `clans:list:`: `bot/handlers/clans.py:132`
- `clans:manage:`: `bot/handlers/clans.py:501`
- `clans:msg:`: `bot/handlers/clans.py:925`
- `clans:reqno:`: `bot/handlers/clans.py:484`
- `clans:reqok:`: `bot/handlers/clans.py:460`
- `clans:view:`: `bot/handlers/clans.py:169`
- `clanshopadm:add:`: `bot/handlers/admin_shop_clan.py:134`
- `clanshopadm:clan:`: `bot/handlers/admin_shop_clan.py:121`
- `clanshopadm:del:`: `bot/handlers/admin_shop_clan.py:397`
- `clanshopadm:ep:`: `bot/handlers/admin_shop_clan.py:298`
- `clanshopadm:es:`: `bot/handlers/admin_shop_clan.py:332`
- `clanshopadm:hide:`: `bot/handlers/admin_shop_clan.py:369`
- `clanshopadm:it:`: `bot/handlers/admin_shop_clan.py:257`
- `clanshopadm:show:`: `bot/handlers/admin_shop_clan.py:383`
- `confirm_del_photo:`: `bot/handlers/admin.py:905`
- `contract:enter:\d+$`: `bot/handlers/dungeon.py:798`
- `contract:enter:confirm:`: `bot/handlers/dungeon.py:838`
- `contract:pick:`: `bot/handlers/dungeon.py:754`
- `del_item:`: `bot/handlers/admin.py:1908`
- `drinksel:`: `bot/handlers/admin.py:1540`
- `duel:accept:`: `bot/handlers/duel.py:383`
- `duel:atk:`: `bot/handlers/duel.py:510`
- `duel:cancel:`: `bot/handlers/duel.py:357`
- `duel:decline:`: `bot/handlers/duel.py:369`
- `duel:def:`: `bot/handlers/duel.py:525`
- `duel:invite:`: `bot/handlers/duel.py:299`
- `duel:leave:`: `bot/handlers/duel.py:432`
- `dungeon:attack:`: `bot/handlers/dungeon.py:1310`
- `dungeon:continue:`: `bot/handlers/dungeon.py:1125`
- `dungeon:edit:`: `bot/handlers/admin.py:6139`
- `dungeon:enemies`: `bot/handlers/admin.py:6437`
- `dungeon:enemy:`: `bot/handlers/admin.py:6473`
- `dungeon:escape:`: `bot/handlers/dungeon.py:1921`
- `dungeon:photo_set:`: `bot/handlers/admin.py:6211`
- `dungeon:use_slot:`: `bot/handlers/dungeon.py:1630`
- `eddrop:`: `bot/handlers/admin.py:7159`
- `eddrop_del:`: `bot/handlers/admin.py:7245`
- `eddrop_desc:`: `bot/handlers/admin.py:7317`
- `eddrop_photo:`: `bot/handlers/admin.py:7263`
- `eddrop_set_ch:`: `bot/handlers/admin.py:7200`
- `eddrop_set_q:`: `bot/handlers/admin.py:7223`
- `eddrop_stat:`: `bot/handlers/admin.py:7412`
- `eddrop_stats:`: `bot/handlers/admin.py:7373`
- `eddrop_weff:`: `bot/handlers/admin.py:7475`
- `eddrop_weff_set:`: `bot/handlers/admin.py:7497`
- `edit_item:`: `bot/handlers/admin.py:2026`
- `editem_add:`: `bot/handlers/admin.py:7111`
- `editem_new:`: `bot/handlers/admin.py:7136`
- `editem_pick:`: `bot/handlers/admin.py:7066`
- `editset:drink:`: `bot/handlers/admin.py:2232`
- `editset:weff:`: `bot/handlers/admin.py:2151`
- `enemy:card:`: `bot/handlers/admin.py:10568`
- `enemy:dcard:`: `bot/handlers/admin.py:10495`
- `enemy:del:`: `bot/handlers/admin.py:10694`
- `enemy:dn:\d+$`: `bot/handlers/admin.py:10405`
- `enemy:dropadd:`: `bot/handlers/admin.py:10871`
- `enemy:dropch:`: `bot/handlers/admin.py:10798`
- `enemy:dropdel:`: `bot/handlers/admin.py:10824`
- `enemy:dropedit:`: `bot/handlers/admin.py:10760`
- `enemy:dropitem:`: `bot/handlers/admin.py:10836`
- `enemy:dropq:`: `bot/handlers/admin.py:10811`
- `enemy:drops:`: `bot/handlers/admin.py:10750`
- `enemy:effects:\d+$`: `bot/handlers/admin.py:6828`
- `enemy:fld:`: `bot/handlers/admin.py:10578`
- `enemy:fx:src:`: `bot/handlers/admin.py:6901`
- `enemy:fx:tog:\d+:\d+$`: `bot/handlers/admin.py:6847`
- `enemy:fxt:`: `bot/handlers/admin.py:6921`
- `enemy:list:[a-z]+:[\w-]+$`: `bot/handlers/admin.py:10453`
- `enemy:new:`: `bot/handlers/admin.py:10945`
- `enemy:photo:`: `bot/handlers/admin.py:10638`
- `enemy:res:\d+$`: `bot/handlers/admin.py:6774`
- `enemy:res:tog:\d+:\d+$`: `bot/handlers/admin.py:6790`
- `enemy:tog:`: `bot/handlers/admin.py:10675`
- `enemy_drops:`: `bot/handlers/admin.py:7053`
- `enemy_field:`: `bot/handlers/admin.py:6486`
- `eqequip:[a-z0-9_]+:\d+$`: `bot/handlers/inventory.py:535`
- `eqlock:[a-z0-9_]+$`: `bot/handlers/inventory.py:523`
- `eqpart:`: `bot/handlers/admin.py:1618`
- `eqslot:[a-z0-9_]+$`: `bot/handlers/inventory.py:528`
- `equnequip:[a-z0-9_]+$`: `bot/handlers/inventory.py:567`
- `field:`: `bot/handlers/admin.py:2337`
- `field:required_status`: `bot/handlers/admin.py:2065`
- `field_req:`: `bot/handlers/admin.py:2098`
- `fin:`: `bot/handlers/admin.py:2793`
- `fine:part:`: `bot/handlers/bank.py:574`
- `fine:payall:`: `bot/handlers/bank.py:563`
- `fines:cancel:`: `bot/handlers/admin.py:3015`
- `finh:h:`: `bot/handlers/admin.py:3154`
- `finh:list:`: `bot/handlers/admin.py:3130`
- `finh:u:`: `bot/handlers/admin.py:3142`
- `finuser:`: `bot/handlers/admin.py:2868`
- `fireevent:attack:`: `bot/handlers/fire_event.py:1126`
- `fireevent:backfork:`: `bot/handlers/fire_event.py:721`
- `fireevent:bait:`: `bot/handlers/fire_event.py:447`
- `fireevent:baitset:`: `bot/handlers/fire_event.py:466`
- `fireevent:cont:`: `bot/handlers/fire_event.py:362`
- `fireevent:dgive:`: `bot/handlers/fire_event.py:697`
- `fireevent:donate:`: `bot/handlers/fire_event.py:683`
- `fireevent:fishing:`: `bot/handlers/fire_event.py:529`
- `fireevent:leave:`: `bot/handlers/fire_event.py:734`
- `fireevent:potion:`: `bot/handlers/fire_event.py:1250`
- `fireevent:potionok:`: `bot/handlers/fire_event.py:1342`
- `fireevent:step:`: `bot/handlers/fire_event.py:292`
- `fireevent:wellback:`: `bot/handlers/fire_event.py:484`
- `fireevent:xchg:`: `bot/handlers/fire_event.py:880`
- `fireph:set:`: `bot/handlers/admin_firephotos.py:82`
- `fish:bait:\d+$`: `bot/handlers/fishing.py:521`
- `fish:bait:set:\d+:[a-z]+$`: `bot/handlers/fishing.py:563`
- `fish:cast:\d+$`: `bot/handlers/fishing.py:573`
- `fish:lake:\d+$`: `bot/handlers/fishing.py:500`
- `fishbuy:`: `bot/handlers/shop.py:847`
- `fishcatch:`: `bot/handlers/inventory.py:1405`
- `fishgo:`: `bot/handlers/inventory.py:1656`
- `fishing:addfish:`: `bot/handlers/admin.py:8070`
- `fishing:addlist:`: `bot/handlers/admin.py:8040`
- `fishing:del:`: `bot/handlers/admin.py:8093`
- `fishing:fish:`: `bot/handlers/admin.py:7960`
- `fishing:junk:`: `bot/handlers/admin.py:7649`
- `fishing:kind:`: `bot/handlers/admin.py:7974`
- `fishing:market:`: `bot/handlers/admin.py:7996`
- `fishing:new:`: `bot/handlers/admin.py:8118`
- `fishing:new_super:`: `bot/handlers/admin.py:8221`
- `fishing:super:`: `bot/handlers/admin.py:8018`
- `fishing:water:`: `bot/handlers/admin.py:7922`
- `fishing_field:`: `bot/handlers/admin.py:8280`
- `fishing_j:`: `bot/handlers/admin.py:7706`
- `fishing_jx:del:`: `bot/handlers/admin.py:7802`
- `fishing_jx:new:`: `bot/handlers/admin.py:7823`
- `fishing_jx:pick:`: `bot/handlers/admin.py:7775`
- `fishing_jx:pool:`: `bot/handlers/admin.py:7746`
- `fishmarket:`: `bot/handlers/inventory.py:1558`
- `fishoffer:`: `bot/handlers/shop.py:772`
- `fishprice:`: `bot/handlers/inventory.py:1638`
- `fishsell:`: `bot/handlers/inventory.py:1714`
- `fishuse:`: `bot/handlers/inventory.py:1413`
- `forest:add:`: `bot/handlers/admin.py:8823`
- `forest:area:\d+:(glade|clearing)$`: `bot/handlers/forest.py:448`
- `forest:battle:flee:\d+$`: `bot/handlers/forest.py:1195`
- `forest:battle:hit:\d+$`: `bot/handlers/forest.py:992`
- `forest:berry:\d+:(glade|clearing)$`: `bot/handlers/forest.py:721`
- `forest:card:`: `bot/handlers/admin.py:8737`
- `forest:cast:\d+(?::(glade|clearing))?$`: `bot/handlers/forest.py:532`
- `forest:del:`: `bot/handlers/admin.py:8842`
- `forest:kind:`: `bot/handlers/admin.py:8751`
- `forest:market:`: `bot/handlers/admin.py:8776`
- `forest:new_kind:`: `bot/handlers/admin.py:9031`
- `forest:zadd:(glade|clearing):\d+$`: `bot/handlers/admin.py:8603`
- `forest:zaddlist:(glade|clearing)$`: `bot/handlers/admin.py:8576`
- `forest:zchance:(glade|clearing):\d+$`: `bot/handlers/admin.py:8549`
- `forest:zdel:(glade|clearing):\d+$`: `bot/handlers/admin.py:8564`
- `forest:zone:(glade|clearing)$`: `bot/handlers/admin.py:8475`
- `forest:zset:(glade|clearing):(\w+)$`: `bot/handlers/admin.py:8615`
- `forest_field:`: `bot/handlers/admin.py:8863`
- `housing:craft:`: `bot/handlers/housing.py:806`
- `housing:harvest:`: `bot/handlers/housing.py:1138`
- `housing:install:`: `bot/handlers/housing.py:872`
- `housing:install_item:`: `bot/handlers/housing.py:910`
- `housing:kitchen:`: `bot/handlers/housing.py:409`
- `housing:lantern_medit:`: `bot/handlers/housing.py:677`
- `housing:move:`: `bot/handlers/housing.py:1159`
- `housing:mushproc:`: `bot/handlers/housing.py:519`
- `housing:mushrooms:`: `bot/handlers/housing.py:505`
- `housing:plant:`: `bot/handlers/housing.py:1117`
- `housing:recipe:`: `bot/handlers/housing.py:761`
- `housing:room:`: `bot/handlers/housing.py:351`
- `housing:shower:`: `bot/handlers/housing.py:602`
- `housing:uninstall:`: `bot/handlers/housing.py:1017`
- `housing:uninstall_confirm:`: `bot/handlers/housing.py:1083`
- `hq:farms:`: `bot/handlers/hq.py:498`
- `hq:order:`: `bot/handlers/hq.py:170`
- `hq:pilot:`: `bot/handlers/hq.py:353`
- `hq:roster:`: `bot/handlers/hq.py:293`
- `hq:wing:set:`: `bot/handlers/hq.py:382`
- `hq:wingcmd:assign:`: `bot/handlers/hq.py:646`
- `hq:wingcmd:pick:`: `bot/handlers/hq.py:623`
- `hq:wingcmd:unset:`: `bot/handlers/hq.py:690`
- `hq:wingdel:`: `bot/handlers/hq.py:1242`
- `hq:wingdep:`: `bot/handlers/hq.py:922`
- `hq:wingdrop:`: `bot/handlers/hq.py:838`
- `hq:wingedit:`: `bot/handlers/hq.py:1178`
- `hq:wingfarm:`: `bot/handlers/hq.py:462`
- `hq:wingtake:`: `bot/handlers/hq.py:764`
- `http`: `bot/handlers/library.py:360`
- `inv_equip:`: `bot/handlers/inventory.py:841`
- `inv_sell:`: `bot/handlers/inventory.py:976`
- `inv_sell_ask:`: `bot/handlers/inventory.py:1104`
- `inv_sell_keep1:`: `bot/handlers/inventory.py:996`
- `inv_sell_ok:`: `bot/handlers/inventory.py:1126`
- `inv_sellall:`: `bot/handlers/inventory.py:986`
- `inv_sellmore:`: `bot/handlers/inventory.py:1245`
- `inv_slot:`: `bot/handlers/inventory.py:895`
- `inv_transfer:`: `bot/handlers/inventory.py:1747`
- `inv_unequip:`: `bot/handlers/inventory.py:871`
- `inv_unslot:`: `bot/handlers/inventory.py:930`
- `inv_use:`: `bot/handlers/inventory.py:952`
- `inventory:cat:[^:]+$`: `bot/handlers/inventory.py:630`
- `invitem:`: `bot/handlers/inventory.py:834`
- `itembuy:`: `bot/handlers/shop.py:976`
- `itemgo:`: `bot/handlers/inventory.py:1343`
- `itemmarket:`: `bot/handlers/inventory.py:1253`
- `itemoffer:`: `bot/handlers/shop.py:908`
- `itemprice:`: `bot/handlers/inventory.py:1332`
- `kgb:arch:`: `bot/handlers/kgb.py:241`
- `kgb:archcard:`: `bot/handlers/kgb.py:270`
- `kgb:pick:`: `bot/handlers/kgb.py:216`
- `kgb:sex:`: `bot/handlers/kgb.py:382`
- `kgb:user:`: `bot/handlers/kgb.py:299`
- `kvp:attack:`: `bot/handlers/kvp.py:532`
- `kvp:attempt:`: `bot/handlers/kvp.py:457`
- `kvp:continue:`: `bot/handlers/kvp.py:426`
- `libadmin_del:`: `bot/handlers/library.py:409`
- `libadmin_sec:`: `bot/handlers/library.py:297`
- `libbook:`: `bot/handlers/library.py:204`
- `libdl:`: `bot/handlers/library.py:249`
- `libsec:[a-z]+$`: `bot/handlers/library.py:178`
- `loc:blocking:`: `bot/handlers/admin.py:9282`
- `loc:building:`: `bot/handlers/admin.py:9171`
- `loc:city_season:`: `bot/handlers/admin.py:9753`
- `loc:city_slot:`: `bot/handlers/admin.py:9773`
- `loc:edit:`: `bot/handlers/admin.py:9145`
- `loc:mode:`: `bot/handlers/admin.py:9211`
- `loc:photo_set:`: `bot/handlers/admin.py:10091`
- `loc:req_status:`: `bot/handlers/admin.py:9247`
- `loc:season:(winter|spring|summer|autumn)$`: `bot/handlers/admin.py:9603`
- `loc:season_clear:(winter|spring|summer|autumn)$`: `bot/handlers/admin.py:9629`
- `loc:season_photo_set:(winter|spring|summer|autumn):(dawn|day|sunset|night)$`: `bot/handlers/admin.py:10128`
- `location:enter:`: `bot/handlers/locations.py:113`
- `location:preview:`: `bot/handlers/locations.py:42`
- `locstat:`: `bot/handlers/admin.py:5789`
- `logsite:battle:flee:\d+$`: `bot/handlers/logging_site.py:1056`
- `logsite:battle:hit:\d+$`: `bot/handlers/logging_site.py:857`
- `logsite:chop:\d+$`: `bot/handlers/logging_site.py:456`
- `logsite:fire:(1|all):\d+$`: `bot/handlers/logging_site.py:711`
- `logsite:menu:\d+$`: `bot/handlers/logging_site.py:441`
- `logsite:mill:\d+$`: `bot/handlers/logging_site.py:598`
- `logsite:plank:(1|all):\d+$`: `bot/handlers/logging_site.py:651`
- `lootonly:`: `bot/handlers/admin.py:1760`
- `marketok:`: `bot/handlers/admin.py:1738`
- `mine:battle:flee:\d+$`: `bot/handlers/mine.py:750`
- `mine:battle:hit:\d+$`: `bot/handlers/mine.py:597`
- `mine:deeper:\d+$`: `bot/handlers/mine.py:402`
- `mine:dig:\d+$`: `bot/handlers/mine.py:411`
- `mine:level:\d+$`: `bot/handlers/mine.py:371`
- `mine:menu:\d+$`: `bot/handlers/mine.py:364`
- `mkt:cancel:\d+$`: `bot/handlers/market_contracts.py:145`
- `mkt:close:\d+$`: `bot/handlers/market_contracts.py:134`
- `mkt:newcat:[^:]+:\d+$`: `bot/handlers/market_contracts.py:175`
- `mkt:pick:\d+$`: `bot/handlers/market_contracts.py:203`
- `mkt:view:\d+$`: `bot/handlers/market_contracts.py:102`
- `mollusk:flee:\d+$`: `bot/handlers/dungeon.py:490`
- `mollusk:hit:\d+$`: `bot/handlers/dungeon.py:372`
- `mvd:arch:`: `bot/handlers/mvd.py:95`
- `mvd:archive:`: `bot/handlers/mvd.py:45`
- `news:(?:off|(?:dis)?allow:-?\d+|chat:-?\d+:-?\d+|topic:-?\d+:-?\d+)$`: `bot/handlers/admin.py:3449`
- `news:arch:\d+$`: `bot/handlers/news.py:182`
- `news:del:`: `bot/handlers/news.py:476`
- `news:delconf:`: `bot/handlers/news.py:498`
- `news:edit:`: `bot/handlers/news.py:403`
- `news:view:`: `bot/handlers/news.py:199`
- `nii:set:`: `bot/handlers/nii.py:319`
- `nii:view:`: `bot/handlers/nii.py:284`
- `offercancel:fish:`: `bot/handlers/shop.py:1028`
- `offercancel:item:`: `bot/handlers/shop.py:1033`
- `page`: `bot/handlers/admin.py:457`
- `park:admin:del:`: `bot/handlers/park.py:390`
- `park:admin:delyes:`: `bot/handlers/park.py:410`
- `park:admin:edit:`: `bot/handlers/park.py:478`
- `park:adminedit:f:`: `bot/handlers/park.py:496`
- `park:statue:`: `bot/handlers/park.py:257`
- `pickuser:`: `bot/handlers/admin.py:448`
- `pollarch:day:\d{4}-\d{2}-\d{2}(?::\d+)?$`: `bot/handlers/poll_archive.py:176`
- `pollarch:days:\d+$`: `bot/handlers/poll_archive.py:154`
- `prod:`: `bot/handlers/admin.py:1698`
- `prof_sel_status:`: `bot/handlers/profile.py:339`
- `profile:award:`: `bot/handlers/profile.py:624`
- `profile:awards:(ach|awd)$`: `bot/handlers/profile.py:600`
- `profile:gender_set:`: `bot/handlers/profile.py:367`
- `profile:recipe:\d+$`: `bot/handlers/profile.py:770`
- `profile:recipes:\d+$`: `bot/handlers/profile.py:762`
- `rank_pick:`: `bot/handlers/admin.py:5622`
- `rank_promote:`: `bot/handlers/admin.py:5581`
- `rar:`: `bot/handlers/admin.py:1498`
- `rathaus:`: `bot/handlers/pilots.py:174`
- `rathaus_prof:`: `bot/handlers/pilots.py:214`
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
- `rep:nav:`: `bot/handlers/admin.py:5507`
- `rep_fix:`: `bot/handlers/admin.py:5248`
- `rep_no:`: `bot/handlers/admin.py:5434`
- `rep_ok:`: `bot/handlers/admin.py:5365`
- `rep_rej_del:`: `bot/handlers/admin.py:4966`
- `rep_rej_del_ok:`: `bot/handlers/admin.py:4994`
- `rep_rej_list:`: `bot/handlers/admin.py:4917`
- `rep_rej_view:`: `bot/handlers/admin.py:4930`
- `report:my:`: `bot/handlers/reports.py:399`
- `report:view:`: `bot/handlers/reports.py:411`
- `resv:bait:\d+$`: `bot/handlers/dungeon.py:2036`
- `resv:bait:set:\d+:[a-z]+$`: `bot/handlers/dungeon.py:2077`
- `resv:cast:\d+$`: `bot/handlers/dungeon.py:2096`
- `resv:deeper:\d+$`: `bot/handlers/dungeon.py:2335`
- `resv:enter:\d+$`: `bot/handlers/dungeon.py:1998`
- `resv:eq:\d+$`: `bot/handlers/dungeon.py:2368`
- `resv:eqclear:[a-z0-9_]+:\d+$`: `bot/handlers/dungeon.py:2470`
- `resv:eqset:[a-z0-9_]+:\d+:\d+$`: `bot/handlers/dungeon.py:2447`
- `resv:eqslot:[a-z0-9_]+:\d+$`: `bot/handlers/dungeon.py:2401`
- `resv:menu:\d+$`: `bot/handlers/dungeon.py:2022`
- `role:`: `bot/handlers/admin.py:3362`
- `rolop:`: `bot/handlers/admin.py:3313`
- `shop_del:cat:`: `bot/handlers/admin.py:2002`
- `shop_edit:cat:`: `bot/handlers/admin.py:1987`
- `shopcat:[^:]+$`: `bot/handlers/shop.py:254`
- `shopcat:[^:]+:\d+$`: `bot/handlers/shop.py:347`
- `shopitem:`: `bot/handlers/shop.py:358`
- `snow:pick:`: `bot/handlers/snow.py:80`
- `st_del:`: `bot/handlers/admin.py:3656`
- `st_key:`: `bot/handlers/admin.py:5921`
- `st_op:`: `bot/handlers/admin.py:5888`
- `st_pick:`: `bot/handlers/admin.py:3941`
- `st_rev:`: `bot/handlers/admin.py:3871`
- `storage:auto:`: `bot/handlers/admin.py:1204`
- `storage:auto_target:`: `bot/handlers/admin.py:1245`
- `storage:auto_toggle:`: `bot/handlers/admin.py:1220`
- `storage:cat:`: `bot/handlers/admin.py:1033`
- `storage:item:`: `bot/handlers/admin.py:1066`
- `storage:page:`: `bot/handlers/admin.py:1052`
- `storage:purge:`: `bot/handlers/admin.py:1360`
- `storage:restock:`: `bot/handlers/admin.py:1292`
- `storage:shoplim:`: `bot/handlers/admin.py:1158`
- `toggle:`: `bot/handlers/admin.py:9287`
- `vote:cast:`: `bot/handlers/polls.py:163`
- `vote:close:`: `bot/handlers/polls.py:287`
- `vote:close_confirm:`: `bot/handlers/polls.py:310`
- `vote:results:`: `bot/handlers/polls.py:185`
- `vote:show:`: `bot/handlers/polls.py:109`
- `wall:archpage:\d+$`: `bot/handlers/wall.py:341`
- `wall:archread:\d+(?::\d+)?$`: `bot/handlers/wall.py:360`
- `wall:delete:\d+$`: `bot/handlers/wall.py:227`
- `wall:page:\d+$`: `bot/handlers/wall.py:159`
- `weff:`: `bot/handlers/admin.py:1631`
- `wing_set:`: `bot/handlers/admin.py:880`
- `Испорченн`: `bot/handlers/dungeon.py:1837`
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

