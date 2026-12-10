"""Smoke 300: локализация клан-кухни (ключи ck.*), оба языка.

Проверяет:
1. Каждый ключ ck.* есть и в ru, и в en, и не пуст.
2. Английский текст отличается от русского (перевод реально заведён).
3. Форматирование с параметрами работает на обоих языках.
4. Ключи ck.* не попадают в фильтр кнопок меню (префикс в _NOT_MENU_PREFIXES).

Запуск: .venv\\Scripts\\python.exe smoke_300.py
"""
import os
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

sys.path.insert(0, os.path.dirname(__file__))


def run() -> int:
    from utils import localization as L

    passed = 0
    failed = 0

    def check(name, cond):
        nonlocal passed, failed
        if cond:
            passed += 1
            print(f"  ok   {name}")
        else:
            failed += 1
            print(f"  FAIL {name}")

    keys = [k for k in L.STRINGS if k.startswith("ck.")]
    check(f"ключей ck.* заведено: {len(keys)}", len(keys) >= 15)
    for k in keys:
        entry = L.STRINGS[k]
        check(f"{k}: есть ru и en", bool(entry.get("ru")) and bool(entry.get("en")))
        check(f"{k}: en отличается от ru", entry.get("en") != entry.get("ru"))

    tok = L._current
    try:
        for lang in ("en", "ru"):
            token = tok.set(lang)
            try:
                check(f"{lang}: ck.cut.one форматируется",
                      "3" in L.t("ck.cut.one", item="Щука", qty=3) and "Щука" in L.t("ck.cut.one", item="Щука", qty=3))
                check(f"{lang}: ck.btn.cook форматируется", "5" in L.t("ck.btn.cook", time=5))
                head = L.t("ck.cut.header", title="X", clan="Y")
                check(f"{lang}: ck.cut.header форматируется", "X" in head and "Y" in head)
            finally:
                tok.reset(token)
    except Exception as e:  # noqa: BLE001
        check(f"форматирование не падает: {e}", False)

    check("ck.* исключены из кнопок меню", all(k.startswith(L._NOT_MENU_PREFIXES) for k in keys))

    # Раздел: экраны клан-холла (библиотека, душевые, дерево, сад, лавка, здание/комната).
    import re
    new_keys = [k for k in L.STRINGS if k.startswith(("ck.lib.", "ck.bld.", "ck.house.", "ck.shop."))]
    check(f"новых ключей клан-холла заведено: {len(new_keys)}", len(new_keys) >= 130)
    for k in new_keys:
        entry = L.STRINGS[k]
        ru, en = entry.get("ru") or "", entry.get("en") or ""
        check(f"{k}: есть ru и en", bool(ru) and bool(en))
        check(f"{k}: en отличается от ru", en != ru)
        check(f"{k}: плейсхолдеры ru и en совпадают",
              sorted(re.findall(r"\{(\w+)\}", ru)) == sorted(re.findall(r"\{(\w+)\}", en)))
    shop_card = L.STRINGS["ck.shop.card"]
    check("ck.shop.card: в ru и en есть все поля", all(
        "{" + f + "}" in shop_card["ru"] and "{" + f + "}" in shop_card["en"]
        for f in ("name", "price", "avail", "limit_text", "left", "desc")))

    # Раздел: склад/взносы, строительство, расширения и уведомления клан-холла.
    import re
    new_keys = [k for k in L.STRINGS if k.startswith(("ck.store.", "ck.hall.", "ck.exp.", "ck.notify."))]
    check(f"ключей склада/строительства/расширений/уведомлений заведено: {len(new_keys)}",
          len(new_keys) >= 90)
    for k in new_keys:
        entry = L.STRINGS[k]
        ru, en = entry.get("ru") or "", entry.get("en") or ""
        check(f"{k}: есть ru и en", bool(ru) and bool(en))
        check(f"{k}: en отличается от ru", en != ru)
        check(f"{k}: плейсхолдеры ru и en совпадают",
              sorted(re.findall(r"\{(\w+)\}", ru)) == sorted(re.findall(r"\{(\w+)\}", en)))
    tok2 = L._current
    token2 = tok2.set("en")
    try:
        check("en: ck.notify.built форматируется",
              "Test" in L.t("ck.notify.built", clan="Test", bname="Test"))
        check("en: ck.store.wd_item форматируется",
              "7" in L.t("ck.store.wd_item", name="X", stored=7, have=1))
    finally:
        tok2.reset(token2)

    print(f"\nИТОГО: {passed} ok, {failed} FAIL")
    return 1 if failed else 0


if __name__ == "__main__":
    _code = 0
    try:
        _code = run()
    except Exception:
        import traceback
        traceback.print_exc()
        _code = 1
    finally:
        sys.stdout.flush()
        sys.stderr.flush()
        os._exit(_code)
