# Карта FSM-состояний и callback-неймспейсов N.O.R.D.

> **Сгенерировано** `tools/export_states.py`. Не редактировать вручную —
> правь код и перегенерируй: `.venv\Scripts\python.exe tools/export_states.py`.
>
> Назначение: единый обзор всех `StatesGroup`, где они ставятся и где ловятся,
> а также реестр `callback_data` — чтобы не допускать конфликтов меню/хендлеров.

Всего классов состояний: **70**; полей-состояний: **270**; уникальных `callback_data`: **346**.

## 1. Классы состояний по модулям

### `AdminAddItem` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `name` | `bot/handlers/admin.py:1484` `shop_admin_add`<br>`bot/handlers/admin.py:7433` `enemy_drop_new_item` | `bot/handlers/admin.py:1492` `add_item_name` |
| `desc` | `bot/handlers/admin.py:1494` `add_item_name` | `bot/handlers/admin.py:1500` `add_item_desc` |
| `price` | `bot/handlers/admin.py:1503` `add_item_desc` | `bot/handlers/admin.py:1509` `add_item_price` |
| `sell_price` | `bot/handlers/admin.py:1519` `add_item_price` | `bot/handlers/admin.py:1525` `add_item_sell_price` |
| `rarity` | `bot/handlers/admin.py:1537` `add_item_sell_price` | — |
| `category` | `bot/handlers/admin.py:1546` `add_item_rarity` | — |
| `drink` | `bot/handlers/admin.py:1569` `add_item_category` | — |
| `plant_name` | `bot/handlers/admin.py:1558` `add_item_category` | `bot/handlers/admin.py:1594` `add_item_plant_name` |
| `stock` | `bot/handlers/admin.py:1578` `add_item_category`<br>`bot/handlers/admin.py:1588` `add_item_drink_choice`<br>`bot/handlers/admin.py:1597` `add_item_plant_name` | `bot/handlers/admin.py:1603` `add_item_stock` |
| `stats` | `bot/handlers/admin.py:1617` `add_item_stock`<br>`bot/handlers/admin.py:1622` `add_item_stock` | `bot/handlers/admin.py:1630` `add_item_stats`<br>`bot/handlers/admin.py:1670` `add_item_stats_bad` |
| `equip_slot` | `bot/handlers/admin.py:1647` `add_item_stats` | — |
| `weapon_effect` | `bot/handlers/admin.py:1635` `add_item_stats` | — |
| `weapon_effect_chance` | `bot/handlers/admin.py:1683` `add_item_weapon_effect_cb` | `bot/handlers/admin.py:1692` `add_item_weapon_effect_chance` |
| `weapon_effect_dmg` | `bot/handlers/admin.py:1704` `add_item_weapon_effect_chance` | `bot/handlers/admin.py:1716` `add_item_weapon_effect_dmg` |
| `producer` | `bot/handlers/admin.py:1731` `_go_add_item_producer` | — |
| `producer_user` | `bot/handlers/admin.py:1746` `add_item_producer` | `bot/handlers/admin.py:1758` `add_item_producer_user` |
| `market` | `bot/handlers/admin.py:1769` `_go_add_item_market` | — |
| `loot` | `bot/handlers/admin.py:1791` `_go_add_item_loot` | — |
| `status` | `bot/handlers/admin.py:1819` `_go_add_item_status` | — |
| `photo` | `bot/handlers/admin.py:1838` `add_item_status_cb` | `bot/handlers/admin.py:1846` `add_item_photo` |

### `AdminSaleTax` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `percent` | `bot/handlers/admin.py:2760` `admin_saletax_view` | `bot/handlers/admin.py:2774` `admin_saletax_set` |

### `AdminSpecialCode` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `code` | `bot/handlers/admin.py:2802` `admin_special_code_view` | `bot/handlers/admin.py:2817` `admin_special_code_set` |

### `AdminEditItem` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `item_id` | — | — |
| `field` | `bot/handlers/admin.py:2074` `edit_item_pick` | — |
| `value` | `bot/handlers/admin.py:2407` `edit_item_field` | `bot/handlers/admin.py:2418` `edit_item_value` |
| `photo` | `bot/handlers/admin.py:2168` `edit_item_field_photo` | `bot/handlers/admin.py:2237` `edit_item_photo` |

### `AdminFinance` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:2843` `finance_manual`<br>`bot/handlers/admin.py:2865` `finance_pick` | `bot/handlers/admin.py:3250` `finance_target` |
| `currency` | — | — |
| `amount` | `bot/handlers/admin.py:533` `pickuser_cb`<br>`bot/handlers/admin.py:2935` `finance_pick_user`<br>`bot/handlers/admin.py:3257` `finance_target` | `bot/handlers/admin.py:3265` `finance_amount` |

### `AdminTreasury` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `amount` | `bot/handlers/admin.py:2667` `treasury_give` | `bot/handlers/admin.py:2677` `treasury_amount` |
| `target` | `bot/handlers/admin.py:2693` `treasury_amount` | `bot/handlers/admin.py:2699` `treasury_target_manual` |

### `AdminStorageRestock` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `amount` | `bot/handlers/admin.py:1349` `storage_restock` | `bot/handlers/admin.py:1363` `storage_restock_amount` |

### `AdminRestockAuto` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:1278` `storage_auto_toggle`<br>`bot/handlers/admin.py:1301` `storage_auto_target` | `bot/handlers/admin.py:1309` `storage_auto_target_value` |

### `AdminShopLimit` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `value` | `bot/handlers/admin.py:1214` `storage_shop_limit_ask` | `bot/handlers/admin.py:1223` `storage_shop_limit_value` |

### `AdminStorageDelete` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `confirm` | `bot/handlers/admin.py:1418` `storage_purge` | `bot/handlers/admin.py:1432` `storage_purge_confirm` |

### `AdminTax` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `percent` | `bot/handlers/admin.py:2723` `admin_tax_view` | `bot/handlers/admin.py:2735` `admin_tax_set` |

### `AdminReportAutoApprove` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `value` | `bot/handlers/admin.py:5302` `report_auto_approve_edit_cb` | `bot/handlers/admin.py:5315` `report_auto_approve_edit_value` |

### `AdminReportPayCap` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `value` | `bot/handlers/admin.py:5341` `report_pay_cap_edit_cb` | `bot/handlers/admin.py:5356` `report_pay_cap_edit_value` |

### `AdminReportFix` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `daily` | `bot/handlers/admin.py:5542` `report_fix_start` | `bot/handlers/admin.py:5555` `report_fix_daily` |
| `total` | `bot/handlers/admin.py:5569` `report_fix_daily` | `bot/handlers/admin.py:5583` `report_fix_total` |

### `AdminReportReject` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `reason` | `bot/handlers/admin.py:5729` `report_reject` | `bot/handlers/admin.py:5737` `report_reject_reason` |

### `AdminRoles` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:3369` `admin_roles`<br>`bot/handlers/admin.py:3381` `roles_revoke_ask` | `bot/handlers/admin.py:3425` `roles_target` |
| `action` | `bot/handlers/admin.py:536` `pickuser_cb`<br>`bot/handlers/admin.py:3431` `roles_target` | — |
| `role` | `bot/handlers/admin.py:3449` `roles_action` | — |

### `AdminStatuses` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `name` | `bot/handlers/admin.py:3700` `status_create_start` | `bot/handlers/admin.py:3708` `status_create_name` |
| `tag` | `bot/handlers/admin.py:3710` `status_create_name` | `bot/handlers/admin.py:3719` `status_create_tag` |
| `level` | `bot/handlers/admin.py:3726` `status_create_tag` | `bot/handlers/admin.py:3736` `status_create_level` |
| `desc` | `bot/handlers/admin.py:3747` `status_create_level` | `bot/handlers/admin.py:3753` `status_create_desc` |
| `target` | `bot/handlers/admin.py:3977` `status_grant_target`<br>`bot/handlers/admin.py:4046` `status_revoke_target` | `bot/handlers/admin.py:3987` `status_grant_target_msg` |
| `grant_action` | — | — |
| `status_pick` | `bot/handlers/admin.py:559` `pickuser_cb`<br>`bot/handlers/admin.py:568` `pickuser_cb`<br>`bot/handlers/admin.py:3998` `status_grant_target_msg`<br>`bot/handlers/admin.py:4130` `status_grant_more` | — |
| `item_pick` | — | — |
| `item_status` | — | — |

### `AdminAwards` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `name` | `bot/handlers/admin.py:4274` `award_create_start` | `bot/handlers/admin.py:4335` `award_create_name` |
| `desc` | `bot/handlers/admin.py:4341` `award_create_name` | `bot/handlers/admin.py:4349` `award_create_desc` |
| `emoji` | `bot/handlers/admin.py:4352` `award_create_desc` | `bot/handlers/admin.py:4360` `award_create_emoji` |
| `image` | `bot/handlers/admin.py:4364` `award_create_emoji` | `bot/handlers/admin.py:4372` `award_create_image` |
| `bonus` | `bot/handlers/admin.py:4326` `_award_ask_bonus` | `bot/handlers/admin.py:4385` `award_create_bonus` |
| `preview` | `bot/handlers/admin.py:4311` `_award_ask_bonus` | — |
| `target` | `bot/handlers/admin.py:4811` `award_grant_target`<br>`bot/handlers/admin.py:4834` `_grant_add_target`<br>`bot/handlers/admin.py:4852` `award_grant_add_more`<br>`bot/handlers/admin.py:4863` `award_grant_back` | `bot/handlers/admin.py:4878` `award_grant_target_msg` |
| `award_pick` | `bot/handlers/admin.py:4984` `award_revoke_pick_user` | — |
| `comment` | `bot/handlers/admin.py:4891` `award_grant_pick` | `bot/handlers/admin.py:4908` `award_grant_comment` |
| `edit_value` | `bot/handlers/admin.py:4674` `award_edit_field_pick` | `bot/handlers/admin.py:4698` `award_edit_value` |

### `AdminFishing` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `water` | — | — |
| `wf_id` | — | — |
| `value` | `bot/handlers/admin.py:8001` `admin_fishing_junk_field_pick`<br>`bot/handlers/admin.py:8575` `admin_fishing_field_pick` | `bot/handlers/admin.py:8602` `admin_fishing_value` |
| `c_name` | `bot/handlers/admin.py:8412` `admin_fishing_new` | `bot/handlers/admin.py:8421` `admin_fishing_new_name` |
| `c_desc` | `bot/handlers/admin.py:8431` `admin_fishing_new_name` | `bot/handlers/admin.py:8437` `admin_fishing_new_desc` |
| `c_sell_price` | `bot/handlers/admin.py:8440` `admin_fishing_new_desc` | `bot/handlers/admin.py:8446` `admin_fishing_new_sell_price` |
| `c_day_weight` | `bot/handlers/admin.py:8454` `admin_fishing_new_sell_price` | `bot/handlers/admin.py:8462` `admin_fishing_new_day_weight` |
| `c_night_weight` | `bot/handlers/admin.py:8470` `admin_fishing_new_day_weight` | `bot/handlers/admin.py:8478` `admin_fishing_new_night_weight` |
| `c_photo` | `bot/handlers/admin.py:8510` `admin_fishing_new_super` | `bot/handlers/admin.py:8518` `admin_fishing_new_photo` |
| `c_super_rare` | `bot/handlers/admin.py:8486` `admin_fishing_new_night_weight` | — |
| `j_name` | `bot/handlers/admin.py:8116` `admin_fishing_junk_new` | `bot/handlers/admin.py:8124` `admin_fishing_junk_new_name` |
| `j_sell` | `bot/handlers/admin.py:8130` `admin_fishing_junk_new_name` | `bot/handlers/admin.py:8136` `admin_fishing_junk_new_sell` |
| `j_chance` | `bot/handlers/admin.py:8142` `admin_fishing_junk_new_sell` | `bot/handlers/admin.py:8148` `admin_fishing_junk_new_chance` |
| `j_photo` | `bot/handlers/admin.py:8154` `admin_fishing_junk_new_chance` | `bot/handlers/admin.py:8161` `admin_fishing_junk_new_photo` |

### `AdminForest` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `f_id` | — | — |
| `field` | — | — |
| `value` | `bot/handlers/admin.py:9203` `admin_forest_field_pick` | `bot/handlers/admin.py:9229` `admin_forest_value` |
| `c_name` | `bot/handlers/admin.py:9285` `admin_forest_new` | `bot/handlers/admin.py:9294` `admin_forest_new_name` |
| `c_desc` | `bot/handlers/admin.py:9304` `admin_forest_new_name` | `bot/handlers/admin.py:9310` `admin_forest_new_desc` |
| `c_sell_price` | `bot/handlers/admin.py:9313` `admin_forest_new_desc` | `bot/handlers/admin.py:9319` `admin_forest_new_sell_price` |
| `c_chance` | `bot/handlers/admin.py:9326` `admin_forest_new_sell_price` | `bot/handlers/admin.py:9335` `admin_forest_new_chance` |
| `c_kind` | `bot/handlers/admin.py:9343` `admin_forest_new_chance` | — |
| `c_photo` | `bot/handlers/admin.py:9366` `admin_forest_new_kind` | `bot/handlers/admin.py:9374` `admin_forest_new_photo` |
| `zone_value` | `bot/handlers/admin.py:8883` `admin_forest_zone_chance`<br>`bot/handlers/admin.py:8958` `admin_forest_zone_set_pick`<br>`bot/handlers/admin.py:8971` `admin_forest_limit_set` | `bot/handlers/admin.py:8978` `admin_forest_zone_value` |

### `AdminEnemy` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `field` | `bot/handlers/admin.py:11595` `admin_enemies_field_pick` | `bot/handlers/admin.py:11601` `admin_enemies_field_value` |
| `photo` | `bot/handlers/admin.py:11652` `admin_enemies_photo_pick` | `bot/handlers/admin.py:11658` `admin_enemies_photo_value` |
| `onhit_value` | `bot/handlers/admin.py:7230` `source_enemy_effect_toggle` | `bot/handlers/admin.py:7236` `source_enemy_onhit_value` |
| `drop_chance` | `bot/handlers/admin.py:11812` `admin_enemies_drop_edit_chance`<br>`bot/handlers/admin.py:11886` `admin_enemies_drop_add_pick` | `bot/handlers/admin.py:11892` `admin_enemies_drop_chance_value` |
| `drop_qty` | `bot/handlers/admin.py:11825` `admin_enemies_drop_edit_qty`<br>`bot/handlers/admin.py:11913` `admin_enemies_drop_chance_value` | `bot/handlers/admin.py:11919` `admin_enemies_drop_qty_value` |
| `c_name` | `bot/handlers/admin.py:11958` `admin_enemies_new` | `bot/handlers/admin.py:11963` `admin_enemies_new_name` |
| `c_hp` | `bot/handlers/admin.py:11969` `admin_enemies_new_name` | `bot/handlers/admin.py:11974` `admin_enemies_new_hp` |
| `c_dmg` | `bot/handlers/admin.py:11980` `admin_enemies_new_hp` | `bot/handlers/admin.py:11985` `admin_enemies_new_dmg` |
| `c_dodge` | `bot/handlers/admin.py:11998` `admin_enemies_new_dmg` | `bot/handlers/admin.py:12003` `admin_enemies_new_dodge` |
| `c_chance` | `bot/handlers/admin.py:12009` `admin_enemies_new_dodge` | `bot/handlers/admin.py:12015` `admin_enemies_new_chance` |
| `c_loss_ap` | `bot/handlers/admin.py:12021` `admin_enemies_new_chance` | `bot/handlers/admin.py:12027` `admin_enemies_new_done` |

### `AdminCallsign` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:842` `admin_callsign_start` | `bot/handlers/admin.py:863` `admin_callsign_target_msg` |
| `value` | `bot/handlers/admin.py:619` `pickuser_cb`<br>`bot/handlers/admin.py:873` `admin_callsign_target_msg` | `bot/handlers/admin.py:884` `admin_callsign_value_msg` |

### `AdminWing` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:855` `admin_wing_start` | — |
| `value` | `bot/handlers/admin.py:630` `pickuser_cb` | — |

### `AdminStates` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:6140` `admin_states_menu` | `bot/handlers/admin.py:6149` `admin_states_target_text` |
| `action` | `bot/handlers/admin.py:591` `pickuser_cb`<br>`bot/handlers/admin.py:6155` `admin_states_target_text` | — |
| `state_key` | `bot/handlers/admin.py:6184` `admin_states_op` | — |
| `minutes` | `bot/handlers/admin.py:6209` `admin_states_key` | `bot/handlers/admin.py:6218` `admin_states_minutes`<br>`bot/handlers/admin.py:6239` `admin_states_minutes_bad` |

### `AdminPlayerLog` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target` | `bot/handlers/admin.py:828` `admin_player_log_start` | `bot/handlers/admin.py:691` `admin_player_log_manual_msg` |

### `AdminSalary` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `amount` | `bot/handlers/admin.py:604` `pickuser_cb` | `bot/handlers/admin.py:6339` `admin_salary_amount` |

### `AdminLocation` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `action` | — | — |
| `target_id` | — | — |
| `key` | `bot/handlers/admin.py:9429` `loc_create` | `bot/handlers/admin.py:9693` `loc_step_key` |
| `name` | `bot/handlers/admin.py:9699` `loc_step_key` | `bot/handlers/admin.py:9704` `loc_step_name` |
| `set_name` | `bot/handlers/admin.py:9721` `loc_set_name` | `bot/handlers/admin.py:9732` `loc_step_set_name` |
| `description` | `bot/handlers/admin.py:9706` `loc_step_name`<br>`bot/handlers/admin.py:9746` `loc_step_set_name`<br>`bot/handlers/admin.py:9760` `loc_set_desc` | `bot/handlers/admin.py:9991` `loc_step_desc` |
| `mode` | `bot/handlers/admin.py:9525` `loc_set_mode`<br>`bot/handlers/admin.py:10002` `loc_step_desc` | `bot/handlers/admin.py:9538` `loc_mode_chosen` |
| `req_status` | `bot/handlers/admin.py:9551` `loc_mode_chosen`<br>`bot/handlers/admin.py:9560` `loc_mode_chosen`<br>`bot/handlers/admin.py:9569` `loc_set_status` | `bot/handlers/admin.py:9574` `loc_req_status_chosen` |
| `blocking` | `bot/handlers/admin.py:9557` `loc_mode_chosen`<br>`bot/handlers/admin.py:9588` `loc_req_status_chosen`<br>`bot/handlers/admin.py:9604` `loc_set_blocking` | `bot/handlers/admin.py:9609` `loc_blocking_chosen` |
| `preview` | `bot/handlers/admin.py:10028` `loc_glade_set`<br>`bot/handlers/admin.py:10732` `loc_fire_set`<br>`bot/handlers/admin.py:10769` `loc_newyear_set`<br>`bot/handlers/admin.py:10817` `loc_clearing_set`<br>`bot/handlers/admin.py:10869` `loc_logging_set`<br>`bot/handlers/admin.py:10908` `loc_artel_set`<br>`bot/handlers/admin.py:10973` `loc_mine_set`<br>`bot/handlers/admin.py:11026` `loc_storage_set`<br>`bot/handlers/admin.py:11075` `loc_photo_set`<br>`bot/handlers/admin.py:11113` `loc_season_photo_set` | `bot/handlers/admin.py:11155` `loc_step_photo` |

### `AdminCityPhoto` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `photo` | `bot/handlers/admin.py:10060` `loc_city_fire` | `bot/handlers/admin.py:10697` `loc_city_fire_save` |

### `AdminFireworks` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `photo` | `bot/handlers/admin.py:10086` `loc_fireworks` | `bot/handlers/admin.py:10109` `loc_fireworks_save` |

### `AdminCitySlotPhoto` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `photo` | `bot/handlers/admin.py:10186` `loc_city_slot` | `bot/handlers/admin.py:10196` `loc_city_slot_save` |

### `AdminCityTodPhoto` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `photo` | `bot/handlers/admin.py:10286` `loc_city_tod_slot` | `bot/handlers/admin.py:10294` `loc_city_tod_save` |

### `AdminLakeSlotPhoto` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `photo` | `bot/handlers/admin.py:10371` `loc_lake_slot` | `bot/handlers/admin.py:10381` `loc_lake_slot_save` |

### `AdminKindSlotPhoto` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `photo` | `bot/handlers/admin.py:10662` `loc_kind_seasons` | `bot/handlers/admin.py:10672` `loc_kind_slot_save` |

### `AdminFountainSlotPhoto` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `photo` | `bot/handlers/admin.py:10531` `loc_fountain_slot` | `bot/handlers/admin.py:10541` `loc_fountain_slot_save` |

### `AdminSnowDefPhoto` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `photo` | `bot/handlers/admin.py:10446` `loc_snowdef_slot` | `bot/handlers/admin.py:10456` `loc_snowdef_save` |

### `AdminDungeon` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `target_id` | — | — |
| `photo_tod` | `bot/handlers/admin.py:6503` `dungeon_photo_set` | `bot/handlers/admin.py:6539` `dungeon_step_photo` |
| `enemy_id` | — | — |
| `enemy_field` | — | — |
| `enemy_value` | `bot/handlers/admin.py:6781` `dungeon_enemy_field_pick` | `bot/handlers/admin.py:6807` `dungeon_enemy_value` |
| `onhit_value` | `bot/handlers/admin.py:7154` `dungeon_enemy_effect_toggle` | `bot/handlers/admin.py:7160` `dungeon_enemy_onhit_value` |
| `drop_chance` | `bot/handlers/admin.py:1890` `add_item_photo`<br>`bot/handlers/admin.py:7410` `enemy_drop_pick_item`<br>`bot/handlers/admin.py:7493` `enemy_drop_set_chance` | `bot/handlers/admin.py:7815` `enemy_drop_chance_value` |
| `drop_qty` | `bot/handlers/admin.py:7516` `enemy_drop_set_qty`<br>`bot/handlers/admin.py:7824` `enemy_drop_chance_value` | `bot/handlers/admin.py:7830` `enemy_drop_qty_value` |
| `drop_item_photo` | `bot/handlers/admin.py:7561` `enemy_drop_item_photo` | `bot/handlers/admin.py:7570` `enemy_drop_item_photo_value` |
| `drop_item_desc` | `bot/handlers/admin.py:7615` `enemy_drop_item_desc` | `bot/handlers/admin.py:7624` `enemy_drop_item_desc_value` |
| `drop_item_field` | — | — |
| `drop_item_value` | `bot/handlers/admin.py:7713` `enemy_drop_item_stat_pick` | `bot/handlers/admin.py:7724` `enemy_drop_item_stat_value` |
| `pending_enemy_id` | — | — |

### `AdminFine` — `bot/handlers/admin.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `user_id` | `bot/handlers/admin.py:2984` `fines_new` | `bot/handlers/admin.py:2990` `fines_new_user` |
| `amount` | `bot/handlers/admin.py:552` `pickuser_cb`<br>`bot/handlers/admin.py:3006` `fines_new_user` | `bot/handlers/admin.py:3011` `fines_new_amount` |
| `reason` | `bot/handlers/admin.py:3018` `fines_new_amount` | `bot/handlers/admin.py:3023` `fines_new_reason` |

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
| `wait_photo` | `bot/handlers/admin_newyear.py:210` `newyear_pick_cb`<br>`bot/handlers/admin_newyear.py:261` `newyear_slot_cb` | `bot/handlers/admin_newyear.py:275` `newyear_photo_save` |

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

### `CubeProgrammator` — `bot/handlers/cube.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `code` | `bot/handlers/cube.py:1050` `cube_prog_cb` | `bot/handlers/cube.py:1056` `cube_prog_input` |

### `CubeSecret` — `bot/handlers/cube.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `code` | — | `bot/handlers/cube.py:1168` `cube_secret_input` |

### `DungeonFSM` — `bot/handlers/dungeon.py`

| Состояние | Ставится (`set_state`) | Ловится (хендлер) |
|---|---|---|
| `in_dungeon` | `bot/handlers/dungeon.py:1108` `contract_enter_confirm`<br>`bot/handlers/dungeon.py:1179` `post_captain_menu`<br>`bot/handlers/dungeon.py:2719` `resv_deeper` | — |
| `in_combat` | — | — |
| `in_boss` | `bot/handlers/dungeon.py:2353` `show_boss` | — |
| `confirm_enter` | `bot/handlers/dungeon.py:1043` `contract_enter` | — |
| `in_reservoir` | `bot/handlers/dungeon.py:2375` `resv_enter`<br>`bot/handlers/dungeon.py:2390` `resv_menu`<br>`bot/handlers/dungeon.py:2450` `resv_bait_set` | — |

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
| `target` | `bot/handlers/inventory.py:1878` `inv_transfer_start` | `bot/handlers/inventory.py:1887` `inv_transfer_target` |
| `amount` | `bot/handlers/inventory.py:1894` `inv_transfer_target` | `bot/handlers/inventory.py:1902` `inv_transfer_amount` |
| `message` | `bot/handlers/inventory.py:1934` `inv_transfer_amount` | `bot/handlers/inventory.py:1943` `inv_transfer_message` |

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
| `waiting_callsign` | `bot/handlers/profile.py:857` `profile_callsign`<br>`bot/handlers/profile.py:869` `profile_callsign`<br>`bot/handlers/profile.py:992` `profile_callsign_buy` | `bot/handlers/profile.py:906` `profile_callsign_input` |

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
| `cube:` | 22 | `cube:enter`, `cube:fcreate`, `cube:fight`, `cube:flask`, `cube:flee`, `cube:forge`, `cube:glade:berries`, `cube:glade:rest`, `cube:lake`, `cube:leave`, `cube:mine`, `cube:next`, `cube:paper`, `cube:prog`, `cube:room`, `cube:run`, `cube:secret`, `cube:sharpen`, `cube:shop`, `cube:smith`, `cube:trade`, `cube:water` |
| `duel:` | 5 | `duel:card:buy`, `duel:help`, `duel:list`, `duel:menu`, `duel:top` |
| `dungeon:` | 6 | `dungeon:enemies`, `dungeon:exit`, `dungeon:exit:cancel`, `dungeon:exit:confirm`, `dungeon:photos`, `dungeon:photos:clear` |
| `enemy_field:` | 7 | `enemy_field:armor`, `enemy_field:attack`, `enemy_field:description`, `enemy_field:dodge`, `enemy_field:hp`, `enemy_field:image`, `enemy_field:reward_nm` |
| `eqlock:` | 1 | `eqlock:potion3` |
| `eqpart:` | 4 | `eqpart:body`, `eqpart:hands`, `eqpart:head`, `eqpart:legs` |
| `eqslot:` | 5 | `eqslot:clan_cape`, `eqslot:duel`, `eqslot:smoke`, `eqslot:talisman`, `eqslot:weapon_aux` |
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
| `loc:` | 31 | `loc:blocking:done`, `loc:blocking:none`, `loc:building_pick`, `loc:city_fire`, `loc:city_main`, `loc:city_seasons`, `loc:city_tod`, `loc:create`, `loc:edit_pick`, `loc:fire_set`, `loc:fireworks`, `loc:fountain_seasons`, `loc:inner:artel`, `loc:inner:clearing`, `loc:inner:glade`, `loc:inner:logging`, `loc:lake_seasons`, `loc:mode:all`, `loc:mode:exact`, `loc:mode:min`, `loc:newyear_set`, `loc:photos`, `loc:photos:clear`, `loc:photos:clear_seasons`, `loc:set_blocking`, `loc:set_desc`, `loc:set_mode`, `loc:set_name`, `loc:set_status`, `loc:snowdef`, `loc:storage_set` |
| `logsite:` | 2 | `logsite:back`, `logsite:enter` |
| `lootonly:` | 2 | `lootonly:no`, `lootonly:yes` |
| `lottery:` | 2 | `lottery:buy:1`, `lottery:buy:5` |
| `marketok:` | 2 | `marketok:no`, `marketok:yes` |
| `mkt:` | 4 | `mkt:confirm`, `mkt:contracts`, `mkt:mine`, `mkt:new` |
| `mvd:` | 2 | `mvd:archive:0`, `mvd:menu` |
| `news:` | 5 | `news:archive`, `news:no_photo`, `news:off`, `news:tab`, `news:write` |
| `newyear:` | 2 | `newyear:menu`, `newyear:set:city` |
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

- `admin:awards`: `bot/handlers/admin.py:4136`
- `admin:callsign`: `bot/handlers/admin.py:836`
- `admin:del_photo`: `bot/handlers/admin.py:810`
- `admin:dungeons`: `bot/handlers/admin.py:6401`
- `admin:enemies`: `bot/handlers/admin.py:11400`
- `admin:finance`: `bot/handlers/admin.py:2486`
- `admin:fishing`: `bot/handlers/admin.py:8184`
- `admin:forest`: `bot/handlers/admin.py:8747`
- `admin:locations`: `bot/handlers/admin.py:6374`
- `admin:logs`: `bot/handlers/admin.py:5936`
- `admin:menu`: `bot/handlers/admin.py:800`
- `admin:player_log`: `bot/handlers/admin.py:822`
- `admin:ranks`: `bot/handlers/admin.py:5826`
- `admin:reports`: `bot/handlers/admin.py:5005`
- `admin:reports_done`: `bot/handlers/admin.py:5062`
- `admin:reports_pending`: `bot/handlers/admin.py:5014`
- `admin:reports_rejected`: `bot/handlers/admin.py:5106`
- `admin:roles`: `bot/handlers/admin.py:3359`
- `admin:salaries`: `bot/handlers/admin.py:6243`
- `admin:saletax`: `bot/handlers/admin.py:2753`
- `admin:shop`: `bot/handlers/admin.py:951`
- `admin:states`: `bot/handlers/admin.py:6134`
- `admin:statuses`: `bot/handlers/admin.py:3640`
- `admin:storage`: `bot/handlers/admin.py:1030`
- `admin:tax`: `bot/handlers/admin.py:2716`
- `admin:treasury`: `bot/handlers/admin.py:2529`
- `admin:wing`: `bot/handlers/admin.py:849`
- `aw:ach`: `bot/handlers/admin.py:4249`
- `aw:create`: `bot/handlers/admin.py:4267`
- `aw:delete`: `bot/handlers/admin.py:4437`
- `aw:edit`: `bot/handlers/admin.py:4627`
- `aw:grant`: `bot/handlers/admin.py:4808`
- `aw:grant_add`: `bot/handlers/admin.py:4849`
- `aw:grant_back`: `bot/handlers/admin.py:4857`
- `aw:grant_confirm`: `bot/handlers/admin.py:4944`
- `aw:grant_next`: `bot/handlers/admin.py:4867`
- `aw:list`: `bot/handlers/admin.py:4173`
- `aw:revoke`: `bot/handlers/admin.py:4981`
- `aw_comment:skip`: `bot/handlers/admin.py:4902`
- `aw_confirm`: `bot/handlers/admin.py:4405`
- `back:main`: `bot/handlers/admin.py:6109`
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
- `cancel`: `bot/handlers/admin.py:6117`
- `city:business`: `bot/handlers/locations.py:282`
- `city:clans`: `bot/handlers/clans.py:97`
- `city:countryside`: `bot/handlers/locations.py:302`
- `city:dungeon`: `bot/handlers/dungeon.py:1113`
- `city:library`: `bot/handlers/library.py:82`
- `city:menu`: `bot/handlers/start.py:197`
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
- `contracts:list`: `bot/handlers/dungeon.py:942`
- `create:cancel`: `bot/handlers/create_skip.py:41`
- `create:skip`: `bot/handlers/create_skip.py:30`
- `cube:enter`: `bot/handlers/cube.py:140`
- `cube:fcreate`: `bot/handlers/cube.py:281`
- `cube:fight`: `bot/handlers/cube.py:633`
- `cube:flask`: `bot/handlers/cube.py:1116`
- `cube:flee`: `bot/handlers/cube.py:1214`
- `cube:forge`: `bot/handlers/cube.py:253`
- `cube:glade:berries`: `bot/handlers/cube.py:1245`
- `cube:glade:rest`: `bot/handlers/cube.py:1252`
- `cube:lake`: `bot/handlers/cube.py:1189`
- `cube:leave`: `bot/handlers/cube.py:1226`
- `cube:mine`: `bot/handlers/cube.py:840`
- `cube:next`: `bot/handlers/cube.py:925`
- `cube:paper`: `bot/handlers/cube.py:222`
- `cube:prog`: `bot/handlers/cube.py:1035`
- `cube:room`: `bot/handlers/cube.py:620`
- `cube:run`: `bot/handlers/cube.py:585`
- `cube:secret`: `bot/handlers/cube.py:1097`
- `cube:sharpen`: `bot/handlers/cube.py:898`
- `cube:shop`: `bot/handlers/cube.py:158`
- `cube:smith`: `bot/handlers/cube.py:874`
- `cube:trade`: `bot/handlers/cube.py:887`
- `cube:water`: `bot/handlers/cube.py:1143`
- `del_item:back`: `bot/handlers/admin.py:1966`
- `duel:card:buy`: `bot/handlers/duel.py:230`
- `duel:help`: `bot/handlers/duel.py:219`
- `duel:list`: `bot/handlers/duel.py:262`
- `duel:menu`: `bot/handlers/duel.py:213`
- `duel:top`: `bot/handlers/duel.py:282`
- `dungeon:exit`: `bot/handlers/dungeon.py:2854`
- `dungeon:exit:cancel`: `bot/handlers/dungeon.py:2935`
- `dungeon:exit:confirm`: `bot/handlers/dungeon.py:2897`
- `dungeon:photos`: `bot/handlers/admin.py:6484`
- `dungeon:photos:clear`: `bot/handlers/admin.py:6528`
- `enemy:fi`: `bot/handlers/admin.py:11438`
- `field:drink`: `bot/handlers/admin.py:2263`
- `field:loot_only`: `bot/handlers/admin.py:2329`
- `field:market_ok`: `bot/handlers/admin.py:2308`
- `field:photo`: `bot/handlers/admin.py:2163`
- `field:weapon_effect`: `bot/handlers/admin.py:2183`
- `fin:manual`: `bot/handlers/admin.py:2837`
- `fines:list`: `bot/handlers/admin.py:3047`
- `fines:menu`: `bot/handlers/admin.py:2966`
- `fines:new`: `bot/handlers/admin.py:2977`
- `finh:open`: `bot/handlers/admin.py:3176`
- `fireevent:enter`: `bot/handlers/fire_event.py:763`
- `fireevent:go`: `bot/handlers/fire_event.py:920`
- `fireevent:potioncancel`: `bot/handlers/fire_event.py:1349`
- `fireevent:shop`: `bot/handlers/fire_event.py:868`
- `fireevent:souvenir`: `bot/handlers/fire_event.py:794`
- `fireph:menu`: `bot/handlers/admin_firephotos.py:73`
- `fish:recover`: `bot/handlers/fishing.py:590`
- `forest:addlist`: `bot/handlers/admin.py:9124`
- `forest:new`: `bot/handlers/admin.py:9277`
- `forest:zset:sold_daily_limit`: `bot/handlers/admin.py:8963`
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
- `inventory:eq`: `bot/handlers/inventory.py:536`
- `inventory:list`: `bot/handlers/inventory.py:630`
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
- `loc:artel_clear`: `bot/handlers/admin.py:10932`
- `loc:artel_set`: `bot/handlers/admin.py:10893`
- `loc:building_pick`: `bot/handlers/admin.py:9455`
- `loc:city_fire`: `bot/handlers/admin.py:10052`
- `loc:city_main`: `bot/handlers/admin.py:10230`
- `loc:city_seasons`: `bot/handlers/admin.py:10134`
- `loc:city_tod`: `bot/handlers/admin.py:10260`
- `loc:clearing_clear`: `bot/handlers/admin.py:10841`
- `loc:clearing_set`: `bot/handlers/admin.py:10804`
- `loc:create`: `bot/handlers/admin.py:9423`
- `loc:edit_pick`: `bot/handlers/admin.py:9439`
- `loc:fire_set`: `bot/handlers/admin.py:10717`
- `loc:fireworks`: `bot/handlers/admin.py:10078`
- `loc:fountain_seasons`: `bot/handlers/admin.py:10479`
- `loc:glade_clear`: `bot/handlers/admin.py:10791`
- `loc:glade_set`: `bot/handlers/admin.py:10014`
- `loc:lake_seasons`: `bot/handlers/admin.py:10319`
- `loc:logging_clear`: `bot/handlers/admin.py:10945`
- `loc:logging_set`: `bot/handlers/admin.py:10854`
- `loc:newyear_set`: `bot/handlers/admin.py:10754`
- `loc:photos`: `bot/handlers/admin.py:9940`
- `loc:photos:clear`: `bot/handlers/admin.py:11141`
- `loc:photos:clear_seasons`: `bot/handlers/admin.py:9963`
- `loc:set_blocking`: `bot/handlers/admin.py:9592`
- `loc:set_desc`: `bot/handlers/admin.py:9750`
- `loc:set_mode`: `bot/handlers/admin.py:9521`
- `loc:set_name`: `bot/handlers/admin.py:9711`
- `loc:set_status`: `bot/handlers/admin.py:9564`
- `loc:snowdef`: `bot/handlers/admin.py:10417`
- `loc:storage_clear`: `bot/handlers/admin.py:11050`
- `loc:storage_set`: `bot/handlers/admin.py:11012`
- `logsite:back`: `bot/handlers/logging_site.py:489`
- `logsite:enter`: `bot/handlers/logging_site.py:440`
- `lottery:menu`: `bot/handlers/lottery.py:81`
- `mkt:confirm`: `bot/handlers/market_contracts.py:262`
- `mkt:contracts`: `bot/handlers/market_contracts.py:57`
- `mkt:mine`: `bot/handlers/market_contracts.py:81`
- `mkt:new`: `bot/handlers/market_contracts.py:163`
- `mvd:menu`: `bot/handlers/mvd.py:29`
- `news:archive`: `bot/handlers/news.py:135`
- `news:no_photo`: `bot/handlers/news.py:353`
- `news:tab`: `bot/handlers/news.py:262`
- `news:write`: `bot/handlers/news.py:282`
- `newyear:menu`: `bot/handlers/admin_newyear.py:181`
- `newyear:toggle`: `bot/handlers/admin_newyear.py:190`
- `nii:all`: `bot/handlers/nii.py:253`
- `nii:menu_back`: `bot/handlers/nii.py:247`
- `nii:mine`: `bot/handlers/nii.py:228`
- `nii:no_photo`: `bot/handlers/nii.py:130`
- `nii:write`: `bot/handlers/nii.py:77`
- `noop`: `bot/handlers/admin.py:6104`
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
- `profile:achievements`: `bot/handlers/profile.py:668`
- `profile:awards`: `bot/handlers/profile.py:610`
- `profile:callsign`: `bot/handlers/profile.py:842`
- `profile:callsign_buy`: `bot/handlers/profile.py:978`
- `profile:callsign_cancel`: `bot/handlers/profile.py:898`
- `profile:choose_status`: `bot/handlers/profile.py:332`
- `profile:edit_about`: `bot/handlers/profile.py:303`
- `profile:gender`: `bot/handlers/profile.py:372`
- `profile:notify_toggle`: `bot/handlers/profile.py:403`
- `profile:open`: `bot/handlers/profile.py:835`
- `profile:pilot_card`: `bot/handlers/profile.py:443`
- `profile:public_toggle`: `bot/handlers/profile.py:423`
- `profile:recipes`: `bot/handlers/profile.py:807`
- `profile:reputation`: `bot/handlers/profile.py:661`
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
- `rep:auto_approve_edit`: `bot/handlers/admin.py:5295`
- `rep:next`: `bot/handlers/admin.py:5799`
- `rep:pay_cap_edit`: `bot/handlers/admin.py:5334`
- `rep:speech`: `bot/handlers/representative.py:77`
- `rep:speech:delete`: `bot/handlers/representative.py:109`
- `rep:speech:write`: `bot/handlers/representative.py:89`
- `report:menu`: `bot/handlers/reports.py:52`
- `report:my_reports`: `bot/handlers/reports.py:404`
- `report:submit`: `bot/handlers/reports.py:62`
- `resv:recover`: `bot/handlers/dungeon.py:2667`
- `salary:choose`: `bot/handlers/admin.py:6301`
- `salary:pay`: `bot/handlers/admin.py:6313`
- `shop:catalog`: `bot/handlers/shop.py:276`
- `shop_admin:add`: `bot/handlers/admin.py:1477`
- `shop_admin:delete`: `bot/handlers/admin.py:1937`
- `shop_admin:edit`: `bot/handlers/admin.py:2060`
- `shop_admin:special_code`: `bot/handlers/admin.py:2794`
- `shop_del:cats`: `bot/handlers/admin.py:2054`
- `shop_edit:cats`: `bot/handlers/admin.py:2039`
- `snow:def`: `bot/handlers/snow.py:245`
- `snow:fort_build`: `bot/handlers/snow.py:298`
- `snow:make`: `bot/handlers/snow.py:92`
- `snow:menu`: `bot/handlers/snow.py:77`
- `snow:snowman_build`: `bot/handlers/snow.py:309`
- `snow:throw`: `bot/handlers/snow.py:107`
- `st:create`: `bot/handlers/admin.py:3694`
- `st:delete`: `bot/handlers/admin.py:3768`
- `st:grant`: `bot/handlers/admin.py:3971`
- `st:legioner`: `bot/handlers/admin.py:3916`
- `st:list`: `bot/handlers/admin.py:3677`
- `st:more`: `bot/handlers/admin.py:4117`
- `st:revoke`: `bot/handlers/admin.py:4037`
- `storage:cats`: `bot/handlers/admin.py:1049`
- `storage:create`: `bot/handlers/admin.py:1478`
- `storage:menu`: `bot/handlers/storage.py:89`
- `storage:noop`: `bot/handlers/admin.py:1044`
- `treasury:debts`: `bot/handlers/admin.py:2562`
- `treasury:give`: `bot/handlers/admin.py:2661`
- `treasury:stats`: `bot/handlers/admin.py:2609`
- `vote:close_cancel`: `bot/handlers/polls.py:332`
- `vote:create`: `bot/handlers/polls.py:224`
- `wall:archive`: `bot/handlers/wall.py:318`
- `wall:view`: `bot/handlers/wall.py:152`
- `wall:write`: `bot/handlers/wall.py:173`

### По префиксу (`F.data.startswith("...")`)

- `\d+$`: `bot/handlers/admin.py:1629`; `bot/handlers/admin.py:6217`; `bot/handlers/admin.py:8977`; `bot/handlers/reports.py:200`
- `\d{1,4}$`: `bot/handlers/market_contracts.py:221`
- `\d{1,7}$`: `bot/handlers/market_contracts.py:239`; `bot/handlers/reports.py:135`; `bot/handlers/reports.py:164`
- `act:`: `bot/handlers/admin.py:6011`
- `addreq:`: `bot/handlers/admin.py:1828`
- `aw:recip:`: `bot/handlers/admin.py:4221`
- `aw_del:`: `bot/handlers/admin.py:4458`
- `aw_edit:`: `bot/handlers/admin.py:4647`
- `aw_ei:`: `bot/handlers/admin.py:4658`
- `aw_kind:`: `bot/handlers/admin.py:4780`
- `aw_pick:`: `bot/handlers/admin.py:4886`
- `awr_grant:`: `bot/handlers/admin.py:4989`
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
- `cat:`: `bot/handlers/admin.py:1550`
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
- `confirm_del_photo:`: `bot/handlers/admin.py:930`
- `contract:enter:\d+$`: `bot/handlers/dungeon.py:1014`
- `contract:enter:confirm:`: `bot/handlers/dungeon.py:1054`
- `contract:pick:`: `bot/handlers/dungeon.py:970`
- `cube:buy:`: `bot/handlers/cube.py:1276`
- `cube:fdep:`: `bot/handlers/cube.py:261`
- `cube:pick:`: `bot/handlers/cube.py:1005`
- `cube:slot:`: `bot/handlers/cube.py:739`
- `cube:slotok:`: `bot/handlers/cube.py:744`
- `cube_`: `bot/handlers/cube.py:420`; `bot/handlers/cube.py:639`; `bot/handlers/cube.py:763`; `bot/handlers/cube.py:799`; `bot/handlers/cube.py:931`; `bot/handlers/cube.py:1011`
- `del_item:`: `bot/handlers/admin.py:1951`
- `drinksel:`: `bot/handlers/admin.py:1583`
- `duel:accept:`: `bot/handlers/duel.py:388`
- `duel:atk:`: `bot/handlers/duel.py:527`
- `duel:cancel:`: `bot/handlers/duel.py:362`
- `duel:decline:`: `bot/handlers/duel.py:374`
- `duel:def:`: `bot/handlers/duel.py:542`
- `duel:invite:`: `bot/handlers/duel.py:300`
- `duel:leave:`: `bot/handlers/duel.py:447`
- `dungeon:attack:`: `bot/handlers/dungeon.py:1567`
- `dungeon:continue:`: `bot/handlers/dungeon.py:1342`
- `dungeon:edit:`: `bot/handlers/admin.py:6421`
- `dungeon:enemies`: `bot/handlers/admin.py:6719`
- `dungeon:enemy:`: `bot/handlers/admin.py:6755`
- `dungeon:escape:`: `bot/handlers/dungeon.py:2279`
- `dungeon:firework:`: `bot/handlers/dungeon.py:1562`
- `dungeon:photo_set:`: `bot/handlers/admin.py:6493`
- `dungeon:use_slot:`: `bot/handlers/dungeon.py:1962`
- `dungeon:use_slotok:`: `bot/handlers/dungeon.py:1967`
- `eddrop:`: `bot/handlers/admin.py:7441`
- `eddrop_del:`: `bot/handlers/admin.py:7527`
- `eddrop_desc:`: `bot/handlers/admin.py:7599`
- `eddrop_photo:`: `bot/handlers/admin.py:7545`
- `eddrop_set_ch:`: `bot/handlers/admin.py:7482`
- `eddrop_set_q:`: `bot/handlers/admin.py:7505`
- `eddrop_stat:`: `bot/handlers/admin.py:7694`
- `eddrop_stats:`: `bot/handlers/admin.py:7655`
- `eddrop_weff:`: `bot/handlers/admin.py:7757`
- `eddrop_weff_set:`: `bot/handlers/admin.py:7779`
- `edit_item:`: `bot/handlers/admin.py:2069`
- `editem_add:`: `bot/handlers/admin.py:7393`
- `editem_new:`: `bot/handlers/admin.py:7418`
- `editem_pick:`: `bot/handlers/admin.py:7348`
- `editset:drink:`: `bot/handlers/admin.py:2286`
- `editset:weff:`: `bot/handlers/admin.py:2199`
- `encounter:continue:`: `bot/handlers/locations.py:258`
- `enemy:card:`: `bot/handlers/admin.py:11574`
- `enemy:dcard:`: `bot/handlers/admin.py:11501`
- `enemy:del:`: `bot/handlers/admin.py:11700`
- `enemy:dn:\d+$`: `bot/handlers/admin.py:11410`
- `enemy:dropadd:`: `bot/handlers/admin.py:11877`
- `enemy:dropch:`: `bot/handlers/admin.py:11804`
- `enemy:dropdel:`: `bot/handlers/admin.py:11830`
- `enemy:dropedit:`: `bot/handlers/admin.py:11766`
- `enemy:dropitem:`: `bot/handlers/admin.py:11842`
- `enemy:dropq:`: `bot/handlers/admin.py:11817`
- `enemy:drops:`: `bot/handlers/admin.py:11756`
- `enemy:effects:\d+$`: `bot/handlers/admin.py:7110`
- `enemy:fld:`: `bot/handlers/admin.py:11584`
- `enemy:fx:src:`: `bot/handlers/admin.py:7183`
- `enemy:fx:tog:\d+:\d+$`: `bot/handlers/admin.py:7129`
- `enemy:fxt:`: `bot/handlers/admin.py:7203`
- `enemy:list:[a-z]+:[\w-]+$`: `bot/handlers/admin.py:11458`
- `enemy:new:`: `bot/handlers/admin.py:11951`
- `enemy:photo:`: `bot/handlers/admin.py:11644`
- `enemy:res:\d+$`: `bot/handlers/admin.py:7056`
- `enemy:res:tog:\d+:\d+$`: `bot/handlers/admin.py:7072`
- `enemy:tog:`: `bot/handlers/admin.py:11681`
- `enemy_drops:`: `bot/handlers/admin.py:7335`
- `enemy_field:`: `bot/handlers/admin.py:6768`
- `eqequip:[a-z0-9_]+:\d+$`: `bot/handlers/inventory.py:554`
- `eqlock:[a-z0-9_]+$`: `bot/handlers/inventory.py:542`
- `eqpart:`: `bot/handlers/admin.py:1661`
- `eqslot:[a-z0-9_]+$`: `bot/handlers/inventory.py:547`
- `equnequip:[a-z0-9_]+$`: `bot/handlers/inventory.py:586`
- `f:`: `bot/handlers/dungeon.py:2566`; `bot/handlers/fishing.py:741`
- `field:`: `bot/handlers/admin.py:2394`
- `field:required_status`: `bot/handlers/admin.py:2108`
- `field_req:`: `bot/handlers/admin.py:2141`
- `fin:`: `bot/handlers/admin.py:2850`
- `fine:part:`: `bot/handlers/bank.py:574`
- `fine:payall:`: `bot/handlers/bank.py:563`
- `fines:cancel:`: `bot/handlers/admin.py:3072`
- `finh:h:`: `bot/handlers/admin.py:3211`
- `finh:list:`: `bot/handlers/admin.py:3187`
- `finh:u:`: `bot/handlers/admin.py:3199`
- `finuser:`: `bot/handlers/admin.py:2925`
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
- `fishcatch:`: `bot/handlers/inventory.py:1500`
- `fishgo:`: `bot/handlers/inventory.py:1751`
- `fishing:addfish:`: `bot/handlers/admin.py:8352`
- `fishing:addlist:`: `bot/handlers/admin.py:8322`
- `fishing:del:`: `bot/handlers/admin.py:8375`
- `fishing:fish:`: `bot/handlers/admin.py:8242`
- `fishing:junk:`: `bot/handlers/admin.py:7931`
- `fishing:kind:`: `bot/handlers/admin.py:8256`
- `fishing:market:`: `bot/handlers/admin.py:8278`
- `fishing:new:`: `bot/handlers/admin.py:8400`
- `fishing:new_super:`: `bot/handlers/admin.py:8503`
- `fishing:super:`: `bot/handlers/admin.py:8300`
- `fishing:water:`: `bot/handlers/admin.py:8204`
- `fishing_field:`: `bot/handlers/admin.py:8562`
- `fishing_j:`: `bot/handlers/admin.py:7988`
- `fishing_jx:del:`: `bot/handlers/admin.py:8084`
- `fishing_jx:new:`: `bot/handlers/admin.py:8105`
- `fishing_jx:pick:`: `bot/handlers/admin.py:8057`
- `fishing_jx:pool:`: `bot/handlers/admin.py:8028`
- `fishmarket:`: `bot/handlers/inventory.py:1653`
- `fishoffer:`: `bot/handlers/shop.py:888`
- `fishprice:`: `bot/handlers/inventory.py:1733`
- `fishsell:`: `bot/handlers/inventory.py:1809`
- `fishuse:`: `bot/handlers/inventory.py:1508`
- `forest:add:`: `bot/handlers/admin.py:9149`
- `forest:area:\d+:(glade|clearing)$`: `bot/handlers/forest.py:507`
- `forest:battle:flee:\d+$`: `bot/handlers/forest.py:1424`
- `forest:battle:hit:\d+$`: `bot/handlers/forest.py:1093`
- `forest:battle:potion(ok)?:potion[12]:\d+$`: `bot/handlers/forest.py:1311`
- `forest:berry:\d+:(glade|clearing)$`: `bot/handlers/forest.py:785`
- `forest:card:`: `bot/handlers/admin.py:9063`
- `forest:cast:\d+(?::(glade|clearing))?$`: `bot/handlers/forest.py:591`
- `forest:del:`: `bot/handlers/admin.py:9168`
- `forest:eseason:(glade|clearing):(all|winter|spring|summer|autumn)$`: `bot/handlers/admin.py:8775`
- `forest:kind:`: `bot/handlers/admin.py:9077`
- `forest:market:`: `bot/handlers/admin.py:9102`
- `forest:new_kind:`: `bot/handlers/admin.py:9357`
- `forest:zadd:(glade|clearing):\d+$`: `bot/handlers/admin.py:8929`
- `forest:zaddlist:(glade|clearing)$`: `bot/handlers/admin.py:8902`
- `forest:zchance:(glade|clearing):\d+$`: `bot/handlers/admin.py:8875`
- `forest:zdel:(glade|clearing):\d+$`: `bot/handlers/admin.py:8890`
- `forest:zone:(glade|clearing)$`: `bot/handlers/admin.py:8787`
- `forest:zset:(glade|clearing):(\w+)$`: `bot/handlers/admin.py:8941`
- `forest_field:`: `bot/handlers/admin.py:9189`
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
- `inv_equip:`: `bot/handlers/inventory.py:869`
- `inv_poison:`: `bot/handlers/inventory.py:1005`
- `inv_poison_do:`: `bot/handlers/inventory.py:1032`
- `inv_sell:`: `bot/handlers/inventory.py:1059`
- `inv_sell_ask:`: `bot/handlers/inventory.py:1198`
- `inv_sell_keep1:`: `bot/handlers/inventory.py:1079`
- `inv_sell_ok:`: `bot/handlers/inventory.py:1220`
- `inv_sellall:`: `bot/handlers/inventory.py:1069`
- `inv_sellmore:`: `bot/handlers/inventory.py:1332`
- `inv_slot:`: `bot/handlers/inventory.py:923`
- `inv_transfer:`: `bot/handlers/inventory.py:1850`
- `inv_unequip:`: `bot/handlers/inventory.py:899`
- `inv_unslot:`: `bot/handlers/inventory.py:960`
- `inv_use:`: `bot/handlers/inventory.py:981`
- `inventory:cat:[^:]+$`: `bot/handlers/inventory.py:649`
- `invitem:`: `bot/handlers/inventory.py:862`
- `itembuy:`: `bot/handlers/shop.py:1109`
- `itemgo:`: `bot/handlers/inventory.py:1436`
- `itemmarket:`: `bot/handlers/inventory.py:1340`
- `itemoffer:`: `bot/handlers/shop.py:1041`
- `itemprice:`: `bot/handlers/inventory.py:1425`
- `j:`: `bot/handlers/dungeon.py:2630`; `bot/handlers/fishing.py:809`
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
- `loc:blocking:`: `bot/handlers/admin.py:9608`
- `loc:building:`: `bot/handlers/admin.py:9497`
- `loc:city_season:`: `bot/handlers/admin.py:10156`
- `loc:city_slot:`: `bot/handlers/admin.py:10176`
- `loc:city_tod_slot:`: `bot/handlers/admin.py:10276`
- `loc:edit:`: `bot/handlers/admin.py:9471`
- `loc:fountain_season:`: `bot/handlers/admin.py:10501`
- `loc:fountain_slot:`: `bot/handlers/admin.py:10521`
- `loc:inner:(glade|clearing|logging|artel|mine[123]|fountain|lake)$`: `bot/handlers/admin.py:10588`
- `loc:lake_season:`: `bot/handlers/admin.py:10341`
- `loc:lake_slot:`: `bot/handlers/admin.py:10361`
- `loc:mine_clear(:[23])?$`: `bot/handlers/admin.py:10998`
- `loc:mine_set(:[23])?$`: `bot/handlers/admin.py:10958`
- `loc:mode:`: `bot/handlers/admin.py:9537`
- `loc:photo_set:`: `bot/handlers/admin.py:11063`
- `loc:req_status:`: `bot/handlers/admin.py:9573`
- `loc:season:(winter|spring|summer|autumn)$`: `bot/handlers/admin.py:9950`
- `loc:season_clear:(winter|spring|summer|autumn)$`: `bot/handlers/admin.py:9976`
- `loc:season_photo_set:(winter|spring|summer|autumn):(dawn|day|sunset|night)$`: `bot/handlers/admin.py:11100`
- `loc:sk:(glade|clearing|logging|fountain|lake)(?::(winter|spring|summer|autumn)(?::(dawn|day|sunset|night))?)?$`: `bot/handlers/admin.py:10622`
- `loc:snowdef_slot:`: `bot/handlers/admin.py:10435`
- `location:enter:`: `bot/handlers/locations.py:125`
- `location:preview:`: `bot/handlers/locations.py:43`
- `locstat:`: `bot/handlers/admin.py:6070`
- `logsite:artel:\d+$`: `bot/handlers/logging_site.py:776`
- `logsite:artel_accept:\d+$`: `bot/handlers/logging_site.py:804`
- `logsite:artel_turn:\d+$`: `bot/handlers/logging_site.py:835`
- `logsite:axe:\d+$`: `bot/handlers/logging_site.py:851`
- `logsite:axe_accept:\d+$`: `bot/handlers/logging_site.py:878`
- `logsite:axe_turn:\d+$`: `bot/handlers/logging_site.py:910`
- `logsite:battle:flee:\d+$`: `bot/handlers/logging_site.py:1399`
- `logsite:battle:hit:\d+$`: `bot/handlers/logging_site.py:1078`
- `logsite:battle:potion(ok)?:potion[12]:\d+$`: `bot/handlers/logging_site.py:1305`
- `logsite:chop:\d+$`: `bot/handlers/logging_site.py:497`
- `logsite:fire:(1|all):\d+$`: `bot/handlers/logging_site.py:926`
- `logsite:menu:\d+$`: `bot/handlers/logging_site.py:482`
- `logsite:mill:\d+$`: `bot/handlers/logging_site.py:645`
- `logsite:plank:(1|all):\d+$`: `bot/handlers/logging_site.py:702`
- `lootonly:`: `bot/handlers/admin.py:1803`
- `lottery:buy:`: `bot/handlers/lottery.py:90`
- `marketok:`: `bot/handlers/admin.py:1781`
- `mine:battle:flee:\d+$`: `bot/handlers/mine.py:1069`
- `mine:battle:hit:\d+$`: `bot/handlers/mine.py:795`
- `mine:battle:potion(ok)?:potion[12]:\d+$`: `bot/handlers/mine.py:962`
- `mine:deeper:\d+$`: `bot/handlers/mine.py:468`
- `mine:dig2:\d+$`: `bot/handlers/mine.py:505`
- `mine:dig:\d+$`: `bot/handlers/mine.py:581`
- `mine:l3:\d+$`: `bot/handlers/mine.py:487`
- `mine:level:\d+$`: `bot/handlers/mine.py:402`
- `mine:menu:\d+$`: `bot/handlers/mine.py:395`
- `mkt:cancel:\d+$`: `bot/handlers/market_contracts.py:148`
- `mkt:close:\d+$`: `bot/handlers/market_contracts.py:137`
- `mkt:newcat:[^:]+:\d+$`: `bot/handlers/market_contracts.py:178`
- `mkt:pick:\d+$`: `bot/handlers/market_contracts.py:206`
- `mkt:view:\d+$`: `bot/handlers/market_contracts.py:103`
- `mollusk:flee:\d+$`: `bot/handlers/dungeon.py:690`
- `mollusk:hit:\d+$`: `bot/handlers/dungeon.py:563`
- `mollusk:potion(ok)?:potion[12]:\d+$`: `bot/handlers/dungeon.py:464`
- `mvd:arch:`: `bot/handlers/mvd.py:95`
- `mvd:archive:`: `bot/handlers/mvd.py:45`
- `news:(?:off|(?:dis)?allow:-?\d+|chat:-?\d+:-?\d+|topic:-?\d+:-?\d+)$`: `bot/handlers/admin.py:3579`
- `news:arch:\d+$`: `bot/handlers/news.py:182`
- `news:del:`: `bot/handlers/news.py:476`
- `news:delconf:`: `bot/handlers/news.py:498`
- `news:edit:`: `bot/handlers/news.py:403`
- `news:view:`: `bot/handlers/news.py:199`
- `newyear:cube:`: `bot/handlers/admin_newyear.py:217`
- `newyear:ph:`: `bot/handlers/admin_newyear.py:238`
- `newyear:set:`: `bot/handlers/admin_newyear.py:200`
- `nii:set:`: `bot/handlers/nii.py:319`
- `nii:view:`: `bot/handlers/nii.py:284`
- `offercancel:fish:`: `bot/handlers/shop.py:1179`
- `offercancel:item:`: `bot/handlers/shop.py:1184`
- `page`: `bot/handlers/admin.py:485`
- `park:admin:del:`: `bot/handlers/park.py:411`
- `park:admin:delyes:`: `bot/handlers/park.py:431`
- `park:admin:edit:`: `bot/handlers/park.py:506`
- `park:adminedit:f:`: `bot/handlers/park.py:566`
- `park:adminedit:s:\d+(:(winter|spring|summer|autumn))?$`: `bot/handlers/park.py:532`
- `park:statue:`: `bot/handlers/park.py:277`
- `pickuser:`: `bot/handlers/admin.py:476`
- `pollarch:day:\d{4}-\d{2}-\d{2}(?::\d+)?$`: `bot/handlers/poll_archive.py:176`
- `pollarch:days:\d+$`: `bot/handlers/poll_archive.py:154`
- `prod:`: `bot/handlers/admin.py:1741`
- `prof_sel_status:`: `bot/handlers/profile.py:357`
- `profile:award:`: `bot/handlers/profile.py:676`
- `profile:awards:(ach|awd)$`: `bot/handlers/profile.py:618`
- `profile:gender_set:`: `bot/handlers/profile.py:385`
- `profile:recipe:\d+$`: `bot/handlers/profile.py:822`
- `profile:recipes:\d+$`: `bot/handlers/profile.py:814`
- `rank_pick:`: `bot/handlers/admin.py:5903`
- `rank_promote:`: `bot/handlers/admin.py:5862`
- `rar:`: `bot/handlers/admin.py:1541`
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
- `rep:nav:`: `bot/handlers/admin.py:5788`
- `rep_fix:`: `bot/handlers/admin.py:5525`
- `rep_no:`: `bot/handlers/admin.py:5715`
- `rep_ok:`: `bot/handlers/admin.py:5642`
- `rep_rej_del:`: `bot/handlers/admin.py:5243`
- `rep_rej_del_ok:`: `bot/handlers/admin.py:5271`
- `rep_rej_list:`: `bot/handlers/admin.py:5194`
- `rep_rej_view:`: `bot/handlers/admin.py:5207`
- `report:my:`: `bot/handlers/reports.py:399`
- `report:view:`: `bot/handlers/reports.py:411`
- `resv:bait:\d+$`: `bot/handlers/dungeon.py:2394`
- `resv:bait:set:\d+:[a-z]+$`: `bot/handlers/dungeon.py:2435`
- `resv:cast:\d+$`: `bot/handlers/dungeon.py:2454`
- `resv:deeper:\d+$`: `bot/handlers/dungeon.py:2696`
- `resv:enter:\d+$`: `bot/handlers/dungeon.py:2356`
- `resv:eq:\d+$`: `bot/handlers/dungeon.py:2729`
- `resv:eqclear:[a-z0-9_]+:\d+$`: `bot/handlers/dungeon.py:2831`
- `resv:eqset:[a-z0-9_]+:\d+:\d+$`: `bot/handlers/dungeon.py:2808`
- `resv:eqslot:[a-z0-9_]+:\d+$`: `bot/handlers/dungeon.py:2762`
- `resv:menu:\d+$`: `bot/handlers/dungeon.py:2380`
- `roldo:`: `bot/handlers/admin.py:3405`
- `role:`: `bot/handlers/admin.py:3492`
- `rolop:`: `bot/handlers/admin.py:3443`
- `rolrev:`: `bot/handlers/admin.py:3374`
- `s:`: `bot/handlers/park.py:584`; `bot/handlers/park.py:626`
- `season:`: `bot/handlers/admin_newyear.py:312`
- `shop_del:cat:`: `bot/handlers/admin.py:2045`
- `shop_edit:cat:`: `bot/handlers/admin.py:2030`
- `shopcat:[^:]+$`: `bot/handlers/shop.py:296`
- `shopcat:[^:]+:\d+$`: `bot/handlers/shop.py:407`
- `shopitem:`: `bot/handlers/shop.py:420`
- `snow:pick:`: `bot/handlers/snow.py:129`
- `snow:rating(:\d+)?$`: `bot/handlers/snow.py:289`
- `st_del:`: `bot/handlers/admin.py:3787`
- `st_key:`: `bot/handlers/admin.py:6202`
- `st_op:`: `bot/handlers/admin.py:6169`
- `st_pick:`: `bot/handlers/admin.py:4072`
- `st_rev:`: `bot/handlers/admin.py:4002`
- `storage:auto:`: `bot/handlers/admin.py:1250`
- `storage:auto_target:`: `bot/handlers/admin.py:1291`
- `storage:auto_toggle:`: `bot/handlers/admin.py:1266`
- `storage:cat:`: `bot/handlers/admin.py:1062`
- `storage:item:`: `bot/handlers/admin.py:1113`
- `storage:purge:`: `bot/handlers/admin.py:1403`
- `storage:restock:`: `bot/handlers/admin.py:1338`
- `storage:shoplim:`: `bot/handlers/admin.py:1204`
- `tod:`: `bot/handlers/admin_newyear.py:96`; `bot/handlers/admin_newyear.py:310`
- `toggle:`: `bot/handlers/admin.py:9613`
- `vote:cast:`: `bot/handlers/polls.py:163`
- `vote:close:`: `bot/handlers/polls.py:287`
- `vote:close_confirm:`: `bot/handlers/polls.py:310`
- `vote:results:`: `bot/handlers/polls.py:185`
- `vote:show:`: `bot/handlers/polls.py:109`
- `wall:archpage:\d+$`: `bot/handlers/wall.py:341`
- `wall:archread:\d+(?::\d+)?$`: `bot/handlers/wall.py:360`
- `wall:delete:\d+$`: `bot/handlers/wall.py:227`
- `wall:page:\d+$`: `bot/handlers/wall.py:159`
- `weff:`: `bot/handlers/admin.py:1674`
- `wing_set:`: `bot/handlers/admin.py:905`
- `Испорченн`: `bot/handlers/dungeon.py:2186`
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

