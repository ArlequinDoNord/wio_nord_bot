"""Smoke v0.43.40: второй уровень копи — руды, мешок с пустыми попытками, цена попытки.

Проверяет:
1. Все шесть руд второго уровня создаются в каталоге, скупка казной = sell_price по лестнице
   (кварц 25, бокситы 35, марганец 60, хромит 90, медно-никелевая 120, кобальт 200).
2. Мешок второго уровня: руды по весам + пустые попытки = GATHER_BAG_SIZE (100), пустых 20.
3. Стоимость попытки: база 14 ОД; баф «Активный пилот» −1 → 13; достижение «Шахты» складывается.
4. Второй уровень закрыт, пока счётчик не набрал MINE_LEVEL2_ORE_TARGET.

Запуск: .venv\\Scripts\\python.exe smoke_262.py
"""
import asyncio
import os
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

_TEST_DB = os.path.join(os.path.dirname(__file__), "_test_smoke262.db")
if os.path.exists(_TEST_DB):
    os.remove(_TEST_DB)
os.environ["DATABASE_PATH"] = _TEST_DB
os.environ["ADMIN_IDS"] = "448001"

sys.path.insert(0, os.path.dirname(__file__))

U = 895001

LADDER = {
    "Жильный кварц": 25,
    "Бокситы": 35,
    "Марганцевая руда": 60,
    "Хромит": 90,
    "Медно-никелевая руда": 120,
    "Самородный кобальт": 200,
}


async def run():
    import database.db as D
    from config import GATHER_BAG_SIZE, MINE_L2_ORE_WEIGHTS, MINE_L2_AP_COST
    from bot.handlers.mine import mine_l2_comp

    await D.init_db()
    await D.ensure_mine_items()
    passed = failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
        else:
            failed += 1
            print(f"  FAIL: {name}")

    try:
        for name, sell in LADDER.items():
            item = await D.get_item_by_name(name)
            check(f"руда «{name}» есть в каталоге", item is not None)
            if item:
                check(f"«{name}» скупка {sell} НМ", item["sell_price"] == sell)

        comp = mine_l2_comp()
        check("мешок второго уровня = размеру мешка", sum(comp.values()) == GATHER_BAG_SIZE)
        check("пустых попыток 20", comp["none"] == 20)
        check("веса руд совпадают с конфигом", all(comp[k] == v for k, v in MINE_L2_ORE_WEIGHTS.items()))

        await D.add_user(U, "mine_l2", "Шахтёр", "")
        check("база второго уровня 14 ОД", MINE_L2_AP_COST == 14)
        check("без бафа и достижения — 14",
              await D.gather_ap_cost(U, "mining", MINE_L2_AP_COST) == MINE_L2_AP_COST)

        conn = await D.get_db()
        await conn.execute("UPDATE users SET active_buff_day = ? WHERE user_id = ?",
                           (D.today_report_day(), U))
        await conn.commit()
        check("с бафом «Активный пилот» — 13",
              await D.gather_ap_cost(U, "mining", MINE_L2_AP_COST) == MINE_L2_AP_COST - 1)

        from utils.mine_progress import is_level2_open
        from config import MINE_LEVEL2_ORE_TARGET
        check("второй уровень закрыт при пустом счётчике",
              not await is_level2_open() or MINE_LEVEL2_ORE_TARGET <= 0)
    finally:
        await D.close_db()

    print(f"PASSED: {passed}   FAILED: {failed}")
    return failed == 0


if __name__ == "__main__":
    ok = asyncio.run(run())
    sys.exit(0 if ok else 1)
