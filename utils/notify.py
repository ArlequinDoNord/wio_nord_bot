"""Оповещения об игровых событиях в общую группу (NEWS_CHAT_ID).

Каждого игрока можно исключить из оповещений (флаг notify_enabled),
переключаемый в профиле — доступно со статуса «Ветеран» и выше.

Все тексты оповещений в общий чат намеренно обходятся БЕЗ точных цифр отчётов:
в группе видно только похвалу за мастерство, имена и названия наград.
"""

from aiogram import Bot

from database.db import get_db, get_user, get_news_chat
from config import ADMIN_IDS
from utils.localization import t as _t, t_user

# Пороги для похвалы за суточный отчёт (строго больше):
#   > MASTERY — «высокое мастерство», > ACE — «истинный Ас», иначе молчим.
NOTIFY_REPORT_MASTERY_TROOPS = 150
NOTIFY_REPORT_ACE_TROOPS = 300


async def player_display(user) -> str:
    """Имя или позывной пилота для красивой подписи."""
    if user is None:
        return "пилот"
    keys = user.keys() if hasattr(user, 'keys') else []
    try:
        username = user['username'] if 'username' in keys else None
    except (KeyError, IndexError):
        username = None
    if username:
        return f"@{username}"
    try:
        name = (user['first_name'] if 'first_name' in keys else '') or ''
    except (KeyError, IndexError):
        name = ''
    name = name.strip()
    if name:
        return name
    try:
        uid = user['user_id'] if 'user_id' in keys else None
    except (KeyError, IndexError):
        uid = None
    return f"#{uid}" if uid is not None else "пилот"


async def player_callsign_display(user) -> str:
    """Имя пилота для похвалы за рекордные отчёты: позывной, иначе @username.

    В общий чат при записи рекорда выводится игровой позывной (callsign), а не
    тег телеграма, если пилот его установил; иначе — @username, затем реальное имя.
    """
    if user is None:
        return "пилот"
    keys = user.keys() if hasattr(user, 'keys') else []
    try:
        callsign = user['callsign'] if 'callsign' in keys else None
    except (KeyError, IndexError):
        callsign = None
    if callsign and str(callsign).strip():
        return str(callsign).strip()
    return await player_display(user)


async def notifications_enabled(user_id: int) -> bool:
    user = await get_user(user_id)
    if not user:
        return True
    return bool(user['notify_enabled'] if 'notify_enabled' in user.keys() else 1)


async def notify(bot: Bot, text: str, user_id: int = None) -> bool:
    """Отправить игровое оповещение в общую группу (или в её топик).

    Куда именно — настройка «news_chat_id» + «news_topic_id» (см. get_news_chat):
    для супергруппы с форумом бот пишет в конкретный топик, иначе — в общий чат.

    Если пользователь отключил оповещения о себе — сообщение не отправляется.
    Ошибка отправки пишется в журнал (handle_error), а не проглатывается молча:
    иначе «нет оповещений» и «бот не имеет прав в чате» выглядят одинаково.

    Возвращает True только при реально отправленном сообщении — вызывающий по
    этому признаку решает, запоминать ли состояние (см. notify_release_update).
    """
    chat_id, topic_id = await get_news_chat()
    if not chat_id:
        return False
    if user_id is not None and not await notifications_enabled(user_id):
        return False
    try:
        await bot.send_message(chat_id, text, message_thread_id=topic_id)
        return True
    except Exception as e:
        from database.db import log_activity
        await log_activity(None, 'notify_failed', f"chat={chat_id} topic={topic_id}: {e}")
        return False


async def notify_user(bot: Bot, user_id: int, text: str) -> bool:
    """Личное служебное сообщение пилоту (назначение, статус, должность).

    В отличие от notify() это адресное событие для самого игрока, поэтому оно
    уходит в личку и НЕ зависит от флага notify_enabled: игрок должен узнать
    о своём назначении, даже если отключил оповещения о себе в общем чате.

    Ошибка (пилот не начинал диалог с ботом, заблокировал его) гасится молча —
    сбой личного уведомления не должен ломать основное действие.
    """
    if not user_id:
        return False
    try:
        await bot.send_message(user_id, text)
        return True
    except Exception:
        return False


async def _text_for(user_id, key: str, **fmt) -> str:
    """Текст на языке пилота user_id; без адресата — язык по умолчанию (ru)."""
    if user_id is None:
        return _t(key, **fmt)
    return await t_user(user_id, key, **fmt)


async def notify_t(bot: Bot, user_id, key: str, **fmt) -> bool:
    """Оповещение в общий чат на языке пилота user_id (см. notify)."""
    return await notify(bot, await _text_for(user_id, key, **fmt), user_id)


async def notify_user_t(bot: Bot, user_id: int, key: str, **fmt) -> bool:
    """Личное сообщение на языке получателя (см. notify_user)."""
    return await notify_user(bot, user_id, await _text_for(user_id, key, **fmt))


# Ключ settings с последней версией, объявленной в общем чате (см. notify_release_update).
RELEASE_ANNOUNCED_SETTING_KEY = "last_announced_version"

# Максимум слов сути релиза в оповещении — остальное обрезается многоточием.
RELEASE_NOTES_MAX_WORDS = 7


def release_notes_short(notes) -> str:
    """Суть релиза для оповещения: максимум RELEASE_NOTES_MAX_WORDS слов.

    Длинные заметки обрезаются по границе слова многоточием — в общем чате
    оповещение должно читаться с одного взгляда, подробности — в /changelog.
    """
    words = " ".join(str(notes or "").split()).split()
    if len(words) <= RELEASE_NOTES_MAX_WORDS:
        return " ".join(words)
    truncated = " ".join(words[:RELEASE_NOTES_MAX_WORDS]).rstrip(".,;:!?")
    return truncated + "…"


def release_update_text(version: str, notes: str) -> str:
    """Короткое релизное оповещение для общего чата: версия, суть, где подробности.

    Без команды-/ссылки `/changelog`: в общем чате Telegram она нерабочая и
    выглядит как сломанная кнопка — подробности смотрят прямо в боте.
    """
    return (
        f"🔄 Н.О.Р.Д. обновлён — v{version}\n"
        f"📝 {release_notes_short(notes)}\n"
        f"📄 Подробности смотри в боте."
    )


async def notify_release_update(bot: Bot) -> bool:
    """Сообщить в общий чат о новой версии бота — один раз на релиз.

    Сравнивает config.VERSION с последней объявленной версией в settings
    (ключ last_announced_version). Обычный рестарт/пересборка с той же версией
    молчит; смена версии (деплой) — шлёт короткое описание (VERSION_NOTES).

    Ключ записывается ТОЛЬКО после успешной отправки: если чат не настроен или
    бот без прав, оповещение уйдёт при следующем старте после настройки.
    Первый запуск (ключа ещё нет) объявляет текущую версию — фичу видно сразу.
    """
    from config import VERSION, VERSION_NOTES
    from database.db import get_setting, set_setting

    last = await get_setting(RELEASE_ANNOUNCED_SETTING_KEY)
    if last == VERSION:
        return False
    if not await notify(bot, release_update_text(VERSION, VERSION_NOTES)):
        return False
    await set_setting(RELEASE_ANNOUNCED_SETTING_KEY, VERSION)
    return True


NEWYEAR_START_SETTING_KEY = "newyear_start_announced"


def newyear_start_text() -> str:
    """Оповещение в общий чат о старте зимнего ивента (Ночь Перехода)."""
    return (
        "❄️ С Ночью Перехода, пилоты!\n"
        "Год Стального Волка завершает свой бег — наступает Год Сумеречного Ворона.\n"
        "Испокон веков в Нордхайме верили, что в Ночь Перехода, когда боги передают друг другу стражу, "
        "грань между мирами истончается. На улицах зажглись праздничные огни, в городе открыта "
        "новогодняя лотерея и доступны подарки — но будьте осторожны на вылазках: в сумерках между "
        "старым и новым годом уже шевелятся древние тайны."
    )


async def notify_newyear_start(bot: Bot) -> bool:
    """Оповещение о старте ивента — один раз (ключ settings newyear_start_announced)."""
    from database.db import get_setting, set_setting
    if await get_setting(NEWYEAR_START_SETTING_KEY):
        return False
    if not await notify(bot, newyear_start_text()):
        return False
    await set_setting(NEWYEAR_START_SETTING_KEY, "1")
    return True


PRIZE_TIER_NONE = 0
PRIZE_TIER_MASTERY = 1
PRIZE_TIER_ACE = 2


def praise_tier_for(day_total: int) -> int:
    """Уровень похвалы по накопленной сумме за сутки.

    Считается от суммы всех принятых отчётов за МСК-сутки, поэтому несколько
    отчётов складываются: 160 → «мастерство», а +200 сверху (350 за сутки) →
    «истинный Ас».
    """
    try:
        day_total = int(day_total)
    except (TypeError, ValueError):
        return PRIZE_TIER_NONE
    if day_total > NOTIFY_REPORT_ACE_TROOPS:
        return PRIZE_TIER_ACE
    if day_total > NOTIFY_REPORT_MASTERY_TROOPS:
        return PRIZE_TIER_MASTERY
    return PRIZE_TIER_NONE


def report_praise_text(display: str, amount: int):
    """Похвала за суточный отчёт. Без цифр — только ободряющая фраза.

    Ниже порогов возвращается None: обычные отчёты в общий чат не попадают.
    """
    return praise_tier_text(display, praise_tier_for(amount))


async def praise_text_for(user_id, display: str, tier: int):
    """Похвала на языке пилота (None — уровня нет)."""
    if tier >= PRIZE_TIER_ACE:
        return await _text_for(user_id, "notify.praise.ace", who=display)
    if tier >= PRIZE_TIER_MASTERY:
        return await _text_for(user_id, "notify.praise.mastery", who=display)
    return None


def praise_tier_text(display: str, tier: int):
    """Текст похвалы для заданного уровня (None — уровня нет)."""
    if tier >= PRIZE_TIER_ACE:
        return f"🏆 {display} проявляет характер истинного Аса!"
    if tier >= PRIZE_TIER_MASTERY:
        return f"⚡ {display} показал высокое мастерство!"
    return None


async def notify_report_praise(bot: Bot, pilot, user_id: int = None, day_total: int = None,
                               day: str = None):
    """Похвала за суточный отчёт по накопленной сумме за отчётные сутки.

    Уровень считается по сумме всех принятых отчётов за сутки, а не по одному
    отчёту. За сутки один уровень отправляется только один раз: переход на
    следующий (накопил свыше 300 за день) приходит повторным оповещением, отчёт
    ниже порога молчит.

    day — отчётные сутки 'YYYY-MM-DD' САМОГО одобряемого отчёта. Когда отчёт
    сдан вчера (после 10:00), а одобряется сегодня, без этого дня «сегодняшняя»
    сумма была бы пустой и похвала терялась бы.

    day_total — переопределение суммы за сутки (для тестов).
    """
    from database.db import report_day_credited_total, get_report_notify_tier, bump_report_notify_tier

    uid = user_id if user_id is not None else getattr(pilot, "id", None)
    if uid is None:
        return False
    if day_total is None:
        day_total = await report_day_credited_total(uid, day=day)
    tier = praise_tier_for(day_total)
    if tier == PRIZE_TIER_NONE:
        return False
    if tier <= await get_report_notify_tier(uid, day=day):
        return False
    text = await praise_text_for(uid, await player_callsign_display(pilot), tier)
    if not text:
        return False
    await notify(bot, text, uid)
    await bump_report_notify_tier(uid, tier, day=day)
    return True


async def notify_award(bot: Bot, pilot, award_title: str, user_id: int = None):
    """Оповещение о выдаче любой награды: «@pilot награждён: Название»."""
    title = (award_title or "").strip() or await _text_for(user_id, "notify.award.untitled")
    await notify(bot, await _text_for(user_id, "notify.award", who=await player_display(pilot), title=title),
                 user_id)


async def treasury_staff_ids() -> list:
    """Telegram-id суперадминов и минфина (для уведомлений о казне)."""
    ids = set(ADMIN_IDS)
    db = await get_db()
    cursor = await db.execute(
        "SELECT DISTINCT telegram_id FROM user_roles WHERE role = 'finance_admin'"
    )
    for row in await cursor.fetchall():
        ids.add(row['telegram_id'])
    return list(ids)


async def notify_treasury_shortage(bot: Bot, total_shortage: int, details: list):
    """Сообщить суперадмину и минфину о нехватке казны на зарплаты.

    details — список кортежей (user_id, amount_owed) тех, кому не хватило.
    """
    if total_shortage <= 0 or not details:
        return
    for tg_id in await treasury_staff_ids():
        lines = [await _text_for(tg_id, "notify.treasury.head", total=total_shortage)]
        for uid, amt in details[:15]:
            u = await get_user(uid)
            name = await player_display(u)
            lines.append(await _text_for(tg_id, "notify.treasury.debtor", name=name, amt=amt))
        if len(details) > 15:
            lines.append(await _text_for(tg_id, "notify.treasury.more", n=len(details) - 15))
        try:
            await bot.send_message(tg_id, "\n".join(lines))
        except Exception:
            pass