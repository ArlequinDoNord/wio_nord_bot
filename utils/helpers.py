import os

from datetime import datetime, timedelta, timezone

from config import RARITY_LEVELS, RARITY_EMOJI
from utils.localization import all_button_labels

MOSCOW_TZ = timezone(timedelta(hours=3))

# Тексты reply-кнопок главного меню — нужны, чтобы FSM-хендлеры
# не перехватывали нажатия этих кнопок как ввод данных.
MAIN_MENU_TEXTS = {
    "Профиль",
    "Инвентарь",
    "Магазин",
    "Город",
    "🏠 Жильё",
    "📰 Новости Нордхайма",
    "📝 Сдать отчёт",
    "👑 Админ-панель",
    "🧱 Стена изречений",
} | all_button_labels()


def is_main_menu_text(text: str) -> bool:
    return text in MAIN_MENU_TEXTS


def row_get(row, key, default=None):
    """Безопасное чтение колонки из sqlite3.Row / dict (у Row нет .get())."""
    if row is None:
        return default
    try:
        return row[key]
    except (KeyError, IndexError, TypeError):
        return default


async def edit_message_safe(message, text: str, reply_markup=None):
    """Редактирует сообщение с учётом его типа.

    Для фото-сообщения меняет подпись (caption), иначе пытается
    заменить текст. Иначе Telegram падает с «there is no text in
    the message to edit», когда на фото-сообщении вызывают edit_text.
    """
    if message.photo:
        await message.edit_caption(caption=text, reply_markup=reply_markup)
    else:
        await message.edit_text(text, reply_markup=reply_markup)


async def edit_or_replace(message, text: str, markup=None):
    """Возврат к текстовому меню из фото-карточки: фото-сообщение нельзя
    превратить в текстовое через edit_text, поэтому удаляем его и шлём новое."""
    if getattr(message, 'photo', None):
        try:
            await message.delete()
        except Exception:
            pass
        await message.answer(text, reply_markup=markup)
        return
    await message.edit_text(text, reply_markup=markup)

# Периоды времени суток (по московскому времени):
DAWN = (8, 0, 8, 10)    # рассвет: 08:00–08:10
SUNSET = (19, 0, 19, 10)  # закат: 19:00–19:10


def pick_by_gender(gender, masc: str, fem: str) -> str:
    """Окончание/форма слова по полу пилота: fem для 'f', иначе masc (по умолчанию мужская)."""
    return fem if gender == 'f' else masc


def plural_nordmark(n: int) -> str:
    """Склонение слова «нордмарка» в зависимости от числа."""
    n_abs = abs(n)
    n10 = n_abs % 10
    n100 = n_abs % 100
    if n10 == 1 and n100 != 11:
        return "нордмарка"
    if 2 <= n10 <= 4 and not (12 <= n100 <= 14):
        return "нордмарки"
    return "нордмарок"


def plural_choose(n, forms: tuple) -> str:
    """Общая форма «1 бревно / 2 бревна / 5 брёвен» по правилам числительных.

    forms = (один, немного (2–4), много (5+, включая 11–14)). Работает и для
    именительного (2 бревна), и для винительного («распилить 2 бревна»), и для
    родительного (5 брёвен) — у неодушевлённых эти падежи совпадают.
    """
    n = abs(int(n or 0))
    n10 = n % 10
    n100 = n % 100
    if n10 == 1 and n100 != 11:
        return forms[0]
    if 2 <= n10 <= 4 and not (12 <= n100 <= 14):
        return forms[1]
    return forms[2]


def format_amount(amount: int) -> str:
    return f"{amount:,}".replace(",", " ")


def rarity_label(rarity: int) -> str:
    return RARITY_LEVELS.get(rarity, "Обычный")


def rarity_emoji(rarity: int) -> str:
    return RARITY_EMOJI.get(rarity, "⬜")


def category_label(category: str) -> str:
    from config import ITEM_CATEGORIES
    from utils.localization import STRINGS, t
    if f"cat.{category}" in STRINGS:
        return t(f"cat.{category}")
    if category.startswith("recipes_") and f"shop.rec.{category[8:]}" in STRINGS:
        return t(f"shop.rec.{category[8:]}")
    return ITEM_CATEGORIES.get(category, category)


def time_of_day_key(now: datetime | None = None) -> str:
    """Возвращает ключ времени суток по московскому времени (UTC+3).

    dawn   — 08:00–08:10
    day    — 08:10–19:00
    sunset — 19:00–19:10
    night  — 19:10–08:00
    """
    now = (now or datetime.now()).astimezone(MOSCOW_TZ)
    minutes = now.hour * 60 + now.minute

    dawn_start = DAWN[0] * 60 + DAWN[1]
    dawn_end = DAWN[2] * 60 + DAWN[3]
    sunset_start = SUNSET[0] * 60 + SUNSET[1]
    sunset_end = SUNSET[2] * 60 + SUNSET[3]

    if dawn_start <= minutes < dawn_end:
        return "dawn"
    if sunset_start <= minutes < sunset_end:
        return "sunset"
    if dawn_end <= minutes < sunset_start:
        return "day"
    return "night"


def resolve_image(base_key: str, now: datetime | None = None) -> str:
    """Собирает путь к картинке по базовому ключу и времени суток.

    Пример: "city/arkholm" -> "assets/img/city/arkholm_day.jpg"
    Если файла для текущего времени нет — откат на _day, затем на базовое имя.
    """
    candidates = [
        f"assets/img/{base_key}_{time_of_day_key(now)}.jpg",
        f"assets/img/{base_key}_day.jpg",
        f"assets/img/{base_key}.jpg",
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    return candidates[0]


# Сезоны для картинок, которые меняются по времени года (например, опушка леса):
# зимой — зимняя, летом — летняя. Месяцы заданы по московскому времени.
SEASON_MONTHS = (
    ((12, 1, 2), "winter"),
    ((3, 4, 5), "spring"),
    ((6, 7, 8), "summer"),
    ((9, 10, 11), "autumn"),
)


def season_key(now: datetime | None = None) -> str:
    """Ключ сезона по московскому времени: winter / spring / summer / autumn."""
    now = (now or datetime.now()).astimezone(MOSCOW_TZ)
    for months, key in SEASON_MONTHS:
        if now.month in months:
            return key
    return "summer"


def resolve_image_seasonal(base_key: str, now: datetime | None = None) -> str:
    """Картинка с учётом сезона и времени суток.

    Приоритет файлов (первый существующий и используется):
      <key>_<сезон>_<время>.jpg → <key>_<сезон>.jpg → <key>_<время>.jpg
      → <key>_day.jpg → <key>.jpg

    Пример: "city/forest_glade" зимой днём -> assets/img/city/forest_glade_winter_day.jpg
    """
    tod = time_of_day_key(now)
    season = season_key(now)
    candidates = [
        f"assets/img/{base_key}_{season}_{tod}.jpg",
        f"assets/img/{base_key}_{season}.jpg",
        f"assets/img/{base_key}_{tod}.jpg",
        f"assets/img/{base_key}_day.jpg",
        f"assets/img/{base_key}.jpg",
    ]
    for path in candidates:
        if os.path.isfile(path):
            return path
    return candidates[0]


# Локальные картинки товаров (когда у товара нет Telegram photo_file_id).
# Кладут в assets/img/<категория>/<имя>.jpg; ключ — точное название товара.
ITEM_LOCAL_PHOTOS = {
    "Сиг": "assets/img/fish/sig.jpg",
    "Муксун": "assets/img/fish/muksun.jpg",
    "Чир": "assets/img/fish/chir.jpg",
    "Налим": "assets/img/fish/nalim.jpg",
    "Жареный сиг": "assets/img/fish/fried_sig.jpg",
    "Жареный муксун": "assets/img/fish/fried_muksun.jpg",
    "Жареный чир": "assets/img/fish/fried_chir.jpg",
    "Жареный налим": "assets/img/fish/fried_nalim.jpg",
    "Мерцающий сом": "assets/img/fish/som.jpg",
    "Искрящийся угорь": "assets/img/fish/ugor.jpg",
    "Светящаяся форель": "assets/img/fish/forel.jpg",
    "Жареный сом": "assets/img/fish/fried_som.jpg",
    "Жареный угорь": "assets/img/fish/fried_ugor.jpg",
    "Жареный форель": "assets/img/fish/fried_forel.jpg",
    "Удочка из орешника": "assets/img/fish/rod.jpg",
    "Кусочек водорослей": "assets/img/fish/seaweed.jpg",
    "Хвост крысы": "assets/img/loot/rat_tail.jpg",
    "Лапка кристального паука": "assets/img/loot/spider_paw.jpg",
}


def item_local_photo(name: str):
    """Локальный файл картинки товара по имени товара (или None)."""
    path = ITEM_LOCAL_PHOTOS.get(name)
    if path and os.path.isfile(path):
        return path
    return None


def fish_weight_tier(weight: int) -> dict:
    """Параметры веса улова по индексу в БД (1=Мелкая, 2=Средняя, 3=Большая)."""
    from config import FISH_WEIGHTS
    tiers = FISH_WEIGHTS
    i = max(1, min(int(weight), len(tiers))) - 1
    return tiers[i]


def fish_sell_price(base_price: int) -> int:
    """Цена продажи рыбы за штуку: единая для всех уловов, вес не учитывается."""
    from config import FISH_UNIT_MULT, FISH_TREASURY_SALE_MULT
    return round(base_price * FISH_UNIT_MULT * FISH_TREASURY_SALE_MULT)
