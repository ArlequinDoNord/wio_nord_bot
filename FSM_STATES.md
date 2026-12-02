# Карта FSM-состояний и callback-неймспейсов N.O.R.D.

> **Сгенерировано** `tools/export_states.py`. Не редактировать вручную —
> правь код и перегенерируй: `.venv\Scripts\python.exe tools/export_states.py`.
>
> Назначение: единый обзор всех `StatesGroup`, где они ставятся и где ловятся,
> а также реестр `callback_data` — чтобы не допускать конфликтов меню/хендлеров.

Всего классов состояний: **63**; полей-состояний: **263**; уникальных `callback_data`: **308**.

## 1. Классы состояний по модулям

### `AdminAddItem` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `name` | `bot/handlers/admin.py:1449` `shop_admin_add`<br>`bot/handlers/admin.py:7165` `enemy_drop_new_item` | `bot/handlers/admin.py:1457` `add_item_name` |
| `desc` | `bot/handlers/admin.py:1459` `add_item_name` | `bot/handlers/admin.py:1465` `add_item_desc` |
| `price` | `bot/handlers/admin.py:1468` `add_item_desc` | `bot/handlers/admin.py:1474` `add_item_price` |
| `sell_price` | `bot/handlers/admin.py:1484` `add_item_price` | `bot/handlers/admin.py:1490` `add_item_sell_price` |
| `rarity` | `bot/handlers/admin.py:1502` `add_item_sell_price` | — |
| `category` | `bot/handlers/admin.py:1511` `add_item_rarity` | — |
| `drink` | `bot/handlers/admin.py:1534` `add_item_category` | — |
| `plant_name` | `bot/handlers/admin.py:1523` `add_item_category` | `bot/handlers/admin.py:1559` `add_item_plant_name` |
| `stock` | `bot/handlers/admin.py:1543` `add_item_category`<br>`bot/handlers/admin.py:1553` `add_item_drink_choice`<br>`bot/handlers/admin.py:1562` `add_item_plant_name` | `bot/handlers/admin.py:1568` `add_item_stock` |
| `stats` | `bot/handlers/admin.py:1582` `add_item_stock`<br>`bot/handlers/admin.py:1587` `add_item_stock` | `bot/handlers/admin.py:1595` `add_item_stats`<br>`bot/handlers/admin.py:1635` `add_item_stats_bad` |
| `equip_slot` | `bot/handlers/admin.py:1612` `add_item_stats` | — |
| `weapon_effect` | `bot/handlers/admin.py:1600` `add_item_stats` | — |
| `weapon_effect_chance` | `bot/handlers/admin.py:1648` `add_item_weapon_effect_cb` | `bot/handlers/admin.py:1657` `add_item_weapon_effect_chance` |
| `weapon_effect_dmg` | `bot/handlers/admin.py:1669` `add_item_weapon_effect_chance` | `bot/handlers/admin.py:1681` `add_item_weapon_effect_dmg` |
| `producer` | `bot/handlers/admin.py:1696` `_go_add_item_producer` | — |
| `producer_user` | `bot/handlers/admin.py:1711` `add_item_producer` | `bot/handlers/admin.py:1723` `add_item_producer_user` |
| `market` | `bot/handlers/admin.py:1734` `_go_add_item_market` | — |
| `loot` | `bot/handlers/admin.py:1756` `_go_add_item_loot` | — |
| `status` | `bot/handlers/admin.py:1784` `_go_add_item_status` | — |
| `photo` | `bot/handlers/admin.py:1803` `add_item_status_cb` | `bot/handlers/admin.py:1811` `add_item_photo` |

### `AdminSaleTax` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `percent` | `bot/handlers/admin.py:2711` `admin_saletax_view` | `bot/handlers/admin.py:2725` `admin_saletax_set` |

### `AdminSpecialCode` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `code` | `bot/handlers/admin.py:2753` `admin_special_code_view` | `bot/handlers/admin.py:2768` `admin_special_code_set` |

### `AdminEditItem` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `item_id` | — | — |
| `field` | `bot/handlers/admin.py:2039` `edit_item_pick` | — |
| `value` | `bot/handlers/admin.py:2358` `edit_item_field` | `bot/handlers/admin.py:2369` `edit_item_value` |
| `photo` | `bot/handlers/admin.py:2128` `edit_item_field_photo` | `bot/handlers/admin.py:2191` `edit_item_photo` |

### `AdminFinance` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:2794` `finance_manual`<br>`bot/handlers/admin.py:2816` `finance_pick` | `bot/handlers/admin.py:3201` `finance_target` |
| `currency` | — | — |
| `amount` | `bot/handlers/admin.py:509` `pickuser_cb`<br>`bot/handlers/admin.py:2886` `finance_pick_user`<br>`bot/handlers/admin.py:3208` `finance_target` | `bot/handlers/admin.py:3216` `finance_amount` |

### `AdminTreasury` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `amount` | `bot/handlers/admin.py:2618` `treasury_give` | `bot/handlers/admin.py:2628` `treasury_amount` |
| `target` | `bot/handlers/admin.py:2644` `treasury_amount` | `bot/handlers/admin.py:2650` `treasury_target_manual` |

### `AdminStorageRestock` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `amount` | `bot/handlers/admin.py:1311` `storage_restock` | `bot/handlers/admin.py:1325` `storage_restock_amount` |

### `AdminRestockAuto` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:1240` `storage_auto_toggle`<br>`bot/handlers/admin.py:1263` `storage_auto_target` | `bot/handlers/admin.py:1271` `storage_auto_target_value` |

### `AdminShopLimit` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `value` | `bot/handlers/admin.py:1176` `storage_shop_limit_ask` | `bot/handlers/admin.py:1185` `storage_shop_limit_value` |

### `AdminStorageDelete` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `confirm` | `bot/handlers/admin.py:1383` `storage_purge` | `bot/handlers/admin.py:1397` `storage_purge_confirm` |

### `AdminTax` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `percent` | `bot/handlers/admin.py:2674` `admin_tax_view` | `bot/handlers/admin.py:2686` `admin_tax_set` |

### `AdminReportAutoApprove` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `value` | `bot/handlers/admin.py:5033` `report_auto_approve_edit_cb` | `bot/handlers/admin.py:5046` `report_auto_approve_edit_value` |

### `AdminReportPayCap` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `value` | `bot/handlers/admin.py:5072` `report_pay_cap_edit_cb` | `bot/handlers/admin.py:5087` `report_pay_cap_edit_value` |

### `AdminReportFix` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `daily` | `bot/handlers/admin.py:5273` `report_fix_start` | `bot/handlers/admin.py:5286` `report_fix_daily` |
| `total` | `bot/handlers/admin.py:5300` `report_fix_daily` | `bot/handlers/admin.py:5314` `report_fix_total` |

### `AdminReportReject` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `reason` | `bot/handlers/admin.py:5460` `report_reject` | `bot/handlers/admin.py:5468` `report_reject_reason` |

### `AdminRoles` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:3294` `admin_roles` | `bot/handlers/admin.py:3303` `roles_target` |
| `action` | `bot/handlers/admin.py:512` `pickuser_cb`<br>`bot/handlers/admin.py:3309` `roles_target` | — |
| `role` | `bot/handlers/admin.py:3327` `roles_action` | — |

### `AdminStatuses` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `name` | `bot/handlers/admin.py:3578` `status_create_start` | `bot/handlers/admin.py:3586` `status_create_name` |
| `tag` | `bot/handlers/admin.py:3588` `status_create_name` | `bot/handlers/admin.py:3597` `status_create_tag` |
| `level` | `bot/handlers/admin.py:3604` `status_create_tag` | `bot/handlers/admin.py:3614` `status_create_level` |
| `desc` | `bot/handlers/admin.py:3625` `status_create_level` | `bot/handlers/admin.py:3630` `status_create_desc` |
| `target` | `bot/handlers/admin.py:3854` `status_grant_target`<br>`bot/handlers/admin.py:3923` `status_revoke_target` | `bot/handlers/admin.py:3864` `status_grant_target_msg` |
| `grant_action` | — | — |
| `status_pick` | `bot/handlers/admin.py:535` `pickuser_cb`<br>`bot/handlers/admin.py:544` `pickuser_cb`<br>`bot/handlers/admin.py:3875` `status_grant_target_msg`<br>`bot/handlers/admin.py:4007` `status_grant_more` | — |
| `item_pick` | — | — |
| `item_status` | — | — |

### `AdminAwards` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `name` | `bot/handlers/admin.py:4096` `award_create_start` | `bot/handlers/admin.py:4157` `award_create_name` |
| `desc` | `bot/handlers/admin.py:4163` `award_create_name` | `bot/handlers/admin.py:4171` `award_create_desc` |
| `emoji` | `bot/handlers/admin.py:4174` `award_create_desc` | `bot/handlers/admin.py:4182` `award_create_emoji` |
| `image` | `bot/handlers/admin.py:4186` `award_create_emoji` | `bot/handlers/admin.py:4194` `award_create_image` |
| `bonus` | `bot/handlers/admin.py:4148` `_award_ask_bonus` | `bot/handlers/admin.py:4207` `award_create_bonus` |
| `preview` | `bot/handlers/admin.py:4133` `_award_ask_bonus` | — |
| `target` | `bot/handlers/admin.py:4634` `award_grant_target` | `bot/handlers/admin.py:4640` `award_grant_target_msg` |
| `award_pick` | `bot/handlers/admin.py:4715` `award_revoke_pick_user` | — |
| `comment` | `bot/handlers/admin.py:4658` `award_grant_pick` | `bot/handlers/admin.py:4675` `award_grant_comment` |
| `edit_value` | `bot/handlers/admin.py:4496` `award_edit_field_pick` | `bot/handlers/admin.py:4520` `award_edit_value` |

### `AdminFishing` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `water` | — | — |
| `wf_id` | — | — |
| `value` | `bot/handlers/admin.py:7733` `admin_fishing_junk_field_pick`<br>`bot/handlers/admin.py:8307` `admin_fishing_field_pick` | `bot/handlers/admin.py:8334` `admin_fishing_value` |
| `c_name` | `bot/handlers/admin.py:8144` `admin_fishing_new` | `bot/handlers/admin.py:8153` `admin_fishing_new_name` |
| `c_desc` | `bot/handlers/admin.py:8163` `admin_fishing_new_name` | `bot/handlers/admin.py:8169` `admin_fishing_new_desc` |
| `c_sell_price` | `bot/handlers/admin.py:8172` `admin_fishing_new_desc` | `bot/handlers/admin.py:8178` `admin_fishing_new_sell_price` |
| `c_day_weight` | `bot/handlers/admin.py:8186` `admin_fishing_new_sell_price` | `bot/handlers/admin.py:8194` `admin_fishing_new_day_weight` |
| `c_night_weight` | `bot/handlers/admin.py:8202` `admin_fishing_new_day_weight` | `bot/handlers/admin.py:8210` `admin_fishing_new_night_weight` |
| `c_photo` | `bot/handlers/admin.py:8242` `admin_fishing_new_super` | `bot/handlers/admin.py:8250` `admin_fishing_new_photo` |
| `c_super_rare` | `bot/handlers/admin.py:8218` `admin_fishing_new_night_weight` | — |
| `j_name` | `bot/handlers/admin.py:7848` `admin_fishing_junk_new` | `bot/handlers/admin.py:7856` `admin_fishing_junk_new_name` |
| `j_sell` | `bot/handlers/admin.py:7862` `admin_fishing_junk_new_name` | `bot/handlers/admin.py:7868` `admin_fishing_junk_new_sell` |
| `j_chance` | `bot/handlers/admin.py:7874` `admin_fishing_junk_new_sell` | `bot/handlers/admin.py:7880` `admin_fishing_junk_new_chance` |
| `j_photo` | `bot/handlers/admin.py:7886` `admin_fishing_junk_new_chance` | `bot/handlers/admin.py:7893` `admin_fishing_junk_new_photo` |

### `AdminForest` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `f_id` | — | — |
| `field` | — | — |
| `value` | `bot/handlers/admin.py:8891` `admin_forest_field_pick` | `bot/handlers/admin.py:8917` `admin_forest_value` |
| `c_name` | `bot/handlers/admin.py:8973` `admin_forest_new` | `bot/handlers/admin.py:8982` `admin_forest_new_name` |
| `c_desc` | `bot/handlers/admin.py:8992` `admin_forest_new_name` | `bot/handlers/admin.py:8998` `admin_forest_new_desc` |
| `c_sell_price` | `bot/handlers/admin.py:9001` `admin_forest_new_desc` | `bot/handlers/admin.py:9007` `admin_forest_new_sell_price` |
| `c_chance` | `bot/handlers/admin.py:9014` `admin_forest_new_sell_price` | `bot/handlers/admin.py:9023` `admin_forest_new_chance` |
| `c_kind` | `bot/handlers/admin.py:9031` `admin_forest_new_chance` | — |
| `c_photo` | `bot/handlers/admin.py:9054` `admin_forest_new_kind` | `bot/handlers/admin.py:9062` `admin_forest_new_photo` |
| `zone_value` | `bot/handlers/admin.py:8571` `admin_forest_zone_chance`<br>`bot/handlers/admin.py:8646` `admin_forest_zone_set_pick`<br>`bot/handlers/admin.py:8659` `admin_forest_limit_set` | `bot/handlers/admin.py:8666` `admin_forest_zone_value` |

### `AdminEnemy` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `field` | `bot/handlers/admin.py:10768` `admin_enemies_field_pick` | `bot/handlers/admin.py:10774` `admin_enemies_field_value` |
| `photo` | `bot/handlers/admin.py:10825` `admin_enemies_photo_pick` | `bot/handlers/admin.py:10831` `admin_enemies_photo_value` |
| `onhit_value` | `bot/handlers/admin.py:6962` `source_enemy_effect_toggle` | `bot/handlers/admin.py:6968` `source_enemy_onhit_value` |
| `drop_chance` | `bot/handlers/admin.py:10985` `admin_enemies_drop_edit_chance`<br>`bot/handlers/admin.py:11059` `admin_enemies_drop_add_pick` | `bot/handlers/admin.py:11065` `admin_enemies_drop_chance_value` |
| `drop_qty` | `bot/handlers/admin.py:10998` `admin_enemies_drop_edit_qty`<br>`bot/handlers/admin.py:11086` `admin_enemies_drop_chance_value` | `bot/handlers/admin.py:11092` `admin_enemies_drop_qty_value` |
| `c_name` | `bot/handlers/admin.py:11131` `admin_enemies_new` | `bot/handlers/admin.py:11136` `admin_enemies_new_name` |
| `c_hp` | `bot/handlers/admin.py:11142` `admin_enemies_new_name` | `bot/handlers/admin.py:11147` `admin_enemies_new_hp` |
| `c_dmg` | `bot/handlers/admin.py:11153` `admin_enemies_new_hp` | `bot/handlers/admin.py:11158` `admin_enemies_new_dmg` |
| `c_dodge` | `bot/handlers/admin.py:11171` `admin_enemies_new_dmg` | `bot/handlers/admin.py:11176` `admin_enemies_new_dodge` |
| `c_chance` | `bot/handlers/admin.py:11182` `admin_enemies_new_dodge` | `bot/handlers/admin.py:11188` `admin_enemies_new_chance` |
| `c_loss_ap` | `bot/handlers/admin.py:11194` `admin_enemies_new_chance` | `bot/handlers/admin.py:11200` `admin_enemies_new_done` |

### `AdminCallsign` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:825` `admin_callsign_start` | `bot/handlers/admin.py:846` `admin_callsign_target_msg` |
| `value` | `bot/handlers/admin.py:602` `pickuser_cb`<br>`bot/handlers/admin.py:856` `admin_callsign_target_msg` | `bot/handlers/admin.py:867` `admin_callsign_value_msg` |

### `AdminWing` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:838` `admin_wing_start` | — |
| `value` | `bot/handlers/admin.py:613` `pickuser_cb` | — |

### `AdminStates` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:5871` `admin_states_menu` | `bot/handlers/admin.py:5880` `admin_states_target_text` |
| `action` | `bot/handlers/admin.py:574` `pickuser_cb`<br>`bot/handlers/admin.py:5886` `admin_states_target_text` | — |
| `state_key` | `bot/handlers/admin.py:5915` `admin_states_op` | — |
| `minutes` | `bot/handlers/admin.py:5940` `admin_states_key` | `bot/handlers/admin.py:5949` `admin_states_minutes`<br>`bot/handlers/admin.py:5970` `admin_states_minutes_bad` |

### `AdminPlayerLog` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:811` `admin_player_log_start` | `bot/handlers/admin.py:674` `admin_player_log_manual_msg` |

### `AdminSalary` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `amount` | `bot/handlers/admin.py:587` `pickuser_cb` | `bot/handlers/admin.py:6070` `admin_salary_amount` |

### `AdminLocation` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `action` | — | — |
| `target_id` | — | — |
| `key` | `bot/handlers/admin.py:9117` `loc_create` | `bot/handlers/admin.py:9381` `loc_step_key` |
| `name` | `bot/handlers/admin.py:9387` `loc_step_key` | `bot/handlers/admin.py:9392` `loc_step_name` |
| `set_name` | `bot/handlers/admin.py:9408` `loc_set_name` | `bot/handlers/admin.py:9419` `loc_step_set_name` |
| `description` | `bot/handlers/admin.py:9394` `loc_step_name`<br>`bot/handlers/admin.py:9433` `loc_step_set_name`<br>`bot/handlers/admin.py:9447` `loc_set_desc` | `bot/handlers/admin.py:9666` `loc_step_desc` |
| `mode` | `bot/handlers/admin.py:9213` `loc_set_mode`<br>`bot/handlers/admin.py:9677` `loc_step_desc` | `bot/handlers/admin.py:9226` `loc_mode_chosen` |
| `req_status` | `bot/handlers/admin.py:9239` `loc_mode_chosen`<br>`bot/handlers/admin.py:9248` `loc_mode_chosen`<br>`bot/handlers/admin.py:9257` `loc_set_status` | `bot/handlers/admin.py:9262` `loc_req_status_chosen` |
| `blocking` | `bot/handlers/admin.py:9245` `loc_mode_chosen`<br>`bot/handlers/admin.py:9276` `loc_req_status_chosen`<br>`bot/handlers/admin.py:9292` `loc_set_blocking` | `bot/handlers/admin.py:9297` `loc_blocking_chosen` |
| `preview` | `bot/handlers/admin.py:9703` `loc_glade_set`<br>`bot/handlers/admin.py:10031` `loc_fire_set`<br>`bot/handlers/admin.py:10079` `loc_clearing_set`<br>`bot/handlers/admin.py:10131` `loc_logging_set`<br>`bot/handlers/admin.py:10182` `loc_mine_set`<br>`bot/handlers/admin.py:10233` `loc_storage_set`<br>`bot/handlers/admin.py:10282` `loc_photo_set`<br>`bot/handlers/admin.py:10320` `loc_season_photo_set` | `bot/handlers/admin.py:10362` `loc_step_photo` |

### `AdminCityPhoto` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `photo` | `bot/handlers/admin.py:9735` `loc_city_fire` | `bot/handlers/admin.py:9996` `loc_city_fire_save` |

### `AdminCitySlotPhoto` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `photo` | `bot/handlers/admin.py:9805` `loc_city_slot` | `bot/handlers/admin.py:9815` `loc_city_slot_save` |

### `AdminLakeSlotPhoto` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `photo` | `bot/handlers/admin.py:9890` `loc_lake_slot` | `bot/handlers/admin.py:9900` `loc_lake_slot_save` |

### `AdminSnowDefPhoto` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `photo` | `bot/handlers/admin.py:9962` `loc_snowdef_slot` | `bot/handlers/admin.py:9972` `loc_snowdef_save` |

### `AdminDungeon` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target_id` | — | — |
| `photo_tod` | `bot/handlers/admin.py:6235` `dungeon_photo_set` | `bot/handlers/admin.py:6271` `dungeon_step_photo` |
| `enemy_id` | — | — |
| `enemy_field` | — | — |
| `enemy_value` | `bot/handlers/admin.py:6513` `dungeon_enemy_field_pick` | `bot/handlers/admin.py:6539` `dungeon_enemy_value` |
| `onhit_value` | `bot/handlers/admin.py:6886` `dungeon_enemy_effect_toggle` | `bot/handlers/admin.py:6892` `dungeon_enemy_onhit_value` |
| `drop_chance` | `bot/handlers/admin.py:1855` `add_item_photo`<br>`bot/handlers/admin.py:7142` `enemy_drop_pick_item`<br>`bot/handlers/admin.py:7225` `enemy_drop_set_chance` | `bot/handlers/admin.py:7547` `enemy_drop_chance_value` |
| `drop_qty` | `bot/handlers/admin.py:7248` `enemy_drop_set_qty`<br>`bot/handlers/admin.py:7556` `enemy_drop_chance_value` | `bot/handlers/admin.py:7562` `enemy_drop_qty_value` |
| `drop_item_photo` | `bot/handlers/admin.py:7293` `enemy_drop_item_photo` | `bot/handlers/admin.py:7302` `enemy_drop_item_photo_value` |
| `drop_item_desc` | `bot/handlers/admin.py:7347` `enemy_drop_item_desc` | `bot/handlers/admin.py:7356` `enemy_drop_item_desc_value` |
| `drop_item_field` | — | — |
| `drop_item_value` | `bot/handlers/admin.py:7445` `enemy_drop_item_stat_pick` | `bot/handlers/admin.py:7456` `enemy_drop_item_stat_value` |
| `pending_enemy_id` | — | — |

### `AdminFine` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `user_id` | `bot/handlers/admin.py:2935` `fines_new` | `bot/handlers/admin.py:2941` `fines_new_user` |
| `amount` | `bot/handlers/admin.py:528` `pickuser_cb`<br>`bot/handlers/admin.py:2957` `fines_new_user` | `bot/handlers/admin.py:2962` `fines_new_amount` |
| `reason` | `bot/handlers/admin.py:2969` `fines_new_amount` | `bot/handlers/admin.py:2974` `fines_new_reason` |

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
| `wait_exp_photo` | `bot/handlers/admin_clanphotos.py:142` `clanph_exp_cb` | `bot/handlers/admin_clanphotos.py:154` `clanph_exp_photo_save` |
| `wait_building_photo` | `bot/handlers/admin_clanphotos.py:361` `clanph_bset_cb` | `bot/handlers/admin_clanphotos.py:369` `clanph_building_photo_save` |
| `wait_construction_photo` | `bot/handlers/admin_clanphotos.py:186` `clanph_construction_cb` | `bot/handlers/admin_clanphotos.py:197` `clanph_construction_photo_save` |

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
| `wait_building_photo` | `bot/handlers/clan_hall.py:2203` `clan_hall_admphoto_cb` | `bot/handlers/clan_hall.py:2241` `clan_hall_admphoto_save` |
| `wait_construction_photo` | `bot/handlers/clan_hall.py:2234` `clan_hall_admconstphoto_cb` | `bot/handlers/clan_hall.py:2263` `clan_hall_admconstphoto_save` |
| `wait_expansion_photo` | `bot/handlers/clan_hall.py:2287` `clan_hall_admexphoto_cb` | `bot/handlers/clan_hall.py:2299` `clan_hall_admexphoto_save` |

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
| `in_dungeon` | `bot/handlers/dungeon.py:894` `contract_enter_confirm`<br>`bot/handlers/dungeon.py:965` `post_captain_menu`<br>`bot/handlers/dungeon.py:2364` `resv_deeper` | — |
| `in_combat` | — | — |
| `in_boss` | `bot/handlers/dungeon.py:2000` `show_boss` | — |
| `confirm_enter` | `bot/handlers/dungeon.py:829` `contract_enter` | — |
| `in_reservoir` | `bot/handlers/dungeon.py:2022` `resv_enter`<br>`bot/handlers/dungeon.py:2037` `resv_menu`<br>`bot/handlers/dungeon.py:2097` `resv_bait_set` | — |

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
| `photo` | `bot/handlers/kgb.py:392` `kgb_issue_go` | `bot/handlers/kgb.py:419` `kgb_photo_step`<br>`bot/handlers/kgb.py:429` `kgb_photo_wrong`<br>`bot/handlers/kgb.py:434` `kgb_photo_skip` |
| `series` | — | `bot/handlers/kgb.py:458` `kgb_text_step` |
| `number` | `bot/handlers/kgb.py:505` `kgb_confirm` | `bot/handlers/kgb.py:458` `kgb_text_step` |
| `full_name` | — | `bot/handlers/kgb.py:458` `kgb_text_step` |
| `position` | — | `bot/handlers/kgb.py:458` `kgb_text_step` |
| `rank` | — | `bot/handlers/kgb.py:458` `kgb_text_step` |
| `sex` | — | `bot/handlers/kgb.py:445` `kgb_sex_wrong`<br>`bot/handlers/kgb.py:480` `kgb_sex_step` |
| `marital` | — | `bot/handlers/kgb.py:458` `kgb_text_step` |
| `birth` | — | `bot/handlers/kgb.py:458` `kgb_text_step` |
| `issue` | — | `bot/handlers/kgb.py:458` `kgb_text_step` |
| `marks` | — | `bot/handlers/kgb.py:458` `kgb_text_step` |
| `confirm` | `bot/handlers/kgb.py:189` `_preview` | `bot/handlers/kgb.py:493` `kgb_confirm` |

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
| `waiting_photo` | `bot/handlers/profile.py:285` `set_photo` | `bot/handlers/profile.py:293` `process_photo` |
| `waiting_about` | `bot/handlers/profile.py:306` `edit_about` | `bot/handlers/profile.py:314` `process_about` |
| `waiting_callsign` | `bot/handlers/profile.py:823` `profile_callsign`<br>`bot/handlers/profile.py:835` `profile_callsign`<br>`bot/handlers/profile.py:958` `profile_callsign_buy` | `bot/handlers/profile.py:872` `profile_callsign_input` |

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
| `clanhph:` | 4 | `clanhph:buildings`, `clanhph:construction`, `clanhph:exp:shower_lvl4`, `clanhph:menu` |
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
| `kgb:` | 9 | `kgb:archive`, `kgb:cancel`, `kgb:confirm`, `kgb:issue`, `kgb:keep`, `kgb:menu`, `kgb:nophoto`, `kgb:sex:f`, `kgb:sex:m` |
| `kvp:` | 3 | `kvp:exit`, `kvp:resume`, `kvp:start` |
| `lib:` | 2 | `lib:menu`, `lib:no_access` |
| `libadmin:` | 3 | `libadmin:add`, `libadmin:list`, `libadmin:menu` |
| `loc:` | 26 | `loc:blocking:done`, `loc:blocking:none`, `loc:building_pick`, `loc:city_fire`, `loc:city_seasons`, `loc:clearing_set`, `loc:create`, `loc:edit_pick`, `loc:fire_set`, `loc:glade_set`, `loc:lake_seasons`, `loc:logging_set`, `loc:mine_set`, `loc:mode:all`, `loc:mode:exact`, `loc:mode:min`, `loc:photos`, `loc:photos:clear`, `loc:photos:clear_seasons`, `loc:set_blocking`, `loc:set_desc`, `loc:set_mode`, `loc:set_name`, `loc:set_status`, `loc:snowdef`, `loc:storage_set` |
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
| `snow:` | 6 | `snow:def`, `snow:fort_build`, `snow:make`, `snow:menu`, `snow:snowman_build`, `snow:throw` |
| `st:` | 7 | `st:create`, `st:delete`, `st:grant`, `st:legioner`, `st:list`, `st:more`, `st:revoke` |
| `st_op:` | 2 | `st_op:clear`, `st_op:set` |
| `storage:` | 4 | `storage:cats`, `storage:create`, `storage:menu`, `storage:noop` |
| `treasury:` | 3 | `treasury:debts`, `treasury:give`, `treasury:stats` |
| `vote:` | 2 | `vote:close_cancel`, `vote:create` |
| `wall:` | 2 | `wall:archive`, `wall:write` |
| `wing_set:` | 1 | `wing_set:none` |

## 3. Фильтры хендлеров `F.data`

### Точное совпадение (`F.data == "..."`)

- `admin:awards`: `bot/handlers/admin.py:4013`
- `admin:callsign`: `bot/handlers/admin.py:819`
- `admin:del_photo`: `bot/handlers/admin.py:793`
- `admin:dungeons`: `bot/handlers/admin.py:6133`
- `admin:enemies`: `bot/handlers/admin.py:10574`
- `admin:finance`: `bot/handlers/admin.py:2437`
- `admin:fishing`: `bot/handlers/admin.py:7916`
- `admin:forest`: `bot/handlers/admin.py:8479`
- `admin:locations`: `bot/handlers/admin.py:6105`
- `admin:logs`: `bot/handlers/admin.py:5667`
- `admin:menu`: `bot/handlers/admin.py:783`
- `admin:player_log`: `bot/handlers/admin.py:805`
- `admin:ranks`: `bot/handlers/admin.py:5557`
- `admin:reports`: `bot/handlers/admin.py:4736`
- `admin:reports_done`: `bot/handlers/admin.py:4793`
- `admin:reports_pending`: `bot/handlers/admin.py:4745`
- `admin:reports_rejected`: `bot/handlers/admin.py:4837`
- `admin:roles`: `bot/handlers/admin.py:3284`
- `admin:salaries`: `bot/handlers/admin.py:5974`
- `admin:saletax`: `bot/handlers/admin.py:2704`
- `admin:shop`: `bot/handlers/admin.py:934`
- `admin:states`: `bot/handlers/admin.py:5865`
- `admin:statuses`: `bot/handlers/admin.py:3518`
- `admin:storage`: `bot/handlers/admin.py:1009`
- `admin:tax`: `bot/handlers/admin.py:2667`
- `admin:treasury`: `bot/handlers/admin.py:2480`
- `admin:wing`: `bot/handlers/admin.py:832`
- `aw:ach`: `bot/handlers/admin.py:4071`
- `aw:create`: `bot/handlers/admin.py:4089`
- `aw:delete`: `bot/handlers/admin.py:4259`
- `aw:edit`: `bot/handlers/admin.py:4449`
- `aw:grant`: `bot/handlers/admin.py:4631`
- `aw:list`: `bot/handlers/admin.py:4050`
- `aw:revoke`: `bot/handlers/admin.py:4712`
- `aw_comment:skip`: `bot/handlers/admin.py:4669`
- `aw_confirm`: `bot/handlers/admin.py:4227`
- `back:main`: `bot/handlers/admin.py:5840`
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
- `cancel`: `bot/handlers/admin.py:5848`
- `city:business`: `bot/handlers/locations.py:262`
- `city:clans`: `bot/handlers/clans.py:92`
- `city:countryside`: `bot/handlers/locations.py:282`
- `city:dungeon`: `bot/handlers/dungeon.py:899`
- `city:library`: `bot/handlers/library.py:82`
- `city:menu`: `bot/handlers/start.py:189`
- `city:pilots`: `bot/handlers/pilots.py:102`
- `city:pilots:list`: `bot/handlers/pilots.py:129`
- `city:quarter`: `bot/handlers/locations.py:244`
- `city:vote`: `bot/handlers/polls.py:70`
- `clanh:noop`: `bot/handlers/clan_hall.py:2612`
- `clanhph:construction`: `bot/handlers/admin_clanphotos.py:180`
- `clanhph:menu`: `bot/handlers/admin_clanphotos.py:122`
- `clans:create_skip`: `bot/handlers/clans.py:816`
- `clans:noop`: `bot/handlers/clans.py:602`
- `clanshopadm:menu`: `bot/handlers/admin_shop_clan.py:103`
- `contracts:list`: `bot/handlers/dungeon.py:728`
- `del_item:back`: `bot/handlers/admin.py:1931`
- `duel:card:buy`: `bot/handlers/duel.py:230`
- `duel:help`: `bot/handlers/duel.py:219`
- `duel:list`: `bot/handlers/duel.py:262`
- `duel:menu`: `bot/handlers/duel.py:213`
- `duel:top`: `bot/handlers/duel.py:282`
- `dungeon:exit`: `bot/handlers/dungeon.py:2499`
- `dungeon:exit:cancel`: `bot/handlers/dungeon.py:2580`
- `dungeon:exit:confirm`: `bot/handlers/dungeon.py:2542`
- `dungeon:photos`: `bot/handlers/admin.py:6216`
- `dungeon:photos:clear`: `bot/handlers/admin.py:6260`
- `enemy:fi`: `bot/handlers/admin.py:10612`
- `field:drink`: `bot/handlers/admin.py:2217`
- `field:loot_only`: `bot/handlers/admin.py:2281`
- `field:market_ok`: `bot/handlers/admin.py:2261`
- `field:photo`: `bot/handlers/admin.py:2123`
- `field:weapon_effect`: `bot/handlers/admin.py:2143`
- `fin:manual`: `bot/handlers/admin.py:2788`
- `fines:list`: `bot/handlers/admin.py:2998`
- `fines:menu`: `bot/handlers/admin.py:2917`
- `fines:new`: `bot/handlers/admin.py:2928`
- `finh:open`: `bot/handlers/admin.py:3127`
- `fireevent:enter`: `bot/handlers/fire_event.py:763`
- `fireevent:go`: `bot/handlers/fire_event.py:920`
- `fireevent:potioncancel`: `bot/handlers/fire_event.py:1348`
- `fireevent:shop`: `bot/handlers/fire_event.py:868`
- `fireevent:souvenir`: `bot/handlers/fire_event.py:794`
- `fireph:menu`: `bot/handlers/admin_firephotos.py:73`
- `fish:recover`: `bot/handlers/fishing.py:552`
- `forest:addlist`: `bot/handlers/admin.py:8812`
- `forest:new`: `bot/handlers/admin.py:8965`
- `forest:zset:sold_daily_limit`: `bot/handlers/admin.py:8651`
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
- `kgb:archive`: `bot/handlers/kgb.py:284`
- `kgb:cancel`: `bot/handlers/kgb.py:517`
- `kgb:confirm`: `bot/handlers/kgb.py:492`
- `kgb:issue`: `bot/handlers/kgb.py:252`
- `kgb:keep`: `bot/handlers/kgb.py:396`
- `kgb:menu`: `bot/handlers/kgb.py:243`
- `kgb:nophoto`: `bot/handlers/kgb.py:433`
- `kvp:exit`: `bot/handlers/kvp.py:754`
- `kvp:resume`: `bot/handlers/kvp.py:304`
- `kvp:start`: `bot/handlers/kvp.py:264`
- `lib:menu`: `bot/handlers/library.py:141`
- `lib:no_access`: `bot/handlers/library.py:136`
- `libadmin:add`: `bot/handlers/library.py:288`
- `libadmin:list`: `bot/handlers/library.py:384`
- `libadmin:menu`: `bot/handlers/library.py:271`
- `loc:building_pick`: `bot/handlers/admin.py:9143`
- `loc:city_fire`: `bot/handlers/admin.py:9727`
- `loc:city_seasons`: `bot/handlers/admin.py:9753`
- `loc:clearing_clear`: `bot/handlers/admin.py:10103`
- `loc:clearing_set`: `bot/handlers/admin.py:10066`
- `loc:create`: `bot/handlers/admin.py:9111`
- `loc:edit_pick`: `bot/handlers/admin.py:9127`
- `loc:fire_set`: `bot/handlers/admin.py:10016`
- `loc:glade_clear`: `bot/handlers/admin.py:10053`
- `loc:glade_set`: `bot/handlers/admin.py:9689`
- `loc:lake_seasons`: `bot/handlers/admin.py:9838`
- `loc:logging_clear`: `bot/handlers/admin.py:10155`
- `loc:logging_set`: `bot/handlers/admin.py:10116`
- `loc:mine_clear`: `bot/handlers/admin.py:10206`
- `loc:mine_set`: `bot/handlers/admin.py:10168`
- `loc:photos`: `bot/handlers/admin.py:9615`
- `loc:photos:clear`: `bot/handlers/admin.py:10348`
- `loc:photos:clear_seasons`: `bot/handlers/admin.py:9638`
- `loc:set_blocking`: `bot/handlers/admin.py:9280`
- `loc:set_desc`: `bot/handlers/admin.py:9437`
- `loc:set_mode`: `bot/handlers/admin.py:9209`
- `loc:set_name`: `bot/handlers/admin.py:9398`
- `loc:set_status`: `bot/handlers/admin.py:9252`
- `loc:snowdef`: `bot/handlers/admin.py:9933`
- `loc:storage_clear`: `bot/handlers/admin.py:10257`
- `loc:storage_set`: `bot/handlers/admin.py:10219`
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
- `noop`: `bot/handlers/admin.py:5835`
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
- `prof:back`: `bot/handlers/profile.py:396`
- `profile`: `bot/handlers/profile.py:274`
- `profile:achievements`: `bot/handlers/profile.py:634`
- `profile:awards`: `bot/handlers/profile.py:610`
- `profile:callsign`: `bot/handlers/profile.py:808`
- `profile:callsign_buy`: `bot/handlers/profile.py:944`
- `profile:callsign_cancel`: `bot/handlers/profile.py:864`
- `profile:choose_status`: `bot/handlers/profile.py:332`
- `profile:edit_about`: `bot/handlers/profile.py:303`
- `profile:gender`: `bot/handlers/profile.py:372`
- `profile:notify_toggle`: `bot/handlers/profile.py:403`
- `profile:open`: `bot/handlers/profile.py:801`
- `profile:pilot_card`: `bot/handlers/profile.py:443`
- `profile:public_toggle`: `bot/handlers/profile.py:423`
- `profile:recipes`: `bot/handlers/profile.py:773`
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
- `rep:auto_approve_edit`: `bot/handlers/admin.py:5026`
- `rep:next`: `bot/handlers/admin.py:5530`
- `rep:pay_cap_edit`: `bot/handlers/admin.py:5065`
- `rep:speech`: `bot/handlers/representative.py:77`
- `rep:speech:delete`: `bot/handlers/representative.py:109`
- `rep:speech:write`: `bot/handlers/representative.py:89`
- `report:menu`: `bot/handlers/reports.py:52`
- `report:my_reports`: `bot/handlers/reports.py:404`
- `report:submit`: `bot/handlers/reports.py:62`
- `resv:recover`: `bot/handlers/dungeon.py:2312`
- `salary:choose`: `bot/handlers/admin.py:6032`
- `salary:pay`: `bot/handlers/admin.py:6044`
- `shop:catalog`: `bot/handlers/shop.py:234`
- `shop_admin:add`: `bot/handlers/admin.py:1442`
- `shop_admin:delete`: `bot/handlers/admin.py:1902`
- `shop_admin:edit`: `bot/handlers/admin.py:2025`
- `shop_admin:special_code`: `bot/handlers/admin.py:2745`
- `shop_del:cats`: `bot/handlers/admin.py:2019`
- `shop_edit:cats`: `bot/handlers/admin.py:2004`
- `snow:def`: `bot/handlers/snow.py:218`
- `snow:fort_build`: `bot/handlers/snow.py:227`
- `snow:make`: `bot/handlers/snow.py:73`
- `snow:menu`: `bot/handlers/snow.py:59`
- `snow:snowman_build`: `bot/handlers/snow.py:237`
- `snow:throw`: `bot/handlers/snow.py:87`
- `st:create`: `bot/handlers/admin.py:3572`
- `st:delete`: `bot/handlers/admin.py:3645`
- `st:grant`: `bot/handlers/admin.py:3848`
- `st:legioner`: `bot/handlers/admin.py:3793`
- `st:list`: `bot/handlers/admin.py:3555`
- `st:more`: `bot/handlers/admin.py:3994`
- `st:revoke`: `bot/handlers/admin.py:3914`
- `storage:cats`: `bot/handlers/admin.py:1028`
- `storage:create`: `bot/handlers/admin.py:1443`
- `storage:menu`: `bot/handlers/storage.py:89`
- `storage:noop`: `bot/handlers/admin.py:1023`
- `treasury:debts`: `bot/handlers/admin.py:2513`
- `treasury:give`: `bot/handlers/admin.py:2612`
- `treasury:stats`: `bot/handlers/admin.py:2560`
- `vote:close_cancel`: `bot/handlers/polls.py:332`
- `vote:create`: `bot/handlers/polls.py:224`
- `wall:archive`: `bot/handlers/wall.py:318`
- `wall:view`: `bot/handlers/wall.py:152`
- `wall:write`: `bot/handlers/wall.py:173`

### По префиксу (`F.data.startswith("...")`)

- `\d+$`: `bot/handlers/admin.py:1594`; `bot/handlers/admin.py:5948`; `bot/handlers/admin.py:8665`; `bot/handlers/reports.py:200`
- `\d{1,4}$`: `bot/handlers/market_contracts.py:218`
- `\d{1,7}$`: `bot/handlers/market_contracts.py:236`; `bot/handlers/reports.py:135`; `bot/handlers/reports.py:164`
- `act:`: `bot/handlers/admin.py:5742`
- `addreq:`: `bot/handlers/admin.py:1793`
- `aw_del:`: `bot/handlers/admin.py:4280`
- `aw_edit:`: `bot/handlers/admin.py:4469`
- `aw_ei:`: `bot/handlers/admin.py:4480`
- `aw_kind:`: `bot/handlers/admin.py:4602`
- `aw_pick:`: `bot/handlers/admin.py:4653`
- `awr_grant:`: `bot/handlers/admin.py:4720`
- `bait:set:`: `bot/handlers/fishing.py:198`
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
- `cat:`: `bot/handlers/admin.py:1515`
- `city/`: `bot/handlers/locations.py:93`
- `city:pilots:list:`: `bot/handlers/pilots.py:135`
- `clanh:admconstphoto:`: `bot/handlers/clan_hall.py:2226`
- `clanh:admexphoto:`: `bot/handlers/clan_hall.py:2273`
- `clanh:admnophoto:`: `bot/handlers/clan_hall.py:2211`
- `clanh:admphoto:`: `bot/handlers/clan_hall.py:2192`
- `clanh:bitem:`: `bot/handlers/clan_hall.py:1278`
- `clanh:buy:`: `bot/handlers/clan_hall.py:1321`
- `clanh:cancel:`: `bot/handlers/clan_hall.py:2058`
- `clanh:choose:`: `bot/handlers/clan_hall.py:2027`
- `clanh:craft:`: `bot/handlers/clan_hall.py:1649`
- `clanh:donate:`: `bot/handlers/clan_hall.py:2353`
- `clanh:expchoose:`: `bot/handlers/clan_hall.py:1516`
- `clanh:expinstall:`: `bot/handlers/clan_hall.py:1529`
- `clanh:expmanage:`: `bot/handlers/clan_hall.py:1505`
- `clanh:expup:`: `bot/handlers/clan_hall.py:1547`
- `clanh:give:`: `bot/handlers/clan_hall.py:2399`
- `clanh:hall:`: `bot/handlers/clan_hall.py:2007`
- `clanh:harvest:`: `bot/handlers/clan_hall.py:1944`
- `clanh:harvestall:`: `bot/handlers/clan_hall.py:1976`
- `clanh:inside:`: `bot/handlers/clan_hall.py:2134`
- `clanh:item:`: `bot/handlers/clan_hall.py:2368`
- `clanh:libgive:`: `bot/handlers/clan_hall.py:1389`
- `clanh:log:`: `bot/handlers/clan_hall.py:2448`
- `clanh:mushproc:`: `bot/handlers/clan_hall.py:1801`
- `clanh:mushrooms:`: `bot/handlers/clan_hall.py:1784`
- `clanh:plant:`: `bot/handlers/clan_hall.py:1920`
- `clanh:plantlist:`: `bot/handlers/clan_hall.py:1872`
- `clanh:recipe:`: `bot/handlers/clan_hall.py:1580`
- `clanh:shower:`: `bot/handlers/clan_hall.py:1836`
- `clanh:start:`: `bot/handlers/clan_hall.py:2072`
- `clanh:startfull:`: `bot/handlers/clan_hall.py:2101`
- `clanh:storage:`: `bot/handlers/clan_hall.py:2326`
- `clanh:tree_essence:`: `bot/handlers/clan_hall.py:1163`
- `clanh:tree_essence_inv:`: `bot/handlers/clan_hall.py:1198`
- `clanh:tree_essence_store:`: `bot/handlers/clan_hall.py:1226`
- `clanh:tree_medit:`: `bot/handlers/clan_hall.py:1147`
- `clanh:upgrade:`: `bot/handlers/clan_hall.py:2043`
- `clanh:use:`: `bot/handlers/clan_hall.py:1563`
- `clanh:wd:`: `bot/handlers/clan_hall.py:2511`
- `clanh:wditem:`: `bot/handlers/clan_hall.py:2529`
- `clanh:wdtake:`: `bot/handlers/clan_hall.py:2563`
- `clanhier:`: `bot/handlers/clans.py:291`
- `clanhph:bclan:`: `bot/handlers/admin_clanphotos.py:323`
- `clanhph:bclr:`: `bot/handlers/admin_clanphotos.py:334`
- `clanhph:bset:`: `bot/handlers/admin_clanphotos.py:347`
- `clanhph:buildings`: `bot/handlers/admin_clanphotos.py:244`
- `clanhph:exp:`: `bot/handlers/admin_clanphotos.py:131`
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
- `confirm_del_photo:`: `bot/handlers/admin.py:913`
- `contract:enter:\d+$`: `bot/handlers/dungeon.py:800`
- `contract:enter:confirm:`: `bot/handlers/dungeon.py:840`
- `contract:pick:`: `bot/handlers/dungeon.py:756`
- `del_item:`: `bot/handlers/admin.py:1916`
- `drinksel:`: `bot/handlers/admin.py:1548`
- `duel:accept:`: `bot/handlers/duel.py:388`
- `duel:atk:`: `bot/handlers/duel.py:518`
- `duel:cancel:`: `bot/handlers/duel.py:362`
- `duel:decline:`: `bot/handlers/duel.py:374`
- `duel:def:`: `bot/handlers/duel.py:533`
- `duel:invite:`: `bot/handlers/duel.py:300`
- `duel:leave:`: `bot/handlers/duel.py:440`
- `dungeon:attack:`: `bot/handlers/dungeon.py:1313`
- `dungeon:continue:`: `bot/handlers/dungeon.py:1128`
- `dungeon:edit:`: `bot/handlers/admin.py:6153`
- `dungeon:enemies`: `bot/handlers/admin.py:6451`
- `dungeon:enemy:`: `bot/handlers/admin.py:6487`
- `dungeon:escape:`: `bot/handlers/dungeon.py:1926`
- `dungeon:photo_set:`: `bot/handlers/admin.py:6225`
- `dungeon:use_slot:`: `bot/handlers/dungeon.py:1635`
- `eddrop:`: `bot/handlers/admin.py:7173`
- `eddrop_del:`: `bot/handlers/admin.py:7259`
- `eddrop_desc:`: `bot/handlers/admin.py:7331`
- `eddrop_photo:`: `bot/handlers/admin.py:7277`
- `eddrop_set_ch:`: `bot/handlers/admin.py:7214`
- `eddrop_set_q:`: `bot/handlers/admin.py:7237`
- `eddrop_stat:`: `bot/handlers/admin.py:7426`
- `eddrop_stats:`: `bot/handlers/admin.py:7387`
- `eddrop_weff:`: `bot/handlers/admin.py:7489`
- `eddrop_weff_set:`: `bot/handlers/admin.py:7511`
- `edit_item:`: `bot/handlers/admin.py:2034`
- `editem_add:`: `bot/handlers/admin.py:7125`
- `editem_new:`: `bot/handlers/admin.py:7150`
- `editem_pick:`: `bot/handlers/admin.py:7080`
- `editset:drink:`: `bot/handlers/admin.py:2240`
- `editset:weff:`: `bot/handlers/admin.py:2159`
- `enemy:card:`: `bot/handlers/admin.py:10747`
- `enemy:dcard:`: `bot/handlers/admin.py:10674`
- `enemy:del:`: `bot/handlers/admin.py:10873`
- `enemy:dn:\d+$`: `bot/handlers/admin.py:10584`
- `enemy:dropadd:`: `bot/handlers/admin.py:11050`
- `enemy:dropch:`: `bot/handlers/admin.py:10977`
- `enemy:dropdel:`: `bot/handlers/admin.py:11003`
- `enemy:dropedit:`: `bot/handlers/admin.py:10939`
- `enemy:dropitem:`: `bot/handlers/admin.py:11015`
- `enemy:dropq:`: `bot/handlers/admin.py:10990`
- `enemy:drops:`: `bot/handlers/admin.py:10929`
- `enemy:effects:\d+$`: `bot/handlers/admin.py:6842`
- `enemy:fld:`: `bot/handlers/admin.py:10757`
- `enemy:fx:src:`: `bot/handlers/admin.py:6915`
- `enemy:fx:tog:\d+:\d+$`: `bot/handlers/admin.py:6861`
- `enemy:fxt:`: `bot/handlers/admin.py:6935`
- `enemy:list:[a-z]+:[\w-]+$`: `bot/handlers/admin.py:10632`
- `enemy:new:`: `bot/handlers/admin.py:11124`
- `enemy:photo:`: `bot/handlers/admin.py:10817`
- `enemy:res:\d+$`: `bot/handlers/admin.py:6788`
- `enemy:res:tog:\d+:\d+$`: `bot/handlers/admin.py:6804`
- `enemy:tog:`: `bot/handlers/admin.py:10854`
- `enemy_drops:`: `bot/handlers/admin.py:7067`
- `enemy_field:`: `bot/handlers/admin.py:6500`
- `eqequip:[a-z0-9_]+:\d+$`: `bot/handlers/inventory.py:535`
- `eqlock:[a-z0-9_]+$`: `bot/handlers/inventory.py:523`
- `eqpart:`: `bot/handlers/admin.py:1626`
- `eqslot:[a-z0-9_]+$`: `bot/handlers/inventory.py:528`
- `equnequip:[a-z0-9_]+$`: `bot/handlers/inventory.py:567`
- `field:`: `bot/handlers/admin.py:2345`
- `field:required_status`: `bot/handlers/admin.py:2073`
- `field_req:`: `bot/handlers/admin.py:2106`
- `fin:`: `bot/handlers/admin.py:2801`
- `fine:part:`: `bot/handlers/bank.py:574`
- `fine:payall:`: `bot/handlers/bank.py:563`
- `fines:cancel:`: `bot/handlers/admin.py:3023`
- `finh:h:`: `bot/handlers/admin.py:3162`
- `finh:list:`: `bot/handlers/admin.py:3138`
- `finh:u:`: `bot/handlers/admin.py:3150`
- `finuser:`: `bot/handlers/admin.py:2876`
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
- `fish:bait:\d+$`: `bot/handlers/fishing.py:566`
- `fish:bait:set:\d+:[a-z]+$`: `bot/handlers/fishing.py:608`
- `fish:cast:\d+$`: `bot/handlers/fishing.py:618`
- `fish:lake:\d+$`: `bot/handlers/fishing.py:545`
- `fishbuy:`: `bot/handlers/shop.py:847`
- `fishcatch:`: `bot/handlers/inventory.py:1405`
- `fishgo:`: `bot/handlers/inventory.py:1656`
- `fishing:addfish:`: `bot/handlers/admin.py:8084`
- `fishing:addlist:`: `bot/handlers/admin.py:8054`
- `fishing:del:`: `bot/handlers/admin.py:8107`
- `fishing:fish:`: `bot/handlers/admin.py:7974`
- `fishing:junk:`: `bot/handlers/admin.py:7663`
- `fishing:kind:`: `bot/handlers/admin.py:7988`
- `fishing:market:`: `bot/handlers/admin.py:8010`
- `fishing:new:`: `bot/handlers/admin.py:8132`
- `fishing:new_super:`: `bot/handlers/admin.py:8235`
- `fishing:super:`: `bot/handlers/admin.py:8032`
- `fishing:water:`: `bot/handlers/admin.py:7936`
- `fishing_field:`: `bot/handlers/admin.py:8294`
- `fishing_j:`: `bot/handlers/admin.py:7720`
- `fishing_jx:del:`: `bot/handlers/admin.py:7816`
- `fishing_jx:new:`: `bot/handlers/admin.py:7837`
- `fishing_jx:pick:`: `bot/handlers/admin.py:7789`
- `fishing_jx:pool:`: `bot/handlers/admin.py:7760`
- `fishmarket:`: `bot/handlers/inventory.py:1558`
- `fishoffer:`: `bot/handlers/shop.py:772`
- `fishprice:`: `bot/handlers/inventory.py:1638`
- `fishsell:`: `bot/handlers/inventory.py:1714`
- `fishuse:`: `bot/handlers/inventory.py:1413`
- `forest:add:`: `bot/handlers/admin.py:8837`
- `forest:area:\d+:(glade|clearing)$`: `bot/handlers/forest.py:448`
- `forest:battle:flee:\d+$`: `bot/handlers/forest.py:1195`
- `forest:battle:hit:\d+$`: `bot/handlers/forest.py:992`
- `forest:berry:\d+:(glade|clearing)$`: `bot/handlers/forest.py:721`
- `forest:card:`: `bot/handlers/admin.py:8751`
- `forest:cast:\d+(?::(glade|clearing))?$`: `bot/handlers/forest.py:532`
- `forest:del:`: `bot/handlers/admin.py:8856`
- `forest:kind:`: `bot/handlers/admin.py:8765`
- `forest:market:`: `bot/handlers/admin.py:8790`
- `forest:new_kind:`: `bot/handlers/admin.py:9045`
- `forest:zadd:(glade|clearing):\d+$`: `bot/handlers/admin.py:8617`
- `forest:zaddlist:(glade|clearing)$`: `bot/handlers/admin.py:8590`
- `forest:zchance:(glade|clearing):\d+$`: `bot/handlers/admin.py:8563`
- `forest:zdel:(glade|clearing):\d+$`: `bot/handlers/admin.py:8578`
- `forest:zone:(glade|clearing)$`: `bot/handlers/admin.py:8489`
- `forest:zset:(glade|clearing):(\w+)$`: `bot/handlers/admin.py:8629`
- `forest_field:`: `bot/handlers/admin.py:8877`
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
- `kgb:arch:`: `bot/handlers/kgb.py:293`
- `kgb:archcard:`: `bot/handlers/kgb.py:322`
- `kgb:go:`: `bot/handlers/kgb.py:373`
- `kgb:pick:`: `bot/handlers/kgb.py:268`
- `kgb:sex:`: `bot/handlers/kgb.py:479`
- `kgb:user:`: `bot/handlers/kgb.py:351`
- `kvp:attack:`: `bot/handlers/kvp.py:532`
- `kvp:attempt:`: `bot/handlers/kvp.py:457`
- `kvp:continue:`: `bot/handlers/kvp.py:426`
- `libadmin_del:`: `bot/handlers/library.py:409`
- `libadmin_sec:`: `bot/handlers/library.py:297`
- `libbook:`: `bot/handlers/library.py:204`
- `libdl:`: `bot/handlers/library.py:249`
- `libsec:[a-z]+$`: `bot/handlers/library.py:178`
- `loc:blocking:`: `bot/handlers/admin.py:9296`
- `loc:building:`: `bot/handlers/admin.py:9185`
- `loc:city_season:`: `bot/handlers/admin.py:9775`
- `loc:city_slot:`: `bot/handlers/admin.py:9795`
- `loc:edit:`: `bot/handlers/admin.py:9159`
- `loc:lake_season:`: `bot/handlers/admin.py:9860`
- `loc:lake_slot:`: `bot/handlers/admin.py:9880`
- `loc:mode:`: `bot/handlers/admin.py:9225`
- `loc:photo_set:`: `bot/handlers/admin.py:10270`
- `loc:req_status:`: `bot/handlers/admin.py:9261`
- `loc:season:(winter|spring|summer|autumn)$`: `bot/handlers/admin.py:9625`
- `loc:season_clear:(winter|spring|summer|autumn)$`: `bot/handlers/admin.py:9651`
- `loc:season_photo_set:(winter|spring|summer|autumn):(dawn|day|sunset|night)$`: `bot/handlers/admin.py:10307`
- `loc:snowdef_slot:`: `bot/handlers/admin.py:9951`
- `location:enter:`: `bot/handlers/locations.py:113`
- `location:preview:`: `bot/handlers/locations.py:42`
- `locstat:`: `bot/handlers/admin.py:5801`
- `logsite:battle:flee:\d+$`: `bot/handlers/logging_site.py:1056`
- `logsite:battle:hit:\d+$`: `bot/handlers/logging_site.py:857`
- `logsite:chop:\d+$`: `bot/handlers/logging_site.py:456`
- `logsite:fire:(1|all):\d+$`: `bot/handlers/logging_site.py:711`
- `logsite:menu:\d+$`: `bot/handlers/logging_site.py:441`
- `logsite:mill:\d+$`: `bot/handlers/logging_site.py:598`
- `logsite:plank:(1|all):\d+$`: `bot/handlers/logging_site.py:651`
- `lootonly:`: `bot/handlers/admin.py:1768`
- `marketok:`: `bot/handlers/admin.py:1746`
- `mine:battle:flee:\d+$`: `bot/handlers/mine.py:844`
- `mine:battle:hit:\d+$`: `bot/handlers/mine.py:691`
- `mine:deeper:\d+$`: `bot/handlers/mine.py:421`
- `mine:dig2:\d+$`: `bot/handlers/mine.py:440`
- `mine:dig:\d+$`: `bot/handlers/mine.py:505`
- `mine:level:\d+$`: `bot/handlers/mine.py:372`
- `mine:menu:\d+$`: `bot/handlers/mine.py:365`
- `mkt:cancel:\d+$`: `bot/handlers/market_contracts.py:145`
- `mkt:close:\d+$`: `bot/handlers/market_contracts.py:134`
- `mkt:newcat:[^:]+:\d+$`: `bot/handlers/market_contracts.py:175`
- `mkt:pick:\d+$`: `bot/handlers/market_contracts.py:203`
- `mkt:view:\d+$`: `bot/handlers/market_contracts.py:102`
- `mollusk:flee:\d+$`: `bot/handlers/dungeon.py:491`
- `mollusk:hit:\d+$`: `bot/handlers/dungeon.py:373`
- `mvd:arch:`: `bot/handlers/mvd.py:95`
- `mvd:archive:`: `bot/handlers/mvd.py:45`
- `news:(?:off|(?:dis)?allow:-?\d+|chat:-?\d+:-?\d+|topic:-?\d+:-?\d+)$`: `bot/handlers/admin.py:3457`
- `news:arch:\d+$`: `bot/handlers/news.py:182`
- `news:del:`: `bot/handlers/news.py:476`
- `news:delconf:`: `bot/handlers/news.py:498`
- `news:edit:`: `bot/handlers/news.py:403`
- `news:view:`: `bot/handlers/news.py:199`
- `nii:set:`: `bot/handlers/nii.py:319`
- `nii:view:`: `bot/handlers/nii.py:284`
- `offercancel:fish:`: `bot/handlers/shop.py:1028`
- `offercancel:item:`: `bot/handlers/shop.py:1033`
- `page`: `bot/handlers/admin.py:465`
- `park:admin:del:`: `bot/handlers/park.py:390`
- `park:admin:delyes:`: `bot/handlers/park.py:410`
- `park:admin:edit:`: `bot/handlers/park.py:478`
- `park:adminedit:f:`: `bot/handlers/park.py:496`
- `park:statue:`: `bot/handlers/park.py:257`
- `pickuser:`: `bot/handlers/admin.py:456`
- `pollarch:day:\d{4}-\d{2}-\d{2}(?::\d+)?$`: `bot/handlers/poll_archive.py:176`
- `pollarch:days:\d+$`: `bot/handlers/poll_archive.py:154`
- `prod:`: `bot/handlers/admin.py:1706`
- `prof_sel_status:`: `bot/handlers/profile.py:357`
- `profile:award:`: `bot/handlers/profile.py:642`
- `profile:awards:(ach|awd)$`: `bot/handlers/profile.py:618`
- `profile:gender_set:`: `bot/handlers/profile.py:385`
- `profile:recipe:\d+$`: `bot/handlers/profile.py:788`
- `profile:recipes:\d+$`: `bot/handlers/profile.py:780`
- `rank_pick:`: `bot/handlers/admin.py:5634`
- `rank_promote:`: `bot/handlers/admin.py:5593`
- `rar:`: `bot/handlers/admin.py:1506`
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
- `rep:nav:`: `bot/handlers/admin.py:5519`
- `rep_fix:`: `bot/handlers/admin.py:5256`
- `rep_no:`: `bot/handlers/admin.py:5446`
- `rep_ok:`: `bot/handlers/admin.py:5373`
- `rep_rej_del:`: `bot/handlers/admin.py:4974`
- `rep_rej_del_ok:`: `bot/handlers/admin.py:5002`
- `rep_rej_list:`: `bot/handlers/admin.py:4925`
- `rep_rej_view:`: `bot/handlers/admin.py:4938`
- `report:my:`: `bot/handlers/reports.py:399`
- `report:view:`: `bot/handlers/reports.py:411`
- `resv:bait:\d+$`: `bot/handlers/dungeon.py:2041`
- `resv:bait:set:\d+:[a-z]+$`: `bot/handlers/dungeon.py:2082`
- `resv:cast:\d+$`: `bot/handlers/dungeon.py:2101`
- `resv:deeper:\d+$`: `bot/handlers/dungeon.py:2341`
- `resv:enter:\d+$`: `bot/handlers/dungeon.py:2003`
- `resv:eq:\d+$`: `bot/handlers/dungeon.py:2374`
- `resv:eqclear:[a-z0-9_]+:\d+$`: `bot/handlers/dungeon.py:2476`
- `resv:eqset:[a-z0-9_]+:\d+:\d+$`: `bot/handlers/dungeon.py:2453`
- `resv:eqslot:[a-z0-9_]+:\d+$`: `bot/handlers/dungeon.py:2407`
- `resv:menu:\d+$`: `bot/handlers/dungeon.py:2027`
- `role:`: `bot/handlers/admin.py:3370`
- `rolop:`: `bot/handlers/admin.py:3321`
- `shop_del:cat:`: `bot/handlers/admin.py:2010`
- `shop_edit:cat:`: `bot/handlers/admin.py:1995`
- `shopcat:[^:]+$`: `bot/handlers/shop.py:254`
- `shopcat:[^:]+:\d+$`: `bot/handlers/shop.py:347`
- `shopitem:`: `bot/handlers/shop.py:358`
- `snow:pick:`: `bot/handlers/snow.py:109`
- `st_del:`: `bot/handlers/admin.py:3664`
- `st_key:`: `bot/handlers/admin.py:5933`
- `st_op:`: `bot/handlers/admin.py:5900`
- `st_pick:`: `bot/handlers/admin.py:3949`
- `st_rev:`: `bot/handlers/admin.py:3879`
- `storage:auto:`: `bot/handlers/admin.py:1212`
- `storage:auto_target:`: `bot/handlers/admin.py:1253`
- `storage:auto_toggle:`: `bot/handlers/admin.py:1228`
- `storage:cat:`: `bot/handlers/admin.py:1041`
- `storage:item:`: `bot/handlers/admin.py:1074`
- `storage:page:`: `bot/handlers/admin.py:1060`
- `storage:purge:`: `bot/handlers/admin.py:1368`
- `storage:restock:`: `bot/handlers/admin.py:1300`
- `storage:shoplim:`: `bot/handlers/admin.py:1166`
- `toggle:`: `bot/handlers/admin.py:9301`
- `vote:cast:`: `bot/handlers/polls.py:163`
- `vote:close:`: `bot/handlers/polls.py:287`
- `vote:close_confirm:`: `bot/handlers/polls.py:310`
- `vote:results:`: `bot/handlers/polls.py:185`
- `vote:show:`: `bot/handlers/polls.py:109`
- `wall:archpage:\d+$`: `bot/handlers/wall.py:341`
- `wall:archread:\d+(?::\d+)?$`: `bot/handlers/wall.py:360`
- `wall:delete:\d+$`: `bot/handlers/wall.py:227`
- `wall:page:\d+$`: `bot/handlers/wall.py:159`
- `weff:`: `bot/handlers/admin.py:1639`
- `wing_set:`: `bot/handlers/admin.py:888`
- `Испорченн`: `bot/handlers/dungeon.py:1842`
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

