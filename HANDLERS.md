# Карта модулей-хендлеров и роутеров

> **Сгенерировано** `tools/export_handlers.py`. Перегенерация:
> `.venv\Scripts\python.exe tools/export_handlers.py`.
>
> Порядок в таблице = порядок `dp.include_router(...)` в `main.py`.
> **Чем раньше роутер подключён, тем выше приоритет его хендлеров** при
> совпадении фильтров — это главный источник «мёртвых» хендлеров.

## Порядок роутеров (main.py)

| # | Роутер (alias) | Модуль |
|---:|---|---|
| 1 | `start_router` | `bot/handlers/start.py` |
| 2 | `changelog_router` | `bot/handlers/changelog.py` |
| 3 | `profile_router` | `bot/handlers/profile.py` |
| 4 | `bank_router` | `bot/handlers/bank.py` |
| 5 | `admin_router` | `bot/handlers/admin.py` |
| 6 | `admin_recipes_router` | `bot/handlers/admin_recipes.py` |
| 7 | `shop_router` | `bot/handlers/shop.py` |
| 8 | `market_contracts_router` | `bot/handlers/market_contracts.py` |
| 9 | `inventory_router` | `bot/handlers/inventory.py` |
| 10 | `reports_router` | `bot/handlers/reports.py` |
| 11 | `dungeon_router` | `bot/handlers/dungeon.py` |
| 12 | `pilots_router` | `bot/handlers/pilots.py` |
| 13 | `polls_router` | `bot/handlers/polls.py` |
| 14 | `poll_archive_router` | `bot/handlers/poll_archive.py` |
| 15 | `representative_router` | `bot/handlers/representative.py` |
| 16 | `snow_router` | `bot/handlers/snow.py` |
| 17 | `library_router` | `bot/handlers/library.py` |
| 18 | `locations_router` | `bot/handlers/locations.py` |
| 19 | `park_router` | `bot/handlers/park.py` |
| 20 | `fishing_router` | `bot/handlers/fishing.py` |
| 21 | `forest_router` | `bot/handlers/forest.py` |
| 22 | `mine_router` | `bot/handlers/mine.py` |
| 23 | `logging_site_router` | `bot/handlers/logging_site.py` |
| 24 | `storage_router` | `bot/handlers/storage.py` |
| 25 | `housing_router` | `bot/handlers/housing.py` |
| 26 | `news_router` | `bot/handlers/news.py` |
| 27 | `kvp_router` | `bot/handlers/kvp.py` |
| 28 | `wall_router` | `bot/handlers/wall.py` |
| 29 | `hq_router` | `bot/handlers/hq.py` |
| 30 | `clans_router` | `bot/handlers/clans.py` |
| 31 | `clan_hall_router` | `bot/handlers/clan_hall.py` |
| 32 | `admin_shop_clan_router` | `bot/handlers/admin_shop_clan.py` |
| 33 | `admin_clanphotos_router` | `bot/handlers/admin_clanphotos.py` |
| 34 | `admin_firephotos_router` | `bot/handlers/admin_firephotos.py` |
| 35 | `admin_newyear_router` | `bot/handlers/admin_newyear.py` |
| 36 | `cube_router` | `bot/handlers/cube.py` |
| 37 | `newyear_router` | `bot/handlers/newyear.py` |
| 38 | `lottery_router` | `bot/handlers/lottery.py` |
| 39 | `admin_berries_router` | `bot/handlers/admin_berries.py` |
| 40 | `create_skip_router` | `bot/handlers/create_skip.py` |
| 41 | `fire_event_router` | `bot/handlers/fire_event.py` |
| 42 | `nii_router` | `bot/handlers/nii.py` |
| 43 | `tourist_booklet_router` | `bot/handlers/tourist_booklet.py` |
| 44 | `duel_router` | `bot/handlers/duel.py` |
| 45 | `mvd_router` | `bot/handlers/mvd.py` |
| 46 | `kgb_router` | `bot/handlers/kgb.py` |

## Сводка по модулям

| Модуль | Назначение | Роутеры | msg | cb | Неймспейсы `F.data` | FSM-классы |
|---|---|---:|---:|---:|---|---|
| `start.py` | — | `router` | 4 | 1 | `city:` | — |
| `changelog.py` | Команда /changelog — «что нового» в боте. | `router` | 1 | 0 | — | — |
| `profile.py` | — | `router` | 5 | 23 | `prof:`, `prof_sel_status:`, `profile:` | `ProfileStates` |
| `bank.py` | — | `router` | 7 | 16 | `bank:`, `fine:` | `BankStates` |
| `admin.py` | Админ-панель: управление магазином, финансами, отчётами, ролями и логами. | `router` | 107 | 272 | `\d+$:`, `act:`, `addreq:`, `admin:`, `aw:`, `aw_comment:`, `aw_confirm:`, `aw_del:`, `aw_edit:`, `aw_ei:`, `aw_kind:`, `aw_pick:`, `awr_grant:`, `back:`, `cancel:`, `cat:`, `confirm_del_photo:`, `del_item:`, `drinksel:`, `dungeon:`, `eddrop:`, `eddrop_del:`, `eddrop_desc:`, `eddrop_photo:`, `eddrop_set_ch:`, `eddrop_set_q:`, `eddrop_stat:`, `eddrop_stats:`, `eddrop_weff:`, `eddrop_weff_set:`, `edit_item:`, `editem_add:`, `editem_new:`, `editem_pick:`, `editset:`, `enemy:`, `enemy_drops:`, `enemy_field:`, `eqpart:`, `field:`, `field_req:`, `fin:`, `fines:`, `finh:`, `finuser:`, `fishing:`, `fishing_field:`, `fishing_j:`, `fishing_jx:`, `forest:`, `forest_field:`, `loc:`, `locstat:`, `lootonly:`, `marketok:`, `news:`, `noop:`, `pickuser:`, `prod:`, `rank_pick:`, `rank_promote:`, `rar:`, `rep:`, `rep_fix:`, `rep_no:`, `rep_ok:`, `rep_rej_del:`, `rep_rej_del_ok:`, `rep_rej_list:`, `rep_rej_view:`, `roldo:`, `role:`, `rolop:`, `rolrev:`, `salary:`, `shop_admin:`, `shop_del:`, `shop_edit:`, `st:`, `st_del:`, `st_key:`, `st_op:`, `st_pick:`, `st_rev:`, `storage:`, `treasury:`, `weff:`, `wing_set:` | `AdminAddItem`, `AdminSaleTax`, `AdminSpecialCode`, `AdminEditItem`, `AdminFinance`, `AdminTreasury`, `AdminStorageRestock`, `AdminRestockAuto`, `AdminShopLimit`, `AdminStorageDelete`, `AdminTax`, `AdminReportAutoApprove`, `AdminReportPayCap`, `AdminReportFix`, `AdminReportReject`, `AdminRoles`, `AdminStatuses`, `AdminAwards`, `AdminFishing`, `AdminForest`, `AdminEnemy`, `AdminCallsign`, `AdminWing`, `AdminStates`, `AdminPlayerLog`, `AdminSalary`, `AdminLocation`, `AdminCityPhoto`, `AdminFireworks`, `AdminCitySlotPhoto`, `AdminCityTodPhoto`, `AdminLakeSlotPhoto`, `AdminKindSlotPhoto`, `AdminFountainSlotPhoto`, `AdminSnowDefPhoto`, `AdminDungeon`, `AdminFine` |
| `admin_recipes.py` | Менеджер рецептов крафта (v0.22.13): создание, правка и удаление рецептов. | `router` | 19 | 44 | `recadm:` | `RecipeManager` |
| `shop.py` | Магазин: каталог по категориям, покупка за Нордмарки и AP. | `router` | 3 | 14 | `buy5_nord:`, `buy_housing:`, `buy_housing_cancel:`, `buy_nord:`, `fishbuy:`, `fishoffer:`, `itembuy:`, `itemoffer:`, `offercancel:`, `shop:`, `shopcat:`, `shopitem:` | `SpecialDeptBuy` |
| `market_contracts.py` | Меню контрактов на поставку (рынок → «📜 Контракты на поставку»). | `router` | 2 | 9 | `\d{1,4}$:`, `\d{1,7}$:`, `mkt:` | `ContractNew` |
| `inventory.py` | Инвентарь: просмотр, использование расходников, продажа и передача предметов. | `router` | 4 | 31 | `eqequip:`, `eqlock:`, `eqslot:`, `equnequip:`, `fishcatch:`, `fishgo:`, `fishmarket:`, `fishprice:`, `fishsell:`, `fishuse:`, `inv_equip:`, `inv_poison:`, `inv_poison_do:`, `inv_sell:`, `inv_sell_ask:`, `inv_sell_keep1:`, `inv_sell_ok:`, `inv_sellall:`, `inv_sellmore:`, `inv_slot:`, `inv_transfer:`, `inv_unequip:`, `inv_unslot:`, `inv_use:`, `inventory:`, `invitem:`, `itemgo:`, `itemmarket:`, `itemprice:` | `TransferItem` |
| `reports.py` | — | `router` | 9 | 5 | `\d+$:`, `\d{1,7}$:`, `report:` | `ReportSubmit` |
| `dungeon.py` | — | `router` | 0 | 28 | `city:`, `contract:`, `contracts:`, `dungeon:`, `mollusk:`, `resv:` | `DungeonFSM` |
| `pilots.py` | Ратуша: общественный центр города — голосование, пилоты, партии, речь представителя. | `router` | 0 | 5 | `city:`, `rathaus:`, `rathaus_prof:` | — |
| `polls.py` | Голосование: показ активных опросов, участие в них и создание новых (Хранитель/Представитель). | `router` | 2 | 8 | `city:`, `vote:` | `PollCreate` |
| `poll_archive.py` | Архив опросов Ратуши — раздел библиотеки «Опросы». | `router` | 0 | 3 | `pollarch:` | — |
| `representative.py` | Голос Представителя — ежедневное обращение к городу. | `router` | 1 | 3 | `rep:` | `RepSpeech` |
| `snow.py` | Снежки (зима): лепка за ОД, бросок по пилоту из последних заходивших в бота. | `router` | 0 | 8 | `snow:` | — |
| `library.py` | Библиотека Нордхайма: разделы, чтение книг, управление книгами, архив опросов. | `router` | 5 | 11 | `city:`, `lib:`, `libadmin:`, `libadmin_del:`, `libadmin_sec:`, `libbook:`, `libdl:`, `libsec:` | `AdminAddBook` |
| `locations.py` | Универсальные локации города: превью (всем) + вход (по доступу). | `router` | 0 | 6 | `city:`, `encounter:`, `location:` | — |
| `park.py` | Городской парк Аркхольма: озеро (статика), фонтан и аллея статуй. | `router` | 7 | 15 | `park:` | `AdminStatue`, `AdminStatueEdit` |
| `fishing.py` | Рыбалка на Озере в парке. | `router` | 0 | 5 | `fish:` | — |
| `forest.py` | Лес на окраине: опушка и лесная поляна, сбор грибов и кабан. | `router` | 0 | 6 | `forest:` | — |
| `mine.py` | Железная копи: ресурсная локация (v0.31.0). | `router` | 0 | 9 | `mine:` | — |
| `logging_site.py` | Лесозаготовка: ресурсная локация в лесу (v0.37.0). | `router` | 0 | 16 | `logsite:` | — |
| `storage.py` | Городские склады: накопление выкупленных казной ресурсов. | `router` | 0 | 1 | `storage:` | — |
| `housing.py` | Жильё пилота: комнаты-расширения (кухня/верстак/кадка/душевая), крафт и растение. | `router` | 1 | 27 | `housing:` | — |
| `news.py` | Новости ГосСМИ: лента, публикация, управление выпусками, архив. | `router` | 6 | 9 | `news:` | `NewsWrite`, `NewsEdit` |
| `kvp.py` | Курс Выживания для Пилотов (К.В.П.) — тренировочный данж. | `router` | 0 | 6 | `kvp:` | `KvpFSM` |
| `wall.py` | Стена изречений — доска объявлений города. | `router` | 2 | 7 | `wall:` | `WallWrite` |
| `hq.py` | Штаб ВВС: командование рассылает приказы авиакрыльям. | `router` | 7 | 25 | `hq:` | `HqOrder`, `HqWingCreate`, `HqWingEdit` |
| `clans.py` | Партии и кланы: реестр из Ратуши. | `router` | 7 | 27 | `city:`, `clanhier:`, `clans:` | `ClansCreate`, `ClansEdit`, `ClansMessage` |
| `clan_hall.py` | Клан-холл: клановый склад и строительство кланового здания (Фаза 1). | `router` | 3 | 47 | `clanh:` | `ClanHallAdminPhoto` |
| `admin_shop_clan.py` | Админ-менеджер клановых лавок (Фаза 7). | `router` | 5 | 9 | `clanshopadm:` | `ClanShopAdmin` |
| `admin_clanphotos.py` | Админ-менеджер картинок клан-холла (Фаза 8). | `router` | 3 | 7 | `clanhph:` | `ClanPhotosAdmin` |
| `admin_firephotos.py` | Админ-менеджер картинок праздника «Пламенный Круговорот». | `router` | 1 | 2 | `fireph:` | `FirePhotosAdmin` |
| `admin_newyear.py` | Админ-менеджер Новогоднего ивента «Ледяной куб» (ТЗ — PLAN.md, пакет «Новый год»). | `router` | 1 | 5 | `newyear:` | `NewYearPhotosAdmin` |
| `cube.py` | Ледяной куб — вход и лавка рыцарей «Походный оплот РП» (этап 1, см. PLAN.md). | `router` | 2 | 26 | `cube:` | `CubeProgrammator`, `CubeSecret` |
| `newyear.py` | Подарок новогоднего ивента «🎁 Забрать подарок» (A1, см. PLAN.md). | `router` | 0 | 1 | — | — |
| `lottery.py` | Новогодняя лотерея (A4, см. PLAN.md): билеты за 35 НМ, номера по порядку. | `router` | 0 | 2 | `lottery:` | — |
| `admin_berries.py` | Админ-редактор ягод леса по зонам (как грибы): шанс, добавить, убрать, создать. | `router` | 4 | 8 | `berry:` | `BerryAdmin` |
| `create_skip.py` | Кнопки шагов создания: «⏭ Пропустить» и «❌ Отменить создание». | `router` | 0 | 2 | `create:` | — |
| `fire_event.py` | Дни Пламенного Круговорота — праздничное событие (ТЗ — FIRE_EVENT.md). | `router` | 0 | 19 | `fireevent:` | — |
| `nii.py` | НИИ Северной Кибернетики и кремниевых систем — здание обратной связи. | `router` | 2 | 7 | `nii:` | `NiiWrite` |
| `tourist_booklet.py` | Буклет туриста: чек-лист городских локаций и разовая награда. | `router` | 0 | 2 | `booklet:` | — |
| `duel.py` | Дом Дуэлей — PvP-арена «зона на зону». | `router` | 0 | 12 | `duel:` | — |
| `mvd.py` | — | `router` | 0 | 3 | `mvd:` | — |
| `kgb.py` | Здание КГБ: вход (глава КГБ и Хранитель) и выдача паспортов Нордхайма. | `router` | 12 | 13 | `kgb:` | `KgbPassport` |

## Детально по модулям (точные и префиксные ключи `F.data`)

### `start.py` — —

- Роутеры: `router`
- Хендлеры: message=4, callback_query=1
- `F.data ==`: `city:menu`

### `changelog.py` — Команда /changelog — «что нового» в боте.

- Роутеры: `router`
- Хендлеры: message=1, callback_query=0

### `profile.py` — —

- Роутеры: `router`
- Хендлеры: message=5, callback_query=23
- FSM: `ProfileStates`
- `F.data.startswith`: `prof_sel_status:`, `profile:award:`, `profile:awards:(ach|awd)$`, `profile:gender_set:`, `profile:recipe:\d+$`, `profile:recipes:\d+$`
- `F.data ==`: `prof:back`, `profile`, `profile:achievements`, `profile:awards`, `profile:callsign`, `profile:callsign_buy`, `profile:callsign_cancel`, `profile:choose_status`, `profile:edit_about`, `profile:gender`, `profile:notify_toggle`, `profile:open`, `profile:pilot_card`, `profile:public_toggle`, `profile:recipes`, `profile:reputation`, `profile:set_photo`

### `bank.py` — —

- Роутеры: `router`
- Хендлеры: message=7, callback_query=16
- FSM: `BankStates`
- `F.data.startswith`: `bank:bl:del:`, `bank:history`, `bank:pickrecipient:`, `bank:transfer:list:`, `fine:part:`, `fine:payall:`
- `F.data ==`: `bank:balance`, `bank:bl:add`, `bank:blacklist`, `bank:fines`, `bank:menu`, `bank:noop`, `bank:taxes`, `bank:transfer`, `bank:transfer_manual`, `bank:treasury`

### `admin.py` — Админ-панель: управление магазином, финансами, отчётами, ролями и логами.

- Роутеры: `router`
- Хендлеры: message=107, callback_query=272
- FSM: `AdminAddItem`, `AdminSaleTax`, `AdminSpecialCode`, `AdminEditItem`, `AdminFinance`, `AdminTreasury`, `AdminStorageRestock`, `AdminRestockAuto`, `AdminShopLimit`, `AdminStorageDelete`, `AdminTax`, `AdminReportAutoApprove`, `AdminReportPayCap`, `AdminReportFix`, `AdminReportReject`, `AdminRoles`, `AdminStatuses`, `AdminAwards`, `AdminFishing`, `AdminForest`, `AdminEnemy`, `AdminCallsign`, `AdminWing`, `AdminStates`, `AdminPlayerLog`, `AdminSalary`, `AdminLocation`, `AdminCityPhoto`, `AdminFireworks`, `AdminCitySlotPhoto`, `AdminCityTodPhoto`, `AdminLakeSlotPhoto`, `AdminKindSlotPhoto`, `AdminFountainSlotPhoto`, `AdminSnowDefPhoto`, `AdminDungeon`, `AdminFine`
- `F.data.startswith`: `\d+$`, `act:`, `addreq:`, `aw:recip:`, `aw_del:`, `aw_edit:`, `aw_ei:`, `aw_kind:`, `aw_pick:`, `awr_grant:`, `cat:`, `confirm_del_photo:`, `del_item:`, `drinksel:`, `dungeon:edit:`, `dungeon:enemies`, `dungeon:enemy:`, `dungeon:photo_set:`, `eddrop:`, `eddrop_del:`, `eddrop_desc:`, `eddrop_photo:`, `eddrop_set_ch:`, `eddrop_set_q:`, `eddrop_stat:`, `eddrop_stats:`, `eddrop_weff:`, `eddrop_weff_set:`, `edit_item:`, `editem_add:`, `editem_new:`, `editem_pick:`, `editset:drink:`, `editset:weff:`, `enemy:card:`, `enemy:dcard:`, `enemy:del:`, `enemy:dn:\d+$`, `enemy:dropadd:`, `enemy:dropch:`, `enemy:dropdel:`, `enemy:dropedit:`, `enemy:dropitem:`, `enemy:dropq:`, `enemy:drops:`, `enemy:effects:\d+$`, `enemy:fld:`, `enemy:fx:src:`, `enemy:fx:tog:\d+:\d+$`, `enemy:fxt:`, `enemy:list:[a-z]+:[\w-]+$`, `enemy:new:`, `enemy:photo:`, `enemy:res:\d+$`, `enemy:res:tog:\d+:\d+$`, `enemy:tog:`, `enemy_drops:`, `enemy_field:`, `eqpart:`, `field:`, `field:required_status`, `field_req:`, `fin:`, `fines:cancel:`, `finh:h:`, `finh:list:`, `finh:u:`, `finuser:`, `fishing:addfish:`, `fishing:addlist:`, `fishing:del:`, `fishing:fish:`, `fishing:junk:`, `fishing:kind:`, `fishing:market:`, `fishing:new:`, `fishing:new_super:`, `fishing:super:`, `fishing:water:`, `fishing_field:`, `fishing_j:`, `fishing_jx:del:`, `fishing_jx:new:`, `fishing_jx:pick:`, `fishing_jx:pool:`, `forest:add:`, `forest:card:`, `forest:del:`, `forest:eseason:(glade|clearing):(all|winter|spring|summer|autumn)$`, `forest:kind:`, `forest:market:`, `forest:new_kind:`, `forest:zadd:(glade|clearing):\d+$`, `forest:zaddlist:(glade|clearing)$`, `forest:zchance:(glade|clearing):\d+$`, `forest:zdel:(glade|clearing):\d+$`, `forest:zone:(glade|clearing)$`, `forest:zset:(glade|clearing):(\w+)$`, `forest_field:`, `loc:blocking:`, `loc:building:`, `loc:city_season:`, `loc:city_slot:`, `loc:city_tod_slot:`, `loc:edit:`, `loc:fountain_season:`, `loc:fountain_slot:`, `loc:inner:(glade|clearing|logging|artel|mine[123]|fountain|lake)$`, `loc:lake_season:`, `loc:lake_slot:`, `loc:mine_clear(:[23])?$`, `loc:mine_set(:[23])?$`, `loc:mode:`, `loc:photo_set:`, `loc:req_status:`, `loc:season:(winter|spring|summer|autumn)$`, `loc:season_clear:(winter|spring|summer|autumn)$`, `loc:season_photo_set:(winter|spring|summer|autumn):(dawn|day|sunset|night)$`, `loc:sk:(glade|clearing|logging|fountain|lake)(?::(winter|spring|summer|autumn)(?::(dawn|day|sunset|night))?)?$`, `loc:snowdef_slot:`, `locstat:`, `lootonly:`, `marketok:`, `news:(?:off|(?:dis)?allow:-?\d+|chat:-?\d+:-?\d+|topic:-?\d+:-?\d+)$`, `pickuser:`, `prod:`, `rank_pick:`, `rank_promote:`, `rar:`, `rep:nav:`, `rep_fix:`, `rep_no:`, `rep_ok:`, `rep_rej_del:`, `rep_rej_del_ok:`, `rep_rej_list:`, `rep_rej_view:`, `roldo:`, `role:`, `rolop:`, `rolrev:`, `shop_del:cat:`, `shop_edit:cat:`, `st_del:`, `st_key:`, `st_op:`, `st_pick:`, `st_rev:`, `storage:auto:`, `storage:auto_target:`, `storage:auto_toggle:`, `storage:cat:`, `storage:item:`, `storage:purge:`, `storage:restock:`, `storage:shoplim:`, `weff:`, `wing_set:`
- `F.data ==`: `admin:awards`, `admin:callsign`, `admin:del_photo`, `admin:dungeons`, `admin:enemies`, `admin:finance`, `admin:fishing`, `admin:forest`, `admin:locations`, `admin:logs`, `admin:menu`, `admin:player_log`, `admin:ranks`, `admin:reports`, `admin:reports_done`, `admin:reports_pending`, `admin:reports_rejected`, `admin:roles`, `admin:salaries`, `admin:saletax`, `admin:shop`, `admin:states`, `admin:statuses`, `admin:storage`, `admin:tax`, `admin:treasury`, `admin:wing`, `aw:ach`, `aw:create`, `aw:delete`, `aw:edit`, `aw:grant`, `aw:grant_add`, `aw:grant_back`, `aw:grant_confirm`, `aw:grant_next`, `aw:list`, `aw:revoke`, `aw_comment:skip`, `aw_confirm`, `back:main`, `cancel`, `del_item:back`, `dungeon:photos`, `dungeon:photos:clear`, `enemy:fi`, `field:drink`, `field:loot_only`, `field:market_ok`, `field:photo`, `field:weapon_effect`, `fin:manual`, `fines:list`, `fines:menu`, `fines:new`, `finh:open`, `forest:addlist`, `forest:new`, `forest:zset:sold_daily_limit`, `loc:artel_clear`, `loc:artel_set`, `loc:building_pick`, `loc:city_fire`, `loc:city_main`, `loc:city_seasons`, `loc:city_tod`, `loc:clearing_clear`, `loc:clearing_set`, `loc:create`, `loc:edit_pick`, `loc:fire_set`, `loc:fireworks`, `loc:fountain_seasons`, `loc:glade_clear`, `loc:glade_set`, `loc:lake_seasons`, `loc:logging_clear`, `loc:logging_set`, `loc:newyear_set`, `loc:photos`, `loc:photos:clear`, `loc:photos:clear_seasons`, `loc:set_blocking`, `loc:set_desc`, `loc:set_mode`, `loc:set_name`, `loc:set_status`, `loc:snowdef`, `loc:storage_clear`, `loc:storage_set`, `noop`, `rep:auto_approve_edit`, `rep:next`, `rep:pay_cap_edit`, `salary:choose`, `salary:pay`, `shop_admin:add`, `shop_admin:delete`, `shop_admin:edit`, `shop_admin:special_code`, `shop_del:cats`, `shop_edit:cats`, `st:create`, `st:delete`, `st:grant`, `st:legioner`, `st:list`, `st:more`, `st:revoke`, `storage:cats`, `storage:create`, `storage:noop`, `treasury:debts`, `treasury:give`, `treasury:stats`

### `admin_recipes.py` — Менеджер рецептов крафта (v0.22.13): создание, правка и удаление рецептов.

- Роутеры: `router`
- Хендлеры: message=19, callback_query=44
- FSM: `RecipeManager`
- `F.data.startswith`: `recadm:bookdel:`, `recadm:bookdel_yes:`, `recadm:bookopen:`, `recadm:bookpage:`, `recadm:bookpick:`, `recadm:bookspage:`, `recadm:booktoggle:`, `recadm:cat:`, `recadm:ed:`, `recadm:ed_yes:`, `recadm:ef:`, `recadm:ei:`, `recadm:eq:`, `recadm:er:`, `recadm:es:`, `recadm:et:`, `recadm:exp:`, `recadm:exv:`, `recadm:ingcat:`, `recadm:ingpick:`, `recadm:kind:`, `recadm:lvl:`, `recadm:newrar:`, `recadm:open:`, `recadm:page:`, `recadm:rar:`, `recadm:rescat:`, `recadm:respick:`, `recadm:rxv:`
- `F.data ==`: `recadm:book_done`, `recadm:books`, `recadm:cancel`, `recadm:create`, `recadm:ing_done`, `recadm:ing_more`, `recadm:ingcats`, `recadm:list`, `recadm:menu`, `recadm:no_photo`, `recadm:noop`, `recadm:res_existing`, `recadm:res_new`, `recadm:rescats`, `recadm:save`

### `shop.py` — Магазин: каталог по категориям, покупка за Нордмарки и AP.

- Роутеры: `router`
- Хендлеры: message=3, callback_query=14
- FSM: `SpecialDeptBuy`
- `F.data.startswith`: `buy5_nord:`, `buy_housing:`, `buy_housing_cancel:`, `buy_nord:`, `fishbuy:`, `fishoffer:`, `itembuy:`, `itemoffer:`, `offercancel:fish:`, `offercancel:item:`, `shopcat:[^:]+$`, `shopcat:[^:]+:\d+$`, `shopitem:`
- `F.data ==`: `shop:catalog`

### `market_contracts.py` — Меню контрактов на поставку (рынок → «📜 Контракты на поставку»).

- Роутеры: `router`
- Хендлеры: message=2, callback_query=9
- FSM: `ContractNew`
- `F.data.startswith`: `\d{1,4}$`, `\d{1,7}$`, `mkt:cancel:\d+$`, `mkt:close:\d+$`, `mkt:newcat:[^:]+:\d+$`, `mkt:pick:\d+$`, `mkt:view:\d+$`
- `F.data ==`: `mkt:confirm`, `mkt:contracts`, `mkt:mine`, `mkt:new`

### `inventory.py` — Инвентарь: просмотр, использование расходников, продажа и передача предметов.

- Роутеры: `router`
- Хендлеры: message=4, callback_query=31
- FSM: `TransferItem`
- `F.data.startswith`: `eqequip:[a-z0-9_]+:\d+$`, `eqlock:[a-z0-9_]+$`, `eqslot:[a-z0-9_]+$`, `equnequip:[a-z0-9_]+$`, `fishcatch:`, `fishgo:`, `fishmarket:`, `fishprice:`, `fishsell:`, `fishuse:`, `inv_equip:`, `inv_poison:`, `inv_poison_do:`, `inv_sell:`, `inv_sell_ask:`, `inv_sell_keep1:`, `inv_sell_ok:`, `inv_sellall:`, `inv_sellmore:`, `inv_slot:`, `inv_transfer:`, `inv_unequip:`, `inv_unslot:`, `inv_use:`, `inventory:cat:[^:]+$`, `invitem:`, `itemgo:`, `itemmarket:`, `itemprice:`
- `F.data ==`: `inventory:eq`, `inventory:list`

### `reports.py` — —

- Роутеры: `router`
- Хендлеры: message=9, callback_query=5
- FSM: `ReportSubmit`
- `F.data.startswith`: `\d+$`, `\d{1,7}$`, `report:my:`, `report:view:`
- `F.data ==`: `report:menu`, `report:my_reports`, `report:submit`

### `dungeon.py` — —

- Роутеры: `router`
- Хендлеры: message=0, callback_query=28
- FSM: `DungeonFSM`
- `F.data.startswith`: `contract:enter:\d+$`, `contract:enter:confirm:`, `contract:pick:`, `dungeon:attack:`, `dungeon:continue:`, `dungeon:escape:`, `dungeon:firework:`, `dungeon:use_slot:`, `dungeon:use_slotok:`, `mollusk:flee:\d+$`, `mollusk:hit:\d+$`, `mollusk:potion(ok)?:potion[12]:\d+$`, `resv:bait:\d+$`, `resv:bait:set:\d+:[a-z]+$`, `resv:cast:\d+$`, `resv:deeper:\d+$`, `resv:enter:\d+$`, `resv:eq:\d+$`, `resv:eqclear:[a-z0-9_]+:\d+$`, `resv:eqset:[a-z0-9_]+:\d+:\d+$`, `resv:eqslot:[a-z0-9_]+:\d+$`, `resv:menu:\d+$`
- `F.data ==`: `city:dungeon`, `contracts:list`, `dungeon:exit`, `dungeon:exit:cancel`, `dungeon:exit:confirm`, `resv:recover`

### `pilots.py` — Ратуша: общественный центр города — голосование, пилоты, партии, речь представителя.

- Роутеры: `router`
- Хендлеры: message=0, callback_query=5
- `F.data.startswith`: `city:pilots:list:`, `rathaus:`, `rathaus_prof:`
- `F.data ==`: `city:pilots`, `city:pilots:list`

### `polls.py` — Голосование: показ активных опросов, участие в них и создание новых (Хранитель/Представитель).

- Роутеры: `router`
- Хендлеры: message=2, callback_query=8
- FSM: `PollCreate`
- `F.data.startswith`: `vote:cast:`, `vote:close:`, `vote:close_confirm:`, `vote:results:`, `vote:show:`
- `F.data ==`: `city:vote`, `vote:close_cancel`, `vote:create`

### `poll_archive.py` — Архив опросов Ратуши — раздел библиотеки «Опросы».

- Роутеры: `router`
- Хендлеры: message=0, callback_query=3
- `F.data.startswith`: `pollarch:day:\d{4}-\d{2}-\d{2}(?::\d+)?$`, `pollarch:days:\d+$`
- `F.data ==`: `pollarch:list`

### `representative.py` — Голос Представителя — ежедневное обращение к городу.

- Роутеры: `router`
- Хендлеры: message=1, callback_query=3
- FSM: `RepSpeech`
- `F.data ==`: `rep:speech`, `rep:speech:delete`, `rep:speech:write`

### `snow.py` — Снежки (зима): лепка за ОД, бросок по пилоту из последних заходивших в бота.

- Роутеры: `router`
- Хендлеры: message=0, callback_query=8
- `F.data.startswith`: `snow:pick:`, `snow:rating(:\d+)?$`
- `F.data ==`: `snow:def`, `snow:fort_build`, `snow:make`, `snow:menu`, `snow:snowman_build`, `snow:throw`

### `library.py` — Библиотека Нордхайма: разделы, чтение книг, управление книгами, архив опросов.

- Роутеры: `router`
- Хендлеры: message=5, callback_query=11
- FSM: `AdminAddBook`
- `F.data.startswith`: `libadmin_del:`, `libadmin_sec:`, `libbook:`, `libdl:`, `libsec:[a-z]+$`
- `F.data ==`: `city:library`, `lib:menu`, `lib:no_access`, `libadmin:add`, `libadmin:list`, `libadmin:menu`

### `locations.py` — Универсальные локации города: превью (всем) + вход (по доступу).

- Роутеры: `router`
- Хендлеры: message=0, callback_query=6
- `F.data.startswith`: `encounter:continue:`, `location:enter:`, `location:preview:`
- `F.data ==`: `city:business`, `city:countryside`, `city:quarter`

### `park.py` — Городской парк Аркхольма: озеро (статика), фонтан и аллея статуй.

- Роутеры: `router`
- Хендлеры: message=7, callback_query=15
- FSM: `AdminStatue`, `AdminStatueEdit`
- `F.data.startswith`: `park:admin:del:`, `park:admin:delyes:`, `park:admin:edit:`, `park:adminedit:f:`, `park:adminedit:s:\d+(:(winter|spring|summer|autumn))?$`, `park:statue:`
- `F.data ==`: `park:admin`, `park:admin:add`, `park:admin:editlist`, `park:admin:list`, `park:fountain`, `park:fountain:drink`, `park:lake`, `park:menu`, `park:statues`

### `fishing.py` — Рыбалка на Озере в парке.

- Роутеры: `router`
- Хендлеры: message=0, callback_query=5
- `F.data.startswith`: `fish:bait:\d+$`, `fish:bait:set:\d+:[a-z]+$`, `fish:cast:\d+$`, `fish:lake:\d+$`
- `F.data ==`: `fish:recover`

### `forest.py` — Лес на окраине: опушка и лесная поляна, сбор грибов и кабан.

- Роутеры: `router`
- Хендлеры: message=0, callback_query=6
- `F.data.startswith`: `forest:area:\d+:(glade|clearing)$`, `forest:battle:flee:\d+$`, `forest:battle:hit:\d+$`, `forest:battle:potion(ok)?:potion[12]:\d+$`, `forest:berry:\d+:(glade|clearing)$`, `forest:cast:\d+(?::(glade|clearing))?$`

### `mine.py` — Железная копи: ресурсная локация (v0.31.0).

- Роутеры: `router`
- Хендлеры: message=0, callback_query=9
- `F.data.startswith`: `mine:battle:flee:\d+$`, `mine:battle:hit:\d+$`, `mine:battle:potion(ok)?:potion[12]:\d+$`, `mine:deeper:\d+$`, `mine:dig2:\d+$`, `mine:dig:\d+$`, `mine:l3:\d+$`, `mine:level:\d+$`, `mine:menu:\d+$`

### `logging_site.py` — Лесозаготовка: ресурсная локация в лесу (v0.37.0).

- Роутеры: `router`
- Хендлеры: message=0, callback_query=16
- `F.data.startswith`: `logsite:artel:\d+$`, `logsite:artel_accept:\d+$`, `logsite:artel_turn:\d+$`, `logsite:axe:\d+$`, `logsite:axe_accept:\d+$`, `logsite:axe_turn:\d+$`, `logsite:battle:flee:\d+$`, `logsite:battle:hit:\d+$`, `logsite:battle:potion(ok)?:potion[12]:\d+$`, `logsite:chop:\d+$`, `logsite:fire:(1|all):\d+$`, `logsite:menu:\d+$`, `logsite:mill:\d+$`, `logsite:plank:(1|all):\d+$`
- `F.data ==`: `logsite:back`, `logsite:enter`

### `storage.py` — Городские склады: накопление выкупленных казной ресурсов.

- Роутеры: `router`
- Хендлеры: message=0, callback_query=1
- `F.data ==`: `storage:menu`

### `housing.py` — Жильё пилота: комнаты-расширения (кухня/верстак/кадка/душевая), крафт и растение.

- Роутеры: `router`
- Хендлеры: message=1, callback_query=27
- `F.data.startswith`: `housing:berproc:`, `housing:craft:`, `housing:cut:`, `housing:cut_do:`, `housing:grind:`, `housing:grind_do:`, `housing:harvest:`, `housing:install:`, `housing:install_item:`, `housing:kitchen:`, `housing:lantern_medit:`, `housing:move:`, `housing:mushproc:`, `housing:mushrooms:`, `housing:plant:`, `housing:recipe:`, `housing:room:`, `housing:shelf_book:`, `housing:shelf_do:`, `housing:shelf_put:`, `housing:shower:`, `housing:uninstall:`, `housing:uninstall_confirm:`
- `F.data ==`: `housing:menu`, `housing:noop`, `housing:pay_debt`, `housing:pay_tax`

### `news.py` — Новости ГосСМИ: лента, публикация, управление выпусками, архив.

- Роутеры: `router`
- Хендлеры: message=6, callback_query=9
- FSM: `NewsWrite`, `NewsEdit`
- `F.data.startswith`: `news:arch:\d+$`, `news:del:`, `news:delconf:`, `news:edit:`, `news:view:`
- `F.data ==`: `news:archive`, `news:no_photo`, `news:tab`, `news:write`

### `kvp.py` — Курс Выживания для Пилотов (К.В.П.) — тренировочный данж.

- Роутеры: `router`
- Хендлеры: message=0, callback_query=6
- FSM: `KvpFSM`
- `F.data.startswith`: `kvp:attack:`, `kvp:attempt:`, `kvp:continue:`
- `F.data ==`: `kvp:exit`, `kvp:resume`, `kvp:start`

### `wall.py` — Стена изречений — доска объявлений города.

- Роутеры: `router`
- Хендлеры: message=2, callback_query=7
- FSM: `WallWrite`
- `F.data.startswith`: `wall:archpage:\d+$`, `wall:archread:\d+(?::\d+)?$`, `wall:delete:\d+$`, `wall:page:\d+$`
- `F.data ==`: `wall:archive`, `wall:view`, `wall:write`

### `hq.py` — Штаб ВВС: командование рассылает приказы авиакрыльям.

- Роутеры: `router`
- Хендлеры: message=7, callback_query=25
- FSM: `HqOrder`, `HqWingCreate`, `HqWingEdit`
- `F.data.startswith`: `hq:farms:`, `hq:order:`, `hq:pilot:`, `hq:roster:`, `hq:wing:set:`, `hq:wingcmd:assign:`, `hq:wingcmd:pick:`, `hq:wingcmd:unset:`, `hq:wingdel:`, `hq:wingdep:`, `hq:wingdrop:`, `hq:wingedit:`, `hq:wingfarm:`, `hq:wingtake:`
- `F.data ==`: `hq:farms`, `hq:menu`, `hq:noop`, `hq:region_stats`, `hq:region_stats_refresh`, `hq:send`, `hq:wing`, `hq:wingadd`, `hq:wingcmd`, `hq:wingcmd_send`, `hq:wings`

### `clans.py` — Партии и кланы: реестр из Ратуши.

- Роутеры: `router`
- Хендлеры: message=7, callback_query=27
- FSM: `ClansCreate`, `ClansEdit`, `ClansMessage`
- `F.data.startswith`: `clanhier:`, `clans:add:`, `clans:addset:`, `clans:cancel:`, `clans:create:`, `clans:del:`, `clans:delyes:`, `clans:edit:`, `clans:editf:`, `clans:join:`, `clans:kick:`, `clans:leader:`, `clans:leaderset:`, `clans:leaderunset:`, `clans:leave:`, `clans:list:`, `clans:manage:`, `clans:msg:`, `clans:reqno:`, `clans:reqok:`, `clans:tax:`, `clans:taxdebt:`, `clans:taxpay:`, `clans:view:`
- `F.data ==`: `city:clans`, `clans:create_skip`, `clans:noop`

### `clan_hall.py` — Клан-холл: клановый склад и строительство кланового здания (Фаза 1).

- Роутеры: `router`
- Хендлеры: message=3, callback_query=47
- FSM: `ClanHallAdminPhoto`
- `F.data.startswith`: `clanh:admconstphoto:`, `clanh:admexphoto:`, `clanh:admnophoto:`, `clanh:admphoto:`, `clanh:berproc:`, `clanh:bitem:`, `clanh:buy:`, `clanh:cancel:`, `clanh:choose:`, `clanh:craft:`, `clanh:cut:`, `clanh:cut_do:`, `clanh:donate:`, `clanh:expchoose:`, `clanh:expinstall:`, `clanh:expmanage:`, `clanh:expup:`, `clanh:give:`, `clanh:grind:`, `clanh:grind_do:`, `clanh:hall:`, `clanh:harvest:`, `clanh:harvestall:`, `clanh:inside:`, `clanh:item:`, `clanh:libbook:`, `clanh:libgive:`, `clanh:log:`, `clanh:mushproc:`, `clanh:mushrooms:`, `clanh:plant:`, `clanh:plantlist:`, `clanh:recipe:`, `clanh:shower:`, `clanh:start:`, `clanh:startfull:`, `clanh:storage:`, `clanh:tree_essence:`, `clanh:tree_essence_inv:`, `clanh:tree_essence_store:`, `clanh:tree_medit:`, `clanh:upgrade:`, `clanh:use:`, `clanh:wd:`, `clanh:wditem:`, `clanh:wdtake:`
- `F.data ==`: `clanh:noop`

### `admin_shop_clan.py` — Админ-менеджер клановых лавок (Фаза 7).

- Роутеры: `router`
- Хендлеры: message=5, callback_query=9
- FSM: `ClanShopAdmin`
- `F.data.startswith`: `clanshopadm:add:`, `clanshopadm:clan:`, `clanshopadm:del:`, `clanshopadm:ep:`, `clanshopadm:es:`, `clanshopadm:hide:`, `clanshopadm:it:`, `clanshopadm:show:`
- `F.data ==`: `clanshopadm:menu`

### `admin_clanphotos.py` — Админ-менеджер картинок клан-холла (Фаза 8).

- Роутеры: `router`
- Хендлеры: message=3, callback_query=7
- FSM: `ClanPhotosAdmin`
- `F.data.startswith`: `clanhph:bclan:`, `clanhph:bclr:`, `clanhph:bset:`, `clanhph:buildings`, `clanhph:exp:`
- `F.data ==`: `clanhph:construction`, `clanhph:menu`

### `admin_firephotos.py` — Админ-менеджер картинок праздника «Пламенный Круговорот».

- Роутеры: `router`
- Хендлеры: message=1, callback_query=2
- FSM: `FirePhotosAdmin`
- `F.data.startswith`: `fireph:set:`
- `F.data ==`: `fireph:menu`

### `admin_newyear.py` — Админ-менеджер Новогоднего ивента «Ледяной куб» (ТЗ — PLAN.md, пакет «Новый год»).

- Роутеры: `router`
- Хендлеры: message=1, callback_query=5
- FSM: `NewYearPhotosAdmin`
- `F.data.startswith`: `newyear:cube:`, `newyear:ph:`, `newyear:set:`
- `F.data ==`: `newyear:menu`, `newyear:toggle`

### `cube.py` — Ледяной куб — вход и лавка рыцарей «Походный оплот РП» (этап 1, см. PLAN.md).

- Роутеры: `router`
- Хендлеры: message=2, callback_query=26
- FSM: `CubeProgrammator`, `CubeSecret`
- `F.data.startswith`: `cube:buy:`, `cube:fdep:`, `cube:pick:`, `cube:slot:`, `cube:slotok:`
- `F.data ==`: `cube:enter`, `cube:fcreate`, `cube:fight`, `cube:flask`, `cube:flee`, `cube:forge`, `cube:lake`, `cube:leave`, `cube:mine`, `cube:next`, `cube:paper`, `cube:prog`, `cube:room`, `cube:run`, `cube:secret`, `cube:sharpen`, `cube:shop`, `cube:smith`, `cube:trade`, `cube:water`

### `newyear.py` — Подарок новогоднего ивента «🎁 Забрать подарок» (A1, см. PLAN.md).

- Роутеры: `router`
- Хендлеры: message=0, callback_query=1

### `lottery.py` — Новогодняя лотерея (A4, см. PLAN.md): билеты за 35 НМ, номера по порядку.

- Роутеры: `router`
- Хендлеры: message=0, callback_query=2
- `F.data.startswith`: `lottery:buy:`
- `F.data ==`: `lottery:menu`

### `admin_berries.py` — Админ-редактор ягод леса по зонам (как грибы): шанс, добавить, убрать, создать.

- Роутеры: `router`
- Хендлеры: message=4, callback_query=8
- FSM: `BerryAdmin`
- `F.data.startswith`: `berry:add:(glade|clearing)$`, `berry:chance:(glade|clearing):.+$`, `berry:del:(glade|clearing):.+$`, `berry:eseason:(glade|clearing):(all|winter|spring|summer|autumn)$`, `berry:new:(glade|clearing)$`, `berry:pick:(glade|clearing):\d+$`, `berry:row:(glade|clearing):.+$`, `berry:zone:(glade|clearing)$`

### `create_skip.py` — Кнопки шагов создания: «⏭ Пропустить» и «❌ Отменить создание».

- Роутеры: `router`
- Хендлеры: message=0, callback_query=2
- `F.data ==`: `create:cancel`, `create:skip`

### `fire_event.py` — Дни Пламенного Круговорота — праздничное событие (ТЗ — FIRE_EVENT.md).

- Роутеры: `router`
- Хендлеры: message=0, callback_query=19
- `F.data.startswith`: `fireevent:attack:`, `fireevent:backfork:`, `fireevent:bait:`, `fireevent:baitset:`, `fireevent:cont:`, `fireevent:dgive:`, `fireevent:donate:`, `fireevent:fishing:`, `fireevent:leave:`, `fireevent:potion:`, `fireevent:potionok:`, `fireevent:step:`, `fireevent:wellback:`, `fireevent:xchg:`
- `F.data ==`: `fireevent:enter`, `fireevent:go`, `fireevent:potioncancel`, `fireevent:shop`, `fireevent:souvenir`

### `nii.py` — НИИ Северной Кибернетики и кремниевых систем — здание обратной связи.

- Роутеры: `router`
- Хендлеры: message=2, callback_query=7
- FSM: `NiiWrite`
- `F.data.startswith`: `nii:set:`, `nii:view:`
- `F.data ==`: `nii:all`, `nii:menu_back`, `nii:mine`, `nii:no_photo`, `nii:write`

### `tourist_booklet.py` — Буклет туриста: чек-лист городских локаций и разовая награда.

- Роутеры: `router`
- Хендлеры: message=0, callback_query=2
- `F.data ==`: `booklet:claim`, `booklet:menu`

### `duel.py` — Дом Дуэлей — PvP-арена «зона на зону».

- Роутеры: `router`
- Хендлеры: message=0, callback_query=12
- `F.data.startswith`: `duel:accept:`, `duel:atk:`, `duel:cancel:`, `duel:decline:`, `duel:def:`, `duel:invite:`, `duel:leave:`
- `F.data ==`: `duel:card:buy`, `duel:help`, `duel:list`, `duel:menu`, `duel:top`

### `mvd.py` — —

- Роутеры: `router`
- Хендлеры: message=0, callback_query=3
- `F.data.startswith`: `mvd:arch:`, `mvd:archive:`
- `F.data ==`: `mvd:menu`

### `kgb.py` — Здание КГБ: вход (глава КГБ и Хранитель) и выдача паспортов Нордхайма.

- Роутеры: `router`
- Хендлеры: message=12, callback_query=13
- FSM: `KgbPassport`
- `F.data.startswith`: `kgb:arch:`, `kgb:archcard:`, `kgb:go:`, `kgb:pick:`, `kgb:sex:`, `kgb:user:`
- `F.data ==`: `kgb:archive`, `kgb:cancel`, `kgb:confirm`, `kgb:issue`, `kgb:keep`, `kgb:menu`, `kgb:nophoto`

