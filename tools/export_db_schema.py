"""Экспорт схемы БД в db_schema.md из реальной базы.

Создаёт временную SQLite-базу (DATABASE_PATH указывает на неё до импорта config/database),
прогоняет init_db() (CREATE TABLE IF NOT EXISTS + миграции _ensure_column), затем читает
sqlite_master и PRAGMA table_info / index_list / index_info. Временная база удаляется.

Запуск:
    .venv\\Scripts\\python.exe tools/export_db_schema.py [out.md]
"""
import asyncio
import datetime
import os
import re
import shutil
import sqlite3
import sys
import tempfile

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_SRC = os.path.join(ROOT, "database", "db.py")

LEGACY_COLUMNS = (
    ("users", "fish_sold_today"),
    ("users", "fish_sold_day"),
    ("users", "forest_sold_today"),
    ("users", "forest_sold_day"),
)


def rel(p):
    return os.path.relpath(p, ROOT).replace("\\", "/")


def build_db(db_path):
    os.environ["DATABASE_PATH"] = db_path
    os.environ.setdefault("ADMIN_IDS", "1")
    sys.path.insert(0, ROOT)
    from database.db import init_db, close_db

    async def run():
        await init_db()
        await close_db()

    asyncio.run(run())


def read_schema(db_path):
    con = sqlite3.connect(db_path)
    con.row_factory = sqlite3.Row
    try:
        names = [r["name"] for r in con.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]
        tables = []
        for name in names:
            cols = [dict(r) for r in con.execute(f"PRAGMA table_info({name})")]
            indexes = []
            for ix in con.execute(f"PRAGMA index_list({name})"):
                ix_cols = [r["name"] for r in con.execute(f"PRAGMA index_info({ix['name']})")]
                indexes.append({"name": ix["name"], "unique": bool(ix["unique"]),
                                "origin": ix["origin"], "columns": ix_cols})
            tables.append({"name": name, "columns": cols, "indexes": indexes})
        legacy = []
        for table, col in LEGACY_COLUMNS:
            present = any(c["name"] == col for t in tables if t["name"] == table for c in t["columns"])
            legacy.append((table, col, present))
    finally:
        con.close()
    return tables, legacy


def source_create_names():
    with open(DB_SRC, encoding="utf-8") as fh:
        src = fh.read()
    return set(re.findall(r"CREATE TABLE IF NOT EXISTS (\w+)", src))


def esc(v):
    s = "—" if v is None else str(v)
    return s.replace("|", "\\|").replace("\n", " ")


def render(tables, legacy, src_names):
    total_idx = sum(len(t["indexes"]) for t in tables)
    in_db = {t["name"] for t in tables}
    outside = sorted(src_names - in_db)
    out = []
    out.append("# Схема базы данных")
    out.append("")
    out.append("> **Сгенерировано** `tools/export_db_schema.py`. Перегенерация:")
    out.append("> `.venv\\Scripts\\python.exe tools/export_db_schema.py`.")
    out.append(">")
    out.append(f"> Дата генерации: {datetime.date.today().isoformat()}.")
    out.append("> Источник: `init_db()` из `database/db.py` (CREATE TABLE IF NOT EXISTS и миграции")
    out.append("> `_ensure_column`) на временной пустой базе. Структура читается из `sqlite_master`")
    out.append("> и `PRAGMA table_info / index_list / index_info`. Данные не выгружаются.")
    out.append("")
    out.append(f"Таблиц в схеме (после `init_db()`): **{len(tables)}**; уникальных `CREATE TABLE IF NOT EXISTS` "
               f"в `database/db.py`: **{len(src_names)}**; индексов (включая автоиндексы PK/UNIQUE): **{total_idx}**.")
    out.append("")
    if outside:
        out.append(f"Не входят в `init_db()` ({len(outside)}): создаются отдельными функциями `database/db.py` "
                   f"при старте, в схеме временной базы их нет: " + ", ".join(f"`{n}`" for n in outside) + ".")
        out.append("")
    out.append("## Таблицы")
    out.append("")
    for t in tables:
        out.append(f"- [`{t['name']}`](#{t['name']}) — колонок: {len(t['columns'])}, "
                   f"индексов: {len(t['indexes'])}")
    out.append("")
    for t in tables:
        out.append(f"## {t['name']}")
        out.append("")
        out.append("| Колонка | Тип | NOT NULL | Default | PK |")
        out.append("|---|---|---|---|---|")
        for c in t["columns"]:
            out.append(f"| `{esc(c['name'])}` | {esc(c['type'])} | {'да' if c['notnull'] else ''} "
                       f"| {esc(c['dflt_value'])} | {c['pk'] if c['pk'] else ''} |")
        out.append("")
        if t["indexes"]:
            out.append("Индексы:")
            out.append("")
            for ix in t["indexes"]:
                uniq = "UNIQUE, " if ix["unique"] else ""
                out.append(f"- `{ix['name']}` ({uniq}origin: {ix['origin']}): "
                           f"{', '.join(f'`{c}`' for c in ix['columns'])}")
        else:
            out.append("Индексов нет.")
        out.append("")
    out.append("## Примечания: LEGACY-колонки")
    out.append("")
    out.append("Учёт продаж рыбы и леса по суткам ведётся в таблице `sale_daily` (и `fish_kind_daily`).")
    out.append("Колонки ниже — старый счётчик, в учёте продаж больше не пишутся. Сутки сброса")
    out.append("(`daily_ap_recovery`) их ещё обнуляют. Колонки остаются в схеме, SQLite их не удаляет.")
    out.append("")
    for table, col, present in legacy:
        state = "есть в схеме" if present else "в схеме отсутствует"
        out.append(f"- `{table}.{col}` — {state}")
    out.append("")
    return "\n".join(out)


def main():
    target = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "db_schema.md")
    tmp_dir = tempfile.mkdtemp(prefix="db_schema_")
    db_path = os.path.join(tmp_dir, "schema.db")
    try:
        build_db(db_path)
        tables, legacy = read_schema(db_path)
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)

    src_names = source_create_names()
    text = render(tables, legacy, src_names)
    if target == "-":
        sys.stdout.write(text)
        return
    with open(target, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    print(f"written {rel(target)}: tables={len(tables)}, CREATE TABLE IF NOT EXISTS in db.py={len(src_names)}")


if __name__ == "__main__":
    main()
