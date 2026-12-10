"""Прогон смоуков в одном процессе (aiogram импортируется один раз) — основной раннер.

Между смоуками выгружаются только модули проекта (config, database, utils, bot, ...):
они читают DATABASE_PATH при импорте. Сторонние пакеты (aiogram, aiosqlite) остаются.
Упавший смоук перепроверяется в отдельном процессе с чистым окружением; такие смоуки
выводятся отдельным списком. Тестовые базы удаляются после каждого смоука.

Запуск:
    .venv\\Scripts\\python.exe tools/run_smokes.py                 # все смоуки
    .venv\\Scripts\\python.exe tools/run_smokes.py 285 286         # выбранные
    .venv\\Scripts\\python.exe tools/run_smokes.py --related       # затронутые незакоммиченными правками
    .venv\\Scripts\\python.exe tools/run_smokes.py --related origin/main
    .venv\\Scripts\\python.exe tools/run_smokes.py --parallel      # старый раннер (4 процесса), эталон
"""
from __future__ import annotations

import argparse
import asyncio
import contextlib
import io
import os
import runpy
import subprocess
import sys
import time

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOOLS = os.path.join(ROOT, "tools")
sys.path.insert(0, ROOT)
sys.path.insert(0, TOOLS)

from run_smokes_parallel import (  # noqa: E402  (фильтр и очистка общие со старым раннером)
    cleanup_smoke_db, collect_changed_files, find_smokes, parse_targets, related_to_changes,
)

ENV_AT_START = dict(os.environ)
# Смоук 166 подменяет asyncio.sleep глобально и не возвращает его. В общем процессе
# это ломало следующие смоуки (195 видел мгновенные паузы), поэтому восстанавливаем перед каждым.
REAL_SLEEP = asyncio.sleep
LAST_OUTPUT: dict = {}


def project_modules() -> list[str]:
    out = []
    for name, mod in list(sys.modules.items()):
        path = getattr(mod, "__file__", None)
        if path and os.path.abspath(path).startswith(ROOT + os.sep) and "\\.venv\\" not in path:
            out.append(name)
    return out


def run_isolated(num: int, path: str) -> tuple[bool, float, str]:
    """Перепроверка в отдельном процессе с окружением как при старте (смоуки меняют os.environ)."""
    t0 = time.time()
    res = subprocess.run([sys.executable, path], capture_output=True, text=True,
                         encoding="utf-8", errors="replace", cwd=ROOT, env=ENV_AT_START)
    cleanup_smoke_db(num)
    lines = [ln for ln in (res.stdout or "").splitlines() if ln.strip()]
    return res.returncode == 0, time.time() - t0, (lines[-1] if lines else "")


def run_one(num: int, path: str) -> tuple[bool, float, str]:
    for name in project_modules():
        del sys.modules[name]
    os.environ.clear()
    os.environ.update(ENV_AT_START)
    asyncio.sleep = REAL_SLEEP
    asyncio.set_event_loop(asyncio.new_event_loop())
    buf = io.StringIO()
    t0 = time.time()
    code = 0
    with contextlib.redirect_stdout(buf), contextlib.redirect_stderr(buf):
        try:
            runpy.run_path(path, run_name="__main__")
        except SystemExit as e:
            code = e.code if isinstance(e.code, int) else (0 if e.code is None else 1)
        except Exception as e:
            code = 1
            print(f"EXC {type(e).__name__}: {e}")
    dbmod = sys.modules.get("database.db")
    if dbmod is not None:
        try:
            asyncio.run(dbmod.close_db())
        except Exception:
            pass
    cleanup_smoke_db(num)
    LAST_OUTPUT["text"] = buf.getvalue()
    tail = [ln for ln in buf.getvalue().splitlines() if ln.strip()][-1:] or [""]
    return code == 0, time.time() - t0, tail[0]


def _exit_as_exception(code=0):
    # smoke_054 и smoke_126 завершаются через os._exit: в общем процессе это убило бы раннер.
    raise SystemExit(code)


def select_smokes(args) -> list[tuple[int, str]]:
    smokes = find_smokes()
    if args.related is not None:
        changed = collect_changed_files(args.related)
        if changed is None:
            raise SystemExit("Не удалось определить изменённые файлы (нужен git).")
        if not changed:
            print("Изменённых файлов нет — нечего прогонять по --related.")
            return []
        if {"config.py", "database/db.py"} & changed:
            print("⚠️ Изменён config.py или database/db.py: фильтр берёт ВСЕ смоуки.")
        else:
            smokes = [(n, p) for n, p in smokes if related_to_changes(p, changed)]
        print(f"После фильтра --related: {len(smokes)} шт.\n")
    if args.numbers:
        wanted = parse_targets(args.numbers)
        smokes = [(n, p) for n, p in smokes if n in wanted]
    if args.last:
        smokes = smokes[-args.last:]
    return smokes


def main() -> int:
    parser = argparse.ArgumentParser(description="Прогон смоуков N.O.R.D. в одном процессе.")
    parser.add_argument("numbers", nargs="*", help="номера или диапазоны (146 158-159); без них — все")
    parser.add_argument("--last", type=int, default=0, help="только последние N смоуков")
    parser.add_argument("--related", nargs="?", const="WORKING", default=None,
                        help="только затронутые незакоммиченными правками (без значения) "
                             "или правками относительно git-базы (например origin/main)")
    args = parser.parse_args()

    smokes = select_smokes(args)
    failed, rechecked = [], []
    t_all = time.time()
    real_exit = os._exit
    os._exit = _exit_as_exception
    try:
        for n, path in smokes:
            ok, dt, last = run_one(n, path)
            if not ok:
                rechecked.append(n)
                fails = [ln for ln in LAST_OUTPUT.get("text", "").splitlines()
                         if "FAIL" in ln or "Error" in ln or "EXC" in ln][:5]
                print(f"  в общем процессе: {fails or '(нет строк FAIL — см. код возврата)'}", flush=True)
                ok2, dt2, last2 = run_isolated(n, path)
                print(f"[{'OK  ' if ok2 else 'FAIL'}] smoke_{n:03d} ({dt + dt2:.1f}s, перепроверен отдельно) {last2}",
                      flush=True)
                if not ok2:
                    failed.append(n)
                continue
            print(f"[OK  ] smoke_{n:03d} ({dt:.1f}s) {last}", flush=True)
    finally:
        os._exit = real_exit
    print(f"\n===== СВОДКА =====\nПРОГОНОВ: {len(smokes)}  УПАЛИ: {failed or 'нет'}  ВРЕМЯ: {time.time() - t_all:.1f}s")
    if rechecked:
        print(f"Перепроверены отдельно (упали в общем процессе): {rechecked}")
    return 1 if failed else 0


if __name__ == "__main__":
    if "--parallel" in sys.argv:
        # Старый параллельный раннер (4 процесса): эталон для сравнения.
        sys.argv.remove("--parallel")
        from run_smokes_parallel import main as parallel_main
        sys.exit(parallel_main())
    sys.exit(main())
