from aiogram import Router, F
from aiogram.types import Message, CallbackQuery, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from database.db import get_user, transfer_nordmarks, get_transactions_history, get_all_users, transfer_to_treasury, get_treasury_balance, log_activity, user_is_tourist
from database.db import message_block_applies, add_message_block, remove_message_block, list_message_blocks
from utils.permissions import log_action
from database.db import get_report_tax_percent, report_tax_percent_for, get_sale_tax_percent, HOUSING_TYPES, HOUSING_ORDER
from config import TOURIST_BALANCE_LIMIT, HOUSING_TAX, AWARD_MIN_REPORT_TAX
from keyboards.keyboards import bank_keyboard, cancel_keyboard, main_menu_kb
from utils import market_contracts as MC
from utils.helpers import format_amount, plural_nordmark, is_main_menu_text
from utils.localization import t

router = Router()


class BankStates(StatesGroup):
    waiting_recipient = State()
    waiting_amount = State()
    waiting_message = State()
    waiting_treasury_amount = State()
    waiting_fine_amount = State()
    waiting_blacklist_user = State()


def tx_type_label(tx_type: str) -> str:
    labels = {
        "transfer": "💸 Перевод",
        "report": "📊 Отчёт",
        "shop_purchase": "🛒 Покупка",
        "shop_sale": "💵 Продажа",
        "salary": "💰 Зарплата",
        "news": "📰 Гонорар за публикацию",
        "news": "📰 Гонорар за публикацию",
        "bonus": "🎁 Бонус",
        "fine": "⚠️ Штраф",
        "building_purchase": "🏠 Здание",
        "admin": "⚙️ Админ",
        "trade": "🤝 Обмен",
        "treasury": "🏛️ Казна",
    }
    return labels.get(tx_type, tx_type)


@router.message(F.text == "Банк")
async def show_bank(message: Message):
    user = await get_user(message.from_user.id)
    if not user:
        await message.answer("Сначала нажми /start")
        return

    await message.answer(
        await bank_menu_text(message.from_user.id),
        reply_markup=bank_keyboard()
    )


async def bank_menu_text(user_id: int) -> str:
    """Текст меню банка с учётом лимита счёта туриста."""
    user = await get_user(user_id)
    if not user:
        return "Сначала нажми /start"
    text = (
        f"🏦 НОРДБАНК\n\n"
        f"💰 Баланс: {user['nordmarks']} {plural_nordmark(user['nordmarks'])}\n"
        f"⚡ ОД: {user['ap']}/{user['ap_max']}\n"
    )
    if await user_is_tourist(user_id):
        remaining = max(0, TOURIST_BALANCE_LIMIT - user['nordmarks'])
        text += (
            f"\n🗺 Турист: счёт ограничен {TOURIST_BALANCE_LIMIT} НМ.\n"
            f"Свободно до лимита: {remaining} НМ\n"
        )
    text += "\n────────────────────\nДоступные операции:"
    return text


@router.callback_query(F.data == "bank:balance")
async def bank_balance(callback: CallbackQuery):
    await callback.answer()
    user = await get_user(callback.from_user.id)
    if not user:
        return
    await callback.message.answer(
        f"💰 Твой баланс:\n"
        f"Нордмарки: {user['nordmarks']}\n"
        f"⚡ ОД: {user['ap']}/{user['ap_max']}"
    )


RECIPIENTS_PER_PAGE = 10


def _recipient_label(u) -> str:
    label = u['first_name'] or u['username'] or str(u['user_id'])
    if u['username']:
        label += f" (@{u['username']})"
    return label


async def _recipient_page(callback, page: int):
    """Список получателей перевода постранично.

    Раньше список обрывался на первых 50 игроках, из-за чего новички (в т.ч. без
    позывного) вообще не попадали в перевод. Теперь показываем всех, по 10 на
    страницу, сортируя по имени — порядок стабильный между открытиями.
    """
    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    me = callback.from_user.id
    users = [u for u in await get_all_users() if u['user_id'] != me]
    users.sort(key=lambda u: (u['first_name'] or u['username'] or '').lower())
    pages = max(1, (len(users) + RECIPIENTS_PER_PAGE - 1) // RECIPIENTS_PER_PAGE)
    page = max(0, min(page, pages - 1))
    chunk = users[page * RECIPIENTS_PER_PAGE:(page + 1) * RECIPIENTS_PER_PAGE]

    buttons = [
        [InlineKeyboardButton(text=_recipient_label(u), callback_data=f"bank:pickrecipient:{u['user_id']}")]
        for u in chunk
    ]
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="⬅️", callback_data=f"bank:transfer:list:{page - 1}"))
    nav.append(InlineKeyboardButton(text=f"Стр. {page + 1}/{pages}", callback_data="noop"))
    if page < pages - 1:
        nav.append(InlineKeyboardButton(text="➡️", callback_data=f"bank:transfer:list:{page + 1}"))
    if nav:
        buttons.append(nav)
    buttons.append([InlineKeyboardButton(text="✍️ Ввести username вручную", callback_data="bank:transfer_manual")])
    buttons.append([InlineKeyboardButton(text=t("bank.back"), callback_data="bank:menu")])
    await callback.message.answer(
        f"💸 Кому перевести? Всего пилотов: {len(users)}.\n"
        f"Выбери пилота из списка или введи username вручную:",
        reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons)
    )


@router.callback_query(F.data == "bank:transfer")
async def bank_transfer(callback: CallbackQuery):
    await callback.answer()
    await _recipient_page(callback, 0)


@router.callback_query(F.data.startswith("bank:transfer:list:"))
async def bank_transfer_page(callback: CallbackQuery):
    await callback.answer()
    try:
        page = int(callback.data.split(":")[3])
    except (ValueError, IndexError):
        page = 0
    await _recipient_page(callback, page)


@router.callback_query(F.data == "bank:transfer_manual")
async def bank_transfer_manual(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(BankStates.waiting_recipient)
    await callback.message.answer(
        "💸 Введи username игрока (без @, например: Ivanov):",
        reply_markup=cancel_keyboard()
    )


async def _blacklist_screen(callback):
    rows = await list_message_blocks(callback.from_user.id)
    buttons = []
    for r in rows:
        label = r['first_name'] or r['callsign'] or str(r['blocked_id'])
        if r['username']:
            label += f" (@{r['username']})"
        buttons.append([InlineKeyboardButton(
            text=f"❌ {label}", callback_data=f"bank:bl:del:{r['blocked_id']}")])
    buttons.append([InlineKeyboardButton(text=t("blacklist.add_btn"), callback_data="bank:bl:add")])
    buttons.append([InlineKeyboardButton(text=t("bank.back"), callback_data="bank:menu")])
    text = t("blacklist.title") if rows else t("blacklist.empty")
    await callback.message.answer(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=buttons))


@router.callback_query(F.data == "bank:blacklist")
async def bank_blacklist(callback: CallbackQuery):
    await callback.answer()
    await _blacklist_screen(callback)


@router.callback_query(F.data == "bank:bl:add")
async def bank_blacklist_add(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.set_state(BankStates.waiting_blacklist_user)
    await callback.message.answer(t("blacklist.ask_username"), reply_markup=cancel_keyboard())


@router.callback_query(F.data.startswith("bank:bl:del:"))
async def bank_blacklist_del(callback: CallbackQuery):
    await callback.answer()
    blocked_id = int(callback.data.split(":")[3])
    await remove_message_block(callback.from_user.id, blocked_id)
    await callback.message.answer(t("blacklist.removed"))
    await _blacklist_screen(callback)


@router.message(BankStates.waiting_blacklist_user, ~F.text.func(is_main_menu_text))
async def process_blacklist_user(message: Message, state: FSMContext):
    username = message.text.strip()
    if not username or username == "Отмена":
        await state.clear()
        await message.answer("Операция отменена", reply_markup=await main_menu_kb(message.from_user.id))
        return

    target = None
    for u in await get_all_users():
        if u['username'] and u['username'].lower() == username.lower().lstrip('@'):
            target = u
            break
    if not target:
        await message.answer(t("blacklist.not_found"))
        return

    await state.clear()
    result = await add_message_block(message.from_user.id, target['user_id'])
    key = {
        'ok': "blacklist.added",
        'exists': "blacklist.already",
        'self': "blacklist.self",
        'exempt': "blacklist.exempt",
    }[result]
    await message.answer(t(key), reply_markup=await main_menu_kb(message.from_user.id))


async def set_recipient(message, state, target):
    if target['user_id'] == message.from_user.id:
        await message.answer("❌ Нельзя перевести самому себе")
        return
    await state.update_data(recipient_id=target['user_id'], recipient_name=target['first_name'])
    await state.set_state(BankStates.waiting_amount)
    text = (
        f"Получатель: {target['first_name']} (@{target['username']})\n"
        f"Введи сумму в Нордмарках:"
    )
    if await user_is_tourist(target['user_id']):
        text = (
            f"Получатель: {target['first_name']} (@{target['username']}) — 🗺 турист\n"
            f"Его счёт ограничен {TOURIST_BALANCE_LIMIT} НМ.\n"
            f"Если сумма превысит лимит, перевод не пройдёт и средства вернутся к тебе.\n\n"
            f"Введи сумму в Нордмарках:"
        )
    await message.answer(text, reply_markup=cancel_keyboard())


@router.callback_query(F.data.startswith("bank:pickrecipient:"))
async def bank_pick_recipient(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    user_id = int(callback.data.split(":")[2])
    if user_id == callback.from_user.id:
        await callback.message.answer("❌ Нельзя перевести самому себе")
        return
    target = await get_user(user_id)
    if not target:
        await callback.message.answer("❌ Пользователь не найден.")
        return
    await set_recipient(callback.message, state, target)


@router.callback_query(F.data == "bank:menu")
async def bank_menu_cb(callback: CallbackQuery):
    await callback.answer()
    user = await get_user(callback.from_user.id)
    if not user:
        await callback.message.answer("Сначала нажми /start")
        return
    await callback.message.answer(
        await bank_menu_text(callback.from_user.id),
        reply_markup=bank_keyboard()
    )


async def bank_taxes_text(user_id: int) -> str:
    """Все действующие налоговые ставки: отчёты (с личной скидкой), продажи, контракты, жильё."""
    base = await get_report_tax_percent()
    personal = await report_tax_percent_for(user_id)
    lines = [t("bank.taxes_title"), "", t("bank.taxes_report", base=base)]
    if personal != base:
        lines.append(t("bank.taxes_report_personal", pct=personal, minimum=AWARD_MIN_REPORT_TAX))
    lines.append(t("bank.taxes_sale", pct=await get_sale_tax_percent()))
    lines.append(t("bank.taxes_contract", pct=MC.TAX_PERCENT))
    lines.append("")
    lines.append(t("bank.taxes_housing_title"))
    for key in HOUSING_ORDER:
        name = HOUSING_TYPES[key]["name"]
        rate = HOUSING_TAX.get(key, 0)
        if rate:
            lines.append(t("bank.taxes_housing_line", name=name, rate=rate))
        else:
            lines.append(t("bank.taxes_housing_free", name=name))
    lines.append("")
    lines.append(t("bank.taxes_footer"))
    return "\n".join(lines)


@router.callback_query(F.data == "bank:taxes")
async def bank_taxes(callback: CallbackQuery):
    await callback.answer()
    if not await get_user(callback.from_user.id):
        return
    await callback.message.answer(
        await bank_taxes_text(callback.from_user.id),
        reply_markup=InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text=t("bank.back"), callback_data="bank:menu")],
        ]),
    )


@router.callback_query(F.data == "bank:treasury")
async def bank_treasury(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    balance = await get_treasury_balance()
    await state.set_state(BankStates.waiting_treasury_amount)
    await callback.message.answer(
        f"🏛️ КАЗНА НОРДХАЙМА\n\n"
        f"Текущий баланс: {balance} {plural_nordmark(balance)}\n\n"
        f"Пожертвовать в казну? Введи сумму:",
        reply_markup=cancel_keyboard()
    )


@router.message(BankStates.waiting_treasury_amount, ~F.text.func(is_main_menu_text))
async def process_treasury_amount(message: Message, state: FSMContext):
    text = message.text.strip()
    if text == "Отмена":
        await state.clear()
        await message.answer("Операция отменена", reply_markup=await main_menu_kb(message.from_user.id))
        return

    try:
        amount = int(text)
    except ValueError:
        await message.answer("❌ Введи число (целое количество Нордмарок):")
        return

    if amount <= 0:
        await message.answer("❌ Сумма должна быть больше нуля")
        return

    sender = await get_user(message.from_user.id)
    if sender['nordmarks'] < amount:
        await message.answer(f"❌ Недостаточно средств. Баланс: {sender['nordmarks']} НМ")
        return

    await transfer_to_treasury(
        message.from_user.id,
        amount,
        f"Пожертвование от {message.from_user.first_name}"
    )
    await log_activity(message.from_user.id, "treasury_donate", f"{amount} НМ в казну")
    new_balance = await get_treasury_balance()
    await state.clear()
    await message.answer(
        f"✅ Пожертвование принято!\n"
        f"Сумма: {amount} НМ\n"
        f"Баланс казны: {new_balance} НМ",
        reply_markup=await main_menu_kb(message.from_user.id)
    )


@router.message(BankStates.waiting_recipient, ~F.text.func(is_main_menu_text))
async def process_recipient(message: Message, state: FSMContext):
    username = message.text.strip()
    if not username or username == "Отмена":
        await state.clear()
        await message.answer("Операция отменена", reply_markup=await main_menu_kb(message.from_user.id))
        return

    users = await get_all_users()
    target = None
    for u in users:
        if u['username'] and u['username'].lower() == username.lower():
            target = u
            break

    if not target:
        await message.answer("❌ Пользователь не найден. Попробуй ещё раз:")
        return

    await set_recipient(message, state, target)


@router.message(BankStates.waiting_amount, ~F.text.func(is_main_menu_text))
async def process_amount(message: Message, state: FSMContext):
    text = message.text.strip()
    if text == "Отмена":
        await state.clear()
        await message.answer("Операция отменена", reply_markup=await main_menu_kb(message.from_user.id))
        return

    try:
        amount = int(text)
    except ValueError:
        await message.answer("❌ Введи число (целое количество Нордмарок):")
        return

    if amount <= 0:
        await message.answer("❌ Сумма должна быть больше нуля")
        return

    data = await state.get_data()
    sender = await get_user(message.from_user.id)
    if sender['nordmarks'] < amount:
        await message.answer(f"❌ Недостаточно средств. Баланс: {sender['nordmarks']} НМ")
        return

    recipient = await get_user(data['recipient_id'])
    if recipient and await user_is_tourist(recipient['user_id']):
        remaining = TOURIST_BALANCE_LIMIT - recipient['nordmarks']
        if remaining <= 0:
            await state.clear()
            await message.answer(
                f"❌ У туриста {recipient['first_name']} уже достигнут лимит счёта "
                f"({TOURIST_BALANCE_LIMIT} НМ). Перевод отменён — средства возвращены.",
                reply_markup=await main_menu_kb(message.from_user.id)
            )
            return
        if amount > remaining:
            await message.answer(
                f"⚠️ {recipient['first_name']} — турист, счёт ограничен {TOURIST_BALANCE_LIMIT} НМ.\n"
                f"Сейчас у него {recipient['nordmarks']} НМ, свободно до лимита {remaining} НМ.\n"
                f"Сумма {amount} НМ превысит лимит. Введи сумму не больше {remaining} НМ:"
            )
            return

    await state.update_data(amount=amount)
    await state.set_state(BankStates.waiting_message)
    await message.answer(
        "📨 Сообщение получателю (до 40 символов).\n"
        "Отправь «Пропустить», чтобы перевести без сообщения:",
        reply_markup=cancel_keyboard()
    )


@router.message(BankStates.waiting_message, ~F.text.func(is_main_menu_text))
async def process_message(message: Message, state: FSMContext):
    text = message.text.strip()
    if text in ("Отмена", "Пропустить", "Без сообщения", "-"):
        text = ""
    elif len(text) > 40:
        await message.answer("❌ Сообщение длиннее 40 символов. Сократи и пришли ещё раз:")
        return

    data = await state.get_data()
    recipient_id = data['recipient_id']
    recipient_name = data.get('recipient_name', recipient_id)
    amount = data['amount']
    sender = await get_user(message.from_user.id)

    if not sender or sender['nordmarks'] < amount:
        await state.clear()
        await message.answer(
            f"❌ Недостаточно средств. Баланс: {sender['nordmarks'] if sender else 0} НМ",
            reply_markup=await main_menu_kb(message.from_user.id)
        )
        return

    muted_text = ""
    if text and await message_block_applies(recipient_id, message.from_user.id):
        muted_text = text
        text = ""
        await log_action(message.from_user.id, "message_blocked", recipient_id,
                         f"перевод {amount} НМ, текст: {muted_text}")

    sender_label = sender['first_name'] or f"#{message.from_user.id}"
    if sender.get('username'):
        sender_label += f" (@{sender['username']})"
    description = f"Перевод от {sender_label}"
    if text:
        description += f": {text}"

    recipient = await get_user(recipient_id)
    if recipient and await user_is_tourist(recipient['user_id']):
        if recipient['nordmarks'] + amount > TOURIST_BALANCE_LIMIT:
            await state.clear()
            await message.answer(
                f"❌ Перевод отменён: у туриста {recipient['first_name']} счёт ограничен "
                f"{TOURIST_BALANCE_LIMIT} НМ. Сейчас у него {recipient['nordmarks']} НМ.\n"
                f"Средства возвращены — твой баланс: {sender['nordmarks']} НМ.",
                reply_markup=await main_menu_kb(message.from_user.id)
            )
            return

    from database.db import fines_block_text
    blocked = await fines_block_text(message.from_user.id)
    if blocked:
        await state.clear()
        await message.answer(blocked, reply_markup=await main_menu_kb(message.from_user.id))
        return

    await transfer_nordmarks(
        message.from_user.id,
        recipient_id,
        amount,
        description
    )
    await log_activity(message.from_user.id, "bank_transfer_out",
                       f"{amount} НМ -> @{data.get('recipient_name', recipient_id)}")
    await log_activity(recipient_id, "bank_transfer_in",
                       f"+{amount} НМ от @{message.from_user.username or message.from_user.id}")

    # Оповещение получателю
    note = f"💸 Тебе перевели {amount} {plural_nordmark(amount)}!\nОт: {sender_label}"
    if text:
        note += f"\n📨 Сообщение: «{text}»"
    try:
        await message.bot.send_message(recipient_id, note)
    except Exception:
        pass

    await state.clear()
    reply = (
        f"✅ Перевод выполнен!\n"
        f"Сумма: {amount} НМ\n"
        f"Получатель: {recipient_name}"
    )
    if text:
        reply += f"\n📨 Сообщение: «{text}»"
    if muted_text:
        reply += f"\n🚫 {t('blacklist.muted_notice')}"
    await message.answer(reply, reply_markup=await main_menu_kb(message.from_user.id))


async def _fines_screen(uid: int):
    """Текст и клавиатура раздела «Штрафы» для пилота."""
    from database.db import get_active_fines, fine_charge_base
    from utils.localization import t
    fines = await get_active_fines(uid)
    rows = []
    if not fines:
        text = t("fines.title") + "\n\n" + t("fines.none")
    else:
        lines = [t("fines.title"), ""]
        for f in fines:
            lines.append(t("fines.line", id=f["id"], left=f["amount_left"],
                           total=f["amount_total"], reason=f["reason"]))
            rows.append([InlineKeyboardButton(text=t("fines.btn_pay_all", left=f["amount_left"]),
                                              callback_data=f"fine:payall:{f['id']}")])
            rows.append([InlineKeyboardButton(text=t("fines.btn_pay_part"),
                                              callback_data=f"fine:part:{f['id']}")])
            lines.append("")
        text = "\n".join(lines).rstrip()
    rows.append([InlineKeyboardButton(text=t("bank.back_to_city"), callback_data="city:menu")])
    return text, InlineKeyboardMarkup(inline_keyboard=rows)


@router.callback_query(F.data == "bank:fines")
async def bank_fines(callback: CallbackQuery, state: FSMContext):
    await callback.answer()
    await state.clear()
    text, kb = await _fines_screen(callback.from_user.id)
    await callback.message.answer(text, reply_markup=kb)


def _fine_result_text(code: str, fine_id: int, taken: int) -> str:
    from utils.localization import t
    return t("fines." + code, id=fine_id, taken=taken)


@router.callback_query(F.data.startswith("fine:payall:"))
async def bank_fine_pay_all(callback: CallbackQuery):
    from database.db import pay_fine
    await callback.answer()
    fine_id = int(callback.data.split(":")[2])
    ok, code, taken = await pay_fine(callback.from_user.id, fine_id)
    await callback.message.answer(_fine_result_text(code, fine_id, taken))
    text, kb = await _fines_screen(callback.from_user.id)
    await callback.message.answer(text, reply_markup=kb)


@router.callback_query(F.data.startswith("fine:part:"))
async def bank_fine_pay_part(callback: CallbackQuery, state: FSMContext):
    from utils.localization import t
    await callback.answer()
    fine_id = int(callback.data.split(":")[2])
    await state.set_state(BankStates.waiting_fine_amount)
    await state.update_data(fine_id=fine_id)
    await callback.message.answer(t("fines.ask_amount", id=fine_id), reply_markup=cancel_keyboard())


@router.message(BankStates.waiting_fine_amount)
async def bank_fine_amount(message: Message, state: FSMContext):
    from database.db import pay_fine
    from utils.localization import t
    text = (message.text or "").strip()
    if text == "Отмена" or text.lower() == "/cancel":
        await state.clear()
        await message.answer("Операция отменена", reply_markup=await main_menu_kb(message.from_user.id))
        return
    if not text.isdigit() or int(text) <= 0:
        await message.answer(t("fines.bad_amount"), reply_markup=cancel_keyboard())
        return
    data = await state.get_data()
    await state.clear()
    fine_id = int(data["fine_id"])
    ok, code, taken = await pay_fine(message.from_user.id, fine_id, int(text))
    await message.answer(_fine_result_text(code, fine_id, taken))
    screen, kb = await _fines_screen(message.from_user.id)
    await message.answer(screen, reply_markup=kb)


@router.callback_query(F.data.startswith("bank:history"))
async def bank_history(callback: CallbackQuery):
    """История транзакций с постраничным листанием (15 записей на страницу)."""
    parts = callback.data.split(":")
    page = int(parts[2]) if len(parts) > 2 and parts[2].lstrip('-').isdigit() else 0
    page = max(0, page)
    PER_PAGE = 15
    await callback.answer()
    txns, has_next = await get_transactions_history(
        callback.from_user.id, page=page, per_page=PER_PAGE)

    if not txns:
        await callback.message.answer(t("bank.no_txns"))
        return

    text = t("bank.history_title", page=page + 1)
    for tx in txns:
        me = callback.from_user.id
        incoming = tx['to_user'] == me and tx['from_user'] != me
        sign = "+" if incoming else "-"

        # «Покупка» — только когда покупаешь товары/вещи; всё остальное движение
        # средств подписывается как «Списание» или «Зачисление».
        if tx['tx_type'] == "shop_purchase":
            label = "🛒 Покупка"
        elif tx['tx_type'] == "shop_sale":
            label = "💵 Продажа товара"
        elif incoming:
            label = "📥 Зачисление средств"
        else:
            label = "📤 Списание средств"

        date_str = tx['created_at'][:16] if tx['created_at'] else ""
        text += f"{date_str} {label}: {sign}{abs(tx['amount'])} НМ\n"
        if tx['description']:
            text += f"  {tx['description']}\n"

    from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
    rows = []
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text=t("bank.newer"), callback_data=f"bank:history:{page - 1}"))
    rows.append([InlineKeyboardButton(text=f"• {page + 1} •", callback_data="bank:noop")])
    if has_next:
        nav.append(InlineKeyboardButton(text=t("bank.older"), callback_data=f"bank:history:{page + 1}"))
    rows.append(nav)
    rows.append([InlineKeyboardButton(text=t("bank.back"), callback_data="bank:menu")])
    await callback.message.answer(text, reply_markup=InlineKeyboardMarkup(inline_keyboard=rows))


@router.callback_query(F.data == "bank:noop")
async def bank_noop(callback: CallbackQuery):
    await callback.answer()
