#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
tools/docs_check_sync.py
Проверка синхронизации автосгенерированных доков с исходниками.
Сравнивает время изменения исходников и соответствующих *.md
и подсказывает команды для регенерации (либо сам запускает их с флагом --fix).

Генерируемые доки:
- FSM_STATES.md       <- tools/export_states.py + utils/states.py + bot/handlers/*.py + main.py
- MIGRATIONS.md       <- tools/export_migrations.py + database/db.py
- SMOKE_INDEX.md      <- tools/export_smokes.py + smoke_*.py + tools/run_smokes.py
- HANDLERS.md         <- tools/export_handlers.py + bot/handlers/*.py + main.py
- CONFIG_REFERENCE.md <- tools/export_config.py + config.py
- db_schema.md        <- tools/export_db_schema.py + database/db.py + config.py
- TEXTS_EDIT.md       <- tools/apply_texts.py (проверка --check: правки применены, файл актуален)
- *.md (корень)       <- check_doc_encoding: нет BOM, UTF-16 и двойной кодировки (mojibake)

Запуск:
    .venv\\Scripts\\python.exe tools/docs_check_sync.py [--fix]
"""

from __future__ import annotations
import argparse
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

ROOT = Path(__file__).resolve().parent.parent
TOOLS = ROOT / "tools"


def mtime(p: Path) -> float:
    try:
        return p.stat().st_mtime
    except FileNotFoundError:
        return 0.0


def latest_mtime(paths: List[Path]) -> float:
    if not paths:
        return 0.0
    mx = 0.0
    for p in paths:
        if p.is_dir():
            for root, _dirs, files in os.walk(p):
                if "__pycache__" in root:
                    continue
                for fn in files:
                    if fn.endswith(".py"):
                        mx = max(mx, mtime(Path(root) / fn))
            continue
        if p.is_file():
            mx = max(mx, mtime(p))
            continue
        if "*" in p.name or "?" in p.name:
            rel_pat = str(p.relative_to(ROOT)) if p.is_absolute() else str(p)
            for g in ROOT.glob(rel_pat):
                if g.is_file():
                    mx = max(mx, mtime(g))
            continue
    return mx


CHECKS: Dict[str, Dict[str, Any]] = {
    "FSM_STATES.md": {
        "gen_script": TOOLS / "export_states.py",
        "sources": [
            TOOLS / "export_states.py",
            ROOT / "utils" / "states.py",
            ROOT / "bot" / "handlers",
            ROOT / "main.py",
        ],
        "cmd": r".\.venv\Scripts\python.exe tools\export_states.py",
    },
    "MIGRATIONS.md": {
        "gen_script": TOOLS / "export_migrations.py",
        "sources": [
            TOOLS / "export_migrations.py",
            ROOT / "database" / "db.py",
        ],
        "cmd": r".\.venv\Scripts\python.exe tools\export_migrations.py",
    },
    "SMOKE_INDEX.md": {
        "gen_script": TOOLS / "export_smokes.py",
        "sources": [
            TOOLS / "export_smokes.py",
            TOOLS / "run_smokes.py",
            ROOT,  # smoke_*.py in root
        ],
        "cmd": r".\.venv\Scripts\python.exe tools\export_smokes.py",
    },
    "HANDLERS.md": {
        "gen_script": TOOLS / "export_handlers.py",
        "sources": [
            TOOLS / "export_handlers.py",
            ROOT / "bot" / "handlers",
            ROOT / "main.py",
        ],
        "cmd": r".\.venv\Scripts\python.exe tools\export_handlers.py",
    },
    "CONFIG_REFERENCE.md": {
        "gen_script": TOOLS / "export_config.py",
        "sources": [
            TOOLS / "export_config.py",
            ROOT / "config.py",
        ],
        "cmd": r".\.venv\Scripts\python.exe tools\export_config.py",
    },
    "db_schema.md": {
        "gen_script": TOOLS / "export_db_schema.py",
        "sources": [
            TOOLS / "export_db_schema.py",
            ROOT / "database" / "db.py",
            ROOT / "config.py",
        ],
        "cmd": r".\.venv\Scripts\python.exe tools\export_db_schema.py",
    },
}


def fmt_time(ts: float) -> str:
    if ts <= 0:
        return "-"
    return time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(ts))


def collect_sources(cfg: Dict[str, Any]) -> List[Path]:
    src_list: List[Path] = []
    for s in cfg["sources"]:
        if s == ROOT:
            for g in ROOT.glob("smoke_*.py"):
                src_list.append(g)
            continue
        src_list.append(s)
    return src_list


def check_texts_edit() -> bool:
    """TEXTS_EDIT.md: нет неприменённых правок и файл совпадает с текущими текстами (apply_texts --check)."""
    print("[TEXTS_EDIT.md]")
    env = dict(os.environ)
    env["PYTHONIOENCODING"] = "utf-8"
    result = subprocess.run(
        [sys.executable, str(TOOLS / "apply_texts.py"), "--check"],
        cwd=str(ROOT), env=env, capture_output=True, text=True, encoding="utf-8", errors="replace",
    )
    for line in (result.stdout or "").splitlines():
        print(f"  {line}")
    if result.returncode != 0:
        print("  STATUS: OUTDATED  <- запустите tools\\apply_texts.py (правки) или --export")
        print("")
        return False
    print("  STATUS: UP TO DATE")
    print("")
    return True


def check_registry() -> bool:
    """Каждый *.md в корне должен быть описан в DOCS_INDEX.md (полный реестр документации)."""
    index = ROOT / "DOCS_INDEX.md"
    if not index.exists():
        print("[DOCS_INDEX.md] MISSING — реестр документации не найден")
        return False
    text = index.read_text(encoding="utf-8")
    missing = sorted(p.name for p in ROOT.glob("*.md") if p.name not in text)
    if missing:
        print(f"[DOCS_INDEX.md] НЕ В РЕЕСТРЕ: {', '.join(missing)}")
        print("  Добавь строку в раздел «Полный реестр» DOCS_INDEX.md (тип, владелец, правило обновления).")
        return False
    print("[DOCS_INDEX.md] реестр полный: все *.md в корне описаны")
    return True


def _mojibake_line(line: str) -> bool:
    """Участок из 2+ не-ASCII символов, который cp1251→utf-8 декодируется без ошибок."""
    for run in re.findall(r"[^\x00-\x7f]{2,}", line):
        try:
            run.encode("cp1251").decode("utf-8")
        except UnicodeError:
            continue
        return True
    return False


def check_doc_encoding() -> bool:
    """Корневые *.md: UTF-8 без BOM, не UTF-16 и без двойной кодировки (mojibake).

    Эвристика двойной кодировки: участок из не-ASCII символов (2+ подряд), который
    перекодируется cp1251 → utf-8 без ошибок. Так выглядит UTF-8, прочитанный как
    cp1251 и сохранённый обратно (например «Р‘СѓРєР»РµС‚» вместо «Буклет»).
    Одиночная «Р» + буква не считается: в обычном русском тексте это норма.
    """
    print("[*.md encoding]")
    bad: List[str] = []
    for path in sorted(ROOT.glob("*.md")):
        raw = path.read_bytes()
        if raw.startswith(b"\xef\xbb\xbf"):
            bad.append(f"{path.name}: BOM (EF BB BF)")
            continue
        if raw.startswith(b"\xff\xfe") or raw.startswith(b"\xfe\xff"):
            bad.append(f"{path.name}: UTF-16 (FF FE / FE FF)")
            continue
        try:
            text = raw.decode("utf-8")
        except UnicodeDecodeError as e:
            bad.append(f"{path.name}: не UTF-8 ({e.reason})")
            continue
        for n, line in enumerate(text.splitlines(), 1):
            # Содержимое обратных кавычек — примеры в документации (можно показывать «крякозябры» намеренно).
            visible = re.sub(r"`[^`]*`", "", line)
            if _mojibake_line(visible):
                bad.append(f"{path.name}:{n}: возможная двойная кодировка")
                break
    if bad:
        for item in bad:
            print(f"  {item}")
        print("  STATUS: ENCODING ISSUES")
        print("")
        return False
    print("  STATUS: OK (BOM/UTF-16/mojibake не найдены)")
    print("")
    return True


GAME_DESIGN_MAX_AGE_DAYS = 31


def check_game_design_age() -> None:
    """Напоминание (не блокирует): GAME_DESIGN.md обновляется раз в месяц по правилу AGENTS.md."""
    doc = "GAME_DESIGN.md"
    try:
        out = subprocess.run(
            ["git", "log", "-1", "--format=%ct", "--", doc],
            cwd=str(ROOT), capture_output=True, text=True, check=True,
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return
    if not out:
        return
    age_days = (time.time() - int(out)) / 86400
    if age_days > GAME_DESIGN_MAX_AGE_DAYS:
        print(f"[{doc}] WARN: последнее обновление {int(age_days)} дн. назад "
              f"(порог {GAME_DESIGN_MAX_AGE_DAYS}). По AGENTS.md — обновить под прогресс и сделать docs-коммит.")
        print("")


def main() -> int:
    parser = argparse.ArgumentParser(description="Проверка синхронизации автодоков.")
    parser.add_argument(
        "--fix",
        action="store_true",
        help="Автоматически перегенерировать устаревшие или отсутствующие доки.",
    )
    args = parser.parse_args()

    print("=== DOCS CHECK SYNC ===")
    print(f"ROOT: {ROOT}\n")

    issues = 0
    for doc_name, cfg in CHECKS.items():
        doc_path = ROOT / doc_name
        doc_m = mtime(doc_path)
        src_m = latest_mtime(collect_sources(cfg))
        outdated = (doc_m == 0.0) or (src_m > doc_m + 1.0)

        if outdated and args.fix:
            print(f"[{doc_name}] regenerating via {cfg['gen_script'].name} ...")
            env = dict(os.environ)
            env["PYTHONIOENCODING"] = "utf-8"
            subprocess.run(
                [sys.executable, str(cfg["gen_script"])],
                cwd=str(ROOT),
                env=env,
                check=True,
            )
            doc_m = mtime(doc_path)
            outdated = (doc_m == 0.0) or (src_m > doc_m + 1.0)

        print(f"[{doc_name}]")
        print(f"  doc mtime: {fmt_time(doc_m)}")
        print(f"  src mtime: {fmt_time(src_m)}")
        if doc_m == 0.0:
            print("  STATUS: MISSING DOC")
            issues += 1
        elif outdated:
            print("  STATUS: OUTDATED  <- нужно перегенерировать")
            print(f"  CMD:     {cfg['cmd']}")
            issues += 1
        else:
            print("  STATUS: UP TO DATE")
        print("")

    if not check_texts_edit():
        issues += 1
    if not check_registry():
        issues += 1
    if not check_doc_encoding():
        issues += 1
    check_game_design_age()

    if issues == 0:
        print("OK: все автосгенерированные доки синхронизированы")
        return 0
    print(f"WARN: {issues} файл(ов) требуют регенерации")
    print("Совет: запусти `python tools/docs_check_sync.py --fix` и закоммить обновлённые *.md")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
