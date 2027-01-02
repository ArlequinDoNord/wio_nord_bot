# -*- coding: utf-8 -*-
"""Язык интерфейса: русский (по умолчанию) и английский.

Язык пилота хранится в users.lang. LangMiddleware на каждом обновлении кладёт
язык пользователя в ContextVar — поэтому t() и клавиатуры работают без передачи
языка через все функции. Строки, которых нет в словаре, остаются русскими.
"""
import contextvars

from aiogram import BaseMiddleware

SUPPORTED = ("ru", "en")
_current = contextvars.ContextVar("interface_lang", default="ru")

STRINGS = {
    # клан-холл: кухня (меню, разделка, измельчение)
    "ck.btn.cut_fish": {"ru": "🔪 Разделка рыбы", "en": "🔪 Cut fish"},
    "ck.btn.cut_meat": {"ru": "🔪 Разделка мяса", "en": "🔪 Cut meat"},
    "ck.btn.cut_mush": {"ru": "🔪 Разделка грибов", "en": "🔪 Cut mushrooms"},
    "ck.btn.mush_proc": {"ru": "🍄 Переработка грибов и ягод", "en": "🍄 Process mushrooms and berries"},
    "ck.btn.mush_only": {"ru": "🍄 Переработка грибов", "en": "🍄 Process mushrooms"},
    "ck.btn.grind": {"ru": "🥄 Измельчить", "en": "🥄 Grind"},
    "ck.btn.inside": {"ru": "🔙 Внутрь здания", "en": "🔙 Back to building"},
    "ck.btn.enter": {"ru": "🚪 Внутрь здания", "en": "🚪 Enter building"},
    "ck.btn.back_kitchen": {"ru": "🔙 К кухне", "en": "🔙 Back to kitchen"},
    "ck.btn.back_recipes": {"ru": "🔙 К рецептам", "en": "🔙 Back to recipes"},
    "ck.btn.cook": {"ru": "🏭 Готовить ({time} сек)", "en": "🏭 Cook ({time} sec)"},
    "ck.cut.fish": {"ru": "Разделка рыбы", "en": "Fish cutting"},
    "ck.cut.meat": {"ru": "Разделка мяса", "en": "Meat cutting"},
    "ck.cut.mush": {"ru": "Разделка грибов", "en": "Mushroom cutting"},
    "ck.cut.header": {"ru": "🔪 <b>{title}</b> — клан «{clan}»", "en": "🔪 <b>{title}</b> — clan «{clan}»"},
    "ck.cut.intro": {"ru": "Каждый предмет даёт требуху и продукт. Стоимость: 1 ОД за предмет.",
                     "en": "Each item gives guts and a product. Cost: 1 AP per item."},
    "ck.cut.need_recipe": {"ru": "❌ Нужен рецепт разделки. Купи его в магазине (категория «Рецепты») и изучи.",
                           "en": "❌ You need a cutting recipe. Buy it in the shop (category «Recipes») and learn it."},
    "ck.cut.one": {"ru": "🔪 1 × {item} ({qty} шт.)", "en": "🔪 1 × {item} ({qty} pcs)"},
    "ck.cut.all": {"ru": "🔪 Всё: {item} ({qty} шт.)", "en": "🔪 All: {item} ({qty} pcs)"},
    "help.text": {
        "ru": ("📚 СПРАВОЧНИК Н.О.Р.Д.\n"
               "Нордхаймский Органайзер Регистрации Действий\n\n"
               "⚙️ КОМАНДЫ:\n"
               "/start — вход в систему и главное меню\n"
               "/profile — твой профиль (звание, войска, валюта, экипировка)\n"
               "/shop — магазин товаров\n"
               "/changelog — что нового в боте\n"
               "/help — этот справочник\n\n"
               "🗺️ ИГРА ИДЁТ ЧЕРЕЗ ГЛАВНОЕ МЕНЮ:\n"
               "Профиль — данные пилота, звание, статус, экипировка\n"
               "Инвентарь — твои предметы, передача и использование\n"
               "Магазин — покупка товаров за Нордмарки и ОД\n"
               "Город — локации: Ратуша, Библиотека, Банк (счета, переводы, казна) и другие\n"
               "📝 Сдать отчёт — отчёт о войсках (рекруты и пилоты)\n\n"
               "👑 Админ-панель — управление (для администраторов)\n\n"
               "Туристам доступен ограниченный функционал. Статус «Рекрут» выдаётся администраторами после проверки."),
        "en": ("📚 N.O.R.D. GUIDE\n"
               "Nordheim Organizer for Registration and Deeds\n\n"
               "⚙️ COMMANDS:\n"
               "/start — log in and open the main menu\n"
               "/profile — your profile (rank, troops, currency, gear)\n"
               "/shop — the shop\n"
               "/changelog — what's new in the bot\n"
               "/help — this guide\n\n"
               "🗺️ THE GAME RUNS THROUGH THE MAIN MENU:\n"
               "Profile — pilot data, rank, status, gear\n"
               "Inventory — your items, transfers and use\n"
               "Shop — buy goods for Nordmarks and AP\n"
               "City — locations: Town Hall, Library, Bank (accounts, transfers, treasury) and more\n"
               "📝 Submit report — troop report (recruits and pilots)\n\n"
               "👑 Admin panel — management (for administrators)\n\n"
               "Tourists have limited access. The «Recruit» status is granted by administrators after a check."),
    },
    "ck.mush.only_kitchen": {"ru": "❌ Переработка грибов доступна только на кухне.",
                             "en": "❌ Mushroom processing is only available in the kitchen."},
    "ck.mush.header": {"ru": "🍄 <b>Переработка грибов</b> — Кухня (ур. {level}) — «{clan}»",
                       "en": "🍄 <b>Mushroom processing</b> — Kitchen (lvl {level}) — «{clan}»"},
    "ck.mush.info": {"ru": "Рецепт не нужен. Стоимость: <b>{cost} ОД</b> за 1 гриб.\n"
                           "• Съедобные → «{heal}» (из Гиропора и Ежовика редко выпадает «{essence}»).\n"
                           "• Ядовитые → «{poison}».\n"
                           "⚡ Твои ОД: <b>{ap}/{ap_max}</b>",
                     "en": "No recipe needed. Cost: <b>{cost} AP</b> per mushroom.\n"
                           "• Edible → «{heal}» (Gyropore and Hedgehog rarely give «{essence}»).\n"
                           "• Toxic → «{poison}».\n"
                           "⚡ Your AP: <b>{ap}/{ap_max}</b>"},
    "ck.mush.none": {"ru": "У тебя нет сырых грибов для переработки.",
                     "en": "You have no raw mushrooms to process."},
    "ck.mush.yours": {"ru": "Твои сырые грибы:", "en": "Your raw mushrooms:"},
    "ck.mush.line": {"ru": "  • {icon} {name} ×{qty} → {lo}–{hi} порошка{ess}",
                     "en": "  • {icon} {name} ×{qty} → {lo}–{hi} powder{ess}"},
    "ck.mush.ess": {"ru": ", эссенция {chance}%", "en": ", essence {chance}%"},
    "ck.craft.started": {"ru": "🏭 Начал готовить!", "en": "🏭 Started cooking!"},

    # клан-холл: общие алерты, кухня (грибы/ягоды/разделка), админ-картинки
    "ck.closed": {"ru": "🏗 Клановое здание ещё дорабатывается — скоро откроем.",
                  "en": "🏗 The clan building is still being finished — we'll open it soon."},
    "ck.clan.not_found": {"ru": "❌ Клан не найден.", "en": "❌ Clan not found."},
    "ck.clan.members_only": {"ru": "❌ Доступно только членам клана.", "en": "❌ Only clan members can do this."},
    "ck.rights.none": {"ru": "❌ Недостаточно прав.", "en": "❌ Not enough rights."},
    "ck.exp.slot_empty": {"ru": "❌ В этом слоте нет расширения.", "en": "❌ There is no expansion in this slot."},
    "ck.exp.not_working": {"ru": "❌ Это расширение пока не работает.", "en": "❌ This expansion isn't working yet."},
    "ck.berry.only_kitchen": {"ru": "❌ Переработка ягод доступна только на кухне.",
                              "en": "❌ Berry processing is only available in the kitchen."},
    "ck.mush.btn_one": {"ru": "{icon} {name}: 1 шт. ({cost} ОД)", "en": "{icon} {name}: 1 pc. ({cost} AP)"},
    "ck.mush.btn_all": {"ru": "Все ×{qty} ({ap} ОД)", "en": "All ×{qty} ({ap} AP)"},
    "ck.berry.head": {"ru": "🫐 <b>Переработка ягод</b> — {cost} ОД за 1 ягоду.",
                      "en": "🫐 <b>Berry processing</b> — {cost} AP per berry."},
    "ck.mush.done_toast": {"ru": "✅ Грибы переработаны!", "en": "✅ Mushrooms processed!"},
    "ck.berry.done_toast": {"ru": "✅ Ягоды переработаны!", "en": "✅ Berries processed!"},
    "ck.proc.essence": {"ru": "\n✨ Редкая удача! «{essence}» ×{qty}", "en": "\n✨ Lucky find! «{essence}» ×{qty}"},
    "ck.proc.done": {"ru": "✅ Переработано: <b>{name}</b> ×{count} (−{ap} ОД)\n🎒 Получено: <b>{powder}</b> ×{qty}{ess}",
                     "en": "✅ Processed: <b>{name}</b> ×{count} (−{ap} AP)\n🎒 Received: <b>{powder}</b> ×{qty}{ess}"},
    "ck.cut.guts_part": {"ru": "требуха {guts}, ", "en": "guts {guts}, "},
    "ck.cut.result": {"ru": "🔪 «{item}» x{count}: {guts}ломтики {slices}, филе {fillet}, изысканное {exquisite}.",
                      "en": "🔪 «{item}» x{count}: {guts}slices {slices}, fillet {fillet}, exquisite {exquisite}."},
    "ck.adm.bld_photo_ask": {"ru": "🖼 Пришли фото готового здания (☀️ День) для клана «{clan}».\nВсе 4 времени суток (рассвет/день/закат/ночь) — в админ-панели: «Картинки клан-холла».",
                             "en": "🖼 Send the photo of the finished building (☀️ Day) for clan «{clan}».\nAll 4 times of day (dawn/day/sunset/night) — in the admin panel: «Clan hall pictures»."},
    "ck.adm.bld_photo_cleared": {"ru": "✅ Картинки здания убраны (все 4 времени суток).",
                                 "en": "✅ Building pictures removed (all 4 times of day)."},
    "ck.adm.bld_photo_saved": {"ru": "✅ Фото здания «{clan}» ({tod}) сохранено.",
                               "en": "✅ Building photo «{clan}» ({tod}) saved."},
    "ck.adm.constr_ask": {"ru": "🏗 Пришли общую картинку-заглушку с видом на стройку (для всех строящихся зданий кланов):",
                          "en": "🏗 Send the shared construction placeholder picture (for all clan buildings under construction):"},
    "ck.adm.constr_saved": {"ru": "✅ Общая картинка-заглушка стройки кланового здания сохранена.",
                            "en": "✅ The shared construction placeholder picture for clan buildings is saved."},
    "ck.adm.exp_unknown": {"ru": "❌ Неизвестное расширение.", "en": "❌ Unknown expansion."},
    "ck.adm.exp_photo_ask": {"ru": "🖼 Картинка «{name}».\n{hint}\nОтправь фото — оно станет фоном этого расширения во всех кланах.\n«-» — убрать картинку.",
                             "en": "🖼 Picture «{name}».\n{hint}\nSend a photo — it becomes this expansion's background in all clans.\n«-» — remove the picture."},
    "ck.adm.hint_has": {"ru": "Картинка сейчас есть.", "en": "A picture is set now."},
    "ck.adm.hint_none": {"ru": "Картинки пока нет.", "en": "There is no picture yet."},
    "ck.adm.exp_unrecognized": {"ru": "❌ Расширение не распознано. Открой заново с экрана расширения.",
                                "en": "❌ Expansion not recognized. Open it again from the expansion screen."},
    "ck.adm.exp_photo_saved": {"ru": "✅ Картинка «{name}» обновлена.", "en": "✅ Picture «{name}» updated."},
    "ck.adm.exp_photo_reset": {"ru": "✅ Картинка «{name}» сброшена.", "en": "✅ Picture «{name}» reset."},
    "ck.adm.exp_need_photo": {"ru": "❌ Нужно фото (или «-» чтобы убрать). Открой заново с экрана расширения.",
                              "en": "❌ A photo is needed (or «-» to remove). Open it again from the expansion screen."},
    "ck.tod.dawn": {"ru": "🌅 Рассвет", "en": "🌅 Dawn"},
    "ck.tod.day": {"ru": "☀️ День", "en": "☀️ Day"},
    "ck.tod.sunset": {"ru": "🌇 Закат", "en": "🌇 Sunset"},
    "ck.tod.night": {"ru": "🌙 Ночь", "en": "🌙 Night"},

    # клан-холл: склад, взносы, вывод ресурсов
    "ck.store.head": {"ru": "📦 <b>Клановый склад</b> — «{clan}»", "en": "📦 <b>Clan storage</b> — «{clan}»"},
    "ck.store.empty": {"ru": "Склад пуст. Внеси ресурсы первым!", "en": "The storage is empty. Contribute resources first!"},
    "ck.store.row": {"ru": "• {name} — <b>{qty}</b>", "en": "• {name}: <b>{qty}</b>"},
    "ck.store.total": {"ru": "\nВсего единиц: <b>{total}</b>", "en": "\nTotal units: <b>{total}</b>"},
    "ck.store.rule": {"ru": "\nВклад невозвратен: ресурсы идут на нужды клана. Глава может забрать ресурсы со склада.",
                      "en": "\nContributions are non-refundable: resources go to the clan's needs. The leader can take resources from the storage."},
    "ck.store.donate_head": {"ru": "➕ <b>Внести ресурсы</b> — «{clan}»", "en": "➕ <b>Contribute resources</b> — «{clan}»"},
    "ck.store.donate_pick": {"ru": "Выбери ресурс из инвентаря. Вклад невозвратен.",
                             "en": "Pick a resource from your inventory. Contributions are non-refundable."},
    "ck.store.donate_none": {"ru": "\nУ тебя нет ресурсов для вклада.", "en": "\nYou have no resources to contribute."},
    "ck.store.item_btn": {"ru": "{name} · {qty} шт.", "en": "{name} · {qty} pcs."},
    "ck.store.to_hall_btn": {"ru": "🏰 К зданию клана", "en": "🏰 Back to clan building"},
    "ck.store.back_btn": {"ru": "🔙 К складу", "en": "🔙 Back to storage"},
    "ck.store.back_pick_btn": {"ru": "🔙 К выбору ресурса", "en": "🔙 Back to resource pick"},
    "ck.store.all_btn": {"ru": "Всё ({n})", "en": "All ({n})"},
    "ck.store.donate_item": {"ru": "📦 <b>{name}</b>\n\nУ тебя: <b>{have}</b>\nНа складе клана: <b>{stored}</b>\n\nСколько внести? Вклад невозвратен.",
                             "en": "📦 <b>{name}</b>\n\nYou have: <b>{have}</b>\nIn clan storage: <b>{stored}</b>\n\nHow much to contribute? Non-refundable."},
    "ck.store.not_resource": {"ru": "❌ Это не ресурс.", "en": "❌ This is not a resource."},
    "ck.store.not_enough": {"ru": "❌ Недостаточно ресурсов.", "en": "❌ Not enough resources."},
    "ck.store.donate_fail": {"ru": "❌ Не удалось внести ресурс.", "en": "❌ Couldn't contribute the resource."},
    "ck.store.donated": {"ru": "✅ Внесено: {name} × {qty}", "en": "✅ Contributed: {name} × {qty}"},
    "ck.store.log_head": {"ru": "🧾 <b>Вклады</b> — «{clan}»", "en": "🧾 <b>Contributions</b> — «{clan}»"},
    "ck.store.log_empty": {"ru": "Пока никто ничего не вносил.", "en": "Nobody has contributed anything yet."},
    "ck.store.log_row": {"ru": "• {who}: {item} × {qty}  <i>{day}</i>", "en": "• {who} — {item} × {qty}  <i>{day}</i>"},
    "ck.store.wd_btn": {"ru": "📤 Забрать ресурсы", "en": "📤 Take resources"},
    "ck.store.log_btn": {"ru": "🧾 Вклады", "en": "🧾 Contributions"},
    "ck.store.hall_btn": {"ru": "🏰 Здание клана", "en": "🏰 Clan building"},
    "ck.store.wd_head": {"ru": "📤 <b>Забрать ресурсы</b> — «{clan}»", "en": "📤 <b>Take resources</b> — «{clan}»"},
    "ck.store.wd_empty": {"ru": "На складе ничего нет.", "en": "Nothing in the storage."},
    "ck.store.wd_pick": {"ru": "Выбери ресурс, который хочешь забрать в инвентарь:",
                         "en": "Pick a resource to take into your inventory:"},
    "ck.store.wd_item": {"ru": "📤 <b>{name}</b>\n\nНа складе клана: <b>{stored}</b>\nУ тебя в инвентаре: <b>{have}</b>\n\nСколько забрать?",
                         "en": "📤 <b>{name}</b>\n\nIn clan storage: <b>{stored}</b>\nIn your inventory: <b>{have}</b>\n\nHow much to take?"},
    "ck.store.back_list_btn": {"ru": "🔙 К списку", "en": "🔙 Back to list"},
    "ck.store.wd_leader_only": {"ru": "❌ Только глава клана может забирать ресурсы со склада.",
                                "en": "❌ Only the clan leader can take resources from the storage."},
    "ck.store.no_item": {"ru": "❌ Предмет не найден.", "en": "❌ Item not found."},
    "ck.store.wd_not_enough": {"ru": "❌ Недостаточно ресурсов на складе.", "en": "❌ Not enough resources in the storage."},
    "ck.store.wd_fail": {"ru": "❌ Не удалось забрать ресурс (склад изменился).",
                         "en": "❌ Couldn't take the resource (the storage has changed)."},
    "ck.store.withdrawn": {"ru": "✅ Забрано: {name} × {qty}", "en": "✅ Taken: {name} × {qty}"},

    # клан-холл: выбор и стройка здания
    "ck.hall.choose_btn": {"ru": "🏗 Выбрать: {name} ({price} НМ)", "en": "🏗 Choose: {name} ({price} NM)"},
    "ck.hall.choose_head": {"ru": "🏰 <b>Здание клана</b> — «{clan}»", "en": "🏰 <b>Clan building</b> — «{clan}»"},
    "ck.hall.choose_intro": {"ru": "У клана пока нет собственного здания. Доступные проекты:",
                             "en": "The clan has no building of its own yet. Available projects:"},
    "ck.hall.choose_item": {"ru": "• <b>{name}</b> — слотов: <b>{slots}</b> (макс. ур. {max_lvl}), срок: <b>{days} дн.</b>\n  💰 {price} НМ + 📦 {req}\n  💰 {nores} НМ без ресурсов (двойная цена)",
                            "en": "• <b>{name}</b> — slots: <b>{slots}</b> (max lvl {max_lvl}), time: <b>{days} d.</b>\n  💰 {price} NM + 📦 {req}\n  💰 {nores} NM without resources (double price)"},
    "ck.hall.none": {"ru": "нет", "en": "none"},
    "ck.hall.choose_leader": {"ru": "👑 Выбери проект здания, чтобы начать сбор ресурсов на складе клана.",
                              "en": "👑 Pick a building project to start collecting resources in the clan storage."},
    "ck.hall.choose_wait": {"ru": "⏳ Ожидаем, пока глава клана выберет проект здания.",
                            "en": "⏳ Waiting for the clan leader to pick a building project."},
    "ck.hall.fund_upg_head": {"ru": "⬆️ <b>Улучшение: {cur} → {bname}</b> — «{clan}»",
                              "en": "⬆️ <b>Upgrade: {cur} → {bname}</b> — «{clan}»"},
    "ck.hall.fund_upg_stage": {"ru": "Этап: <b>Сбор ресурсов на улучшение</b> (работы: {days} дн., слотов станет: {slots}, макс. ур.: {max_lvl})",
                               "en": "Stage: <b>collecting resources for the upgrade</b> (work: {days} d., slots will be: {slots}, max lvl: {max_lvl})"},
    "ck.hall.fund_head": {"ru": "🏗 <b>Проект: {bname}</b> — «{clan}»", "en": "🏗 <b>Project: {bname}</b> — «{clan}»"},
    "ck.hall.fund_stage": {"ru": "Этап: <b>Сбор ресурсов</b> (срок постройки: {days} дн., слотов: {slots}, макс. ур.: {max_lvl})",
                           "en": "Stage: <b>collecting resources</b> (build time: {days} d., slots: {slots}, max lvl: {max_lvl})"},
    "ck.hall.fund_res_head": {"ru": "<b>Ресурсы на клановом складе:</b>", "en": "<b>Resources in the clan storage:</b>"},
    "ck.hall.fund_nm_leader": {"ru": "Оплата работ главой: <b>{price} НМ</b> (у тебя: {have} НМ)",
                               "en": "Leader's work payment: <b>{price} NM</b> (yours: {have} NM)"},
    "ck.hall.fund_nores_leader": {"ru": "Без сбора ресурсов: <b>{price} НМ</b> (двойная цена, склад не тратится)",
                                  "en": "Without collecting resources: <b>{price} NM</b> (double price, storage untouched)"},
    "ck.hall.fund_pay_member": {"ru": "💰 Оплата работ главой: <b>{price} НМ</b> + ресурсы",
                                "en": "💰 Leader's work payment: <b>{price} NM</b> + resources"},
    "ck.hall.fund_nores_member": {"ru": "💰 Либо без ресурсов: <b>{price} НМ</b> (двойная цена)",
                                  "en": "💰 Or without resources: <b>{price} NM</b> (double price)"},
    "ck.hall.act_upg": {"ru": "улучшение", "en": "upgrade"},
    "ck.hall.act_build": {"ru": "стройку", "en": "construction"},
    "ck.hall.act_upg_gen": {"ru": "улучшения", "en": "upgrade"},
    "ck.hall.act_build_gen": {"ru": "стройки", "en": "construction"},
    "ck.hall.all_ok": {"ru": "\n✅ Все ресурсы собраны! Глава клана может запустить {action}.",
                       "en": "\n✅ All resources collected! The clan leader can start the {action}."},
    "ck.hall.fund_need": {"ru": "\nВносите ресурсы на склад клана — или глава может оплатить двойную цену ({price} НМ) и начать {action} сразу без ресурсов.",
                          "en": "\nContribute resources to the clan storage — or the leader can pay the double price ({price} NM) and start the {action} right away without resources."},
    "ck.hall.start_upg_btn": {"ru": "🚀 Начать улучшение ({price} НМ)", "en": "🚀 Start upgrade ({price} NM)"},
    "ck.hall.start_build_btn": {"ru": "🚀 Начать строительство ({price} НМ)", "en": "🚀 Start construction ({price} NM)"},
    "ck.hall.nores_upg_btn": {"ru": "💰 Начать улучшение без ресурсов ({price} НМ)",
                              "en": "💰 Start upgrade without resources ({price} NM)"},
    "ck.hall.nores_build_btn": {"ru": "💰 Начать без ресурсов ({price} НМ)", "en": "💰 Start without resources ({price} NM)"},
    "ck.hall.cancel_upg_btn": {"ru": "↩️ Отменить улучшение", "en": "↩️ Cancel upgrade"},
    "ck.hall.cancel_build_btn": {"ru": "↩️ Сменить / отменить проект", "en": "↩️ Change / cancel project"},
    "ck.hall.refresh_btn": {"ru": "🔄 Обновить", "en": "🔄 Refresh"},
    "ck.hall.build_head": {"ru": "🚧 <b>Строительство: {bname}</b> — «{clan}»", "en": "🚧 <b>Construction: {bname}</b> — «{clan}»"},
    "ck.hall.build_work": {"ru": "На стройплощадке кипит работа.", "en": "Work is in full swing at the construction site."},
    "ck.hall.build_started": {"ru": "📅 Начато: <b>{when} UTC</b>", "en": "📅 Started: <b>{when} UTC</b>"},
    "ck.hall.build_ends": {"ru": "🏁 Завершение: <b>{when} UTC</b>", "en": "🏁 Finish: <b>{when} UTC</b>"},
    "ck.hall.build_open": {"ru": "Пока идёт строительство, склад клана остаётся открытым для взносов.",
                           "en": "While construction is under way, the clan storage stays open for contributions."},

    # клан-холл: расширения (управление и установка)
    "ck.exp.head": {"ru": "⚙️ <b>Расширения</b> — «{clan}»", "en": "⚙️ <b>Expansions</b> — «{clan}»"},
    "ck.exp.slots": {"ru": "Доступно слотов: <b>{slots}</b> • макс. уровень: <b>{max_lvl}</b>",
                     "en": "Slots available: <b>{slots}</b> • max level: <b>{max_lvl}</b>"},
    "ck.exp.install_rule": {"ru": "• Установка — бесплатная, тип выбирает глава клана.",
                            "en": "• Installing is free, the clan leader picks the type."},
    "ck.exp.upg_rule": {"ru": "• Улучшение — мгновенное: НМ главы + ресурсы с кланового склада.",
                        "en": "• Upgrades are instant: the leader's NM + resources from the clan storage."},
    "ck.exp.upg_head": {"ru": "<b>Стоимость улучшений:</b>", "en": "<b>Upgrade costs:</b>"},
    "ck.exp.upg_row": {"ru": "• до ур. {lvl}: {parts}", "en": "• up to lvl {lvl}: {parts}"},
    "ck.exp.nm_part": {"ru": "{nm} НМ", "en": "{nm} NM"},
    "ck.exp.manage_leader_only": {"ru": "❌ Управлять расширениями может только глава клана.",
                                  "en": "❌ Only the clan leader can manage expansions."},
    "ck.exp.manage_built_only": {"ru": "❌ Управление расширениями доступно только в готовом здании.",
                                 "en": "❌ Expansions can only be managed in a finished building."},
    "ck.exp.choose_btn": {"ru": "➕ Слот {idx}: выбрать расширение", "en": "➕ Slot {idx}: pick an expansion"},
    "ck.exp.upg_btn": {"ru": "⬆️ {name}: ур. {lvl}→{nxt}", "en": "⬆️ {name}: lvl {lvl}→{nxt}"},
    "ck.exp.install_leader_only": {"ru": "❌ Устанавливать расширения может только глава клана.",
                                   "en": "❌ Only the clan leader can install expansions."},
    "ck.exp.install_built_only": {"ru": "❌ Установка расширений доступна только в готовом здании.",
                                  "en": "❌ Expansions can only be installed in a finished building."},
    "ck.exp.no_slots": {"ru": "❌ В этом здании доступно слотов: {n}.", "en": "❌ This building has {n} slot(s)."},
    "ck.exp.slot_busy": {"ru": "❌ Этот слот уже занят расширением.", "en": "❌ This slot is already taken by an expansion."},
    "ck.exp.all_installed": {"ru": "❌ Все типы расширений уже установлены.", "en": "❌ All expansion types are already installed."},
    "ck.exp.choose_head": {"ru": "🧩 <b>Выбор расширения — слот {slot}</b>", "en": "🧩 <b>Choose an expansion — slot {slot}</b>"},
    "ck.exp.choose_sub": {"ru": "Клан «{clan}», здание: <b>{bname}</b>", "en": "Clan «{clan}», building: <b>{bname}</b>"},
    "ck.exp.choose_types": {"ru": "Доступные типы (каждый — только один раз на клан):",
                            "en": "Available types (each one only once per clan):"},
    "ck.exp.free_install": {"ru": "Установка бесплатна.", "en": "Installation is free."},
    "ck.exp.back_manage_btn": {"ru": "🔙 К управлению расширениями", "en": "🔙 Back to expansion management"},

    # клан-холл: уведомления членам клана (на языке каждого получателя)
    "ck.notify.built": {"ru": "🎉 <b>Строительство завершено!</b>\nЗдание клана «{clan}» — <b>{bname}</b> — открыто!",
                        "en": "🎉 <b>Construction complete!</b>\nClan building «{clan}» — <b>{bname}</b> — is open!"},
    "ck.notify.built_full": {"ru": "🎉 <b>Строительство завершено!</b>\nЗдание клана «{clan}» — <b>{bname}</b> — построено и открыто!",
                             "en": "🎉 <b>Construction complete!</b>\nClan building «{clan}» — <b>{bname}</b> — built and open!"},
    "ck.notify.upgraded": {"ru": "🎉 <b>Улучшение завершено!</b>\nЗдание клана «{clan}» улучшено до «<b>{bname}</b>»!",
                           "en": "🎉 <b>Upgrade complete!</b>\nClan building «{clan}» upgraded to «<b>{bname}</b>»!"},
    "ck.notify.upgraded_open": {"ru": "🎉 <b>Улучшение завершено!</b>\nЗдание клана «{clan}» улучшено до «<b>{bname}</b>» и открыто!",
                                "en": "🎉 <b>Upgrade complete!</b>\nClan building «{clan}» upgraded to «<b>{bname}</b>» and open!"},
    "ck.notify.upg_start": {"ru": "⬆️ <b>Улучшение начато!</b>\nКлан «{clan}» улучшает «<b>{cur}</b>» до «<b>{tgt}</b>».\nЗавершение: <b>{completes}</b>.",
                            "en": "⬆️ <b>Upgrade started!</b>\nClan «{clan}» is upgrading «<b>{cur}</b>» to «<b>{tgt}</b>».\nFinish: <b>{completes}</b>."},
    "ck.notify.build_start": {"ru": "🏗 <b>Стройка начата!</b>\nКлан «{clan}» начал возведение здания «<b>{bname}</b>».\nЗавершение: <b>{completes}</b>.",
                              "en": "🏗 <b>Construction started!</b>\nClan «{clan}» has started building «<b>{bname}</b>».\nFinish: <b>{completes}</b>."},
    "ck.notify.upg_start_full": {"ru": "⬆️ <b>Улучшение начато без сбора ресурсов!</b>\nКлан «{clan}» улучшает «<b>{cur}</b>» до «<b>{tgt}</b>».\nГлава оплатил двойную цену, склад клана не тронут.\nЗавершение: <b>{completes}</b>.",
                                 "en": "⬆️ <b>Upgrade started without collecting resources!</b>\nClan «{clan}» is upgrading «<b>{cur}</b>» to «<b>{tgt}</b>».\nThe leader paid the double price, the clan storage is untouched.\nFinish: <b>{completes}</b>."},
    "ck.notify.build_start_full": {"ru": "🏗 <b>Стройка начата без сбора ресурсов!</b>\nКлан «{clan}» начал возведение здания «<b>{bname}</b>».\nГлава оплатил двойную цену, склад клана не тронут.\nЗавершение: <b>{completes}</b>.",
                                   "en": "🏗 <b>Construction started without collecting resources!</b>\nClan «{clan}» has started building «<b>{bname}</b>».\nThe leader paid the double price, the clan storage is untouched.\nFinish: <b>{completes}</b>."},
    "ck.craft.done": {"ru": "✅ <b>{name}</b> готово!", "en": "✅ <b>{name}</b> is ready!"},
    "ck.craft.qty": {"ru": "Количество: ×{qty}", "en": "Quantity: ×{qty}"},
    "ck.craft.shelf": {"ru": "⏳ Срок годности: {days} дней", "en": "⏳ Shelf life: {days} days"},
    "ck.craft.added": {"ru": "Добавлено в твой инвентарь.", "en": "Added to your inventory."},
    "ck.craft.again": {"ru": "🔄 <b>Можно приготовить ещё:</b>", "en": "🔄 <b>You can cook more:</b>"},
    "ck.craft.again_btn": {"ru": "🔄 Готовить ещё ({ap} ОД)", "en": "🔄 Cook again ({ap} AP)"},
    "ck.grind.title": {"ru": "Измельчить", "en": "Grind"},
    "ck.grind.header": {"ru": "🥄 <b>{title}</b> — клан «{clan}»", "en": "🥄 <b>{title}</b> — clan «{clan}»"},
    "ck.grind.intro": {"ru": "Понижает предмет на один уровень: слайс → 2 дольки, долька → 4 кубика, филе → ломтики (4 или 7). Обратно нельзя.",
                       "en": "Lowers an item by one tier: slice → 2 chunks, chunk → 4 cubes, fillet → slices (4 or 7). Can't be undone."},
    "ck.grind.one": {"ru": "🥄 1 × {item} → {per} «{target}» ({qty} шт.)",
                     "en": "🥄 1 × {item} → {per} «{target}» ({qty} pcs)"},
    "ck.grind.all": {"ru": "🥄 Всё: {item} ({qty} шт.)", "en": "🥄 All: {item} ({qty} pcs)"},
    "ck.grind.none": {"ru": "Подходящих предметов в инвентаре нет.", "en": "No suitable items in your inventory."},
    "ck.rcp.clan": {"ru": "Клан «{clan}» • {exp} ур. {level}", "en": "Clan «{clan}» • {exp} lvl {level}"},
    "ck.rcp.ing": {"ru": "Ингредиенты:", "en": "Ingredients:"},
    "ck.rcp.ap": {"ru": "ОД: <b>{ap}</b> • Время: ~{time} сек", "en": "AP: <b>{ap}</b> • Time: ~{time} sec"},
    "ck.rcp.personal": {"ru": "Крафт личный: ингредиенты и ОД — твои, результат — тебе.",
                        "en": "Personal craft: ingredients and AP are yours, the result goes to you."},
    "ck.rcp.short": {"ru": "⚠️ Не хватает ингредиентов!", "en": "⚠️ Not enough ingredients!"},
    "ck.rcp.not_learned": {"ru": "❌ Ты ещё не изучил этот рецепт.", "en": "❌ You haven't learned this recipe yet."},
    "ck.rcp.wrong_exp": {"ru": "❌ Это расширение не подходит для рецепта.",
                         "en": "❌ This expansion doesn't suit the recipe."},
    "ck.rcp.too_high": {"ru": "❌ Рецепт выше уровня расширения.", "en": "❌ The recipe is above the expansion level."},
    "ck.rcp.not_found": {"ru": "❌ Рецепт не найден.", "en": "❌ Recipe not found."},
    "ck.rcp.no_cook": {"ru": "❌ Здесь нельзя готовить.", "en": "❌ You can't cook here."},

    # клан-холл: здание, комната, библиотека, душевые, дерево, сад, лавка
    "ck.bld.building": {"ru": "Здание: <b>{name}</b>", "en": "Building: <b>{name}</b>"},
    "ck.bld.admin_photo": {"ru": "🖼 Картинка (админ)", "en": "🖼 Picture (admin)"},
    "ck.bld.storage": {"ru": "📦 Склад клана", "en": "📦 Clan storage"},
    "ck.bld.unavailable": {"ru": "❌ Здание клана недоступно.", "en": "❌ The clan building is unavailable."},
    "ck.bld.not_built": {"ru": "❌ Здание клана ещё не построено.", "en": "❌ The clan building isn't built yet."},
    "ck.bld.empty_slot": {"ru": "▫️ <i>Пустой слот</i>", "en": "▫️ <i>Empty slot</i>"},
    "ck.bld.slot_filled": {"ru": "  {idx}. {icon} <b>{name}</b> — ур. {lvl}",
                           "en": "  {idx}. {icon} <b>{name}</b> — lvl {lvl}"},
    "ck.bld.default_name": {"ru": "Здание клана", "en": "Clan building"},
    "ck.bld.new_level": {"ru": "новый уровень", "en": "next level"},
    "ck.bld.inside_head": {"ru": "🚪 <b>Внутри: {bname}</b> — «{clan}»",
                           "en": "🚪 <b>Inside: {bname}</b> — «{clan}»"},
    "ck.bld.slots_head": {"ru": "Слоты расширений ({slots} шт., макс. ур. {max_lvl}):",
                          "en": "Expansion slots ({slots} total, max lvl {max_lvl}):"},
    "ck.bld.usable_note": {"ru": "🛠 Кухня, стол, душевые, сад, библиотека и лавка доступны всем — крафт личный, урожай сада и книги идут на нужды клана.",
                           "en": "🛠 Kitchen, workbench, showers, garden, library and shop are open to everyone: crafting is personal, garden harvest and books go to the clan's needs."},
    "ck.bld.upg_head": {"ru": "🚧 Идёт улучшение до «<b>{target}</b>»", "en": "🚧 Upgrading to «<b>{target}</b>»"},
    "ck.bld.upg_until": {"ru": " (до {when} UTC)", "en": " (until {when} UTC)"},
    "ck.bld.upg_rules": {"ru": "Пока идут работы, доступны слоты и лимиты текущего уровня; ставить и улучшать расширения нельзя, а пользоваться уже установленными — можно.",
                         "en": "While work is under way, the current level's slots and limits are available; expansions can't be installed or upgraded, but installed ones can be used."},
    "ck.bld.storage_note": {"ru": "📦 Клановый склад и взносы доступны всем членам клана.",
                            "en": "📦 Clan storage and contributions are open to all clan members."},
    "ck.bld.exp_btn": {"ru": "{icon} {name} (ур. {level}) — {action}", "en": "{icon} {name} (lvl {level}) — {action}"},
    "ck.bld.act_kitchen": {"ru": "готовить", "en": "cook"},
    "ck.bld.act_workbench": {"ru": "крафтить", "en": "craft"},
    "ck.bld.act_shower": {"ru": "помыться", "en": "wash up"},
    "ck.bld.act_garden": {"ru": "грядки", "en": "garden beds"},
    "ck.bld.act_library": {"ru": "читать", "en": "read"},
    "ck.bld.act_shop": {"ru": "покупать", "en": "shop"},
    "ck.bld.act_open": {"ru": "открыть", "en": "open"},
    "ck.bld.manage_exp": {"ru": "⚙️ Управление расширениями", "en": "⚙️ Manage expansions"},
    "ck.bld.donate": {"ru": "➕ Внести ресурсы", "en": "➕ Contribute resources"},
    "ck.bld.facade_back": {"ru": "🔙 К фасаду здания", "en": "🔙 Back to building facade"},
    "ck.bld.to_clan": {"ru": "🔙 К клану", "en": "🔙 Back to clan"},
    "ck.bld.exp_not_working": {"ru": "❌ {name} пока не работает.", "en": "❌ {name} isn't working yet."},
    "ck.bld.built_head": {"ru": "🏰 <b>{bname}</b> — «{clan}»", "en": "🏰 <b>{bname}</b> — clan «{clan}»"},
    "ck.bld.type_line": {"ru": "• Тип здания: <b>{bname}</b>", "en": "• Building type: <b>{bname}</b>"},
    "ck.bld.slots_line": {"ru": "• Слотов расширений: <b>{slots}</b> (макс. уровень: <b>{max_lvl}</b>)",
                          "en": "• Expansion slots: <b>{slots}</b> (max level: <b>{max_lvl}</b>)"},
    "ck.bld.upg_line": {"ru": "• 🚧 Идёт улучшение до «<b>{target}</b>» (до {completes} UTC)",
                        "en": "• 🚧 Upgrading to «<b>{target}</b>» (until {completes} UTC)"},
    "ck.bld.no_photo": {"ru": "<i>🖼 Индивидуальная картинка здания ещё не загружена.</i>",
                        "en": "<i>🖼 The building's own picture hasn't been uploaded yet.</i>"},
    "ck.bld.welcome": {"ru": "Добро пожаловать в клан-холл!", "en": "Welcome to the clan hall!"},
    "ck.bld.enter_btn": {"ru": "🚪 Войти в здание", "en": "🚪 Enter building"},
    "ck.bld.upgrade_btn": {"ru": "⬆️ Улучшить до «{name}»", "en": "⬆️ Upgrade to «{name}»"},
    "ck.bld.constr_photo": {"ru": "🏗 Фото-заглушка стройки (админ)", "en": "🏗 Construction placeholder photo (admin)"},
    "ck.bld.set_photo": {"ru": "🖼 Установить фото здания (админ)", "en": "🖼 Set building photo (admin)"},
    "ck.bld.clear_photo": {"ru": "❌ Убрать фото здания (админ)", "en": "❌ Remove building photo (admin)"},
    "ck.bld.room.head": {"ru": "{icon} <b>{name}</b> (ур. {level}) — «{clan}»",
                         "en": "{icon} <b>{name}</b> (lvl {level}) — «{clan}»"},
    "ck.bld.room.personal": {"ru": "Крафт личный: ингредиенты и ОД списываются у тебя, результат — в твой инвентарь.",
                             "en": "Personal crafting: ingredients and AP are taken from you, the result goes to your inventory."},
    "ck.bld.room.level_rule": {"ru": "Уровень кланового расширения задаёт, какие рецепты доступны.",
                               "en": "The clan expansion level decides which recipes are available."},
    "ck.bld.room.none_learned": {"ru": "Нет выученных рецептов.", "en": "No recipes learned yet."},
    "ck.bld.room.buy_hint": {"ru": "Купи «📜 Рецепты» в Магазине 🏪 или сдай книгу в клановую библиотеку.",
                             "en": "Buy «📜 Recipes» in the Shop 🏪 or donate a book to the clan library."},
    "ck.bld.room.available": {"ru": "Доступные рецепты:", "en": "Available recipes:"},
    "ck.bld.room.from_lib": {"ru": "Из клановой библиотеки:", "en": "From the clan library:"},
    "ck.bld.room.none_level": {"ru": "Рецептов для этого уровня нет.", "en": "No recipes for this level."},
    "ck.bld.room.locked_own": {"ru": "🔒 Выучено, но нужно расширение выше (твоё — {level} ур.):",
                               "en": "🔒 Learned, but needs a higher expansion (yours — lvl {level}):"},
    "ck.bld.room.locked_clan": {"ru": "🔒 В клановой библиотеке, но нужен уровень выше (твой — {level} ур.):",
                                "en": "🔒 In the clan library, but needs a higher level (yours — lvl {level}):"},
    "ck.bld.room.need_lvl": {"ru": "  • {name} — нужен ур. {req}", "en": "  • {name} — needs lvl {req}"},
    "ck.lib.header": {"ru": "📚 <b>Библиотека рецептов</b> (ур. {level}) — «{clan}»",
                      "en": "📚 <b>Recipe library</b> (lvl {level}) — «{clan}»"},
    "ck.lib.rule": {"ru": "Рецепты из библиотеки доступны ВСЕМ членам клана в кухне и крафтовом столе\n(гейт по уровню кухни/стола — как обычно). Книга сдаётся навсегда.",
                    "en": "Recipes from the library are available to ALL clan members in the kitchen and workbench\n(level gate for kitchen/workbench as usual). A donated book stays in the library forever."},
    "ck.lib.empty": {"ru": "Библиотека пуста. Сдай первую книгу рецептов из инвентаря!",
                     "en": "The library is empty. Donate the first recipe book from your inventory!"},
    "ck.lib.list_head": {"ru": "Рецепты клана:", "en": "Clan recipes:"},
    "ck.lib.total": {"ru": "Всего рецептов: <b>{count}</b>", "en": "Total recipes: <b>{count}</b>"},
    "ck.lib.give_btn": {"ru": "📄 Сдать: {name}", "en": "📄 Donate: {name}"},
    "ck.lib.teaches": {"ru": "Чему учит:", "en": "Teaches:"},
    "ck.lib.back": {"ru": "🔙 К библиотеке", "en": "🔙 Back to library"},
    "ck.lib.not_lib": {"ru": "❌ Это не библиотека.", "en": "❌ This is not a library."},
    "ck.lib.no_book": {"ru": "❌ Этой книги в библиотеке нет.", "en": "❌ That book isn't in the library."},
    "ck.lib.not_installed": {"ru": "❌ Библиотека не установлена.", "en": "❌ The library isn't installed."},
    "ck.house.shower.spa_head": {"ru": "🧖 <b>Банный спа-комплекс</b> (ур. {level}) — «{clan}»",
                                 "en": "🧖 <b>Bathhouse spa</b> (lvl {level}) — «{clan}»"},
    "ck.house.shower.head": {"ru": "🚿 <b>Душевые</b> (ур. {level}) — «{clan}»",
                             "en": "🚿 <b>Showers</b> (lvl {level}) — «{clan}»"},
    "ck.house.shower.can": {"ru": "Раз в игровые сутки можно освежиться: <b>+{ap} ОД</b> и −{sober} мин к состояниям «пьян» и «очень пьян».",
                            "en": "Once per game day you can freshen up: <b>+{ap} AP</b> and −{sober} min off the «drunk» and «very drunk» states."},
    "ck.house.shower.frost": {"ru": "❄️ Морозные состояния (корка, обморожение, ледяной покров, глыба) тоже снимаются.",
                              "en": "❄️ Frost states (crust, frostbite, ice cover, ice block) are removed too."},
    "ck.house.shower.cooldown": {"ru": "Кулдаун личный и общий с душевой в жилье.",
                                 "en": "The cooldown is personal and shared with the housing shower."},
    "ck.house.shower.done_today": {"ru": "✅ Сегодня ты уже мылся — приходи после сброса суток.",
                                   "en": "✅ You've already washed up today — come back after the daily reset."},
    "ck.house.shower.btn": {"ru": "🚿 Принять душ (+{ap} ОД)", "en": "🚿 Take a shower (+{ap} AP)"},
    "ck.house.shower.today_alert": {"ru": "🚿 Сегодня ты уже мылся — приходи завтра.",
                                    "en": "🚿 You've already washed up today — come back tomorrow."},
    "ck.house.shower.ok_alert": {"ru": "🚿 Освежился: +{ap} ОД!", "en": "🚿 Freshened up: +{ap} AP!"},
    "ck.house.shower.sober_alert": {"ru": "🍺 {titles}: −{sober} мин.", "en": "🍺 {titles}: −{sober} min."},
    "ck.house.shower.sober_all": {"ru": "✅ Ты совсем трезв.", "en": "✅ You're completely sober."},
    "ck.house.shower.no_slot": {"ru": "❌ В этом слоте нет душевых.", "en": "❌ There are no showers in this slot."},
    "ck.house.tree.head": {"ru": "🌳 *{name}* (слот {slot})\n", "en": "🌳 *{name}* (slot {slot})\n"},
    "ck.house.tree.intro": {"ru": "Тёплое клановое Древо из Круговорота: члены клана медитируют у его корней, а крона со временем зреет Эссенцией Памяти.",
                            "en": "The warm clan Tree from the Cycle: clan members meditate at its roots, and its crown slowly ripens Memory Essence."},
    "ck.house.tree.medit_can": {"ru": "🧘 Раз в сутки у Древа: медитация — +{ap} ОД (в дополнение к домашней Лампе).",
                                "en": "🧘 Once a day at the Tree: meditation gives +{ap} AP (on top of the home Lamp)."},
    "ck.house.tree.medit_done": {"ru": "🧘 Ты уже медитировал у Древа сегодня — приходи завтра.",
                                 "en": "🧘 You already meditated at the Tree today — come back tomorrow."},
    "ck.house.tree.ripening": {"ru": "🌿 Эссенция Памяти зреет: через ~{days} сут. ({when}), каждые {every} суток.",
                               "en": "🌿 Memory Essence is ripening: in ~{days} days ({when}), every {every} days."},
    "ck.house.tree.ripe": {"ru": "🌿 Эссенция Памяти созрела! Глава может её собрать.",
                           "en": "🌿 Memory Essence is ripe! The leader can collect it."},
    "ck.house.tree.timer_wait": {"ru": "🌿 Таймер Эссии запустится при установке Древа.",
                                 "en": "🌿 The Essence timer starts when the Tree is installed."},
    "ck.house.tree.lamps": {"ru": "🪔 Ламп у членов клана: {lamps}/{req} (уходит вместе с Древом).",
                            "en": "🪔 Lamps among clan members: {lamps}/{req} (they go with the Tree)."},
    "ck.house.tree.medit_btn": {"ru": "🧘 Медитировать у Древа (+{ap} ОД)", "en": "🧘 Meditate at the Tree (+{ap} AP)"},
    "ck.house.tree.collect_btn": {"ru": "🍯 Собрать {name}", "en": "🍯 Collect {name}"},
    "ck.house.tree.ripening_btn": {"ru": "🌿 {name} зреет…", "en": "🌿 {name} is ripening…"},
    "ck.house.tree.medit_ok": {"ru": "🧘 Медитация у Древа: +{gained} ОД!", "en": "🧘 Meditation at the Tree: +{gained} AP!"},
    "ck.house.tree.leader_collect": {"ru": "❌ Собрать Эссенцию может только глава клана.",
                                     "en": "❌ Only the clan leader can collect the Essence."},
    "ck.house.tree.no_item": {"ru": "⚠️ Предмет Эссии не заведён.", "en": "⚠️ The Essence item isn't set up."},
    "ck.house.tree.leader_only": {"ru": "❌ Только глава клана.", "en": "❌ Clan leader only."},
    "ck.house.tree.to_inv": {"ru": "🎒 В инвентарь (на продажу)", "en": "🎒 To inventory (for sale)"},
    "ck.house.tree.to_store": {"ru": "📦 На склад клана (в запас)", "en": "📦 To clan storage (in reserve)"},
    "ck.house.tree.back": {"ru": "🔙 К Древу", "en": "🔙 Back to the Tree"},
    "ck.house.tree.choose": {"ru": "🌿 <b>{msg}</b>\n\nБольшой кристалл янтаря «{name}» созрел!\nКуда поместить?",
                             "en": "🌿 <b>{msg}</b>\n\nA large amber crystal «{name}» has ripened!\nWhere should it go?"},
    "ck.house.tree.inv_ok": {"ru": "🎒 «{name}» в инвентаре: продать за {sell} НМ на скупке или сберечь.",
                             "en": "🎒 «{name}» is in your inventory: sell it for {sell} NM at the buyer or keep it."},
    "ck.house.tree.store_ok": {"ru": "📦 «{name}» отправлен на склад клана — в запас для будущих крафтов.",
                               "en": "📦 «{name}» sent to clan storage, kept in reserve for future crafts."},
    "ck.house.garden.header": {"ru": "🌱 <b>Сад</b> (ур. {level}) — «{clan}»", "en": "🌱 <b>Garden</b> (lvl {level}) — «{clan}»"},
    "ck.house.garden.plots": {"ru": "Здание: <b>{bname}</b> • Грядок: <b>{plots}</b>",
                              "en": "Building: <b>{bname}</b> • Beds: <b>{plots}</b>"},
    "ck.house.garden.plant_rule": {"ru": "Сажать может любой член клана (семя списывается из твоего инвентаря).",
                                   "en": "Any clan member can plant (the seed is taken from your inventory)."},
    "ck.house.garden.harvest_rule": {"ru": "Собирает урожай только глава клана — плоды идут в клановый склад.",
                                     "en": "Only the clan leader harvests: the fruit goes to clan storage."},
    "ck.house.garden.empty": {"ru": "▫️ <i>Пустая грядка</i>", "en": "▫️ <i>Empty bed</i>"},
    "ck.house.garden.tail_stage": {"ru": "{stage}, до след. стадии {days} сут.", "en": "{stage}, next stage in {days} days"},
    "ck.house.garden.tail_fruits": {"ru": "{stage}, 🍎 плодов: {fruits}/5", "en": "{stage}, 🍎 fruit: {fruits}/5"},
    "ck.house.garden.tail_wait": {"ru": "{stage}, до плодов {days} сут.", "en": "{stage}, fruit in {days} days"},
    "ck.house.garden.planted_by": {"ru": " (посадил: {name})", "en": " (planted by: {name})"},
    "ck.house.garden.ripe_hint": {"ru": "<i>Собрать спелые плоды на клановый склад может глава клана.</i>",
                                  "en": "<i>Only the clan leader can move ripe fruit to clan storage.</i>"},
    "ck.house.garden.plant_btn": {"ru": "🌱 Грядка {plot}: посадить семечко", "en": "🌱 Bed {plot}: plant a seed"},
    "ck.house.garden.harvest_btn": {"ru": "🍎 Грядка {plot} ({plant}): собрать ×{fruits}",
                                    "en": "🍎 Bed {plot} ({plant}): harvest ×{fruits}"},
    "ck.house.garden.harvest_all_btn": {"ru": "🧺 Собрать весь урожай ({total} шт.)",
                                        "en": "🧺 Harvest all ({total} pcs)"},
    "ck.house.garden.no_slot": {"ru": "❌ В этом слоте нет сада.", "en": "❌ There is no garden in this slot."},
    "ck.house.garden.no_plot": {"ru": "❌ Такой грядки в саду нет.", "en": "❌ There is no such bed in the garden."},
    "ck.house.garden.plot_busy": {"ru": "❌ Грядка уже занята.", "en": "❌ That bed is already taken."},
    "ck.house.garden.plant_head": {"ru": "🌱 <b>Посадка на грядку {plot}</b> — «{clan}»",
                                   "en": "🌱 <b>Planting in bed {plot}</b> — «{clan}»"},
    "ck.house.garden.pick_seed": {"ru": "Выбери семечко из личного инвентаря:", "en": "Pick a seed from your inventory:"},
    "ck.house.garden.no_seeds": {"ru": "В твоём инвентаре нет семян.", "en": "You have no seeds in your inventory."},
    "ck.house.garden.seed_btn": {"ru": "🌱 {name} ({qty} шт.)", "en": "🌱 {name} ({qty} pcs)"},
    "ck.house.garden.back": {"ru": "🔙 К саду", "en": "🔙 Back to garden"},
    "ck.house.garden.planted_ok": {"ru": "🌱 На грядку {plot} посажено: {msg}!", "en": "🌱 Planted in bed {plot}: {msg}!"},
    "ck.house.garden.leader_only": {"ru": "❌ Собирать урожай кланового сада может только глава клана.",
                                    "en": "❌ Only the clan leader can harvest the clan garden."},
    "ck.house.garden.harvest_ok": {"ru": "🍎 Собрано на склад клана: {name} ×{qty}!",
                                   "en": "🍎 Harvested to clan storage: {name} ×{qty}!"},
    "ck.house.garden.none_ripe": {"ru": "❌ Спелых плодов для сбора пока нет.", "en": "❌ No ripe fruit to harvest yet."},
    "ck.house.garden.harvest_all_ok": {"ru": "🧺 Собрано на склад клана: {summary}!",
                                       "en": "🧺 Harvested to clan storage: {summary}!"},
    "ck.shop.header": {"ru": "🏪 <b>Клановая лавка</b> (ур. {level}) — «{clan}»", "en": "🏪 <b>Clan shop</b> (lvl {level}) — «{clan}»"},
    "ck.shop.limit_today": {"ru": "Покупок на тебя сегодня: <b>{bought}</b> из {limit}, лимит общий на всю лавку. Сутки — игровое время города.",
                            "en": "Purchases for you today: <b>{bought}</b> of {limit}; the limit is shared across the whole shop. Days follow the city's game time."},
    "ck.shop.empty": {"ru": "Лавка пока пуста — админ добавит товары накидкой и дисплеем.",
                      "en": "The shop is empty for now. The admin will stock it soon."},
    "ck.shop.items": {"ru": "Товары:", "en": "Items:"},
    "ck.shop.stock": {"ru": "ост. {n}", "en": "left {n}"},
    "ck.shop.row": {"ru": "  • {name} — 💰 {price} НМ ({stock})", "en": "  • {name} — 💰 {price} NM ({stock})"},
    "ck.shop.item_btn": {"ru": "🛒 {name} — 💰 {price} НМ", "en": "🛒 {name} — 💰 {price} NM"},
    "ck.shop.not_installed": {"ru": "❌ Лавка не установлена.", "en": "❌ The shop isn't installed."},
    "ck.shop.unavailable": {"ru": "❌ Товар скрыт или распродан.", "en": "❌ The item is hidden or sold out."},
    "ck.shop.pcs": {"ru": "{n} шт.", "en": "{n} pcs"},
    "ck.shop.limit": {"ru": "Лимит: {limit}/день.\n", "en": "Limit: {limit}/day.\n"},
    "ck.shop.no_limit": {"ru": "Без лимита на день.", "en": "No daily limit."},
    "ck.shop.no_limit_word": {"ru": "без лимита", "en": "no limit"},
    "ck.shop.card": {"ru": "🛒 {name} — 💰 {price} НМ\nОплата НМ со склада клана: {avail}\n{limit_text}Осталось за сутки: {left}\n\n{desc}",
                     "en": "🛒 {name} — 💰 {price} NM\nNM paid from clan storage: {avail}\n{limit_text}Left today: {left}\n\n{desc}"},
    "ck.shop.buy_btn": {"ru": "✅ Купить", "en": "✅ Buy"},
    "ck.shop.back_btn": {"ru": "🏪 В лавку", "en": "🏪 Back to shop"},
    "ck.shop.left_extra": {"ru": " Осталось покупок сегодня: {left}.", "en": " Purchases left today: {left}."},

    # главное меню (reply-кнопки)
    "btn.profile": {"ru": "Профиль", "en": "Profile"},
    "btn.report": {"ru": "📝 Сдать отчёт", "en": "📝 Submit report"},
    "btn.inventory": {"ru": "Инвентарь", "en": "Inventory"},
    "btn.shop": {"ru": "Магазин", "en": "Shop"},
    "btn.housing": {"ru": "🏠 Жильё", "en": "🏠 Housing"},
    "btn.city": {"ru": "Город", "en": "City"},
    "btn.news": {"ru": "📰 Новости Нордхайма", "en": "📰 Nordheim news"},
    "btn.wall": {"ru": "🧱 Стена изречений", "en": "🧱 Wall of sayings"},
    "btn.admin": {"ru": "👑 Админ-панель", "en": "👑 Admin panel"},
    "btn.lang": {"ru": "🌐 English", "en": "🌐 Русский"},
    "menu.choose": {"ru": "Выберите действие:", "en": "Choose an action:"},
    "lang.switched_en": {"ru": "🌐 Язык: English", "en": "🌐 Language: English"},
    "lang.switched_ru": {"ru": "🌐 Язык: Русский", "en": "🌐 Language: Русский"},
    # город
    "city.caption": {"ru": "🏰 Город Аркхольм:", "en": "🏰 City of Arkholm:"},
    "city.speech_none": {"ru": "📢 Речь представителя: пока не произнесена.",
                         "en": "📢 Representative's speech: not given yet."},
    "city.speech_title": {"ru": "📢 Речь представителя", "en": "📢 Representative's speech"},
    "city.back": {"ru": "🔙 В город", "en": "🔙 Back to city"},
    "city.business": {"ru": "💼 Деловой квартал", "en": "💼 Business quarter"},
    "city.admin": {"ru": "🏢 Административный квартал", "en": "🏢 Administrative quarter"},
    "city.countryside": {"ru": "🌲 Загородные территории", "en": "🌲 Countryside"},
    # профиль (кнопки)
    "profile.set_photo": {"ru": "Изменить фото", "en": "Change photo"},
    "profile.choose_status": {"ru": "Выбрать статус", "en": "Choose status"},
    "profile.about": {"ru": "📖 О себе", "en": "📖 About me"},
    "snow.city_btn": {"ru": "❄️ Снежки", "en": "❄️ Snowballs"},
    "fish.lake.head_winter": {"ru": "❄️ ОЗЕРО ВО ЛЬДУ — рыбалка через лунку", "en": "❄️ LAKE UNDER ICE — ice-hole fishing"},
    "fish.lake.no_rod_winter": {"ru": "🎣 Удочка: нет — зимой нужна «Удочка для зимней рыбалки» (магазин → Рыбалка)",
                                "en": "🎣 Rod: none — in winter you need the «Winter fishing rod» (shop → Fishing)"},
    "fish.lake.no_rod_winter_cast": {"ru": "❌ Зимой озеро во льду: нужна «Удочка для зимней рыбалки» (магазин → Рыбалка), чтобы ловить через лунку.",
                                     "en": "❌ In winter the lake is under ice: you need the «Winter fishing rod» (shop → Fishing) to fish through the hole."},
    "snow.menu": {"ru": "❄️ СНЕЖКИ\n\nСнежков у тебя: {count}. Сила следующего: {power} ОД.\nСлепить снежок стоит {ap} ОД.",
                  "en": "❄️ SNOWBALLS\n\nSnowballs you have: {count}. Next one's power: {power} AP.\nMaking a snowball costs {ap} AP."},
    "snow.btn_make": {"ru": "🧊 Слепить снежок", "en": "🧊 Make a snowball"},
    "snow.btn_throw": {"ru": "🎯 Кинуть снежок", "en": "🎯 Throw a snowball"},
    "snow.btn_make_icy": {"ru": "🧊 Слепить ледяной снежок", "en": "🧊 Make an icy snowball"},
    "snow.btn_throw_icy": {"ru": "🎯 Кинуть ледяной снежок", "en": "🎯 Throw an icy snowball"},
    "snow.btn_def": {"ru": "🏰 Снежная оборона", "en": "🏰 Snow defense"},
    "snow.btn_rating": {"ru": "🏆 Рейтинг баталий", "en": "🏆 Battle rating"},
    "snow.rating.title": {"ru": "🏆 РЕЙТИНГ СНЕЖКОВЫХ БАТАЛИЙ", "en": "🏆 SNOWBALL BATTLE RATING"},
    "snow.rating.line": {"ru": "{place}. {name} — {points} очк.", "en": "{place}. {name} — {points} pts"},
    "snow.rating.empty": {"ru": "Пока никто не попадал снежками.", "en": "Nobody has hit with a snowball yet."},
    "snow.rating.you": {"ru": "Твоё место: {place} ({points} очк.)", "en": "Your place: {place} ({points} pts)"},
    "snow.rating.you_none": {"ru": "Ты пока не в рейтинге: попади снежком.",
                             "en": "You are not ranked yet: land a snowball."},
    "snow.rating.page": {"ru": "Страница {page} из {pages}", "en": "Page {page} of {pages}"},
    "snow.rating.rules": {
        "ru": "Очки: попадание +{hit}, списание ОД +{ap}, разрушение крепости +{fort} (сверх попадания).",
        "en": "Points: hit +{hit}, AP taken +{ap}, fort destroyed +{fort} (on top of the hit).",
    },
    "snow.regalia_you": {
        "ru": "👑 Ты держатель «{regalia}»: твои снежки снимают на 1 ОД больше, в тебя попадают на 3% реже. "
              "Ледяная глыба тебе не грозит. Держишь, пока тебя не обогнали.",
        "en": "👑 You hold “{regalia}”: your snowballs take 1 AP more, you get hit 3% less often. "
              "The ice block doesn't touch you. You keep it until someone passes you.",
    },
    "snow.regalia_new": {
        "ru": "👑 {regalia} переходит к пилоту {name}! Теперь он первый в рейтинге снежных баталий.",
        "en": "👑 {regalia} passes to pilot {name}! Now they lead the snow battle rating.",
    },
    "snow.rating.btn_refresh": {"ru": "🔄 Обновить", "en": "🔄 Refresh"},
    "snow.left": {"ru": "❄️ Снежков осталось: {count}.", "en": "❄️ Snowballs left: {count}."},
    "snow.btn_again": {"ru": "🎯 Ещё в {target}", "en": "🎯 Again at {target}"},
    "snow.btn_other_target": {"ru": "🎯 Выбрать другую цель", "en": "🎯 Pick another target"},
    "snow.made_icy": {"ru": "❄️ Ледяной снежок слеплен (сила {power} ОД). Теперь его можно кинуть.",
                      "en": "❄️ Ice snowball made (power {power} AP). You can throw it now."},
    "snow.chat_hit_icy": {"ru": "❄️ {thrower} кидается ледяными снежками в пилота {target}! −{ap} ОД.",
                          "en": "❄️ {thrower} throws ice snowballs at pilot {target}! −{ap} AP."},
    "snow.btn_make_again": {"ru": "🧊 Слепить ещё один", "en": "🧊 Make one more"},
    "snow.btn_fort": {"ru": "🏰 Построить крепость ({cost} снежков)", "en": "🏰 Build a fort ({cost} snowballs)"},
    "snow.btn_snowman": {"ru": "⛄ Слепить снеговика ({cost} снежков)", "en": "⛄ Make a snowman ({cost} snowballs)"},
    "snow.fort_built": {"ru": "Крепость уже построена.", "en": "The fort is already built."},
    "snow.max_snowmen": {"ru": "Полный комплект снеговиков уже есть (2).", "en": "You already have a full set of snowmen (2)."},
    "snow.fort_done": {"ru": "🏰 Крепость построена: примет до {absorb} снежков без урона.", "en": "🏰 Fort built: it takes up to {absorb} snowballs without damage."},
    "snow.snowman_done": {"ru": "⛄ Снеговик слеплен.", "en": "⛄ Snowman made."},
    "snow.def_text": {"ru": ("❄️ СНЕЖНАЯ ОБОРОНА\n\nПлощадка: {state}\n"
                            "Снеговики: {snowmen}/{snowmen_max}\nКрепость: {fort} (принимает {absorb} из {absorb_max})\n\n"
                            "БОНУСЫ СНЕГОВИКОВ\n+{atk}% к шансу попасть\n+{dodge}% к шансу увернуться\n"
                            "Лепка снежка: {ap} ОД\n\n"
                            "СНЕЖКИ И СТАТИСТИКА\nСнежков у тебя: {count}\nПопаданий: {hits}\nПромахов: {misses}"),
                      "en": ("❄️ SNOW DEFENSE\n\nSite: {state}\n"
                             "Snowmen: {snowmen}/{snowmen_max}\nFort: {fort} (takes {absorb} of {absorb_max})\n\n"
                             "SNOWMAN BONUSES\n+{atk}% to hit\n+{dodge}% to dodge\n"
                             "Snowball making: {ap} AP\n\n"
                             "SNOWBALLS AND STATS\nSnowballs you have: {count}\nHits: {hits}\nMisses: {misses}")},
    "snow.state.empty": {"ru": "пустая снежная площадка", "en": "empty snow field"},
    "snow.state.snowman1": {"ru": "один снеговик", "en": "one snowman"},
    "snow.state.snowman2": {"ru": "два снеговика", "en": "two snowmen"},
    "snow.state.fort": {"ru": "крепость", "en": "fort"},
    "snow.state.fort_snowman1": {"ru": "крепость и снеговик", "en": "fort and a snowman"},
    "snow.state.fort_snowman2": {"ru": "крепость и два снеговика", "en": "fort and two snowmen"},
    "snow.state.ice": {"ru": "ледяная крепость", "en": "ice fort"},
    "snow.state.ice_snowman1": {"ru": "ледяная крепость и снеговик", "en": "ice fort and a snowman"},
    "snow.state.ice_snowman2": {"ru": "ледяная крепость и два снеговика", "en": "ice fort and two snowmen"},
    "snow.chat_fort": {"ru": "🏰 {thrower} атакует крепость {target}.",
                       "en": "🏰 {thrower} is attacking {target}'s fort."},
    "snow.hit_fort_self": {"ru": "🏰 Попадание в крепость {target}: урона нет, крепость приняла снежок.",
                           "en": "🏰 Hit on {target}'s fort: no damage, the fort took the snowball."},
    "snow.fort_destroyed_self": {"ru": "💥 Крепость {target} не выдержала и рухнула. Нужна новая.",
                                 "en": "💥 {target}'s fort collapsed. A new one is needed."},
    "snow.not_season": {"ru": "❄️ Зима начнётся 1 декабря в 10:00 по МСК. Пока снежков нет.",
                        "en": "❄️ Winter starts on December 1 at 10:00 MSK. No snowballs until then."},
    "snow.no_ap": {"ru": "❌ Не хватает ОД, чтобы слепить снежок.", "en": "❌ Not enough AP to make a snowball."},
    "snow.no_user": {"ru": "Сначала нажми /start", "en": "Press /start first"},
    "snow.made": {"ru": "🧊 Снежок слеплен (сила {power} ОД). Теперь его можно кинуть.",
                  "en": "🧊 Snowball made (power {power} AP). You can throw it now."},
    "snow.no_snowballs": {"ru": "❌ У тебя нет снежков. Сначала слепи.", "en": "❌ You have no snowballs. Make one first."},
    "snow.no_targets": {"ru": "❌ Некого закидать: никто не заходил в бота за последние {days} суток.",
                        "en": "❌ No targets: nobody has been in the bot during the last {days} days."},
    "snow.pick_title": {"ru": "🎯 Кому кинуть снежок? Показаны пилоты, заходившие за последние {days} суток.",
                        "en": "🎯 Who do you throw at? Pilots active in the last {days} days."},
    "snow.target_gone": {"ru": "❌ Этот пилот уже не в списке целей.", "en": "❌ This pilot is no longer a target."},
    "snow.verb_hit_m": {"ru": "попал", "en": "hit"},
    "snow.verb_hit_f": {"ru": "попала", "en": "hit"},
    "snow.chat_hit": {"ru": "❄️ {thrower} кидается снежками в пилота {target}! −{ap} ОД.",
                      "en": "❄️ {thrower} throws snowballs at pilot {target}! −{ap} AP."},
    "snow.hit_self": {"ru": "🎯 Попадание в {target}! Он теряет {ap} ОД, у него осталось {left} ОД.",
                      "en": "🎯 Hit on {target}! They lose {ap} AP and have {left} AP left."},
    "snow.miss_self": {"ru": "💨 Мимо: {target} увернулся (шанс был {chance}%).",
                       "en": "💨 Missed: {target} dodged (chance was {chance}%)."},
    "snow.level_up": {"ru": "🏅 Новый уровень «Снежков»: {name}!", "en": "🏅 New Snowball rank: {name}!"},
    "profile.gender_btn": {"ru": "⚧ Пол: {value}", "en": "⚧ Gender: {value}"},
    "profile.buff_on": {"ru": "✈️ Активный пилот: −1 ОД на активности до 10:00 МСК",
                        "en": "✈️ Active pilot: −1 AP on activities until 10:00 MSK"},
    "profile.buff_off": {"ru": "✈️ Активный пилот: сдай отчёты на {n} очков за сутки — баф получишь на следующие сутки",
                         "en": "✈️ Active pilot: file reports for {n} points in a day — the buff comes the next day"},
    "profile.buff_next": {"ru": "✈️ Активный пилот: условие выполнено — завтра с 10:00 получишь −1 ОД",
                          "en": "✈️ Active pilot: condition met — you get −1 AP from 10:00 tomorrow"},
    "profile.gender_none": {"ru": "не указан", "en": "not set"},
    "profile.gender_m": {"ru": "👨 Мужской", "en": "👨 Male"},
    "profile.gender_f": {"ru": "👩 Женский", "en": "👩 Female"},
    "profile.gender_ask": {"ru": "Укажи пол. От него зависят окончания в оповещениях о тебе.",
                           "en": "Choose your gender. It sets word endings in notifications about you."},
    "profile.gender_saved": {"ru": "✅ Пол сохранён.", "en": "✅ Gender saved."},
    "profile.awards": {"ru": "🎖️ Награды", "en": "🎖️ Awards"},
    "profile.reputation": {"ru": "🤝 Репутация", "en": "🤝 Reputation"},
    "rep.title": {"ru": "🤝 РЕПУТАЦИЯ", "en": "🤝 REPUTATION"},
    "rep.faction.artel": {"ru": "Артель", "en": "Artel"},
    "rep.faction.knights": {"ru": "Рыцари Покрова", "en": "Knights of the Cover"},
    "rep.level.hostile": {"ru": "Подозрительность", "en": "Suspicion"},
    "rep.level.neutral": {"ru": "Нейтральный", "en": "Neutral"},
    "rep.level.friendly": {"ru": "Дружелюбие", "en": "Friendly"},
    "rep.level.comrade": {"ru": "Товарищество", "en": "Comradeship"},
    "rep.level.exalted": {"ru": "Превознесение", "en": "Exaltation"},
    "rep.level.hatred": {"ru": "Ненависть", "en": "Hatred"},
    "rep.level.enmity": {"ru": "Вражда", "en": "Enmity"},
    "rep.level.distrust": {"ru": "Недоверие", "en": "Distrust"},
    "rep.level.friendship": {"ru": "Дружба", "en": "Friendship"},
    "rep.level.worship": {"ru": "Поклонение", "en": "Worship"},
    "rep.next": {"ru": "До «{level}»: ещё {need} очк.", "en": "To “{level}”: {need} more points"},
    "rep.max": {"ru": "Высший уровень достигнут.", "en": "Highest level reached."},
    "rep.gain": {"ru": "🤝 Репутация артели: +{gain} → «{level}»", "en": "🤝 Artel reputation: +{gain} → “{level}”"},
    "rep.gain_capped": {"ru": "🤝 Репутация артели: «{level}». За распил очки уже не начисляются.",
                        "en": "🤝 Artel reputation: “{level}”. Log cutting no longer adds points."},
    "profile.achievements": {"ru": "🏅 Достижения", "en": "🏅 Achievements"},
    "profile.recipes": {"ru": "📜 Выученные рецепты", "en": "📜 Learned recipes"},
    "profile.pilot_card": {"ru": "Карточка пилота", "en": "Pilot card"},
    # выученные рецепты (профиль)
    "recipes.title": {"ru": "📜 ВЫУЧЕННЫЕ РЕЦЕПТЫ ({n}):", "en": "📜 LEARNED RECIPES ({n}):"},
    "recipes.empty": {"ru": "Пока ни один рецепт не выучен.",
                      "en": "No recipes learned yet."},
    "recipes.group_kitchen": {"ru": "🍳 Кухня", "en": "🍳 Kitchen"},
    "recipes.group_workbench": {"ru": "🔨 Верстак", "en": "🔨 Workbench"},
    "recipes.group_other": {"ru": "📦 Прочее", "en": "📦 Other"},
    "recipes.card_ingredients": {"ru": "Ингредиенты:", "en": "Ingredients:"},
    "recipes.card_no_ingredients": {"ru": "Ингредиентов нет.", "en": "No ingredients."},
    "recipes.card_meta": {"ru": "ОД: {ap} · время: ~{time} сек · {station}, ур. {level}",
                          "en": "AP: {ap} · time: ~{time} s · {station}, lvl {level}"},
    "recipes.card_station_kitchen": {"ru": "кухня", "en": "kitchen"},
    "recipes.card_station_workbench": {"ru": "верстак", "en": "workbench"},
    "recipes.card_station_other": {"ru": "прочее", "en": "other"},
    "recipes.back": {"ru": "🔙 К рецептам", "en": "🔙 Back to recipes"},
    "recipes.list_level": {"ru": "ур. {lvl}", "en": "lvl {lvl}"},
    "profile.back": {"ru": "🏠 В профиль", "en": "🏠 Back to profile"},
    "recipes.not_found": {"ru": "❌ Рецепт не найден.", "en": "❌ Recipe not found."},
    # редкость предметов
    "rarity.1": {"ru": "Обычный", "en": "Common"},
    "rarity.2": {"ru": "Качественный", "en": "Quality"},
    "rarity.3": {"ru": "Редкий", "en": "Rare"},
    "rarity.4": {"ru": "Шедевр", "en": "Masterpiece"},
    "rarity.5": {"ru": "Легендарный", "en": "Legendary"},
    # подтверждение продажи редких предметов
    "sell.rare_ask": {
        "ru": ("⚠️ «{name}» — редкость: {rarity}.\n"
               "Продать {qty} шт.? Такой предмет потом не вернуть."),
        "en": ("⚠️ «{name}» — rarity: {rarity}.\n"
               "Sell {qty} pcs.? You won't get such an item back."),
    },
    "sell.rare_final": {"ru": "✅ Да, точно продать", "en": "✅ Yes, sell for sure"},
    "sell.cancel": {"ru": "↩️ Нет, отмена", "en": "↩️ No, cancel"},
    # банк
    "bank.my_balance": {"ru": "Мой баланс", "en": "My balance"},
    "bank.transfer_btn": {"ru": "Перевести", "en": "Transfer"},
    "bank.to_treasury": {"ru": "🏛️ В казну", "en": "🏛️ To treasury"},
    "bank.history_btn": {"ru": "История транзакций", "en": "Transaction history"},
    "bank.fines_btn": {"ru": "⚖️ Штрафы", "en": "⚖️ Fines"},
    "blacklist.menu_btn": {"ru": "🚫 Чёрный список", "en": "🚫 Blacklist"},
    "blacklist.title": {"ru": "🚫 Чёрный список: сообщения от этих пилотов не доходят до тебя (деньги и предметы приходят как обычно). Нажми на пилота, чтобы убрать его из списка.",
                        "en": "🚫 Blacklist: messages attached from these pilots won't reach you (money and items still arrive). Tap a pilot to remove them."},
    "blacklist.empty": {"ru": "🚫 Чёрный список пуст.", "en": "🚫 Your blacklist is empty."},
    "blacklist.add_btn": {"ru": "➕ Добавить пилота", "en": "➕ Add pilot"},
    "blacklist.ask_username": {"ru": "Введи username пилота (без @), которого добавить в чёрный список:",
                               "en": "Enter the pilot's username (without @) to add to your blacklist:"},
    "blacklist.not_found": {"ru": "❌ Пилот не найден. Попробуй ещё раз:", "en": "❌ Pilot not found. Try again:"},
    "blacklist.added": {"ru": "✅ Пилот добавлен в чёрный список. Его сообщения к переводам и передачам больше не доходят.",
                        "en": "✅ Pilot added to your blacklist. Their attached messages will no longer reach you."},
    "blacklist.already": {"ru": "ℹ️ Этот пилот уже в чёрном списке.", "en": "ℹ️ This pilot is already on your blacklist."},
    "blacklist.self": {"ru": "❌ Нельзя занести в чёрный список себя.", "en": "❌ You can't blacklist yourself."},
    "blacklist.exempt": {"ru": "❌ Этого пилота нельзя занести в чёрный список (служебная роль: супер-админ, представитель, МВД или командующий).",
                         "en": "❌ This pilot can't be blacklisted (service role: super admin, representative, MVD or commander)."},
    "blacklist.removed": {"ru": "✅ Пилот убран из чёрного списка.", "en": "✅ Pilot removed from your blacklist."},
    "blacklist.muted_notice": {"ru": "Сообщение не доставлено: получатель ограничил сообщения от тебя.",
                               "en": "Message not delivered: the recipient has blocked messages from you."},
    "bank.back": {"ru": "🔙 В банк", "en": "🔙 Back to bank"},
    "bank.back_to_city": {"ru": "🔙 В город", "en": "🔙 Back to city"},
    "bank.no_txns": {"ru": "Пока нет транзакций.", "en": "No transactions yet."},
    "bank.history_title": {"ru": "📜 История транзакций (стр. {page}):\n\n",
                           "en": "📜 Transaction history (p. {page}):\n\n"},
    "bank.newer": {"ru": "⬅️ Новее", "en": "⬅️ Newer"},
    "bank.older": {"ru": "Старее ▶️", "en": "Older ▶️"},
    "fines.title": {"ru": "⚖️ Твои штрафы", "en": "⚖️ Your fines"},
    "fines.none": {"ru": "✅ Неоплаченных штрафов нет.", "en": "✅ You have no unpaid fines."},
    "fines.line": {"ru": "#{id} · осталось {left} НМ из {total} НМ\nПричина: {reason}",
                   "en": "#{id} · {left} NM left of {total} NM\nReason: {reason}"},
    "fines.btn_pay_all": {"ru": "💰 Оплатить всё ({left} НМ)", "en": "💰 Pay all ({left} NM)"},
    "fines.btn_pay_part": {"ru": "✏️ Оплатить часть", "en": "✏️ Pay part"},
    "fines.ask_amount": {"ru": "Сколько НМ внести по штрафу #{id}? Введи целое число:",
                         "en": "How many NM to pay toward fine #{id}? Enter a whole number:"},
    "fines.paid_full": {"ru": "✅ Штраф #{id} оплачен полностью: {taken} НМ.",
                        "en": "✅ Fine #{id} paid in full: {taken} NM."},
    "fines.paid_part": {"ru": "✅ По штрафу #{id} внесено {taken} НМ.",
                        "en": "✅ {taken} NM paid toward fine #{id}."},
    "fines.not_found": {"ru": "❌ Штраф не найден или уже закрыт.",
                        "en": "❌ Fine not found or already closed."},
    "fines.nothing": {"ru": "❌ Нечего списывать.", "en": "❌ Nothing to pay."},
    "fines.no_money": {"ru": "❌ Недостаточно НМ на счёте для этой суммы.",
                       "en": "❌ Not enough NM in your account for this amount."},
    "fines.bad_amount": {"ru": "❌ Введи целое число больше нуля:",
                         "en": "❌ Enter a whole number greater than zero:"},
    # админ: штрафы (только супер-админ)
    "admin.fines_btn": {"ru": "⚖️ Штрафы", "en": "⚖️ Fines"},
    "admin.fines_menu": {"ru": "⚖️ Штрафы пилотов. Выбери действие:",
                         "en": "⚖️ Pilot fines. Choose an action:"},
    "admin.fine_new": {"ru": "➕ Наложить штраф", "en": "➕ Issue fine"},
    "admin.fine_list": {"ru": "📋 Активные штрафы", "en": "📋 Active fines"},
    "admin.fine_cancel_btn": {"ru": "🗑 Отменить #{id}", "en": "🗑 Cancel #{id}"},
    "admin.fine_pick_user": {"ru": "Выбери пилота из списка или введи ID:",
                             "en": "Pick a pilot from the list or enter their ID:"},
    "admin.fine_ask_user": {"ru": "Укажи ID пилота (число):", "en": "Enter the pilot's ID (number):"},
    "admin.fine_ask_amount": {"ru": "Сумма штрафа в НМ (целое число больше нуля):",
                              "en": "Fine amount in NM (whole number greater than zero):"},
    "admin.fine_ask_reason": {"ru": "Причина штрафа (текст, будет показан пилоту):",
                              "en": "Fine reason (text, shown to the pilot):"},
    "admin.fine_bad_number": {"ru": "❌ Нужно целое число больше нуля. Попробуй ещё раз:",
                              "en": "❌ A whole number greater than zero is required. Try again:"},
    "admin.fine_no_user": {"ru": "❌ Пилот с таким ID не найден. Укажи другой ID:",
                           "en": "❌ No pilot with that ID. Enter another ID:"},
    "admin.fine_issued": {"ru": "✅ Штраф #{id} наложен на {name}: {amount} НМ.\nПричина: {reason}",
                          "en": "✅ Fine #{id} issued to {name}: {amount} NM.\nReason: {reason}"},
    "admin.fine_cancel_done": {"ru": "✅ Штраф #{id} отменён.", "en": "✅ Fine #{id} cancelled."},
    "admin.fine_none": {"ru": "Активных штрафов нет.", "en": "There are no active fines."},
    "admin.fine_not_super": {"ru": "⛔ Штрафы накладывает только супер-админ.",
                             "en": "⛔ Only the super admin can issue fines."},
    "fine.issued": {"ru": "⚖️ Тебе наложен штраф: {amount} НМ.\nПричина: {reason}\n"
                         "Каждые игровые сутки будет списываться 10% суммы, пока штраф не закрыт. "
                         "Оплатить можно в банке, раздел «Штрафы».",
                    "en": "⚖️ A fine of {amount} NM was issued to you.\nReason: {reason}\n"
                          "10% of the amount will be taken each game day until it is paid. "
                          "You can pay it at the bank, section «Fines»."},
    "fine.cancelled": {"ru": "✅ Штраф #{id} отменён администратором.",
                       "en": "✅ Fine #{id} was cancelled by an administrator."},
    # штрафы
    "fine.blocked": {
        "ru": ("⚖️ У тебя есть неоплаченный штраф: покупки, переводы и передача предметов "
               "недоступны, пока он не закрыт. Оплатить можно в банке, раздел «Штрафы»."),
        "en": ("⚖️ You have an unpaid fine: purchases, transfers and item handovers are "
               "unavailable until it is paid. Pay it at the bank, section «Fines»."),
    },
    "fine.charged": {
        "ru": ("⚖️ По штрафу списано {taken} НМ (10% суммы).\nОсталось: {left} НМ.\n"
               "Причина: {reason}\nОплатить можно в банке, раздел «Штрафы»."),
        "en": ("⚖️ {taken} NM was taken for your fine (10% of the amount).\nLeft: {left} NM.\n"
               "Reason: {reason}\nYou can pay it at the bank, section «Fines»."),
    },
    "fine.closed": {
        "ru": "⚖️ Штраф закрыт.\nСписано за сутки: {taken} НМ.\nПричина: {reason}",
        "en": "⚖️ Fine closed.\nTaken today: {taken} NM.\nReason: {reason}",
    },
    # отчёт
    "report.start": {"ru": "📝 Сдать отчёт", "en": "📝 Submit report"},
    "report.menu_header": {"ru": "📋 Меню отчётов", "en": "📋 Report menu"},
    "report.remaining": {"ru": "Осталось отчётов сегодня: {n}", "en": "Reports left today: {n}"},
    "report.limit": {"ru": "⚠️ Лимит отчётов на сегодня исчерпан (3 из 3).",
                     "en": "⚠️ Daily report limit reached (3 of 3)."},
    "report.btn_submit": {"ru": "Сдать отчёт", "en": "Submit report"},
    "report.btn_my": {"ru": "Мои отчёты", "en": "My reports"},
    "common.back": {"ru": "Назад", "en": "Back"},
    "report.photo_prompt": {
        "ru": ("📸 Прикрепи скриншот карты братства, где видно твой текущий регион "
               "с твоим общим кол-вом войск, твой ник и суточное накопление войск.\n"
               "Отправь фото одним сообщением.\n\nОсталось отчётов на сегодня: {remaining}"),
        "en": ("📸 Attach a screenshot of the brotherhood map showing your current region, "
               "your total troops, your nickname and your daily troop gain.\n"
               "Send the photo as one message.\n\nReports left today: {remaining}"),
    },
    "report.daily_prompt": {
        "ru": ("✍️ Сколько войск ты заработал за СЕГОДНЯШНИЕ сутки?\n"
               "Только то, что набежало сегодня — НЕ всё накопленное за все дни.\n"
               "(цифрами, до {max})\n\nℹ️ За сутки считается накопленное с 10:00 до 10:00. "
               "Если сдашь несколько отчётов, платят по ПОСЛЕДНЕМУ — отчёты не складываются. "
               "Поэтому сдавай отчёт по мере накопления, а не один раз в конце."),
        "en": ("✍️ How many troops did you gain TODAY?\n"
               "Only what accumulated today — NOT everything from all days.\n"
               "(in digits, up to {max})\n\nℹ️ A game day counts troops from 10:00 to 10:00. "
               "If you submit several reports, only the LAST one is paid — reports don't add up. "
               "So submit as you accumulate, not once at the end."),
    },
    "report.total_prompt": {
        "ru": ("🗺 Сколько у тебя сейчас войск на карте в регионе? (цифрами, до {max})"),
        "en": ("🗺 How many troops do you have on the map in your region now? (in digits, up to {max})"),
    },
    "report.total_note": {
        "ru": ("\n\nЭто число нужно для статистики сил по регионам — на оплату оно не влияет."),
        "en": ("\n\nThis number is for regional troop statistics — it does not affect payment."),
    },
    "report.prev_day": {"ru": "🗓 За прошлые сутки ты сдал: {n}.", "en": "🗓 Last game day you submitted: {n}."},
    # Проверка отчётов МВД: причина отклонения обязательна, в карточке — имя
    # проверяющего в боте (позывной/@username), а не Telegram ID.
    "report.reject_ask": {
        "ru": ("❌ ОТКЛОНЕНИЕ ОТЧЁТА #{id}\n\n"
               "Напиши причину отклонения: её увидит пилот в карточке отчёта и в "
               "личном сообщении. Причина обязательна.\n"
               "Отмена — вернуться к очереди."),
        "en": ("❌ REJECTING REPORT #{id}\n\n"
               "Write the reason for rejection: the pilot will see it in the report "
               "card and in a private message. The reason is required.\n"
               "Cancel to go back to the queue."),
    },
    "report.reject_reason_short": {
        "ru": "❌ Слишком коротко. Опиши причину хотя бы в {min} символов:",
        "en": "❌ Too short. Describe the reason in at least {min} characters:",
    },
    "report.reject_done": {
        "ru": "❌ Отчёт #{id} отклонён.\n📝 Причина: {reason}\n👮 Проверил: {name}",
        "en": "❌ Report #{id} rejected.\n📝 Reason: {reason}\n👮 Reviewed by: {name}",
    },
    "report.reject_dm": {
        "ru": ("❌ ТВОЙ ОТЧЁТ ОТКЛОНЁН\n\n"
               "Отчёт #{id} отклонён при проверке.\n"
               "📝 Причина: {reason}\n"
               "👮 Проверил: {name}\n\n"
               "Если считаешь отклонение ошибкой — напиши в МВД."),
        "en": ("❌ YOUR REPORT WAS REJECTED\n\n"
               "Report #{id} was rejected during review.\n"
               "📝 Reason: {reason}\n"
               "👮 Reviewed by: {name}\n\n"
               "If you think this was a mistake, contact the Interior Ministry."),
    },
    "report.card_reviewed_by": {"ru": "👮 Проверил: {name}", "en": "👮 Reviewed by: {name}"},
    "report.card_reject_reason": {"ru": "📝 Причина отклонения: {reason}",
                                  "en": "📝 Rejection reason: {reason}"},
    "report.reviewer_system": {"ru": "автоматически (система)", "en": "automatically (system)"},
    "report.reviewer_unknown": {"ru": "—", "en": "—"},
    "report.reject_reason_required": {
        "ru": "❌ Причину отклонения нельзя оставить пустой. Напиши её текстом:",
        "en": "❌ The rejection reason cannot be empty. Write it as text:",
    },
    # Вкладка админки «Отклонённые отчёты»: только свежие (неделя), с именем
    # проверяющего и причиной; супер-админ может убрать запись из списка.
    "report.rejected_menu_line": {
        "ru": "• ❌ Отклонённые ({days} дн.): {n}",
        "en": "• ❌ Rejected (last {days} days): {n}",
    },
    "report.rejected_menu_btn": {
        "ru": "❌ Отклонённые отчёты · {n}",
        "en": "❌ Rejected reports · {n}",
    },
    "report.rejected_title": {
        "ru": "❌ ОТКЛОНЁННЫЕ ОТЧЁТЫ\n\nПоказаны только отчёты, отклонённые за последние "
              "{days} дней. Старые записи из списка уходят сами.\n",
        "en": "❌ REJECTED REPORTS\n\nOnly reports rejected within the last {days} days "
              "are shown. Older entries leave the list automatically.\n",
    },
    "report.rejected_none": {
        "ru": "\nЗа последние {days} дней отклонённых отчётов нет.",
        "en": "\nNo rejected reports in the last {days} days.",
    },
    "report.rejected_line": {
        "ru": "#{id} · {author} · {troops} ⚔️ · регион {region} · {when}\n"
              "   👮 {reviewer} · 📝 {reason}",
        "en": "#{id} · {author} · {troops} ⚔️ · region {region} · {when}\n"
              "   👮 {reviewer} · 📝 {reason}",
    },
    "report.rejected_page": {"ru": "Страница {page} из {total}", "en": "Page {page} of {total}"},
    "report.rejected_view_btn": {"ru": "🔍 Отчёт #{id}", "en": "🔍 Report #{id}"},
    "report.rejected_back_btn": {"ru": "🔙 К отклонённым", "en": "🔙 Back to rejected"},
    "report.rejected_back_reports": {"ru": "🔙 К отчётам", "en": "🔙 Back to reports"},
    # Авто-выкладка товара «как госпоставка» (карточка в Хранилище, раз в неделю).
    # Боевые фразы эффектов оружия и статусов врага (подземелье). Правятся в TEXTS_EDIT.md.
    "battle.weapon.label.poison": {"ru": "отравление", "en": "poison"},
    "battle.weapon.label.bleed": {"ru": "кровотечение", "en": "bleeding"},
    "battle.weapon.label.frostbite": {"ru": "обморожение", "en": "frostbite"},
    "battle.weapon.label.stun": {"ru": "оглушение", "en": "stun"},
    "battle.weapon.label.electric": {"ru": "электричество", "en": "electricity"},
    "battle.weapon.attack.electric": {"ru": "Разряд пробил врага", "en": "A jolt of lightning hits the enemy"},
    "battle.weapon.electric_bonus": {"ru": ", +{bonus} урона", "en": ", +{bonus} damage"},
    "battle.weapon.electric_applied": {
        "ru": "\n{emoji} {attack}: {enemy} оглушён на {ticks} хода (точность −{dmg}%), уворот −{dodge}%{bonus_txt}.",
        "en": "\n{emoji} {attack}: {enemy} is stunned for {ticks} turns (accuracy −{dmg}%), dodge −{dodge}%{bonus_txt}.",
    },
    "dungeon.btn.firework": {"ru": "🎆 {name} ({qty})", "en": "🎆 {name} ({qty})"},
    "boss.phase2.line": {"ru": "⚠️ {name} на последнем издыхании и звереет — вторая фаза!",
                         "en": "⚠️ {name} is at its last breath and enrages — second phase!"},
    "dungeon.fight.firework": {"ru": "🎆 {name}: дополнительный удар, −{dmg} HP врагу.",
                               "en": "🎆 {name}: an extra strike, −{dmg} HP to the enemy."},
    "dungeon.alert.no_firework": {"ru": "Фейерверка в слоте нет.", "en": "No firework in the slot."},
    "battle.weapon.label.burn": {"ru": "поджиг", "en": "burning"},
    "battle.weapon.attack.poison": {"ru": "Ты отравил врага — яд въедается в рану",
                                    "en": "You poisoned the enemy — the venom seeps into the wound"},
    "battle.weapon.attack.bleed": {"ru": "Ты глубоко ранил врага — он истекает кровью",
                                   "en": "You cut the enemy deep — it bleeds"},
    "battle.weapon.attack.frostbite": {"ru": "Ты оковал врага холодом — мороз сковывает его тело",
                                       "en": "You chilled the enemy — frost locks its body"},
    "battle.weapon.attack.stun": {"ru": "Ты оглушил врага — его следующие удары неточны",
                                  "en": "You stunned the enemy — its next blows go astray"},
    "battle.weapon.attack.burn": {"ru": "Ты поджёг врага — пламя лижет его броню",
                                  "en": "You set the enemy alight — flames lick its armor"},
    "battle.weapon.dot_applied": {
        "ru": "\n{emoji} {attack}! {label}: −{dmg} HP врагу каждый ход ({ticks} хода).",
        "en": "\n{emoji} {attack}! {label}: −{dmg} HP to the enemy each turn ({ticks} turns).",
    },
    "battle.weapon.dot_cancelled": {
        "ru": "\n{emoji} {attack}! Но {label} врага уже гасит этот эффект — оба снимаются.",
        "en": "\n{emoji} {attack}! But the enemy already has {label} — both cancel out.",
    },
    "battle.weapon.immune": {
        "ru": "\n🛡 {enemy} невосприимчив к «{label}» — эффект не сработал.",
        "en": "\n🛡 {enemy} is immune to «{label}» — the effect did nothing.",
    },
    "battle.enemy.stunned_miss": {
        "ru": "💫 {enemy} оглушён и промахивается! (−0 HP)",
        "en": "💫 {enemy} is stunned and misses! (−0 HP)",
    },
    "battle.player.dodged": {
        "ru": "💨 Ты уклонился от атаки {enemy}! (−0 HP)",
        "en": "💨 You dodged the attack of {enemy}! (−0 HP)",
    },
    "battle.armor_blocked": {
        "ru": "🛡️ Броня поглотила {amount} урона!",
        "en": "🛡️ Armor absorbed {amount} damage!",
    },
    "battle.crit": {"ru": "💥 crit!", "en": "💥 crit!"},
    "battle.crit_mark": {"ru": " 💥 crit!", "en": " 💥 crit!"},
    "battle.crit_short": {"ru": "💥 crit! ", "en": "💥 crit! "},
    # Лесозаготовка: вход и запреты (bot/handlers/logging_site.py).
    "logging.no_axe": {
        "ru": "❌ У тебя нет топора. Купи «Топор» в магазине (категория «Добыча ресурсов»).",
        "en": "❌ You have no axe. Buy one in the shop (Resource Mining category).",
    },
    "logging.no_ap": {
        "ru": "❌ Не хватает ОД: нужно {cost}, доступно меньше. Восстановление — в новые сутки.",
        "en": "❌ Not enough AP: you need {cost}. AP comes back with the new day.",
    },
    "logging.swing": {
        "ru": "🪓 Ты размахиваешься топором и рубишь дерево...\nРезультат через {delay} секунд. Не поранься — и не дремли: в подлеске что-то шевелится!",
        "en": "🪓 You swing the axe at the tree...\nResult in {delay} seconds. Don't cut yourself — and don't doze: something moves in the undergrowth!",
    },
    "logging.alert.busy": {
        "ru": "Ты уже замахнулся топором — дождись результата!",
        "en": "You're already swinging — wait for the result!",
    },
    "logging.res.slip": {
        "ru": "{head}\n\nТопор от усталости неудачно отскакивает от мощного ствола и отлетает пилоту в плечо.\n\nРесурса не получено, попытка потрачена.",
        "en": "{head}\n\nThe axe glances off the thick trunk out of fatigue and bounces back at your shoulder.\n\nNo resource gained, the attempt is spent.",
    },
    "logging.arm_hurt_line": {
        "ru": "🩹 Рука ушиблена: ещё {attempts} рубки или руды стоят на {ap} ОД дороже.",
        "en": "🩹 Arm bruised: the next {n} tree-chopping or ore-mining attempts cost {ap} AP more.",
    },
    "logging.res.wood_sell": {
        "ru": "\nКазна выкупает бревна по {price} {money} за штуку.",
        "en": "\nThe treasury buys logs at {price} {money} each.",
    },
    "logging.res.wood": {
        "ru": "{head}\n\nТопор звонко вгрызается в древесину — с ровным треском падает свежесрубленное бревно!\n\n🎒 Добыча: «{name}» — в инвентарь.{sell_line}",
        "en": "{head}\n\nThe axe bites into the wood with a clean crack — a freshly felled log drops!\n\n🎒 Loot: «{name}» — added to your inventory.{sell_line}",
    },
    "logging.res.lost": {
        "ru": "{head}\n\n🌲 Срубил что-то, но предмет потерялся. Сообщи хранителю.",
        "en": "{head}\n\n🌲 You felled something, but the item got lost. Tell the keeper.",
    },
    "logging.res.firewood_loot": {
        "ru": "\n\n🎒 Добыча: «{name}» — в инвентарь.",
        "en": "\n\n🎒 Loot: «{name}» — added to your inventory.",
    },
    "logging.res.firewood": {
        "ru": "{head}\n\nУдар за ударом — стружка летит, но сук топор не берёт: сучковатое дерево уходит на дрова.\nПробуй ещё!",
        "en": "{head}\n\nStrike after strike — chips fly, but the knot won't give to the axe: the knotty tree goes to firewood.\nKeep trying!",
    },
    "logging.bat.owl_lost": {
        "ru": "Когти впиваются в плечо, крыло обрушивает темноту — сознание гаснет...\n\nОчнулся ты у сторожки, весь в ссадинах. Неясыть ушла в чащу (−{removed} ОД).",
        "en": "Claws dig into your shoulder, a wing drowns you in darkness — you black out...\n\nYou come to by the lodge, bruised all over. The owl flew off into the thicket (−{removed} AP).",
    },
    "logging.bat.snake_lost": {
        "ru": "Мир плывёт, зубы холодят кровь — сознание гаснет...\n\nОчнулся ты у сторожки, тяжело дыша. Змея уползла в подлесок (−{removed} ОД).",
        "en": "The world swims, fangs chill your blood — you black out...\n\nYou come to by the lodge, gasping. The snake slid off into the undergrowth (−{removed} AP).",
    },
    "logging.bat.flee.snake": {
        "ru": "🏃 Ты отступаешь к сторожке, отмахиваясь от врага.\n\nБой окончен — но рубка-то не закончена! Попробуй ещё раз!",
        "en": "🏃 You back off toward the lodge, swatting at the enemy.\n\nThe fight is over — but the chopping isn't! Try again!",
    },
    "logging.bat.flee.owl": {
        "ru": "🏃 Ты отступаешь к сторожке, не сводя глаз с тяжёлого силуэта над кронами.\n\nСова ушла — и хорошо. Рубка-то не закончена! Попробуй ещё раз!",
        "en": "🏃 You back off toward the lodge, eyes on the heavy shape above the treetops.\n\nThe owl is gone — good. The chopping isn't finished! Try again!",
    },
    "logging.alert.tourist": {"ru": "⛔ На лесозаготовку туристов не пускают.", "en": "⛔ Tourists aren't allowed at the logging camp."},
    "logging.alert.in_dungeon": {"ru": "⛔ Ты в подземелье — рубить деревья нельзя!", "en": "⛔ You're in a dungeon — no chopping!"},
    "logging.alert.no_start": {"ru": "Сначала нажми /start", "en": "Press /start first"},
    "logging.mill.empty": {
        "ru": "🪚 Переработка\n\nУ тебя нет брёвен — сначала наруби деревьев.",
        "en": "🪚 Log processing\n\nYou have no logs — chop some trees first.",
    },
    "logging.alert.plank_dungeon": {"ru": "⛔ Ты в подземелье — тут не до распила.", "en": "⛔ You're in a dungeon — no time for sawing."},
    "logging.alert.no_logs": {"ru": "❌ Нет брёвен для распила.", "en": "❌ No logs to saw."},
    "logging.alert.plank_money": {
        "ru": "❌ Не хватает денег: распил одного бревна стоит {fee} НМ, а у тебя {nm}.",
        "en": "❌ Not enough money: sawing one log costs {fee} NM, you have {nm}.",
    },
    "logging.alert.wood_short": {"ru": "❌ Брёвен уже не хватает.", "en": "❌ Not enough logs anymore."},
    "logging.alert.fire_dungeon": {"ru": "⛔ Ты в подземелье — тут не до дров.", "en": "⛔ You're in a dungeon — no time for firewood."},
    "logging.fire.no_axe": {
        "ru": "❌ Чтобы наколоть дров, нужен топор. Купи «Топор» в магазине (категория «Добыча ресурсов»).",
        "en": "❌ You need an axe to split firewood. Buy one in the shop (Resource Mining).",
    },
    "logging.alert.fire_no_logs": {"ru": "❌ Нет брёвен для рубки на дрова.", "en": "❌ No logs for firewood."},
    "logging.alert.fire_ap": {
        "ru": "❌ Не хватает ОД: на одно бревно нужно {cost} ОД, а у тебя {ap}.",
        "en": "❌ Not enough AP: one log needs {cost} AP, you have {ap}.",
    },
    "logging.alert.no_ap": {"ru": "❌ Не хватает ОД.", "en": "❌ Not enough AP."},
    "logging.btn.chop": {"ru": "🪓 Рубить дерево", "en": "🪓 Chop a tree"},
    "logging.btn.chop_again": {"ru": "🪓 Рубить ещё", "en": "🪓 Chop again"},
    "logging.btn.mill": {"ru": "🪚 Переработка брёвен", "en": "🪚 Log processing"},
    "logging.btn.back": {"ru": "🔙 На прогалину", "en": "🔙 Back to the clearing"},
    "logging.btn.back_plain": {"ru": "🔙 Назад", "en": "🔙 Back"},
    "artel.master.name": {"ru": "Рудольф Нордли", "en": "Rudolf Nordli"},
    "logging.artel.button": {"ru": "🗣 Поговорить с Рудольфом Нордли", "en": "🗣 Talk to Rudolf Nordli"},
    "logging.artel.btn_turn": {"ru": "✅ Сдать ингредиенты", "en": "✅ Hand in the ingredients"},
    "logging.artel.btn_back": {"ru": "⬅️ К распилу", "en": "⬅️ Back to the sawmill"},
    "logging.artel.btn_accept": {"ru": "✅ Согласен", "en": "✅ Agree"},
    "logging.artel.btn_decline": {"ru": "❌ Нет", "en": "❌ No"},
    "logging.artel.intro": {
        "ru": "{master}: Приветствуем! Мы уважаем личный труд и взаимопомощь, в лесу без этого тяжело. "
              "Ты заслужил наше доверие своей настойчивостью и подходом к работе.\n\n"
              "Есть одна небольшая просьба, и Артели поможешь и мы тебя отблагодарим. Возьмёшься?",
        "en": "{master}: Greetings! We respect honest work and mutual help: in the forest, you can't manage without them. "
              "You have earned our trust with your persistence and your attitude to the work.\n\n"
              "We have one small request: help the Artel, and we will reward you. Will you take it?",
    },
    "logging.artel.screen": {
        "ru": "🗣 {master}, мастер артели у распила: на всю артель нужна похлёбка.\n\n{lines}\n\n"
              "Взамен — рецепт «{name}»: съеденная, она даёт −{ap} ОД на рубку деревьев "
              "на {n} попыток.",
        "en": "🗣 {master}, the artel master at the sawmill: the whole crew needs soup.\n\n{lines}\n\n"
              "In return: the recipe “{name}”. Eaten, it gives −{ap} AP per tree-felling for {n} attempts.",
    },
    "logging.artel.line": {"ru": "• {name}: {have}/{need}", "en": "• {name}: {have}/{need}"},
    "logging.artel.locked": {
        "ru": "{master} пока не говорит с тобой. Нужна репутация артели «Дружелюбие» (от 50 очков).",
        "en": "{master} won't talk to you yet. You need “Friendly” artel reputation (50+ points).",
    },
    "logging.artel.already": {"ru": "Задание артели уже выполнено.", "en": "The artel task is already done."},
    "logging.artel.short": {"ru": "Не хватает ингредиентов для похлёбки.", "en": "Not enough ingredients for the soup."},
    "logging.artel.done": {
        "ru": "{master}: Вот уж удружил! Знали что можем на тебя положиться, всю Артель порадуем свежей похлёбкой "
              "и тебя научим как такую готовить, она и сил даёт и согревает!\n\n"
              "Свиток «{name}» в инвентаре: используй его, чтобы выучить рецепт.",
        "en": "{master}: Well, you did us a favor! We knew we could count on you: the whole Artel will enjoy fresh soup, "
              "and we'll teach you how to make it. It gives strength and warms you up!\n\n"
              "The scroll “{name}” is in your inventory: use it to learn the recipe.",
    },
    "logging.artel.buff_line": {
        "ru": "🍲 Баф похлёбки: −{ap} ОД на рубку деревьев, осталось {attempts}.",
        "en": "🍲 Soup buff: −{ap} AP per tree-felling, {attempts} left.",
    },
    "logging.axe.button": {"ru": "🔨 Заказ у Рудольфа Нордли на руду", "en": "🔨 Ore order from Rudolf Nordli"},
    "logging.axe.intro": {
        "ru": "{master}: Наблюдали за твоими мучениями.. человек ты упертый, но вот инструмент у тебя мягко говоря не ахти...\n\n"
              "Знаешь что? давай ка ты нам кое что принесешь а мы тебе в знак нашей дружбы изготовим орудие покачественней?",
        "en": "{master}: We've watched you struggle.. you're a stubborn one, but your tool is, frankly, not great...\n\n"
              "Know what? Bring us a few things, and as a sign of our friendship we'll forge you a better tool?",
    },
    "logging.axe.screen": {
        "ru": "🔨 {master}: орудие выкуем, но нужны материалы.\n\n{lines}\n\n"
              "Взамен — «{name}»: −{ap} ОД на рубку деревьев.",
        "en": "🔨 {master}: the tool can be forged, but materials are needed.\n\n{lines}\n\n"
              "In return: “{name}”: −{ap} AP per tree-felling.",
    },
    "logging.axe.locked": {
        "ru": "{master} пока не возьмётся за орудие. Нужна репутация артели «Товарищество» (от 300 очков).",
        "en": "{master} won't forge a tool for you yet. You need “Comrade” artel reputation (300+ points).",
    },
    "logging.axe.already": {"ru": "Топор Мастера Лесоруба уже выкован.",
                            "en": "The Master Woodcutter's axe is already forged."},
    "logging.axe.short": {"ru": "Не хватает материалов для топора.", "en": "Not enough materials for the axe."},
    "logging.axe.no_item": {"ru": "{master} не может выковать топор прямо сейчас.",
                            "en": "{master} can't forge the axe right now."},
    "logging.axe.done": {
        "ru": "{master}: Шикарное дело! Мы в тебя верили вот и ты в себе не сомневайся! Вот держи обновку, владей с честью!\n\n"
              "В инвентаре «{name}»: рубка деревьев −1 ОД.",
        "en": "{master}: Splendid! We believed in you, and you should believe in yourself too! Here, take the new tool, and wear it with honor!\n\n"
              "“{name}” is in your inventory: tree-felling −1 AP.",
    },
    "logging.btn.plank_one": {"ru": "🪚 1 бревно ({cnt})", "en": "🪚 1 log ({cnt})"},
    "logging.btn.plank_all": {"ru": "🪚 Всё ({cnt})", "en": "🪚 All ({cnt})"},
    "logging.btn.fire_one": {"ru": "🪓 1 бревно ({cnt} дров)", "en": "🪓 1 log ({cnt} firewood)"},
    "logging.btn.fire_all": {"ru": "🪓 Всё ({cnt} дров)", "en": "🪓 All ({cnt} firewood)"},
    "cube.knights.from": {"ru": "🛡 Рыцарь Покрова", "en": "🛡 Knight of the Cover"},
    "cube.entry.text": {
        "ru": "❄️ Ледяной куб\n\nЗа ледяной стеной праздника стоит куб. Рыцари Покрова сторожат его вход.",
        "en": "❄️ Frozen Cube\n\nBehind the festive ice wall stands a cube. The Knights of the Cover guard its entrance.",
    },
    "cube.entry.shop_closed": {
        "ru": "Лавка рыцарей пока закрыта. Её откроют рыцари после первого знакомства с кубом.",
        "en": "The knights' shop is closed for now. The knights will open it after your first encounter with the cube.",
    },
    "cube.btn.shop": {"ru": "🛒 Походный оплот РП", "en": "🛒 Field Bastion of the Cover"},
    "cube.btn.back_entry": {"ru": "🔙 Назад", "en": "🔙 Back"},
    "cube.btn.enter_run": {"ru": "🚪 Войти в куб", "en": "🚪 Enter the cube"},
    "cube.btn.fight": {"ru": "⚔️ Атаковать", "en": "⚔️ Attack"},
    "cube.btn.next": {"ru": "➡️ Дальше", "en": "➡️ Onward"},
    "cube.btn.leave": {"ru": "🚪 Покинуть куб", "en": "🚪 Leave the cube"},
    "cube.btn.glade_rest": {"ru": "😌 Умиротворение", "en": "😌 Calm"},
    "cube.btn.glade_berries": {"ru": "🍒 Собрать костянику", "en": "🍒 Gather snow cranberries"},
    "cube.alert.run_busy": {"ru": "Ты уже внутри куба.", "en": "You are already inside the cube."},
    "cube.alert.no_run": {"ru": "Сейчас ты не в кубе.", "en": "You are not inside the cube now."},
    "cube.alert.no_key": {"ru": "Нужен ключ ледяного куба или бесплатный заход на сегодня.",
                          "en": "You need a Frozen Cube key or today's free entry."},
    "cube.alert.attempts_out": {"ru": "Попытки на сегодня закончились.", "en": "Today's attempts are used up."},
    "cube.alert.glade_used": {"ru": "На этой полянке ты уже отдыхал.", "en": "You have already rested on this glade."},
    "cube.run.room": {
        "ru": "❄️ Ледяной куб · комната {num} из {total}\nКод: {code}\n❤️ {hp}/{hp_max} · 🛡 {armor}",
        "en": "❄️ Frozen Cube · room {num} of {total}\nCode: {code}\n❤️ {hp}/{hp_max} · 🛡 {armor}",
    },
    "cube.run.code_hidden": {"ru": "скрыт", "en": "hidden"},
    "cube.run.enter_intro": {"ru": "Ты входишь в куб. Заход — {total} комнат.",
                             "en": "You enter the cube. The run is {total} rooms."},
    "cube.run.empty": {"ru": "Комната пуста.", "en": "The room is empty."},
    "cube.run.trap": {"ru": "Ловушка! Ты теряешь {dmg} здоровья.", "en": "A trap! You lose {dmg} health."},
    "cube.run.glade": {"ru": "Полянка со снежной костяникой. Можно передохнуть или собрать ягоды.",
                       "en": "A glade with snow cranberries. You can rest or gather the berries."},
    "cube.run.enemy_appears": {"ru": "Перед тобой {enemy}. Его здоровье: {ehp}.",
                               "en": "{enemy} stands before you. Its health: {ehp}."},
    "cube.run.round": {"ru": "Ты наносишь {dmg} урона. Враг отвечает {edmg}.",
                       "en": "You deal {dmg} damage. The enemy hits back for {edmg}."},
    "cube.run.dodged": {"ru": "Ты промахнулся.", "en": "You missed."},
    "cube.run.enemy_dodged": {"ru": "Враг уклонился.", "en": "The enemy dodged."},
    "cube.run.won_plain": {"ru": "{enemy} повержен.", "en": "{enemy} is down."},
    "cube.run.shock_proc": {"ru": "⚡ {enemy} бьёт током: +{dmg} урона, броня не защищает. Уворот снижен на {dodge}% на {rounds} хода.",
                            "en": "⚡ {enemy} strikes with electricity: +{dmg} damage, armor doesn't protect. Dodge −{dodge}% for {rounds} turns."},
    "cube.notify.key_gift": {"ru": "🗝 Тебе выдан ключ ледяного куба — в подарок, один раз. Он нужен, чтобы войти в куб: заходи через «Морозную Аномалию».",
                             "en": "🗝 You've been given an ice cube key as a one-time gift. You need it to enter the cube: go through «Frost Anomaly»."},
    "cube.run.won": {"ru": "{enemy} повержен. Очки рыцарей: +{rep}.",
                     "en": "{enemy} is down. Knights' reputation: +{rep}."},
    "cube.run.lost": {"ru": "Ты погиб в кубе. Заход окончен, ты возвращаешься ко входу.",
                      "en": "You died in the cube. The run is over; you return to the entrance."},
    "cube.run.victory": {"ru": "Заход пройден! Все {total} комнат позади.",
                         "en": "Run complete! All {total} rooms are behind you."},
    "cube.run.glade_rest_done": {"ru": "Умиротворение: −{hp} к максимуму здоровья и +{armor} брони на весь заход.",
                                 "en": "Calm: −{hp} max health and +{armor} armor for this run."},
    "cube.run.glade_berries_done": {"ru": "Собрано горстей снежной костяники: {n}.",
                                    "en": "Snow cranberries gathered: {n}."},
    "cube.run.glade_essence": {"ru": "В костянике мелькнула потусторонняя эссенция!",
                               "en": "An otherworldly essence glints among the cranberries!"},
    "cube.btn.programmator": {"ru": "⌨️ Программатор", "en": "⌨️ Programmator"},
    "cube.alert.not_charged": {"ru": "Программатор ещё не заряжен: нужно четыре обычные комнаты.",
                               "en": "The programmator is not charged yet: four ordinary rooms are needed."},
    "cube.alert.no_programmator": {"ru": "Нужен программатор из лавки рыцарей.",
                                   "en": "You need a programmator from the knights' shop."},
    "cube.prog.prompt": {"ru": "Введи полный код комнаты (буква и пять цифр), например как на табличке. Одно сообщение.",
                         "en": "Enter the full room code (a letter and five digits), in one message."},
    "cube.prog.invalid": {"ru": "Код не распознан. Нажми «Программатор» и попробуй снова.",
                          "en": "The code was not recognized. Press «Programmator» and try again."},
    "cube.prog.not_found": {"ru": "Такой комнаты нет в кубе. Заряд сохранён.",
                            "en": "There is no such room in the cube. The charge is kept."},
    "cube.prog.boss": {"ru": "Через программатор к главному боссу не попасть. Заряд сохранён.",
                       "en": "The programmator cannot lead to the main boss. The charge is kept."},
    "cube.prog.done": {"ru": "Программатор открыл комнату {code}. Заход продолжается отсюда.",
                       "en": "The programmator opened room {code}. The run continues from here."},
    "cube.btn.enter_room": {"ru": "🚪 Войти в комнату", "en": "🚪 Enter the room"},
    "cube.btn.lake": {"ru": "🎣 Забросить ({cost} ОД)", "en": "🎣 Cast ({cost} AP)"},
    "cube.run.lake": {"ru": "Озеро под льдом. Заброс стоит {cost} ОД.",
                      "en": "An ice-bound lake. A cast costs {cost} AP."},
    "cube.run.lake_catch": {"ru": "Ты поймал: {fish}.", "en": "You caught: {fish}."},
    "cube.run.lake_miss": {"ru": "Пусто. Попробуешь ещё раз?", "en": "Nothing. Try again?"},
    "cube.alert.no_ap": {"ru": "Не хватает очков действий.", "en": "Not enough action points."},
    "cube.run.bars_joined": {"ru": "Снежный барс пошёл с тобой: {rooms} комнат, лечит {heal} HP каждые {every} комнаты.",
                             "en": "A snow leopard joins you: {rooms} rooms, heals {heal} HP every {every} rooms."},
    "cube.run.bars_heal": {"ru": "Барс лечит тебя на {heal} HP.", "en": "The leopard heals you for {heal} HP."},
    "cube.run.bars_gone": {"ru": "Барс отстал: его срок вышел.", "en": "The leopard falls behind: its time is up."},
    "cube.btn.secret": {"ru": "🔍 Осмотреть", "en": "🔍 Examine"},
    "cube.run.secret_look": {"ru": "Мощная инкрустированная странными письменами дверь. Все усилия по её открытию не увенчались успехом.",
                             "en": "A massive door inlaid with strange writing. Every attempt to open it has failed."},
    "cube.run.cave_mine": {"ru": "Пещера: можно добыть железный лёд или мерцающий кристалл мороза. Попыток осталось: {left}. Каждая попытка — {ap} ОД, шанс {chance}%.",
                           "en": "The cave: you can mine iron ice or a shimmering frost crystal. Attempts left: {left}. Each attempt costs {ap} AP, {chance}% chance."},
    "cube.mine.got_named": {"ru": "Кусок в руках: {name}.", "en": "You got: {name}."},
    "cube.alert.berries_no_ap": {"ru": "На сбор костяники нужно {ap} ОД.", "en": "Gathering cranberries costs {ap} AP."},
    "cube.run.bars_hit": {"ru": "Снежный барс бьёт врага: −{dmg} HP.", "en": "The snow leopard strikes the enemy: −{dmg} HP."},
    "cube.run.bars_bleed": {"ru": "Удар барса вскрыл рану: кровотечение на {turns} хода, −{dmg} HP за ход.",
                            "en": "The leopard's strike opened a wound: bleeding for {turns} turns, −{dmg} HP per turn."},
    "cube.run.bleed_tick": {"ru": "Кровотечение врага: −{dmg} HP.", "en": "Enemy bleeding: −{dmg} HP."},
    "potion.run.full_warn": {"ru": "Здоровье уже полное. «{name}» будет потрачен впустую. Всё равно применить?",
                             "en": "Your HP is already full. «{name}» will be wasted. Use it anyway?"},
    "potion.btn.confirm": {"ru": "⚠️ Всё равно применить", "en": "⚠️ Use it anyway"},
    "potion.used": {"ru": "🧪 «{name}»: +{heal} HP.", "en": "🧪 «{name}»: +{heal} HP."},
    "potion.used.ap": {"ru": " +{ap} ОД.", "en": " +{ap} AP."},
    "cube.btn.fill_flask": {"ru": "🫙 Наполнить склянку ОМС водой", "en": "🫙 Fill the OMS flask with water"},
    "cube.run.flask_done": {"ru": "Склянка ОМС наполнена кристально чистой морозной водой: «{name}».",
                            "en": "The OMS flask is filled with crystal-clear frost water: «{name}»."},
    "cube.alert.flask_done": {"ru": "В этом заходе склянку уже наполнили.", "en": "You already filled a flask in this run."},
    "cube.alert.flask_none": {"ru": "Нет пустой склянки ОМС.", "en": "You have no empty OMS flask."},
    "cube.run.loot_got": {"ru": "Добыча: {items}.", "en": "Loot: {items}."},
    "cube.btn.water": {"ru": "💧 Выпить кристально чистой воды (+{heal} HP, +{ap} ОД, один раз)",
                       "en": "💧 Drink crystal-clear water (+{heal} HP, +{ap} AP, once)"},
    "cube.run.water_done": {"ru": "Кристально чистая вода: +{heal} HP и +{ap} ОД.",
                            "en": "Crystal-clear water: +{heal} HP and +{ap} AP."},
    "cube.alert.water_used": {"ru": "Вода в этом заходе уже выпита.", "en": "You already drank the water in this run."},
    "cube.btn.move_outpost": {"ru": "🏕 Переместиться в оплот", "en": "🏕 Move to the outpost"},
    "cube.run.final_room": {"ru": "Куб истаивает из этой реальности. Приготовьтесь к перемещению к оплоту Рыцарей.",
                            "en": "The cube is melting out of this reality. Prepare to be moved to the Knights' outpost."},
    "cube.prog.pull": {"ru": "Чья-то злая воля притягивает тебя. Программатор сработал принудительно: ты оказываешься в комнате босса.",
                       "en": "Someone's malice pulls you in. The programmator fires by force: you are dragged into the boss's room."},
    "cube.run.secret": {"ru": "Кодовая дверь. Чтобы открыть её, нужен код из букв и цифр.",
                        "en": "A coded door. Opening it takes a code of letters and digits."},
    "cube.secret.prompt": {"ru": "Введи код из {n} символов (буквы и цифры) одним сообщением.",
                           "en": "Enter the {n}-character code (letters and digits) in one message."},
    "cube.secret.ok": {"ru": "Дверь открыта. Награда за код появится позже.",
                       "en": "The door opens. The reward for the code comes later."},
    "cube.secret.bad": {"ru": "Код не подошёл. Попробуй ещё раз: нажми «Ввести код».",
                        "en": "Wrong code. Try again: press «Enter the code»."},
    "cube.run.forge": {"ru": "Кузня: оружие заточено, +{dmg} урона на {rooms} комнаты.",
                       "en": "Forge: weapon sharpened, +{dmg} damage for {rooms} rooms."},
    "cube.run.tree": {"ru": "Древо: +{regen} здоровья за каждый ход боя, на {rooms} комнат.",
                      "en": "Tree: +{regen} health per battle round for {rooms} rooms."},
    "cube.run.cave": {"ru": "Пещера: уворот врагов −{dodge}% на {rooms} комнаты.",
                      "en": "Cave: enemies' dodge −{dodge}% for {rooms} rooms."},
    "cube.master.intro": {"ru": "{title} {name} стоит у наковальни. Войти в кузницу — по кнопке ниже.",
                          "en": "{title} {name} stands by the anvil. Press below to enter the forge."},
    "cube.btn.smith_enter": {"ru": "🔨 Войти в кузницу", "en": "🔨 Enter the forge"},
    "cube.btn.mine": {"ru": "⛏ Отколоть кусок льда ({ap} ОД)", "en": "⛏ Chip off an ice chunk ({ap} AP)"},
    "cube.run.mine": {"ru": "Ледяной коридор. Попыток осталось: {left}. Каждая попытка — {ap} ОД, шанс {chance}%.",
                      "en": "An icy corridor. Attempts left: {left}. Each attempt costs {ap} AP, {chance}% chance."},
    "cube.mine.got": {"ru": "Кусок железного льда у тебя в руках.", "en": "You chipped out a chunk of iron ice."},
    "cube.mine.fail": {"ru": "Лёд треснул, кусок не отвалился.", "en": "The ice cracked; no chunk came off."},
    "cube.alert.mine_done": {"ru": "Попытки в этой комнате закончились.", "en": "No attempts left in this room."},
    "cube.alert.mine_no_item": {"ru": "Предмет «Железный лёд» не найден.", "en": "The iron ice item is missing."},
    "cube.alert.mine_no_ap": {"ru": "Не хватает ОД на попытку ({ap}).", "en": "Not enough AP for an attempt ({ap})."},
    "cube.smith.greet_low": {"ru": "{title} {name}: «А, пилот. Инструмент у тебя слабоват, помогу. Приходи, когда имя твоё у рыцарей станет весомее — тогда и разговор будет другой.»",
                             "en": "{title} {name}: «Ah, a pilot. Your gear is weak, I'll help. Come back when the knights know your name better — the talk will be different then.»"},
    "cube.smith.greet_high": {"ru": "{title} {name}: «Приветствую соратника рыцарей.»",
                              "en": "{title} {name}: «Greetings, companion of the knights.»"},
    "cube.smith.free_once": {"ru": "У меня осталось немного материала, так что заточу твоё оружие бесплатно. В следующий раз без точильного камня не справлюсь: принеси к следующей встрече жильный кварц.",
                             "en": "I have some material left, so I'll sharpen your weapon for free. Next time I'll need a whetstone: bring vein quartz to our next meeting."},
    "cube.smith.sharp_active": {"ru": "Заточка действует, осталось боёв: {battles}.", "en": "Sharpening is active, battles left: {battles}."},
    "cube.smith.sharpened": {"ru": "Оружие заточено: +{dmg} урона на {battles} боёв.",
                             "en": "Weapon sharpened: +{dmg} damage for {battles} battles."},
    "cube.smith.trade_soon": {"ru": "Обмен пока в разработке.", "en": "Trading is still under construction."},
    "cube.btn.trade": {"ru": "🔁 Обмен", "en": "🔁 Trade"},
    "cube.btn.sharpen_free": {"ru": "🪨 Заточить (бесплатно, один раз)", "en": "🪨 Sharpen (free, once)"},
    "cube.btn.sharpen_paid": {"ru": "🪨 Заточить ({material} x1)", "en": "🪨 Sharpen ({material} x1)"},
    "cube.btn.smith_leave": {"ru": "↩️ Уйти", "en": "↩️ Leave"},
    "cube.alert.sharpen_active": {"ru": "Заточка ещё действует.", "en": "The sharpening is still active."},
    "cube.alert.sharpen_need_material": {"ru": "Нужен жильный кварц x1.", "en": "You need 1 vein quartz."},
    "cube.alert.trade_locked": {"ru": "Обмен открывается от «Дружбы» (1000 очков).",
                                "en": "Trading opens at Friendship (1000 points)."},
    "cube.btn.slot": {"ru": "🧪 {name} x{qty}", "en": "🧪 {name} x{qty}"},
    "cube.btn.flee": {"ru": "🏃 Сбежать", "en": "🏃 Run away"},
    "cube.flee.warn": {"ru": "Бегство выкинет тебя из пространства куба, и попытка сгорит. Точно бежать?",
                       "en": "Running away will throw you out of the cube's space, and the attempt is lost. Run for sure?"},
    "cube.btn.flee_confirm": {"ru": "🏃 Да, бежать", "en": "🏃 Yes, run"},
    "cube.btn.flee_cancel": {"ru": "⚔️ Остаться в бою", "en": "⚔️ Stay and fight"},
    "cube.battle.title": {"ru": "❄️ {name_up}", "en": "❄️ {name_up}"},
    "cube.battle.head": {"ru": "Ледяной куб · комната {num} из {total}", "en": "Frozen Cube · room {num} of {total}"},
    "cube.battle.stats": {"ru": "⚔️ Урон {dmg_min}–{dmg_max} · 🛡 Броня {armor} · 💨 Уклонение {dodge}%",
                          "en": "⚔️ Damage {dmg_min}–{dmg_max} · 🛡 Armor {armor} · 💨 Dodge {dodge}%"},
    "cube.battle.enemy_hp": {"ru": "👾 HP врага {bar} {hp}/{hp_max}", "en": "👾 Enemy HP {bar} {hp}/{hp_max}"},
    "cube.battle.you_hp": {"ru": "🧑 Ты HP {bar} {hp}/{hp_max} · 🛡 {armor}",
                           "en": "🧑 You HP {bar} {hp}/{hp_max} · 🛡 {armor}"},
    "cube.battle.enemy_bleed": {"ru": "🩸 Кровотечение врага: −{dmg} HP/ход, ещё {turns} х.",
                                "en": "🩸 Enemy bleeding: −{dmg} HP/turn, {turns} t. left."},
    "cube.battle.round": {"ru": "Раунд {round}. Бей — или беги.", "en": "Round {round}. Strike — or run."},
    "cube.run.frost_cured": {"ru": "Напиток снял обморожение.", "en": "The drink cured the frostbite."},
    "cube.choice.title": {"ru": "Выбери следующую комнату (№{num} из {total}). Кнопки — коды комнат, чем выше репутация, тем больше символов видно.",
                          "en": "Pick the next room (No.{num} of {total}). Buttons show room codes; the higher your reputation, the more characters you see."},
    "cube.choice.option": {"ru": "№{num} · {code}", "en": "No.{num} · {code}"},
    "cube.btn.exit_cube": {"ru": "🚪 Выйти из куба", "en": "🚪 Leave the cube"},
    "cube.run.lose_contact": {"ru": "Главный босс повержен. Куб начинает терять связь с этой реальностью...",
                              "en": "The main boss is down. The cube begins to lose its connection to this reality..."},
    "cube.run.power_up": {"ru": "Заход пройден. Сила куба увеличена: уровень {power}. Враги станут сильнее.",
                          "en": "Run complete. The cube's power has grown: level {power}. Enemies are stronger now."},
    "cube.prog.not_allowed": {"ru": "Программатор не может вывести в эту комнату: боссы недоступны, а спец-комнаты открываются один раз (полянка и озеро — два).",
                              "en": "The programmator can't send you there: bosses are unavailable, and special rooms open once (glade and lake twice)."},
    "cube.run.firework": {"ru": "{name}: +{dmg} урона в этот ход.", "en": "{name}: +{dmg} damage this turn."},
    "cube.alert.firework_no_fight": {"ru": "Фейерверк применяется только в бою.",
                                     "en": "The firework can only be used in a fight."},
    "cube.run.loadout": {"ru": "В забег взято: {items}. Заменить нельзя до конца захода.",
                         "en": "Taken into the run: {items}. Can't be changed until the run ends."},
    "cube.run.loadout_none": {"ru": "В слотах зелий пусто: в забег ничего не взято.",
                              "en": "Potion slots were empty: nothing taken into the run."},
    "cube.run.slot_used": {"ru": "Использовано: {name}, +{heal} HP.", "en": "Used {name}: +{heal} HP."},
    "cube.run.slot_hit": {"ru": "Пока ты лечился, враг ударил: −{dmg} HP.",
                          "en": "While you healed, the enemy hit you: −{dmg} HP."},
    "cube.alert.slot_none": {"ru": "В этом слоте нет расходника.", "en": "No consumable in this slot."},
    "cube.alert.slot_noeffect": {"ru": "В кубе этот расходник не действует.",
                                 "en": "This consumable does nothing in the cube."},
    "cube.alert.slot_gone": {"ru": "Расходника больше нет в инвентаре.", "en": "That consumable is gone from your inventory."},
    "cube.run.master": {"ru": "{title} {name} стоит у наковальни. Обмен пока в разработке, можно идти дальше.",
                        "en": "{title} {name} stands by the anvil. Trading is still under construction; you can move on."},
    "cube.run.stub": {"ru": "Эта комната пока в разработке. Можно идти дальше.",
                      "en": "This room is still under construction. You can move on."},
    "cube.run.left": {"ru": "Ты покидаешь куб. Заход окончен.", "en": "You leave the cube. The run is over."},
    "city.knights_tab": {"ru": "❄️ Морозная Аномалия", "en": "❄️ Frost Anomaly"},
    "cube.btn.buy": {"ru": "Купить: {name} — {price} НМ", "en": "Buy: {name} — {price} NM"},
    "cube.shop.head": {"ru": "🛒 Походный оплот РП\nТвой баланс: {balance} НМ",
                       "en": "🛒 Field Bastion of the Cover\nYour balance: {balance} NM"},
    "cube.shop.intro": {
        "ru": "Товары за нордмарки. Дальше лавка будет открывать новое с ростом репутации, пока здесь базовое.",
        "en": "Goods for nordmarks. The shop will unlock more with reputation; for now, the basics.",
    },
    "cube.alert.not_active": {"ru": "Ледяной куб сейчас закрыт.", "en": "The Frozen Cube is closed right now."},
    "cube.alert.tourist": {"ru": "Ледяной куб — для пилотов.", "en": "The Frozen Cube is for pilots."},
    "cube.alert.closed": {"ru": "Лавка ещё закрыта.", "en": "The shop is still closed."},
    "cube.alert.bad_item": {"ru": "Такого товара нет.", "en": "No such item."},
    "cube.alert.no_item": {"ru": "Предмет не найден в каталоге. Сообщи хранителю.",
                           "en": "Item not found in the catalog. Tell the keeper."},
    "cube.alert.no_money": {"ru": "Не хватает нордмарок.", "en": "Not enough nordmarks."},
    "cube.alert.bought": {"ru": "Куплено: {name}.", "en": "Bought: {name}."},
    "cube.alert.locked": {"ru": "Товар откроется, когда вырастет репутация рыцарей.",
                          "en": "The item unlocks as your knights' reputation grows."},
    "cube.shop.rep": {"ru": "Репутация рыцарей: {level}", "en": "Knights' reputation: {level}"},
    "cube.shop.locked": {"ru": "Откроется при уровне «{level}».", "en": "Unlocks at \"{level}\"."},
    "cube.btn.locked": {"ru": "🔒 {name}", "en": "🔒 {name}"},
    "cube.btn.paper": {"ru": "🧾 Использовать разрешение", "en": "🧾 Use the permit"},
    "cube.btn.forge": {"ru": "🔨 Кузня ордена", "en": "🔨 Order's forge"},
    "cube.btn.back_shop": {"ru": "🔙 К лавке", "en": "🔙 Back to shop"},
    "cube.btn.forge_deposit": {"ru": "Внести: {name} ({have}/{need})", "en": "Deposit: {name} ({have}/{need})"},
    "cube.btn.forge_create": {"ru": "⚒ Создать «Облачение Первозданного Покрова»",
                              "en": "⚒ Forge the Raiment of the Primal Cover"},
    "cube.forge.head": {"ru": "🔨 Кузня ордена", "en": "🔨 Order's forge"},
    "cube.forge.intro": {
        "ru": "Для финального объединения внеси ингредиенты. Когда всё внесено и у тебя есть оба полных комплекта, "
              "создай «Облачение Первозданного Покрова». Элементы комплектов и ингредиенты при создании расходуются.",
        "en": "For the final merge, deposit the ingredients. Once all are in and you have both full sets, "
              "forge the Raiment of the Primal Cover. The set pieces and ingredients are used up.",
    },
    "cube.forge.need_line": {"ru": "{name}: {have} из {need}", "en": "{name}: {have} of {need}"},
    "cube.alert.paper_used": {"ru": "Разрешение принято. Кузня ордена открыта.",
                              "en": "Permit accepted. The Order's forge is open."},
    "cube.alert.paper_already": {"ru": "Кузня уже открыта.", "en": "The forge is already open."},
    "cube.alert.paper_none": {"ru": "Разрешения нет. Его выдают за оба полных комплекта.",
                              "en": "No permit. It is issued for both full sets."},
    "cube.alert.forge_no_access": {"ru": "Сначала используй разрешение в лавке.",
                                   "en": "First use the permit in the shop."},
    "cube.alert.deposit_ok": {"ru": "Внесено: {name}.", "en": "Deposited: {name}."},
    "cube.alert.deposit_full": {"ru": "Этого ингредиента уже достаточно.", "en": "That is already enough."},
    "cube.alert.deposit_none": {"ru": "Такого ингредиента нет в инвентаре.",
                                "en": "No such ingredient in your inventory."},
    "cube.alert.not_ready": {"ru": "Сначала внеси все ингредиенты.", "en": "Deposit all ingredients first."},
    "cube.alert.no_sets": {"ru": "Нужны оба полных комплекта праздника.",
                           "en": "You need both full festival sets."},
    "cube.alert.forged": {"ru": "Создано: «Облачение Первозданного Покрова».",
                          "en": "Forged: the Raiment of the Primal Cover."},
    "newyear.gift.btn": {"ru": "🎁 Забрать подарок", "en": "🎁 Claim gift"},
    "newyear.gift.done": {"ru": "🎁 Подарок новогоднего ивента получен:\n{items}\n\nУдачного праздника!",
                          "en": "🎁 New Year gift received:\n{items}\n\nHappy holidays!"},
    "newyear.gift.claimed": {"ru": "Подарок уже получен.", "en": "The gift is already claimed."},
    "newyear.gift.not_active": {"ru": "Подарок доступен только во время новогоднего ивента.",
                                "en": "The gift is only available during the New Year event."},
    "newyear.gift.tourist": {"ru": "Подарок доступен только пилотам.", "en": "The gift is for pilots only."},
    "admin.ny.head": {"ru": "❄️ <b>Новогодний ивент «Ледяной куб»</b>\n\nОкно: с 31.12 23:00 МСК по 10.01 включительно (для всех пилотов).\nСейчас идёт: {active}.",
                      "en": "❄️ <b>New Year event «Ice Cube»</b>\n\nWindow: 31.12 23:00 MSK to 10.01 inclusive (for all pilots).\nRunning now: {active}."},
    "admin.ny.yes": {"ru": "да", "en": "yes"},
    "admin.ny.no": {"ru": "нет", "en": "no"},
    "admin.ny.has": {"ru": "есть", "en": "set"},
    "admin.ny.none": {"ru": "нет", "en": "none"},
    "admin.ny.view": {"ru": "Ваш вид: {mode}.", "en": "Your view: {mode}."},
    "admin.ny.mode_pilot": {"ru": "как пилот (предпросмотр выключен)", "en": "as a pilot (preview off)"},
    "admin.ny.mode_keeper": {"ru": "хранитель (предпросмотр включён)", "en": "keeper (preview on)"},
    "admin.ny.btn_toggle": {"ru": "👁 Смотреть как пилот: {state}", "en": "👁 View as pilot: {state}"},
    "admin.ny.btn_city": {"ru": "🏙 Общий вид города", "en": "🏙 City overview"},
    "admin.ny.btn_cube_entry": {"ru": "🚪 Вход в Ледяной куб", "en": "🚪 Ice Cube entrance"},
    "admin.ny.btn_cube_shop": {"ru": "🛒 Лавка «Походный оплот РП»", "en": "🛒 «Marching Bastion RP» shop"},
    "admin.ny.btn_back_locs": {"ru": "🔙 К редактору локаций", "en": "🔙 To location editor"},
    "admin.ny.btn_back": {"ru": "🔙 Назад", "en": "🔙 Back"},
    "admin.ny.hint": {"ru": "Картинки локаций — в редакторе локаций («🏙 Заглавная картинка города» и др.).",
                      "en": "Location pictures are set in the location editor («🏙 City main picture» etc.)."},
    "admin.ny.point_prompt": {"ru": "🖼 Картинка «{label}»\nСейчас: {state}.\n\nОтправь фото — станет картинкой этой точки для всех пилотов.\n«-» — убрать картинку.",
                              "en": "🖼 Picture «{label}»\nNow: {state}.\n\nSend a photo — it becomes this spot's picture for all pilots.\n«-» — remove the picture."},
    "admin.ny.bad_point": {"ru": "❌ Неизвестная точка Нового года.", "en": "❌ Unknown New Year spot."},
    "admin.ny.unknown_point": {"ru": "❌ Точка Нового года не распознана. Открой заново: админ → Новогодний ивент.",
                               "en": "❌ New Year spot not recognised. Reopen: admin → New Year event."},
    "admin.ny.need_photo": {"ru": "❌ Нужно фото (или «-» чтобы убрать). Открой заново: админ → Новогодний ивент.",
                            "en": "❌ A photo is needed (or «-» to remove). Reopen: admin → New Year event."},
    "admin.ny.saved": {"ru": "✅ Картинка «{label}» сохранена (глобально).", "en": "✅ Picture «{label}» saved (global)."},
    "admin.ny.removed": {"ru": "✅ Картинка «{label}» удалена (глобально).", "en": "✅ Picture «{label}» removed (global)."},
    "admin.ny.slot_saved": {"ru": "✅ Слот «{target}» сохранён (глобально).", "en": "✅ Slot «{target}» saved (global)."},
    "admin.ny.slot_removed": {"ru": "✅ Слот «{target}» очищен (глобально).", "en": "✅ Slot «{target}» cleared (global)."},
    "admin.ny.cube_head": {"ru": "{label}\n\nПо времени суток (без сезона): {tod}/4\nПо сезонам и времени суток: {seasons}/16\nПраздничная: {holi}.\n\nВ игре: праздничная (пока ивент идёт) → сезон × время суток → время суток без сезона. Если слота на текущее время нет, берётся другой слот того же уровня.",
                           "en": "{label}\n\nBy time of day (no season): {tod}/4\nBy season and time of day: {seasons}/16\nHoliday: {holi}.\n\nIn game: holiday (while the event runs) → season × time of day → time of day without season. If the slot for the current time is empty, another slot of the same level is used."},
    "admin.ny.btn_cube_tod": {"ru": "🌄 По времени суток ({n}/4)", "en": "🌄 By time of day ({n}/4)"},
    "admin.ny.btn_cube_seasons": {"ru": "🍂 По сезонам и времени суток ({n}/16)", "en": "🍂 By season and time of day ({n}/16)"},
    "admin.ny.btn_cube_holi": {"ru": "🎉 Праздничная картинка", "en": "🎉 Holiday picture"},
    "admin.ny.holiday_word": {"ru": "🎉 праздничная", "en": "🎉 holiday"},
    "admin.ny.tod_pick": {"ru": "🌄 {label}: картинки по времени суток (без сезона). Выбери слот:",
                          "en": "🌄 {label}: pictures by time of day (no season). Pick a slot:"},
    "admin.ny.season_pick": {"ru": "🍂 {label}: выбери сезон:", "en": "🍂 {label}: pick a season:"},
    "admin.ny.season_tod_pick": {"ru": "🍂 {label} · {season}. Выбери время суток:",
                                 "en": "🍂 {label} · {season}. Pick a time of day:"},
    "admin.ny.slot_prompt": {"ru": "🖼 {target}\nСейчас: {state}.\n\nОтправь фото — станет картинкой этого слота для всех пилотов.\n«-» — убрать.",
                             "en": "🖼 {target}\nNow: {state}.\n\nSend a photo — it becomes this slot's picture for all pilots.\n«-» — remove."},
    "admin.city.main": {"ru": "🏙 Заглавная картинка города.\n\nЧто видит пилот (сверху важнее):\n1. 🎆 Фейерверк — окно 31.12 23:59, три часа.\n2. ❄️ Новогодний ивент — картинка из раздела «Новогодний ивент».\n3. 🎉 Праздник Круговорота — пока праздник идёт.\n4. 🍂 По сезону и времени суток.\n5. 🌄 По времени суток без сезона.\n6. Обычная картинка Аркхольма.\n\nВыбери слой:",
                        "en": "🏙 City main picture.\n\nWhat the pilot sees (higher wins):\n1. 🎆 Fireworks — window 31.12 23:59, three hours.\n2. ❄️ New Year event — the picture from the «New Year event» section.\n3. 🎉 Krugovorot holiday — while the holiday runs.\n4. 🍂 By season and time of day.\n5. 🌄 By time of day, no season.\n6. The default Arkholm picture.\n\nPick a layer:"},
    "admin.city.btn_fireworks": {"ru": "{mark} 🎆 Фейерверк (31.12)", "en": "{mark} 🎆 Fireworks (31.12)"},
    "admin.city.btn_newyear": {"ru": "{mark} ❄️ Новогодний ивент", "en": "{mark} ❄️ New Year event"},
    "admin.city.btn_fire": {"ru": "{mark} 🎉 Праздник Круговорота", "en": "{mark} 🎉 Krugovorot holiday"},
    "admin.city.btn_seasons": {"ru": "{mark} 🍂 По сезонам и времени суток ({n}/16)",
                               "en": "{mark} 🍂 By season and time of day ({n}/16)"},
    "admin.city.btn_tod": {"ru": "{mark} 🌄 Без сезона, по времени суток ({n}/4)",
                           "en": "{mark} 🌄 No season, by time of day ({n}/4)"},
    "admin.city.btn_back": {"ru": "🔙 К локациям", "en": "🔙 To locations"},
    "admin.city.btn_back_main": {"ru": "🔙 Назад", "en": "🔙 Back"},
    "admin.city.tod_head": {"ru": "🏙 Заглавная картинка города без сезона. Выбери время суток.\nПустой слот — берётся следующий слот того же уровня, иначе обычная картинка Аркхольма.",
                            "en": "🏙 City main picture without season. Pick a time of day.\nAn empty slot falls back to another slot of the same level, then to the default Arkholm picture."},
    "admin.city.tod_prompt": {"ru": "🏙 Фото для времени суток «{label}» (без сезона).\nОтправь фото или «-» чтобы убрать слот.",
                              "en": "🏙 Photo for time of day «{label}» (no season).\nSend a photo, or «-» to clear the slot."},
    "admin.city.tod_saved": {"ru": "✅ Картинка города «{label}» сохранена.", "en": "✅ City picture «{label}» saved."},
    "admin.city.tod_removed": {"ru": "✅ Картинка города «{label}» убрана.", "en": "✅ City picture «{label}» removed."},
    "admin.city.bad_photo": {"ru": "❌ Отправь именно фото (или «-» для очистки).",
                             "en": "❌ Send a photo (or «-» to clear)."},
    "lottery.notify.win": {"ru": "🎟 Розыгрыш новогодней лотереи! Твой билет №{number} выиграл {prize} НМ — деньги уже на балансе. В следующих розыгрышах ты не участвуешь.",
                           "en": "🎟 New Year lottery draw! Your ticket #{number} won {prize} NM — the money is already on your balance. You don't take part in the next draws."},
    "lottery.btn.city": {"ru": "🎟 Новогодняя лотерея", "en": "🎟 New Year lottery"},
    "lottery.menu.head": {"ru": "🎟 НОВОГОДНЯЯ ЛОТЕРЕЯ\n\nБилет: {price} НМ. Номера присваиваются по порядку, тираж не ограничен.\nУ тебя НМ: {balance}.",
                          "en": "🎟 NEW YEAR LOTTERY\n\nTicket: {price} NM. Numbers are assigned in order, no draw limit.\nYour NM: {balance}."},
    "lottery.numbers.list": {"ru": "Твои билеты ({count}): {numbers}", "en": "Your tickets ({count}): {numbers}"},
    "lottery.numbers.none": {"ru": "Билетов пока нет.", "en": "No tickets yet."},
    "lottery.btn.buy1": {"ru": "🎟 Купить 1 билет — {price} НМ", "en": "🎟 Buy 1 ticket — {price} NM"},
    "lottery.btn.buy5": {"ru": "🎟 Купить {qty} билетов — {price} НМ", "en": "🎟 Buy {qty} tickets — {price} NM"},
    "lottery.alert.not_active": {"ru": "Лотерея доступна только во время новогоднего ивента.",
                                 "en": "The lottery is only available during the New Year event."},
    "lottery.alert.no_money": {"ru": "Не хватает нордмарок на билеты.", "en": "Not enough nordmarks for tickets."},
    "lottery.alert.bad_qty": {"ru": "Нельзя купить такое количество билетов.", "en": "That ticket quantity is not allowed."},
    "lottery.alert.bought": {"ru": "Куплены билеты: {numbers}", "en": "Tickets bought: {numbers}"},
    "cube.knights.intro": {
        "ru": "Магистр Ордена Рыцарей Покрова:\n"
              "«Вижу, стужа уже успела тебя коснуться, пилот. Значит, пора познакомиться официально. "
              "Меня зовут Бернхард Айзенвард, я, так сказать, глава этих ребят в странной одежде, ностальгирующих реконструкторов.\n\n"
              "В Ночь Перехода грань истончилась слишком сильно, и этот ледяной монолит выдернуло из запредельных Архивов Севера. "
              "Наш орден веками накрывает такие прорывы завесой тайны, чтобы небо над Нордхаймом оставалось спокойным. "
              "Но сейчас внутри Куба пропал наш брат — Торвальд, и мы опасаемся, как бы он не поддался скверне зеркал.\n\n"
              "Мы развернули здесь походный оплот. Дело по закрытию таких прорывов не сиюминутное: внутри тебя могут ждать "
              "искажённые комнаты, порождения стужи, а может, и повезёт найти нашего брата Торвальда. "
              "Прояви себя — и наши послушники откроют для тебя доступ к снаряжению и кузне, что помогут выжить в этом холоде.\n\n"
              "Держи ключ наготове. Покров заметёт твои следы, но шагнуть за порог придётся тебе».\n\n"
              "С этого момента во вкладке праздника открыт «Походный оплот РП».",
        "en": "Master of the Order of the Cover Knights:\n"
              "“I see the chill has already touched you, pilot. Then it's time we met properly. "
              "My name is Bernhard Eisenward, I'm, so to speak, the head of these fellows in odd clothes, nostalgic re-enactors.\n\n"
              "On the Night of Transition the boundary thinned too much, and this ice monolith was torn out of the beyond-Archives of the North. "
              "Our Order has for centuries veiled such breaches in mystery, so the sky over Nordheim stays calm. "
              "But now our brother Torvald has vanished inside the Cube, and we fear he has succumbed to the mirror's taint.\n\n"
              "We have set up a field bastion here. Closing such breaches is no quick job: inside, you may find "
              "warped rooms and creatures of the frost, and perhaps you'll be lucky and find our brother Torvald. "
              "Prove yourself, and our novices will open access to gear and the forge that will help you survive this cold.\n\n"
              "Keep the key ready. The Cover will hide your tracks, but the step over the threshold is yours to take.”\n\n"
              "From now on, the Field Bastion of the Cover is open in the festival tab.",
    },
    "logging.btn.hit": {"ru": "⚔️ Ударить", "en": "⚔️ Strike"},
    "logging.btn.flee": {"ru": "🏃 Сбежать", "en": "🏃 Run away"},
    # Лес: зоны, вход и переходы (bot/handlers/forest.py).
    "forest.deny.clearing": {
        "ru": "Дальше — только настоящим пилотам Нордхайма. Прогалина за опушкой раскинулась на десятки вёрст, а тропы между лесами незнакомые: чужой здесь легко заблудиться. Туристов сюда не пускают — и правильно.",
        "en": "Only real Nordheim pilots go further. The clearing beyond the glade stretches for dozens of versts, and the paths between the woods are unfamiliar: a stranger gets lost easily here. Tourists aren't let in — and rightly so.",
    },
    "forest.deny.default": {"ru": "Сюда туристов не пускают.", "en": "Tourists aren't allowed here."},
    "forest.dungeon_block": {
        "ru": "⛔ Ты сейчас проходишь подземелье — бродить по лесу нельзя.\nВыйди из подземелья, а потом иди на {where}.",
        "en": "⛔ You're in a dungeon right now — no wandering through the forest.\nLeave the dungeon, then head to the {where}.",
    },
    "forest.where.glade": {"ru": "опушку", "en": "glade"},
    "forest.where.clearing": {"ru": "прогалину", "en": "clearing"},
    "forest.zone.head": {"ru": "{prefix}{emoji} {title}\n\n{body}", "en": "{prefix}{emoji} {title}\n\n{body}"},
    "forest.zone.closed": {
        "ru": "Сейчас сюда не пускают — зона закрыта. Загляни позже.",
        "en": "Entry is closed right now. Come back later.",
    },
    "forest.tourist_safe": {
        "ru": "Зато на опушке грибы собирают и туристы — там безопасно.",
        "en": "But mushrooms are gathered on the glade, and tourists are welcome there — it's safe.",
    },
    "activity_xp.gain": {"ru": "✨ +{n} XP", "en": "✨ +{n} XP"},
    "activity_xp.limit": {
        "ru": "⚠️ Лимит усвоения опыта достигнут.",
        "en": "⚠️ Experience intake limit reached.",
    },
    "forest.ap_line": {"ru": "⚡ ОД: {ap}/{ap_max}", "en": "⚡ AP: {ap}/{ap_max}"},
    "forest.ap_short": {
        "ru": " — не хватит на поиск ({cost} ОД), придёт с новыми сутками",
        "en": " — not enough for a search ({cost} AP), it comes back with the new day",
    },
    "forest.zone.glade_desc": {
        "ru": "Тёмный еловый лес начинается прямо за городской окраиной. На опушке — только самое простое: обычные грибы у дороги и изредка бледная поганка. Здесь спокойно, сюда пускают и туристов.",
        "en": "The dark spruce forest begins right past the city edge. The glade has only the simplest finds: common mushrooms by the road and the occasional death cap. It's calm here, and tourists are welcome.",
    },
    "forest.zone.clearing_desc": {
        "ru": "За опушкой начинается настоящий лес. Прогалина тянется далеко, и растут здесь все грибы, какие только есть в Нордхайме — от опёнка до ежовика гребенчатого.",
        "en": "Past the glade the real forest begins. The clearing stretches far, and every mushroom Nordheim has grows here — from honey fungus to hericium.",
    },
    "forest.zone.beasts": {"ru": "Здесь водятся звери: {parts}.", "en": "Beasts live here: {parts}."},
    "forest.zone.boar_chance": {"ru": "шанс встречи {chance}%", "en": "encounter chance {chance}%"},
    "encounter.continue": {"ru": "🔙 Продолжить", "en": "🔙 Continue"},
    "forest.zone.boar_every": {
        "ru": "не чаще одного раза на {every} попыток",
        "en": "at most once every {every} searches",
    },
    "forest.zone.screen": {
        "ru": "{desc}\n\n{ap_line}\n\nПоиск стоит {cost} ОД, результат через 5–10 секунд.\n\n🧺 Казна покупает грибы не больше {limit} НМ в сутки — остальное можно продать на рынке игроков.",
        "en": "{desc}\n\n{ap_line}\n\nA search costs {cost} AP, result in 5–10 seconds.\n\n🧺 The treasury buys mushrooms up to {limit} NM a day — the rest can be sold on the players' market.",
    },
    "forest.alert.closed": {"ru": "Сюда пока не пускают.", "en": "Entry is closed for now."},
    "forest.alert.tourist": {"ru": "🌲 Сюда туристов не пускают.", "en": "🌲 Tourists aren't allowed here."},
    "forest.btn.to_glade": {"ru": "{emoji} К опушке", "en": "{emoji} To the glade"},
    "forest.btn.to_glade_plain": {"ru": "К опушке", "en": "To the glade"},
    "forest.btn.deeper": {"ru": "Углубиться в лес", "en": "Go deeper"},
    "forest.btn.cast": {"ru": "{emoji} Искать грибы", "en": "{emoji} Search mushrooms"},
    "forest.btn.berry": {"ru": "🫐 Искать ягоды", "en": "🫐 Search berries"},
    "forest.btn.log": {"ru": "🪓 Лесозаготовка", "en": "🪓 Logging camp"},
    "forest.btn.city": {"ru": "🔙 В город", "en": "🔙 To the city"},
    # Лес: поиск грибов (bot/handlers/forest.py).
    "forest.alert.busy_mush": {"ru": "Ты уже ищешь грибы — дождись результата!", "en": "You're already searching — wait for the result!"},
    "forest.alert.dungeon": {"ru": "⛔ Ты в подземелье — по лесу гулять нельзя!", "en": "⛔ You're in a dungeon — no wandering the forest!"},
    "forest.alert.no_start": {"ru": "Сначала нажми /start", "en": "Press /start first"},
    "forest.cast.glade": {
        "ru": "{emoji} Ты оглядываешь опушку...\nРезультат через {delay} секунд. Здесь тихо.",
        "en": "{emoji} You scan the glade...\nResult in {delay} seconds. It's quiet here.",
    },
    "forest.cast.clearing": {
        "ru": "{emoji} Ты идёшь по тропе к поляне...\nРезультат через {delay} секунд. Не шуми — прислушивайся!",
        "en": "{emoji} You follow the trail toward the clearing...\nResult in {delay} seconds. Keep quiet — listen!",
    },
    "forest.ap_next_short": {"ru": " — на следующий поиск не хватит ({cost} ОД)", "en": " — not enough for the next search ({cost} AP)"},
    "forest.ap_next_ok": {"ru": " — можно искать ещё", "en": " — you can search again"},
    "forest.mush.empty": {
        "ru": "{head}\n\nТы обошёл несколько полян, заглянул под каждую ёлку — а грибов и нет. Бывает. Попробуй ещё раз!",
        "en": "{head}\n\nYou crossed a few clearings and peeked under every spruce — no mushrooms at all. It happens. Try again!",
    },
    "forest.mush.lost": {
        "ru": "{head}\n\n🍄 Что-то нашёл, но предмет потерялся. Сообщи хранителю.",
        "en": "{head}\n\n🍄 You found something, but the item got lost. Tell the keeper.",
    },
    "forest.mush.toxic": {"ru": "☠ Ядовитый гриб!", "en": "☠ Poisonous mushroom!"},
    "forest.mush.sell": {"ru": "\nПродать можно за {price} {money}.", "en": "\nCan be sold for {price} {money}."},
    "forest.mush.heal": {"ru": " Сырым восстанавливает {heal} HP в бою.", "en": " Eaten raw, it restores {heal} HP in battle."},
    # Лес: ягоды, бой со зверем, Белый Волк (bot/handlers/forest.py).
    "forest.alert.busy_any": {"ru": "Ты уже что-то ищешь — дождись результата!", "en": "You're already searching — wait for the result!"},
    "forest.berry.wait": {
        "ru": "{head}\n\n🫐 Ты пробираешься в кусты за ягодами...\nРезультат через {delay} секунд.",
        "en": "{head}\n\n🫐 You push into the bushes for berries...\nResult in {delay} seconds.",
    },
    "forest.berry.empty": {
        "ru": "{head}\n\nКусты пусты — ягод в этот раз не нашлось.",
        "en": "{head}\n\nThe bushes are bare — no berries this time.",
    },
    "forest.berry.lost": {
        "ru": "{head}\n\n🫐 Что-то нашёл, но предмет потерялся. Сообщи хранителю.",
        "en": "{head}\n\n🫐 You found something, but the item got lost. Tell the keeper.",
    },
    "forest.berry.got": {
        "ru": "{head}\n\n🫐 Ты собрал: «{name}» — горсть положена в инвентарь.",
        "en": "{head}\n\n🫐 You gathered: «{name}» — a handful is in your inventory.",
    },
    "forest.btn.hit": {"ru": "⚔️ Ударить", "en": "⚔️ Strike"},
    "forest.btn.flee": {"ru": "🏃 Сбежать", "en": "🏃 Run away"},
    "forest.battle.lost": {"ru": "❌ Бой потерян.\n\n", "en": "❌ The fight is lost.\n\n"},
    "forest.battle.stale": {"ru": "⏳ Бой со зверем устарел.\n\n", "en": "⏳ The beast fight is out of date.\n\n"},
    "forest.battle.fled": {
        "ru": "🏃 Ты вырвался из чащи — зверь остался позади.\n\n",
        "en": "🏃 You break out of the thicket — the beast is left behind.\n\n",
    },
    "forest.battle.intro": {
        "ru": "Кусты позади взрываются хрустом — на тебя несётся взбешённый зверь!",
        "en": "Bushes crack open behind you — a furious beast charges at you!",
    },
    "forest.battle.beast_hp": {"ru": "Зверь   HP", "en": "Beast  HP"},
    "forest.battle.you_hp": {"ru": "Ты     HP", "en": "You    HP"},
    "forest.battle.round": {
        "ru": "Ход {round}. Ударь зверя — или уноси ноги.",
        "en": "Turn {round}. Strike the beast — or run.",
    },
    "forest.battle.title": {"ru": "{emoji} БОЙ С ЗВЕРЕМ", "en": "{emoji} BEAST FIGHT"},
    "forest.battle.won": {
        "ru": "Зверь споткнулся и рухнул — тишина снова принадлежит лесу.\n\n",
        "en": "The beast stumbles and drops — the silence belongs to the forest again.\n\n",
    },
    "forest.battle.bled": {
        "ru": "Ты истёк кровью и теряешь сознание.\n\nЗверь уходит, оставив тебя в чаще (−{removed} ОД).",
        "en": "You bleed out and pass out.\n\nThe beast leaves you in the thicket (−{removed} AP).",
    },
    "forest.battle.faint": {"ru": "Ты теряешь сознание.\n\n", "en": "You pass out.\n\n"},
    "forest.battle.after": {
        "ru": "Очнулся ты {where} весь в ссадинах — зверь ушёл в чащу. Победа досталась ему ценой твоих сил: −{removed} ОД.",
        "en": "You come to {where}, bruised all over — the beast slipped back into the thicket. It won at the cost of your strength: −{removed} AP.",
    },
    "forest.where_loc.glade": {"ru": "на опушке леса", "en": "at the forest glade"},
    "forest.where_loc.clearing": {"ru": "на прогалине", "en": "on the clearing"},
    "forest.loot.got": {
        "ru": "Из поверженного зверя ты добыл:\n{loot}\n\nПоложено в инвентарь.",
        "en": "From the fallen beast you gained:\n{loot}\n\nAdded to your inventory.",
    },
    "forest.loot.lost": {
        "ru": "Зверь повержен, но добыча потерялась. Сообщи хранителю.",
        "en": "The beast is down, but the loot got lost. Tell the keeper.",
    },
    "forest.loot.none": {
        "ru": "Зверь повержен, но ничего ценного на этот раз не нашлось.",
        "en": "The beast is down, but there was nothing valuable this time.",
    },
    "forest.hit.dodged": {
        "ru": "Ты замахнулся — но зверь увернулся в последний миг.\n\n",
        "en": "You swing — but the beast dodges at the last moment.\n\n",
    },
    "forest.hit.armor": {"ru": "🛡️ Шкура зверя поглотила {amount}. ", "en": "🛡️ The beast's hide absorbed {amount}. "},
    "forest.hit.crit": {"ru": "💥 crit! ", "en": "💥 crit! "},
    "forest.hit.hit": {
        "ru": "Ты бьёшь наотмашь: −{dmg} HP по зверю! {extra}\n\n",
        "en": "You strike hard: −{dmg} HP to the beast! {extra}\n\n",
    },
    "forest.counter.dodged": {
        "ru": "💨 Ты уклонился от рывка зверя! (−0 HP)\n\n",
        "en": "💨 You dodge the beast's lunge! (−0 HP)\n\n",
    },
    "forest.counter.armor": {"ru": "🛡️ Броня поглотила {amount}. ", "en": "🛡️ Armor absorbed {amount}. "},
    "forest.counter.hit": {
        "ru": "Зверь бьёт: −{dmg} HP. {extra}\n\n",
        "en": "The beast strikes: −{dmg} HP. {extra}\n\n",
    },
    "forest.ww.title": {"ru": "{emoji} БЕЛЫЙ ВОЛК СЕВЕРА", "en": "{emoji} WHITE WOLF OF THE NORTH"},
    "forest.ww.defeat": {
        "ru": "Снег взрывается белой тенью — ты не успеваешь даже замахнуться. Морозные клыки смыкаются, и сознание гаснет...\n\nОчнулся ты в сугробе. Волк сидит рядом и смотрит прямо в душу.\n\n",
        "en": "Snow bursts into a white shadow — you don't even get to swing. Frozen fangs close in, and consciousness fades...\n\nYou come to in a snowdrift. The wolf sits nearby, staring straight into your soul.\n\n",
    },
    "forest.ww.tail": {"ru": "−{removed} ОД.", "en": "−{removed} AP."},
    "forest.ww.bless_big": {
        "ru": "🌟 Волк не тронул тебя — он признал достойного. БЛАГОСЛОВЕНИЕ СЕВЕРА снизошло на тебя на сутки:\n• +10% к атаке\n• +10% к уклонению\n• +5% к эффективности лечения\n• −3% к ценам в магазинах",
        "en": "🌟 The wolf didn't touch you — it deemed you worthy. The BLESSING OF THE NORTH falls on you for a day:\n• +10% attack\n• +10% dodge\n• +5% healing efficiency\n• −3% shop prices",
    },
    "forest.ww.bless_small": {
        "ru": "❄️ Волк отпускает тебя, но ты чувствуешь на себе его взгляд. ВНИМАНИЕ СЕВЕРА с тобой на сутки:\n• +5% к урону\n• +5% к уклонению",
        "en": "❄️ The wolf lets you go, but you feel its gaze on you. The WARNING OF THE NORTH stays with you for a day:\n• +5% damage\n• +5% dodge",
    },
    "forest.ww.enrage": {
        "ru": "🐺 {name} припадает к земле — рана на боку затягивается, в глазах вспыхивает северное сияние. Зверь словно стал больше и страшнее!\n\n",
        "en": "🐺 {name} crouches low — the wound on its flank knits shut, northern lights flare in its eyes. The beast seems bigger and more terrible!\n\n",
    },
    "forest.btn.again": {"ru": "{emoji} Поискать ещё", "en": "{emoji} Search again"},
    "forest.regen": {"ru": "♻ Регенерация: +{heal} HP.\n\n", "en": "♻ Regeneration: +{heal} HP.\n\n"},
    # Дом Дуэлей (bot/handlers/duel.py).
    "duel.access_denied": {
        "ru": "⛔ Дом Дуэлей открыт с «Пилота 2 класса».\nПодрасти в звании — и добро пожаловать на арену.",
        "en": "⛔ The Duel House opens to Class 2 pilots.\nRank up — and you're welcome in the arena.",
    },
    "duel.menu": {
        "ru": "🥊 ДОМ ДУЭЛЕЙ\n────────────────\nАрена чести: поединки один на один «зона на зону».\n\n🏅 Рейтинг: {rating}\n🏆 Побед: {wins}   💀 Поражений: {losses}\n🎫 Клубная карта: {card}\n🥊 Дуэльное снаряжение: {gear}\n💰 Кошелёк: {nm} НМ\n⚔️ Старт дуэли: {ap} ОД с каждого участника",
        "en": "🥊 DUEL HOUSE\n────────────────\nHonor arena: one-on-one bouts, «zone against zone».\n\n🏅 Rating: {rating}\n🏆 Wins: {wins}   💀 Losses: {losses}\n🎫 Club card: {card}\n🥊 Duel gear: {gear}\n💰 Purse: {nm} NM\n⚔️ Duel start: {ap} AP from each side",
    },
    "duel.card.yes": {"ru": "есть", "en": "yes"},
    "duel.card.no": {"ru": "нет", "en": "no"},
    "duel.gear.on": {"ru": "+{dmg} урона", "en": "+{dmg} damage"},
    "duel.gear.off": {"ru": "не надето", "en": "none equipped"},
    "duel.btn.invite": {"ru": "🎯 Вызвать на дуэль", "en": "🎯 Challenge to a duel"},
    "duel.btn.buy_card": {"ru": "🛒 Купить клубную карту ({price} НМ)", "en": "🛒 Buy club card ({price} NM)"},
    "duel.btn.top": {"ru": "🏆 Рейтинг арены", "en": "🏆 Arena ranking"},
    "duel.btn.help": {"ru": "❓ Правила", "en": "❓ Rules"},
    "duel.btn.city": {"ru": "🔙 В город", "en": "🔙 To the city"},
    "duel.btn.back": {"ru": "🔙 Назад", "en": "🔙 Back"},
    "duel.btn.back_house": {"ru": "🔙 В Дом Дуэлей", "en": "🔙 To the Duel House"},
    "duel.btn.back_house_alt": {"ru": "🔁 В Дом Дуэлей", "en": "🔁 To the Duel House"},
    "duel.btn.leave": {"ru": "🚪 Покинуть дуэль", "en": "🚪 Leave the duel"},
    "duel.btn.accept": {"ru": "✅ Принять", "en": "✅ Accept"},
    "duel.btn.decline": {"ru": "❌ Отклонить", "en": "❌ Decline"},
    "duel.btn.cancel_invite": {"ru": "🚪 Отменить вызов", "en": "🚪 Cancel challenge"},
    "duel.help": {
        "ru": "🥊 ДОМ ДУЭЛЕЙ — ПРАВИЛА\n────────────────\n• Каждый раунд оба тайно выбирают зону атаки и зону защиты (Голова / Тело / Руки / Ноги).\n• Если защита угадала зону атаки — удар гасится вдвое.\n• Раунд резолвится, когда выбор сделали оба.\n• Старт боя стоит {ap} ОД каждому.\n• Рейтинг: победа +{win}, поражение {loss}, ничья {draw}.\n• Покинул бой — {forfeit} и поражение, сопернику +{forfeit_win} и победа.\n• Дуэльные перчатки работают только на арене.",
        "en": "🥊 DUEL HOUSE — RULES\n────────────────\n• Each round both secretly pick an attack zone and a guard zone (Head / Body / Arms / Legs).\n• If your guard matches the enemy's attack zone, the hit is halved.\n• The round resolves once both have chosen.\n• A bout costs {ap} AP from each side.\n• Rating: win +{win}, loss {loss}, draw {draw}.\n• Leave the fight — {forfeit} and a loss; your opponent gets +{forfeit_win} and a win.\n• Duel gloves work only in the arena.",
    },
    "duel.card.access": {"ru": "⛔ Клубная карта доступна с «Пилота 2 класса».", "en": "⛔ The club card is available from Class 2 pilot."},
    "duel.card.has": {"ru": "У тебя уже есть клубная карта.", "en": "You already have a club card."},
    "duel.card.unavailable": {"ru": "❌ Товар временно недоступен.", "en": "❌ Item temporarily unavailable."},
    "duel.card.no_money": {"ru": "Не хватает НМ (нужно {price}).", "en": "Not enough NM (need {price})."},
    "duel.card.bought": {"ru": "Клубная карта куплена!", "en": "Club card bought!"},
    "duel.need_card": {"ru": "Нужна клубная карта.", "en": "You need a club card."},
    "duel.list.none": {"ru": "— пока некого вызвать —", "en": "— no one to challenge yet —"},
    "duel.list.head": {"ru": "🎯 Кого вызвать на дуэль?", "en": "🎯 Who do you challenge?"},
    "duel.top.head": {"ru": "🏆 РЕЙТИНГ АРЕНЫ", "en": "🏆 ARENA RANKING"},
    "duel.top.empty": {"ru": "Пока никто не сражался.", "en": "Nobody has fought yet."},
    "duel.invite.self": {"ru": "Нельзя вызвать себя.", "en": "You can't challenge yourself."},
    "duel.invite.not_admitted": {"ru": "Этот пилот ещё не допущен к арене.", "en": "This pilot isn't admitted to the arena yet."},
    "duel.invite.not_found": {"ru": "Пилот не найден.", "en": "Pilot not found."},
    "duel.invite.no_card": {"ru": "У соперника нет клубной карты.", "en": "Your opponent has no club card."},
    "duel.invite.busy": {"ru": "У тебя или соперника уже идёт поединок.", "en": "You or your opponent are already in a bout."},
    "duel.invite.sent": {"ru": "Вызов брошен!", "en": "Challenge sent!"},
    "duel.invite.text": {
        "ru": "⚔️ ТЕБЯ ВЫЗВАЛИ НА ДУЭЛЬ\n────────────────\n{name} вызывает тебя на арену!\n\nСтарт боя спишет {ap} ОД у обоих. Решение за тобой.",
        "en": "⚔️ YOU'VE BEEN CHALLENGED\n────────────────\n{name} challenges you to the arena!\n\nStarting the bout costs {ap} AP from both. The choice is yours.",
    },
    "duel.challenge.sent": {
        "ru": "⚔️ ВЫЗОВ БРОШЕН\n────────────────\nТы вызвал: {name}.\nНачало боя спишет {ap} ОД у обоих.\nЖдём ответа соперника…",
        "en": "⚔️ CHALLENGE SENT\n────────────────\nYou challenged: {name}.\nStarting the bout costs {ap} AP from both.\nWaiting for an answer…",
    },
    "duel.push.cancelled": {"ru": "⚔️ Вызов отменён.", "en": "⚔️ Challenge cancelled."},
    "duel.push.declined": {"ru": "❌ Соперник отклонил вызов.", "en": "❌ Your opponent declined the challenge."},
    "duel.decline.done": {"ru": "Вызов отклонён.", "en": "Challenge declined."},
    "duel.accept.stale": {"ru": "Этот вызов уже неактуален.", "en": "This challenge is no longer valid."},
    "duel.accept.need_card": {"ru": "Нужна клубная карта, чтобы принять вызов.", "en": "You need a club card to accept the challenge."},
    "duel.accept.push_nocard": {"ru": "⛔ Дуэль не состоялась: у соперника нет клубной карты.", "en": "⛔ The duel didn't happen: your opponent has no club card."},
    "duel.accept.nocard_now": {"ru": "У соперника больше нет клубной карты — вызов отменён.", "en": "Your opponent no longer has a club card — challenge cancelled."},
    "duel.accept.push_ap": {"ru": "⛔ Дуэль не состоялась: не хватило ОД.", "en": "⛔ The duel didn't happen: not enough AP."},
    "duel.accept.ap_now": {"ru": "⛔ Дуэль не состоялась: у соперника не хватило ОД.", "en": "⛔ The duel didn't happen: your opponent is short on AP."},
    "duel.accept.need_ap": {"ru": "⛔ Для дуэли нужно {ap} ОД.", "en": "⛔ The duel needs {ap} AP."},
    "duel.accept.failed": {"ru": "Не удалось начать дуэль.", "en": "The duel couldn't start."},
    "duel.ended": {"ru": "Дуэль уже завершена.", "en": "The duel is already over."},
    "duel.left.self": {"ru": "🚪 Ты покинул дуэль. Рейтинг: {rating}.", "en": "🚪 You left the duel. Rating: {rating}."},
    "duel.left.opp": {
        "ru": "🏆 Соперник покинул дуэль — победа за тобой!\nРейтинг: +{rating}.",
        "en": "🏆 Your opponent left the duel — you win!\nRating: +{rating}.",
    },
    "duel.not_yours": {"ru": "Это не твоя дуэль.", "en": "This isn't your duel."},
    "duel.round.head": {
        "ru": "⚔️ ДОМ ДУЭЛЕЙ — РАУНД {turn}\n────────────────\n🎯 {me_name}  {my_bar} {my_hp}/{my_max}\n🥊 {op_name}  {op_bar} {op_hp}/{op_max}",
        "en": "⚔️ DUEL HOUSE — ROUND {turn}\n────────────────\n🎯 {me_name}  {my_bar} {my_hp}/{my_max}\n🥊 {op_name}  {op_bar} {op_hp}/{op_max}",
    },
    "duel.round.picked": {
        "ru": "\n\n✅ Ты выбрал: {atk_emoji} {atk_label} (атака), {def_label} (защита).\nЖдём соперника…",
        "en": "\n\n✅ You picked: {atk_emoji} {atk_label} (attack), {def_label} (guard).\nWaiting for your opponent…",
    },
    "duel.round.pick_atk": {"ru": "\n\nКуда бьёшь?", "en": "\n\nWhere do you strike?"},
    "duel.pick.def_head": {
        "ru": "🎯 Бьёшь в: {zone_emoji} {zone_label}.\nТеперь выбери, что защищаешь:",
        "en": "🎯 Striking at: {zone_emoji} {zone_label}.\nNow pick what you guard:",
    },
    "duel.strike.dodged": {"ru": "🎯 Удар в {zone}: соперник уклонился", "en": "🎯 Strike to {zone}: the opponent dodged"},
    "duel.strike.hit": {"ru": "🎯 Удар в {zone}: −{dmg} HP", "en": "🎯 Strike to {zone}: −{dmg} HP"},
    "duel.strike.guard": {"ru": " (парировано)", "en": " (blocked)"},
    "duel.strike.crit": {"ru": "💥 КРИТ! ", "en": "💥 CRIT! "},
    "duel.round.num": {"ru": "— Раунд {turn} —", "en": "— Round {turn} —"},
    "duel.round.theirs": {"ru": "🛡 ", "en": "🛡 "},
    "duel.end.draw_head": {"ru": "🤝 НИЧЬЯ", "en": "🤝 DRAW"},
    "duel.end.no_change": {"ru": "Рейтинг не изменился.", "en": "Rating unchanged."},
    "duel.end.win_head": {"ru": "🏆 ПОБЕДА", "en": "🏆 VICTORY"},
    "duel.end.winner": {
        "ru": "Победитель: {name}. +{win} / {loss} рейтинга.",
        "en": "Winner: {name}. +{win} / {loss} rating.",
    },
    "duel.end.draw": {"ru": "🤝 Ничья.", "en": "🤝 Draw."},
    "duel.end.won": {"ru": "🏆 Ты победил!", "en": "🏆 You won!"},
    "duel.end.lost": {"ru": "💀 Ты проиграл.", "en": "💀 You lost."},
    # Огненный Круговорот: лабиринт, колодец, древо, лавка, бой (bot/handlers/fire_event.py).
    "fire.path.L": {"ru": "⬅️ Налево", "en": "⬅️ Left"},
    "fire.path.S": {"ru": "⬆️ Прямо", "en": "⬆️ Straight"},
    "fire.path.R": {"ru": "➡️ Направо", "en": "➡️ Right"},
    "fire.path.go": {"ru": "🔀 {label}. Двигаемся дальше…", "en": "🔀 {label}. Moving on…"},
    "fire.closed.soon": {
        "ru": "🔥 Дни Пламенного Круговорота ещё готовятся — скоро откроем.",
        "en": "🔥 The Flaming Cycle days are still being prepared — opening soon.",
    },
    "fire.closed.not_time": {
        "ru": "🕯 Не время для Круговорота: праздник ещё не начался или уже отгремел.",
        "en": "🕯 Not the time for the Cycle: the festival hasn't started yet or is already over.",
    },
    "fire.fork.text": {
        "ru": "🪔 <b>Огненный Лабиринт</b>\nТы на развилке №{steps}. Стены полыхают тёплым светом, коридоры уходят вглубь.\n💙 {hp}/{hp_max}{bless}\n\nВыбери путь:",
        "en": "🪔 <b>Fire Maze</b>\nYou're at fork #{steps}. The walls blaze with warm light, corridors lead deeper.\n💙 {hp}/{hp_max}{bless}\n\nChoose a path:",
    },
    "fire.fork.bless": {"ru": " • 🌳 Благословение активно", "en": " • 🌳 Blessing active"},
    "fire.btn.leave": {"ru": "🚪 Покинуть лабиринт", "en": "🚪 Leave the maze"},
    "fire.btn.city": {"ru": "🏠 В город", "en": "🏠 To the city"},
    "fire.potion.cancelled": {"ru": "Отменено.", "en": "Cancelled."},
    "fire.alert.no_path": {"ru": "❌ Нет такого пути.", "en": "❌ No such path."},
    "fire.tier.up": {
        "ru": "\n\n🔥 <b>Огненное эхо усилилось:</b> Тир {tier} — лабиринт стал сложнее, но награда стала вероятнее! (действует весь праздник)",
        "en": "\n\n🔥 <b>The fire echo grew stronger:</b> tier {tier} — the maze is harder, but rewards are more likely! (lasts the whole festival)",
    },
    "fire.finish.text": {
        "ru": "🏁 <b>Ты прошёл все {rooms} комнат Огненного Лабиринта!</b>\nПламя памяти остаётся тёплым. Сессия завершена.\nСледующий заход — снова за плату (лимит суток тот же).{tier_note}",
        "en": "🏁 <b>You cleared all {rooms} rooms of the Fire Maze!</b>\nThe flame of memory stays warm. Session over.\nThe next run costs a fee again (same daily limit).{tier_note}",
    },
    "fire.alert.finished": {"ru": "🏁 Лабиринт пройден до конца!", "en": "🏁 Maze cleared!"},
    "fire.well.title": {"ru": "🪣 КОЛОДЕЦ ОГНЕННОГО КРУГОВОРОТА", "en": "🪣 WELL OF THE FLAMING CYCLE"},
    "fire.well.visit": {"ru": " (визит {n}/{max})", "en": " (visit {n}/{max})"},
    "fire.well.body": {
        "ru": "Звонкий всплеск из глубины: колодец Огненного Круговорота дышит паром, вода тёплая, как из ключа. Ты моешь руки, пьёшь — и тело наполняется силой: +{heal} HP и +{ap} ОД.\n\n💙 Сейчас: {hp}/{hp_max} HP.\n🎣 В тёмной воде ходят праздничные рыбы — можно закинуть удочку ({tries} попыток).",
        "en": "A ringing splash from the depths: the well of the Flaming Cycle breathes steam, its water warm as a spring. You wash your hands, drink — and your body fills with strength: +{heal} HP and +{ap} AP.\n\n💙 Now: {hp}/{hp_max} HP.\n🎣 Festival fish swim in the dark water — you can cast a line ({tries} tries).",
    },
    "fire.well.status": {
        "ru": "💙 Сейчас: {hp}/{hp_max} HP.\n🎣 Попыток осталось: {left}.",
        "en": "💙 Now: {hp}/{hp_max} HP.\n🎣 Tries left: {left}.",
    },
    "fire.btn.fish": {"ru": "🎣 Ловить ({left})", "en": "🎣 Fish ({left})"},
    "fire.btn.bait": {"ru": "🪱 Наживка: {label}", "en": "🪱 Bait: {label}"},
    "fire.btn.next": {"ru": "🚶 Идти дальше", "en": "🚶 Move on"},
    "fire.btn.well_back": {"ru": "🔙 Назад к колодцу", "en": "🔙 Back to the well"},
    "fire.bait.worms": {"ru": "🪱 Черви", "en": "🪱 Worms"},
    "fire.bait.spider": {"ru": "🕷 Лапка кристального паука", "en": "🕷 Crystal spider leg"},
    "fire.bait.combined": {"ru": "🧪 Комбинированная наживка", "en": "🧪 Combined bait"},
    "fire.bait.auto": {"ru": "🔄 Авто (что есть)", "en": "🔄 Auto (whatever you have)"},
    "fire.bait.none": {"ru": "🚫 Без наживки", "en": "🚫 No bait"},
    "fire.bait.choose": {
        "ru": "🪱 Выбери наживку. Она списывается с каждым забросом.\nВлияет на качество улова: чем лучше наживка, тем выше шанс редкой рыбы.\nБез наживки рыба не клюёт, но со дна иногда поднимаются моток проволоки или пучок сена.",
        "en": "🪱 Pick your bait. It's used up with every cast.\nIt affects the catch quality: the better the bait, the higher the chance of rare fish.\nWithout bait the fish won't bite, but now and then something surfaces from the bottom: a coil of wire or a bundle of hay.",
    },
    "fire.bait.chosen": {"ru": "🪱 Наживка выбрана.", "en": "🪱 Bait chosen."},
    "fire.bait.with": {"ru": "с наживкой «{name}»", "en": "with bait «{name}»"},
    "fire.bait.without": {"ru": "без наживки", "en": "without bait"},
    "fire.alert.no_bait": {"ru": "❌ Нет такой наживки.", "en": "❌ No such bait."},
    "fire.nobait.empty": {
        "ru": "🎣 Без наживки рыба не клюёт — со дна пусто.\nОсталось попыток: {left}.",
        "en": "🎣 Without bait the fish won't bite — nothing from the bottom.\nTries left: {left}.",
    },
    "fire.nobait.lost_item": {
        "ru": "🪝 Что-то зацепилось, но предмет не заведён. Сообщи хранителю.",
        "en": "🪝 Something snagged, but the item isn't set up. Tell the keeper.",
    },
    "fire.nobait.got": {
        "ru": "🪝 Без наживки рыба не клюёт, но со дна поднялось: <b>{name}</b>!\nОсталось попыток: {left}.",
        "en": "🪝 Without bait the fish won't bite, but something came up from the bottom: <b>{name}</b>!\nTries left: {left}.",
    },
    "fire.alert.not_well": {
        "ru": "🎣 Колодец остался позади — удочку можно забросить только в нём.",
        "en": "🎣 You've left the well behind — you can only cast a line from it.",
    },
    "fire.alert.tries_out": {
        "ru": "🎣 Попытки этого визита исчерпаны — иди дальше.",
        "en": "🎣 This visit's tries are used up — move on.",
    },
    "fire.alert.casting": {"ru": "Ты уже закинул удочку — дождись результата!", "en": "You've already cast — wait for the result!"},
    "fire.alert.no_rod": {
        "ru": "❌ Нужна удочка: «Удочка из орешника» из магазина (категория «Рыбалка»).",
        "en": "❌ You need a rod: «Hazel rod» from the shop (Fishing category).",
    },
    "fire.alert.no_ap": {"ru": "❌ Не хватает ОД: нужно {cost}.", "en": "❌ Not enough AP: you need {cost}."},
    "fire.cast.text": {
        "ru": "🎣 Ты забросил удочку {bait}...\nРезультат через {delay} секунд. Наберись терпения!",
        "en": "🎣 You cast your line {bait}...\nResult in {delay} seconds. Be patient!",
    },
    "fire.catch.miss": {
        "ru": "🎣 Поплавок дёрнулся, ты подсекаешь... и вдруг пусто. Сорвалось.\nОсталось попыток: {left}.",
        "en": "🎣 The float jerks, you set the hook... and nothing. It got away.\nTries left: {left}.",
    },
    "fire.catch.lost": {
        "ru": "🐟 Что-то поймал, но предмет потерялся. Сообщи хранителю.",
        "en": "🐟 You caught something, but the item got lost. Tell the keeper.",
    },
    "fire.catch.hit": {"ru": "🎣 Поплавок подпрыгивает — <b>{fish}</b>!", "en": "🎣 The float bobs — <b>{fish}</b>!"},
    "fire.catch.new": {"ru": " (новый вид!)", "en": " (new species!)"},
    "fire.catch.left": {"ru": "\nОсталось попыток: {left}.", "en": "\nTries left: {left}."},
    "fire.ach.fisher": {
        "ru": "\n\n🪣 <b>Мини-ачивка: «Рыбак древних»!</b> Все три праздничные рыбы — твои. Премия — доступна у наград, а в награду — рецепт «Предания предков».",
        "en": "\n\n🪣 <b>Mini achievement: «Angler of the Ancients»!</b> All three festival fish are yours. The bonus is available in rewards, and the prize is the «Ancestors' Lore» recipe.",
    },
    "fire.tree.body": {
        "ru": "Тёплый свет сквозь листву: Древо Огня вспыхивает янтарными жилами и кланяется тебе кроной. Долгое пламя из его коры встаёт тебе в плечи.\n\n🔥 Благословение Круговорота (до конца сессии):\n   • урон +{pct}%\n   • +{regen} HP после каждого твоего удара\n💙 Сейчас: {hp}/{hp_max} HP.",
        "en": "Warm light through the leaves: the Tree of Fire flares with amber veins and bows to you with its crown. A long flame from its bark settles on your shoulders.\n\n🔥 Blessing of the Cycle (until the end of the session):\n   • damage +{pct}%\n   • +{regen} HP after each of your strikes\n💙 Now: {hp}/{hp_max} HP.",
    },
    "fire.tree.title": {"ru": "🌳 ДРЕВО ОГНЯ", "en": "🌳 TREE OF FIRE"},
    "fire.btn.donate": {"ru": "🎁 Пожертвовать Древу", "en": "🎁 Donate to the tree"},
    "fire.donate.head": {"ru": "🌳 <b>Пожертвования Древу Огня</b>", "en": "🌳 <b>Donations to the Tree of Fire</b>"},
    "fire.donate.intro": {
        "ru": "Древо принимает дары один раз — за все три вида получишь талисман памяти.",
        "en": "The tree accepts each gift once — bring all three kinds for a memory talisman.",
    },
    "fire.btn.give": {"ru": "🎁 Сдать «{name}»", "en": "🎁 Give «{name}»"},
    "fire.donate.talisman": {
        "ru": "\n✅ Талисман памяти получен. Больше пожертвовать нельзя.",
        "en": "\n✅ Memory talisman received. No more donations possible.",
    },
    "fire.btn.back": {"ru": "🔙 Назад", "en": "🔙 Back"},
    "fire.btn.back_entry": {"ru": "🔙 Назад ко входу", "en": "🔙 Back to entrance"},
    "fire.alert.tree_behind": {
        "ru": "🌳 Древо осталось позади — жертвовать можно только в его комнате.",
        "en": "🌳 The tree is behind you — you can only donate in its room.",
    },
    "fire.alert.tree_gone": {"ru": "🌳 Древо осталось позади.", "en": "🌳 The tree is behind you."},
    "fire.alert.no_gift": {"ru": "❌ Нет такого дара.", "en": "❌ No such gift."},
    "fire.donate.granted": {
        "ru": "✨ Древо откликнулось: ты получил талисман памяти!",
        "en": "✨ The tree answered: you received a memory talisman!",
    },
    "fire.alert.left": {"ru": "🚪 Ты покинул лабиринт.", "en": "🚪 You left the maze."},
    "fire.left.text": {
        "ru": "🚪 Ты покинул Огненный Лабиринт. Пламя остаётся тёплым.\nДо встречи в следующий заход!",
        "en": "🚪 You left the Fire Maze. The flame stays warm.\nSee you on the next run!",
    },
    "fire.entry.head": {
        "ru": "🪔 <b>Дни Пламенного Круговорота</b>\n\nПеред тобой вход в Лабиринт из снопов сена — жаркое пламя, смех горожан и запах тыквы.\n\n",
        "en": "🪔 <b>Days of the Flaming Cycle</b>\n\nIn front of you is the entrance to a maze of hay bales — hot flames, townsfolk laughing and the smell of pumpkin.\n\n",
    },
    "fire.entry.tourist": {
        "ru": "⛔ В лабиринт вход только для граждан Нордхайма и легионеров. Туристам — только поглядеть со стороны и получить сувенир.",
        "en": "⛔ The maze is open only to citizens of Nordheim and legionnaires. Tourists may only look on and take a souvenir.",
    },
    "fire.entry.info": {
        "ru": "🔑 Вход: <b>{fee} НМ</b>, до {max} заходов в сутки (сегодня: {used}/{max}).\nЛабиринт полон загадок.",
        "en": "🔑 Entry: <b>{fee} NM</b>, up to {max} runs a day (today: {used}/{max}).\nThe maze is full of riddles.",
    },
    "fire.entry.paid": {
        "ru": "🔥 <b>Дни Пламенного Круговорота</b>\nВход оплачен: −{fee} НМ в казну (заход {n}/{max} за сутки).\n\n",
        "en": "🔥 <b>Days of the Flaming Cycle</b>\nEntry paid: −{fee} NM to the treasury (run {n}/{max} today).\n\n",
    },
    "fire.btn.souvenir": {"ru": "🎁 Получить сувенир", "en": "🎁 Get a souvenir"},
    "fire.btn.enter": {"ru": "🔑 Войти — {fee} НМ", "en": "🔑 Enter — {fee} NM"},
    "fire.btn.shop": {"ru": "🛍 Лавка Круговорота", "en": "🛍 Cycle shop"},
    "fire.alert.start": {"ru": "❌ Сначала /start.", "en": "❌ Press /start first."},
    "fire.alert.souvenir_tourist": {
        "ru": "🔑 Сувенир — для гостей праздника.",
        "en": "🔑 The souvenir is for festival guests.",
    },
    "fire.souvenir.fresh": {
        "ru": "\n\n🎁 <b>Сувенир праздника:</b> «Леденец языков пламени» — держи на память о Круговороте!",
        "en": "\n\n🎁 <b>Festival souvenir:</b> «Flame-tongue lollipop» — keep it as a memento of the Cycle!",
    },
    "fire.souvenir.again": {
        "ru": "\n\n🎁 Сувенир праздника ты уже получал — он у тебя (или был).",
        "en": "\n\n🎁 You've already received the festival souvenir.",
    },
    "fire.souvenir.ack_fresh": {"ru": "🎁 Сувенир праздника!", "en": "🎁 Festival souvenir!"},
    "fire.souvenir.ack_again": {"ru": "🪔 Праздник для гостей.", "en": "🪔 Festival for guests."},
    "fire.shop.head": {"ru": "🛍 <b>Лавка Круговорота</b>", "en": "🛍 <b>Cycle shop</b>"},
    "fire.shop.intro": {"ru": "Праздничный сбор на сладости.", "en": "A festival collection for sweets."},
    "fire.shop.row": {
        "ru": "• {cost} → {qty} × {get} (у тебя: {have})",
        "en": "• {cost} → {qty} × {get} (you have: {have})",
    },
    "fire.alert.shop_closed": {"ru": "🛍 Лавка ещё не открыта.", "en": "🛍 The shop isn't open yet."},
    "fire.alert.shop_pilots": {"ru": "⛔ Лавка — для пилотов.", "en": "⛔ The shop is for pilots."},
    "fire.alert.no_exchange": {"ru": "❌ Нет такого обмена.", "en": "❌ No such exchange."},
    "fire.alert.shop_missing": {
        "ru": "⚠️ Товар лавки не заведён. Сообщи хранителю.",
        "en": "⚠️ The shop item isn't set up. Tell the keeper.",
    },
    "fire.alert.need_items": {"ru": "❌ Нужно {qty} × {name}.", "en": "❌ You need {qty} × {name}."},
    "fire.alert.remove_failed": {"ru": "❌ Не удалось списать предметы.", "en": "❌ Couldn't take the items."},
    "fire.shop.done": {"ru": "🛍 Обмен готов!", "en": "🛍 Exchange done!"},
    "fire.shop.got": {"ru": "✅ Получено: {qty} × {name}.", "en": "✅ Received: {qty} × {name}."},
    "fire.alert.go_tourist": {
        "ru": "⛔ Вход только для граждан Нордхайма и легионеров.",
        "en": "⛔ Entry only for citizens of Nordheim and legionnaires.",
    },
    "fire.lab.name": {"ru": "Огненный Лабиринт", "en": "the Fire Labyrinth"},
    "fire.alert.drunk": {
        "ru": "🍺 В таком состоянии в Лабиринт не пускают. Загляни, когда пройдёт опьянение.",
        "en": "🍺 You're not let into the maze in this state. Come back once you've sobered up.",
    },
    "fire.alert.no_money": {"ru": "❌ Вход стоит {fee} НМ — не хватает.", "en": "❌ Entry costs {fee} NM — not enough."},
    "fire.alert.inside": {"ru": "🔥 Ты уже внутри лабиринта.", "en": "🔥 You're already inside the maze."},
    "fire.alert.limit": {
        "ru": "❌ Лимит заходов на сегодня исчерпан: {max} в сутки.",
        "en": "❌ Today's run limit is used up: {max} a day.",
    },
    "fire.alert.paid": {"ru": "🔥 Вход оплачен!", "en": "🔥 Entry paid!"},
    "fire.fx.blind": {"ru": "😵 Ослепление: {n}", "en": "😵 Blind: {n}"},
    "fire.fx.stun": {"ru": "💫 Оглушение: {n}", "en": "💫 Stun: {n}"},
    "fire.fx.slow": {"ru": "🕸 Замедление: {n} х. (-укл, +укл Хуба)", "en": "🕸 Slow: {n} turns (-dodge, +Hub dodge)"},
    "fire.fx.burn": {"ru": "🔥 Поджиг: −{dmg} HP/ход, {rounds} х.", "en": "🔥 Burn: −{dmg} HP/turn, {rounds} turns"},
    "fire.fx.regen": {"ru": "♻ Регенерация: +{ticks} HP (тики)", "en": "♻ Regeneration: +{ticks} HP (ticks)"},
    "fire.fx.burn_tick": {"ru": "🔥 Поджиг: −{dmg} HP ({rounds} х. осталось)", "en": "🔥 Burn: −{dmg} HP ({rounds} turns left)"},
    "fire.fx.none": {"ru": "   — нет", "en": "   — none"},
    "fire.battle.text": {
        "ru": "⚔️ <b>Бой: {name}</b>{boss}\n💚 Враг: {hp}/{hp_max} HP{armor} • 💨 Укл: {dodge}%\n💙 Ты: {my_hp}/{my_max}\n✨ Твои эффекты:\n{fx}\n{log}",
        "en": "⚔️ <b>Fight: {name}</b>{boss}\n💚 Enemy: {hp}/{hp_max} HP{armor} • 💨 Dodge: {dodge}%\n💙 You: {my_hp}/{my_max}\n✨ Your effects:\n{fx}\n{log}",
    },
    "fire.battle.boss": {"ru": " 👑 БОСС", "en": " 👑 BOSS"},
    "fire.battle.armor": {"ru": " • 🛡 Броня: {armor}", "en": " • 🛡 Armor: {armor}"},
    "fire.btn.strike": {"ru": "⚔️ Ударить", "en": "⚔️ Strike"},
    "fire.btn.potion": {"ru": "🧪 {name} (x{qty})", "en": "🧪 {name} (x{qty})"},
    "fire.alert.no_battle": {
        "ru": "❌ Бой не найден — вернись на развилку.",
        "en": "❌ Fight not found — return to the fork.",
    },
    "fire.hit.regen": {"ru": "♻ Регенерация: +{healed} HP", "en": "♻ Regeneration: +{healed} HP"},
    "fire.hit.stun_skip": {"ru": "💫 Оглушение: ты пропускаешь ход!", "en": "💫 Stunned: you skip your turn!"},
    "fire.hit.blind_miss": {"ru": "😵 Ослепление: удар ушёл в пустоту!", "en": "😵 Blind: your strike hits thin air!"},
    "fire.hit.enemy_dodged": {"ru": "💨 Враг уклонился!", "en": "💨 The enemy dodged!"},
    "fire.wdot.bleed": {"ru": "🩸 Кровотечение:", "en": "🩸 Bleeding:"},
    "fire.wdot.burn": {"ru": "🔥 Поджог:", "en": "🔥 Burning:"},
    "fire.wdot.poison": {"ru": "☠️ Отравление:", "en": "☠️ Poison:"},
    "fire.wdot.frost": {"ru": "🧊 Обморожение:", "en": "🧊 Frostbite:"},
    "fire.wdot.line": {
        "ru": "{word} враг получит −{dmg} HP до удара (3 хода)",
        "en": "{word} the enemy takes −{dmg} HP before the strike (3 turns)",
    },
    "fire.hit.crit": {"ru": "💥 Крит!", "en": "💥 Crit!"},
    "fire.bless.boost": {"ru": "🔥 Благословение усилило удар.", "en": "🔥 The blessing empowers your strike."},
    "fire.bless.regen": {"ru": "🌿 Благословение: +{regen} HP", "en": "🌿 Blessing: +{regen} HP"},
    "fire.talisman.regen": {"ru": "🧿 Талисман памяти: +{treg} HP", "en": "🧿 Memory talisman: +{treg} HP"},
    "fire.set.regen": {"ru": "🧥 Праздничный сет: +{regen} HP", "en": "🧥 Festival set: +{regen} HP"},
    "fire.hit.enemy_armor": {"ru": "🛡 Броня врага поглотила удар!", "en": "🛡 The enemy's armor absorbed the strike!"},
    "fire.hit.dealt": {
        "ru": "💥 Ты нанёс {eff} урона (враг {hp}/{hp_max})",
        "en": "💥 You dealt {eff} damage (enemy {hp}/{hp_max})",
    },
    "fire.dot.bleed": {"ru": "🩸 Кровотечение", "en": "🩸 Bleeding"},
    "fire.dot.burn": {"ru": "🔥 Поджиг", "en": "🔥 Burning"},
    "fire.dot.poison": {"ru": "☠️ Отравление", "en": "☠️ Poison"},
    "fire.dot.frost": {"ru": "🧊 Обморожение", "en": "🧊 Frostbite"},
    "fire.dot.generic": {"ru": "DoT", "en": "DoT"},
    "fire.dot.tick": {
        "ru": "{name} добирает врага: −{dmg} HP ({hp}/{hp_max})",
        "en": "{name} hits the enemy: −{dmg} HP ({hp}/{hp_max})",
    },
    "fire.alert.stunned": {
        "ru": "💫 Ты оглушён: тело не слушается. Зелья будут доступны, когда оглушение пройдёт.",
        "en": "💫 You're stunned: your body won't obey. Potions become available when it wears off.",
    },
    "fire.alert.slot_empty": {"ru": "❌ Слот пуст.", "en": "❌ The slot is empty."},
    "fire.alert.not_heal": {"ru": "❌ Это не лечит.", "en": "❌ This doesn't heal."},
    "fire.alert.none_left": {"ru": "❌ Зелий этого вида не осталось.", "en": "❌ No potions of this kind left."},
    "fire.alert.not_taken": {"ru": "❌ Зелья не списалось.", "en": "❌ The potion wasn't used up."},
    "fire.potion.confirm": {
        "ru": "🧪 HP уже полное ({hp}/{hp_max}). Точно применить «{name}»? Расходник будет потрачен.",
        "en": "🧪 HP is already full ({hp}/{hp_max}). Use «{name}» anyway? It will be used up.",
    },
    "fire.btn.yes": {"ru": "✅ Да, применить", "en": "✅ Yes, use it"},
    "fire.btn.no": {"ru": "❌ Нет", "en": "❌ No"},
    "fire.potion.bonus": {"ru": " (+{pct}% от экипа и мастерства)", "en": " (+{pct}% from gear and skill)"},
    "fire.potion.log": {
        "ru": "🧪 «{name}» (+{heal} HP)\n💙 Ты восстановил: ×{hp}/{hp_max}{bonus}",
        "en": "🧪 «{name}» (+{heal} HP)\n💙 You restored: ×{hp}/{hp_max}{bonus}",
    },
    "fire.potion.regen": {
        "ru": "\n♻ Регенерация: +{ticks} HP на {turns} ходов",
        "en": "\n♻ Regeneration: +{ticks} HP over {turns} turns",
    },
    "fire.potion.dodge": {"ru": "\n🪁 Уворот +{pct}% на сутки!", "en": "\n🪁 Dodge +{pct}% for a day!"},
    "fire.potion.dodge_active": {
        "ru": "\n🪁 Баф уворота +{pct}% уже активен — не продлевается.",
        "en": "\n🪁 The +{pct}% dodge buff is already active — it doesn't extend.",
    },
    "fire.turn.dodged": {"ru": "💨 Ты увернулся от удара врага!", "en": "💨 You dodged the enemy's strike!"},
    "fire.turn.pierce": {"ru": "🗡 Враг пробивает броню! Удар на {dmg} урона", "en": "🗡 The enemy pierces your armor! Strike for {dmg} damage"},
    "fire.turn.blocked": {
        "ru": "⚔️ Враг бьёт на {enemy} — 🛡 броня поглотила {blocked}, −{dmg} HP",
        "en": "⚔️ The enemy strikes for {enemy} — 🛡 armor absorbed {blocked}, −{dmg} HP",
    },
    "fire.turn.hit": {"ru": "⚔️ Враг бьёт на {dmg} урона", "en": "⚔️ The enemy strikes for {dmg} damage"},
    "fire.turn.absorbed": {
        "ru": "⚔️ Враг бьёт на {enemy} — 🛡 броня поглотила удар полностью!",
        "en": "⚔️ The enemy strikes for {enemy} — 🛡 armor absorbed the whole blow!",
    },
    "fire.fx_end.scarecrow": {"ru": "\n🌾 Сено в лицо — ты ослеплён!", "en": "\n🌾 Hay in your face — you're blinded!"},
    "fire.fx_end.crow": {"ru": "\n🐦 Ворон ослепил тебя!", "en": "\n🐦 The crow blinded you!"},
    "fire.fx_end.apple": {"ru": "\n🍎 Спелое яблоко — ты оглушён!", "en": "\n🍎 A ripe apple — you're stunned!"},
    "fire.fx_end.hub": {
        "ru": "\n🕸 Хуб опутывает паутиной: замедление (-укл, +укл Хуба)!",
        "en": "\n🕸 The Hub wraps you in webs: slowed (-dodge, +Hub dodge)!",
    },
    "fire.fx_end.boss": {
        "ru": "\n🔥 Мистер Тыква поджигает: −2 HP/ход на 3 хода!",
        "en": "\n🔥 Mr. Pumpkin sets you alight: −2 HP/turn for 3 turns!",
    },
    "fire.alert.won": {"ru": "💀 Враг повержен!", "en": "💀 The enemy is down!"},
    "fire.enemy.down": {"ru": "💀 <b>{name} повержен!</b>{loot}\n\n", "en": "💀 <b>{name} is down!</b>{loot}\n\n"},
    "fire.loot.head": {"ru": "\n\n🎉 <b>Добыча:</b>\n", "en": "\n\n🎉 <b>Loot:</b>\n"},
    "fire.died.text": {
        "ru": "💀 <b>Ты пал в Огненном Лабиринте.</b>\nПламя погасило твою искру — но Круговорот живуч, и попытка ценна. Заходы за сутки можно продолжать за НМ.",
        "en": "💀 <b>You fell in the Fire Maze.</b>\nThe flame snuffed out your spark — but the Cycle endures, and the attempt was worth it. You can keep running the maze for NM today.",
    },
    "fire.alert.died": {"ru": "💀 Ты пал в Огненном Лабиринте!", "en": "💀 You fell in the Fire Maze!"},
    # Подземное водохранилище: моллюск и меню (bot/handlers/dungeon.py).
    "mollusk.screen": {
        "ru": "{prefix}🦪 {name_up}\n\nВместо рыбы на крючке — раковина. Она вся в бугорках, панцирь хрустит от напряжения — и моллюск бросается на снасть!\n\n🦪 {name}  HP {ebar}\n🧑 Ты          HP {pbar}{effects}\n\nХод {round}. Ударь моллюска или сними снасть.",
        "en": "{prefix}🦪 {name_up}\n\nInstead of a fish there's a shell on the hook. It's all bumps, its plates crack under strain — and the mollusk lunges at your line!\n\n🦪 {name}  HP {ebar}\n🧑 You         HP {pbar}{effects}\n\nTurn {round}. Strike the mollusk or cut the line.",
    },
    "mollusk.default_name": {"ru": "Мутировавший моллюск", "en": "Mutated mollusk"},
    "mollusk.default_short": {"ru": "Моллюск", "en": "Mollusk"},
    "mollusk.loot.empty": {"ru": "Добыча не досталась: моллюск оказался пустым.", "en": "No loot: the mollusk turned out empty."},
    "mollusk.loot.sell": {"ru": " — продать за {price} {money}", "en": " — sells for {price} {money}"},
    "mollusk.loot.lost": {"ru": "Добыча потерялась — предмет не найден. Сообщи хранителю.", "en": "The loot got lost — item not found. Tell the keeper."},
    "mollusk.loot.rare": {"ru": "\n\n✨ Редчайшая находка!", "en": "\n\n✨ A rarest find!"},
    "mollusk.loot.got": {
        "ru": "Из раковины ты вытащил:\n{items}\n\nВсё в инвентаре.{rare}",
        "en": "From the shell you pulled out:\n{items}\n\nAll in your inventory.{rare}",
    },
    "mollusk.alert.stale": {"ru": "⏳ Это окно устарело.", "en": "⏳ This window is out of date."},
    "mollusk.alert.not_here": {"ru": "❌ Ты больше не в водохранилище.", "en": "❌ You're no longer in the reservoir."},
    "mollusk.defeat.dot": {
        "ru": "🦪 БОЙ С МОЛЮСКОМ\n\n{dot}Ты срываешься с крючка.\n\nПока ты выбирался из воды, снасть потерялась. Плата за бессмысленный риск: −{removed} ОД.",
        "en": "🦪 FIGHT WITH THE MOLLUSK\n\n{dot}You slip off the hook.\n\nWhile you climbed out of the water, the tackle was lost. The price of a pointless risk: −{removed} AP.",
    },
    "mollusk.win": {
        "ru": "🦪 БОЙ С МОЛЮСКОМ\n\n{pre}Панцирь хрустнул и раскрылся — в тёмной воде осталось только сияние.\n\n{loot}",
        "en": "🦪 FIGHT WITH THE MOLLUSK\n\n{pre}The shell cracks open — only a glow is left in the dark water.\n\n{loot}",
    },
    "mollusk.hit.miss": {
        "ru": "Ты ударил по панцирю — раковина скользнула, моллюск ушёл в глубину.\n\n",
        "en": "You hit the shell — it slides off, and the mollusk sinks into the depths.\n\n",
    },
    "mollusk.hit.armor": {"ru": "🛡️ Панцирь поглотил {amount}. ", "en": "🛡️ The shell absorbed {amount}. "},
    "mollusk.hit.crit": {"ru": "💥 crit! ", "en": "💥 crit! "},
    "mollusk.hit.hit": {
        "ru": "Ты сжимаешь раковину: −{dmg} HP по моллюску! {extra}\n\n",
        "en": "You squeeze the shell: −{dmg} HP to the mollusk! {extra}\n\n",
    },
    "mollusk.counter.dodged": {
        "ru": "💨 Ты уклонился от щупальца! (−0 HP)\n\n",
        "en": "💨 You dodge the tentacle! (−0 HP)\n\n",
    },
    "mollusk.counter.hit": {
        "ru": "Молюск впивается щупальцем: −{dmg} HP. {extra}\n\n",
        "en": "The mollusk clamps on with a tentacle: −{dmg} HP. {extra}\n\n",
    },
    "mollusk.counter.armor": {"ru": "🛡️ Броня поглотила {amount}. ", "en": "🛡️ Armor absorbed {amount}. "},
    "mollusk.defeat.counter": {
        "ru": "🦪 БОЙ С МОЛЮСКОМ\n\n{pre}{counter}Ты срываешься с крючка.\n\nПока ты выбирался из воды, снасть потерялась. Плата за бессмысленный риск: −{removed} ОД.",
        "en": "🦪 FIGHT WITH THE MOLLUSK\n\n{pre}{counter}You slip off the hook.\n\nWhile you climbed out of the water, the tackle was lost. The price of a pointless risk: −{removed} AP.",
    },
    "mollusk.fled": {
        "ru": "🎣 РЫБАЛКА\n\n🏃 Ты выдернул снасть и отчалил от раковины. Моллюск остался на дне — и немного обиделся.",
        "en": "🎣 FISHING\n\n🏃 You yanked the line and pulled away from the shell. The mollusk stayed on the bottom — and is a bit offended.",
    },
    "resv.btn.fish_here": {"ru": "🎣 Порыбачить в водохранилище", "en": "🎣 Fish in the reservoir"},
    "resv.btn.deeper": {"ru": "⚔️ Продолжить вглубь (Этаж 2)", "en": "⚔️ Go deeper (Floor 2)"},
    "resv.btn.exit": {"ru": "🚪 Выйти из подземелья", "en": "🚪 Leave the dungeon"},
    "resv.btn.cast": {"ru": "🎣 Забросить удочку (−{ap} ОД)", "en": "🎣 Cast the rod (−{ap} AP)"},
    "resv.btn.bait": {"ru": "🪱 Наживка", "en": "🪱 Bait"},
    "resv.btn.gear": {"ru": "🎒 Снаряжение", "en": "🎒 Gear"},
    "resv.bait.none": {"ru": "🚫 Без наживки", "en": "🚫 No bait"},
    "resv.btn.back_resv": {"ru": "🔙 В водохранилище", "en": "🔙 Back to the reservoir"},
    "resv.btn.again": {"ru": "🎣 Ещё раз", "en": "🎣 Again"},
    "resv.btn.recover": {"ru": "🔄 Проверить крючок", "en": "🔄 Check the hook"},
    "resv.captain.text": {
        "ru": "🏆 КРЫСИНЫЙ КАПИТАН ПОВЕРЖЁН!\n💀 «Генерал» в кастрюлевом шлеме с жалким писком отползает в темноту, и на этаже становится тихо.\n\nВпереди развилка:\n🎣 Боковое ответвление ведёт к подземному водохранилищу — там слышен плеск невидимой рыбы. Говорят, в тёмной воде водится рыба, которой больше нигде нет.\n⚔️ Вниз уходит ход в сердце подвала, где ждёт сам Король крыс.\n",
        "en": "🏆 THE RAT CAPTAIN IS DOWN!\n💀 The «General» in his pot helmet crawls into the dark with a pitiful squeal, and the floor goes quiet.\n\nAhead, a fork:\n🎣 A side branch leads to the underground reservoir — an unseen fish splashes there. They say the dark water holds a fish found nowhere else.\n⚔️ A passage leads down to the heart of the cellar, where the Rat King himself waits.\n",
    },
    "resv.captain.loot": {
        "ru": "\n💰 В лут с 1-го этажа накоплено: {nm} НМ (заберёшь при выходе).",
        "en": "\n💰 Loot from floor 1 collected so far: {nm} NM (you'll take it on the way out).",
    },
    "resv.captain.tail": {
        "ru": "\n\nМожно порыбачить, а потом продолжить путь на 2-й этаж.",
        "en": "\n\nYou can fish first, then continue to floor 2.",
    },
    "resv.menu.intro": {
        "ru": "🌊 ПОДЗЕМНОЕ ВОДОХРАНИЛИЩЕ\n\nТёмная вода мерцает холодным светом. Тишина такая, что слышно собственные шаги. Иногда по воде пробегает рябь — там кто-то есть, и рыба тут непугливая.\n\n🐟 В глубине водится редкий улов, которого больше нигде не найти. Что именно попадётся на крючок — заранее не скажешь.\n",
        "en": "🌊 UNDERGROUND RESERVOIR\n\nThe dark water glimmers with cold light. The silence is so deep you hear your own steps. Now and then a ripple runs across the water — something is there, and the fish here aren't shy.\n\n🐟 Rare catches live in the depths, found nowhere else. You can't tell in advance what will bite.\n",
    },
    "resv.menu.rod": {
        "ru": "\n🎣 Удочка: {name} (ранг {rank}, +{bonus}%)\n🪱 Наживка: {bait}\n",
        "en": "\n🎣 Rod: {name} (tier {rank}, +{bonus}%)\n🪱 Bait: {bait}\n",
    },
    "resv.menu.chance": {"ru": "⚡ Шанс улова: {chance}%\n", "en": "⚡ Catch chance: {chance}%\n"},
    "resv.menu.nobait": {
        "ru": "⚡ Без наживки рыба НЕ клюёт: со дна только мусор {junk}.\n",
        "en": "⚡ Without bait the fish WON'T bite: the bottom only gives junk {junk}.\n",
    },
    "resv.menu.no_rod": {
        "ru": "\n🎣 Удочка: нет — купи «Удочка из орешника» (магазин → Рыбалка)\n",
        "en": "\n🎣 Rod: none — buy a «Hazel rod» (Shop → Fishing)\n",
    },
    "resv.ap": {"ru": "\n⚡ ОД: {ap}/{ap_max}", "en": "\n⚡ AP: {ap}/{ap_max}"},
    "resv.ap_short": {"ru": " — не хватит на заброс ({cost} ОД)", "en": " — not enough for a cast ({cost} AP)"},
    "resv.catch.head": {"ru": "\n\n🎒 Поймано тут (Улов):\n", "en": "\n\n🎒 Caught here (catch):\n"},
    "resv.menu.safe": {
        "ru": "\n\nЗдесь можно спокойно поменять слоты расходников — боя в этом зале нет.",
        "en": "\n\nYou can safely swap your consumable slots here — there's no fight in this hall.",
    },
    "resv.alert.wait": {"ru": "⏳ Сначала дождись улова из водохранилища!", "en": "⏳ Wait for your catch from the reservoir first!"},
    # Подземное водохранилище: наживка, заброс, снаряжение, выход (bot/handlers/dungeon.py).
    "resv.alert.stale_btn": {"ru": "⚠️ Это устаревшая кнопка.", "en": "⚠️ This button is out of date."},
    "resv.msg.not_here": {"ru": "❌ Ты больше не в водохранилище.", "en": "❌ You're no longer in the reservoir."},
    "dungeon.msg.not_found": {"ru": "❌ Подземелье не найдено.", "en": "❌ Dungeon not found."},
    "resv.bait.screen": {
        "ru": "🪱 НАЖИВКА (ВОДОХРАНИЛИЩЕ)\n\nСейчас: {selected}\nНаживка расходуется при каждом забросе.\n«Авто»: сначала черви, затем лапка, затем комбинированная.\n\n⚠️ Без наживки рыба не клюёт: со дна только мусор {junk}.",
        "en": "🪱 BAIT (RESERVOIR)\n\nNow: {selected}\nBait is used up with every cast.\n«Auto»: worms first, then spider leg, then combined bait.\n\n⚠️ Without bait the fish won't bite: the bottom only gives junk {junk}.",
    },
    "resv.bait.none_plain": {"ru": "Без наживки", "en": "No bait"},
    "resv.bait.auto_plain": {"ru": "Авто (что есть)", "en": "Auto (whatever you have)"},
    "resv.bait.with": {"ru": " с наживкой «{name}»", "en": " with bait «{name}»"},
    "resv.bait.without": {"ru": " без наживки", "en": " without bait"},
    "resv.alert.busy": {"ru": "🎣 Ты уже ждёшь улов — дождись результата!", "en": "🎣 You're already waiting for a catch — wait for the result!"},
    "resv.msg.no_rod": {
        "ru": "❌ У тебя нет удочки. Купи «Удочка из орешника» в магазине (категория «Рыбалка»).",
        "en": "❌ You have no rod. Buy a «Hazel rod» in the shop (Fishing category).",
    },
    "resv.msg.no_ap": {
        "ru": "❌ Не хватает ОД: нужно {cost}, у тебя {ap}.\n⚡ ОД восстанавливаются раз в сутки.",
        "en": "❌ Not enough AP: you need {cost}, you have {ap}.\n⚡ AP comes back once a day.",
    },
    "resv.msg.ap_fail": {"ru": "❌ Не удалось списать ОД.", "en": "❌ Couldn't spend AP."},
    "resv.cast.wait": {
        "ru": "🎣 Ты забрасываешь удочку{bait} в тёмную воду подземного водохранилища...\nПоплавок замер неподвижно. Ждёшь...",
        "en": "🎣 You cast your line{bait} into the dark water of the underground reservoir...\nThe float hangs still. You wait...",
    },
    "resv.cast.lost": {
        "ru": "🌊 Вода в водохранилище снова гладкая…\n\nЗаброс прервался (подземелье закрылось или бот перезапускался). Вернись в водохранилище и попробуй снова.",
        "en": "🌊 The reservoir water is smooth again…\n\nThe cast was interrupted (the dungeon closed or the bot restarted). Return to the reservoir and try again.",
    },
    "resv.ap_next_short": {"ru": " — на следующий заброс не хватит ({cost} ОД)", "en": " — not enough for the next cast ({cost} AP)"},
    "resv.ap_next_ok": {"ru": " — можно забрасывать", "en": " — you can cast again"},
    "resv.catch.error": {"ru": "❌ Ошибка: рыба не определена.", "en": "❌ Error: fish not identified."},
    "resv.catch.glow": {
        "ru": "\n✨ СВЕТЯЩАЯСЯ ФОРЕЛЬ! Секретный улов, о котором шепчутся в Нордхайме!",
        "en": "\n✨ GLOWING TROUT! A secret catch the whispers in Nordheim talk about!",
    },
    "resv.catch.eel": {"ru": "\n🐡 Искрящийся угорь! Редкий улов.", "en": "\n🐡 A sparkling eel! A rare catch."},
    "resv.catch.catfish": {"ru": "\n🐟 Мерцающий сом. Обычный, но вкусный.", "en": "\n🐟 A shimmering catfish. Common, but tasty."},
    "resv.catch.hit": {
        "ru": "🎣 ПОКЛЁВКА!\n{emoji} Ты поймал: «{fish}»!\n{name_line}\n\n🎒 Рыба в инвентаре. Сырая рыба портится через 4 дня.\nСкупщику: {sell} {money} за штуку.",
        "en": "🎣 BITE!\n{emoji} You caught: «{fish}»!\n{name_line}\n\n🎒 The fish is in your inventory. Raw fish spoils in 4 days.\nTo the buyer: {sell} {money} each.",
    },
    "resv.seaweed.hit": {
        "ru": "🎣 РЫБАЛКА\n\nПоплавок дёрнулся, ты подсекаешь... и вдруг пусто.\nЗато на крючке что-то зацепилось: «Кусочек водорослей»!\n\n🎒 Улов записан в «Улов».",
        "en": "🎣 FISHING\n\nThe float jerks, you set the hook... and nothing. But something snagged: «Piece of seaweed»!\n\n🎒 The catch is logged in «Catch».",
    },
    "resv.catch.miss": {
        "ru": "🎣 РЫБАЛКА\n\nПоплавок дёрнулся, ты подсекаешь... и вдруг пусто.\nСорвалось. Но рыба никуда не денется — пробуй ещё!",
        "en": "🎣 FISHING\n\nThe float jerks, you set the hook... and nothing.\nIt got away. But the fish aren't going anywhere — try again!",
    },
    "resv.junk.sell": {"ru": "\nПродать можно за {price} {money}.", "en": "\nCan be sold for {price} {money}."},
    "resv.junk.hit": {
        "ru": "🎣 РЫБАЛКА\n\nПоплавок дёрнулся, ты подсекаешь...\nИз тёмной воды появляется: «{junk}»!\n\n🎒 Улов записан в «Улов».{sell_line}",
        "en": "🎣 FISHING\n\nThe float jerks, you set the hook...\nFrom the dark water comes: «{junk}»!\n\n🎒 The catch is logged in «Catch».{sell_line}",
    },
    "resv.junk.lost": {
        "ru": "🎣 Рыбалка\n\n👢 Что-то выловил, но предмет потерялся. Сообщи хранителю.",
        "en": "🎣 Fishing\n\n👢 You caught something, but the item got lost. Tell the keeper.",
    },
    "resv.junk.none": {
        "ru": "🎣 РЫБАЛКА\n\nПоплавок даже не дрогнул. Без наживки рыба не клюёт — с дна достаётся только мусор. Попробуй с наживкой!",
        "en": "🎣 FISHING\n\nThe float doesn't even twitch. Without bait the fish don't bite — only junk comes off the bottom. Try with bait!",
    },
    "resv.recover.no_run": {
        "ru": "❌ Активное подземелье не найдено — забег закрыт.\nВернись к списку контрактов и начни новый.",
        "en": "❌ No active dungeon — the run is closed.\nReturn to the contract list and start a new one.",
    },
    "resv.alert.pending": {"ru": "🎣 Результат ещё в пути — подожди пару секунд.", "en": "🎣 The result is still on its way — wait a couple of seconds."},
    "resv.recover.gone": {
        "ru": "❌ Ты уже не в водохранилище.\nПродолжи путь кнопкой «🏃 Продолжить путь» в окне подземелья.",
        "en": "❌ You're no longer in the reservoir.\nContinue with the «🏃 Keep going» button in the dungeon window.",
    },
    "resv.deeper.bottom": {"ru": "⚠️ Ты уже на самом нижнем этаже.", "en": "⚠️ You're already on the lowest floor."},
    "resv.deeper.stairs": {
        "ru": "⬇️ Ты спускаешься по скрипучей лестнице во мрак. Здесь пахнет сыростью, плесенью и старой королевской гордостью.\n🏰 ЭТАЖ 2 | ЛОГОВО КОРОЛЯ КРЫС",
        "en": "⬇️ You creep down a creaking staircase into the dark. It smells of damp, mould and old royal pride.\n🏰 FLOOR 2 | THE RAT KING'S LAIR",
    },
    "resv.eq.head": {"ru": "🎒 СНАРЯЖЕНИЕ (водохранилище)", "en": "🎒 GEAR (reservoir)"},
    "resv.eq.intro": {
        "ru": "Здесь нет врагов — можно спокойно сменить расходники в активных слотах.",
        "en": "There are no enemies here — you can calmly swap consumables in your active slots.",
    },
    "resv.eq.slot1": {"ru": "🔄 Слот 1", "en": "🔄 Slot 1"},
    "resv.eq.slot2": {"ru": "🔄 Слот 2", "en": "🔄 Slot 2"},
    "resv.eq.back": {"ru": "🔙 К водохранилищу", "en": "🔙 Back to the reservoir"},
    "resv.eq.back_gear": {"ru": "🔙 К снаряжению", "en": "🔙 Back to gear"},
    "resv.eqslot.head": {"ru": "🎒 СНАРЯЖЕНИЕ → {slot}\n\n", "en": "🎒 GEAR → {slot}\n\n"},
    "resv.eqslot.set": {"ru": "Поставлено: {name}\n", "en": "Equipped: {name}\n"},
    "resv.eqslot.empty": {"ru": "Слот пуст.\n", "en": "The slot is empty.\n"},
    "resv.eqslot.fits": {"ru": "\nПодходит из инвентаря:", "en": "\nFits from your inventory:"},
    "resv.eqslot.none": {"ru": "\nВ инвентаре нет подходящих расходников.", "en": "\nNo suitable consumables in your inventory."},
    "resv.eqslot.clear": {"ru": "✖️ Снять из слота", "en": "✖️ Remove from slot"},
    "resv.eqset.no_item": {"ru": "❌ Предмет не найден.", "en": "❌ Item not found."},
    "resv.eqset.done": {
        "ru": "⚗️ {name} поставлен в активный слот.\nИспользуется в бою подземелья кнопкой слота.",
        "en": "⚗️ {name} is in the active slot.\nUse it in dungeon fights with the slot button.",
    },
    "resv.eqclear.done": {"ru": "✖️ {name} снят из активного слота.", "en": "✖️ {name} removed from the active slot."},
    "resv.eqclear.item": {"ru": "Предмет", "en": "Item"},
    "dungeon.exit.confirm": {
        "ru": "🚪 ПОКИНУТЬ ПОДЗЕМЕЛЬЕ?\n\nТы уверен, что хочешь покинуть подземелье?\n\n📦 Ты выносишь:\n{loot}\n\nВернуться в забег с этого момента будет нельзя.",
        "en": "🚪 LEAVE THE DUNGEON?\n\nAre you sure you want to leave the dungeon?\n\n📦 You take out:\n{loot}\n\nYou won't be able to return to this run from this point.",
    },
    "dungeon.exit.boss": {
        "ru": "⚠️ Идёт бой с боссом! Убежать нельзя — это решающий бой.\nПродолжай бой кнопками последнего сообщения.",
        "en": "⚠️ The boss fight is on! You can't run — this is the decisive battle.\nKeep fighting with the buttons of the last message.",
    },
    "dungeon.exit.nothing": {"ru": "Ничего.", "en": "Nothing."},
    "dungeon.exit.nm": {"ru": "💰 {nm} {unit}", "en": "💰 {nm} {unit}"},
    "dungeon.loot.line": {"ru": "🎁 {name} ×{qty}", "en": "🎁 {name} ×{qty}"},
    "dungeon.left.note": {
        "ru": "⚙️ Ты вышел из подземелья — забег завершён. Вынесено:\n{loot}",
        "en": "⚙️ You left the dungeon — the run is over. Taken out:\n{loot}",
    },
    "dungeon.left.none": {
        "ru": "⚙️ Ты вышел из подземелья — забег завершён.",
        "en": "⚙️ You left the dungeon — the run is over.",
    },
    "inv.use.ingredient_refused": {
        "ru": "«{name}» — ингредиент, применять напрямую нельзя. Добавь его в рецепт на кухне.",
        "en": "«{name}» is an ingredient and can't be used on its own. Add it to a recipe in the kitchen.",
    },
    "inv.use.inert_refused": {
        "ru": "«{name}» не даёт никакого эффекта, использовать его нельзя.",
        "en": "«{name}» has no effect, so it can't be used.",
    },
    "dungeon.exit.yes": {"ru": "✅ Да, выйти", "en": "✅ Yes, leave"},
    "dungeon.exit.no": {"ru": "↩️ Нет, остаться", "en": "↩️ No, stay"},
    # Подземелье: кнопки боя, доска контрактов, карточка и вход (bot/handlers/dungeon.py).
    "dungeon.btn.continue": {"ru": "🏃 Продолжить путь", "en": "🏃 Keep going"},
    "dungeon.btn.attack": {"ru": "🗡️ Атаковать", "en": "🗡️ Attack"},
    "dungeon.btn.escape": {"ru": "🏃 Попытаться убежать", "en": "🏃 Try to escape"},
    "dungeon.slot.smoke": {"ru": "💨 Дымовая шашка{suffix}", "en": "💨 Smoke bomb{suffix}"},
    "dungeon.slot.antidote": {"ru": "⚗️ Антидот{suffix}", "en": "⚗️ Antidote{suffix}"},
    "dungeon.slot.frost": {"ru": "🧊 {name}{suffix}", "en": "🧊 {name}{suffix}"},
    "dungeon.slot.heal": {"ru": "💊 {name}{suffix}", "en": "💊 {name}{suffix}"},
    "dungeon.slot.other": {"ru": "🧪 {name}{suffix}", "en": "🧪 {name}{suffix}"},
    "dungeon.btn.contracts": {"ru": "🏰 К списку контрактов", "en": "🏰 To the contract list"},
    "dungeon.btn.city": {"ru": "🏠 В меню города", "en": "🏠 To the city menu"},
    "dungeon.btn.back_list": {"ru": "↩️ К списку контрактов", "en": "↩️ To the contract list"},
    "dungeon.msg.no_contracts": {"ru": "❌ Контрактов пока нет.", "en": "❌ No contracts yet."},
    "dungeon.board.head": {
        "ru": "📜 ДОСКА КОНТРАКТОВ ОТ ШТАБА ВС\n\nШтаб вывешивает контракты на зачистку подземелий. Выбери контракт, чтобы посмотреть условия.\n\n",
        "en": "📜 CONTRACT BOARD FROM THE HQ\n\nHQ posts contracts to clear the dungeons. Pick a contract to see its terms.\n\n",
    },
    "dungeon.board.item": {
        "ru": "{i}. ⚔️ {name}\n    Этажей: {floors}, комнат/этаж: {rooms}\n",
        "en": "{i}. ⚔️ {name}\n    Floors: {floors}, rooms/floor: {rooms}\n",
    },
    "dungeon.board.btn": {"ru": "📜 {name} — условия контракта", "en": "📜 {name} — contract terms"},
    "dungeon.board.foot": {
        "ru": "\n🎫 Контрактов на зачистку: {contracts}\n(покупаются в магазине, доступно Ветеранам).\nВход по контракту списывает его и 30 ⚡ ОД.",
        "en": "\n🎫 Clearance contracts: {contracts}\n(bought in the shop, available to Veterans).\nEntering on a contract uses one contract and 30 ⚡ AP.",
    },
    "dungeon.msg.contract_missing": {"ru": "❌ Контракт не найден.", "en": "❌ Contract not found."},
    "dungeon.card.text": {
        "ru": "📜 КОНТРАКТ ОТ ШТАБА ВС\n\n⚔️ {name}\n{desc}\n\n🏚 Этажей: {floors} (комнат/этаж: {rooms})\n☠ Сложность: {stars}\n💰 Награда за зачистку: до {reward} НМ с врагов\n\n🎫 Стоимость входа:\n   • 1 «Контракт на зачистку» (у тебя: {contracts})\n   • 30 ⚡ ОД (у тебя: {ap})\n\nРесурсы списываются сразу при входе, даже если ты выйдешь из подземелья.",
        "en": "📜 CONTRACT FROM THE HQ\n\n⚔️ {name}\n{desc}\n\n🏚 Floors: {floors} (rooms/floor: {rooms})\n☠ Difficulty: {stars}\n💰 Clearance reward: up to {reward} NM from enemies\n\n🎫 Entry cost:\n   • 1 «Clearance contract» (you have: {contracts})\n   • 30 ⚡ AP (you have: {ap})\n\nResources are spent at entry, even if you leave the dungeon.",
    },
    "dungeon.btn.enter_contract": {"ru": "🎫 Войти (1 контракт)", "en": "🎫 Enter (1 contract)"},
    "dungeon.msg.no_contract_full": {
        "ru": "❌ У тебя нет «Контракта на зачистку».\n\nКупи его в магазине (Особое) — доступно Ветеранам. Контракт даёт право на один вход.",
        "en": "❌ You have no «Clearance contract».\n\nBuy one in the shop (Special) — available to Veterans. A contract allows one entry.",
    },
    "dungeon.msg.ap_short_enter": {
        "ru": "❌ Недостаточно очков действий для входа.\nНужно 30 AP за попытку, у тебя {ap} AP.\n\n⚡ Очки действий восстанавливаются раз в сутки.",
        "en": "❌ Not enough action points to enter.\nYou need 30 AP per attempt, you have {ap} AP.\n\n⚡ Action points come back once a day.",
    },
    "dungeon.enter.confirm": {
        "ru": "⚠️ ПО КОНТРАКТУ «{name}» БУДУТ СПИСАНЫ:\n\n🎫 1 «Контракт на зачистку» (у тебя: {contracts})\n⚡ 30 очков действий (у тебя: {ap})\n\nЭти ресурсы потратятся сразу, даже если ты выйдешь из подземелья. Продолжить?",
        "en": "⚠️ UNDER CONTRACT «{name}» THE FOLLOWING WILL BE SPENT:\n\n🎫 1 «Clearance contract» (you have: {contracts})\n⚡ 30 action points (you have: {ap})\n\nThese resources are spent right away, even if you leave the dungeon. Continue?",
    },
    "dungeon.btn.yes_enter": {"ru": "✅ Да, войти", "en": "✅ Yes, enter"},
    "dungeon.btn.cancel": {"ru": "↩️ Отмена", "en": "↩️ Cancel"},
    "dungeon.msg.no_contract": {"ru": "❌ У тебя нет «Контракта на зачистку».", "en": "❌ You have no «Clearance contract»."},
    "dungeon.msg.ap_short": {
        "ru": "❌ Недостаточно очков действий. Нужно 30 AP, у тебя {ap} AP.",
        "en": "❌ Not enough action points. You need 30 AP, you have {ap} AP.",
    },
    "dungeon.msg.contract_fail": {"ru": "❌ Не удалось списать контракт.", "en": "❌ Couldn't spend the contract."},
    "dungeon.msg.ap_fail": {"ru": "❌ Не удалось списать очки действий.", "en": "❌ Couldn't spend action points."},
    "dungeon.enter.done": {
        "ru": "🎫 Контракт использован! ⚡ −30 AP за вход\n🏰 {name}\nЭтаж 1 | Комната 0/{rooms}\n❤️ {bar}\n\nТы входишь в подземелье...",
        "en": "🎫 Contract used! ⚡ −30 AP for entry\n🏰 {name}\nFloor 1 | Room 0/{rooms}\n❤️ {bar}\n\nYou enter the dungeon...",
    },
    # Подземелье: экраны комнат, победы, устаревших кнопок (bot/handlers/dungeon.py).
    "dungeon.room.heal": {"ru": "💊 Лекарства: {uses} применений (×{mult})\n", "en": "💊 Medicine: {uses} uses (×{mult})\n"},
    "dungeon.room.header": {"ru": "Этаж {floor} | Комната {room}/{total}", "en": "Floor {floor} | Room {room}/{total}"},
    "dungeon.room.enemy": {
        "ru": "🏰 {name}\n{header}\n❤️ {hp}\n{status}⚠️ Ты входишь в комнату и видишь врага!\n👾 {enemy} (HP: {ehp}, АТК: {atk}, УКЛ: {dodge}%)\n\n{desc}\nЧто делаешь?",
        "en": "🏰 {name}\n{header}\n❤️ {hp}\n{status}⚠️ You enter the room and see an enemy!\n👾 {enemy} (HP: {ehp}, ATK: {atk}, DODGE: {dodge}%)\n\n{desc}\nWhat do you do?",
    },
    "dungeon.room.resource": {
        "ru": "🏰 {name}\n{header}\n❤️ {hp}\n{status}📦 Ты нашёл хранилище с припасами!\n+{nm} Нордмарок (заберёшь при выходе)\n\nНажми «Продолжить путь» чтобы идти дальше.",
        "en": "🏰 {name}\n{header}\n❤️ {hp}\n{status}📦 You found a supply cache!\n+{nm} Nordmarks (you'll take them on the way out)\n\nPress «Keep going» to move on.",
    },
    "dungeon.room.empty": {
        "ru": "🏰 {name}\n{header}\n❤️ {hp}\n{status}🪨 Комната пуста. Здесь ничего нет.\n\nНажми «Продолжить путь» чтобы идти дальше.",
        "en": "🏰 {name}\n{header}\n❤️ {hp}\n{status}🪨 The room is empty. There's nothing here.\n\nPress «Keep going» to move on.",
    },
    "dungeon.boss.won": {
        "ru": "🏆 БОСС ПОБЕЖДЁН!\n💀 {enemy} повержен!\n\n🎉 Поздравляем! Ты прошёл подземелье до конца!\n\n📦 Ты выносишь из подземелья:\n",
        "en": "🏆 BOSS DEFEATED!\n💀 {enemy} is down!\n\n🎉 Congratulations! You cleared the dungeon to the end!\n\n📦 You take out of the dungeon:\n",
    },
    "dungeon.boss.empty": {"ru": "… пусто.", "en": "… nothing."},
    "dungeon.enemy.down": {"ru": "🏆 {name} повержен!\n", "en": "🏆 {name} is down!\n"},
    "dungeon.room.loot_head": {"ru": "\n🎁 Лут:\n", "en": "\n🎁 Loot:\n"},
    "dungeon.room.next_hint": {"ru": "Нажми «Продолжить путь» чтобы идти дальше.", "en": "Press «Keep going» to move on."},
    "dungeon.alert.stale_fight": {
        "ru": "⚠️ Это устаревшая кнопка. Используй кнопки из последнего сообщения боя.",
        "en": "⚠️ This button is out of date. Use the buttons from the last fight message.",
    },
    "dungeon.msg.enemy_gone": {"ru": "⚠️ Этого врага уже нет в текущей комнате.", "en": "⚠️ That enemy is no longer in this room."},
    "dungeon.msg.not_found_active": {"ru": "❌ Активное подземелье не найдено.", "en": "❌ No active dungeon found."},
    # Подземелье: ход игрока, расходники и побег (bot/handlers/dungeon.py).
    "dungeon.fight.enemy_armor": {"ru": "\n🛡️ Броня врага поглотила {n} урона!", "en": "\n🛡️ The enemy's armor absorbed {n} damage!"},
    "dungeon.fight.hit": {"ru": "−{dmg} HP врагу{crit}{armor}\n", "en": "−{dmg} HP to the enemy{crit}{armor}\n"},
    "dungeon.fight.regen": {"ru": "♻ Регенерация: +{healed} HP.\n", "en": "♻ Regeneration: +{healed} HP.\n"},
    "dungeon.fight.attack_head": {
        "ru": "{regen}🗡️ Ты атакуешь {enemy}!\n{attack}{bar}\n\n",
        "en": "{regen}🗡️ You attack {enemy}!\n{attack}{bar}\n\n",
    },
    "dungeon.fight.regen_active": {
        "ru": "\n♻ Регенерация активна: следующий тик +{tick} HP (осталось {left} х.).",
        "en": "\n♻ Regeneration active: next tick +{tick} HP ({left} turns left).",
    },
    "dungeon.fight.death_line": {
        "ru": "💀 Ты погиб! −{nm} {unit} штраф.\nСобранный лут потерян.",
        "en": "💀 You died! −{nm} {unit} penalty.\nThe loot you carried is lost.",
    },
    "dungeon.block.stunned": {
        "ru": "💫 Ты оглушён: тело не слушается. Расходники будут доступны, когда оглушение пройдёт.",
        "en": "💫 You're stunned: your body won't obey. Consumables become available when it wears off.",
    },
    "dungeon.block.drunk": {
        "ru": "🥴 Ты слишком пьян, чтобы что-то применять. Зелья и расходники станут доступны, когда «очень пьян» пройдёт (6 часов).",
        "en": "🥴 You're too drunk to use anything. Potions and consumables become available once «very drunk» wears off (6 hours).",
    },
    "dungeon.block.digest": {
        "ru": "🤢 Несварение: пищеварение на паузе. Расходники нельзя применять ещё сутки.",
        "en": "🤢 Indigestion: digestion is on pause. You can't use consumables for another day.",
    },
    "dungeon.slot.empty": {"ru": "❌ Этот слот пуст.", "en": "❌ This slot is empty."},
    "dungeon.smoke.wrong_slot": {
        "ru": "❌ Дымовая шашка применяется только из своего слота «Дымовая шашка» (Инвентарь → Снаряжение).",
        "en": "❌ A smoke bomb can only be used from its own «Smoke bomb» slot (Inventory → Gear).",
    },
    "dungeon.msg.no_enemy": {"ru": "❌ Врага не найдено.", "en": "❌ Enemy not found."},
    "dungeon.smoke.boss": {"ru": "⚠️ От босса не убежать! Дымовая шашка не поможет.", "en": "⚠️ You can't run from a boss! A smoke bomb won't help."},
    "dungeon.smoke.limit": {
        "ru": "❌ За один забег в подземелье можно применить не больше {n} дымовых шашек.",
        "en": "❌ You can use at most {n} smoke bombs per dungeon run.",
    },
    "dungeon.smoke.fail": {"ru": "❌ Не удалось списать шашку.", "en": "❌ Couldn't spend the smoke bomb."},
    "dungeon.antidote.useless": {"ru": "Ты не отравлен, антидот бесполезен.", "en": "You're not poisoned — the antidote is useless."},
    "dungeon.use.antidote": {"ru": "⚗️ {name} применён: отравление снято!\nПродолжай бой:", "en": "⚗️ {name} used: poison cured!\nKeep fighting:"},
    "dungeon.use.fail": {"ru": "❌ Не удалось списать предмет.", "en": "❌ Couldn't spend the item."},
    "dungeon.use.full_hp": {
        "ru": "❤️ HP уже полное ({hp}/{hp_max}), зелье не нужно.\nПримени его в бою, когда потеряешь HP.",
        "en": "❤️ HP is already full ({hp}/{hp_max}), no potion needed.\nUse it in a fight when you lose HP.",
    },
    "dungeon.use.frost_cured": {"ru": "\n🧊 Обморожение снято!", "en": "\n🧊 Frostbite cured!"},
    "dungeon.use.dodge_buff": {"ru": "\n🛡 Уворот +{pct}% на весь бой.", "en": "\n🛡 Dodge +{pct}% for the whole fight."},
    "dungeon.use.eff": {
        "ru": " (эффективность ×{mult}: {heal} HP вместо {base})",
        "en": " (efficiency ×{mult}: {heal} HP instead of {base})",
    },
    "dungeon.use.frost_weak": {"ru": "\n🧊 Обморожение снизило лечение.", "en": "\n🧊 Frostbite reduced the healing."},
    "dungeon.use.mastery_nl": {"ru": "\n✨ Мастерство усилило лечение (+{pct}%).", "en": "\n✨ Mastery boosted the healing (+{pct}%)."},
    "dungeon.use.mastery_sp": {"ru": " ✨ Мастерство усилило лечение (+{pct}%).", "en": " ✨ Mastery boosted the healing (+{pct}%)."},
    "dungeon.use.bless_nl": {"ru": "\n🌟 Благословение Севера усилило лечение (+{pct}%).", "en": "\n🌟 Blessing of the North boosted the healing (+{pct}%)."},
    "dungeon.use.bless_sp": {"ru": " 🌟 Благословение Севера усилило лечение (+{pct}%).", "en": " 🌟 Blessing of the North boosted the healing (+{pct}%)."},
    "dungeon.use.regen": {
        "ru": "\n♻ Регенерация: следующие ходы +{ticks} HP (затухает).",
        "en": "\n♻ Regeneration: next turns +{ticks} HP (fading).",
    },
    "dungeon.use.continue": {"ru": "\n\nПродолжай бой:", "en": "\n\nKeep fighting:"},
    "dungeon.use.healed": {
        "ru": "💊 {name} применено: +{heal} HP{eff}!\n❤️ {bar}{regen}\n{limit}\n\nПродолжай бой:",
        "en": "💊 {name} used: +{heal} HP{eff}!\n❤️ {bar}{regen}\n{limit}\n\nKeep fighting:",
    },
    "dungeon.use.seed": {"ru": "\n\n🌱 Из яблока выпало семечко!", "en": "\n\n🌱 A seed fell out of the apple!"},
    "dungeon.use.spoiled": {
        "ru": "\n\n🤢 Ты съел испорченную рыбу — наступило несварение на сутки. Нельзя применять расходники.",
        "en": "\n\n🤢 You ate spoiled fish — indigestion for a day. You can't use consumables.",
    },
    "dungeon.use.dodge": {
        "ru": "\n🪁 Уворот +{pct}% на сутки! (повторное применение баф не продлевает)",
        "en": "\n🪁 Dodge +{pct}% for a day! (using it again doesn't extend the buff)",
    },
    "dungeon.use.dodge_active": {
        "ru": "\n🪁 Баф уворота +{pct}% уже активен — не продлевается.",
        "en": "\n🪁 The +{pct}% dodge buff is already active — it doesn't extend.",
    },
    "dungeon.use.not_in_fight": {"ru": "❌ Этот предмет нельзя использовать в бою.", "en": "❌ This item can't be used in a fight."},
    "dungeon.escape.smoke": {
        "ru": "💨 Ты взрываешь дымовую шашку — едкий дым застилает комнату!\n🏃 Пока враг мечется в пелене дыма, ты успешно убежал от {name}!\n",
        "en": "💨 You set off a smoke bomb — acrid smoke fills the room!\n🏃 While the enemy thrashes in the haze, you escape {name}!\n",
    },
    "dungeon.escape.run": {"ru": "🏃 Ты успешно убежал от {name}!\n", "en": "🏃 You escaped {name}!\n"},
    # Подземелье: босс, выход (bot/handlers/dungeon.py).
    # Оповещения в общий чат и личные сообщения (utils/notify.py, handlers).
    "notify.award": {"ru": "🎖️ {who} награждён: {title}", "en": "🎖️ {who} has been awarded: {title}"},
    "notify.award.untitled": {"ru": "награда", "en": "award"},
    "notify.praise.ace": {"ru": "🏆 {who} проявляет характер истинного Аса!", "en": "🏆 {who} shows the spirit of a true Ace!"},
    "notify.praise.mastery": {"ru": "⚡ {who} показал высокое мастерство!", "en": "⚡ {who} showed high mastery!"},
    "notify.rank": {"ru": "⭐ Пилот {who} получил звание «{rank}»!", "en": "⭐ Pilot {who} earned the rank «{rank}»!"},
    "notify.speech.head": {"ru": "📢 РЕЧЬ ПРЕДСТАВИТЕЛЯ", "en": "📢 REPRESENTATIVE'S SPEECH"},
    "notify.treasury.head": {
        "ru": "⚠️ НЕХВАТКА КАЗНЫ НА ЗАРПЛАТЫ\nНе хватило суммарно: {total} НМ\nЗадолженность копится и будет выплачена, когда появятся средства.\n\nДолжники:",
        "en": "⚠️ TREASURY SHORTFALL FOR SALARIES\nShort by a total of {total} NM\nThe debt accumulates and will be paid when funds appear.\n\nDebtors:",
    },
    "notify.treasury.debtor": {"ru": "  • {name}: {amt} НМ", "en": "  • {name}: {amt} NM"},
    "notify.treasury.more": {"ru": "  … и ещё {n} пилотов", "en": "  … and {n} more pilots"},
    "pers.duty.add": {"ru": "🎖 Тебе присвоена должность: «{label}».", "en": "🎖 You've been given the post: «{label}»."},
    "pers.duty.remove": {"ru": "🎖 С тебя снята должность: «{label}».", "en": "🎖 You've been removed from the post: «{label}»."},
    "pers.legion.off": {"ru": "🦅 С тебя снят статус легионера.", "en": "🦅 Your legionnaire status has been removed."},
    "pers.legion.on": {"ru": "🦅 Тебе присвоен статус легионера.", "en": "🦅 You've been granted legionnaire status."},
    "pers.status.grant": {"ru": "🎖 Тебе присвоен статус «{name}».", "en": "🎖 You've been granted the status «{name}»."},
    "pers.clan.leader_set": {
        "ru": "👑 Тебя назначили главой {kind} «{name}».",
        "en": "👑 You've been appointed head of the {kind} «{name}».",
    },
    "pers.clan.leader_removed": {
        "ru": "👑 Ты больше не глава {kind} «{name}» — руководство передано другому пилоту.",
        "en": "👑 You're no longer head of the {kind} «{name}» — leadership passed to another pilot.",
    },
    "pers.clan.leader_unset": {
        "ru": "👑 С тебя снята должность главы {kind} «{name}».",
        "en": "👑 You've been removed as head of the {kind} «{name}».",
    },
    "pers.clan.disbanded": {
        "ru": "🗑 {kind} «{name}» распущено — ты больше не глава.",
        "en": "🗑 The {kind} «{name}» has been disbanded — you're no longer its head.",
    },
    "pers.wing.commander_set": {"ru": "🎖 Ты назначен командиром {wing}.", "en": "🎖 You've been appointed commander of {wing}."},
    "pers.wing.commander_removed": {
        "ru": "🎖 Ты больше не командир {wing} — назначен другой пилот.",
        "en": "🎖 You're no longer commander of {wing} — another pilot was appointed.",
    },
    "pers.wing.commander_unset": {"ru": "🎖 С тебя снята должность командира {wing}.", "en": "🎖 You've been removed as commander of {wing}."},
    "pers.wing.deputy_set": {"ru": "🎖 Ты назначен заместителем командира {wing}.", "en": "🎖 You've been appointed deputy commander of {wing}."},
    "pers.wing.deputy_removed": {"ru": "🎖 Ты больше не заместитель командира {wing}.", "en": "🎖 You're no longer deputy commander of {wing}."},
    "pers.wing.deputy_unset": {
        "ru": "🎖 С тебя снята должность заместителя командира {wing}.",
        "en": "🎖 You've been removed as deputy commander of {wing}.",
    },
    "dungeon.notify.boss_won": {
        "ru": "🏆 {who} прошёл подземелье и победил босса «{boss}»!",
        "en": "🏆 {who} cleared the dungeon and defeated the boss «{boss}»!",
    },
    "dungeon.boss.no_escape": {"ru": "⚠️ От босса не убежать! Бой продолжается.", "en": "⚠️ You can't run from the boss! The fight goes on."},
    "dungeon.boss.not_found": {"ru": "❌ Босс не найден.", "en": "❌ Boss not found."},
    "dungeon.boss.heal": {"ru": "💊 Лекарства: {uses} применений (×{mult})", "en": "💊 Medicine: {uses} uses (×{mult})"},
    "dungeon.boss.title_final": {"ru": "КОМНАТА БОССА", "en": "BOSS ROOM"},
    "dungeon.boss.title_mid": {"ru": "ПРОМЕЖУТОЧНЫЙ БОСС", "en": "MIDBOSS"},
    "dungeon.boss.screen": {
        "ru": "💀 {title}\nЭтаж {floor} | БОСС\n❤️ {hp}\n{status}💀 {boss} (HP: {bhp}, АТК: {atk}, УКЛ: {dodge}%)\n\n{desc}\n\n⚠️ Это решающий бой! Убежать нельзя!",
        "en": "💀 {title}\nFloor {floor} | BOSS\n❤️ {hp}\n{status}💀 {boss} (HP: {bhp}, ATK: {atk}, DODGE: {dodge}%)\n\n{desc}\n\n⚠️ This is the decisive fight! You can't run!",
    },
    "dungeon.resv.locked": {
        "ru": "⚠️ Водохранилище доступно только после победы над Крысиным капитаном.",
        "en": "⚠️ The reservoir opens only after defeating the Rat Captain.",
    },
    "dungeon.exit.leave": {
        "ru": "📦 Ты выносишь из подземелья:\n{loot}\n\nТы покидаешь подземелье.",
        "en": "📦 You take out of the dungeon:\n{loot}\n\nYou leave the dungeon.",
    },
    "dungeon.exit.empty_leave": {"ru": "Ты покидаешь подземелье ни с чем.", "en": "You leave the dungeon empty-handed."},
    "dungeon.exit.again": {"ru": "{text}\n\nВойти снова?", "en": "{text}\n\nEnter again?"},
    "dungeon.exit.continue": {"ru": "Продолжаем подземелье!", "en": "Back to the dungeon!"},
    # Подземелье: остатки боя и побега, моллюск (bot/handlers/dungeon.py).
    "dungeon.heal.hard": {
        "ru": "\n⚠️ Лекарства почти не действуют: эффективность −1/2 (применено: {uses}).",
        "en": "\n⚠️ Medicine barely works: efficiency −1/2 (used: {uses}).",
    },
    "dungeon.heal.soft": {
        "ru": "\n⚠️ Лекарства действуют хуже: эффективность −1/3 (применено: {uses}).",
        "en": "\n⚠️ Medicine works worse: efficiency −1/3 (used: {uses}).",
    },
    "dungeon.escape.drunk_luck": {
        "ru": "🥴 Ты едва держишься на ногах, но удача не покинула тебя!\n\n",
        "en": "🥴 You barely stay on your feet, but luck hasn't left you!\n\n",
    },
    "dungeon.escape.fail": {
        "ru": "❌ Не удалось убежать!\n−{penalty} HP (штрафной удар)\n❤️ {bar}\n\nТы продолжаешь бой с {enemy}.",
        "en": "❌ The escape failed!\n−{penalty} HP (penalty hit)\n❤️ {bar}\n\nYou keep fighting {enemy}.",
    },
    "dungeon.escape.smoke_wasted": {"ru": "\n💨 Дымовая шашка потрачена впустую.", "en": "\n💨 The smoke bomb was wasted."},
    "dungeon.escape.drunk_fall": {
        "ru": "🥴 Шатаясь, ты совсем теряешь координацию!\n\n",
        "en": "🥴 Staggering, you lose all coordination!\n\n",
    },
    "dungeon.alert.stale_reopen": {
        "ru": "⚠️ Это устаревшая кнопка. Открой подземелье заново и продолжай с последнего сообщения.",
        "en": "⚠️ This button is out of date. Reopen the dungeon and continue from the last message.",
    },
    "dungeon.dot.killed": {
        "ru": "💀 {name} пал от {label} твоего оружия (−{dmg} HP)!",
        "en": "💀 {name} fell to {label} from your weapon (−{dmg} HP)!",
    },
    "mollusk.btn.hit": {"ru": "⚔️ Ударить", "en": "⚔️ Strike"},
    "mollusk.btn.flee": {"ru": "🏃 Сбежать", "en": "🏃 Run away"},
    "forest.mush.found": {
        "ru": "{head}\n\n{kind} Ты нашёл: «{name}»!\n\n🎒 Гриб положен в инвентарь.{heal_line}{sell_line}",
        "en": "{head}\n\n{kind} You found: «{name}»!\n\n🎒 The mushroom is in your inventory.{heal_line}{sell_line}",
    },
    "logging.bat.expired": {"ru": "⏳ Бой устарел.", "en": "⏳ The fight is out of date."},
    "logging.bat.miss.snake": {
        "ru": "Ты бьёшь — но змея уходит в сторону, словно сквозь тень.\n\n",
        "en": "You strike — but the snake slips aside like a shadow.\n\n",
    },
    "logging.bat.miss.owl": {
        "ru": "Ты бьёшь — но неясыть отклоняется в воздухе, хлопая крылом.\n\n",
        "en": "You strike — but the owl swerves in the air, beating its wing.\n\n",
    },
    "logging.bat.armor.snake": {
        "ru": "🛡️ {amount} урона поглотила чешуя. ",
        "en": "🛡️ {amount} damage absorbed by its scales. ",
    },
    "logging.bat.armor.owl": {
        "ru": "🛡️ {amount} урона поглотило оперение. ",
        "en": "🛡️ {amount} damage absorbed by its feathers. ",
    },
    "logging.bat.hit": {
        "ru": "Ты бьёшь наотмашь: −{dmg} HP по врагу! {extra}\n\n",
        "en": "You strike hard: −{dmg} HP to the enemy! {extra}\n\n",
    },
    "logging.bat.owl_title": {"ru": "{emoji} НЕЯСЫТЬ", "en": "{emoji} OWL"},
    "logging.bat.owl_fled": {
        "ru": "Раненая неясыть бросает бой: тяжёлый силуэт вздымается над кронами и растворяется в сумерках. Ты победил!\n\n",
        "en": "The wounded owl gives up the fight: its heavy shape rises above the treetops and dissolves into dusk. You won!\n\n",
    },
    "logging.bat.owl_loot": {
        "ru": "Из-под крыла, которым неясыть прикрывала гнездо, падает:\n{loot}\n\nПоложено в инвентарь.",
        "en": "From under the wing the owl used to shield its nest, falls:\n{loot}\n\nAdded to your inventory.",
    },
    "logging.bat.owl_loot_none": {
        "ru": "Сова улетела, не роняя ничего — на этот раз обошлось без трофеев.",
        "en": "The owl flew off, dropping nothing — no trophies this time.",
    },
    "logging.bat.snake_loot": {
        "ru": "Из-под поверженной змеи ты забираешь:\n{loot}\n\nПоложено в инвентарь.",
        "en": "From under the fallen snake you take:\n{loot}\n\nAdded to your inventory.",
    },
    "logging.bat.snake_loot_none": {
        "ru": "Змея повержена, но ничего ценного на этот раз не нашлось.",
        "en": "The snake is down, but there was nothing valuable this time.",
    },
    "logging.bat.snake_title": {"ru": "{emoji} БОЙ СО ЗМЕЁЙ", "en": "{emoji} SNAKE FIGHT"},
    "logging.bat.snake_down": {
        "ru": "Змея дёргается и замирает — подлесок снова затихает.\n\n",
        "en": "The snake jerks and goes still — the undergrowth falls quiet again.\n\n",
    },
    "logging.bat.dodged": {
        "ru": "💨 Ты уклоняешься от выпада! (−0 HP)\n\n",
        "en": "💨 You dodge the lunge! (−0 HP)\n\n",
    },
    "logging.bat.counter.snake": {
        "ru": "Змея бьёт: −{dmg} HP. {extra}\n\n",
        "en": "The snake strikes: −{dmg} HP. {extra}\n\n",
    },
    "logging.bat.counter.owl": {
        "ru": "Неясыть бьёт когтем: −{dmg} HP. {extra}\n\n",
        "en": "The owl rakes you with a claw: −{dmg} HP. {extra}\n\n",
    },
    "logging.bat.owl_appears": {
        "ru": "Из чащи вылетает тяжёлый силуэт — Неясыть! Совиный глаз прикован к тебе.\n\n",
        "en": "A heavy shape bursts out of the thicket — an Owl! Its eye is fixed on you.\n\n",
    },
    "logging.bat.owl_tail": {
        "ru": "Сову нельзя убить — она сама решит, когда отступить.",
        "en": "You can't kill the owl — it will decide for itself when to back off.",
    },
    "logging.bat.snake_appears": {
        "ru": "Из-под валуна с шипением выползает длинная тень — Лесная змея!\n\n",
        "en": "A long shadow hisses out from under a boulder — a Forest Snake!\n\n",
    },
    "logging.bat.snake_tail": {
        "ru": "Ударь змею — или уноси ноги.",
        "en": "Strike the snake — or run for it.",
    },
    "logging.bat.round_tail": {"ru": "Ход {round}. {tail}", "en": "Turn {round}. {tail}"},
    "battle.hp.enemy": {"ru": "Враг   HP", "en": "Enemy  HP"},
    "logging.firewood.result": {
        "ru": ("🪓 РУБКА ДРОВ\n\n"
               "Ты ставишь бревно на плаху и работаешь топором: щепки веером, "
               "из {n} {n_w} вышло {firewood} «{name}» — {pack_verb} у сторожки.\n\n"
               "⚡ Потрачено ОД: {spent}.\n"
               "🎒 Получено: «{name}» x{firewood}.\n"
               "📦 Осталось: {left} {left_w}.\n\n"
               "{ap_line}"),
        "en": ("🪓 FIREWOOD CHOPPING\n\n"
               "You set the log on the block and work the axe: chips fly everywhere — "
               "{n} log(s) gave {firewood} «{name}», stacked by the lodge.\n\n"
               "⚡ AP spent: {spent}.\n"
               "🎒 Received: «{name}» x{firewood}.\n"
               "📦 Left: {left} {left_w}.\n\n"
               "{ap_line}"),
    },
    "logging.plank.result": {
        "ru": ("🪚 РАСПИЛ БРЁВЕН\n\n"
               "Артельные пилы визжат, опилки летят в лицо: {n} {n_w} {verb} в {planks} {planks_w}.\n\n"
               "💰 Заплачено артели: {fee} НМ (ушло в казну).\n"
               "🎒 Получено: «{name}» x{planks}.\n"
               "📦 Осталось: {left} {left_w}."),
        "en": ("🪚 LOG SAWING\n\n"
               "The mill saws whine, sawdust flies in your face: {n} log(s) become {planks} plank(s).\n\n"
               "💰 Paid to the mill: {fee} (to the treasury).\n"
               "🎒 Received: «{name}» x{planks}.\n"
               "📦 Left: {left} {left_w}."),
    },
    "logging.mill.screen": {
        "ru": ("🪚 ПЕРЕРАБОТКА БРЁВЕН\n\n"
               "🎒 В инвентаре: {inv}\n"
               "💰 Кошелёк: {nm} {nm_word} НМ\n"
               "⚡ ОД: {ap}\n\n"
               "🪚 Распил на доски (артель)\n"
               "   1 бревно → {py} {py_w} «{pn}», плата {fee} НМ за бревно (в казну), топор не нужен.\n"
               "   Доступно: {pw} {pw_w} → {pl} {pl_w}.\n\n"
               "🪓 Рубка дров (самостоятельно)\n"
               "   1 бревно → {fy} {fy_w} «{fn}», тратит {fap} ОД за бревно, нужен топор.\n"
               "   Доступно: {fwq} {fwq_w} → {fw} {fw_w} дров."),
        "en": ("🪚 LOG PROCESSING\n\n"
               "🎒 In inventory: {inv}\n"
               "💰 Purse: {nm} {nm_word}\n"
               "⚡ AP: {ap}\n\n"
               "🪚 Sawing into planks (the mill)\n"
               "   1 log → {py} {py_w} «{pn}», fee {fee} per log (to the treasury), no axe needed.\n"
               "   Available: {pw} {pw_w} → {pl} {pl_w}.\n\n"
               "🪓 Chopping firewood (by hand)\n"
               "   1 log → {fy} {fy_w} «{fn}», costs {fap} AP per log, needs an axe.\n"
               "   Available: {fwq} {fwq_w} → {fw} {fw_w} of firewood."),
    },
    "logging.tourist": {
        "ru": "⛔ На лесозаготовку не пускают туристов — это работа настоящих пилотов.",
        "en": "⛔ Tourists aren't allowed at the logging camp — this is real pilots' work.",
    },
    "logging.in_dungeon": {
        "ru": "⛔ Ты сейчас проходишь подземелье — рубить деревья нельзя.\nВыйди из подземелья, а потом возвращайся.",
        "en": "⛔ You're in a dungeon right now — no chopping.\nLeave the dungeon and come back.",
    },
    "logging.hint.has_axe": {
        "ru": "🪓 Топор: {name} (ступень {rank}, шанс рубки {chance}%) — за работу!",
        "en": "🪓 Axe: {name} (tier {rank}, chop chance {chance}%) — get to work!",
    },
    "logging.hint.no_axe": {
        "ru": "🪓 Без топора сюда не пускают: купи «Топор» (магазин → Добыча ресурсов).",
        "en": "🪓 No axe, no entry: buy an axe (Shop → Resource Mining).",
    },
    "logging.mill_hint": {
        "ru": "\n\n🪚 В сарае {qty} — можно распилить их на доски в артели или наколоть дров.",
        "en": "\n\n🪚 {qty} in the shed — you can saw them into planks at the mill or split them for firewood.",
    },
    "logging.entrance": {
        "ru": ("🪓 ЛЕСОЗАГОТОВКА\n\n"
               "За дальнейшей опушкой, там, где тропа уходит в самый глухой подлесок, "
               "стоит сторожка лесорубов. Здесь пахнет свежими стружками и хвоей — "
               "и отсюда редко кто возвращается с пустыми руками. Или вообще не возвращается.\n\n"
               "{hint}\n\n"
               "Рубка дерева стоит {cost} ОД, результат через {lo}–{hi} секунд.{mill_hint}\n\n"
               "{ap_line}"),
        "en": ("🪓 LOGGING CAMP\n\n"
               "Past the last clearing, where the path disappears into the thickest undergrowth, "
               "stands the loggers' lodge. It smells of fresh shavings and pine — "
               "and few come back from here empty-handed. Or not at all.\n\n"
               "{hint}\n\n"
               "A tree chop costs {cost} AP, result in {lo}–{hi} seconds.{mill_hint}\n\n"
               "{ap_line}"),
    },
    # Железная копь: вход, запреты, подсказки (bot/handlers/mine.py).
    "mine.stale": {
        "ru": "⏳ Это окно копи устарело — открой её заново (Город → Железная копи).",
        "en": "⏳ This mine window is out of date — reopen it (City → Iron Mine).",
    },
    "mine.tourist": {
        "ru": "⛔ В копи не пускают туристов — вход только с «Пилота 2 класса».",
        "en": "⛔ Tourists aren't allowed in the mine — entry is for Pilots 2nd class and up.",
    },
    "mine.in_dungeon": {
        "ru": "⛔ Ты сейчас проходишь подземелье — в копи нельзя.\nВыйди из подземелья, а потом возвращайся.",
        "en": "⛔ You're in a dungeon right now — no mine.\nLeave the dungeon and come back.",
    },
    "mine.hint.has_pickaxe": {
        "ru": "⛏ У тебя есть кирка: {name} — спускайся и бей породу.",
        "en": "⛏ You have a pickaxe: {name} — go down and strike the rock.",
    },
    "mine.hint.no_pickaxe": {
        "ru": "⛏ Без кирки в штольню не сунешься: купи «Кирка» (магазин → Добыча ресурсов).",
        "en": "⛏ You can't go down without a pickaxe: buy one (Shop → Resource Mining).",
    },
    "mine.entrance": {
        "ru": ("⛏ ЖЕЛЕЗНАЯ КОПЬ\n\n"
               "Лампы у входа мерцают, из штольни тянет холодом и запахом руды. "
               "Ворота открыты — но где-то в глубине шелестит крыльями здешняя хозяйка.\n\n"
               "{hint}\n\n"
               "Спустись на первый уровень шахт или вернись в город."),
        "en": ("⛏ IRON MINE\n\n"
               "Lamps flicker at the entrance, cold and the smell of ore drift up from the "
               "shaft. The gate is open — but somewhere deep below, the mine's mistress rustles her wings.\n\n"
               "{hint}\n\n"
               "Go down to the first mine level or head back to town."),
    },
    "mine.ap_line": {"ru": "⚡ ОД: {ap}/{ap_max}", "en": "⚡ AP: {ap}/{ap_max}"},
    "mine.ap_short": {
        "ru": " — на следующий удар не хватит ({cost} ОД)",
        "en": " — not enough for the next strike ({cost} AP)",
    },
    "mine.ap_ok": {"ru": " — можно копать ещё", "en": " — you can keep digging"},
    "mine.level.pickaxe_has": {
        "ru": "⛏ Кирка: {name} (ступень {rank}, шанс добычи {chance}%)",
        "en": "⛏ Pickaxe: {name} (tier {rank}, mining chance {chance}%)",
    },
    "mine.level.pickaxe_none": {
        "ru": "⛏ Кирка: нет — купи «Кирка» (магазин → Добыча ресурсов)",
        "en": "⛏ Pickaxe: none — buy one (Shop → Resource Mining)",
    },
    "mine.level.dig_hint": {
        "ru": "Бей породу — авось блеснёт руда. А может, что и пострашнее.",
        "en": "Strike the rock — maybe ore will glint. Or something worse.",
    },
    "mine.level.no_pickaxe_hint": {
        "ru": "Без кирки в штольню не сунешься: сначала разживись киркой.",
        "en": "You can't go down without a pickaxe: get one first.",
    },
    "mine.level.screen": {
        "ru": ("⛏ УРОВЕНЬ 1 ШАХТ\n\n"
               "Крепь из подгнивших балок уходит вглубь, под ногами хрустит щебень, "
               "фонарь выхватывает жилы руды в тёмной породе.\n\n"
               "{pickaxe_line}\n{dig_line}\n\n"
               "Удар киркой стоит {cost} ОД, результат через {lo}–{hi} секунд.\n\n"
               "{ap_line}"),
        "en": ("⛏ MINE LEVEL 1\n\n"
               "Rotten beams run deep into the dark, gravel crunches underfoot, "
               "the lamp catches veins of ore in the black rock.\n\n"
               "{pickaxe_line}\n{dig_line}\n\n"
               "A pickaxe strike costs {cost} AP, result in {lo}–{hi} seconds.\n\n"
               "{ap_line}"),
    },
    "mine.deeper_stub": {
        "ru": "🪜 Спуск на второй уровень ещё не обустроен — работы идут.",
        "en": "🪜 The second level isn't ready yet — work is in progress.",
    },
    "mine.progress": {
        "ru": "⛏ Выработка шахт: {cur} / {target} ед. руды (второй уровень откроется при {target})",
        "en": "⛏ Mine output: {cur} / {target} ore (the second level opens at {target})",
    },
    "mine.l2.chat": {
        "ru": "⛏ В шахтах вскрыт второй уровень: выработка достигла {target} единиц руды.",
        "en": "⛏ The second mine level is open: output has reached {target} ore units.",
    },
    "mine.l2.broadcast": {
        "ru": "📡 Приказ командира эскадрильи\n\nВыработка в шахтах достигла {target} единиц руды. Открыт второй уровень шахт!\nСпуск — в меню копи.",
        "en": "📡 Squadron commander's order\n\nMine output has reached {target} ore units. The second mine level is open!\nDescend from the mine menu.",
    },
    "mine.alert.tourist": {"ru": "⛔ В копи не пускают туристов.", "en": "⛔ Tourists aren't allowed in the mine."},
    "mine.alert.busy": {
        "ru": "Ты уже замахнулся киркой — дождись результата!",
        "en": "You're already swinging — wait for the result!",
    },
    "mine.alert.in_dungeon": {"ru": "⛔ Ты в подземелье — в копи нельзя!", "en": "⛔ You're in a dungeon — no mine!"},
    "mine.btn.level1": {"ru": "⛏ Уровень 1 шахт", "en": "⛏ Mine level 1"},
    "mine.btn.dig": {"ru": "⛏ Добыть руду", "en": "⛏ Mine ore"},
    "mine.btn.deeper": {"ru": "🪜 Спуститься глубже", "en": "🪜 Go deeper"},
    "mine.l2.btn_down": {"ru": "🪜 Спуститься ниже", "en": "🪜 Go deeper"},
    "mine.l2.btn_down_locked": {"ru": "🔒 Спуститься ниже: ещё {left} руды", "en": "🔒 Go deeper: {left} more ore"},
    "mine.l2.btn_city": {"ru": "🏙 Вернуться в город", "en": "🏙 Back to town"},
    "mine.l3.locked": {
        "ru": ("🔒 Третий уровень откроется, когда на втором уровне будет добыто {target} руды.\n"
               "Добыто: {mined}. Осталось: {left}."),
        "en": ("🔒 The third level opens when {target} ore is mined on the second level.\n"
               "Mined: {mined}. Left: {left}."),
    },
    "mine.l3.stub": {"ru": "⏳ Третий уровень ещё не обустроен.", "en": "⏳ The third level is not built yet."},
    "locks.need_status": {
        "ru": "⛔ Нет доступа в «{loc}»: нужен статус «{status}» и выше.",
        "en": "⛔ No access to «{loc}»: you need the «{status}» status or higher.",
    },
    "locks.state_blocks": {
        "ru": "⛔ Нет доступа в «{loc}»: тебе мешает состояние — {states}. Дождись, пока оно пройдёт, или вылечись.",
        "en": "⛔ No access to «{loc}»: a condition blocks you — {states}. Wait for it to pass or get treated.",
    },
    "mine.worm_appears": {
        "ru": "Из породы второго уровня медленно выползает кольчатое тело в броне — Червь!\n\n",
        "en": "A segmented armored body slowly crawls out of the second-level rock — a Worm!\n\n",
    },
    "battle.hp.worm": {"ru": "Червь HP", "en": "Worm   HP"},
    "battle.mine.worm.title": {"ru": "{emoji} БОЙ С ЧЕРВЁМ", "en": "{emoji} BATTLE WITH THE WORM"},
    "battle.mine.worm.miss": {
        "ru": "Ты бьёшь — но червь уходит в сторону и зарывается в породу.\n\n",
        "en": "You strike — but the worm slips aside and burrows into the rock.\n\n",
    },
    "battle.mine.worm.hit": {
        "ru": "Ты бьёшь по панцирю: −{dmg} HP по черву! {extra}\n\n",
        "en": "You strike the armor: −{dmg} HP to the worm! {extra}\n\n",
    },
    "battle.mine.worm.armor": {
        "ru": "🛡️ {amount} урона поглотил панцирь. ",
        "en": "🛡️ {amount} damage absorbed by its armor. ",
    },
    "battle.mine.worm.dodged": {
        "ru": "💨 Ты уклоняешься от челюстей! (−0 HP)\n\n",
        "en": "💨 You dodge the jaws! (−0 HP)\n\n",
    },
    "battle.mine.worm.counter": {
        "ru": "Червь обрушивается всем телом: −{dmg} HP. {extra}\n\n",
        "en": "The worm lashes out with its whole body: −{dmg} HP. {extra}\n\n",
    },
    "battle.mine.worm.down": {
        "ru": "Червь затихает и сворачивается в комок — в штольне снова тихо.\n\n",
        "en": "The worm goes still and curls up — the mine is quiet again.\n\n",
    },
    "battle.mine.worm.loot": {
        "ru": "Из вывороченной породы под червём ты достал:\n{loot}\n\nПоложено в инвентарь.",
        "en": "From the torn rock under the worm you pulled out:\n{loot}\n\nAdded to your inventory.",
    },
    "battle.mine.worm.loot_none": {
        "ru": "Червь повержен, но в его породе ничего ценного не нашлось.",
        "en": "The worm is down, but there was nothing valuable in its rock.",
    },
    "battle.mine.worm.defeat": {
        "ru": ("В глазах темнеет, земля уходит из-под ног...\n\n"
               "Ты приходишь в себя на полу штольни. Червь ушёл в глубину — добычу "
               "придётся начать заново (−{removed} ОД)."),
        "en": ("Darkness closes in, the ground slips away...\n\n"
               "You come to on the mine floor. The worm has burrowed deeper — you'll have to "
               "start the haul over (−{removed} AP)."),
    },
    "battle.mine.worm.flee": {
        "ru": ("🏃 Ты отступаешь к выходу, оставляя червя в глубине.\n\n"
               "Червь не преследует — но и добычи не будет. Попробуй ещё раз!"),
        "en": ("🏃 You back out, leaving the worm in the depths.\n\n"
               "The worm doesn't follow — but there'll be no haul. Try again!"),
    },
    "mine.l2.btn_dig": {"ru": "⛏ Копать", "en": "⛏ Dig"},
    "mine.l2.btn_up": {"ru": "🔙 Наверх, на 1 уровень", "en": "🔙 Back up to level 1"},
    "mine.l2.locked": {"ru": "⛔ Второй уровень ещё не открыт: соберите больше руды.",
                       "en": "⛔ Level 2 is not open yet: mine more ore."},
    "mine.l2.head": {"ru": "⛏ ВТОРОЙ УРОВЕНЬ", "en": "⛏ LEVEL 2"},
    "mine.l2.screen": {"ru": ("⛏ ВТОРОЙ УРОВЕНЬ ШАХТ\n\nЗдесь добывают редкие добавки для стали и сплавов. "
                             "Одна попытка стоит {cost} ОД (с учётом скидок).\n\n{ap_line}"),
                       "en": ("⛏ LEVEL 2 OF THE MINE\n\nRare additives for steel and alloys are mined here. "
                              "One attempt costs {cost} AP (after discounts).\n\n{ap_line}")},
    "mine.btn.exit": {"ru": "🚪 Выйти из шахты", "en": "🚪 Leave the mine"},
    "mine.btn.dig_again": {"ru": "⛏ Добыть ещё", "en": "⛏ Mine again"},
    "mine.btn.hit": {"ru": "⚔️ Ударить", "en": "⚔️ Strike"},
    "mine.btn.flee": {"ru": "🏃 Сбежать", "en": "🏃 Flee"},
    "mine.bat_appears": {
        "ru": "Из темноты штольни с писком выныривает крылатая тень — Летучая мышь!\n\n",
        "en": "A winged shadow darts out of the dark shaft with a squeak — a Cave Bat!\n\n",
    },
    "battle.hp.bat": {"ru": "Мышь   HP", "en": "Bat    HP"},
    "battle.hp.you": {"ru": "Ты     HP", "en": "You    HP"},
    "battle.round_note": {
        "ru": "Ход {round}. Бей — или уходи подобру-поздорову.",
        "en": "Turn {round}. Strike — or slip away while you can.",
    },
    "mine.bat_expired": {
        "ru": "⏳ Бой с мышью устарел.",
        "en": "⏳ The bat fight is out of date.",
    },
    "mine.flame_found": {
        "ru": "{head}\n\nВ породе блеснул жар — из камня выкололся тёплый кусок пламенной руды!\n\n🎒 Добыча: «{name}» — в инвентарь.",
        "en": "{head}\n\nHeat flashed in the rock — a warm chunk of flame ore broke free!\n\n🎒 Loot: «{name}» — added to your inventory.",
    },
    "mine.ore_found": {
        "ru": "{head}\n\nКирка звонко высекает искру — из породы выкалывается кусок руды!\n\n🎒 Добыча: «{name}» — в инвентарь.{sell_line}",
        "en": "{head}\n\nThe pick strikes a spark — a lump of ore breaks out of the rock!\n\n🎒 Loot: «{name}» — added to your inventory.{sell_line}",
    },
    "mine.item_lost": {
        "ru": "{head}\n\n🔨 Что-то добыл, но предмет потерялся. Сообщи хранителю.",
        "en": "{head}\n\n🔨 You dug something up, but the item got lost. Tell the keeper.",
    },
    "mine.empty": {
        "ru": "{head}\n\nУдар за ударом — только каменная крошка да серый блеск.\nПорода сегодня пуста. Пробуй ещё!",
        "en": "{head}\n\nStrike after strike — only grit and grey glints.\nThe rock is empty today. Keep trying!",
    },
    "mine.no_pickaxe": {
        "ru": "❌ У тебя нет кирки. Купи «Кирка» в магазине (категория «Добыча ресурсов»).",
        "en": "❌ You have no pickaxe. Buy one in the shop (Resource Mining category).",
    },
    "mine.no_ap": {
        "ru": "❌ Не хватает ОД: нужно {cost}, доступно меньше. Восстановление — в новые сутки.",
        "en": "❌ Not enough AP: you need {cost}. AP comes back with the new day.",
    },
    "mine.swing": {
        "ru": "⛏ Ты замахиваешься киркой и бьёшь по породе...\nРезультат через {delay} секунд. Не шуми — прислушивайся!",
        "en": "⛏ You swing your pickaxe at the rock...\nResult in {delay} seconds. Keep quiet — listen!",
    },
    # Бой с летучей мышью в копи (bot/handlers/mine.py).
    "battle.mine.bat.title": {"ru": "{emoji} БОЙ С МЫШЬЮ", "en": "{emoji} BATTLE WITH THE BAT"},
    "battle.mine.bat.miss": {
        "ru": "Ты бьёшь — но мышь уходит в сторону с писком.\n\n",
        "en": "You swing — but the bat darts aside with a squeak.\n\n",
    },
    "battle.mine.bat.hit": {
        "ru": "Ты бьёшь наотмашь: −{dmg} HP по мыши! {extra}\n\n",
        "en": "You strike hard: −{dmg} HP to the bat! {extra}\n\n",
    },
    "battle.mine.bat.armor": {
        "ru": "🛡️ {amount} урона поглотила шкура. ",
        "en": "🛡️ {amount} damage absorbed by its hide. ",
    },
    "battle.mine.bat.dodged": {
        "ru": "💨 Ты уклоняешься от когтей! (−0 HP)\n\n",
        "en": "💨 You dodge the claws! (−0 HP)\n\n",
    },
    "battle.mine.bat.counter": {
        "ru": "Мышь вцепляется и бьёт: −{dmg} HP. {extra}\n\n",
        "en": "The bat clings on and bites: −{dmg} HP. {extra}\n\n",
    },
    "battle.mine.bat.down": {
        "ru": "Мышь с писком падает на каменный пол — в штольне снова тихо.\n\n",
        "en": "The bat drops to the stone floor with a squeak — the mine goes quiet again.\n\n",
    },
    "battle.mine.bat.loot": {
        "ru": "Ты выхватил из-под писка мыши:\n{loot}\n\nПоложено в инвентарь.",
        "en": "You snatch from under the bat's squeaks:\n{loot}\n\nAdded to your inventory.",
    },
    "battle.mine.bat.loot_none": {
        "ru": "Мышь повержена, но ничего ценного в ней не нашлось.",
        "en": "The bat is down, but there was nothing valuable in it.",
    },
    "battle.mine.bat.defeat": {
        "ru": ("В глазах темнеет, писк крыльев всё дальше...\n\n"
               "Ты приходишь в себя на полу штольни. Мышь улетела — но добычу "
               "придётся начать заново (−{removed} ОД)."),
        "en": ("Darkness closes in, the squeaking wings fade away...\n\n"
               "You come to on the mine floor. The bat has flown off — you'll have to "
               "start the haul over (−{removed} AP)."),
    },
    "battle.mine.bat.flee": {
        "ru": ("🏃 Ты отступаешь к выходу из штольни, отмахиваясь от писка крыльев.\n\n"
               "Мышь не преследует — но и добычи не будет. Попробуй ещё раз!"),
        "en": ("🏃 You back out of the mine, swatting at the squeaking wings.\n\n"
               "The bat doesn't follow — but there'll be no haul. Try again!"),
    },
    "battle.armor_absorbed_short": {"ru": "🛡️ Броня поглотила {amount}. ",
                                    "en": "🛡️ Armor absorbed {amount}. "},
    "battle.enemy_dodged": {
        "ru": "💨 {enemy} уклонился от удара! (−0 HP врагу)\n",
        "en": "💨 {enemy} dodged the blow! (−0 HP to the enemy)\n",
    },
    "battle.on_hit.bleed": {
        "ru": "🩸 {enemy} ранил тебя! Кровотечение: −{dmg} HP каждый ход до конца боя.",
        "en": "🩸 {enemy} cut you! Bleeding: −{dmg} HP each turn until the battle ends.",
    },
    "battle.on_hit.poison": {
        "ru": "☠️ {enemy} отравил тебя! Яд: −{dmg} HP каждый ход до конца боя.",
        "en": "☠️ {enemy} poisoned you! Poison: −{dmg} HP each turn until the battle ends.",
    },
    "battle.on_hit.frostbite": {
        "ru": "💧 {enemy} окутал тебя морозом! Обморожение: лечение −50%, {rounds} ход(ов).",
        "en": "💧 {enemy} wrapped you in frost! Frostbite: healing −50%, {rounds} turn(s).",
    },
    "battle.on_hit.state": {
        "ru": "{emoji} {enemy} накладывает «{title}» ({rounds} ход(ов)): {hint}",
        "en": "{emoji} {enemy} applies «{title}» ({rounds} turn(s)): {hint}",
    },
    "battle.dot_tick.bleed": {"ru": "🩸 Кровотечение: −{dmg} HP.", "en": "🩸 Bleeding: −{dmg} HP."},
    "battle.dot_tick.poison": {"ru": "☠️ Яд: −{dmg} HP.", "en": "☠️ Poison: −{dmg} HP."},
    "battle.effect.expired": {
        "ru": "{emoji} {title} прошло.",
        "en": "{emoji} {title} is over.",
    },
    "battle.status.bleed": {"ru": "🩸 Кровотечение −{dmg} HP/ход", "en": "🩸 Bleeding −{dmg} HP/turn"},
    "battle.status.poison": {"ru": "☠️ Яд −{dmg} HP/ход", "en": "☠️ Poison −{dmg} HP/turn"},
    "battle.status.frostbite": {
        "ru": "💧 Обморожение (лечение −50%)",
        "en": "💧 Frostbite (healing −50%)",
    },
    "battle.status.state_rounds": {
        "ru": "{emoji} {title} ({rounds} х.)",
        "en": "{emoji} {title} ({rounds} t.)",
    },
    "battle.status.state": {"ru": "{emoji} {title}", "en": "{emoji} {title}"},
    "battle.consumables_blocked": {
        "ru": "{emoji} {title}: в бою сейчас нельзя применять расходники и зелья.",
        "en": "{emoji} {title}: consumables and potions can't be used in battle right now.",
    },
    "battle.lifesteal": {"ru": "🩸 Кровопийца: +{healed} HP", "en": "🩸 Lifesteal: +{healed} HP"},
    "battle.enemy_attack": {
        "ru": "⚔️ {enemy} атакует! −{dmg} HP\n❤️ Осталось: {hp}/{hpmax}",
        "en": "⚔️ {enemy} attacks! −{dmg} HP\n❤️ Left: {hp}/{hpmax}",
    },
    "battle.player_attack": {
        "ru": "🗡️ Ты наносишь удар! −{dmg} HP\n{bar}",
        "en": "🗡️ You strike! −{dmg} HP\n{bar}",
    },
    "battle.boss_attack": {
        "ru": "💀 {boss} обрушивает удар! −{dmg} HP\n❤️ Осталось: {hp}/{hpmax}",
        "en": "💀 {boss} unleashes a blow! −{dmg} HP\n❤️ Left: {hp}/{hpmax}",
    },
    # Состояния игрока (utils/states.py): название и подсказка, по имени состояния.
    "state.снежная корка.title": {"ru": "Снежная корка", "en": "Snow crust"},
    "state.снежная корка.hint": {"ru": "В тебя попали снежками несколько раз. Чуть хуже бьёшь. Душ или горячий напиток снимают.",
                                 "en": "Hit by snowballs a few times. You hit a bit weaker. A shower or a hot drink clears it."},
    "state.обморожение.title": {"ru": "Обморожение", "en": "Frostbite"},
    "state.обморожение.hint": {"ru": "Тебя хорошо промочило и прихватило морозом. Хуже бьёшь. Душ любого уровня лечит.",
                               "en": "Soaked and frozen. You hit weaker. A shower of any level cures it."},
    "state.ледяной покров.title": {"ru": "Ледяной покров", "en": "Ice coat"},
    "state.ледяной покров.hint": {"ru": "Одежда покрылась льдом: хуже уворачиваешься, а рыбалка, сбор в лесу, рубка и шахта стоят на 1 ОД дороже. Душ любого уровня лечит.",
                                  "en": "Your clothes are iced over: you dodge worse, and fishing, forest gathering, tree felling and mining cost 1 AP more. A shower of any level cures it."},
    "state.ледяная глыба.title": {"ru": "Ледяная глыба", "en": "Ice block"},
    "state.ледяная глыба.hint": {"ru": "Ты превратился в глыбу льда. Лес, копи, парк, курс выживания и подземелья закрыты, пока не отогреешься в душе или горячим напитком.",
                                 "en": "You're a block of ice. Forest, mines, park, survival course and dungeons are closed until you warm up in a shower or with a hot drink."},
    "state.пьян.title": {"ru": "Пьян", "en": "Drunk"},
    "state.пьян.hint": {
        "ru": "Выпил лишнего. В Ратушу, Библиотеку и Лабиринт не пускают, в бою руки не слушаются.",
        "en": "You had too much to drink. Town Hall, Library and the Labyrinth won't let you in; in battle your hands won't listen.",
    },
    "state.очень пьян.title": {"ru": "Очень пьян", "en": "Very drunk"},
    "state.очень пьян.hint": {
        "ru": ("Ты едва держишься на ногах: атака и уклонение сильно снижены, "
               "зелья и расходники недоступны, вход во все здания закрыт. Пройдёт через 6 часов."),
        "en": ("You can barely stand: attack and dodge are badly reduced, potions and "
               "consumables are unavailable, all buildings are closed. Passes in 6 hours."),
    },
    "state.истощён.title": {"ru": "Истощён", "en": "Exhausted"},
    "state.истощён.hint": {
        "ru": ("Истощение от перегрузки ОД: лимит восстановления за сутки исчерпан. "
               "Восстановление 75 ОД/сутки, максимум 90 ОД."),
        "en": ("Exhaustion from AP overload: the daily restore limit is used up. "
               "Restores 75 AP per day, up to 90 AP."),
    },
    "state.несварение.title": {"ru": "Несварение", "en": "Indigestion"},
    "state.несварение.hint": {
        "ru": ("Слишком много водорослей! Нельзя применять расходники (в том числе для "
               "восстановления ОД). Пройдёт через сутки."),
        "en": ("Too much seaweed! Consumables can't be used (including AP restore). "
               "Passes in a day."),
    },
    "state.внимание севера.title": {"ru": "Внимание Севера", "en": "Northern Attention"},
    "state.внимание севера.hint": {
        "ru": ("Белый Волк Севера заметил тебя и отпустил. +5% к урону и уклонению на сутки. "
               "Пока действует — волк не придёт снова."),
        "en": ("The White Wolf of the North noticed you and let you go. +5% damage and dodge "
               "for a day. While it lasts, the wolf won't come again."),
    },
    "state.благословение севера.title": {"ru": "Благословение Севера", "en": "Northern Blessing"},
    "state.благословение севера.hint": {
        "ru": ("Боги Нордхайма отметили тебя за встречу с Белым Волком: +10% к атаке и уклонению, "
               "+5% к лечению, −3% к ценам в магазинах на сутки. Пока действует — волк не придёт снова."),
        "en": ("The gods of Nordheim marked you for meeting the White Wolf: +10% attack and dodge, "
               "+5% healing, −3% shop prices for a day. While it lasts, the wolf won't come again."),
    },
    "state.ослеплён.title": {"ru": "Ослеплён", "en": "Blinded"},
    "state.ослеплён.hint": {
        "ru": "Неясыть ослепила тебя: в темноте удары мимо цели, уклонение едва работает.",
        "en": "The owl blinded you: in the dark your blows miss, and dodging barely works.",
    },
    "state.оглушён.title": {"ru": "Оглушён", "en": "Stunned"},
    "state.оглушён.hint": {
        "ru": "Оглушение: точность, крит и уклонение снижены, расходники недоступны.",
        "en": "Stunned: accuracy, crit and dodge reduced, consumables unavailable.",
    },
    "battle.weapon.stun_applied": {
        "ru": "\n{emoji} {attack}! Шанс {enemy} промахнуться: +{dmg}% ({ticks} хода).",
        "en": "\n{emoji} {attack}! {enemy} now has a +{dmg}% chance to miss ({ticks} turns).",
    },
    "battle.enemy.dot_status": {
        "ru": "\n{emoji} Враг под {label}: −{dmg} HP каждый ход (осталось {ticks} х.).",
        "en": "\n{emoji} Enemy under {label}: −{dmg} HP each turn ({ticks} turns left).",
    },
    "battle.enemy.dot_tick.poison": {
        "ru": "{emoji} Враг отравлен: −{dmg} HP.",
        "en": "{emoji} Enemy is poisoned: −{dmg} HP.",
    },
    "battle.enemy.dot_tick.bleed": {
        "ru": "{emoji} Враг истекает кровью: −{dmg} HP.",
        "en": "{emoji} Enemy is bleeding: −{dmg} HP.",
    },
    "battle.enemy.dot_tick.frostbite": {
        "ru": "{emoji} Враг обморожен: −{dmg} HP.",
        "en": "{emoji} Enemy is frostbitten: −{dmg} HP.",
    },
    "battle.enemy.dot_tick.burn": {
        "ru": "{emoji} Враг горит: −{dmg} HP.",
        "en": "{emoji} Enemy is burning: −{dmg} HP.",
    },
    "battle.enemy.stun_status": {
        "ru": "\n💫 Враг оглушён: его точность −{penalty}% (осталось {ticks} х.).",
        "en": "\n💫 Enemy stunned: its accuracy −{penalty}% ({ticks} turns left).",
    },
    "restock.btn": {"ru": "🔁 Авто-выкладка раз в неделю", "en": "🔁 Weekly auto-restock"},
    "restock.screen": {
        "ru": ("🔁 АВТО-ВЫКЛАДКА «{name}»\n\n"
               "Раз в неделю (первый суточный цикл недели, понедельник 10:00 МСК) "
               "остаток доводится до заданного числа. Если остаток выше — не трогаем. "
               "Безлимит не выкладываем.\n\n"
               "Сейчас: {state}\nОстаток на складе: {stock}"),
        "en": ("🔁 AUTO-RESTOCK «{name}»\n\n"
               "Once a week (the first daily cycle of the week, Monday 10:00 MSK) "
               "the stock is topped up to the set number. If stock is already higher, "
               "nothing changes. Unlimited items are not restocked.\n\n"
               "Now: {state}\nStock on hand: {stock}"),
    },
    "restock.state_on": {"ru": "включена, до {n} шт. в неделю", "en": "on, up to {n} per week"},
    "restock.state_off": {"ru": "выключена", "en": "off"},
    "restock.toggle_on": {"ru": "✅ Включить", "en": "✅ Turn on"},
    "restock.toggle_off": {"ru": "⏸ Выключить", "en": "⏸ Turn off"},
    "restock.set_target": {"ru": "🔢 Сколько выкладывать", "en": "🔢 Set weekly amount"},
    "restock.back": {"ru": "🔙 К товару", "en": "🔙 Back to item"},
    "restock.ask_target": {
        "ru": ("🔢 Сколько штук «{name}» выкладывать каждую неделю?\n"
               "Введи число от 1 до 100000. Включение выкладки включит и её."),
        "en": ("🔢 How many «{name}» to restock every week?\n"
               "Enter a number from 1 to 100000. Setting it also turns restock on."),
    },
    "restock.bad_target": {
        "ru": "❌ Введи целое число от 1 до 100000.",
        "en": "❌ Enter a whole number from 1 to 100000.",
    },
    "restock.saved": {
        "ru": "✅ «{name}»: авто-выкладка включена, до {n} шт. в неделю.",
        "en": "✅ «{name}»: weekly auto-restock is on, up to {n} per week.",
    },
    "shop.limit_reached": {
        "ru": "❌ Лимит на руках: у тебя уже {held} шт. купленных в магазине, максимум {limit}. Потрать хотя бы одну, чтобы докупить.",
        "en": "❌ Hand limit reached: you already hold {held} shop-bought, the maximum is {limit}. Use some to buy more.",
    },
    "shop_limit.btn": {"ru": "🛒 Лимит на руках на аккаунт", "en": "🛒 Hand limit per account"},
    "shop_limit.ask": {
        "ru": ("🛒 «{name}» — сколько штук можно держать на руках, купленных в магазине?\n"
               "Сейчас: {cur}. Введи число от 0 до 1000 (0 — без лимита)."),
        "en": ("🛒 «{name}» — how many shop-bought units can one account hold?\n"
               "Now: {cur}. Enter a number from 0 to 1000 (0 — no limit)."),
    },
    "shop_limit.bad": {
        "ru": "❌ Введи целое число от 0 до 1000.",
        "en": "❌ Enter a whole number from 0 to 1000.",
    },
    "shop_limit.saved": {
        "ru": "✅ «{name}»: лимит на руках {n} шт. (0 — без лимита).",
        "en": "✅ «{name}»: hand limit is {n} (0 — no limit).",
    },
    "restock.unlimited": {
        "ru": "ℹ️ Безлимитный или лут-товар — авто-выкладка не нужна.",
        "en": "ℹ️ Unlimited or loot-only item — auto-restock is not needed.",
    },
    "report.rejected_details": {
        "ru": "\n🗑 Отклонён: {when}",
        "en": "\n🗑 Rejected: {when}",
    },
    "report.rejected_delete_btn": {"ru": "🗑 Удалить из списка", "en": "🗑 Remove from list"},
    "report.rejected_delete_ask": {
        "ru": ("🗑 УДАЛИТЬ ОТЧЁТ #{id}?\n\n"
               "Запись исчезнет из БД: её не будет ни в списке отклонённых, ни в "
               "«Моих отчётах» пилота. Действие необратимо."),
        "en": ("🗑 DELETE REPORT #{id}?\n\n"
               "The record will be removed from the database: it disappears from the "
               "rejected list and from the pilot's «My reports». This cannot be undone."),
    },
    "report.rejected_delete_yes": {"ru": "✅ Да, удалить", "en": "✅ Yes, delete"},
    "report.rejected_delete_cancel": {"ru": "🔙 Отмена", "en": "🔙 Cancel"},
    "report.rejected_delete_done": {
        "ru": "🗑 Отчёт #{id} удалён из списка отклонённых.",
        "en": "🗑 Report #{id} removed from the rejected list.",
    },
    "report.rejected_delete_missing": {
        "ru": "❌ Отчёт #{id} не найден среди отклонённых (возможно, уже удалён).",
        "en": "❌ Report #{id} is not among rejected ones (maybe already deleted).",
    },
    "report.rejected_delete_super_only": {
        "ru": "❌ Удалять отклонённые отчёты может только супер-админ.",
        "en": "❌ Only a super admin can delete rejected reports.",
    },
    # Локации города: ru — название, как оно показано в боте (из БД для кнопки
    # «Курс выживания», из кода для подменю); en — перевод.
    "loc.townhall": {"ru": "Ратуша", "en": "Town Hall"},
    "loc.library": {"ru": "Библиотека", "en": "Library"},
    "loc.park": {"ru": "Городской парк", "en": "City Park"},
    "loc.gossmi": {"ru": "ГосСМИ", "en": "State Media"},
    "loc.bank": {"ru": "Банк", "en": "Bank"},
    "loc.kvp": {"ru": "Курс выживания", "en": "Survival Course"},
    "loc.hq": {"ru": "Штаб ВВС", "en": "Air Force HQ"},
    "loc.contracts": {"ru": "Доска контрактов", "en": "Contract Board"},
    "loc.nii": {"ru": "НИИ Северной Кибернетики", "en": "Northern Cybernetics Institute"},
    "loc.forest": {"ru": "Лес на окраине", "en": "Outskirts Forest"},
    "loc.duel_house": {"ru": "Дом Дуэлей", "en": "Duel House"},
    "loc.mine": {"ru": "Железная копи", "en": "Iron Mine"},
    "loc.storage": {"ru": "Городские склады", "en": "City Warehouses"},
    "loc.mvd": {"ru": "Здание МВД", "en": "Interior Ministry"},
    # Категории предметов (магазин и инвентарь): ru — как в config.ITEM_CATEGORIES.
    "cat.weapon": {"ru": "Оружие", "en": "Weapons"},
    "cat.consumable": {"ru": "Расходники", "en": "Consumables"},
    "cat.building": {"ru": "Недвижимость", "en": "Real estate"},
    "cat.housing": {"ru": "Жильё", "en": "Housing"},
    "cat.furniture": {"ru": "Мебель и расширения", "en": "Furniture & extensions"},
    "cat.seeds": {"ru": "Семена", "en": "Seeds"},
    "cat.equipment": {"ru": "Одежда", "en": "Clothing"},
    "cat.resource": {"ru": "Ресурсы", "en": "Resources"},
    "cat.special": {"ru": "Особое", "en": "Special"},
    "cat.special_dept": {"ru": "Спец-отдел", "en": "Special Department"},
    "cat.souvenirs": {"ru": "Сувениры", "en": "Souvenirs"},
    "cat.library_card": {"ru": "Читательские билеты", "en": "Library cards"},
    "cat.fishing": {"ru": "Рыбалка", "en": "Fishing"},
    "cat.mining": {"ru": "⛏ Добыча ресурсов", "en": "⛏ Resource mining"},
    "cat.license": {"ru": "Торговые лицензии", "en": "Trade licenses"},
    "cat.recipes": {"ru": "📜 Рецепты", "en": "📜 Recipes"},
    "cat.market": {"ru": "🎪 Рынок", "en": "🎪 Market"},
    "cat.duel_gear": {"ru": "🥊 Дуэльное снаряжение", "en": "🥊 Duel gear"},
    "cat.duel_card": {"ru": "🎫 Клубные карты", "en": "🎫 Club cards"},
    "shop.rec.scrolls": {"ru": "📜 Свитки рецептов", "en": "📜 Recipe scrolls"},
    "shop.rec.books": {"ru": "📚 Книги рецептов", "en": "📚 Recipe books"},
    "shop.rec.craft": {"ru": "🛠 Крафт", "en": "🛠 Crafting"},
    "shop.rec.cook": {"ru": "🍳 Готовка", "en": "🍳 Cooking"},
    "shop.rec.pick": {"ru": "Выбери раздел:", "en": "Pick a section:"},
    # Разделы магазина и инвентаря.
    "shop.catalog": {"ru": "Каталог", "en": "Catalog"},
    "shop.my_purchases": {"ru": "Мои покупки", "en": "My purchases"},
    "shop.sell": {"ru": "Продать товар", "en": "Sell an item"},
    "inv.gear": {"ru": "Снаряжение", "en": "Gear"},
    "inv.catch": {"ru": "Улов", "en": "Catch"},
    "clan.tax.btn_menu": {"ru": "💰 Налоги", "en": "💰 Taxes"},
    "clan.tax.btn_back": {"ru": "🔙 К управлению", "en": "🔙 Back to management"},
    "clan.tax.btn_pay": {"ru": "💳 Оплатить за месяц ({amount} НМ)", "en": "💳 Pay this month ({amount} NM)"},
    "clan.tax.btn_debt": {"ru": "💳 Погасить долг ({amount} НМ)", "en": "💳 Clear debt ({amount} NM)"},
    "clan.tax.title": {"ru": "💰 НАЛОГ НА ЗЕМЛЕПОЛЬЗОВАНИЕ — «{clan}»", "en": "💰 LAND USE TAX — «{clan}»"},
    "clan.tax.exempt": {
        "ru": "🏛 Клан освобождён от налога: это первый построенный замок Нордхайма.",
        "en": "🏛 This clan is exempt: it built the first castle of Nordheim.",
    },
    "clan.tax.no_building": {
        "ru": "🏛 У клана пока нет клан-холла. Налог начисляется, когда здание построено.",
        "en": "🏛 The clan has no clan hall yet. Tax starts once the building is built.",
    },
    "clan.tax.info": {
        "ru": "Здание: {bname}\nСтавка: {rate} НМ в месяц. Платит глава из личных НМ, деньги идут в казну государства.",
        "en": "Building: {bname}\nRate: {rate} NM per month. The leader pays from personal NM; the money goes to the state treasury.",
    },
    "clan.tax.month_paid": {"ru": "✅ За текущий месяц оплачено.", "en": "✅ This month is paid."},
    "clan.tax.month_unpaid": {"ru": "⏳ За текущий месяц не оплачено.", "en": "⏳ This month is not paid yet."},
    "clan.tax.debt": {"ru": "Долг: {unpaid} мес.", "en": "Debt: {unpaid} mo."},
    "clan.tax.blocked": {
        "ru": "🔒 Расширений заблокировано долгом: {n}.",
        "en": "🔒 Expansions locked by debt: {n}.",
    },
    "clan.tax.castle_lock": {
        "ru": "🚪 Вход в замок закрыт до погашения долга (порог 3 мес.).",
        "en": "🚪 Castle entry is closed until the debt is cleared (3-month limit).",
    },
    "clan.tax.leader_only": {"ru": "Оплачивает только глава клана.", "en": "Only the clan leader pays."},
    "clan.tax.no_access": {
        "ru": "❌ Это может сделать только глава или суперадмин.",
        "en": "❌ Only the leader or a superadmin can do this.",
    },
    "clan.tax.exp_blocked": {
        "ru": "🔒 Расширение заблокировано долгом по земельному налогу.",
        "en": "🔒 Expansion locked by the land tax debt.",
    },
    "clan.tax.castle_locked": {
        "ru": "🔒 Вход в замок закрыт: долг по земельному налогу. Глава погашает его в меню клана → Налоги.",
        "en": "🔒 Castle entry is closed: land tax debt. The leader clears it in clan menu → Taxes.",
    },
    "clan.tax.missed": {
        "ru": "🏛 Земельный налог клан-холла за текущий месяц не оплачен. Долг: {months} мес. Каждый месяц блокирует одно расширение, при 3 месяцах закрыт вход в замок. Оплатить: меню клана → Налоги.",
        "en": "🏛 Clan hall land tax for this month is unpaid. Debt: {months} mo. Each month locks one expansion; at 3 months the castle entry is closed. Pay in clan menu → Taxes.",
    },
    "clan.tax.res.ok": {"ru": "✅ Налог за месяц оплачен: {amount} НМ.", "en": "✅ Monthly tax paid: {amount} NM."},
    "clan.tax.res.debt_ok": {"ru": "✅ Долг погашен: {amount} НМ.", "en": "✅ Debt cleared: {amount} NM."},
    "clan.tax.res.not_leader": {"ru": "❌ Платит только глава клана.", "en": "❌ Only the clan leader can pay."},
    "clan.tax.res.no_building": {"ru": "❌ Клан-холла нет.", "en": "❌ No clan hall."},
    "clan.tax.res.exempt": {"ru": "🏛 Клан освобождён от налога.", "en": "🏛 This clan is exempt."},
    "clan.tax.res.paid": {"ru": "✅ За текущий месяц уже оплачено.", "en": "✅ This month is already paid."},
    "clan.tax.res.no_money": {
        "ru": "❌ Недостаточно НМ: нужно {amount} НМ.",
        "en": "❌ Not enough NM: {amount} NM needed.",
    },
    "clan.tax.res.no_debt": {"ru": "✅ Долга нет.", "en": "✅ No debt."},
    "inv.slot.not_battle": {
        "ru": "❌ В активный слот ставятся только расходники, которые работают в бою (лечение, антидот, напитки). Энергетик и дымовая шашка сюда не подходят.",
        "en": "❌ Only consumables that work in battle go into an active slot (healing, antidote, drinks). Energy drinks and smoke bombs don't fit here.",
    },
    "inv.transfer.shop_limit": {
        "ru": "❌ У получателя превышен лимит магазинного товара: {cur} из {limit}",
        "en": "❌ The recipient is over the shop item limit: {cur} of {limit}",
    },
    "shop.market.shop_limit": {
        "ru": "❌ У тебя превышен лимит магазинного товара: {cur} из {limit}. Покупка отменена, деньги не списаны.",
        "en": "❌ You are over the shop item limit: {cur} of {limit}. Purchase cancelled, no money taken.",
    },
    # Резерв ВВС: метка пилотов, давно не заходивших в бота.
    "hq.reserve_line": {"ru": "Резерв: {total}", "en": "Reserve: {total}"},
    "hq.reserve_stale_tail": {
        "ru": " ({icon} {n} — не заходили больше недели)",
        "en": " ({icon} {n} — inactive for over a week)",
    },
    "hq.stale_legend": {
        "ru": "{icon} — не заходил в бота больше недели",
        "en": "{icon} — has not opened the bot for over a week",
    },
    # Банк: сводка действующих налоговых ставок.
    "bank.taxes_btn": {"ru": "📋 Налоги и ставки", "en": "📋 Taxes and rates"},
    "bank.taxes_title": {
        "ru": "🧾 СТАВКИ НАЛОГОВ\n\nДействуют сейчас:",
        "en": "🧾 TAX RATES\n\nCurrently in effect:",
    },
    "bank.taxes_report": {
        "ru": "📊 Налог с отчётов: {base}% (удерживается из каждой выплаты в казну)",
        "en": "📊 Report tax: {base}% (taken from each payout into the treasury)",
    },
    "bank.taxes_report_personal": {
        "ru": "🎖 Твоя ставка с отчётов: {pct}% (снижена наградами, но не ниже {minimum}%)",
        "en": "🎖 Your report tax: {pct}% (reduced by awards, but not below {minimum}%)",
    },
    "bank.taxes_sale": {
        "ru": "🛒 Налог с продаж: {pct}% (удерживается из выручки продавца)",
        "en": "🛒 Sales tax: {pct}% (taken from the seller's proceeds)",
    },
    "bank.taxes_contract": {
        "ru": "📜 Налог с контракта на поставку: {pct}% (платит тот, кто размещает контракт)",
        "en": "📜 Supply contract tax: {pct}% (paid by whoever places the contract)",
    },
    "bank.taxes_housing_title": {
        "ru": "🏠 Налог на жильё (НМ в месяц):",
        "en": "🏠 Housing tax (NM per month):",
    },
    "bank.taxes_housing_line": {"ru": "• {name}: {rate} НМ", "en": "• {name}: {rate} NM"},
    "bank.taxes_housing_free": {"ru": "• {name}: без налога", "en": "• {name}: no tax"},
    "bank.taxes_footer": {
        "ru": "Ставки меняет владелец. Изменения видны здесь сразу.",
        "en": "Rates are set by the owner. Changes show up here right away.",
    },
    "admin.tax_min_error": {
        "ru": "❌ Ставка налога на отчёты не ниже {minimum}% (и не выше 100%). Введи другое значение:",
        "en": "❌ The report tax can't go below {minimum}% (and not above 100%). Enter another value:",
    },
    # КГБ и паспорта Нордхайма.
    "loc.kgb": {"ru": "Здание КГБ", "en": "KGB Building"},
    "cat.documents": {"ru": "Документы", "en": "Documents"},
    "kgb.menu_title": {
        "ru": "🕵️ ЗДАНИЕ КГБ\n────────────────\nСлужба государственной безопасности Нордхайма. Здесь ведётся учёт личных дел пилотов и выдаются паспорта.",
        "en": "🕵️ KGB BUILDING\n────────────────\nThe State Security Service of Nordheim. Personnel files are kept here and passports are issued.",
    },
    "kgb.btn_issue": {"ru": "🛂 Выдать паспорт", "en": "🛂 Issue passport"},
    "kgb.btn_archive": {"ru": "📚 Архив паспортов", "en": "📚 Passport archive"},
    "kgb.btn_back": {"ru": "🔙 В квартал", "en": "🔙 To the quarter"},
    "kgb.has_passport_mark": {"ru": "✅ {series}", "en": "✅ {series}"},
    "kgb.archive_title": {"ru": "📚 Архив паспортов. Выбери пилота:", "en": "📚 Passport archive. Pick a pilot:"},
    "kgb.archive_empty": {"ru": "Паспортов пока не выдано.", "en": "No passports issued yet."},
    "kgb.archive_card": {
        "ru": "📘 {name}\n\nДействующий паспорт: № {series} {number}\nВыдан: {issue_date}\n",
        "en": "📘 {name}\n\nCurrent passport: No. {series} {number}\nIssued: {issue_date}\n",
    },
    "kgb.archive_history_head": {"ru": "\nПрежние паспорта:", "en": "\nPrevious passports:"},
    "kgb.archive_history_line": {
        "ru": "• № {series} {number}, выдан {issue_date}, заменён {replaced_at}",
        "en": "• No. {series} {number}, issued {issue_date}, replaced {replaced_at}",
    },
    "kgb.archive_no_history": {"ru": "\nПрежних паспортов не было.", "en": "\nNo previous passports."},
    "kgb.no_access": {
        "ru": "⛔ Вход в здание КГБ — только для сотрудников КГБ.",
        "en": "⛔ The KGB building is for KGB staff only.",
    },
    "kgb.head_only": {
        "ru": "⛔ Паспорта выдаёт только глава КГБ.",
        "en": "⛔ Only the KGB head issues passports.",
    },
    "kgb.pick_title": {"ru": "🛂 Кому выдать паспорт? Выбери пилота:", "en": "🛂 Who gets the passport? Pick a pilot:"},
    "kgb.pick_empty": {"ru": "Пилотов для выдачи нет.", "en": "No pilots to issue to."},
    "kgb.exists_warn": {
        "ru": "⚠️ У пилота уже есть паспорт (№ {series} {number}). Новая выдача заменит его данные.\n\n",
        "en": "⚠️ The pilot already has a passport (No. {series} {number}). A new issue replaces its data.\n\n",
    },
    "kgb.ask_photo": {
        "ru": "📷 Пришли фото для паспорта. Или нажми «Без фото».",
        "en": "📷 Send a photo for the passport, or press «No photo».",
    },
    "kgb.btn_skip_photo": {"ru": "⏭ Без фото", "en": "⏭ No photo"},
    "kgb.photo_only": {"ru": "❌ Нужна картинка. Пришли фото или нажми «Без фото».", "en": "❌ Send a picture, or press «No photo»."},
    "kgb.ask_series": {"ru": "Серия паспорта — 4 цифры:", "en": "Passport series — 4 digits:"},
    "kgb.ask_number": {"ru": "Номер паспорта — 6 цифр:", "en": "Passport number — 6 digits:"},
    "kgb.ask_full_name": {"ru": "Имя пилота:", "en": "Pilot's name:"},
    "kgb.ask_position": {"ru": "Должность:", "en": "Position:"},
    "kgb.ask_rank": {"ru": "Звание:", "en": "Rank:"},
    "kgb.ask_sex": {"ru": "Пол:", "en": "Sex:"},
    "kgb.btn_sex_m": {"ru": "Мужской", "en": "Male"},
    "kgb.btn_sex_f": {"ru": "Женский", "en": "Female"},
    "kgb.ask_marital": {
        "ru": "Семейное положение (например: холост, женат, в разводе):",
        "en": "Marital status (e.g. single, married, divorced):",
    },
    "kgb.ask_birth": {"ru": "Дата рождения, ДД.ММ.ГГГГ:", "en": "Date of birth, DD.MM.YYYY:"},
    "kgb.ask_issue": {"ru": "Дата выдачи, ДД.ММ.ГГГГ (или «сегодня»):", "en": "Issue date, DD.MM.YYYY (or «today»):"},
    "kgb.ask_marks": {"ru": "Особые приметы (или «нет»):", "en": "Distinguishing marks (or «none»):"},
    "kgb.bad_series": {"ru": "❌ Серия — ровно 4 цифры. Попробуй ещё раз:", "en": "❌ Series must be exactly 4 digits. Try again:"},
    "kgb.bad_number": {"ru": "❌ Номер — ровно 6 цифр. Попробуй ещё раз:", "en": "❌ Number must be exactly 6 digits. Try again:"},
    "kgb.number_taken": {
        "ru": "❌ Такая серия и номер уже у другого пилота. Введи номер заново:",
        "en": "❌ This series and number already belong to another pilot. Enter the number again:",
    },
    "kgb.bad_text": {"ru": "❌ Поле не может быть пустым и должно быть не длиннее 64 символов. Попробуй ещё раз:",
                     "en": "❌ The field can't be empty and must be at most 64 characters. Try again:"},
    "kgb.bad_date": {"ru": "❌ Дата в формате ДД.ММ.ГГГГ, например 05.03.1990. Попробуй ещё раз:",
                     "en": "❌ Use the DD.MM.YYYY format, e.g. 05.03.1990. Try again:"},
    "kgb.preview": {"ru": "Проверь данные паспорта:", "en": "Check the passport details:"},
    "kgb.btn_confirm": {"ru": "✅ Выдать паспорт", "en": "✅ Issue passport"},
    "kgb.btn_cancel": {"ru": "❌ Отмена", "en": "❌ Cancel"},
    "kgb.card": {"ru": "🪪 Карточка пилота\n\nФИО: {name}\nПозывной: {callsign}\nЗвание: {rank}\nДолжность: {position}\nВойска: {troops}",
                 "en": "🪪 Pilot card\n\nName: {name}\nCallsign: {callsign}\nRank: {rank}\nPosition: {position}\nTroops: {troops}"},
    "kgb.btn_issue_go": {"ru": "📄 Выдать паспорт", "en": "📄 Issue passport"},
    "kgb.btn_profile": {"ru": "👤 Профиль пилота", "en": "👤 Pilot profile"},
    "kgb.btn_fill": {"ru": "📝 Заполнить паспорт", "en": "📝 Fill in passport"},
    "kgb.btn_fill_short": {"ru": "📝 Паспорт", "en": "📝 Passport"},
    "kgb.btn_back_list": {"ru": "🔙 К списку пилотов", "en": "🔙 To pilot list"},
    "kgb.prefilled": {"ru": "📋 Поля из карточки пилота уже подставлены — проверь и выдай. Пустые спроси.",
                      "en": "📋 Fields from the pilot card are already filled in — check and issue. Ask for the empty ones."},
    "mkt.buyer_line": {"ru": "👤 Заказчик: {buyer}", "en": "👤 Buyer: {buyer}"},
    "mkt.buyer_state": {"ru": "Государство", "en": "State"},
    "kgb.from_card": {"ru": "По карточке пилота: «{value}».", "en": "From the pilot card: “{value}”."},
    "kgb.btn_keep": {"ru": "✅ Оставить «{value}»", "en": "✅ Keep “{value}”"},
    "kgb.cancelled": {"ru": "Выдача паспорта отменена.", "en": "Passport issue cancelled."},
    "kgb.issued": {
        "ru": "✅ Паспорт выдан: {name}. Серия {series} № {number}.",
        "en": "✅ Passport issued to {name}. Series {series} No. {number}.",
    },
    "kgb.issued_pilot": {
        "ru": "🛂 Тебе выдан паспорт Нордхайма. Он в инвентаре, в разделе «📄 Документы». Серия {series} № {number}.",
        "en": "🛂 You have been issued a Nordheim passport. It's in your inventory, under «📄 Documents». Series {series} No. {number}.",
    },
    "kgb.card_title": {"ru": "🛂 ПАСПОРТ НОРДХАЙМА", "en": "🛂 NORDHEIM PASSPORT"},
    "kgb.f_series": {"ru": "Серия", "en": "Series"},
    "kgb.f_number": {"ru": "Номер", "en": "Number"},
    "kgb.f_name": {"ru": "Имя", "en": "Name"},
    "kgb.f_position": {"ru": "Должность", "en": "Position"},
    "kgb.f_rank": {"ru": "Звание", "en": "Rank"},
    "kgb.f_sex": {"ru": "Пол", "en": "Sex"},
    "kgb.f_marital": {"ru": "Семейное положение", "en": "Marital status"},
    "kgb.f_birth": {"ru": "Дата рождения", "en": "Date of birth"},
    "kgb.f_issue": {"ru": "Дата выдачи", "en": "Issue date"},
    "kgb.f_marks": {"ru": "Особые приметы", "en": "Distinguishing marks"},
    "kgb.sex_m": {"ru": "мужской", "en": "male"},
    "kgb.sex_f": {"ru": "женский", "en": "female"},
    "kgb.no_passport": {"ru": "У тебя пока нет паспорта. Его выдаёт глава КГБ.", "en": "You don't have a passport yet. The KGB head issues them."},
    "kgb.inv_hint": {"ru": "Документ нельзя продать или передать.", "en": "This document can't be sold or transferred."},
    "kgb.back_docs": {"ru": "🔙 К документам", "en": "🔙 To documents"},
    "profile.passport": {"ru": "🛂 Паспорт: серия {series} № {number}", "en": "🛂 Passport: series {series} No. {number}"},
    "profile.passport_none": {"ru": "🛂 Паспорт: не выдан", "en": "🛂 Passport: not issued"},
}


def _apply_text_overrides() -> None:
    """Правки владельца из TEXTS_EDIT.md (tools/apply_texts.py) поверх STRINGS."""
    import json
    import os
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "texts_overrides.json")
    if not os.path.isfile(path):
        return
    with open(path, encoding="utf-8") as f:
        for key, langs in json.load(f).items():
            if key in STRINGS:
                STRINGS[key].update(langs)


_apply_text_overrides()


def place_name(key: str, ru_name: str) -> str:
    """Название локации/квартала для кнопки.

    В русском — ru_name как есть (он может прийти из БД и правиться админом);
    в английском — перевод из STRINGS['loc.<key>'], если он есть.
    """
    if _current.get() == "en":
        entry = STRINGS.get(f"loc.{key}")
        if entry:
            return entry["en"]
    return ru_name


def nm_word(n: int) -> str:
    """Слово «нордмарка» с правильным склонением для текущего языка (с заглавной)."""
    if current_lang() == "en":
        return "Nordmark" if abs(n) == 1 else "Nordmarks"
    n_abs = abs(n)
    n10, n100 = n_abs % 10, n_abs % 100
    if n10 == 1 and n100 != 11:
        return "Нордмарка"
    if 2 <= n10 <= 4 and not (12 <= n100 <= 14):
        return "Нордмарки"
    return "Нордмарок"


def t(key: str, **fmt) -> str:
    """Текст по ключу на языке текущего запроса; нет перевода — русский."""
    entry = STRINGS.get(key)
    if entry is None:
        return key
    text = entry.get(_current.get()) or entry["ru"]
    return text.format(**fmt) if fmt else text


async def t_user(user_id: int, key: str, **fmt) -> str:
    """Текст на языке конкретного пилота — для фоновых задач и рассылок (вне обработчика)."""
    from database.db import get_user_lang
    try:
        lang = await get_user_lang(user_id)
    except Exception:
        lang = "ru"
    entry = STRINGS.get(key)
    if entry is None:
        return key
    text = entry.get(lang) or entry["ru"]
    return text.format(**fmt) if fmt else text


def btn_labels(key: str) -> tuple:
    """Все надписи кнопки на всех языках — для фильтров F.text.in_(...)."""
    entry = STRINGS.get(key, {})
    return tuple(dict.fromkeys(entry.values()))


# Надписи названий мест, категорий и разделов — не reply-кнопки, в фильтр меню не входят
# (иначе «Банк» или «Каталог» в FSM-формах перехватывались бы как нажатие кнопки меню).
_NOT_MENU_PREFIXES = ("loc.", "cat.", "shop.", "inv.", "ck.")


def all_button_labels() -> set:
    """Все надписи всех кнопок: их не должны перехватывать FSM-формы как ввод."""
    out = set()
    for key in STRINGS:
        if key.startswith(_NOT_MENU_PREFIXES):
            continue
        out.update(btn_labels(key))
    return out


def current_lang() -> str:
    return _current.get()


def use_lang(lang: str) -> None:
    """Сменить язык для остатка текущего обработчика (например, перерисовать меню)."""
    if lang in SUPPORTED:
        _current.set(lang)


class LangMiddleware(BaseMiddleware):
    """Выставляет язык пилота на время обработки обновления."""

    async def __call__(self, handler, event, data):
        from_user = data.get("event_from_user")
        lang = "ru"
        if from_user is not None:
            from database.db import get_user_lang
            try:
                lang = await get_user_lang(from_user.id)
            except Exception:
                lang = "ru"
        token = _current.set(lang)
        try:
            return await handler(event, data)
        finally:
            _current.reset(token)
