"""Smoke v0.43.35: исправления и поле «пол».

Проверяет:
1. Рецепты: носитель (свиток) отмечается «изучено», когда рецепт уже выучен
   (recipe_item_already_learned); до изучения — False.
2. Статус «Турист»: у рекрута (не турист) он не предлагается для показа
   (visible_user_statuses) и не возвращается как выбранный (get_selected_status).
   У настоящего туриста — остаётся как был.
3. Пол: поле users.gender сохраняется, pick_by_gender выбирает форму, кнопка профиля
   показывает значение.

Запуск: .venv\\Scripts\\python.exe smoke_250.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke250.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

U_RECRUIT = 886001
U_TOURIST = 886002
U_GENDER = 886003


async def run():
    from database.db import (init_db, close_db, add_user, update_user, get_user,
                             ensure_base_status, ensure_recipe_shop_items,
                             get_item_by_name, get_db, learn_recipe,
                             recipe_item_already_learned, RECIPE_ITEM_PREFIX,
                             visible_user_statuses, get_selected_status,
                             set_selected_status, get_status_by_tag, create_status,
                             grant_status, user_is_tourist)
    from utils.helpers import pick_by_gender
    from keyboards.keyboards import profile_keyboard

    from database.db import ensure_recipes
    await init_db()
    await ensure_recipes()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        # 1. Рецепты
        await ensure_recipe_shop_items()
        await add_user(U_RECRUIT, "s250_recruit", "Рекрут", "")
        conn = await get_db()
        cur = await conn.execute("SELECT * FROM recipes WHERE name = ?", ("Жареный сиг",))
        recipe = await cur.fetchone()
        item = await get_item_by_name(RECIPE_ITEM_PREFIX + "Жареный сиг")
        check("рецепт и предмет-свиток существуют", bool(recipe) and bool(item))
        if recipe and item:
            check("до изучения рецепт не отмечен",
                  not await recipe_item_already_learned(U_RECRUIT, item))
            await learn_recipe(U_RECRUIT, recipe['id'])
            check("после изучения свиток отмечен «изучено»",
                  await recipe_item_already_learned(U_RECRUIT, item))
            check("у другого игрока свиток не отмечен",
                  not await recipe_item_already_learned(U_TOURIST, item))
        if recipe and item:
            from database.db import recipe_unit_sell_value
            from config import RECIPE_SCRAP_PRICE
            check("выученная копия продаётся за RECIPE_SCRAP_PRICE",
                  await recipe_unit_sell_value(U_RECRUIT, dict(item, sell_price=0)) == RECIPE_SCRAP_PRICE)
            check("выученная копия не ниже своей sell_price",
                  await recipe_unit_sell_value(U_RECRUIT, dict(item, sell_price=160)) == 160)
            check("невыученная копия без цены не продаётся",
                  await recipe_unit_sell_value(U_TOURIST, dict(item, sell_price=0)) == 0)
        check("не-рецепт не отмечается",
              not await recipe_item_already_learned(U_RECRUIT, {"id": 0, "name": "Яблоко", "category": "consumable"}))

        # 2. Статус «Турист» у рекрута
        await add_user(U_TOURIST, "s250_tourist", "Турист", "")
        await ensure_base_status(U_TOURIST)
        check("новый игрок — турист", await user_is_tourist(U_TOURIST))
        tourist_ids = {s['id'] for s in await visible_user_statuses(U_TOURIST)
                       if s['access_tag'] == 'tourist'}
        check("турист видит свой статус «Турист»", bool(tourist_ids))

        await ensure_base_status(U_RECRUIT)
        recruit = await get_status_by_tag("recruit")
        if not recruit:
            _, rid = await create_status("Рекрут", "recruit", "Пилот-рекрут", sort_order=1)
            recruit = await get_status_by_tag("recruit") or {"id": rid}
        await grant_status(U_RECRUIT, recruit['id'])
        tourist_row = await get_status_by_tag("tourist")
        await set_selected_status(U_RECRUIT, tourist_row['id'])
        check("рекрут — не турист", not await user_is_tourist(U_RECRUIT))
        visible = await visible_user_statuses(U_RECRUIT)
        check("рекрут не видит статус «Турист» для выбора",
              all(s['access_tag'] != 'tourist' for s in visible))
        selected = await get_selected_status(U_RECRUIT)
        check("рекрут с выбранным «Турист» показывает не «Турист»",
              selected is not None and selected['access_tag'] != 'tourist')

        # 3. Пол
        await add_user(U_GENDER, "s250_gender", "Пол", "")
        check("пол по умолчанию не задан", (await get_user(U_GENDER))['gender'] is None)
        await update_user(U_GENDER, gender='f')
        check("пол сохранён", (await get_user(U_GENDER))['gender'] == 'f')
        check("pick_by_gender: женский", pick_by_gender('f', 'пилот', 'пилотка') == 'пилотка')
        check("pick_by_gender: мужской", pick_by_gender('m', 'пилот', 'пилотка') == 'пилот')
        check("pick_by_gender: без пола — мужская форма",
              pick_by_gender(None, 'пилот', 'пилотка') == 'пилот')
        kb = profile_keyboard(gender='f')
        texts = [b.text for row in kb.inline_keyboard for b in row]
        check("кнопка пола показывает «Женский»",
              any("Пол" in x and "Женский" in x for x in texts))
        kb_none = profile_keyboard()
        texts_none = [b.text for row in kb_none.inline_keyboard for b in row]
        check("без пола кнопка «не указан»",
              any("не указан" in x for x in texts_none))
    finally:
        await close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
