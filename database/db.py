import asyncio
import json
import logging
import random
import time
import aiosqlite
import atexit
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import config
from config import (DB_PATH, SPECIAL_DEPT_ATTEMPTS_LIMIT, SPECIAL_DEPT_BLOCK_MINUTES,
                    DUNGEON_RUN_STALE_SEC, FOREST_BOAR_SEED, FOREST_WHITE_WOLF_SEED, FOREST_BOAR_HP, MOLLUSK_SEED,
                    MOLLUSK_ITEM_SEEDS, MOLLUSK_ENEMY_DROPS, PILOT_CRIT_MULT,
                    MINE_BAT_SEED, MINE_WORM_SEED, MINE_ITEM_SEEDS, MINE_L2_ITEM_SEEDS, MINE_ENEMY_DROPS, MINE_SHOP_ITEMS,
                    MINE_ALL_ORE_NAMES,
                    MINE_PICKAXE_NAME, MINE_ORE_NAME, MINE_BAT_SPOT, MINE_MARKET_ORES,
                    LOGGING_SNAKE_SEED, LOGGING_OWL_SEED, LOGGING_ITEM_SEEDS,
                    LOGGING_ENEMY_DROPS, LOGGING_SHOP_ITEMS,
                    LOGGING_MARKET_RESOURCES)
from config import get_effective_rank

logger = logging.getLogger(__name__)

db: aiosqlite.Connection | None = None


async def get_db() -> aiosqlite.Connection:
    global db
    if db is None:
        conn = aiosqlite.connect(DB_PATH, isolation_level=None)
        # Поток воркера aiosqlite — обычный, НЕ daemon: если скрипт упал
        # до close_db(), процесс не завершается НИКОГДА (тест «зависает»
        # вместо того, чтобы упасть, — прогон всех смоуков встаёт).
        # Флаг daemon выставляем ДО старта потока (поток создаётся в
        # __init__ Connection и стартует только при await). Это правится
        # централизованно, без переписывания сотни смоуков.
        try:
            conn._thread.daemon = True
        except Exception:
            pass
        db = await conn

        def _dict_factory(cursor, row):
            """Dict-строка БД вместо sqlite3.Row.

            Row не имеет .get() — из-за этого handler'ы падают с
            AttributeError повторяющимся классом. Dict даёт и [],
            и .get(), и .keys(), и 'key in row' — все паттерны
            кода работают без изменений.
            """
            return {col[0]: row[i] for i, col in enumerate(cursor.description)}

        db.row_factory = _dict_factory
        await db.execute("PRAGMA journal_mode=WAL")
        await db.execute("PRAGMA foreign_keys=ON")
    return db


async def close_db():
    global db
    if db:
        await db.close()
        db = None


def _atexit_close_db():
    """Закрыть БД при выходе из скрипта.

    Нужен смоукам, которые упали до close_db(): без этого остаётся
    непрочитанное соединение и «висящий» тест вместо падения.
    """
    global db
    if db is None:
        return
    try:
        db.stop()
    except Exception:
        pass
    db = None


atexit.register(_atexit_close_db)


async def init_db():
    conn = await get_db()
    await conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            first_name TEXT,
            last_name TEXT,
            photo_file_id TEXT,
            troops INTEGER DEFAULT 0,
            nordmarks INTEGER DEFAULT 10,
            ap INTEGER DEFAULT 100,
            ap_max INTEGER DEFAULT 150,
            state TEXT DEFAULT 'нормально',
            state_effects TEXT DEFAULT '{}',
            promoted_rank TEXT,
            status_text TEXT DEFAULT 'Боевой пилот',
            about TEXT DEFAULT '',
            notify_enabled INTEGER DEFAULT 1,
            profile_public INTEGER DEFAULT 1,
            equipment TEXT DEFAULT '{}',
            salary INTEGER DEFAULT 0,
            salary_period_days INTEGER DEFAULT 7,
            last_salary_date TIMESTAMP,
            salary_debt INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            photo_file_id TEXT,
            price INTEGER NOT NULL,
            sell_price INTEGER NOT NULL,
            rarity INTEGER DEFAULT 1,
            category TEXT DEFAULT 'special',
            is_available INTEGER DEFAULT 1,
            stock INTEGER DEFAULT -1,
            added_by INTEGER,
            produced_by INTEGER,
            production_time_hours INTEGER DEFAULT 0,
            ap_cost INTEGER DEFAULT 0,
            heal INTEGER DEFAULT 0,
            armor INTEGER DEFAULT 0,
            drink_effect TEXT DEFAULT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            quantity INTEGER DEFAULT 1,
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            FOREIGN KEY (item_id) REFERENCES items(id),
            UNIQUE(user_id, item_id)
        );

        CREATE TABLE IF NOT EXISTS transactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            from_user INTEGER,
            to_user INTEGER,
            amount INTEGER NOT NULL,
            tx_type TEXT NOT NULL,
            description TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS trades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            from_user INTEGER NOT NULL,
            to_user INTEGER NOT NULL,
            from_item_id INTEGER,
            from_item_qty INTEGER DEFAULT 0,
            from_nordmarks INTEGER DEFAULT 0,
            to_item_id INTEGER,
            to_item_qty INTEGER DEFAULT 0,
            to_nordmarks INTEGER DEFAULT 0,
            status TEXT DEFAULT 'pending',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (from_user) REFERENCES users(user_id),
            FOREIGN KEY (to_user) REFERENCES users(user_id)
        );

        CREATE TABLE IF NOT EXISTS polls (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            admin_id INTEGER NOT NULL,
            question TEXT NOT NULL,
            options TEXT NOT NULL,
            is_active INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS poll_votes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            poll_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            option_index INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (poll_id) REFERENCES polls(id),
            UNIQUE(poll_id, user_id)
        );

        CREATE TABLE IF NOT EXISTS news_releases (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            body TEXT DEFAULT '',
            photo_file_id TEXT,
            author_id INTEGER NOT NULL,
            author_name TEXT DEFAULT '',
            created_at TEXT NOT NULL DEFAULT '',
            edited INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS daily_limits (
            admin_id INTEGER NOT NULL,
            date TEXT NOT NULL,
            spent INTEGER DEFAULT 0,
            PRIMARY KEY (admin_id, date)
        );

        CREATE TABLE IF NOT EXISTS treasury (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            balance INTEGER DEFAULT 0
        );

        INSERT OR IGNORE INTO treasury (id, balance) VALUES (1, 0);

        CREATE TABLE IF NOT EXISTS passports (
            user_id INTEGER PRIMARY KEY,
            series TEXT NOT NULL,
            number TEXT NOT NULL,
            full_name TEXT NOT NULL,
            position TEXT NOT NULL,
            rank TEXT NOT NULL,
            sex TEXT NOT NULL,
            marital_status TEXT NOT NULL,
            birth_date TEXT NOT NULL,
            issue_date TEXT NOT NULL,
            distinguishing_marks TEXT NOT NULL,
            photo_file_id TEXT,
            issued_by INTEGER,
            issued_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE (series, number)
        );

        CREATE TABLE IF NOT EXISTS fish_kind_daily (
            user_id INTEGER NOT NULL,
            day TEXT NOT NULL,
            item_id INTEGER NOT NULL,
            qty INTEGER DEFAULT 0,
            PRIMARY KEY (user_id, day, item_id)
        );

        CREATE TABLE IF NOT EXISTS sale_daily (
            user_id INTEGER NOT NULL,
            bucket TEXT NOT NULL,
            day TEXT NOT NULL,
            amount INTEGER DEFAULT 0,
            PRIMARY KEY (user_id, bucket, day)
        );

        CREATE TABLE IF NOT EXISTS passport_history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            series TEXT NOT NULL,
            number TEXT NOT NULL,
            issue_date TEXT NOT NULL,
            replaced_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            replaced_by INTEGER
        );

        CREATE TABLE IF NOT EXISTS award_monthly_paid (
            user_id INTEGER NOT NULL,
            award_id INTEGER NOT NULL,
            month TEXT NOT NULL,
            paid_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (user_id, award_id, month)
        );

        CREATE TABLE IF NOT EXISTS role_salaries (
            role TEXT PRIMARY KEY,
            amount INTEGER NOT NULL DEFAULT 0
        );
        INSERT OR IGNORE INTO role_salaries (role, amount) VALUES
            ('shop_admin', 200),
            ('finance_admin', 200),
            ('finance_helper', 50),
            ('moderator', 200),
            ('mvd_helper', 50),
            ('representative', 350),
            ('wing_commander', 150),
            ('wing_deputy', 75),
            ('librarian', 100),
            ('journalist', 70),
            ('editor', 120);

        CREATE TABLE IF NOT EXISTS role_salary_paid (
            user_id INTEGER NOT NULL,
            month TEXT NOT NULL,
            amount INTEGER DEFAULT 0,
            paid_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (user_id, month)
        );

        -- v0.22.18: пропорциональные выплаты при досрочном снятии должности.
        -- Отдельный табель (не role_salary_paid), чтобы частичная выплата при
        -- снятии НЕ блокировала обычный оклад 28-го по остальным должностям.
        CREATE TABLE IF NOT EXISTS role_dismissal_paid (
            user_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            month TEXT NOT NULL,
            amount INTEGER DEFAULT 0,
            paid_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (user_id, role, month)
        );

        CREATE TABLE IF NOT EXISTS news_pub_paid (
            user_id INTEGER NOT NULL,
            month TEXT NOT NULL,
            count INTEGER DEFAULT 0,
            PRIMARY KEY (user_id, month)
        );

        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL DEFAULT ''
        );

        INSERT OR IGNORE INTO settings (key, value) VALUES ('report_tax_percent', '15');
        -- минимум 5% (config.REPORT_TAX_MIN_PERCENT): ниже ставку не опускаем
        UPDATE settings SET value = '5' WHERE key = 'report_tax_percent' AND CAST(value AS INTEGER) < 5;
        INSERT OR IGNORE INTO settings (key, value) VALUES ('sale_tax_percent', '15');
        INSERT OR IGNORE INTO settings (key, value) VALUES ('report_auto_approve_troops', '100');

        CREATE TABLE IF NOT EXISTS library_cards (
            user_id INTEGER NOT NULL,
            card_type TEXT NOT NULL,
            expires_at TEXT NOT NULL,
            PRIMARY KEY (user_id, card_type)
        );

        CREATE TABLE IF NOT EXISTS library_books (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            section TEXT NOT NULL,
            title TEXT NOT NULL,
            author TEXT DEFAULT '',
            description TEXT DEFAULT '',
            cover_file_id TEXT,
            file_id TEXT,
            file_type TEXT,
            url TEXT,
            added_by INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS interactions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            from_user INTEGER NOT NULL,
            to_user INTEGER NOT NULL,
            interaction_type TEXT NOT NULL,
            state_change TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (from_user) REFERENCES users(user_id),
            FOREIGN KEY (to_user) REFERENCES users(user_id)
        );

        -- Дом Дуэлей (PvP): один активный поединок на игрока.
        -- status: invited (вызов брошен) | active (бой идёт) | declined |
        --         finished (есть победитель/ничья) | expired (вызов не принят /
        --         дуэль зависла и обнулена как void).
        -- {challenger,opponent}_atk / _def — зоны текущего раунда (NULL = ещё
        -- не выбрана). Раунд резолвится, когда заполнены все четыре поля.
        CREATE TABLE IF NOT EXISTS duel_runs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            challenger_id INTEGER NOT NULL,
            opponent_id INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'invited',
            challenger_hp INTEGER NOT NULL DEFAULT 0,
            opponent_hp INTEGER NOT NULL DEFAULT 0,
            challenger_hp_max INTEGER NOT NULL DEFAULT 0,
            opponent_hp_max INTEGER NOT NULL DEFAULT 0,
            turn INTEGER NOT NULL DEFAULT 1,
            challenger_atk TEXT,
            challenger_def TEXT,
            opponent_atk TEXT,
            opponent_def TEXT,
            winner_id INTEGER,
            rating_delta INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (challenger_id) REFERENCES users(user_id),
            FOREIGN KEY (opponent_id) REFERENCES users(user_id)
        );

        CREATE INDEX IF NOT EXISTS idx_duel_runs_challenger
            ON duel_runs (challenger_id, status);
        CREATE INDEX IF NOT EXISTS idx_duel_runs_opponent
            ON duel_runs (opponent_id, status);

        CREATE TABLE IF NOT EXISTS buildings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            photo_file_id TEXT,
            price INTEGER NOT NULL,
            category TEXT DEFAULT 'production',
            production_type TEXT,
            production_item_id INTEGER,
            production_time_hours INTEGER DEFAULT 24,
            requires_resources INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS user_buildings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            building_id INTEGER NOT NULL,
            level INTEGER DEFAULT 1,
            purchased_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            FOREIGN KEY (building_id) REFERENCES buildings(id),
            UNIQUE(user_id, building_id)
        );

        CREATE TABLE IF NOT EXISTS production_queue (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            building_id INTEGER NOT NULL,
            recipe_item_id INTEGER NOT NULL,
            ap_cost INTEGER NOT NULL,
            resources_used TEXT DEFAULT '{}',
            started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            completes_at TIMESTAMP NOT NULL,
            status TEXT DEFAULT 'active',
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            FOREIGN KEY (building_id) REFERENCES buildings(id),
            FOREIGN KEY (recipe_item_id) REFERENCES items(id)
        );

        CREATE TABLE IF NOT EXISTS dungeon_progress (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            floor INTEGER DEFAULT 1,
            enemies_defeated INTEGER DEFAULT 0,
            items_found TEXT DEFAULT '[]',
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            UNIQUE(user_id)
        );

        CREATE TABLE IF NOT EXISTS dungeon_rewards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            floor INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            FOREIGN KEY (item_id) REFERENCES items(id)
        );

        CREATE TABLE IF NOT EXISTS dungeons (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            floors_count INTEGER DEFAULT 1,
            rooms_per_floor INTEGER DEFAULT 10,
            is_active INTEGER DEFAULT 1,
            photo_dawn TEXT,
            photo_day TEXT,
            photo_sunset TEXT,
            photo_night TEXT
        );

        CREATE TABLE IF NOT EXISTS dungeon_enemies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            dungeon_id INTEGER NOT NULL,
            floor INTEGER NOT NULL,
            name TEXT NOT NULL,
            hp INTEGER NOT NULL,
            attack INTEGER NOT NULL,
            reward_nm INTEGER DEFAULT 5,
            is_boss INTEGER DEFAULT 0,
            drops TEXT DEFAULT '[]',
            dodge INTEGER DEFAULT 0,
            FOREIGN KEY (dungeon_id) REFERENCES dungeons(id)
        );

        CREATE TABLE IF NOT EXISTS dungeon_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            dungeon_id INTEGER NOT NULL,
            floor INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            drop_chance REAL DEFAULT 0.1,
            FOREIGN KEY (dungeon_id) REFERENCES dungeons(id),
            FOREIGN KEY (item_id) REFERENCES items(id)
        );

        CREATE TABLE IF NOT EXISTS player_dungeon_run (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            dungeon_id INTEGER NOT NULL,
            floor INTEGER DEFAULT 1,
            room_number INTEGER DEFAULT 0,
            hp INTEGER DEFAULT 100,
            hp_max INTEGER DEFAULT 100,
            is_active INTEGER DEFAULT 1,
            started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            FOREIGN KEY (dungeon_id) REFERENCES dungeons(id),
            UNIQUE(user_id)
        );

        CREATE TABLE IF NOT EXISTS player_dungeon_inventory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            run_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            quantity INTEGER DEFAULT 1,
            FOREIGN KEY (run_id) REFERENCES player_dungeon_run(id),
            FOREIGN KEY (item_id) REFERENCES items(id),
            UNIQUE(run_id, item_id)
        );

        CREATE TABLE IF NOT EXISTS player_kvp (
            user_id INTEGER PRIMARY KEY,
            completions INTEGER DEFAULT 0,
            badge_awarded INTEGER DEFAULT 0,
            stick_dropped INTEGER DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        );

        CREATE TABLE IF NOT EXISTS reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            screenshot_file_id TEXT,
            troops_reported INTEGER NOT NULL,
            region TEXT,
    status TEXT DEFAULT 'pending',
    reviewed_by INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        );
        CREATE INDEX IF NOT EXISTS idx_reports_created ON reports(created_at);

        CREATE TABLE IF NOT EXISTS resource_sources (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            building_id INTEGER,
            interval_days INTEGER DEFAULT 3,
            last_harvest TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            FOREIGN KEY (item_id) REFERENCES items(id)
        );

        CREATE TABLE IF NOT EXISTS region_stats (
    region TEXT PRIMARY KEY,
    troops_total INTEGER DEFAULT 0,
    pilots_count INTEGER DEFAULT 0,
            computed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS state_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            old_state TEXT,
            new_state TEXT,
            reason TEXT,
            caused_by INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        );

        CREATE TABLE IF NOT EXISTS user_roles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            telegram_id INTEGER NOT NULL,
            role TEXT NOT NULL,
            granted_by INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(telegram_id, role)
        );

        CREATE TABLE IF NOT EXISTS wing_commanders (
            wing TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS snowballs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            power INTEGER NOT NULL DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS snow_defense (
            user_id INTEGER PRIMARY KEY,
            snowmen INTEGER NOT NULL DEFAULT 0,
            fort INTEGER NOT NULL DEFAULT 0,
            fort_absorb INTEGER NOT NULL DEFAULT 0,
            fort_icy INTEGER NOT NULL DEFAULT 0
        );

        -- Текущая цель метателя и что уже объявлено в общем чате по ней (сбрасывается при смене цели).
        CREATE TABLE IF NOT EXISTS snow_focus (
            thrower_id INTEGER PRIMARY KEY,
            target_id INTEGER NOT NULL,
            fort_announced INTEGER NOT NULL DEFAULT 0,
            pilot_announced INTEGER NOT NULL DEFAULT 0
        );

        -- Рейтинг снежных баталий: очки метателя (накопительно, без сброса по сезонам).
        CREATE TABLE IF NOT EXISTS snow_rating (
            user_id INTEGER PRIMARY KEY,
            points INTEGER NOT NULL DEFAULT 0
        );

        -- Репутация пилота по фракциям (очки; уровни считаются в reputation_level).
        CREATE TABLE IF NOT EXISTS reputation (
            user_id INTEGER NOT NULL,
            faction TEXT NOT NULL,
            points INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (user_id, faction)
        );

        CREATE TABLE IF NOT EXISTS user_message_blocks (
            owner_id INTEGER NOT NULL,
            blocked_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (owner_id, blocked_id)
        );

        CREATE TABLE IF NOT EXISTS wing_deputies (
        wing TEXT PRIMARY KEY,
        user_id INTEGER NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

        -- v0.18.13: формирования ВВС в БД (редактор в штабе). Ключ пилота в users.wing
        -- ссылается сюда (legacy '1'..'4'; новые — 'N АБ', где АБ — две заглавные буквы).
        -- Номер и аббревиатура хранятся отдельно, чтобы метка всегда была «число + 2 буквы».
        CREATE TABLE IF NOT EXISTS wings (
            key TEXT PRIMARY KEY,
            num TEXT NOT NULL DEFAULT '',
            abbr TEXT NOT NULL DEFAULT '',
            name TEXT NOT NULL DEFAULT '',
            callsign TEXT NOT NULL DEFAULT '',
            emoji TEXT NOT NULL DEFAULT '',
            sort_order INTEGER DEFAULT 0
        );

        INSERT OR IGNORE INTO wings (key, num, abbr, name, callsign, emoji, sort_order) VALUES
            ('1', '1', 'АК', 'Авиакрыло', 'Небесные Волки', '🐺', 1),
            ('2', '2', 'АК', 'Авиакрыло', 'Полярные Совы', '🦉', 2),
            ('3', '3', 'АК', 'Авиакрыло', 'Тени Нордхама', '🌑', 3),
            ('4', '4', 'СО', 'Спец отряд', 'Polaris', '❄️', 4),
            ('reserve', '', 'Резерв', 'Резерв', 'Свободные пилоты', '🪖', 99);

    CREATE TABLE IF NOT EXISTS admin_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            admin_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            target_id INTEGER,
            details TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS report_notify_tiers (
        user_id INTEGER NOT NULL,
        day TEXT NOT NULL,
        tier INTEGER NOT NULL DEFAULT 0,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        PRIMARY KEY (user_id, day)
    );

    CREATE TABLE IF NOT EXISTS activity_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            action TEXT NOT NULL,
            details TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        );
        CREATE INDEX IF NOT EXISTS idx_activity_user ON activity_log(user_id, id);

        CREATE TABLE IF NOT EXISTS ap_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            delta INTEGER NOT NULL,
            ap_before INTEGER NOT NULL,
            ap_after INTEGER NOT NULL,
            reason TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        );
        CREATE INDEX IF NOT EXISTS idx_ap_user ON ap_log(user_id, id);

        CREATE TABLE IF NOT EXISTS location_visits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            location_key TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        );
        CREATE INDEX IF NOT EXISTS idx_locvis_user ON location_visits(user_id, id);
        CREATE INDEX IF NOT EXISTS idx_locvis_loc ON location_visits(location_key, created_at);

        CREATE TABLE IF NOT EXISTS encounters_log (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL,
            location_key TEXT,
            encounter_key TEXT,
            outcome TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        );
        CREATE INDEX IF NOT EXISTS idx_enc_user ON encounters_log(user_id, created_at);

        CREATE TABLE IF NOT EXISTS booklet_visits (
            user_id INTEGER NOT NULL,
            location_key TEXT NOT NULL,
            visited_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (user_id, location_key),
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        );

        CREATE TABLE IF NOT EXISTS booklet_claims (
            user_id INTEGER PRIMARY KEY,
            claimed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        );

        CREATE TABLE IF NOT EXISTS activity_xp_daily (
            user_id INTEGER NOT NULL,
            day TEXT NOT NULL,
            amount INTEGER DEFAULT 0,
            limit_notified INTEGER DEFAULT 0,
            PRIMARY KEY (user_id, day),
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        );

        CREATE TABLE IF NOT EXISTS nii_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            text TEXT NOT NULL,
            photo_file_id TEXT,
            photo2_file_id TEXT,
            status TEXT DEFAULT 'open',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        );
        CREATE INDEX IF NOT EXISTS idx_nii_user ON nii_reports(user_id, id);
        CREATE INDEX IF NOT EXISTS idx_nii_created ON nii_reports(created_at);

        CREATE TABLE IF NOT EXISTS locations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            key TEXT NOT NULL UNIQUE,
            name TEXT NOT NULL,
            description TEXT,
            access_mode TEXT NOT NULL DEFAULT 'all',
            required_status TEXT,
            blocking_states TEXT DEFAULT '[]',
            preview_photo TEXT,
            photo_dawn TEXT,
            photo_day TEXT,
            photo_sunset TEXT,
            photo_night TEXT,
            sort_order INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS park_statues (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            image_dawn TEXT,
            image_day TEXT,
            image_sunset TEXT,
            image_night TEXT,
            created_by INTEGER,
            sort_order INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS fish_catches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            weight INTEGER NOT NULL DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            sold_at TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            FOREIGN KEY (item_id) REFERENCES items(id)
        );
        CREATE INDEX IF NOT EXISTS idx_fish_catches_user ON fish_catches(user_id, sold_at);
        CREATE INDEX IF NOT EXISTS idx_items_name ON items(name);

        CREATE TABLE IF NOT EXISTS market_fish (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            seller_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            weight INTEGER NOT NULL DEFAULT 1,
            price INTEGER NOT NULL,
            remaining_sec INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (seller_id) REFERENCES users(user_id),
            FOREIGN KEY (item_id) REFERENCES items(id)
        );
        CREATE INDEX IF NOT EXISTS idx_market_fish ON market_fish(created_at);

        CREATE TABLE IF NOT EXISTS market_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            seller_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            price INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (seller_id) REFERENCES users(user_id),
            FOREIGN KEY (item_id) REFERENCES items(id)
        );
        CREATE INDEX IF NOT EXISTS idx_market_items ON market_items(created_at);

        CREATE TABLE IF NOT EXISTS market_contracts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            buyer_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            qty INTEGER NOT NULL,
            unit_price INTEGER NOT NULL,
            total INTEGER NOT NULL,
            tax INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'open',
            supplier_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            expires_at TIMESTAMP NOT NULL,
            closed_at TIMESTAMP,
            FOREIGN KEY (item_id) REFERENCES items(id)
        );
        CREATE INDEX IF NOT EXISTS idx_market_contracts_status ON market_contracts(status);

        CREATE TABLE IF NOT EXISTS statuses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            access_tag TEXT,
            description TEXT,
            sort_order INTEGER DEFAULT 0,
            created_by INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS user_statuses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            status_id INTEGER NOT NULL,
            granted_by INTEGER,
            is_selected INTEGER DEFAULT 0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, status_id),
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            FOREIGN KEY (status_id) REFERENCES statuses(id)
        );

        CREATE TABLE IF NOT EXISTS awards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT,
            emoji TEXT DEFAULT '🏅',
            created_by INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS user_awards (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            award_id INTEGER NOT NULL,
            granted_by INTEGER,
            comment TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            FOREIGN KEY (award_id) REFERENCES awards(id)
        );

        CREATE TABLE IF NOT EXISTS user_achievements (
            user_id INTEGER NOT NULL,
            akey TEXT NOT NULL,
            level INTEGER NOT NULL DEFAULT 0,
            progress INTEGER NOT NULL DEFAULT 0,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (user_id, akey),
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        );

        CREATE TABLE IF NOT EXISTS city_storage (
            item_id INTEGER PRIMARY KEY,
            qty INTEGER NOT NULL DEFAULT 0,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (item_id) REFERENCES items(id)
        );

        -- Журнал поступлений на городской склад: каждая запись — сколько и откуда поступило.
        CREATE TABLE IF NOT EXISTS city_storage_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id INTEGER NOT NULL,
            qty INTEGER NOT NULL,
            source TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS player_housing (
            user_id INTEGER PRIMARY KEY,
            housing_type TEXT DEFAULT 'municipal',
            purchased_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        );

        CREATE TABLE IF NOT EXISTS housing_slots (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            slot_index INTEGER NOT NULL,
            expansion_type TEXT,
            expansion_level INTEGER DEFAULT 1,
            plant_data TEXT DEFAULT '{}',
            FOREIGN KEY (user_id) REFERENCES users(user_id),
            UNIQUE(user_id, slot_index)
        );

        CREATE TABLE IF NOT EXISTS recipes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            result_item_name TEXT NOT NULL,
            result_quantity INTEGER DEFAULT 1,
            required_expansion TEXT,
            required_level INTEGER DEFAULT 1,
            ingredients TEXT NOT NULL DEFAULT '[]',
            ap_cost INTEGER DEFAULT 0,
            production_time INTEGER DEFAULT 30,
            rarity INTEGER DEFAULT 1,
            is_available INTEGER DEFAULT 1,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS water_fish (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            water TEXT NOT NULL,
            item_id INTEGER NOT NULL,
            day_weight INTEGER DEFAULT 0,
            night_weight INTEGER DEFAULT 0,
            photo_file_id TEXT,
            admin_tuned INTEGER DEFAULT 0,
            super_rare INTEGER DEFAULT 0,
            UNIQUE(water, item_id)
        );

        CREATE TABLE IF NOT EXISTS water_junk (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            water TEXT NOT NULL,
            name TEXT NOT NULL,
            chance INTEGER DEFAULT 15,
            photo_file_id TEXT,
            admin_tuned INTEGER DEFAULT 0,
            UNIQUE(water, name)
        );

        CREATE TABLE IF NOT EXISTS forest_mushrooms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_id INTEGER NOT NULL UNIQUE,
            chance INTEGER DEFAULT 10,
            kind TEXT DEFAULT 'edible',
            photo_file_id TEXT,
            admin_tuned INTEGER DEFAULT 0,
            excluded INTEGER DEFAULT 0,
            zone TEXT DEFAULT 'clearing'
        );

        -- Враги вне подземелья (лес, рыбалка). Набор колонок одинаковый у обеих
        -- таблиц, чтобы единый админ-редактор работал с ними одинаково.
        -- key — технический идентификатор ('boar', 'mollusk'), spot — место
        -- встречи внутри источника ('forest', 'reservoir').
        CREATE TABLE IF NOT EXISTS forest_enemies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            key TEXT,
            spot TEXT DEFAULT 'forest',
            name TEXT NOT NULL,
            hp INTEGER DEFAULT 30,
            dmg_min INTEGER DEFAULT 5,
            dmg_max INTEGER DEFAULT 9,
            dodge INTEGER DEFAULT 0,
            loss_ap INTEGER DEFAULT 0,
            bleed_chance INTEGER DEFAULT 0,
            bleed_dmg INTEGER DEFAULT 0,
            chance REAL DEFAULT 0,
            pity_target INTEGER DEFAULT 0,
            reward_nm INTEGER DEFAULT 0,
            drops TEXT DEFAULT '[]',
            description TEXT,
            image TEXT,
            photo_key TEXT,
            enabled INTEGER DEFAULT 1,
            admin_tuned INTEGER DEFAULT 0
        );
        CREATE TABLE IF NOT EXISTS fishing_enemies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            key TEXT,
            spot TEXT DEFAULT 'reservoir',
            name TEXT NOT NULL,
            hp INTEGER DEFAULT 30,
            dmg_min INTEGER DEFAULT 5,
            dmg_max INTEGER DEFAULT 9,
            dodge INTEGER DEFAULT 0,
            loss_ap INTEGER DEFAULT 0,
            bleed_chance INTEGER DEFAULT 0,
            bleed_dmg INTEGER DEFAULT 0,
            chance REAL DEFAULT 0,
            pity_target INTEGER DEFAULT 0,
            reward_nm INTEGER DEFAULT 0,
            drops TEXT DEFAULT '[]',
            description TEXT,
            image TEXT,
            photo_key TEXT,
            enabled INTEGER DEFAULT 1,
            admin_tuned INTEGER DEFAULT 0
        );
        -- v0.31.0: Железная копи — враги ресурсной локации (Летучая мышь).
        -- Набор колонок повторяет forest_enemies/fishing_enemies: единый
        -- админ-редактор и общие CRUD-функции работают через source='mine'.
        CREATE TABLE IF NOT EXISTS mine_enemies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            key TEXT,
            spot TEXT DEFAULT 'iron',
            name TEXT NOT NULL,
            hp INTEGER DEFAULT 30,
            dmg_min INTEGER DEFAULT 5,
            dmg_max INTEGER DEFAULT 9,
            dodge INTEGER DEFAULT 0,
            loss_ap INTEGER DEFAULT 0,
            bleed_chance INTEGER DEFAULT 0,
            bleed_dmg INTEGER DEFAULT 0,
            chance REAL DEFAULT 0,
            pity_target INTEGER DEFAULT 0,
            reward_nm INTEGER DEFAULT 0,
            drops TEXT DEFAULT '[]',
            description TEXT,
            image TEXT,
            photo_key TEXT,
            enabled INTEGER DEFAULT 1,
            admin_tuned INTEGER DEFAULT 0
        );
        -- v0.37.0: Лесозаготовка — враги ресурсной локации в лесу
        -- (Лесная змея и Неясыть). Набор колонок как у mine_enemies.
        CREATE TABLE IF NOT EXISTS logging_enemies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            key TEXT,
            spot TEXT DEFAULT 'logging',
            name TEXT NOT NULL,
            hp INTEGER DEFAULT 30,
            dmg_min INTEGER DEFAULT 5,
            dmg_max INTEGER DEFAULT 9,
            dodge INTEGER DEFAULT 0,
            loss_ap INTEGER DEFAULT 0,
            bleed_chance INTEGER DEFAULT 0,
            bleed_dmg INTEGER DEFAULT 0,
            chance REAL DEFAULT 0,
            pity_target INTEGER DEFAULT 0,
            reward_nm INTEGER DEFAULT 0,
            drops TEXT DEFAULT '[]',
            description TEXT,
            image TEXT,
            photo_key TEXT,
            enabled INTEGER DEFAULT 1,
            admin_tuned INTEGER DEFAULT 0
        );

        -- Враги Огненного Лабиринта (событие «Дни Пламенного Круговорота»).
        CREATE TABLE IF NOT EXISTS firelab_enemies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            key TEXT,
            spot TEXT DEFAULT 'firelab',
            name TEXT NOT NULL,
            hp INTEGER DEFAULT 30,
            dmg_min INTEGER DEFAULT 5,
            dmg_max INTEGER DEFAULT 9,
            armor INTEGER DEFAULT 0,
            dodge INTEGER DEFAULT 0,
            loss_ap INTEGER DEFAULT 0,
            bleed_chance INTEGER DEFAULT 0,
            bleed_dmg INTEGER DEFAULT 0,
            chance REAL DEFAULT 0,
            pity_target INTEGER DEFAULT 0,
            reward_nm INTEGER DEFAULT 0,
            drops TEXT DEFAULT '[]',
            description TEXT,
            image TEXT,
            photo_key TEXT,
            enabled INTEGER DEFAULT 1,
            admin_tuned INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS wall_posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            text TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            created_day TEXT NOT NULL DEFAULT '',
            tier INTEGER DEFAULT 0,
            cost INTEGER DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        );

        CREATE TABLE IF NOT EXISTS wall_archives (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            period_start TEXT NOT NULL DEFAULT '',
            period_end TEXT NOT NULL DEFAULT '',
            post_count INTEGER DEFAULT 0,
            archived_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS wall_archive_posts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            archive_id INTEGER NOT NULL,
            post_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            text TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT '',
            created_day TEXT NOT NULL DEFAULT '',
            cost INTEGER DEFAULT 0,
            tier INTEGER DEFAULT 0
        );

        CREATE TABLE IF NOT EXISTS clans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            kind TEXT NOT NULL DEFAULT 'clan',          -- 'clan' | 'party'
            name TEXT NOT NULL,
            description TEXT DEFAULT '',
            photo_file_id TEXT,
            leader_id INTEGER,
            created_by INTEGER,
            tree_amber_at TEXT DEFAULT NULL,            -- Древо: таймер Эссии
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS clan_members (
            clan_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            role TEXT NOT NULL DEFAULT 'member',
            joined_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (clan_id, user_id)
        );

        CREATE TABLE IF NOT EXISTS clan_requests (
            clan_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (clan_id, user_id)
        );

        CREATE TABLE IF NOT EXISTS clan_storage (
            clan_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            qty INTEGER NOT NULL DEFAULT 0,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (clan_id, item_id)
        );

        CREATE TABLE IF NOT EXISTS clan_build_contrib (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            clan_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            qty INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        );

        CREATE INDEX IF NOT EXISTS idx_clan_storage_clan ON clan_storage(clan_id);
        CREATE INDEX IF NOT EXISTS idx_clan_contrib_clan ON clan_build_contrib(clan_id);

        CREATE TABLE IF NOT EXISTS clan_buildings (
            clan_id INTEGER PRIMARY KEY,
            building_type TEXT,
            target_type TEXT,
            status TEXT NOT NULL DEFAULT 'choosing',
            required_json TEXT,
            price_nm INTEGER DEFAULT 0,
            chosen_at TIMESTAMP,
            started_at TIMESTAMP,
            completes_at TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            building_photo_file_id TEXT
        );

        CREATE TABLE IF NOT EXISTS clan_expansions (
            clan_id INTEGER NOT NULL,
            slot_index INTEGER NOT NULL,
            expansion_type TEXT NOT NULL,
            expansion_level INTEGER DEFAULT 1,
            installed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (clan_id, slot_index)
        );

        CREATE UNIQUE INDEX IF NOT EXISTS idx_clan_expansion_type
            ON clan_expansions(clan_id, expansion_type);

        CREATE TABLE IF NOT EXISTS clan_garden (
            clan_id INTEGER NOT NULL,
            plot_index INTEGER NOT NULL,
            seed_name TEXT NOT NULL,
            plant_name TEXT,
            planted_by INTEGER,
            stage_started_at REAL,
            last_harvest_at REAL,
            planted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (clan_id, plot_index)
        );

        -- Клановая библиотека рецептов (Фаза 6).
        CREATE TABLE IF NOT EXISTS clan_recipes (
            clan_id INTEGER NOT NULL,
            recipe_id INTEGER NOT NULL,
            donated_by INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (clan_id, recipe_id)
        );
        CREATE INDEX IF NOT EXISTS idx_clan_recipes_clan ON clan_recipes(clan_id);

        -- Клановая лавка (Фаза 7): витрина расширения «shop».
        CREATE TABLE IF NOT EXISTS clan_shop_items (
            clan_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            price INTEGER NOT NULL,
            stock INTEGER DEFAULT -1,
            is_active INTEGER DEFAULT 1,
            PRIMARY KEY (clan_id, item_id)
        );
        CREATE INDEX IF NOT EXISTS idx_clan_shop_clan ON clan_shop_items(clan_id);

        -- Суточный лимит покупок (Фаза 7): счётчик на (клан, пилот, день).
        CREATE TABLE IF NOT EXISTS clan_shop_purchases (
            clan_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            buy_day TEXT NOT NULL DEFAULT '',
            qty INTEGER DEFAULT 0,
            PRIMARY KEY (clan_id, user_id, buy_day)
        );

        -- Дни Пламенного Круговорота: сессии Огненного Лабиринта (событие).
        CREATE TABLE IF NOT EXISTS fire_lab_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'active',      -- active/dead/left/finished/expired/event_closed
            hp INTEGER NOT NULL DEFAULT 0,
            hp_max INTEGER NOT NULL DEFAULT 0,
            steps INTEGER NOT NULL DEFAULT 0,           -- комнат-развилок пройдено
            path_history TEXT NOT NULL DEFAULT '[]',    -- выбранные пути ('L'/'S'/'R')
            blessing INTEGER NOT NULL DEFAULT 0,        -- благословение Древа Огня (эта сессия)
            well_visits INTEGER NOT NULL DEFAULT 0,
            tree_visits INTEGER NOT NULL DEFAULT 0,
            chest_visits INTEGER NOT NULL DEFAULT 0,
            boss_defeated INTEGER NOT NULL DEFAULT 0,
            entered_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_active_at TIMESTAMP,
            ended_at TIMESTAMP
        );
        CREATE INDEX IF NOT EXISTS idx_fire_lab_user ON fire_lab_sessions(user_id, status);

        -- Учёт входов в лабиринт (дневной лимит: (user, day) → count).
        CREATE TABLE IF NOT EXISTS fire_lab_entries (
            user_id INTEGER NOT NULL,
            day TEXT NOT NULL DEFAULT '',
            qty INTEGER DEFAULT 0,
            PRIMARY KEY (user_id, day)
        );

        -- Огненное эхо: Тир сложности лабиринта у пилота (кап FIRE_LAB_TIER_MAX).
        CREATE TABLE IF NOT EXISTS fire_lab_tier (
            user_id INTEGER PRIMARY KEY,
            tier INTEGER NOT NULL DEFAULT 0,
            runs INTEGER NOT NULL DEFAULT 0,            -- сколько раз пройдено 25 комнат
            updated_at TIMESTAMP
        );

        CREATE TABLE IF NOT EXISTS user_recipes (
            user_id INTEGER NOT NULL,
            recipe_id INTEGER NOT NULL,
            learned_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            PRIMARY KEY (user_id, recipe_id)
        );

        -- Книга рецептов: предмет-книга (items, category='recipes') -> набор рецептов.
        -- Пустых книг не бывает (менеджер требует минимум один рецепт).
        CREATE TABLE IF NOT EXISTS recipe_book_items (
            book_item_id INTEGER NOT NULL,
            recipe_id INTEGER NOT NULL,
            PRIMARY KEY (book_item_id, recipe_id)
        );
    """)
    await conn.commit()

    # Миграция: колонки required_status и sort_order (если нет)
    await _ensure_column(conn, "items", "required_status", "TEXT")
    await _ensure_column(conn, "buildings", "required_status", "TEXT")
    await _ensure_column(conn, "statuses", "sort_order", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "clan_members", "role", "TEXT NOT NULL DEFAULT 'member'")
    await _backfill_clan_member_roles()
    await _ensure_column(conn, "users", "promoted_rank", "TEXT")
    await _ensure_column(conn, "users", "lang", "TEXT DEFAULT 'ru'")
    # Тратимый опыт: копится 1:1 с суточным фармом, не облагается налогом, звание
    # по нему НЕ считается (звание — по users.troops). Создан для будущего магазина
    # уникальных покупок: тратить можно, звания остаются.
    xp_added = await _ensure_column(conn, "users", "xp_balance", "INTEGER DEFAULT 0")
    # v0.18.5: накопительный опыт выравнивается с войсками ОДИН раз. Поле появилось
    # позже (v0.17.0), поэтому у ветеранов xp_balance меньше troops: раньше опыт
    # копился только с новых выплат. Тратить опыт пока негде (магазин уникальных
    # покупок не реализован), поэтому разово приравниваем к войскам. Повторно не
    # запускается (флаг в settings): в будущем расхождение станет законным.
    _xp_backfill = await (await conn.execute(
        "SELECT value FROM settings WHERE key = 'xp_backfill_v0185'")).fetchone()
    if not _xp_backfill:
        await conn.execute("UPDATE users SET xp_balance = troops "
                           "WHERE COALESCE(xp_balance, 0) < troops")
        await conn.execute(
            "INSERT INTO settings (key, value) VALUES ('xp_backfill_v0185', '1') "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value")
        await conn.commit()
        logger.info("Накопительный опыт выровнен с войсками (v0.18.5)")
    await _ensure_column(conn, "users", "notify_enabled", "INTEGER DEFAULT 1")
    await _ensure_column(conn, "users", "profile_public", "INTEGER DEFAULT 1")
    await _ensure_column(conn, "users", "about", "TEXT DEFAULT ''")
    await _ensure_column(conn, "users", "equipment", "TEXT DEFAULT '{}'")
    await _ensure_column(conn, "users", "salary", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "users", "salary_period_days", "INTEGER DEFAULT 7")
    await _ensure_column(conn, "users", "last_salary_date", "TIMESTAMP")
    await _ensure_column(conn, "users", "salary_debt", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "items", "armor", "INTEGER DEFAULT 0")
    # Критический удар пилота: шанс в процентах и множитель урона.
    # Суммируются по всем надетым предметам — см. get_player_crit_chance.
    await _ensure_column(conn, "items", "crit_chance", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "items", "crit_mult", "REAL DEFAULT 0")
    # Слот тела для предметов снаряжения: 'head' | 'body' | 'hands' | 'legs' (ботинки) | 'pants' (штаны)
    await _ensure_column(conn, "items", "equip_slot", "TEXT")
    await conn.execute("UPDATE items SET equip_slot = 'head' WHERE name = 'Лётный шлем' AND equip_slot IS NULL")
    await conn.execute("UPDATE items SET equip_slot = 'body' WHERE category = 'equipment' AND armor > 0 AND equip_slot IS NULL")
    await _ensure_column(conn, "reports", "total_troops", "INTEGER DEFAULT 0")
    # credited_troops без DEFAULT: у старых отчётов (до миграции) будет NULL
    await _ensure_column(conn, "reports", "credited_troops", "INTEGER")
    # paid=1 — отчёт оплачен суточным начислением. При создании колонки старые
    # одобренные отчёты уже оплачены старой механикой (начисление при одобрении) —
    # помечаем их оплаченными ОДИН раз, чтобы суточная выплата не задвоила им начисление.
    # ВАЖНО: выполняется только при создании колонки. Безусловный UPDATE при каждом
    # старте помечал бы «оплаченными» одобренные, но ещё не выплаченные отчёты
    # (payout_reports идёт раз в сутки), и они терялись навсегда без начисления.
    paid_created = await _ensure_column(conn, "reports", "paid", "INTEGER DEFAULT 0")
    if paid_created:
        await conn.execute("UPDATE reports SET paid = 1 WHERE status = 'approved'")
    # v0.43.17: причина отклонения (пилот обязан её увидеть) и имя проверяющего —
    # в карточке отчёта показываем имя в боте, а не Telegram ID. reviewed_by_name —
    # снимок на момент решения: позывной проверяющего может измениться позже.
    await _ensure_column(conn, "reports", "reject_reason", "TEXT")
    await _ensure_column(conn, "reports", "reviewed_by_name", "TEXT")
    # reviewed_at — когда проверяющий принял решение (UTC). Нужно списку «Отклонённые»:
    # он показывает только свежие отклонения (неделя), а не весь архив.
    await _ensure_column(conn, "reports", "reviewed_at", "TEXT")
    # v0.17.0: отчётные сутки идут от выплаты до выплаты, оплата — по заявке «за сутки»
    # (раньше она упиралась в прирост «всего», из-за чего честные заявки обнулялись).
    # Висящие отчёты, посчитанные по старому правилу в ноль, пересчитываем — иначе
    # они так и висели бы с нулевой суммой. Условие самопроверяющееся (висящий отчёт
    # с нулевым засчитанным и ненулевой заявкой), поэтому повторный старт безвреден.
    stale_pending = await (await conn.execute(
        "SELECT id, user_id, troops_reported FROM reports "
        "WHERE status = 'pending' AND COALESCE(credited_troops, 0) = 0 "
        "AND COALESCE(troops_reported, 0) > 0"
    )).fetchall()
    for _r in stale_pending:
        _ctx = await report_payout_context(_r['user_id'], _r['troops_reported'],
                                           exclude_id=_r['id'])
        await conn.execute("UPDATE reports SET credited_troops = ? WHERE id = ?",
                           (_ctx["payable"], _r['id']))
    if stale_pending:
        await conn.commit()
        logger.info("Отчёты пересчитаны под новое правило оплаты: %d", len(stale_pending))
    # v0.17.0: накопленный пересчёт статистики регионов — она хранится готовой
    # (region_stats), а пересчитывалась только по кнопке админа. После смены правила
    # в таблице лежат значения, посчитанные по старой логике (суточный заработок за
    # окно 24ч), поэтому пересчитываем на старте: иначе после деплоя админ увидел бы
    # старые числа до первого суточного цикла. Дальше цикл поддерживает их сам.
    # v0.22.2: имена колонок региональной статистики врали. troops_24h и
    # active_pilots_72h обещали окна времени (24 часа / 72 часа), а окна нет: это
    # «остаток» — сумма «всего» каждого пилота по его последнему одобренному отчёту,
    # и сколько пилотов этот отчёт сдали. «troops_total» читается как «всего сил»,
    # но новичок всё равно ждёт потока, поэтому смысл держится в докстринге
    # recompute_region_stats(), а не в имени колонки.
    _region_stats_cols = {r['name'] for r in await (await conn.execute(
        "PRAGMA table_info(region_stats)")).fetchall()}
    for _old, _new in (("troops_24h", "troops_total"),
                       ("active_pilots_72h", "pilots_count")):
        if _old in _region_stats_cols:
            await conn.execute(
                f"ALTER TABLE region_stats RENAME COLUMN {_old} TO {_new}")
    await conn.commit()
    _old_stats = await (await conn.execute(
        "SELECT COUNT(*) AS n FROM region_stats")).fetchone()
    if _old_stats and _old_stats['n']:
        try:
            await recompute_region_stats()
            logger.info("Статистика регионов пересчитана под новое правило")
        except Exception as e:
            logger.error("Не удалось пересчитать статистику регионов: %s", e)
    # v0.18.0: «Офицерский стек» выведен из игры — он был старой версией «Сержантской
    # трости» (⚔️2 без эффекта против ⚔️3 с оглушением). Странность была в том, что
    # предмет держался на сиде ensure_kvp_items(): удаление из БД не помогало, он
    # воскресал при каждом старте. Теперь сид переписан на трость, поэтому здесь
    # же убираем сам стек. Удаляем только если его никто не держит: сорванная
    # выдача хуже, чем лишний товар в каталоге — такой случай лучше разбирать руками.
    _stick = await (await conn.execute(
        "SELECT id FROM items WHERE name = 'Офицерский стек'")).fetchone()
    if _stick:
        _holders = await (await conn.execute(
            "SELECT COUNT(*) AS n FROM inventory WHERE item_id = ?",
            (_stick['id'],))).fetchone()
        if not _holders['n']:
            await conn.execute("DELETE FROM items WHERE id = ?", (_stick['id'],))
            logger.info("«Офицерский стек» удалён: заменён «Сержантской тростью»")
        else:
            logger.warning(
                "«Офицерский стек» остался в игре: %d шт. у игроков", _holders['n'])
    # Трость была продублирована в дропе босса курса (25%, добавлено админом вручную
    # в БД): из-за этого она фармилась повторно, без ограничения «раз за аккаунт».
    # Теперь единственный путь — 30% с босса прямо в коде курса (kvp.py), один раз.
    _cane = await (await conn.execute(
        "SELECT id FROM items WHERE name = ?", (KVP_CANE_NAME,))).fetchone()
    _cane_id = _cane['id'] if _cane else None
    _drops_fixed = 0
    for _enemy in await (await conn.execute(
            "SELECT id, drops FROM dungeon_enemies "
            "WHERE name = ? AND drops IS NOT NULL", ('Старший сержант',))).fetchall():
        try:
            _drops = json.loads(_enemy['drops'] or '[]')
        except (TypeError, ValueError):
            continue
        if not isinstance(_drops, list) or not _drops:
            continue
        _kept = [d for d in _drops
                 if not (isinstance(d, dict)
                         and ((_cane_id and d.get('item_id') == _cane_id)
                              or d.get('item') == KVP_CANE_NAME))]
        if len(_kept) != len(_drops):
            await conn.execute("UPDATE dungeon_enemies SET drops = ? WHERE id = ?",
                               (json.dumps(_kept, ensure_ascii=False), _enemy['id']))
            _drops_fixed += 1
    if _drops_fixed:
        await conn.commit()
        logger.info("Дроп «Сержантской трости» убран из врагов: %d", _drops_fixed)
    await _ensure_column(conn, "player_dungeon_run", "loot_nm", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "player_dungeon_run", "started_at", "TIMESTAMP DEFAULT CURRENT_TIMESTAMP")
    # «Аптечка» — это +AP (энергетик); лечит HP в данже «Малая настойка здоровья»
    await conn.execute("UPDATE items SET name = 'Энергетик', description = 'Восстанавливает силы: даёт +AP при использовании.' WHERE name = 'Аптечка'")
    await _ensure_column(conn, "users", "ap_restored_day", "TEXT DEFAULT NULL")
    await _ensure_column(conn, "users", "ap_restored_today", "INTEGER DEFAULT 0")
    # Дом Дуэлей: личный рейтинг и статистика поединков.
    await _ensure_column(conn, "users", "duel_rating", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "users", "duel_wins", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "users", "duel_losses", "INTEGER DEFAULT 0")
    # Время последней активности (epoch, сек). Обновляется middleware при каждом
    # апдейте игрока и используется для показа статуса онлайна в Доме Дуэлей.
    await _ensure_column(conn, "users", "last_active", "REAL DEFAULT 0")
    await _ensure_column(conn, "items", "damage", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "items", "heal", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "dungeon_enemies", "drops", "TEXT DEFAULT '[]'")
    await _ensure_column(conn, "dungeon_enemies", "image", "TEXT")
    await _ensure_column(conn, "dungeon_enemies", "poison_chance", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "dungeon_enemies", "poison_dmg", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "dungeon_enemies", "description", "TEXT")
    await _ensure_column(conn, "dungeon_enemies", "dodge", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "dungeon_enemies", "damage_min", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "dungeon_enemies", "damage_max", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "dungeon_enemies", "armor", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "dungeon_enemies", "dodge_chance", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "dungeon_enemies", "crit_chance", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "dungeon_enemies", "crit_mult", "REAL DEFAULT 1.5")
    await _ensure_column(conn, "dungeon_enemies", "abilities", "TEXT DEFAULT '[]'")
    await _ensure_column(conn, "forest_enemies", "armor", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "forest_enemies", "dodge_chance", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "forest_enemies", "crit_chance", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "forest_enemies", "crit_mult", "REAL DEFAULT 1.5")
    await _ensure_column(conn, "forest_enemies", "abilities", "TEXT DEFAULT '[]'")
    # v0.23.3: кровотечение у внешних врагов (волк в лесу и т.п.).
    await _ensure_column(conn, "forest_enemies", "bleed_chance", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "forest_enemies", "bleed_dmg", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "fishing_enemies", "bleed_chance", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "fishing_enemies", "bleed_dmg", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "fishing_enemies", "armor", "INTEGER DEFAULT 0")
    # v0.31.0: Железная копи — те же внешние колонки для mine_enemies.
    await _ensure_column(conn, "mine_enemies", "armor", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "mine_enemies", "dodge_chance", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "mine_enemies", "crit_chance", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "mine_enemies", "crit_mult", "REAL DEFAULT 1.5")
    await _ensure_column(conn, "mine_enemies", "abilities", "TEXT DEFAULT '[]'")
    await _ensure_column(conn, "mine_enemies", "bleed_chance", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "mine_enemies", "bleed_dmg", "INTEGER DEFAULT 0")
    # v0.37.0: Лесозаготовка — те же внешние колонки для logging_enemies
    # (яда змеи хватает полей bleed_* из CREATE TABLE, остальное — редактору).
    await _ensure_column(conn, "logging_enemies", "armor", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "logging_enemies", "dodge_chance", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "logging_enemies", "crit_chance", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "logging_enemies", "crit_mult", "REAL DEFAULT 1.5")
    await _ensure_column(conn, "logging_enemies", "abilities", "TEXT DEFAULT '[]'")
    # v0.38.0: единая система эффектов при ударе врага. Колонка хранит
    # JSON-массив [{"kind": "bleed", "chance": 25, "dmg": 4}, ...] у всех
    # врагов; legacy-колонки bleed_*/poison_*/frostbite_chance мигрируются
    # в неё при старте (_migrate_enemy_on_hit_effects) и больше не читаются.
    for _t in ("dungeon_enemies", "forest_enemies", "fishing_enemies",
               "mine_enemies", "logging_enemies"):
        await _ensure_column(conn, _t, "on_hit_effects", "TEXT DEFAULT NULL")
    # Иммунитеты и сопротивления врага к эффектам: {"immune": [вид...], "resist": {вид: доля}}.
    await _ensure_column(conn, "dungeon_enemies", "effect_resist", "TEXT DEFAULT NULL")
    # admin_tuned=1 в обычных врагах dungeon не должен мешать: миграции по дропам
    # (ensure_dungeon_enemy_drops / seed_kvp) запускаются только по admin_tuned>0
    await _ensure_column(conn, "dungeon_enemies", "admin_tuned", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "items", "cure_poison", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "locations", "preview_photo", "TEXT")
    await _ensure_column(conn, "locations", "photo_dawn", "TEXT")
    await _ensure_column(conn, "locations", "photo_day", "TEXT")
    await _ensure_column(conn, "locations", "photo_sunset", "TEXT")
    await _ensure_column(conn, "locations", "photo_night", "TEXT")
    # v0.15.22: счётчик входов в локацию (для анализа популярности аспектов)
    await _ensure_column(conn, "locations", "visits", "INTEGER DEFAULT 0")
    # v0.15.23: регенерация расходника — % от эффективного лечения, разливается
    # по ходам боя и затухает (см. regen_amounts в bot/handlers/dungeon.py).
    await _ensure_column(conn, "items", "regen", "INTEGER DEFAULT 0")
    # Подземелья: картинка входа по времени суток (как у локаций)
    await _ensure_column(conn, "dungeons", "photo_dawn", "TEXT")
    await _ensure_column(conn, "dungeons", "photo_day", "TEXT")
    await _ensure_column(conn, "dungeons", "photo_sunset", "TEXT")
    await _ensure_column(conn, "dungeons", "photo_night", "TEXT")
    # Картинки комнат-препятствий К.В.П. (вода/верёвка), задаются админом
    await _ensure_column(conn, "dungeons", "photo_water", "TEXT")
    await _ensure_column(conn, "dungeons", "photo_rope", "TEXT")
    await _ensure_column(conn, "park_statues", "season_images", "TEXT")
    # excluded=1 — рыбу убрали из водоёма через админа: пул её не показывает,
    # а стартовая синхронизация (ensure_water_fish) не возвращает её обратно.
    await _ensure_column(conn, "water_fish", "excluded", "INTEGER DEFAULT 0")
    # Рыбалка: выбранная игроком наживка ('worms'/'spider'/'none', '' = авто)
    await _ensure_column(conn, "users", "fishing_bait", "TEXT DEFAULT ''")
    # Позывной пилота (игровой ник, выставляется админом; показывается в карточке)
    await _ensure_column(conn, "users", "callsign", "TEXT")
    await _ensure_column(conn, "users", "gender", "TEXT")
    await _ensure_column(conn, "users", "frost_hits", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "users", "frost_day", "TEXT")
    await _ensure_column(conn, "users", "snow_misses", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "snow_defense", "fort_icy", "INTEGER NOT NULL DEFAULT 0")
    await _ensure_column(conn, "users", "artel_quest_done", "INTEGER NOT NULL DEFAULT 0")
    await _ensure_column(conn, "users", "gather_buff_left", "INTEGER NOT NULL DEFAULT 0")
    await _ensure_column(conn, "users", "axe_quest_done", "INTEGER NOT NULL DEFAULT 0")
    await _ensure_column(conn, "snow_rating", "reached_at", "TEXT")
    await _ensure_column(conn, "users", "active_buff_day", "TEXT")
    # Ушиб руки (топор отскочил в плечо): сколько попыток рубки/руды ещё дороже
    await _ensure_column(conn, "users", "arm_hurt_left", "INTEGER DEFAULT 0")
    # v0.43.17: старым отчётам (решения до миграции) подставляем имя проверяющего из
    # users по ID — в карточке и в архиве вместо номера должно быть имя в боте.
    # reviewed_by = 0 — автоодобрение, имени нет. Только NULL — повторный старт безвреден.
    await conn.execute(
        """UPDATE reports SET reviewed_by_name = (
               SELECT COALESCE(NULLIF(TRIM(u.callsign), ''),
                               CASE WHEN COALESCE(TRIM(u.username), '') <> ''
                                    THEN '@' || TRIM(u.username) END,
                               NULLIF(TRIM(u.first_name), ''))
               FROM users u WHERE u.user_id = reports.reviewed_by)
           WHERE COALESCE(reviewed_by, 0) <> 0 AND reviewed_by_name IS NULL"""
    )
    # Награды: картинка и процентные бонусы (в % к атаке/защите/уклонению/рыбалке и +HP)
    await _ensure_column(conn, "awards", "image", "TEXT")
    await _ensure_column(conn, "awards", "bonus_attack", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "awards", "bonus_defense", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "awards", "bonus_dodge", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "awards", "bonus_fishing", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "awards", "bonus_hp", "INTEGER DEFAULT 0")
    # v0.20.0: бонус к шансу критического удара (в процентах). Складывается
    # с базовым шансом по званию и с crit_chance снаряжения.
    await _ensure_column(conn, "awards", "bonus_crit", "INTEGER DEFAULT 0")
    # v0.18.2: экономические бонусы медалей — скидка в магазине (в %) и
    # снижение налога с отчёта (в процентных пунктах от ставки).
    await _ensure_column(conn, "awards", "bonus_shop_discount", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "awards", "bonus_report_tax", "INTEGER DEFAULT 0")
    # v0.18.13: денежные премии наград — разовая (при выдаче) и ежемесячная,
    # выплачиваются ТОЛЬКО из казны (treasury), никогда не создаются из воздуха.
    await _ensure_column(conn, "awards", "reward_nm", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "awards", "monthly_nm", "INTEGER DEFAULT 0")
    # v0.22.16: достижения. Строки awards выступают «уровнями» ачивки:
    # achievement_key/achievement_level связывают награду с DEF-уровнем,
    # bonus_json хранит точечные бонусы уровня (лечение, ОД, шанс лута/редкого,
    # урон по контексту, яд, наценку рынка и т.п.), которые нельзя вынести в
    # глобальные bonus_* — те применяются только в своих игровых точках.
    await _ensure_column(conn, "awards", "achievement_key", "TEXT DEFAULT NULL")
    await _ensure_column(conn, "awards", "achievement_level", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "awards", "bonus_json", "TEXT DEFAULT '{}'")
    # v0.32.1: второе фото в обращениях НИИ (до 2 скриншотов)
    await _ensure_column(conn, "nii_reports", "photo2_file_id", "TEXT DEFAULT NULL")
    # Формирования ВВС (редактор в штабе): поля добавляются на случай старой
    # схемы без них.
    await _ensure_column(conn, "wings", "num", "TEXT DEFAULT ''")
    await _ensure_column(conn, "wings", "abbr", "TEXT DEFAULT ''")
    await _ensure_column(conn, "wings", "name", "TEXT DEFAULT ''")
    await _ensure_column(conn, "wings", "callsign", "TEXT DEFAULT ''")
    await _ensure_column(conn, "wings", "emoji", "TEXT DEFAULT ''")
    await _ensure_column(conn, "wings", "sort_order", "INTEGER DEFAULT 0")
    # Счётчик водорослей (для «несварения»: >6 в сутки → запрет расходников на 24 ч)
    await _ensure_column(conn, "users", "seaweed_used_today", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "users", "seaweed_used_day", "TEXT DEFAULT NULL")
    # День последнего суточного восстановления ОД: рестарты бота посреди дня
    # не начисляют +100 ОД повторно, восстановление срабатывает раз в сутки.
    await _ensure_column(conn, "users", "ap_recovery_day", "TEXT DEFAULT NULL")
    # Счётчик бутылок пива (для состояний «пьян»/«очень пьян»)
    await _ensure_column(conn, "users", "beer_used_today", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "users", "beer_used_day", "TEXT DEFAULT NULL")
    await _ensure_column(conn, "items", "drink_effect", "TEXT DEFAULT NULL")
    await _ensure_column(conn, "users", "alcohol_weak_used_today", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "users", "alcohol_weak_used_day", "TEXT DEFAULT NULL")
    await _ensure_column(conn, "users", "alcohol_strong_used_today", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "users", "alcohol_strong_used_day", "TEXT DEFAULT NULL")
    # Спец-отдел: неверные попытки ввода кода и время блокировки покупок (бан на 24 ч)
    await _ensure_column(conn, "users", "special_fails_today", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "users", "special_blocked_until", "TEXT DEFAULT NULL")
    # Опросы: кто и когда закрыл (для архива закрытых голосований)
    await _ensure_column(conn, "polls", "closed_by", "INTEGER")
    await _ensure_column(conn, "polls", "closed_at", "TIMESTAMP")
    # Срок годности жареной рыбы (время истечения в инвентаре)
    await _ensure_column(conn, "inventory", "expires_at", "TIMESTAMP")
    # Данные растения в кадке при хранении в инвентаре (переезд / снятие)
    await _ensure_column(conn, "inventory", "plant_data", "TEXT")
    # Срок годности сырой (неприготовленной) рыбы: 4 дня с момента поимки.
    # У старых уловов expires_at пустой — они считаются свежими (фолбэк в коде).
    await _ensure_column(conn, "fish_catches", "expires_at", "TIMESTAMP")
    # Фонтан в парке: 1 восстановление ОД в сутки
    await _ensure_column(conn, "users", "fountain_used_day", "TEXT DEFAULT NULL")
    await _ensure_column(conn, "users", "fountain_used_today", "INTEGER DEFAULT 0")
    # Душевая в жилье: 1 восстановление ОД в сутки (душевая +25, ванна с душем +50)
    await _ensure_column(conn, "users", "shower_used_day", "TEXT DEFAULT NULL")
    # v0.41.2 Ф4б: Лампа Круговорота в личном жилье (генератор, не привязан к празднику)
    await _ensure_column(conn, "users", "lantern_medit_day", "TEXT DEFAULT NULL")
    await _ensure_column(conn, "users", "lantern_amber_at", "TEXT DEFAULT NULL")
    # v0.41.4: Древо Пламенного Круговорота (клан. расширение 'tree')
    await _ensure_column(conn, "clans", "tree_amber_at", "TEXT DEFAULT NULL")
    await conn.execute(FIRE_TREE_MEDIT_TABLE_SQL)
    await _ensure_column(conn, "users", "shower_used_today", "INTEGER DEFAULT 0")
    # Выкуп рыбы казной: суточный лимит НМ на игрока (FISH_TREASURY_DAILY_LIMIT)
    await _ensure_column(conn, "users", "fish_sold_day", "TEXT DEFAULT NULL")
    await _ensure_column(conn, "users", "fish_sold_today", "INTEGER DEFAULT 0")
    # v0.18.15: счётчик попыток сбора грибов с момента последней встречи кабана.
    await _ensure_column(conn, "users", "forest_attempts_since_boar", "INTEGER DEFAULT 0")
    # v0.23.3: отдельный счётчик для гарантии волка (не реже, чем раз в 24 поиска).
    await _ensure_column(conn, "users", "forest_attempts_since_wolf", "INTEGER DEFAULT 0")
    # v0.31.0: счётчик попыток добычи руды с последней встречи с Летучей мышью
    # (гарантия встречи раз в MINE_BAT_PITY_TARGET попыток).
    await _ensure_column(conn, "users", "mine_attempts_since_bat", "INTEGER DEFAULT 0")
    # v0.37.0: счётчики попыток рубки Лесозаготовки с последней встречи
    # со Змеёй и с Неясытью (у каждого врага свой, как у кабана и волка).
    await _ensure_column(conn, "users", "logging_attempts_since_snake", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "users", "logging_attempts_since_owl", "INTEGER DEFAULT 0")
    # v0.18.16: выкуп грибов казной — суточный лимит НМ на игрока
    # (FOREST_SOLD_DAILY_LIMIT). Счётчик сбрасывается при смене суток МСК.
    await _ensure_column(conn, "users", "forest_sold_day", "TEXT DEFAULT NULL")
    await _ensure_column(conn, "users", "forest_sold_today", "INTEGER DEFAULT 0")
    # v0.18.17: сезонные картинки локаций (JSON {сезон: {время суток: file_id}}).
    # Задаются в админ-редакторе локаций, показываются по календарю (см. utils.helpers).
    await _ensure_column(conn, "locations", "season_photos", "TEXT DEFAULT NULL")
    # v0.18.18: отдельная картинка опушки леса (грибы). Намеренно не картинка
    # входа в лес: опушка — самостоятельная картинка, задаётся админом отдельно.
    await _ensure_column(conn, "locations", "fire_photo", "TEXT DEFAULT NULL")
    await _ensure_column(conn, "locations", "newyear_photo", "TEXT DEFAULT NULL")
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS cube_progress ("
        "user_id INTEGER PRIMARY KEY, deaths INTEGER NOT NULL DEFAULT 0, "
        "intro_seen INTEGER NOT NULL DEFAULT 0)")
    await _ensure_column(conn, "cube_progress", "entry_intro_shown", "INTEGER NOT NULL DEFAULT 0")
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS cube_pool ("
        "code TEXT PRIMARY KEY, room_type TEXT NOT NULL)")
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS cube_runs ("
        "user_id INTEGER PRIMARY KEY, codes TEXT NOT NULL, types TEXT NOT NULL, pos INTEGER NOT NULL DEFAULT 0, "
        "hp INTEGER NOT NULL, hp_max_delta INTEGER NOT NULL DEFAULT 0, armor_bonus INTEGER NOT NULL DEFAULT 0, "
        "sub_boss_defeated INTEGER NOT NULL DEFAULT 0, normal_since_charge INTEGER NOT NULL DEFAULT 0, "
        "enemy_key TEXT, enemy_hp INTEGER NOT NULL DEFAULT 0, glade_used INTEGER NOT NULL DEFAULT 0)")
    for column in ("forge_left", "tree_left", "cave_left", "forge_dmg", "tree_regen", "cave_dodge",
                   "bars_left", "bars_cd"):
        await _ensure_column(conn, "cube_runs", column, "INTEGER NOT NULL DEFAULT 0")
    await _ensure_column(conn, "cube_runs", "loadout", "TEXT NOT NULL DEFAULT '[]'")
    await _ensure_column(conn, "cube_runs", "mine_left", "INTEGER NOT NULL DEFAULT 0")
    await _ensure_column(conn, "cube_runs", "choices", "TEXT NOT NULL DEFAULT '[]'")
    await _ensure_column(conn, "cube_runs", "water_used", "INTEGER NOT NULL DEFAULT 0")
    await _ensure_column(conn, "cube_runs", "flask_filled", "INTEGER NOT NULL DEFAULT 0")
    for column in ("bars_atk", "bars_next", "enemy_bleed", "frost_left", "enemy_round", "shock_left"):
        await _ensure_column(conn, "cube_runs", column, "INTEGER NOT NULL DEFAULT 0")
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS cube_power ("
        "user_id INTEGER PRIMARY KEY, power INTEGER NOT NULL DEFAULT 0)")
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS cube_daily ("
        "user_id INTEGER NOT NULL, day TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 0, "
        "free_used INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (user_id, day))")
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS cube_sharpen ("
        "user_id INTEGER PRIMARY KEY, battles_left INTEGER NOT NULL DEFAULT 0, "
        "power INTEGER NOT NULL DEFAULT 0, free_used INTEGER NOT NULL DEFAULT 0)")
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS newyear_forge_paper ("
        "user_id INTEGER PRIMARY KEY, granted_at TEXT NOT NULL)")
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS newyear_forge_access ("
        "user_id INTEGER PRIMARY KEY, opened_at TEXT NOT NULL)")
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS newyear_forge_deposits ("
        "user_id INTEGER NOT NULL, item_name TEXT NOT NULL, qty INTEGER NOT NULL DEFAULT 0, "
        "PRIMARY KEY (user_id, item_name))")
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS newyear_gifts ("
        "user_id INTEGER PRIMARY KEY, claimed_at TEXT NOT NULL)")
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS lottery_tickets ("
        "number INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, bought_at TEXT NOT NULL)")
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS lottery_winners ("
        "user_id INTEGER PRIMARY KEY, number INTEGER NOT NULL, prize INTEGER NOT NULL, draw_at TEXT NOT NULL)")
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS newyear_enemies ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, key TEXT, spot TEXT DEFAULT 'newyear', "
        "name TEXT NOT NULL, hp INTEGER DEFAULT 30, dmg_min INTEGER DEFAULT 5, dmg_max INTEGER DEFAULT 9, "
        "armor INTEGER DEFAULT 0, dodge INTEGER DEFAULT 0, loss_ap INTEGER DEFAULT 0, "
        "bleed_chance INTEGER DEFAULT 0, bleed_dmg INTEGER DEFAULT 0, chance REAL DEFAULT 0, "
        "pity_target INTEGER DEFAULT 0, reward_nm INTEGER DEFAULT 0, drops TEXT DEFAULT '[]', "
        "description TEXT, image TEXT, photo_key TEXT, enabled INTEGER DEFAULT 1, "
        "admin_tuned INTEGER DEFAULT 0)")
    # Эффекты при ударе врагов куба (обморожение и др.), единая система onhit.
    await _ensure_column(conn, "newyear_enemies", "on_hit_effects", "TEXT DEFAULT NULL")
    await _ensure_column(conn, "locations", "glade_photo", "TEXT DEFAULT NULL")
    await _ensure_column(conn, "locations", "clearing_photo", "TEXT DEFAULT NULL")
    # v0.32.0: отдельная картинка 1-го уровня шахт (Железная копь) — по аналогии
    # с опушкой/прогалиной леса: вход в копь и спуск внутрь — разные картинки.
    await _ensure_column(conn, "locations", "mine_level_photo", "TEXT DEFAULT NULL")
    await _ensure_column(conn, "locations", "mine_level2_photo", "TEXT DEFAULT NULL")
    await _ensure_column(conn, "locations", "mine_level3_photo", "TEXT DEFAULT NULL")
    # v0.32.1: внутренняя картинка Городских складов (отдельно от превью)
    await _ensure_column(conn, "locations", "storage_photo", "TEXT DEFAULT NULL")
    # v0.37.1: внутренняя картинка Лесозаготовки (фон окна рубки) — по аналогии
    # с опушкой/прогалиной леса: задаётся в картинках локации «Лес», хранится на
    # строке леса; без неё окно берёт сезонный локальный файл (city/logging).
    await _ensure_column(conn, "locations", "logging_photo", "TEXT DEFAULT NULL")
    await _ensure_column(conn, "locations", "artel_photo", "TEXT DEFAULT NULL")
    # v0.18.18: лес разделён на две зоны — опушка (glade) и лесная поляна
    # (clearing). Пул грибов каждой зоны — в forest_zone_pool, сам каталог грибов
    # (forest_mushrooms) остаётся общим: один и тот же гриб может попадать и на
    # опушку, и на поляну, но со своим весом в каждой зоне.
    await _ensure_column(conn, "forest_mushrooms", "zone", "TEXT DEFAULT 'clearing'")
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS forest_zone_pool (
            area TEXT NOT NULL DEFAULT 'clearing',
            season TEXT NOT NULL DEFAULT 'all',
            mushroom_id INTEGER NOT NULL,
            chance INTEGER DEFAULT 10,
            PRIMARY KEY (area, season, mushroom_id)
        )
    """)
    await _migrate_forest_pool_seasons(conn)
    # Настройки зон леса: цена поиска в ОД, допуск туристов, кабан, открытость.
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS forest_zones (
            key TEXT PRIMARY KEY,
            title TEXT,
            ap_cost INTEGER DEFAULT 4,
            allow_tourists INTEGER DEFAULT 0,
            boar_enabled INTEGER DEFAULT 0,
            boar_chance INTEGER DEFAULT 8,
            boar_every INTEGER DEFAULT 12,
            enabled INTEGER DEFAULT 1
        )
    """)
    # Общие настройки леса (выкуп казной) — key/value, чтобы не плодить колонки.
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS forest_settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)
    # Встроенные расширения жилья (например, кухня в студии): embedded=1 — не возвращается
    # в инвентарь при переезде и не может быть снята вручную.
    await _ensure_column(conn, "housing_slots", "embedded", "INTEGER DEFAULT 0")
    # Счётчик установок расширений: первая в доме — бесплатно, далее перепланировка платная.
    await _ensure_column(conn, "player_housing", "expansions_installed", "INTEGER DEFAULT 0")
    # v0.19.0: жизнь опроса ограничена POLL_MAX_DAYS суток. closes_at проставляется
    # при создании опроса (create_poll), поэтому уже созданные опросы получают срок
    # от своего created_at, а не от даты деплоя. created_at в polls кладётся
    # CURRENT_TIMESTAMP (UTC, 'YYYY-MM-DD HH:MM:SS') — прибавляем к нему сутки.
    await _ensure_column(conn, "polls", "closes_at", "TIMESTAMP")
    await conn.execute(
        "UPDATE polls SET closes_at = datetime(created_at, ?) "
        "WHERE is_active = 1 AND (closes_at IS NULL OR closes_at = '')",
        (f"+{config.POLL_MAX_DAYS} days",)
    )
    # Архив опросов библиотеки: попадает всё, что вытеснено из меню голосования
    # (старше POLL_VISIBLE новейших). is_archived — флаг «в архиве», archived_day —
    # дата (МСК, 'YYYY-MM-DD') ухода в архив: по ней раздел «Опросы» в библиотеке
    # группирует записи по дням.
    await _ensure_column(conn, "polls", "is_archived", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "polls", "archived_day", "TEXT DEFAULT ''")
    # Речь представителя: обращения к городу (лимит REP_SPEECH_PER_DAY в сутки).
    # created_day — ключ суток МСК для суточного лимита, edited — правил ли
    # представитель уже опубликованное обращение.
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS rep_speeches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            text TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            created_day TEXT NOT NULL DEFAULT '',
            edited INTEGER DEFAULT 0,
            FOREIGN KEY (user_id) REFERENCES users(user_id)
        )
    """)
    # Убраны из магазина товары без функционала (вернуть можно через админ-добавление товаров)
    await conn.execute("UPDATE items SET is_available = 0 WHERE name IN "
                       "('Ангар-бокс','Металл','Кристаллы','Медаль «Крыло»','Топливо','Ремкомплект')")
    # Лётный шлем — только броня, без урона.
# Если колонка armor добавилась после сида (значение осталось 0), восстанавливаем значения.
    await conn.execute("UPDATE items SET damage = 0 WHERE name = 'Лётный шлем'")
    await conn.execute("UPDATE items SET armor = 4 WHERE name = 'Лётный шлем' AND armor = 0")
    # Базовые статусы иерархии: Пилот — гражданин (0), Турист — гость (-10).
    # Старые записи Пилота, которым ранее могли поставить высокий уровень, возвращаем к 0.
    await conn.execute("UPDATE statuses SET sort_order = 2 WHERE access_tag = 'pilot'")
    await conn.execute("UPDATE statuses SET sort_order = -10 WHERE access_tag = 'tourist'")
    # v0.19.12: кабану поднято HP до 40. Правки админа (admin_tuned=1) не трогаем.
    await conn.execute(
        "UPDATE forest_enemies SET hp = ? WHERE key = 'boar' AND hp < ? AND admin_tuned = 0",
        (FOREST_BOAR_HP, FOREST_BOAR_HP))
    # v0.10.0: рынок (слоты продажи + лицензия) и налог на жильё
    await _ensure_column(conn, "dungeons", "is_training", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "users", "market_license_expires", "TEXT DEFAULT NULL")
    await _ensure_column(conn, "users", "callsign_free_used", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "market_fish", "base_price", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "player_housing", "tax_last_check", "TEXT DEFAULT NULL")
    await _ensure_column(conn, "player_housing", "tax_unpaid_months", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "market_items", "qty", "INTEGER DEFAULT 1")
    # Купленные в магазине единицы внутри лота: при покупке с рынка уходят к покупателю с флагом.
    await _ensure_column(conn, "market_items", "shop_qty", "INTEGER DEFAULT 0")
    # v0.12.0: расширение Крысиного Подвала — 2 этажа, кровотечение и обморожение.
    # Кровотечение (bleed): урон каждый ход, спадает через N ходов. Обморожение:
    # снижает лечение, снимается напитками (cure_frostbite) или само через N ходов.
    await _ensure_column(conn, "dungeon_enemies", "bleed_chance", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "dungeon_enemies", "bleed_dmg", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "dungeon_enemies", "frostbite_chance", "INTEGER DEFAULT 0")
    # items.cure_frostbite=1 — напиток снимает обморожение в бою подземелья.
    await _ensure_column(conn, "items", "cure_frostbite", "INTEGER DEFAULT 0")
    # battle_dodge_pct — бафф уворота в %, действует на весь бой с тем врагом, против которого выпит.
    await _ensure_column(conn, "items", "battle_dodge_pct", "INTEGER DEFAULT 0")
    # dungeons.rooms_map — число обычных комнат по этажам (JSON-массив, e.g. [9,8]).
    # Босс этажа встречается, когда room_number >= rooms_map[floor-1].
    await _ensure_column(conn, "dungeons", "rooms_map", "TEXT")
    # v0.13.2: предметы, которые можно выставлять на рыночную витрину
    # (рынок), а не только продавать скупщику. Не выставленные — только скупщик.
    await _ensure_column(conn, "items", "market_ok", "INTEGER DEFAULT 0")
    # v0.13.3: тип улова — 'fish' (рыба: вес, порча) или 'resource' (находка:
    # без срока годности, ингредиент). Также тип на записи водоёма.
    await _ensure_column(conn, "fish_catches", "kind", "TEXT DEFAULT 'fish'")
    await _ensure_column(conn, "water_fish", "kind", "TEXT DEFAULT 'fish'")
    # v0.22.18: супер-редкая рыба — ловится только пилотами с достижением
    # «Бывалый» 4-го уровня (bonus super_rare). Помечается админом.
    await _ensure_column(conn, "water_fish", "super_rare", "INTEGER DEFAULT 0")
    # v0.13.7: как называется выросшее растение в кадке (для предметов-семечек).
    # Задаётся админом в мастере создания товара (шаг для категории "seeds").
    await _ensure_column(conn, "items", "plant_name", "TEXT")
    # v0.13.7: разовый backfill — у уже существующего семечка яблони
    # название растения в кадке = «Яблоня».
    await conn.execute(
        "UPDATE items SET plant_name = 'Яблоня' "
        "WHERE category = 'seeds' AND name = 'Яблочное семечко' AND plant_name IS NULL")
    # v0.14.3: особые эффекты оружия (на врага в бою подземелья).
    # weapon_effect: 'poison' | 'bleed' | 'frostbite' | 'stun' | NULL (нет эффекта);
    # weapon_effect_chance: шанс срабатывания при попадании, %;
    # для DoT (poison/bleed/frostbite) weapon_effect_dmg — урон за ход;
    # для 'stun' weapon_effect_dmg — штраф к точности врага, % (шанс его промаха).
    await _ensure_column(conn, "items", "weapon_effect", "TEXT")
    await _ensure_column(conn, "items", "weapon_effect_chance", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "items", "weapon_effect_dmg", "INTEGER DEFAULT 0")
    # Второй эффект оружия (глефа: оглушение + электричество, шанс у каждого свой; v0.51.x).
    await _ensure_column(conn, "items", "weapon_effect2", "TEXT")
    await _ensure_column(conn, "items", "weapon_effect2_chance", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "items", "weapon_effect2_dmg", "INTEGER DEFAULT 0")
    # v0.41.2 Огненный Лабиринт (Фаза 4): экип-бонусы лечения/уклонения.
    # heal_bonus_pct — % к лечению расходников; dodge_bonus — +пп к уклонению.
    await _ensure_column(conn, "items", "heal_bonus_pct", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "items", "dodge_bonus", "INTEGER DEFAULT 0")
    # v0.41.4 «Предания предков»: нестандартная длительность регенерации (ходы)
    # и суточный баф уворота от расходника.
    await _ensure_column(conn, "items", "regen_turns", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "items", "dodge_buff_pct", "INTEGER DEFAULT 0")
    # Авто-выкладка «как госпоставка»: раз в неделю конечный остаток доводится до
    # restock_target. Безлимитные товары (stock = -1) не трогаются.
    await _ensure_column(conn, "items", "restock_enabled", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "items", "restock_target", "INTEGER DEFAULT 0")
    # Лимит на руках на аккаунт: сколько купленных в магазине штук можно держать (0 = без лимита).
    # inventory.shop_qty — сколько из quantity куплено в магазине; добытое/скрафченное не считается.
    await _ensure_column(conn, "items", "shop_limit", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "inventory", "shop_qty", "INTEGER DEFAULT 0")
    # Мешок добычи: остаток карточек пилота по активности (рубка, руда). comp_key — состав,
    # на котором собран мешок: если шансы изменились (инструмент, бонус), мешок пересобирается.
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS gather_bags (user_id INTEGER NOT NULL, "
        "activity TEXT NOT NULL, cards TEXT NOT NULL, comp_key TEXT NOT NULL, "
        "PRIMARY KEY (user_id, activity))")
    # Порядок расхода «сначала добытое, потом купленное»: если количество упало ниже числа
    # купленных, то ушли купленные и счётчик подтягивается к остатку. Срабатывает на любой
    # UPDATE количества, поэтому пропустить путь расхода нельзя.
    await conn.execute(
        "CREATE TRIGGER IF NOT EXISTS trg_inventory_shop_clamp "
        "AFTER UPDATE OF quantity ON inventory WHEN NEW.quantity < OLD.quantity "
        "BEGIN UPDATE inventory SET shop_qty = MIN(shop_qty, NEW.quantity) WHERE id = NEW.id; END")
    # Журнал движений инвентаря: каждое изменение количества пишется триггером, поэтому
    # ни один путь (покупка, продажа, перевод, очистка, крафт) не может его обойти.
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS inventory_moves ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, item_id INTEGER NOT NULL, "
        "delta INTEGER NOT NULL, qty_after INTEGER NOT NULL, "
        "created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    await conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_inventory_moves_user ON inventory_moves (user_id, created_at)")
    await conn.execute(
        "CREATE TRIGGER IF NOT EXISTS trg_inventory_move_insert AFTER INSERT ON inventory "
        "BEGIN INSERT INTO inventory_moves (user_id, item_id, delta, qty_after) "
        "VALUES (NEW.user_id, NEW.item_id, NEW.quantity, NEW.quantity); END")
    await conn.execute(
        "CREATE TRIGGER IF NOT EXISTS trg_inventory_move_update AFTER UPDATE OF quantity ON inventory "
        "WHEN NEW.quantity <> OLD.quantity "
        "BEGIN INSERT INTO inventory_moves (user_id, item_id, delta, qty_after) "
        "VALUES (NEW.user_id, NEW.item_id, NEW.quantity - OLD.quantity, NEW.quantity); END")
    await conn.execute(
        "CREATE TRIGGER IF NOT EXISTS trg_inventory_move_delete AFTER DELETE ON inventory "
        "BEGIN INSERT INTO inventory_moves (user_id, item_id, delta, qty_after) "
        "VALUES (OLD.user_id, OLD.item_id, -OLD.quantity, 0); END")
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS shop_buy_cooldown ("
        "user_id INTEGER NOT NULL, item_id INTEGER NOT NULL, last_at REAL NOT NULL, "
        "PRIMARY KEY (user_id, item_id))")
    # Журнал передач предметов: кто, кому, что, сколько и сколько из них «магазинных».
    # Рыночные сделки пишутся с source='market_buy'/'market_cancel'/'fish_market_buy'.
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS item_transfers ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, from_user INTEGER NOT NULL, to_user INTEGER NOT NULL, "
        "item_id INTEGER NOT NULL, qty INTEGER NOT NULL, shop_units INTEGER NOT NULL DEFAULT 0, "
        "source TEXT NOT NULL, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    # Название предмета в журналах (чтобы читать логи без таблицы items). Старые строки — дозаполняем.
    await _ensure_column(conn, "item_transfers", "item_name", "TEXT DEFAULT NULL")
    await _ensure_column(conn, "city_storage_log", "item_name", "TEXT DEFAULT NULL")
    await conn.execute(
        "UPDATE item_transfers SET item_name = (SELECT name FROM items WHERE items.id = item_transfers.item_id) "
        "WHERE item_name IS NULL")
    await conn.execute(
        "UPDATE city_storage_log SET item_name = (SELECT name FROM items WHERE items.id = city_storage_log.item_id) "
        "WHERE item_name IS NULL")
    await conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_item_transfers_from ON item_transfers (from_user, id)")
    await conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_item_transfers_to ON item_transfers (to_user, id)")
    # Журнал продаж казне: скупщик (source='scalper') и рыбный скупщик ('fish_scalper').
    # total — сумма, которую получил пилот; tax — налог (0, пока у скупщика налога нет).
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS sale_log ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, item_id INTEGER, "
        "qty INTEGER, unit_price INTEGER, total INTEGER, tax INTEGER DEFAULT 0, bucket TEXT, "
        "source TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    await conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_sale_log_user ON sale_log (user_id, created_at)")
    # Журнал крафта: одна строка на успешно выданный крафт (см. log_craft).
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS craft_log ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, recipe_id INTEGER, "
        "recipe_name TEXT, result_item_name TEXT, result_qty INTEGER, ap_cost INTEGER, "
        "station TEXT, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    await conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_craft_log_user ON craft_log (user_id, created_at)")
    # Яд на оружии: привязан к предмету (смена оружия его не применяет), считает оставшиеся бои.
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS weapon_poison ("
        "user_id INTEGER NOT NULL, item_id INTEGER NOT NULL, chance INTEGER NOT NULL, "
        "dmg INTEGER NOT NULL, fights_left INTEGER NOT NULL, "
        "PRIMARY KEY (user_id, item_id))")
    # Снимок экономики раз в сутки: баланс казны, сумма НМ на руках у пилотов.
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS economy_snapshot ("
        "day TEXT PRIMARY KEY, treasury_balance INTEGER, players_nm INTEGER, "
        "players INTEGER, created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    # Журнал боёв: одна строка на завершённый бой (см. log_combat_fight).
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS combat_log ("
        "id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER NOT NULL, source TEXT NOT NULL, "
        "enemy_key TEXT, enemy_name TEXT, outcome TEXT NOT NULL, rounds INTEGER DEFAULT 0, "
        "pilot_hp_start INTEGER, pilot_hp_end INTEGER, enemy_hp_start INTEGER, enemy_hp_end INTEGER, "
        "dmg_dealt INTEGER DEFAULT 0, dmg_taken INTEGER DEFAULT 0, ap_spent INTEGER DEFAULT 0, "
        "nm_delta INTEGER DEFAULT 0, loot TEXT, onhit_json TEXT, "
        "created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)")
    await conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_combat_log_user ON combat_log (user_id, id)")
    await conn.execute(
        "CREATE INDEX IF NOT EXISTS idx_combat_log_enemy ON combat_log (enemy_key, created_at)")
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS user_processing_skills ("
        "user_id INTEGER NOT NULL, skill TEXT NOT NULL, PRIMARY KEY (user_id, skill))")
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS user_bookshelf ("
        "user_id INTEGER NOT NULL, book_item_id INTEGER NOT NULL, placed_at REAL NOT NULL, "
        "PRIMARY KEY (user_id, book_item_id))")
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS clan_library_books ("
        "clan_id INTEGER NOT NULL, book_item_id INTEGER NOT NULL, added_by INTEGER, added_at REAL NOT NULL, "
        "PRIMARY KEY (clan_id, book_item_id))")
    await _ensure_column(conn, "users", "dodge_buff_until", "TEXT DEFAULT NULL")
    await _ensure_column(conn, "users", "dodge_buff_pct", "INTEGER DEFAULT 0")
    # v0.41.3: переименование трёх праздничных рыб (скрытые лут-предметы, а не
    # магазинные) — для БД, засеянной ещё со старыми именами v0.41.2.
    await conn.execute(
        "UPDATE items SET name = 'Спектральная Латимерия' WHERE name = 'Призрачный Осетр'")
    await conn.execute(
        "UPDATE items SET name = 'Скелетная Арована' WHERE name = 'Костяная Душа'")
    await conn.execute(
        "UPDATE items SET name = 'Пылающая Душа' WHERE name = 'Пламенный Карп'")
    # v0.41.3: в дефолтных описаниях леденца/пирога теперь указано лечение в бою
    # (перезаписываем только дефолтные тексты — ручные правки админа не трогаем).
    await conn.execute(
        "UPDATE items SET description = "
        "'Леденец из праздника Круговорота: обжигает язык, гасит голод и "
        "чуть-чуть лечит. +12 HP в бою.' "
        "WHERE name = 'Леденец языков пламени' AND description = "
        "'Леденец из праздника Круговорота: обжигает язык, гасит голод и "
        "чуть-чуть лечит.'")
    await conn.execute(
        "UPDATE items SET description = "
        "'Ломоть тыквенного пирога с праздничного стола: тёплая корочка, "
        "внутри — золотистая тыква и искры корицы. +15 HP в бою.' "
        "WHERE name = 'Кусочек тыквенного пирога' AND description = "
        "'Ломоть тыквенного пирога с праздничного стола: тёплая корочка, "
        "внутри — золотистая тыква и искры корицы.'")
    # v0.41.4: пирог — затухающая регенерация (механика items.regen, как у
    # рыбного пирога): +50% от лечения, разлитая на 3 хода боя.
    await conn.execute(
        "UPDATE items SET regen = 50 "
        "WHERE name = 'Кусочек тыквенного пирога' AND regen = 0")
    # v0.41.3: праздничные предметы не видны в магазине (только лут/крафт);
    # лов/рынок/скупка не трогаются — правила «как у обычного улова» остаются.
    await conn.execute(
        "UPDATE items SET is_available = 0 WHERE name IN ("
        "'Спектральная Латимерия', 'Скелетная Арована', 'Пылающая Душа',"
        "'Пучок сена', 'Ветка дерева', 'Рецепт: Тыквенный пирог',"
        "'Рецепт: Обжигающая трость', 'Леденец языков пламени',"
        "'Кусочек тыквенного пирога', 'Семечко тыквы', 'Тыква',"
        "'Перо ворона', 'Моток железной проволоки', 'Ручное пламенеющее устройство',"
        "'Яйца', 'Огненный венец', 'Плащ Памяти',"
        "'Перчатки стража посевов', 'Вилы', 'Обжигающая трость',"
        "'Лампа Круговорота', 'Пламя Памяти', 'Эссенция Памяти')")
    # v0.15.0: авиакрыло пилота ('1'/'2'/'3' → метка в utils/wings.py; NULL — нет крыла).
    await _ensure_column(conn, "users", "wing", "TEXT")
    # v0.21.0: users.legioner — «легионерный» флаг. НЕ в иерархии статусов:
    # кеп доступа и запрет голосования считаются по нему, а не по sort_order.
    await _ensure_column(conn, "users", "legioner", "INTEGER DEFAULT 0")
    # v0.13.3: рыба (предметы категории fishing) выставляется на рынок по
    # умолчанию. Разовое обновление для уже существующих предметов.
    cur = await conn.execute(
        "SELECT value FROM settings WHERE key = 'mig_v0133_fish_market_ok'")
    if not (await cur.fetchone()):
        await conn.execute("UPDATE items SET market_ok = 1 WHERE category = 'fishing'")
        await conn.execute(
            "INSERT OR REPLACE INTO settings (key, value) VALUES ('mig_v0133_fish_market_ok', '1')")
    await conn.commit()
    await ensure_base_statuses()
    # v0.15.24: авто-статусы по званиям — разовый бэкфилл по текущим войскам/званиям.
    mig_statuses = await (await conn.execute(
        "SELECT value FROM settings WHERE key = 'mig_rank_statuses'")).fetchone()
    if not mig_statuses:
        await backfill_rank_statuses()
        await conn.execute(
            "INSERT OR REPLACE INTO settings (key, value) VALUES ('mig_rank_statuses', '1')")
        await conn.commit()
    # v0.18.14: кумулятивная выдача статусов по званию — догонка. Раньше выдавался
    # статус только за текущее звание, и игроки, перешагнувшие закреплённую ступень
    # (Ефрейтор → «Пилот 2 класса») до задней следующей, теряли статус безвозвратно.
    mig_statuses_v2 = await (await conn.execute(
        "SELECT value FROM settings WHERE key = 'mig_rank_statuses_v2'")).fetchone()
    if not mig_statuses_v2:
        await backfill_rank_statuses()
        await conn.execute(
            "INSERT OR REPLACE INTO settings (key, value) VALUES ('mig_rank_statuses_v2', '1')")
        await conn.commit()
    # v0.15.17: единая шкала статусов — «Пилот» → «Пилот 2 класса», «VIP» → «Ас».
    # Старые теги удаляются, игроки и товары переводятся на новые.
    for old_tag, new_tag in (("pilot", "pilot2"), ("vip", "ace"), ("WHR", "keeper")):
        old = await (await conn.execute(
            "SELECT id FROM statuses WHERE access_tag = ?", (old_tag,))).fetchone()
        if not old:
            continue
        new = await (await conn.execute(
            "SELECT id FROM statuses WHERE access_tag = ?", (new_tag,))).fetchone()
        if new:
            await conn.execute(
                "UPDATE user_statuses SET status_id = ? WHERE status_id = ?",
                (new["id"], old["id"]))
            await conn.execute("DELETE FROM statuses WHERE id = ?", (old["id"],))
        else:
            await conn.execute(
                "UPDATE statuses SET access_tag = ?, name = ?, sort_order = 100 WHERE id = ?",
                (new_tag, "Хранитель", old["id"]))
    await conn.execute(
        "UPDATE items SET required_status = 'pilot2' WHERE required_status = 'pilot'")
    await conn.execute(
        "UPDATE items SET required_status = 'master_pilot' WHERE required_status = 'vip'")
    await conn.execute(
        "UPDATE buildings SET required_status = 'pilot2' WHERE required_status = 'pilot'")
    # v0.15.18: жильё с параметрами в самом предмете — тип (housing_type) и число
    # слотов расширений (housing_slots; NULL = число слота по умолчанию типа).
    # В player_housing хранится отображаемое название дома (housing_label, например
    # «Особняк №1») и индивидуальный лимит слотов (housing_slots).
    await _ensure_column(conn, "items", "housing_type", "TEXT")
    await _ensure_column(conn, "items", "housing_slots", "INTEGER")
    await _ensure_column(conn, "player_housing", "housing_label", "TEXT")
    await _ensure_column(conn, "player_housing", "housing_slots", "INTEGER")
    # v0.15.28: «только лут» — предмет существует как дроп врагов и не попадает
    # в витрину магазина (get_available_items/visible_items его скрывают).
    await _ensure_column(conn, "items", "loot_only", "INTEGER DEFAULT 0")
    # v0.23.3: player_dmg_min/max — рудимент: урон пилота считается общей
    # боевой моделью (utils/combat_model), из строки врага он не берётся.
    # Убираем колонки у старых БД (у свежих их уже нет в CREATE TABLE).
    for _enemy_table in ("forest_enemies", "fishing_enemies"):
        await _drop_column(conn, _enemy_table, "player_dmg_min")
        await _drop_column(conn, _enemy_table, "player_dmg_max")
    await conn.commit()
    await seed_locations(conn)
    await ensure_frost_location_blocks(conn)
    # Снятые с игры предметы (T-Меч, T-Броня, учебные машины) — полное удаление.
    await purge_retired_items()
    # v0.18.13: казна платит награды → исторические выплаты значков списываем
    # с казны задним числом; формирования ВВС читаем в кэш штаба/профиля.
    await load_wings_cache()
    # v0.35.0: формирование «Резерв» — все пилоты (с гражданством) без крыла
    # переводятся в 'reserve'; при снятии крыла set_wing(None) тоже пишет 'reserve'.
    mig_reserve = await (await conn.execute(
        "SELECT value FROM settings WHERE key = 'mig_reserve_wing'")).fetchone()
    if not mig_reserve:
        # Граждане (user_statuses с access_tag пилотского уровня и выше, кроме
        # легионеров и туристов) — wing IS NULL → 'reserve'.
        await conn.execute("""
            UPDATE users SET wing = 'reserve'
            WHERE wing IS NULL
              AND user_id IN (
                  SELECT us.user_id FROM user_statuses us
                  JOIN statuses st ON st.id = us.status_id
                  WHERE st.access_tag IN ('pilot2','pilot1','veteran','master_pilot','ace')
              )
              AND COALESCE(legioner, 0) = 0
        """)
        await conn.execute(
            "INSERT OR REPLACE INTO settings (key, value) VALUES ('mig_reserve_wing', '1')")
        await conn.commit()
    await _balance_legacy_booklet_payouts()
    # v0.22.8: единые игровые сутки (10:00 МСК) — прижать «опережающие» ключи.
    await _normalize_daily_keys()
    # v0.38.0: legacy-колонки эффектов врагов (bleed_*/poison_*/frostbite_*)
    # переносим в on_hit_effects (JSON). Идемпотентно, по NULL-строкам.
    await _migrate_enemy_on_hit_effects()
    # v0.38.1: ребаланс водохранилища (цены форели + веса пула).
    await _migrate_reservoir_balance()
    await _migrate_fried_fish_prices()
    await _migrate_fish_dish_prices()
    await _migrate_spoiled_food_price()
    await _migrate_sugar_visible()
    await _migrate_forel_prices()
    await _migrate_mine_ore_prices()
    # Госзаказ казны: buyer_id = 0 не пользователь — снять FK на users (идемпотентно).
    await _migrate_market_contract_buyer_fk()
    # Клан-холл: фото готового здания (добавляет клан, админ проставляет)
    await _ensure_column(conn, "clan_buildings", "building_photo_file_id", "TEXT")
    for _col in ("photo_dawn", "photo_day", "photo_sunset", "photo_night"):
        await _ensure_column(conn, "clan_buildings", _col, "TEXT")
    # Земельный налог клан-холла: последний обработанный месяц и число неоплаченных месяцев.
    await _ensure_column(conn, "clan_buildings", "land_tax_last_check", "TEXT DEFAULT NULL")
    await _ensure_column(conn, "clan_buildings", "land_tax_unpaid", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "firelab_enemies", "on_hit_effects", "TEXT DEFAULT NULL")
    await _ensure_column(conn, "firelab_enemies", "armor", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "fire_lab_sessions", "enemy_json", "TEXT DEFAULT NULL")
    await _ensure_column(conn, "fire_lab_sessions", "effects_json", "TEXT DEFAULT NULL")
    await _ensure_column(conn, "fire_lab_sessions", "boss_encounters", "INTEGER DEFAULT 0")
    await _ensure_column(conn, "fire_lab_sessions", "fish_used", "INTEGER DEFAULT 0")
    # 1 — игрок сейчас в колодце (удочка доступна); любой шаг дальше сбрасывает флаг
    await _ensure_column(conn, "fire_lab_sessions", "well_open", "INTEGER DEFAULT 0")
    # 1 — игрок сейчас в комнате древа (пожертвования доступны); любой шаг дальше сбрасывает
    await _ensure_column(conn, "fire_lab_sessions", "tree_open", "INTEGER DEFAULT 0")
    # таблица создана ранней версией без этой колонки; CREATE IF NOT EXISTS её не добавит
    await _ensure_column(conn, "fire_lab_sessions", "last_active_at", "TIMESTAMP")
    # Праздничная рыбалка (Колодец): отмеченные виды рыбы пилота (UNIQUE).
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS user_fire_fish (
            user_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            marked_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, item_id)
        )
    """)
    await conn.commit()


async def _migrate_reservoir_balance():
    """v0.38.1: ребаланс подземного водохранилища.

    Цены «Светящаяся форель» (sell 600→450, price 1200→900) и «Жареный форель»
    (sell 1000→600, price 2000→1200), плюс веса пула (сом 62→70, угорь 33→25).
    Обновляет ТОЛЬКО строки с прежними значениями (не трогает админские правки
    на другие числа), идемпотентно при каждом старте.
    """
    conn = await get_db()
    price_fix = [
        ("Светящаяся форель", 1200, 900, 600, 450),
        ("Жареный форель", 2000, 1200, 1000, 600),
    ]
    for name, old_price, new_price, old_sell, new_sell in price_fix:
        await conn.execute(
            "UPDATE items SET price = ?, sell_price = ? "
            "WHERE name = ? AND price = ? AND sell_price = ?",
            (new_price, new_sell, name, old_price, old_sell))
    weight_fix = [("Мерцающий сом", 62, 70), ("Искрящийся угорь", 33, 25)]
    for name, old_w, new_w in weight_fix:
        item = await get_item_by_name(name)
        if item:
            await conn.execute(
                "UPDATE water_fish SET day_weight = ?, night_weight = ? "
                "WHERE water = 'reservoir' AND item_id = ? "
                "AND day_weight = ? AND night_weight = ?",
                (new_w, new_w, item['id'], old_w, old_w))
    await conn.commit()


async def _migrate_fried_fish_prices():
    """Жареная рыба продаётся на треть дороже сырой (×4/3), а не вдвое.

    Раньше жареный сом продавался за 260 при сыром за 120: это давало основной
    поток НМ мимо суточного лимита. Меняем только строки со старой ценой
    (идемпотентно при каждом старте, админские правки на другие числа не трогаем).
    """
    conn = await get_db()
    fix = [
        ("Жареный сиг", 30, 20), ("Жареный муксун", 70, 47),
        ("Жареный чир", 150, 107), ("Жареный налим", 220, 160),
        ("Жареный сом", 260, 160), ("Жареный угорь", 425, 333),
    ]
    for name, old_sell, new_sell in fix:
        await conn.execute(
            "UPDATE items SET sell_price = ? WHERE name = ? AND sell_price = ?",
            (new_sell, name, old_sell))
    await conn.commit()


async def _migrate_fish_dish_prices():
    """Блюда из рыбы продаются казне ×1.5 (сырая рыба подешевела, см. FISH_TREASURY_SALE_MULT).

    Меняем только строки со старой ценой (идемпотентно при каждом старте).
    """
    conn = await get_db()
    fix = [
        ("Рыбный пирог", 200, 300), ("Жареные рыбные ломтики", 20, 30),
        ("Рыбный стейк", 60, 90), ("Изысканный рыбный стейк", 150, 225),
        ("Рыбный стейк с грибным соусом", 60, 90),
        ("Филе северной рыбы в ягодной вуали", 80, 120),
    ]
    for name, old_sell, new_sell in fix:
        await conn.execute(
            "UPDATE items SET sell_price = ? WHERE name = ? AND sell_price = ?",
            (new_sell, name, old_sell))
    await conn.commit()


async def _migrate_forel_prices():
    """Светящаяся форель: 400 НМ (была 450); жареная форель: 533 НМ (×4/3, была 600).

    Меняем только строки со старыми значениями, админские правки не трогаем.
    """
    conn = await get_db()
    await conn.execute(
        "UPDATE items SET price = 800, sell_price = 400 "
        "WHERE name = 'Светящаяся форель' AND sell_price = 450")
    await conn.execute(
        "UPDATE items SET price = 1066, sell_price = 533 "
        "WHERE name = 'Жареный форель' AND sell_price = 600")
    await conn.commit()


async def _migrate_market_contract_buyer_fk():
    """Госзаказ казны: buyer_id = TREASURY_ID (0) — не строка users, FK на users снимаем.

    Пересборка market_contracts без FK на buyer_id; на свежей базе FK уже не создаётся.
    Идемпотентно: если FK на buyer_id нет, ничего не делает.
    """
    conn = await get_db()
    cur = await conn.execute("PRAGMA foreign_key_list(market_contracts)")
    if not [r for r in await cur.fetchall() if r['from'] == 'buyer_id']:
        return
    await conn.commit()
    await conn.execute("PRAGMA foreign_keys=OFF")
    await conn.executescript("""
        BEGIN;
        CREATE TABLE market_contracts_new (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            buyer_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            qty INTEGER NOT NULL,
            unit_price INTEGER NOT NULL,
            total INTEGER NOT NULL,
            tax INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'open',
            supplier_id INTEGER,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            expires_at TIMESTAMP NOT NULL,
            closed_at TIMESTAMP,
            FOREIGN KEY (item_id) REFERENCES items(id)
        );
        INSERT INTO market_contracts_new (id, buyer_id, item_id, qty, unit_price, total, tax, status,
            supplier_id, created_at, expires_at, closed_at)
            SELECT id, buyer_id, item_id, qty, unit_price, total, tax, status,
            supplier_id, created_at, expires_at, closed_at FROM market_contracts;
        DROP TABLE market_contracts;
        ALTER TABLE market_contracts_new RENAME TO market_contracts;
        CREATE INDEX IF NOT EXISTS idx_market_contracts_status ON market_contracts(status);
        COMMIT;
    """)
    await conn.execute("PRAGMA foreign_keys=ON")


async def _migrate_mine_ore_prices():
    """Цены руд 1 уровня по редкости (v0.43.33). Меняем только строки с нулевой ценой скупки:
    такие руды созданы без цены, админские правки на другие числа не трогаем."""
    conn = await get_db()
    prices = [
        ("Уголь", 20, 10, 1),
        ("Солевая руда", 30, 15, 2),
        ("Доломит", 120, 60, 3),
        ("Пирит", 180, 90, 4),
    ]
    for name, price, sell, rarity in prices:
        await conn.execute(
            "UPDATE items SET price = ?, sell_price = ?, rarity = ? "
            "WHERE name = ? AND sell_price = 0",
            (price, sell, rarity, name))
    # Железная руда: была 40/20, стала 50/25 (только строки со старой ценой).
    await conn.execute(
        "UPDATE items SET price = 50, sell_price = 25 WHERE name = ? AND sell_price = 20",
        ("Железная руда",))
    await conn.execute(
        "UPDATE items SET description = ? WHERE name = ? AND description LIKE ?",
        ("Кусок железной руды из копей Нордхайма. Крафтовое сырьё: казна покупает её, "
         "и её можно продать пачками по 5 на рынке игроков.",
         "Железная руда", "%на рынок игроков руда не выставляется%"))
    await conn.commit()


async def _migrate_sugar_visible():
    """«Сахар» — обычный ингредиент, не праздничный: выводим в магазин один раз.

    Раньше входил в праздничный список v0.41.3 (is_available = 0). Далее выкладка
    пополняет его по настройкам товара; скрыть его снова можно вручную в админке.
    """
    if await get_setting("sugar_visible_v0_43_31") == "1":
        return
    conn = await get_db()
    await conn.execute(
        "UPDATE items SET is_available = 1 WHERE name = ?", (config.FIRE_SUGAR_NAME,))
    await conn.commit()
    await set_setting("sugar_visible_v0_43_31", "1")


async def _migrate_spoiled_food_price():
    """«Испорченная еда» — один предмет для любой испорченной рыбы, цена низкая (3 НМ)."""
    conn = await get_db()
    await conn.execute(
        "UPDATE items SET sell_price = 3 WHERE name = ? AND sell_price = 0",
        (config.FIRE_SPOILED_FOOD_NAME,))
    await conn.commit()


async def _migrate_enemy_on_hit_effects():
    """v0.38.0: миграция legacy-колонок эффектов врагов в on_hit_effects.

    Заполняет только строки, где on_hit_effects IS NULL (идемпотентно при
    каждом старте). logging_enemies: bleed_* — это боевой яд змеи, поэтому
    мигрирует в kind='poison' (боевая семантика лесозаготовки).
    """
    conn = await get_db()
    frostbite_rounds = config.ON_HIT_EFFECTS["frostbite"].get("default_rounds", 4)
    plans = [
        ("dungeon_enemies", "bleed", ("bleed_chance", "bleed_dmg"), None),
        ("dungeon_enemies", "poison", ("poison_chance", "poison_dmg"), None),
        ("dungeon_enemies", "frostbite", ("frostbite_chance", None), frostbite_rounds),
        ("forest_enemies", "bleed", ("bleed_chance", "bleed_dmg"), None),
        ("fishing_enemies", "bleed", ("bleed_chance", "bleed_dmg"), None),
        ("mine_enemies", "bleed", ("bleed_chance", "bleed_dmg"), None),
        ("logging_enemies", "poison", ("bleed_chance", "bleed_dmg"), None),
    ]
    changed = False
    for table in ("dungeon_enemies", "forest_enemies", "fishing_enemies",
                  "mine_enemies", "logging_enemies"):
        cursor = await conn.execute(
            f"SELECT * FROM {table} WHERE on_hit_effects IS NULL")
        rows = await cursor.fetchall()
        for row in rows:
            keys = row.keys()
            effects = []
            for plan_table, kind, cols, rounds in plans:
                if plan_table != table or cols[0] not in keys:
                    continue
                chance = int(row[cols[0]] or 0)
                if chance <= 0:
                    continue
                eff = {"kind": kind, "chance": chance}
                if cols[1] and cols[1] in keys and int(row[cols[1]] or 0) > 0:
                    eff["dmg"] = int(row[cols[1]])
                if rounds:
                    eff["rounds"] = rounds
                effects.append(eff)
            await conn.execute(
                f"UPDATE {table} SET on_hit_effects = ? WHERE id = ?",
                (json.dumps(effects, ensure_ascii=False), row['id']))
            changed = True
    if changed:
        await conn.commit()


async def seed_locations(conn):
    """Засеивает базовые локации города (Ратуша, Библиотека) как пример управляемого доступа.

    Ратуша и Библиотека по умолчанию: режим 'all' (всем) + состояние «пьян»
    блокирует вход (сохраняем текущее поведение).
    """
    base = [
        ("townhall", "Ратуша", "Публичное здание города, где собираются пилоты и решаются вопросы города.",
         "all", None, ["пьян"], "city/rathaus"),
        ("library", "Библиотека", "Хранилище знаний Нордхайма. Вход по читательскому билету.",
         "all", None, ["пьян"], "city/library"),
        ("park", "Городской парк", "Тенистые аллеи, пруд и статуи. Открыт для всех — и для пилотов, и для туристов.",
         "all", None, ["пьян"], "city/park"),
        ("gossmi", "ГосСМИ", "Медиацентр Нордхайма. Здесь корреспонденты готовят выпуски городских новостей.",
         "all", None, ["пьян"], "city/media"),
        ("bank", "Банк", "НОРДБАНК — финансовое сердце Нордхайма: счета, переводы и казна. Для туристов счёт ограничен 200 НМ.",
         "all", None, ["пьян"], "city/bank"),
        ("kvp", "Курс выживания", "Курс выживания для пилотов. Набор испытаний для пилотов ВВС Нордхайма.",
         "all", None, ["пьян"], "city/kvp"),
        ("hq", "Штаб ВВС", "Командный центр военно-воздушных сил Нордхайма. Отсюда отдаются приказы авиакрыльям и комплектуется состав.",
         "all", None, ["пьян"], "city/hq"),
        ("contracts", "Доска контрактов", "Доска штаба сухопутных войск: контракты на зачистку подземелий. Вход по пилотскому удостоверению.",
         "all", None, ["пьян"], "city/contracts"),
        ("duel_house", "Дом Дуэлей", "Арена чести для пилотов: поединки один на один «зона на зону». Вход с пилота второго класса.",
         "min", "pilot2", ["пьян"], "city/duel_house"),
        ("nii", "НИИ Северной Кибернетики и кремниевых систем", "НИИ Северной Кибернетики и кремниевых систем: здесь пилоты оставляют жалобы и запросы на доработку бота.",
         "all", None, ["пьян"], "city/nii"),
        ("forest", "Лес на окраине", "Тёмный еловый лес на окраине Аркхольма. Здесь водятся грибы и не только: говорят, по опушкам бродит злобный кабан.",
         "all", None, ["пьян"], "city/forest"),
        ("mine", "Железная копи", "Тёплые штольни железных копей Нордхайма. Здесь добывают руду — и не только.",
         "min", "pilot2", ["пьян"], "city/mine"),
        ("storage", "Городские склады", "Складские ангары Аркхольма: сюда свозят ресурсы, выкупленные казной у пилотов. Вход с «Пилота 1 класса».",
         "min", "pilot1", ["пьян"], "city/storage"),
        # Доступ в МВД — не через access_mode/required_status, а хардкодом в
        # location_enter (как ГосСМИ и Штаб ВВС): роли МВД/Вице-доминуса/
        # Представителя/Хранителя либо статус «Хранитель» (keeper).
        ("mvd", "Здание МВД", "Здание Министерства внутренних дел Нордхайма. Здесь хранится архив сданных отчётов и ведётся проверка пилотской отчётности.",
         "all", None, ["пьян"], "city/mvd"),
        # Вход — хардкодом в location_enter (глава КГБ и Хранитель), как у МВД.
        ("kgb", "Здание КГБ", "Служба государственной безопасности Нордхайма. Здесь ведётся учёт личных дел пилотов и выдаются паспорта.",
         "all", None, ["пьян"], "city/kgb"),
    ]
    for key, name, desc, mode, req_status, blocking, preview in base:
        await conn.execute(
            "INSERT OR IGNORE INTO locations (key, name, description, access_mode, required_status, blocking_states, preview_photo) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (key, name, desc, mode, req_status, json.dumps(blocking, ensure_ascii=False), preview)
        )
    # Разовая миграция текста описания локации К.В.П. (не трогаем ручные правки админа).
    await conn.execute(
        "UPDATE locations SET description = ? WHERE key = 'kvp' AND description = ?",
        ("Курс выживания для пилотов. Набор испытаний для пилотов ВВС Нордхайма.",
         "Тренировочный полигон для пилотов. 8 комнат с препятствиями и босс — Старший сержант.")
    )
    # v0.23.3: Дом Дуэлей открыт с «Пилота 2 класса» — снижаем требование
    # (раньше pilot1) и правим текст, но только если строка ещё со старыми
    # значениями (ручные правки админа не затираем).
    await conn.execute(
        "UPDATE locations SET required_status = 'pilot2' "
        "WHERE key = 'duel_house' AND required_status = 'pilot1'")
    # Железная копь открыта с «Пилота 2 класса» (раньше pilot1). Меняем только старое значение.
    await conn.execute(
        "UPDATE locations SET required_status = 'pilot2' "
        "WHERE key = 'mine' AND required_status = 'pilot1'")
    await conn.execute(
        "UPDATE locations SET description = ? WHERE key = 'duel_house' AND description = ?",
        ("Арена чести для пилотов: поединки один на один «зона на зону». Вход с пилота второго класса.",
         "Арена чести для пилотов: поединки один на один «зона на зону». Вход с пилота первого класса.")
    )
    await conn.commit()


# ============ УДАЛЕНИЕ СНЯТЫХ С ИГРЫ ПРЕДМЕТОВ ============

# Предметы, полностью выведенные из игры: товары, инвентарь, снаряжение,
# дропы и сделки с ними очищаются при миграции.
RETIRED_ITEMS = ["Учебный истребитель", "Стандартный пулемёт", "T-Меч", "T-Броня",
                 "Бутылка пива",
                 # v0.43.10: серого волка заменил Белый Волк Севера (добычи не даёт),
                 # его лут стал недостижим — выводим из игры.
                 "Мясо волка", "Шкура волка", "Клык волка",
                 # Кислородная маска — тестовая заглушка стартового набора, удалена из сидов.
                 "Кислородная маска",
                 # Испорченная рыба старых видов (заменена «Испорченной едой»).
                 "Испорченный муксун", "Испорченный сиг", "Испорченный чир", "Испорченный налим",
                 "Испорченный сом", "Испорченный угорь", "Испорченный форель",
                 # Жареная рыба и мясо (0.47.0): блюда и их рецепты сняты. Жареный угорь
                 # в список не входит: две штуки на руках остаются, сам предмет не удаляется.
                 "Жареный сиг", "Жареный муксун", "Жареный чир", "Жареный налим", "Жареный сом",
                 "Жареный форель", "Жареная форель",
                 "Жареное мясо кабана", "Жареное мясо моллюска",
                 # Простые жареные грибы (0.47.1).
                 "Жареный опёнок", "Жареный подберёзовик", "Жареные лисички",
                 "Жареный белый гриб", "Жареный гиропор", "Жареный ежовик гребенчатый",
                 # Свитки-рецепты этих блюд.
                 "Рецепт: Жареный сиг", "Рецепт: Жареный муксун", "Рецепт: Жареный чир",
                 "Рецепт: Жареный налим", "Рецепт: Жареный сом", "Рецепт: Жареный угорь",
                 "Рецепт: Жареный форель", "Рецепт: Жареная форель", "Рецепт: Пожарить форель",
                 "Рецепт: Жареное мясо кабана", "Рецепт: Жареное мясо моллюска",
                 "Рецепт: Жареный опёнок", "Рецепт: Жареный подберёзовик", "Рецепт: Жареные лисички",
                 "Рецепт: Жареный белый гриб", "Рецепт: Жареный гиропор",
                 "Рецепт: Жареный ежовик гребенчатый"]

SPOILED_FISH_NAME = config.FIRE_SPOILED_FOOD_NAME


async def merge_spoiled_fish() -> int:
    """Старые виды «Испорченный …» → один предмет «Испорченная рыба».

    Запасы игроков переносятся в «Испорченную рыбу», старые предметы прячутся
    (is_available=0), записи не удаляются. Вызывается из ensure_life_items, где
    предмет уже засеян. Возвращает число перенесённых единиц.
    """
    conn = await get_db()
    target = await get_item_by_name(SPOILED_FISH_NAME)
    if not target:
        return 0
    cur = await conn.execute(
        "SELECT id FROM items WHERE name LIKE 'Испорченный %' AND id != ?", (target['id'],))
    old_ids = [r['id'] for r in await cur.fetchall()]
    moved = 0
    for oid in old_ids:
        cur = await conn.execute(
            "SELECT id, user_id, quantity FROM inventory WHERE item_id = ?", (oid,))
        for row in await cur.fetchall():
            qty = int(row['quantity'] or 0)
            if qty > 0:
                await add_inventory_item(row['user_id'], target['id'], qty)
                moved += qty
            await conn.execute("DELETE FROM inventory WHERE id = ?", (row['id'],))
        await conn.execute("UPDATE items SET is_available = 0 WHERE id = ?", (oid,))
    await conn.commit()
    return moved


async def purge_retired_items():
    """Убирает снятые с игры предметы из всех таблиц и колонок.

    Вызывается на старте: удаляет сами записи items и все ссылки на них
    (инвентарь, снаряжение, дропы, очереди производства, сделки, здания).
    """
    conn = await get_db()
    if not RETIRED_ITEMS:
        return False
    placeholders = ",".join("?" * len(RETIRED_ITEMS))
    cursor = await conn.execute(
        f"SELECT id FROM items WHERE name IN ({placeholders})", RETIRED_ITEMS
    )
    ids = [row["id"] for row in await cursor.fetchall()]
    if not ids:
        return False
    id_ph = ",".join("?" * len(ids))

    for table, col in (("inventory", "item_id"),
                       ("player_dungeon_inventory", "item_id"),
                       ("dungeon_rewards", "item_id"),
                       ("dungeon_items", "item_id"),
                       ("resource_sources", "item_id"),
                       ("fish_catches", "item_id"),
                       ("production_queue", "recipe_item_id"),
                       # v0.43.11: витрины игроков и городской склад тоже держат FK на
                       # items — без чистки DELETE падал с FOREIGN KEY constraint failed
                       # (бот уходил в crash-loop при выводе волчьего лута).
                       ("market_items", "item_id"),
                       ("market_fish", "item_id"),
                       ("city_storage", "item_id")):
        await conn.execute(f"DELETE FROM {table} WHERE {col} IN ({id_ph})", ids)
    await conn.execute(f"UPDATE trades SET from_item_id = NULL WHERE from_item_id IN ({id_ph})", ids)
    await conn.execute(f"UPDATE trades SET to_item_id = NULL WHERE to_item_id IN ({id_ph})", ids)
    await conn.execute(f"UPDATE buildings SET production_item_id = NULL WHERE production_item_id IN ({id_ph})", ids)

    # Снаряжение игроков: любые слоты equipment, ссылающиеся на удаляемые предметы.
    cur = await conn.execute("SELECT user_id, equipment FROM users WHERE equipment IS NOT NULL AND equipment != '{}'")
    for row in await cur.fetchall():
        try:
            eq = json.loads(row["equipment"])
        except (ValueError, TypeError):
            continue
        changed = False
        for slot in ("weapon", "armor", "weapon_aux", "head", "body", "hands", "legs", "pants",
                     "potion1", "potion2", "potion3"):
            if eq.get(slot) in ids:
                eq.pop(slot, None)
                changed = True
        if changed:
            await conn.execute(
                "UPDATE users SET equipment = ? WHERE user_id = ?",
                (json.dumps(eq, ensure_ascii=False), row["user_id"])
            )

    await conn.execute(f"DELETE FROM items WHERE id IN ({id_ph})", ids)
    await conn.commit()
    return True


# ============ ЕДИНАЯ ГРАДАЦИЯ РЕДКОСТИ (v0.43.10) ============

# Шкала взята с предметов «Пламенного Круговорота»: r1 — базовое сырьё/еда,
# r2 — качественное/обработанное, r3 — редкое (событийная экипировка, трофеи),
# r4 — шедевр (крафт-топ, самоцветы), r5 — легендарное (уникальные награды).
# Здесь — точечные исправления явных аномалий в уже существующих БД.
# Рецепты не трогаем: у них своя ось «сложность получения рецепта».
ITEM_RARITY_FIXES = (
    # Шкура медведя засевалась rarity=1 вместе с ягодами, хотя это трофей
    # уровня шкур кабана/волка (r3).
    ("Шкура медведя", 3),
    # Снаряжение пилота (броня 2) должно быть r2, как кепка/шлем/сапоги.
    ("Кожаные перчатки пилота", 2),
    # Легаси «Испорченный …» унаследовали редкость исходной рыбы; протухшая
    # еда — мусор r1 (как единая «Испорченная еда»).
    ("Испорченный муксун", 1),
    ("Испорченный сом", 1),
    ("Испорченный чир", 1),
    ("Испорченный налим", 1),
    ("Испорченный угорь", 1),
    ("Испорченный форель", 1),
    # Токсичный гриб — на ступень выше обычных (как Бледная поганка r2).
    ("Мухомор", 2),
    # Частый трофей подземелья (15–20%) — как Хвост крысы r2.
    ("Паутина паука", 2),
    # Ингредиент с 70%-дропа; жареное блюдо остаётся r3.
    ("Мясо моллюска", 2),
    # Сильнейшая броня магазина (4) — ступень выше базовой экипировки.
    ("Лётный шлем", 3),
    # Урон 2 + кровотечение за 100 НМ — выше базового мультитула.
    ('Походный Нож "Жалость"', 2),
    # Парный к Ядовитому грибному порошку r2.
    ("Грибной целебный порошок", 2),
)


async def ensure_item_rarity_unified() -> int:
    """Идемпотентно применяет единую градацию редкости (v0.43.10).

    Одноразовая миграция (ключ `item_rarity_unified_v1`): ручные правки админа
    после первого запуска не перетираются. Возвращает число обновлённых строк.
    """
    if await get_setting("item_rarity_unified_v1"):
        return 0
    conn = await get_db()
    changed = 0
    for name, rarity in ITEM_RARITY_FIXES:
        cur = await conn.execute(
            "UPDATE items SET rarity = ? WHERE name = ? AND COALESCE(rarity, 0) != ?",
            (rarity, name, rarity))
        if cur.rowcount and cur.rowcount > 0:
            changed += cur.rowcount
    await conn.commit()
    await set_setting("item_rarity_unified_v1", "1")
    return changed


async def _ensure_column(conn, table: str, column: str, coltype: str) -> bool:
    """Добавляет колонку в таблицу, если её ещё нет.

    Возвращает True, если колонка была только что создана (миграция), иначе False.
    """
    cursor = await conn.execute(f"PRAGMA table_info({table})")
    cols = [row['name'] for row in await cursor.fetchall()]
    if column not in cols:
        await conn.execute(f"ALTER TABLE {table} ADD COLUMN {column} {coltype}")
        await conn.commit()
        return True
    return False


async def _drop_column(conn, table: str, column: str) -> bool:
    """Удаляет колонку из таблицы, если она есть (нужен SQLite ≥ 3.35).

    Возвращает True, если колонка была удалена. На старых SQLite (или если
    колонка задействована в индексе/ограничении) молча оставляет как есть —
    колонка-рудимент просто перестаёт использоваться кодом.
    """
    cursor = await conn.execute(f"PRAGMA table_info({table})")
    cols = [row['name'] for row in await cursor.fetchall()]
    if column not in cols:
        return False
    try:
        await conn.execute(f"ALTER TABLE {table} DROP COLUMN {column}")
        await conn.commit()
        return True
    except Exception:
        return False


async def add_user(user_id: int, username: str, first_name: str, last_name: str):
    conn = await get_db()
    await conn.execute("""
        INSERT INTO users (user_id, username, first_name, last_name, nordmarks)
        VALUES (?, ?, ?, ?, 10)
        ON CONFLICT(user_id) DO UPDATE SET
            username = excluded.username,
            first_name = excluded.first_name,
            last_name = excluded.last_name
    """, (user_id, username, first_name, last_name))
    await conn.commit()


def _load_state_effects(state_col: str, state_effects: str) -> dict:
    """Парсит state_effects в dict {ключ состояния: effects}.

    Поддерживает legacy плоский формат {"applied_at", "minutes", ...},
    где ключ состояния берётся из столбца state.
    """
    try:
        data = json.loads(state_effects) if state_effects else {}
    except (ValueError, TypeError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    if "applied_at" in data:
        key = state_col if state_col and state_col != "нормально" else ""
        if key:
            return {key: data}
        return {}
    return {k: v for k, v in data.items() if isinstance(v, dict)}


def _state_col_value(effects: dict) -> str:
    keys = list(effects.keys())
    return ", ".join(keys) if keys else "нормально"


async def _refresh_user_states(user_id: int) -> dict:
    """Читает состояния игрока, снимает протухшие и возвращает {ключ: effects}."""
    conn = await get_db()
    cursor = await conn.execute("SELECT state, state_effects FROM users WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    if not row:
        return {}
    effects = _load_state_effects(row['state'], row['state_effects'])
    now = datetime.now()
    changed = False
    for key in list(effects.keys()):
        eff = effects[key] or {}
        try:
            applied = datetime.strptime(eff['applied_at'], "%Y-%m-%d %H:%M:%S")
            minutes = int(eff.get('minutes', 0))
        except (ValueError, TypeError, KeyError):
            continue
        if applied + timedelta(minutes=minutes) <= now:
            del effects[key]
            changed = True
            await conn.execute(
                "INSERT INTO state_log (user_id, old_state, new_state, reason, caused_by) "
                "VALUES (?, ?, ?, ?, ?)",
                (user_id, key, "нормально", f"срок действия истёк ({key})", eff.get('caused_by'))
            )
    if changed:
        await conn.execute(
            "UPDATE users SET state = ?, state_effects = ? WHERE user_id = ?",
            (_state_col_value(effects), json.dumps(effects, ensure_ascii=False), user_id)
        )
        await conn.commit()
    return effects


async def get_user(user_id: int):
    """Возвращает игрока словарём с учётом протухших состояний.

    При активном состоянии «истощён» ap_max заменяется на лимит истощения (90).
    user['state'] — строка состояний через запятую, user['state_keys'] — список.
    """
    from config import AP_EXHAUSTED_MAX_AP
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    if not row:
        return None
    user = dict(row)
    effects = await _refresh_user_states(user_id)
    user['state'] = _state_col_value(effects)
    user['state_effects'] = json.dumps(effects, ensure_ascii=False)
    user['state_keys'] = list(effects.keys())
    if 'истощён' in effects:
        user['ap_max'] = AP_EXHAUSTED_MAX_AP
    return user


async def get_user_display_name(user_id: int) -> str:
    """Имя пилота как его видно в боте: позывной → @username → имя.

    Нужно для карточек и логов: игрок должен видеть, КТО принял или отклонил
    отчёт, а не Telegram ID. Пустая строка — пользователя нет в базе.
    """
    conn = await get_db()
    row = await (await conn.execute(
        "SELECT callsign, username, first_name, last_name FROM users WHERE user_id = ?",
        (user_id,))).fetchone()
    if not row:
        return ""
    callsign = (row['callsign'] or '').strip()
    if callsign:
        return callsign
    username = (row['username'] or '').strip()
    if username:
        return f"@{username}"
    first = (row['first_name'] or '').strip()
    last = (row['last_name'] or '').strip()
    return f"{first} {last}".strip()


async def update_user(user_id: int, **kwargs):
    conn = await get_db()
    sets = ", ".join(f"{k} = ?" for k in kwargs)
    values = list(kwargs.values()) + [user_id]
    await conn.execute(f"UPDATE users SET {sets} WHERE user_id = ?", values)
    await conn.commit()


async def _maybe_money_achievement(user_id: int):
    """Ачивка «Золото» растёт вверх от единовременного максимума баланса."""
    conn = await get_db()
    cursor = await conn.execute("SELECT nordmarks FROM users WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    if row:
        await set_achievement_progress(user_id, "money", row['nordmarks'] or 0)


async def add_nordmarks(user_id: int, amount: int, tx_type: str, description: str = ""):
    conn = await get_db()
    await conn.execute("UPDATE users SET nordmarks = nordmarks + ? WHERE user_id = ?", (amount, user_id))
    await conn.execute(
        "INSERT INTO transactions (to_user, amount, tx_type, description) VALUES (?, ?, ?, ?)",
        (user_id, amount, tx_type, description)
    )
    await conn.commit()
    await _maybe_money_achievement(user_id)


async def remove_nordmarks(user_id: int, amount: int, tx_type: str, description: str = "") -> int:
    """Списывает нордмарки, но не больше, чем есть на счёте (баланс не уходит в минус).

    Возвращает фактически списанную сумму (0, если списывать нечего).
    """
    conn = await get_db()
    cur = await conn.execute("SELECT nordmarks FROM users WHERE user_id = ?", (user_id,))
    row = await cur.fetchone()
    balance = int(row["nordmarks"] or 0) if row else 0
    take = max(0, min(int(amount), balance))
    if take <= 0:
        return 0
    await conn.execute("UPDATE users SET nordmarks = nordmarks - ? WHERE user_id = ?", (take, user_id))
    await conn.execute(
        "INSERT INTO transactions (from_user, amount, tx_type, description) VALUES (?, ?, ?, ?)",
        (user_id, take, tx_type, description)
    )
    await conn.commit()
    await _maybe_money_achievement(user_id)
    return take


async def transfer_nordmarks(from_user: int, to_user: int, amount: int, description: str = ""):
    conn = await get_db()
    await conn.execute("UPDATE users SET nordmarks = nordmarks - ? WHERE user_id = ?", (amount, from_user))
    await conn.execute("UPDATE users SET nordmarks = nordmarks + ? WHERE user_id = ?", (amount, to_user))
    await conn.execute(
        "INSERT INTO transactions (from_user, to_user, amount, tx_type, description) VALUES (?, ?, ?, ?, ?)",
        (from_user, to_user, amount, "transfer", description)
    )
    await conn.commit()
    await _maybe_money_achievement(from_user)
    await _maybe_money_achievement(to_user)


async def add_ap(user_id: int, amount: int, reason: str = None):
    """Добавить ОД. При состоянии «истощён» потолок — AP_EXHAUSTED_MAX_AP (90).

    reason — причина изменения (пишется в ap_log для аудита экономики).
    """
    from config import AP_EXHAUSTED_MAX_AP
    if amount <= 0:
        return
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT ap, ap_max FROM users WHERE user_id = ?", (user_id,)
    )
    row = await cursor.fetchone()
    if not row:
        return
    effects = await _refresh_user_states(user_id)
    cap = AP_EXHAUSTED_MAX_AP if 'истощён' in effects else row['ap_max']
    added = min(amount, cap - row['ap'])
    if added <= 0:
        return
    await log_ap_change(user_id, added, reason)
    await conn.execute(
        "UPDATE users SET ap = ap + ? WHERE user_id = ?",
        (added, user_id)
    )
    await conn.commit()


async def remove_ap(user_id: int, amount: int, reason: str = None) -> bool:
    conn = await get_db()
    cursor = await conn.execute(
        "UPDATE users SET ap = ap - ? WHERE user_id = ? AND ap >= ?", (amount, user_id, amount))
    if cursor.rowcount != 1:
        await conn.rollback()
        return False
    after = (await (await conn.execute("SELECT ap FROM users WHERE user_id = ?", (user_id,))).fetchone())['ap']
    await conn.execute(
        "INSERT INTO ap_log (user_id, delta, ap_before, ap_after, reason) VALUES (?, ?, ?, ?, ?)",
        (user_id, -amount, after + amount, after, reason))
    await conn.commit()
    return True


async def _normalize_daily_keys():
    """Прижать суточные ключи *_day к текущим игровым суткам, если они «впереди».

    Старый код писал в *_day календарную дату: UTC (смена в 03:00 МСК) для ОД,
    расходников, алкоголя и фонтана, МСК (смена в 00:00) для рыбы/леса. После
    перехода на игровые сутки 10:00 МСК в окне между старой и новой границей
    записанное значение оказывается на день «позднее» нового ключа, и счётчик
    читается как неиспользованный — пилот получил бы второй заход по лимиту.

    Прижатие меняет только день, счёт сохраняет, а в 10:00 счётчик обнулится по
    обычному правилу. Идемпотентно (вызывается при каждом старте) и дешёво:
    UPDATE без WHERE по строкам с «будущей» датой почти ничего не трогает.
    """
    day = today_report_day()
    conn = await get_db()
    for col in ("ap_recovery_day", "ap_restored_day", "seaweed_used_day",
                "fountain_used_day", "shower_used_day", "fish_sold_day",
                "forest_sold_day",
                "alcohol_weak_used_day", "alcohol_strong_used_day"):
        await conn.execute(
            f"UPDATE users SET {col} = ? WHERE {col} IS NOT NULL AND {col} > ?",
            (day, day))
    await conn.commit()


async def daily_ap_recovery():
    """Суточное восстановление ОД — раз в сутки, в 10:00 МСК.

    Начисляет AP_DAILY_RECOVERY (100 ОД) до потолка ap_max; для состояния
    «истощён» — AP_EXHAUSTED_DAILY_RECOVERY (75 ОД) до AP_EXHAUSTED_MAX_AP (90).
    Срабатывает только если день не совпадает с users.ap_recovery_day: рестарты
    бота посреди дня не раздают ОД повторно. Счётчики (ap_restored_today,
    seaweed_used_today, fountain_used_today) обнуляются при смене суток.
    Каждое начисление пишется в ap_log.

    Сутки здесь — ИГРОВЫЕ (today_report_day, 10:00 МСК), как у отчётов: ОД,
    лимиты расходников, фонтан, рыба/лес, стена, опросы и алкоголь обновляются
    в одну и ту же минуту вместе с выплатами.
    """
    from config import (AP_DAILY_RECOVERY, AP_EXHAUSTED_DAILY_RECOVERY, AP_EXHAUSTED_MAX_AP)
    today = today_report_day()
    conn = await get_db()

    cursor = await conn.execute(
        "SELECT user_id, ap, ap_max, state, ap_recovery_day FROM users"
    )
    rows = await cursor.fetchall()
    for row in rows:
        exhausted = 'истощён' in (row['state'] or '')
        cap = AP_EXHAUSTED_MAX_AP if exhausted else row['ap_max']
        rec = AP_EXHAUSTED_DAILY_RECOVERY if exhausted else AP_DAILY_RECOVERY
        prev_day = row['ap_recovery_day']
        if prev_day == today:
            continue
        before = row['ap']
        new_ap = min(cap, before + rec)
        if new_ap == before:
            await conn.execute(
                "UPDATE users SET ap_recovery_day = ? WHERE user_id = ?",
                (today, row['user_id'])
            )
            continue
        reason = "суточное восстановление ОД"
        if exhausted:
            reason = "суточное восстановление ОД (истощён)"
        await log_ap_change(row['user_id'], new_ap - before, reason)
        await conn.execute(
            "UPDATE users SET ap = ?, ap_recovery_day = ? WHERE user_id = ?",
            (new_ap, today, row['user_id'])
        )
    await conn.commit()

    # Обнуление суточных счётчиков. Ключ — те же игровые сутки, что и у отчётов
    # (10:00 МСК → 10:00 МСК), поэтому ВСЕ лимиты переезжают вместе с выплатами.
    # Раньше здесь стоял date('now') (календарь UTC = 03:00 МСК) и обнулялись только
    # 4 счётчика из 9 — алкоголь, лес и спец-отдел сбрасывались кто во что горазд.
    # Ленивые проверки (fish_sale_daily_left, can_use_fountain и др.) обнуляются и
    # сами по несовпадению ключа: блок нужен, чтобы счётчик обнулился даже если
    # пилот в этот день в раздел не заходил.
    await conn.execute("""
        UPDATE users SET
            ap_restored_today = CASE WHEN ap_restored_day = ? THEN ap_restored_today ELSE 0 END,
            ap_restored_day = ?,
            seaweed_used_today = CASE WHEN seaweed_used_day = ? THEN seaweed_used_today ELSE 0 END,
            seaweed_used_day = ?,
            fountain_used_today = CASE WHEN fountain_used_day = ? THEN fountain_used_today ELSE 0 END,
            fountain_used_day = ?,
            shower_used_today = CASE WHEN shower_used_day = ? THEN shower_used_today ELSE 0 END,
            shower_used_day = ?,
            fish_sold_today = CASE WHEN fish_sold_day = ? THEN fish_sold_today ELSE 0 END,
            fish_sold_day = ?,
            forest_sold_today = CASE WHEN forest_sold_day = ? THEN forest_sold_today ELSE 0 END,
            forest_sold_day = ?,
            alcohol_weak_used_today = CASE WHEN alcohol_weak_used_day = ? THEN alcohol_weak_used_today ELSE 0 END,
            alcohol_weak_used_day = ?,
            alcohol_strong_used_today = CASE WHEN alcohol_strong_used_day = ? THEN alcohol_strong_used_today ELSE 0 END,
            alcohol_strong_used_day = ?,
            special_fails_today = 0
    """, (today,) * 16)
    await conn.commit()


async def add_item(name: str, description: str, price: int, sell_price: int,
                   rarity: int, category: str, stock: int, added_by: int,
                   photo_file_id: str = None, ap_cost: int = 0,
                   production_time_hours: int = 0, produced_by: int = None,
                   damage: int = 0, heal: int = 0, armor: int = 0,
                   crit_chance: float = 0, crit_mult: float = 0,
                   drink_effect: str = None, equip_slot: str = None,
                   market_ok: int = None, plant_name: str = None,
                   weapon_effect: str = None,
                   weapon_effect_chance: int = 0,
                   weapon_effect_dmg: int = 0,
                   housing_type: str = None,
                   housing_slots: int = None,
                   regen: int = 0,
                   required_status: str = None,
                   loot_only: int = 0):
    conn = await get_db()
    # v0.13.3: рыба (категория fishing) по умолчанию выставляется на рынок;
    # у остальных предметов — только скупщик, пока админ не включит флаг.
    if market_ok is None:
        market_ok = 1 if category == "fishing" else 0
    cursor = await conn.execute(
        """INSERT INTO items (name, description, photo_file_id, price, sell_price,
           rarity, category, stock, added_by, ap_cost, production_time_hours, produced_by, damage, heal, armor, crit_chance, crit_mult, drink_effect, equip_slot, market_ok, plant_name,
           weapon_effect, weapon_effect_chance, weapon_effect_dmg, housing_type, housing_slots, regen, required_status, loot_only)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (name, description, photo_file_id, price, sell_price, rarity, category,
         stock, added_by, ap_cost, production_time_hours, produced_by, damage, heal, armor,
         crit_chance, crit_mult,
         drink_effect, equip_slot, market_ok, plant_name,
         weapon_effect or None, weapon_effect_chance, weapon_effect_dmg,
         housing_type, housing_slots, regen, required_status, loot_only)
    )
    await conn.commit()
    return cursor.lastrowid


async def get_item(item_id: int):
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM items WHERE id = ?", (item_id,))
    return await cursor.fetchone()


async def get_available_items(category: str = None, rarity: int = None):
    conn = await get_db()
    query = "SELECT * FROM items WHERE is_available = 1 AND IFNULL(loot_only, 0) = 0"
    params = []
    if category:
        query += " AND category = ?"
        params.append(category)
    if rarity:
        query += " AND rarity = ?"
        params.append(rarity)
    query += " ORDER BY rarity, price"
    cursor = await conn.execute(query, params)
    return await cursor.fetchall()


async def get_all_items():
    """Все существующие предметы (включая распроданные и скрытые) для Хранилища."""
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM items ORDER BY category, name")
    return await cursor.fetchall()


async def get_items_by_category(category: str):
    """Все предметы в конкретной категории (для хранилища)."""
    if category == "all":
        return await get_all_items()
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM items WHERE category = ? ORDER BY name", (category,))
    return await cursor.fetchall()


async def count_items_by_category():
    conn = await get_db()
    cursor = await conn.execute("SELECT category, COUNT(*) AS c FROM items GROUP BY category")
    rows = await cursor.fetchall()
    counts = {r['category']: r['c'] for r in rows}
    marks = ",".join("?" * len(MINE_ALL_ORE_NAMES))
    cursor = await conn.execute(f"SELECT COUNT(*) AS c FROM items WHERE name IN ({marks})",
                                MINE_ALL_ORE_NAMES)
    counts["mine_ore"] = (await cursor.fetchone())["c"]
    return counts


RESTOCK_SETTING_KEY = "restock_last_week"


def _restock_week_key(now_msk=None) -> str:
    """Ключ недели по МСК (ISO), например '2026-W46' — выкладка идёт раз в неделю."""
    from utils.helpers import MOSCOW_TZ
    d = now_msk or datetime.now(MOSCOW_TZ)
    year, week, _ = d.isocalendar()
    return f"{year}-W{week:02d}"


async def _restock_salt(salt) -> dict:
    """Соль к выкладке: склад соли → переработка солевой руды (1 кусок → SALT_PACKS_PER_ORE) →
    госзаказ на руду, если руды не хватает. Лишние пачки от куска уходят на склад как «Соль».
    """
    from config import MINE_SALT_ORE_NAME, SALT_PACKS_PER_ORE
    from utils.market_contracts import place_state_orders
    conn = await get_db()
    sid, was = salt['id'], int(salt['stock'])
    need = int(salt['restock_target']) - was
    from_storage = await take_city_storage(sid, need)
    left = need - from_storage
    ore_used = from_ore = surplus = contracts = 0
    cur = await conn.execute("SELECT id FROM items WHERE name = ?", (MINE_SALT_ORE_NAME,))
    ore = await cur.fetchone()
    ore_id = ore['id'] if ore else None
    if left > 0 and ore_id:
        ore_used = await take_city_storage(ore_id, -(-left // SALT_PACKS_PER_ORE))
        from_ore = ore_used * SALT_PACKS_PER_ORE
        useful = min(from_ore, left)
        surplus = from_ore - useful
        left -= useful
        if surplus > 0:
            await add_city_storage(sid, surplus, "restock_surplus")
    if left > 0 and ore_id:
        contracts = await place_state_orders(ore_id, -(-left // SALT_PACKS_PER_ORE))
    produced = from_storage + from_ore - surplus
    now = was + produced
    if produced > 0:
        await conn.execute(
            "UPDATE items SET stock = ?, is_available = 1 WHERE id = ?", (now, sid))
        await conn.commit()
    return {"was": was, "now": now, "produced": produced, "from_storage": from_storage,
            "ore_used": ore_used, "from_ore": from_ore, "surplus": surplus, "contracts": contracts}


async def run_weekly_restock(now_msk=None) -> list:
    """Авто-выкладка товаров «как госпоставка».

    Вызывается в каждом суточном цикле (10:00 МСК). Выполняется один раз за ISO-неделю:
    ключ недели пишется в settings, поэтому рестарт бота не даёт двойной выкладки.
    Если понедельник пропущен (бот был выключен), выкладка уйдёт в первый суточный
    цикл недели. Конечный остаток доводится до restock_target, если он ниже цели;
    остаток выше цели не трогаем. Безлимит (stock = -1) не пополняем.
    Возвращает список (название, было, стало) по выложенным товарам.
    """
    from config import SALT_ITEM_NAME
    week = _restock_week_key(now_msk)
    if await get_setting(RESTOCK_SETTING_KEY) == week:
        return []
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT id, name, stock, restock_target FROM items "
        "WHERE IFNULL(restock_enabled, 0) = 1 AND IFNULL(restock_target, 0) > 0 "
        "AND stock >= 0 AND stock < restock_target AND name != ?", (SALT_ITEM_NAME,))
    rows = await cursor.fetchall()
    done = []
    for r in rows:
        await conn.execute(
            "UPDATE items SET stock = ?, is_available = 1 WHERE id = ?",
            (r['restock_target'], r['id']))
        done.append((r['name'], r['stock'], r['restock_target']))
        await conn.execute(
            "INSERT INTO admin_logs (admin_id, action, target_id, details) VALUES (0, 'restock', ?, ?)",
            (r['id'], f"{week}: {r['name']} было {r['stock']}, стало {r['restock_target']}"))
    cursor = await conn.execute(
        "SELECT id, name, stock, restock_target FROM items "
        "WHERE name = ? AND IFNULL(restock_enabled, 0) = 1 AND IFNULL(restock_target, 0) > 0 "
        "AND stock >= 0 AND stock < restock_target", (SALT_ITEM_NAME,))
    salt = await cursor.fetchone()
    if salt:
        res = await _restock_salt(salt)
        if res["produced"] > 0:
            done.append((salt['name'], res["was"], res["now"]))
        await conn.execute(
            "INSERT INTO admin_logs (admin_id, action, target_id, details) VALUES (0, 'restock', ?, ?)",
            (salt['id'], f"{week}: {salt['name']} было {res['was']}, стало {res['now']}; "
                         f"со склада соли {res['from_storage']}, руды переработано {res['ore_used']} "
                         f"→ {res['from_ore']} пачек, излишек на склад {res['surplus']}, "
                         f"контрактов госзаказа {res['contracts']}"))
    await conn.execute(
        "INSERT INTO admin_logs (admin_id, action, target_id, details) VALUES (0, 'restock_week', NULL, ?)",
        (f"{week}: пополнено {len(done)} товаров" if done else f"{week}: пополнять нечего",))
    await conn.commit()
    await set_setting(RESTOCK_SETTING_KEY, week)
    return done


async def update_item(item_id: int, **kwargs):
    conn = await get_db()
    sets = ", ".join(f"{k} = ?" for k in kwargs)
    values = list(kwargs.values()) + [item_id]
    await conn.execute(f"UPDATE items SET {sets} WHERE id = ?", values)
    await conn.commit()


# Допустимые типы действия напитка (items.drink_effect).
# None/'' = не напиток. 'none' = безалкогольный напиток без действия на состояние.
DRINK_EFFECTS = (
    "alcohol_weak", "alcohol_strong", "indigestion",
    "exhaustion", "indigestion_exhaustion", "none",
)


async def consume_drink(user_id: int, item_id: int):
    """Применяет действие напитка (после списания предмета из инвентаря).

    Возвращает (ok, message).
    - alcohol_weak:  3-я за сутки → «пьян», 6-я → «очень пьян»;
    - alcohol_strong: 1-я → «пьян», 2-я → «очень пьян»;
    - indigestion / exhaustion / indigestion_exhaustion: состояния на сутки/2 суток;
    - none: без действия на состояние.
    """
    from config import (ALCOHOL_WEAK_DRUNK_LIMIT, ALCOHOL_WEAK_VERY_DRUNK_LIMIT,
                        ALCOHOL_STRONG_DRUNK_LIMIT, ALCOHOL_STRONG_VERY_DRUNK_LIMIT,
                        DRUNK_MINUTES, VERY_DRUNK_MINUTES)
    from utils.states import apply_state_to
    from utils.helpers import row_get

    item = await get_item(item_id)
    if not item:
        return False, "Предмет не найден."
    effect = row_get(item, "drink_effect")
    if effect is None:
        return False, "Это не напиток с эффектом."
    if effect not in DRINK_EFFECTS:
        return False, "Неизвестный тип напитка."

    user = await get_user(user_id)
    if not user:
        return False, "Ты не зарегистрирован."
    name = item["name"]
    today = today_report_day()
    conn = await get_db()

    if effect in ("alcohol_weak", "alcohol_strong"):
        if effect == "alcohol_strong":
            drunk_limit, very_limit = ALCOHOL_STRONG_DRUNK_LIMIT, ALCOHOL_STRONG_VERY_DRUNK_LIMIT
            cnt_col, day_col = "alcohol_strong_used_today", "alcohol_strong_used_day"
            glass = "🥃"
            kind = "крепкий алкоголь"
        else:
            drunk_limit, very_limit = ALCOHOL_WEAK_DRUNK_LIMIT, ALCOHOL_WEAK_VERY_DRUNK_LIMIT
            cnt_col, day_col = "alcohol_weak_used_today", "alcohol_weak_used_day"
            glass = "🍺"
            kind = "слабоалкогольный напиток"
        used = int(user.get(cnt_col) or 0)
        if user.get(day_col) != today:
            used = 0
        used += 1
        await conn.execute(
            f"UPDATE users SET {cnt_col} = ?, {day_col} = ? WHERE user_id = ?",
            (used, today, user_id))
        await conn.commit()

        if used >= very_limit:
            await apply_state_to(user_id, "очень пьян",
                                 minutes=VERY_DRUNK_MINUTES,
                                 reason=f"выпит {kind} «{name}» ({used} шт./сутки)")
            return True, (
                f"{glass} Ты выпил «{name}». "
                f"🥴 Состояние «Очень пьян» на {VERY_DRUNK_MINUTES} минут! "
                f"Зелья недоступны, вход во все здания закрыт, в бою атака −50%."
            )
        if used >= drunk_limit:
            await apply_state_to(user_id, "пьян",
                                 minutes=DRUNK_MINUTES,
                                 reason=f"выпит {kind} «{name}» ({used} шт./сутки)")
            return True, (
                f"{glass} Ты выпил «{name}». "
                f"🍺 Состояние «Пьян» на {DRUNK_MINUTES} минут. "
                f"В Ратушу и Библиотеку не пускают, в бою атака −20%."
            )
        return True, (
            f"{glass} Ты выпил «{name}». "
            f"Приятного аппетита!"
        )

    # Безалкогольные эффекты.
    parts = []
    if effect in ("indigestion", "indigestion_exhaustion"):
        await apply_state_to(user_id, "несварение",
                             reason=f"выпит напиток «{name}»")
        parts.append("🤢 Наступило «Несварение»: расходники недоступны (24 часа).")
    if effect in ("exhaustion", "indigestion_exhaustion"):
        await apply_state_to(user_id, "истощён",
                             reason=f"выпит напиток «{name}»")
        parts.append("🥵 Наступило «Истощён»: суточное восстановление ОД сильно снижено (2 суток).")
    if parts:
        return True, f"Ты выпил «{name}».\n\n" + "\n\n".join(parts)
    return True, f"Ты выпил «{name}». Приятного аппетита!"


async def delete_item(item_id: int):
    conn = await get_db()
    await conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
    await conn.commit()


async def delete_item_completely(item_id: int):
    """Полное удаление предмета из игры: сама запись items + все ссылки.

    Чистит инвентари, снаряжение игроков, дропы врагов, награды подземелий,
    источники ресурсов, уловы рыбы, лоты рынка, виды рыбы в водоёмах,
    очереди производства и активные сделки. Возвращает словарь с числом
    удалённых записей по каждой таблице (для отчёта в Хранилище).
    """
    conn = await get_db()
    report = {}

    for table, col in (("inventory", "item_id"),
                       ("player_dungeon_inventory", "item_id"),
                       ("dungeon_rewards", "item_id"),
                       ("dungeon_items", "item_id"),
                       ("resource_sources", "item_id"),
                       ("fish_catches", "item_id"),
                       ("market_items", "item_id"),
                       ("market_fish", "item_id"),
                       ("water_fish", "item_id"),
                       ("production_queue", "recipe_item_id")):
        cur = await conn.execute(f"SELECT COUNT(*) AS c FROM {table} WHERE {col} = ?", (item_id,))
        row = await cur.fetchone()
        n = row["c"] if row else 0
        if n:
            await conn.execute(f"DELETE FROM {table} WHERE {col} = ?", (item_id,))
        report[table] = n

    # Сделки и здания: предмет просто «выпадает» из записи.
    cur = await conn.execute("SELECT COUNT(*) AS c FROM trades WHERE from_item_id = ? OR to_item_id = ?",
                             (item_id, item_id))
    row = await cur.fetchone()
    trades_n = row["c"] if row else 0
    if trades_n:
        await conn.execute("UPDATE trades SET from_item_id = NULL WHERE from_item_id = ?", (item_id,))
        await conn.execute("UPDATE trades SET to_item_id = NULL WHERE to_item_id = ?", (item_id,))
    report["trades"] = trades_n
    cur = await conn.execute("SELECT COUNT(*) AS c FROM buildings WHERE production_item_id = ?", (item_id,))
    row = await cur.fetchone()
    b_n = row["c"] if row else 0
    if b_n:
        await conn.execute("UPDATE buildings SET production_item_id = NULL WHERE production_item_id = ?", (item_id,))
    report["buildings"] = b_n

    # Снаряжение игроков: любые слоты equipment, ссылающиеся на предмет.
    eq_n = 0
    cur = await conn.execute("SELECT user_id, equipment FROM users WHERE equipment IS NOT NULL AND equipment != '{}'")
    for row in await cur.fetchall():
        try:
            eq = json.loads(row["equipment"])
        except (ValueError, TypeError):
            continue
        changed = False
        for slot in ("weapon", "armor", "weapon_aux", "head", "body", "hands", "legs", "pants",
                     "potion1", "potion2", "potion3"):
            if eq.get(slot) == item_id:
                eq.pop(slot, None)
                changed = True
        if changed:
            await conn.execute(
                "UPDATE users SET equipment = ? WHERE user_id = ?",
                (json.dumps(eq, ensure_ascii=False), row["user_id"])
            )
            eq_n += 1
    report["equipment"] = eq_n

    # Дропы врагов: JSON-списки с item_id-записью.
    drops_n = 0
    cur = await conn.execute("SELECT id, drops FROM dungeon_enemies WHERE drops IS NOT NULL AND drops != '[]'")
    for row in await cur.fetchall():
        try:
            dlist = json.loads(row["drops"])
        except (ValueError, TypeError):
            continue
        if not isinstance(dlist, list):
            continue
        new_drops = [d for d in dlist
                     if not (isinstance(d, dict) and d.get("item_id") is not None
                             and int(d.get("item_id", 0)) == item_id)]
        if len(new_drops) != len(dlist):
            await conn.execute("UPDATE dungeon_enemies SET drops = ?, admin_tuned = 1 WHERE id = ?",
                               (json.dumps(new_drops, ensure_ascii=False), row["id"]))
            drops_n += 1
    report["enemy_drops"] = drops_n

    await conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
    await conn.commit()
    return report


async def raw_food_expiry(item_id: int):
    """Срок годности сырой еды (рыба, мясо, грибы): RAW_FOOD_SHELF_DAYS от сейчас; None — не портится."""
    from utils.cutting import MEAT_SOURCE, MUSHROOM_TIER
    conn = await get_db()
    row = await (await conn.execute("SELECT name FROM items WHERE id = ?", (item_id,))).fetchone()
    if not row:
        return None
    name = row['name']
    if name in MEAT_SOURCE or name in MUSHROOM_TIER or await is_water_fish_name(name):
        return str(int(time.time()) + config.RAW_FOOD_SHELF_DAYS * 86400)
    return None


async def add_inventory_item(user_id: int, item_id: int, quantity: int = 1, expires_at: str = None,
                             from_shop: bool = False, shop_units: int = 0):
    conn = await get_db()
    if expires_at is None:
        expires_at = await raw_food_expiry(item_id)
    shop_add = quantity if from_shop else max(0, min(int(shop_units or 0), quantity))
    # Одна атомарная операция: гонка двух добавлений не падает на UNIQUE(user_id, item_id).
    # У одной стопки — ранний срок истечения (минимальный из добавленных).
    await conn.execute(
        "INSERT INTO inventory (user_id, item_id, quantity, expires_at, shop_qty) "
        "VALUES (?, ?, ?, ?, ?) "
        "ON CONFLICT(user_id, item_id) DO UPDATE SET "
        "quantity = quantity + excluded.quantity, "
        "shop_qty = shop_qty + excluded.shop_qty, "
        "expires_at = CASE "
        "  WHEN excluded.expires_at IS NULL THEN inventory.expires_at "
        "  WHEN inventory.expires_at IS NULL OR inventory.expires_at = '' THEN excluded.expires_at "
        "  WHEN CAST(excluded.expires_at AS REAL) < CAST(inventory.expires_at AS REAL) THEN excluded.expires_at "
        "  ELSE inventory.expires_at END",
        (user_id, item_id, quantity, expires_at, shop_add)
    )
    await conn.commit()
    # Хук «Чтящий Предков» (Фаза 4): любой путь получения компонента проверяется.
    try:
        cur = await conn.execute("SELECT name FROM items WHERE id = ?", (item_id,))
        it = await cur.fetchone()
        nm = it['name'] if it else None
        if nm and (nm in FIRE_KEEPER_GEAR_NAMES
                   or nm == getattr(config, "FIRE_PUMPKIN_SEED_NAME", "")
                   or nm == getattr(config, "FIRE_LAB_RECIPE_NAME", "")):
            lvl, anm, _prev = await check_fire_keeper(user_id)
            if lvl:
                await log_activity(user_id, "firelab",
                                   f"Достижение «{anm}» — набор собран")
        if nm and (nm in config.NEWYEAR_PRECEPTOR_SET or nm in config.NEWYEAR_SENESCHAL_SET):
            await newyear_forge_paper_check(user_id)
    except Exception:
        pass


async def remove_inventory_item(user_id: int, item_id: int, quantity: int = 1) -> bool:
    conn = await get_db()
    cursor = await conn.execute(
        "UPDATE inventory SET quantity = quantity - ? "
        "WHERE user_id = ? AND item_id = ? AND quantity >= ?",
        (quantity, user_id, item_id, quantity)
    )
    if cursor.rowcount != 1:
        await conn.rollback()
        return False
    await conn.execute(
        "DELETE FROM inventory WHERE user_id = ? AND item_id = ? AND quantity <= 0",
        (user_id, item_id)
    )
    await conn.commit()
    return True


def shop_units_leaving(quantity: int, shop_qty: int, qty: int) -> int:
    """Сколько купленных в магазине единиц уйдёт вместе с qty штуками.

    Расход идёт «сначала добытое»: купленные уходят, только когда остаток стал меньше их числа
    (см. trg_inventory_shop_clamp).
    """
    return max(0, min(int(shop_qty or 0), int(quantity)) - (int(quantity) - int(qty)))


async def shop_limit_refusal(user_id: int, item_id: int, incoming_shop: int,
                              key: str = "inv.transfer.shop_limit") -> str:
    """Текст отказа, если получатель не вместит купленные единицы в свой лимит; иначе ''."""
    if incoming_shop <= 0:
        return ""
    cur, limit = await shop_limit_status(user_id, item_id)
    if limit > 0 and cur + incoming_shop > limit:
        from utils.localization import t
        return t(key, cur=cur + incoming_shop, limit=limit)
    return ""


_inventory_move_lock = asyncio.Lock()


def inventory_limit_lock() -> asyncio.Lock:
    """Общий лок проверки лимита магазина и записи в инвентарь/деньги.

    Не реентерабельный: внутри захвата нельзя вызывать функции, которые берут его сами
    (transfer_inventory_units). Остальные функции блокировку не берут.
    """
    return _inventory_move_lock


async def transfer_inventory_units(from_user: int, to_user: int, item_id: int, qty: int) -> tuple[bool, str]:
    """Передача qty штук другому игроку с сохранением флага «куплено в магазине».

    Возвращает (ok, текст_отказа). При ok=False и пустом тексте предмет не удалось списать.
    Если у получателя не хватает места в лимите магазинного товара, ничего не списывается.
    """
    async with _inventory_move_lock:
        sender = await get_inventory_item(from_user, item_id)
        if not sender or sender['quantity'] < qty:
            return False, ""
        if from_user == to_user:
            return True, ""
        purchased = shop_units_leaving(sender['quantity'], sender['shop_qty'], qty)
        refusal = await shop_limit_refusal(to_user, item_id, purchased)
        if refusal:
            return False, refusal
        if not await remove_inventory_item(from_user, item_id, qty):
            return False, ""
        try:
            await add_inventory_item(to_user, item_id, qty, shop_units=purchased)
        except Exception:
            await add_inventory_item(from_user, item_id, qty, shop_units=purchased)
            raise
        await log_item_transfer(from_user, to_user, item_id, qty, purchased, "transfer")
        return True, ""


async def log_item_transfer(from_user: int, to_user: int, item_id: int, qty: int,
                            shop_units: int, source: str) -> None:
    """Пишет строку в item_transfers. Вызывать только ПОСЛЕ успешного перемещения.

    Сбой записи не ломает операцию: ошибка уходит в лог, исключение не пробрасывается.
    Для рыночной отмены from_user и to_user — один и тот же продавец (лот вернулся ему).
    """
    try:
        conn = await get_db()
        await conn.execute(
            "INSERT INTO item_transfers (from_user, to_user, item_id, qty, shop_units, source, item_name) "
            "VALUES (?, ?, ?, ?, ?, ?, (SELECT name FROM items WHERE id = ?))",
            (from_user, to_user, item_id, qty, shop_units, source, item_id))
        await conn.commit()
    except Exception:
        logger.exception("item_transfers: не удалось записать %s %s->%s item=%s qty=%s",
                         source, from_user, to_user, item_id, qty)


async def list_item_transfers(user_id: int = None, limit: int = 100) -> list:
    """Журнал передач для админа: свежие первыми. user_id — отправитель ИЛИ получатель."""
    conn = await get_db()
    sql = ("SELECT t.*, i.name AS item_name FROM item_transfers t "
           "LEFT JOIN items i ON i.id = t.item_id ")
    params = []
    if user_id is not None:
        sql += "WHERE t.from_user = ? OR t.to_user = ? "
        params += [user_id, user_id]
    sql += "ORDER BY t.id DESC LIMIT ?"
    params.append(int(limit))
    cur = await conn.execute(sql, params)
    return [dict(r) for r in await cur.fetchall()]


async def log_clan_donate(user_id: int, clan_id: int, clan_name: str,
                          item_id: int, qty: int) -> None:
    """Пишет вклад пилота в клан в transactions (tx_type='clan_donate', amount=0).

    Вызывать только ПОСЛЕ успешного пожертвования. Как clan_build: to_user пустой.
    Сбой записи не ломает операцию.
    """
    try:
        item = await get_item(item_id)
        item_name = item['name'] if item else f"#{item_id}"
        conn = await get_db()
        await conn.execute(
            "INSERT INTO transactions (from_user, to_user, amount, tx_type, description) "
            "VALUES (?, NULL, 0, 'clan_donate', ?)",
            (user_id, f"{clan_name} (клан #{clan_id}): {item_name} x{qty}"))
        await conn.commit()
    except Exception:
        logger.exception("transactions: не удалось записать clan_donate user=%s clan=%s item=%s",
                         user_id, clan_id, item_id)


async def log_craft(user_id: int, recipe: dict, result_qty: int) -> None:
    """Пишет успешный крафт в craft_log. Сбой записи не ломает крафт: ошибка уходит в лог."""
    try:
        conn = await get_db()
        await conn.execute(
            "INSERT INTO craft_log (user_id, recipe_id, recipe_name, result_item_name, result_qty, "
            "ap_cost, station) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (user_id, recipe["id"], recipe["name"], recipe["result_item_name"], result_qty,
             recipe["ap_cost"], recipe["required_expansion"]))
        await conn.commit()
    except Exception:
        logger.exception("craft_log: не удалось записать user=%s recipe=%s",
                         user_id, recipe.get("id") if hasattr(recipe, "get") else recipe)


async def take_economy_snapshot() -> bool:
    """Снимок экономики за текущие сутки: баланс казны и НМ на руках у пилотов.

    Одна строка на день (upsert). Возвращает True, если строка записана.
    """
    day = today_report_day()
    try:
        treasury = await get_treasury_balance()
        conn = await get_db()
        cur = await conn.execute(
            "SELECT COALESCE(SUM(nordmarks), 0) AS nm, COUNT(*) AS n FROM users WHERE user_id > 0")
        row = await cur.fetchone()
        await conn.execute(
            "INSERT INTO economy_snapshot (day, treasury_balance, players_nm, players) "
            "VALUES (?, ?, ?, ?) ON CONFLICT(day) DO UPDATE SET "
            "treasury_balance = excluded.treasury_balance, players_nm = excluded.players_nm, "
            "players = excluded.players",
            (day, int(treasury or 0), int(row["nm"] or 0), int(row["n"] or 0)))
        await conn.commit()
        return True
    except Exception:
        logger.exception("economy_snapshot: не удалось записать за %s", day)
        return False


async def log_sale(user_id: int, item_id: int, qty: int, unit_price: int, total: int,
                   bucket: str | None, source: str, tax: int = 0) -> None:
    """Пишет продажу казне в sale_log. Вызывать только ПОСЛЕ успешной выплаты.

    source: 'scalper' (скупщик) или 'fish_scalper' (рыбный скупщик).
    Сбой записи не ломает продажу: ошибка уходит в лог.
    """
    try:
        conn = await get_db()
        await conn.execute(
            "INSERT INTO sale_log (user_id, item_id, qty, unit_price, total, tax, bucket, source) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (user_id, item_id, qty, unit_price, total, tax, bucket, source))
        await conn.commit()
    except Exception:
        logger.exception("sale_log: не удалось записать %s user=%s item=%s qty=%s",
                         source, user_id, item_id, qty)


async def log_combat_fight(*, user_id: int, source: str, outcome: str,
                           enemy_key: str | None = None, enemy_name: str | None = None,
                           rounds: int = 0,
                           pilot_hp_start: int | None = None, pilot_hp_end: int | None = None,
                           enemy_hp_start: int | None = None, enemy_hp_end: int | None = None,
                           dmg_dealt: int = 0, dmg_taken: int = 0, ap_spent: int = 0,
                           nm_delta: int = 0, loot: str | None = None,
                           onhit_json: str | None = None) -> None:
    """Пишет один завершённый бой в combat_log. loot и onhit_json — JSON-строки.

    Вызывать ПОСЛЕ того, как исход боя уже применён. Сбой записи не пробрасывается
    в вызывающий код: ошибка уходит в лог.
    """
    await sharpen_tick(user_id)
    try:
        conn = await get_db()
        await conn.execute(
            "INSERT INTO combat_log (user_id, source, enemy_key, enemy_name, outcome, rounds, "
            "pilot_hp_start, pilot_hp_end, enemy_hp_start, enemy_hp_end, dmg_dealt, dmg_taken, "
            "ap_spent, nm_delta, loot, onhit_json) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (user_id, source, enemy_key, enemy_name, outcome, int(rounds),
             pilot_hp_start, pilot_hp_end, enemy_hp_start, enemy_hp_end,
             int(dmg_dealt), int(dmg_taken), int(ap_spent), int(nm_delta), loot, onhit_json))
        await conn.commit()
    except Exception:
        logger.exception("combat_log: не удалось записать source=%s user=%s enemy=%s",
                         source, user_id, enemy_key)
    try:
        await consume_weapon_poison_fight(user_id)
    except Exception:
        logger.exception("weapon_poison: не удалось списать бой user=%s", user_id)


async def get_inventory(user_id: int):
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT i.*, inv.quantity, inv.shop_qty FROM inventory inv
        JOIN items i ON inv.item_id = i.id
        WHERE inv.user_id = ? AND inv.quantity > 0
        ORDER BY i.category, i.rarity DESC
    """, (user_id,))
    return await cursor.fetchall()


async def draw_gather_card(user_id: int, activity: str, comp: dict) -> str:
    """Тянет исход следующей попытки из персонального мешка добычи.

    comp — состав мешка {исход: число карточек}, сумма = GATHER_BAG_SIZE (шансы в процентах).
    Мешок перемешан. Пересобирается, когда карточки кончились или состав изменился
    (новый инструмент, бонус наград). Сброса по суткам нет: остаток переживает рестарт.
    """
    from config import GATHER_BAG_SIZE
    if sum(comp.values()) != GATHER_BAG_SIZE:
        raise ValueError(f"состав мешка {activity} не равен {GATHER_BAG_SIZE}: {comp}")
    key = json.dumps(sorted(comp.items()), ensure_ascii=False)
    conn = await get_db()
    row = await (await conn.execute(
        "SELECT cards, comp_key FROM gather_bags WHERE user_id = ? AND activity = ?",
        (user_id, activity))).fetchone()
    cards = json.loads(row['cards']) if row and row['comp_key'] == key else []
    if not cards:
        cards = [name for name, n in comp.items() for _ in range(n)]
        random.shuffle(cards)
    card = cards.pop()
    await conn.execute(
        "INSERT INTO gather_bags (user_id, activity, cards, comp_key) VALUES (?, ?, ?, ?) "
        "ON CONFLICT(user_id, activity) DO UPDATE SET cards = excluded.cards, "
        "comp_key = excluded.comp_key",
        (user_id, activity, json.dumps(cards, ensure_ascii=False), key))
    await conn.commit()
    return card


async def shop_limit_status(user_id: int, item_id: int) -> tuple:
    """(купленных на руках, лимит) для покупки в магазине. Лимит 0 — без ограничения."""
    conn = await get_db()
    cur = await conn.execute(
        "SELECT i.shop_limit, IFNULL(inv.shop_qty, 0) AS shop_qty FROM items i "
        "LEFT JOIN inventory inv ON inv.item_id = i.id AND inv.user_id = ? "
        "WHERE i.id = ?", (user_id, item_id))
    row = await cur.fetchone()
    if not row:
        return 0, 0
    return int(row['shop_qty'] or 0), int(row['shop_limit'] or 0)


SHOP_BUY_COOLDOWN_MINUTES = 20


async def shop_cooldown_left(user_id: int, item_id: int) -> int:
    """Сколько минут ещё нельзя покупать этот товар (0 — можно). Кулдаун после покупки лимитного товара."""
    import time
    conn = await get_db()
    cur = await conn.execute(
        "SELECT last_at FROM shop_buy_cooldown WHERE user_id = ? AND item_id = ?", (user_id, item_id))
    row = await cur.fetchone()
    if not row:
        return 0
    left = SHOP_BUY_COOLDOWN_MINUTES * 60 - (time.time() - float(row['last_at']))
    return max(0, int(-(-left // 60))) if left > 0 else 0


async def mark_shop_cooldown(user_id: int, item_id: int) -> None:
    import time
    conn = await get_db()
    await conn.execute(
        "INSERT INTO shop_buy_cooldown (user_id, item_id, last_at) VALUES (?, ?, ?) "
        "ON CONFLICT(user_id, item_id) DO UPDATE SET last_at = excluded.last_at",
        (user_id, item_id, time.time()))
    await conn.commit()


async def items_without_photo_ids() -> set:
    """ID предметов без картинки: нет фото ни в items, ни у гриба леса (forest_mushrooms)."""
    conn = await get_db()
    cur = await conn.execute(
        "SELECT id FROM items WHERE COALESCE(TRIM(photo_file_id), '') = '' "
        "AND id NOT IN (SELECT item_id FROM forest_mushrooms WHERE COALESCE(TRIM(photo_file_id), '') <> '')")
    return {int(r["id"]) for r in await cur.fetchall()}


async def get_inventory_moves(user_id: int, since: str = None, item_id: int = None) -> list:
    """Журнал движений инвентаря пилота: что, сколько и когда пришло (+) или ушло (−)."""
    conn = await get_db()
    sql = "SELECT * FROM inventory_moves WHERE user_id = ?"
    params = [user_id]
    if since:
        sql += " AND created_at >= ?"
        params.append(since)
    if item_id is not None:
        sql += " AND item_id = ?"
        params.append(item_id)
    sql += " ORDER BY id"
    cur = await conn.execute(sql, params)
    return [dict(r) for r in await cur.fetchall()]


async def get_inventory_item(user_id: int, item_id: int):
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT * FROM inventory WHERE user_id = ? AND item_id = ?",
        (user_id, item_id)
    )
    return await cursor.fetchone()


async def get_inventory_plant_data(user_id: int, item_id: int) -> dict | None:
    """Данные растения (plant_data) из строки инвентаря или None."""
    row = await get_inventory_item(user_id, item_id)
    if not row:
        return None
    raw = row.get("plant_data") if hasattr(row, "get") else None
    if raw:
        try:
            return json.loads(raw)
        except Exception:
            pass
    return None


async def set_inventory_plant_data(user_id: int, item_id: int, plant_data: dict | None):
    """Сохранить / очистить plant_data в строке инвентаря."""
    conn = await get_db()
    val = json.dumps(plant_data, ensure_ascii=False) if plant_data else None
    await conn.execute(
        "UPDATE inventory SET plant_data = ? WHERE user_id = ? AND item_id = ?",
        (val, user_id, item_id)
    )
    await conn.commit()


async def get_inventory_expiry(user_id: int, item_id: int):
    """Срок годности предмета в инвентаре (секунды эпохи) или None."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT expires_at FROM inventory WHERE user_id = ? AND item_id = ?",
        (user_id, item_id)
    )
    row = await cursor.fetchone()
    return row['expires_at'] if row else None


_ITEM_EFFECT_INT_COLS = ("ap_cost", "heal", "armor", "damage", "regen", "regen_turns",
                         "dodge_buff_pct", "dodge_bonus", "heal_bonus_pct", "cure_poison",
                         "cure_frostbite", "crit_chance", "weapon_effect_dmg", "battle_dodge_pct")
_ITEM_EFFECT_TEXT_COLS = ("drink_effect", "weapon_effect", "housing_type")


def item_has_effect(item) -> bool:
    """Есть ли у предмета хоть какой-то эффект (урон, лечение, ОД, напиток, лечение статуса и т.д.)."""
    from utils.helpers import row_get
    for col in _ITEM_EFFECT_INT_COLS:
        if int(row_get(item, col) or 0) > 0:
            return True
    return any(row_get(item, col) for col in _ITEM_EFFECT_TEXT_COLS)


def item_is_battle_consumable(item) -> bool:
    """Работает ли расходник в бою подземелья: лечение, снятие яда или напиток."""
    from utils.helpers import row_get
    return bool(int(row_get(item, 'heal') or 0) > 0
                or row_get(item, 'cure_poison')
                or row_get(item, 'drink_effect')
                or int(row_get(item, 'battle_dodge_pct') or 0) > 0)


async def item_is_recipe_ingredient(name: str) -> bool:
    conn = await get_db()
    cursor = await conn.execute("SELECT ingredients FROM recipes")
    for row in await cursor.fetchall():
        try:
            entries = json.loads(row['ingredients'] or '[]')
        except (TypeError, ValueError):
            continue
        if any(isinstance(e, (list, tuple)) and e and e[0] == name for e in entries):
            return True
    return False


async def process_item_use(user_id: int, item_id: int) -> tuple:
    item = await get_item(item_id)
    if not item:
        return False, "Предмет не найден"

    inv_item = await get_inventory_item(user_id, item_id)
    if not inv_item or inv_item['quantity'] < 1:
        return False, "У тебя нет этого предмета"

    if item['category'] == 'consumable':
        from utils.states import consumables_blocked
        from utils.helpers import row_get
        from utils.localization import t

        # Расходник без эффекта (Мука, Соль и т.п.) не даёт ничего — не списываем, а отказываем.
        if not item_has_effect(item) and item['name'] != config.ARTEL_SOUP_NAME:
            if await item_is_recipe_ingredient(item['name']):
                return False, t("inv.use.ingredient_refused", name=item['name'])
            return False, t("inv.use.inert_refused", name=item['name'])

        user = await get_user(user_id)
        if not user:
            return False, "Пользователь не найден"
        state_keys = user.get('state_keys') or []

        # Состояния, блокирующие расходники («несварение», «очень пьян»).
        blocked_by = consumables_blocked(state_keys)
        if blocked_by:
            if "очень пьян" in blocked_by:
                return False, (
                    "🥴 Ты слишком пьян, чтобы что-то применять. "
                    "Зелья и расходники станут доступны, когда «очень пьян» пройдёт (6 часов)."
                )
            return False, (
                "🤢 Несварение: пищеварение на паузе. "
                "Расходники нельзя применять ещё сутки."
            )

        # v0.38.0: боевые эффекты врага (оглушение и далее) тоже запрещают
        # расходники, пока активны в текущем бою.
        from utils import onhit as onhit_mod
        battle_block = onhit_mod.consumables_blocked_by_battle(user_id)
        if battle_block:
            return False, battle_block

        if item['name'] == config.ARTEL_SOUP_NAME:
            if not await remove_inventory_item(user_id, item_id, 1):
                return False, "Не удалось съесть похлёбку."
            conn = await get_db()
            await conn.execute("UPDATE users SET gather_buff_left = ? WHERE user_id = ?",
                               (config.ARTEL_SOUP_ATTEMPTS, user_id))
            await conn.commit()
            return True, (f"🍲 Похлёбка съедена: рубка деревьев −{config.ARTEL_SOUP_AP_BONUS} ОД "
                          f"на {config.ARTEL_SOUP_ATTEMPTS} попыток.")

        # Напиток с действием: пиво и прочие пьются где угодно
        # (+10 HP засчитывается в бою подземелья отдельным путём).
        if row_get(item, 'drink_effect'):
            ok = await remove_inventory_item(user_id, item_id, 1)
            if not ok:
                return False, "Не удалось списать напиток."
            result = await consume_drink(user_id, item_id)
            # Горячий напиток (cure_frostbite) снимает морозные состояния и вне боя.
            if row_get(item, 'cure_frostbite'):
                cured = await cure_frost(user_id)
                if cured:
                    result = (result[0], f"{result[1]}\n❄️ Отогрелся: сняты {', '.join(cured)}.")
            return result

        if item['heal'] > 0:
            return False, "Это зелье можно применить только в бою подземелья 💊"

        if item['ap_cost'] > 0:
            from config import (AP_DAILY_RESTORE_LIMIT,
                                AP_EXHAUSTED_MINUTES, AP_EXHAUSTED_DAILY_RECOVERY, AP_EXHAUSTED_MAX_AP,
                                SEAWEED_DAILY_LIMIT, DIGESTIVE_UPSET_MINUTES,
                                FIRE_LANTERN_EXHAUST_REDUCE_PCT)
            AP_DAILY_RESTORE_LIMIT = AP_DAILY_RESTORE_LIMIT + await career_ap_bonus(user_id)

            if 'истощён' in state_keys:
                return False, (
                    "🥵 Ты истощён и не можешь восстанавливать ОД через расходники "
                    f"в ближайшие 2 суток.\nВосстановление: {AP_EXHAUSTED_DAILY_RECOVERY} ОД/сутки, "
                    f"максимум {AP_EXHAUSTED_MAX_AP} ОД."
                )

            today = today_report_day()
            restored_today = user.get('ap_restored_today') or 0
            if user.get('ap_restored_day') != today:
                restored_today = 0
            remaining = AP_DAILY_RESTORE_LIMIT - restored_today
            if remaining <= 0:
                return False, (
                    f"🥵 Лимит восстановления ОД за сутки исчерпан ({AP_DAILY_RESTORE_LIMIT} ОД). "
                    f"Восстановление продолжится в новые сутки."
                )

            # Водоросли: считаем дневное применение → несварение при превышении лимита.
            is_seaweed = item['name'] == "Кусочек водорослей"
            seaweed_used = 0
            if is_seaweed:
                seaweed_used = user.get('seaweed_used_today') or 0
                if user.get('seaweed_used_day') != today:
                    seaweed_used = 0
                if seaweed_used >= SEAWEED_DAILY_LIMIT:
                    return False, (
                        f"🤢 Сегодня ты уже съел {seaweed_used} водорослей (лимит {SEAWEED_DAILY_LIMIT}). "
                        f"Наступило несварение на сутки."
                    )

            amount = min(item['ap_cost'], remaining)
            await remove_inventory_item(user_id, item_id, 1)
            await add_ap(user_id, amount, reason=f"расходник «{item['name']}»")
            restored_today += amount
            conn = await get_db()
            if is_seaweed:
                seaweed_used += 1
                await conn.execute(
                    "UPDATE users SET ap_restored_today = ?, ap_restored_day = ?, "
                    "seaweed_used_today = ?, seaweed_used_day = ? WHERE user_id = ?",
                    (restored_today, today, seaweed_used, today, user_id)
                )
            else:
                await conn.execute(
                    "UPDATE users SET ap_restored_today = ?, ap_restored_day = ? WHERE user_id = ?",
                    (restored_today, today, user_id)
                )
            await conn.commit()

            # Водоросли: на 6-й штуке наступает несварение на сутки.
            if is_seaweed and seaweed_used >= SEAWEED_DAILY_LIMIT:
                await set_user_state(
                    user_id, "несварение", DIGESTIVE_UPSET_MINUTES, user_id,
                    f"Съедено {seaweed_used} водорослей за сутки (лимит {SEAWEED_DAILY_LIMIT})"
                )
                return True, (
                    f"Ты использовал {item['name']} и получил +{amount} AP!\n"
                    f"🤢 Ты съел {seaweed_used} водорослей за сегодня — наступило несварение на сутки. "
                    f"Расходники недоступны. Продолжай завтра!"
                )

            if restored_today >= AP_DAILY_RESTORE_LIMIT:
                # Лампа Круговорота в личном жилье смягчает передозировку (см. config).
                ex_min = AP_EXHAUSTED_MINUTES
                if await has_lantern_installed(user_id):
                    ex_min = int(AP_EXHAUSTED_MINUTES * (100 - FIRE_LANTERN_EXHAUST_REDUCE_PCT) / 100)
                await set_user_state(
                    user_id, "истощён", ex_min, user_id,
                    f"Лимит восстановления ОД за сутки ({AP_DAILY_RESTORE_LIMIT}) исчерпан"
                )
                return True, (
                    f"Ты использовал {item['name']} и получил +{amount} AP!\n"
                    f"⚠️ Лимит восстановления ОД за сутки ({AP_DAILY_RESTORE_LIMIT}) исчерпан — "
                    f"наступило состояние «истощён» на {ex_min // 60} ч.\n"
                    f"Восстановление: {AP_EXHAUSTED_DAILY_RECOVERY} ОД/сутки, максимум {AP_EXHAUSTED_MAX_AP} ОД."
                )
            if is_seaweed:
                left_seaweed = max(0, SEAWEED_DAILY_LIMIT - seaweed_used)
                return True, (
                    f"Ты использовал {item['name']} и получил +{amount} AP! "
                    f"Водорослей сегодня: {seaweed_used}/{SEAWEED_DAILY_LIMIT} "
                    f"(ещё {left_seaweed} до несварения)."
                )
            return True, (
                f"Ты использовал {item['name']} и получил +{amount} AP! "
                f"Осталось восстановить ОД сегодня: {AP_DAILY_RESTORE_LIMIT - restored_today}."
            )

        await remove_inventory_item(user_id, item_id, 1)
        return True, f"Ты использовал {item['name']}!"

    if item['category'] == 'recipes':
        return await learn_recipe_from_item(user_id, item_id)

    return False, "Этот предмет нельзя использовать так"


async def create_trade(from_user: int, to_user: int, from_item_id: int, from_item_qty: int,
                       from_nordmarks: int, to_item_id: int, to_item_qty: int, to_nordmarks: int):
    conn = await get_db()
    cursor = await conn.execute("""
        INSERT INTO trades (from_user, to_user, from_item_id, from_item_qty, from_nordmarks,
                           to_item_id, to_item_qty, to_nordmarks)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (from_user, to_user, from_item_id, from_item_qty, from_nordmarks, to_item_id, to_item_qty, to_nordmarks))
    await conn.commit()
    trade_id = cursor.lastrowid
    await log_activity(from_user, "trade_create", f"Предложил обмен #{trade_id} игроку {to_user}")
    return trade_id


async def update_trade(trade_id: int, status: str):
    conn = await get_db()
    await conn.execute("UPDATE trades SET status = ? WHERE id = ?", (status, trade_id))
    await conn.commit()
    trade = await get_trade(trade_id)
    if not trade:
        return
    if status == "accepted":
        await log_activity(trade['from_user'], "trade_accepted", f"Обмен #{trade_id} принят")
        await log_activity(trade['to_user'], "trade_accepted", f"Обмен #{trade_id} принят")
    elif status == "declined":
        await log_activity(trade['to_user'], "trade_declined", f"Обмен #{trade_id} отклонён")


async def get_pending_trades(user_id: int):
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT * FROM trades WHERE (from_user = ? OR to_user = ?) AND status = 'pending'",
        (user_id, user_id)
    )
    return await cursor.fetchall()


async def get_trade(trade_id: int):
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM trades WHERE id = ?", (trade_id,))
    return await cursor.fetchone()


async def create_poll(admin_id: int, question: str, options: str):
    """Создать опрос. Срок закрытия (closes_at) — POLL_MAX_DAYS суток от сейчас (UTC,
    как created_at). Опрос не закрыл автор — закроется сам, см. close_expired_polls."""
    from datetime import datetime, timedelta, timezone
    from config import POLL_MAX_DAYS
    conn = await get_db()
    now_utc = datetime.now(timezone.utc)
    closes_at = (now_utc + timedelta(days=POLL_MAX_DAYS)).strftime("%Y-%m-%d %H:%M:%S")
    cursor = await conn.execute(
        "INSERT INTO polls (admin_id, question, options, created_at, closes_at) "
        "VALUES (?, ?, ?, ?, ?)",
        (admin_id, question, options, now_utc.strftime("%Y-%m-%d %H:%M:%S"), closes_at)
    )
    await conn.commit()
    return cursor.lastrowid


async def get_polls_created_today(admin_id: int) -> int:
    """Сколько опросов создал админ за текущие игровые сутки (10:00 МСК)."""
    conn = await get_db()
    cursor = await conn.execute(
        f"SELECT COUNT(*) AS cnt FROM polls WHERE admin_id = ? "
        f"AND {_report_day('created_at')} = ?",
        (admin_id, today_report_day())
    )
    row = await cursor.fetchone()
    return row['cnt'] if row else 0


# ============ АРХИВ ОПРОСОВ И АВТОЗАКРЫТИЕ ============

def _poll_today_key() -> str:
    """Ключ текущих игровых суток (10:00 МСК) — день ухода опроса в архив."""
    return today_report_day()


async def get_visible_polls(limit: int = None):
    """Опросы, которые висят в меню голосования: новейшие POLL_VISIBLE из неархивных.

    Закрытые среди них тоже возвращаются — в меню они помечены 🔒, чтобы ушедший
    из голосования опрос не исчезал из поля зрения сразу.
    """
    from config import POLL_VISIBLE
    conn = await get_db()
    n = limit if limit is not None else POLL_VISIBLE
    cursor = await conn.execute(
        "SELECT * FROM polls WHERE COALESCE(is_archived, 0) = 0 "
        "ORDER BY id DESC LIMIT ?", (n,)
    )
    return await cursor.fetchall()


async def count_visible_active_polls() -> int:
    """Сколько активных (открытых) опросов сейчас в меню — счётчик в Ратуше."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT COUNT(*) AS cnt FROM polls WHERE is_active = 1 AND COALESCE(is_archived, 0) = 0"
    )
    row = await cursor.fetchone()
    return row['cnt'] if row else 0


async def close_expired_polls() -> int:
    """Автозакрытие опросов, у которых вышел срок POLL_MAX_DAYS.

    Закрытие по сроку — обычное закрытие: closed_at проставляется, автор не пишется
    (closed_by остаётся NULL), голоса сохраняются, опрос остаётся в меню (если он
    в числе новейших) под знаком 🔒. Возвращает число закрытых.
    """
    from datetime import datetime, timezone
    conn = await get_db()
    now_utc = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    cursor = await conn.execute(
        "UPDATE polls SET is_active = 0, closed_at = ? "
        "WHERE is_active = 1 AND closes_at IS NOT NULL AND closes_at != '' "
        "AND closes_at <= ?", (now_utc, now_utc)
    )
    await conn.commit()
    return cursor.rowcount


def datetime_now_utc_str() -> str:
    """Текущее время UTC строкой 'YYYY-MM-DD HH:MM:SS' — формат колонок polls."""
    from datetime import datetime, timezone
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


async def archive_old_polls(keep: int = None) -> int:
    """Увести в архив всё, что не влезло в меню голосования.

    В меню остаются keep (= POLL_VISIBLE) новейших неархивных опросов; всё, что
    старше — is_archived = 1, archived_day = сегодняшние сутки МСК. По archived_day
    раздел «Опросы» в библиотеке собирает записи по дням.

    Голоса и результаты не трогаем: архивный опрос остаётся доступен по ссылке.
    Возвращает число отправленных в архив.
    """
    from config import POLL_VISIBLE
    conn = await get_db()
    n = keep if keep is not None else POLL_VISIBLE
    cursor = await conn.execute(
        "UPDATE polls SET is_archived = 1, archived_day = ?, "
        "is_active = 0, closed_at = COALESCE(closed_at, ?) "
        "WHERE COALESCE(is_archived, 0) = 0 AND id NOT IN "
        "(SELECT id FROM polls WHERE COALESCE(is_archived, 0) = 0 ORDER BY id DESC LIMIT ?)",
        (_poll_today_key(), datetime_now_utc_str(), n)
    )
    await conn.commit()
    return cursor.rowcount


async def maintain_polls() -> dict:
    """Обслуживание опросов: сначала закрыть истёкшие, потом увести лишние в архив.

    Порядок важен: истёкший опрос сначала закрывается (событие с отметкой времени),
    и только потом может попасть в архив. Вызывается из меню голосования (лениво,
    перед показом) и из суточного планировщика — чтобы истёкшее не висело до утра.
    """
    closed = await close_expired_polls()
    archived = await archive_old_polls()
    return {"closed": closed, "archived": archived}


async def get_archived_poll_days(page: int = 0, per_page: int = 5) -> list:
    """Дни архива опросов (новые сверху) с числом опросов в каждом — раздел
    «Опросы» библиотеки. Страница = страница дней, не опросов."""
    conn = await get_db()
    offset = max(0, page) * per_page
    cursor = await conn.execute(
        "SELECT archived_day, COUNT(*) AS cnt FROM polls "
        "WHERE COALESCE(is_archived, 0) = 1 AND archived_day != '' "
        "GROUP BY archived_day ORDER BY archived_day DESC LIMIT ? OFFSET ?",
        (per_page, offset)
    )
    return await cursor.fetchall()


async def count_archived_poll_days() -> int:
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT COUNT(DISTINCT archived_day) AS n FROM polls "
        "WHERE COALESCE(is_archived, 0) = 1 AND archived_day != ''"
    )
    row = await cursor.fetchone()
    return row['n'] if row else 0


async def count_archived_polls() -> int:
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT COUNT(*) AS n FROM polls WHERE COALESCE(is_archived, 0) = 1"
    )
    row = await cursor.fetchone()
    return row['n'] if row else 0


async def get_archived_polls_by_day(day: str, page: int = 0, per_page: int = 6) -> list:
    """Опросы одного дня архива (новые сверху) — то, что под заголовком-днём."""
    conn = await get_db()
    offset = max(0, page) * per_page
    cursor = await conn.execute(
        "SELECT * FROM polls WHERE COALESCE(is_archived, 0) = 1 AND archived_day = ? "
        "ORDER BY id DESC LIMIT ? OFFSET ?",
        (day, per_page, offset)
    )
    return await cursor.fetchall()


async def count_archived_polls_by_day(day: str) -> int:
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT COUNT(*) AS n FROM polls "
        "WHERE COALESCE(is_archived, 0) = 1 AND archived_day = ?", (day,)
    )
    row = await cursor.fetchone()
    return row['n'] if row else 0


# ============ РЕЧЬ ПРЕДСТАВИТЕЛЯ ============

def _rep_speech_today_key() -> str:
    """Ключ текущих игровых суток (10:00 МСК) — суточный лимит обращений представителя."""
    return today_report_day()


async def add_rep_speech(user_id: int, text: str) -> int:
    """Опубликовать обращение представителя. Возвращает id записи."""
    conn = await get_db()
    cursor = await conn.execute(
        "INSERT INTO rep_speeches (user_id, text, created_at, created_day) "
        "VALUES (?, ?, ?, ?)",
        (user_id, text, datetime_now_utc_str(), _rep_speech_today_key())
    )
    await conn.commit()
    return cursor.lastrowid


async def update_rep_speech(speech_id: int, text: str) -> bool:
    """Правка опубликованного обращения (не используется: правки обращения
    нет, любое изменение — новое обращение; оставлено для истории БД)."""
    conn = await get_db()
    cursor = await conn.execute(
        "UPDATE rep_speeches SET text = ?, edited = 1 WHERE id = ?", (text, speech_id)
    )
    await conn.commit()
    return cursor.rowcount > 0


async def delete_rep_speech(speech_id: int) -> bool:
    """Удаление обращения. Запись уходит совсем, поэтому суточный счётчик
    обращений представителя уменьшается — удаление ничего не стоит."""
    conn = await get_db()
    cursor = await conn.execute(
        "DELETE FROM rep_speeches WHERE id = ?", (speech_id,)
    )
    await conn.commit()
    return cursor.rowcount > 0


async def get_latest_rep_speech() -> dict | None:
    """Последнее обращение представителя — то, что висит «Голосом» на заголовке города."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT s.*, u.username, u.callsign, u.first_name, u.last_name "
        "FROM rep_speeches s LEFT JOIN users u ON u.user_id = s.user_id "
        "ORDER BY s.id DESC LIMIT 1"
    )
    return await cursor.fetchone()


async def get_rep_speech(speech_id: int) -> dict | None:
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT s.*, u.username, u.callsign, u.first_name, u.last_name "
        "FROM rep_speeches s LEFT JOIN users u ON u.user_id = s.user_id "
        "WHERE s.id = ?", (speech_id,)
    )
    return await cursor.fetchone()


async def count_rep_speeches_today(user_id: int) -> int:
    """Сколько обращений представитель уже опубликовал сегодня (суточный лимит)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT COUNT(*) AS cnt FROM rep_speeches WHERE user_id = ? AND created_day = ?",
        (user_id, _rep_speech_today_key())
    )
    row = await cursor.fetchone()
    return row['cnt'] if row else 0


# ============ НОВОСТИ ГOССМИ ============

async def add_news(title: str, body: str, author_id: int, author_name: str,
                   photo_file_id: str = None) -> int:
    """Опубликовать новостной выпуск. Возвращает id записи."""
    conn = await get_db()
    cursor = await conn.execute(
        "INSERT INTO news_releases (title, body, photo_file_id, author_id, author_name, created_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (title, body, photo_file_id, author_id, author_name,
         datetime.now(MOSCOW_TZ).isoformat())
    )
    await conn.commit()
    return cursor.lastrowid


async def get_news(id: int):
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM news_releases WHERE id = ?", (id,))
    return await cursor.fetchone()


async def get_latest_news(limit: int = 10) -> list:
    """Последние выпуски (новые сверху) для ленты."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT * FROM news_releases ORDER BY rowid DESC LIMIT ?", (limit,))
    return await cursor.fetchall()


async def get_all_news(min_age_days: float = 0) -> list:
    """Все выпуски (для архива в библиотеке), новые сверху.

    min_age_days > 0: показывать только выпуски старше N дней.
    """
    conn = await get_db()
    if min_age_days > 0:
        from datetime import datetime, timedelta
        from utils.helpers import MOSCOW_TZ
        cutoff = (datetime.now(MOSCOW_TZ) - timedelta(days=min_age_days)).isoformat()
        cursor = await conn.execute(
            "SELECT * FROM news_releases WHERE (created_at IS NULL OR created_at <= ?) "
            "ORDER BY rowid DESC",
            (cutoff,)
        )
    else:
        cursor = await conn.execute("SELECT * FROM news_releases ORDER BY rowid DESC")
    return await cursor.fetchall()


async def update_news(id: int, title: str = None, body: str = None,
                      photo_file_id: str = None) -> bool:
    """Изменить выпуск (редактор). photo_file_id=None — без изменений."""
    sets, params = [], []
    if title is not None:
        sets.append("title = ?")
        params.append(title)
    if body is not None:
        sets.append("body = ?")
        params.append(body)
    if photo_file_id is not None:
        sets.append("photo_file_id = ?")
        params.append(photo_file_id)
    if not sets:
        return False
    sets.append("edited = 1")
    params.append(id)
    conn = await get_db()
    await conn.execute(f"UPDATE news_releases SET {', '.join(sets)} WHERE id = ?", params)
    await conn.commit()
    return True


async def delete_news(id: int) -> bool:
    conn = await get_db()
    cursor = await conn.execute("DELETE FROM news_releases WHERE id = ?", (id,))
    await conn.commit()
    return cursor.rowcount > 0


async def get_news_count_today(user_id: int) -> int:
    """Сколько выпусков опубликовал игрок за текущие игровые сутки (10:00 МСК)."""
    conn = await get_db()
    cursor = await conn.execute(
        f"SELECT COUNT(*) AS cnt FROM news_releases "
        f"WHERE author_id = ? AND {_report_day('created_at')} = ?",
        (user_id, today_report_day())
    )
    row = await cursor.fetchone()
    return row['cnt'] if row else 0


NII_DAILY_LIMIT = 2  # максимум обращений в сутки от одного пилота


async def count_nii_reports_today(user_id: int) -> int:
    """Сколько обращений в НИИ пилот отправил за текущие игровые сутки (10:00 МСК)."""
    conn = await get_db()
    cursor = await conn.execute(
        f"SELECT COUNT(*) AS cnt FROM nii_reports "
        f"WHERE user_id = ? AND {_report_day('created_at')} = ?",
        (user_id, today_report_day())
    )
    row = await cursor.fetchone()
    return row['cnt'] if row else 0


async def add_nii_report(user_id: int, text: str, photo_file_id: str = None,
                          photo2_file_id: str = None) -> int:
    """Сохранить обращение в НИИ. Возвращает id записи."""
    conn = await get_db()
    cursor = await conn.execute(
        "INSERT INTO nii_reports (user_id, text, photo_file_id, photo2_file_id, "
        "status, created_at) "
        "VALUES (?, ?, ?, ?, 'open', ?)",
        (user_id, text, photo_file_id, photo2_file_id,
         datetime.now(MOSCOW_TZ).isoformat())
    )
    await conn.commit()
    return cursor.lastrowid


async def get_nii_report(report_id: int):
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM nii_reports WHERE id = ?", (report_id,))
    return await cursor.fetchone()


async def get_my_nii_reports(user_id: int, limit: int = 10) -> list:
    """Свои обращения (новые сверху)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT * FROM nii_reports WHERE user_id = ? ORDER BY id DESC LIMIT ?",
        (user_id, limit)
    )
    return await cursor.fetchall()


async def get_all_nii_reports(status: str = None, limit: int = 50) -> list:
    """Все обращения (для Хранителей/супер-админа), новые сверху."""
    conn = await get_db()
    if status:
        cursor = await conn.execute(
            "SELECT * FROM nii_reports WHERE status = ? ORDER BY id DESC LIMIT ?",
            (status, limit)
        )
    else:
        cursor = await conn.execute(
            "SELECT * FROM nii_reports ORDER BY id DESC LIMIT ?", (limit,))
    return await cursor.fetchall()


async def set_nii_report_status(report_id: int, status: str) -> bool:
    """Сменить статус обращения (Хранитель/админ): open/done/closed."""
    conn = await get_db()
    cursor = await conn.execute(
        "UPDATE nii_reports SET status = ? WHERE id = ?", (status, report_id))
    await conn.commit()
    return cursor.rowcount > 0


async def nii_notify_ids() -> list:
    """Telegram-id всех, кому приходит оповещение о новых обращениях в НИИ:
    игроки со статусом «Хранитель» (access_tag='keeper') + супер-админы
    (ADMIN_IDS и роли super_admin). Без дубликатов."""
    from config import ADMIN_IDS
    ids = set(ADMIN_IDS)
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT DISTINCT us.user_id FROM user_statuses us
        JOIN statuses s ON us.status_id = s.id
        WHERE s.access_tag = 'keeper'
    """)
    for row in await cursor.fetchall():
        ids.add(row['user_id'])
    cursor = await conn.execute(
        "SELECT DISTINCT telegram_id FROM user_roles WHERE role = 'super_admin'")
    for row in await cursor.fetchall():
        ids.add(row['telegram_id'])
    return list(ids)


async def vote_poll(poll_id: int, user_id: int, option_index: int) -> bool:
    conn = await get_db()
    try:
        await conn.execute(
            "INSERT INTO poll_votes (poll_id, user_id, option_index) VALUES (?, ?, ?)",
            (poll_id, user_id, option_index)
        )
        await conn.commit()
        return True
    except aiosqlite.IntegrityError:
        return False


async def get_poll_results(poll_id: int):
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT option_index, COUNT(*) as cnt FROM poll_votes WHERE poll_id = ? GROUP BY option_index",
        (poll_id,)
    )
    return await cursor.fetchall()


async def user_voted(poll_id: int, user_id: int) -> bool:
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT 1 FROM poll_votes WHERE poll_id = ? AND user_id = ?",
        (poll_id, user_id)
    )
    return await cursor.fetchone() is not None


async def get_user_voted_polls_count(user_id: int) -> int:
    """Сколько всего опросов уже прошёл пилот (хотя бы раз проголосовал)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT COUNT(DISTINCT poll_id) AS cnt FROM poll_votes WHERE user_id = ?",
        (user_id,)
    )
    row = await cursor.fetchone()
    return row['cnt'] if row else 0


async def get_poll_vote_option(poll_id: int, user_id: int):
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT option_index FROM poll_votes WHERE poll_id = ? AND user_id = ?",
        (poll_id, user_id)
    )
    row = await cursor.fetchone()
    return row['option_index'] if row else None


async def get_poll(poll_id: int):
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM polls WHERE id = ?", (poll_id,))
    return await cursor.fetchone()


async def get_active_polls():
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM polls WHERE is_active = 1")
    return await cursor.fetchall()


async def close_poll(poll_id: int, closed_by: int = None):
    conn = await get_db()
    await conn.execute(
        "UPDATE polls SET is_active = 0, closed_by = COALESCE(?, closed_by), "
        "closed_at = datetime('now') WHERE id = ? AND is_active = 1",
        (closed_by, poll_id)
    )
    await conn.commit()


async def get_closed_polls():
    """Закрытые опросы (архив), свежие сверху."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT * FROM polls WHERE is_active = 0 ORDER BY COALESCE(closed_at, created_at) DESC"
    )
    return await cursor.fetchall()


# ============ СУТОЧНЫЕ ЛИМИТЫ (Квестор: начисления) ============

async def get_daily_spent(admin_id: int, date: str) -> int:
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT spent FROM daily_limits WHERE admin_id = ? AND date = ?",
        (admin_id, date)
    )
    row = await cursor.fetchone()
    return row['spent'] if row else 0


async def add_daily_spent(admin_id: int, date: str, amount: int):
    conn = await get_db()
    await conn.execute(
        """INSERT INTO daily_limits (admin_id, date, spent) VALUES (?, ?, ?)
           ON CONFLICT(admin_id, date) DO UPDATE SET spent = spent + ?""",
        (admin_id, date, amount, amount)
    )
    await conn.commit()


# ============ КАЗНА НОРДХАЙМА ============

TREASURY_ID = 0  # служебный идентификатор казны в транзакциях

async def get_treasury_balance() -> int:
    conn = await get_db()
    cursor = await conn.execute("SELECT balance FROM treasury WHERE id = 1")
    row = await cursor.fetchone()
    return row['balance'] if row else 0


async def add_treasury(amount: int, description: str = ""):
    """Начисление в казну (например, налог с отчёта)."""
    conn = await get_db()
    await conn.execute("UPDATE treasury SET balance = balance + ? WHERE id = 1", (amount,))
    await conn.execute(
        "INSERT INTO transactions (to_user, amount, tx_type, description) VALUES (?, ?, ?, ?)",
        (TREASURY_ID, amount, "treasury", description)
    )
    await conn.commit()


async def transfer_to_treasury(from_user: int, amount: int, description: str = ""):
    """Перевод из кошелька игрока в казну."""
    conn = await get_db()
    await conn.execute("UPDATE users SET nordmarks = nordmarks - ? WHERE user_id = ?", (amount, from_user))
    await conn.execute("UPDATE treasury SET balance = balance + ? WHERE id = 1", (amount,))
    await conn.execute(
        "INSERT INTO transactions (from_user, to_user, amount, tx_type, description) VALUES (?, ?, ?, ?, ?)",
        (from_user, TREASURY_ID, amount, "treasury", description)
    )
    await conn.commit()


async def transfer_from_treasury(to_user: int, amount: int, description: str = ""):
    """Выплата из казны игроку (только глава Минфина)."""
    conn = await get_db()
    await conn.execute("UPDATE treasury SET balance = balance - ? WHERE id = 1", (amount,))
    await conn.execute("UPDATE users SET nordmarks = nordmarks + ? WHERE user_id = ?", (amount, to_user))
    await conn.execute(
        "INSERT INTO transactions (from_user, to_user, amount, tx_type, description) VALUES (?, ?, ?, ?, ?)",
        (TREASURY_ID, to_user, amount, "treasury", description)
    )
    await conn.commit()


async def pay_player_from_treasury(to_user: int, amount: int, tx_type: str = "shop_sale",
                                   description: str = "") -> bool:
    """Выкуп казной у пилота: платит игроку только если в казне есть amount НМ.

    Списание и зачисление одной транзакцией; условие balance >= amount в самом UPDATE,
    поэтому при нехватке баланс не меняется и возвращается False.
    """
    amount = int(amount)
    if amount <= 0:
        return True
    conn = await get_db()
    cur = await conn.execute(
        "UPDATE treasury SET balance = balance - ? WHERE id = 1 AND balance >= ?",
        (amount, amount))
    if cur.rowcount != 1:
        return False
    await conn.execute("UPDATE users SET nordmarks = nordmarks + ? WHERE user_id = ?", (amount, to_user))
    await conn.execute(
        "INSERT INTO transactions (from_user, to_user, amount, tx_type, description) VALUES (?, ?, ?, ?, ?)",
        (TREASURY_ID, to_user, amount, tx_type, description)
    )
    await conn.commit()
    await _maybe_money_achievement(to_user)
    return True


async def take_city_storage(item_id: int, qty: int, source: str = "restock_take") -> int:
    """Снимает с городского склада до qty единиц; возвращает фактически снятое (не меньше 0).

    Каждое снятие пишется в city_storage_log отрицательным qty (источник — куда ушло).
    """
    qty = int(qty or 0)
    if not item_id or qty <= 0:
        return 0
    conn = await get_db()
    cur = await conn.execute("SELECT qty FROM city_storage WHERE item_id = ?", (item_id,))
    row = await cur.fetchone()
    have = int(row["qty"] or 0) if row else 0
    take = min(qty, have)
    if take <= 0:
        return 0
    cur = await conn.execute(
        "UPDATE city_storage SET qty = qty - ?, updated_at = CURRENT_TIMESTAMP "
        "WHERE item_id = ? AND qty >= ?", (take, item_id, take))
    if cur.rowcount != 1:
        return 0
    await conn.execute(
        "INSERT INTO city_storage_log (item_id, qty, source, item_name) "
        "VALUES (?, ?, ?, (SELECT name FROM items WHERE id = ?))",
        (item_id, -take, source, item_id))
    await conn.commit()
    return take


async def get_treasury_stats() -> dict:
    """Статистика по казне: входящие (to_user = 0), исходящие (from_user = 0).

    Входящие группируются по происхождению (description) и игроку-отправителю,
    исходящие — по получателю.
    """
    conn = await get_db()
    cur = await conn.execute(
        "SELECT COALESCE(SUM(amount), 0) AS total, COUNT(*) AS cnt "
        "FROM transactions WHERE to_user = ?",
        (TREASURY_ID,)
    )
    incoming = await cur.fetchone()

    cur = await conn.execute(
        "SELECT COALESCE(SUM(amount), 0) AS total "
        "FROM transactions WHERE from_user = ?",
        (TREASURY_ID,)
    )
    outgoing = await cur.fetchone()

    # Входящие по описанию (источнику пополнения)
    cur = await conn.execute(
        "SELECT description, SUM(amount) AS total, COUNT(*) AS cnt "
        "FROM transactions WHERE to_user = ? GROUP BY description "
        "ORDER BY total DESC LIMIT 15",
        (TREASURY_ID,)
    )
    by_desc = [dict(r) for r in await cur.fetchall()]

    # Входящие по отправителю-игроку (пожертвования / переводы в казну)
    cur = await conn.execute(
        "SELECT from_user, SUM(amount) AS total, COUNT(*) AS cnt "
        "FROM transactions WHERE to_user = ? AND from_user IS NOT NULL "
        "GROUP BY from_user ORDER BY total DESC LIMIT 10",
        (TREASURY_ID,)
    )
    by_from = [dict(r) for r in await cur.fetchall()]

    # Исходящие по получателю (выплаты из казны)
    cur = await conn.execute(
        "SELECT to_user, SUM(amount) AS total, COUNT(*) AS cnt "
        "FROM transactions WHERE from_user = ? "
        "GROUP BY to_user ORDER BY total DESC LIMIT 10",
        (TREASURY_ID,)
    )
    by_to = [dict(r) for r in await cur.fetchall()]

    return {
        "incoming_total": incoming['total'],
        "incoming_count": incoming['cnt'],
        "outgoing_total": outgoing['total'],
        "by_desc": by_desc,
        "by_from": by_from,
        "by_to": by_to,
    }


async def _balance_legacy_booklet_payouts():
    """Один раз списывает с казны старые выплаты значков «Опытный турист».

    До v0.18.13 премия буклета (20 НМ) начислялась игроку «из воздуха» — казна
    не участвовала. Теперь все премии наград платятся из казны, поэтому
    исторические выплаты вписываем в бюджет задним числом: помечаем те
    транзакции исходящими из казны (from_user = TREASURY_ID) — они сразу
    появятся в статистике казны, а баланс уменьшаем на сумму этих выплат
    (не в минус). Идемпотентно: после первого прогона транзакции помечены.
    """
    conn = await get_db()
    cur = await conn.execute(
        "SELECT COALESCE(SUM(amount), 0) AS total FROM transactions "
        "WHERE tx_type = 'booklet' AND from_user IS NULL AND to_user != 0 AND amount > 0")
    total = (await cur.fetchone())['total'] or 0
    if total <= 0:
        return
    await conn.execute(
        "UPDATE transactions SET from_user = ? "
        "WHERE tx_type = 'booklet' AND from_user IS NULL AND to_user != 0 AND amount > 0",
        (TREASURY_ID,))
    balance = await get_treasury_balance()
    if balance > 0:
        await conn.execute(
            "UPDATE treasury SET balance = MAX(0, balance - ?) WHERE id = 1",
            (total,))
    await conn.commit()


# ============ ЗАРПЛАТЫ ============

async def get_salaried_users():
    """Все пилоты с назначенной зарплатой (salary > 0)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT user_id, username, first_name, salary, salary_period_days, last_salary_date, salary_debt "
        "FROM users WHERE salary IS NOT NULL AND salary > 0 ORDER BY salary DESC"
    )
    return await cursor.fetchall()


async def get_user_salary(user_id: int) -> dict:
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT salary, salary_period_days, last_salary_date FROM users WHERE user_id = ?",
        (user_id,)
    )
    row = await cursor.fetchone()
    return dict(row) if row else {"salary": 0, "salary_period_days": 7, "last_salary_date": None}


async def set_user_salary(user_id: int, amount: int, period_days: int = 7, admin_id: int = None):
    """Назначить/изменить зарплату пилоту.

    Выплата идёт по фиксированному календарному графику (воскресенье),
    не зависит от даты назначения. last_salary_date не сбрасываем:
    если в текущей неделе платёж уже прошёл — следующая выплата будет
    в следующее воскресенье (защита от дублей).
    """
    conn = await get_db()
    if amount <= 0:
        await conn.execute(
            "UPDATE users SET salary = 0 WHERE user_id = ?", (user_id,)
        )
    else:
        await conn.execute(
            "UPDATE users SET salary = ?, salary_period_days = ? WHERE user_id = ?",
            (amount, period_days, user_id)
        )
    await conn.commit()


async def get_salaries_due() -> list:
    """Пилоты, которым пора выплатить зарплату (месячный график).

    Фиксированный график: выплата один раз в месяц — с 28-го числа (МСК),
    та же дата, что и у окладов за должности. Не зависит от даты назначения
    зарплаты. Защита от дублей: платим, только если в текущем календарном
    месяце выплата ещё не проводилась (last_salary_date — прошлый месяц
    или отсутствует). 29–31-е числа добивают тех, кто не был оплачен 28-го
    (если бот лежал).
    """
    conn = await get_db()
    # MSK = UTC+3 (без перехода на летнее время): берём «сейчас» в МСК,
    # чтобы 28-е не срезалось/не дублировалось около полуночи по UTC.
    cursor = await conn.execute(
        "SELECT user_id, username, first_name, salary, salary_debt FROM users "
        "WHERE (salary IS NOT NULL AND salary > 0 "
        "      OR salary_debt IS NOT NULL AND salary_debt > 0) "
        "AND CAST(strftime('%d', datetime('now', '+3 hours')) AS INTEGER) >= 28 "
        "AND (last_salary_date IS NULL OR "
        "     strftime('%Y-%m', last_salary_date) < "
        "     strftime('%Y-%m', datetime('now', '+3 hours')))"
    )
    return await cursor.fetchall()


async def mark_salary_paid(user_id: int):
    conn = await get_db()
    await conn.execute(
        "UPDATE users SET last_salary_date = datetime('now') WHERE user_id = ?", (user_id,)
    )
    await conn.commit()


async def pay_salaries() -> dict:
    """Выплачивает зарплаты всем, кому пора (месячный график: с 28-го числа).

    Логика: оплачивается ставка за месяц + накопленный ранее долг.
    Если казны не хватает — платим сколько возможно (если есть хоть что-то),
    остаток копится в salary_debt, last_salary_date не меняется (долг растёт
    каждую пропущенную выплату). Возвращает статистику для уведомления.
    """
    balance = await get_treasury_balance()
    due = await get_salaries_due()
    paid = []
    debt = []
    reserves = 0  # сколько всего не хватило

    for u in due:
        uid = u['user_id']
        weekly = u['salary']
        owed = weekly + (u['salary_debt'] or 0)  # ставка + накопленный долг

        if owed <= 0:
            continue

        if balance >= owed:
            # оплачиваем всё: ставка + долг
            await add_treasury_move(owed, u)
            balance -= owed
            await clear_salary_debt(uid)
            await mark_salary_paid(uid)
            paid.append((uid, owed))
        elif balance > 0:
            # казны не хватает на всё — платим сколько есть, остаток в долг
            await add_treasury_move(balance, u)
            rest = owed - balance
            await add_salary_debt(uid, rest)
            reserves += rest
            balance = 0
            # last_salary_date не обновляем: долг продолжит накапливаться
            debt.append((uid, rest))
        else:
            # казны совсем нет — вся сумма в долг
            rest = owed
            await add_salary_debt(uid, rest)
            reserves += rest
            debt.append((uid, rest))

    return {
        "paid": paid,
        "debt": debt,
        "reserves": reserves,
    }


async def add_salary_debt(user_id: int, amount: int):
    conn = await get_db()
    await conn.execute(
        "UPDATE users SET salary_debt = salary_debt + ? WHERE user_id = ?",
        (amount, user_id)
    )
    await conn.commit()


async def clear_salary_debt(user_id: int):
    conn = await get_db()
    await conn.execute(
        "UPDATE users SET salary_debt = 0 WHERE user_id = ?", (user_id,)
    )
    await conn.commit()


async def add_treasury_move(amount: int, user_row):
    """Выплата зарплаты игроку из казны (служебная) + транзакции."""
    conn = await get_db()
    await conn.execute("UPDATE treasury SET balance = balance - ? WHERE id = 1", (amount,))
    await conn.execute(
        "UPDATE users SET nordmarks = nordmarks + ? WHERE user_id = ?",
        (amount, user_row['user_id'])
    )
    await conn.execute(
        "INSERT INTO transactions (from_user, to_user, amount, tx_type, description) VALUES (?, ?, ?, ?, ?)",
        (TREASURY_ID, user_row['user_id'], amount, "salary",
         f"Зарплата ({user_row['first_name'] or user_row['username'] or user_row['user_id']})")
    )
    await conn.commit()


async def get_treasury_debts() -> dict:
    """Долги по выплатам из казны.

    Возвращает накопленные долги по зарплатам (salary_debt — не хватило
    средств на момент выплаты) и прогноз на следующую выплату: хватит ли
    текущего баланса на весь фонд заработных плат.
    """
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT user_id, username, first_name, salary, salary_period_days, "
        "last_salary_date, salary_debt FROM users "
        "WHERE salary_debt IS NOT NULL AND salary_debt > 0 "
        "ORDER BY salary_debt DESC"
    )
    debtors = [dict(r) for r in await cursor.fetchall()]
    total_debt = sum(int(r['salary_debt'] or 0) for r in debtors)

    cursor = await conn.execute(
        "SELECT salary, salary_debt FROM users "
        "WHERE salary IS NOT NULL AND salary > 0"
    )
    salaried = await cursor.fetchall()
    next_pay_need = sum(int(u['salary'] or 0) + int(u['salary_debt'] or 0) for u in salaried)

    balance = await get_treasury_balance()
    return {
        "debtors": debtors,
        "total_debt": total_debt,
        "salaried_count": len(salaried),
        "next_pay_need": next_pay_need,
        "shortfall": max(next_pay_need - balance, 0),
        "balance": balance,
    }


# ============ ДНИ ПЛАМЕННОГО КРУГОВОРОТА (событие, ТЗ — FIRE_EVENT.md) ============

def fire_event_active() -> bool:
    """Сейчас ли идёт событие (окно дат по МСК, рубильник FIRE_EVENT_ENABLED)."""
    if not getattr(config, "FIRE_EVENT_ENABLED", False):
        return False
    from utils.helpers import MOSCOW_TZ
    from datetime import timedelta
    msk = datetime.now(MOSCOW_TZ)
    y, mo, d, hh, mm = (getattr(config, "FIRE_EVENT_START", None) or (2026, 10, 30, 0, 0))
    start = msk.replace(year=y, month=mo, day=d, hour=hh, minute=mm, second=0, microsecond=0)
    end = start + timedelta(days=int(getattr(config, "FIRE_EVENT_DURATION_DAYS", 5) or 5))
    return start <= msk < end


def fire_event_visible() -> bool:
    """Кнопка города: событие активно И лабиринт открыт (FIRE_LAB_ENABLED)."""
    return bool(getattr(config, "FIRE_LAB_ENABLED", False)) and fire_event_active()


def newyear_event_active() -> bool:
    """Идёт ли Новогодний ивент (окно по МСК: старт NEWYEAR_EVENT_START, длительность в сутках)."""
    if not getattr(config, "NEWYEAR_EVENT_ENABLED", False):
        return False
    from utils.helpers import MOSCOW_TZ
    from datetime import timedelta
    msk = datetime.now(MOSCOW_TZ)
    y, mo, d, hh, mm = config.NEWYEAR_EVENT_START
    start = msk.replace(year=y, month=mo, day=d, hour=hh, minute=mm, second=0, microsecond=0)
    y2, mo2, d2, hh2, mm2 = config.NEWYEAR_EVENT_END
    end = msk.replace(year=y2, month=mo2, day=d2, hour=hh2, minute=mm2, second=0, microsecond=0)
    return start <= msk < end


async def newyear_preview_for(user_id: int) -> bool:
    """Хранитель (can_manage_admins) видит новогодние картинки до старта ивента — для тестов.

    Переключатель «смотреть как пилот» (settings newyear_as_pilot:<uid>) отключает предпросмотр.
    """
    from utils.permissions import has_permission
    if not await has_permission(user_id, "can_manage_admins"):
        return False
    return not await get_newyear_as_pilot(user_id)


async def get_newyear_as_pilot(user_id: int) -> bool:
    return bool(await get_setting(f"newyear_as_pilot:{user_id}"))


async def set_newyear_as_pilot(user_id: int, on: bool):
    """on=True — смотреть как обычный пилот (предпросмотр выключен)."""
    if on:
        await set_setting(f"newyear_as_pilot:{user_id}", "1")
    else:
        conn = await get_db()
        await conn.execute("DELETE FROM settings WHERE key = ?", (f"newyear_as_pilot:{user_id}",))
        await conn.commit()


NEWYEAR_SHOP_KEYS = ("shop_day", "shop_evening")

NEWYEAR_SHOP_LABELS = {
    "shop_day": "🛍 Ларёк репутации — дневной вид",
    "shop_evening": "🌙 Ларёк репутации — вечерний вид",
}


async def get_newyear_shop_photo(key: str) -> str | None:
    return await get_setting(f"newyear_photo:{key}")


async def set_newyear_shop_photo(key: str, file_id: str | None):
    """Картинка ларька дня/вечера (None — убрать)."""
    if file_id:
        await set_setting(f"newyear_photo:{key}", file_id)
    else:
        conn = await get_db()
        await conn.execute("DELETE FROM settings WHERE key = ?", (f"newyear_photo:{key}",))
        await conn.commit()


def newyear_event_visible(preview: bool = False) -> bool:
    """Новогодние картинки показываются: ивент идёт или у смотрящего предпросмотр."""
    return newyear_event_active() or bool(preview)


async def get_fire_lab_entries_today(user_id: int, day: str) -> int:
    """Сколько заходов в лабиринт сделал игрок за указанный игровой день."""
    conn = await get_db()
    cur = await conn.execute(
        "SELECT qty FROM fire_lab_entries WHERE user_id = ? AND day = ?",
        (user_id, day))
    row = await cur.fetchone()
    return int(row['qty'] or 0) if row else 0


async def inc_fire_lab_entries(user_id: int, day: str) -> int:
    """+1 вход в лабиринт; возвращает обновлённое число за день."""
    conn = await get_db()
    cur = await conn.execute(
        "INSERT INTO fire_lab_entries (user_id, day, qty) VALUES (?, ?, 1) "
        "ON CONFLICT(user_id, day) DO UPDATE SET qty = qty + 1",
        (user_id, day))
    await conn.commit()
    return await get_fire_lab_entries_today(user_id, day)


async def create_fire_lab_session(user_id: int, hp: int) -> int:
    """Новая сессия лабиринта (status='active'); возвращает id сессии."""
    conn = await get_db()
    cur = await conn.execute(
        "INSERT INTO fire_lab_sessions (user_id, status, hp, hp_max, last_active_at, fish_used) "
        "VALUES (?, 'active', ?, ?, datetime('now'), 0)", (user_id, hp, hp))
    await conn.commit()
    return int(cur.lastrowid or 0)


async def bump_fire_lab_room_visit(session_id: int, room: str) -> int:
    """+1 к счётчику посещений особой комнаты (well/tree/chest); возвращает новое значение.

    Вход в Колодец обнуляет попытки праздничной рыбалки (fish_used=0): лимит —
    per visit, не за сессию.
    """
    col = {"well": "well_visits", "tree": "tree_visits", "chest": "chest_visits"}.get(room)
    if not col:
        return 0
    conn = await get_db()
    if room == "well":
        await conn.execute(
            f"UPDATE fire_lab_sessions SET {col} = {col} + 1, fish_used = 0, well_open = 1, "
            "tree_open = 0 WHERE id = ?", (session_id,))
    elif room == "tree":
        await conn.execute(
            f"UPDATE fire_lab_sessions SET {col} = {col} + 1, well_open = 0, tree_open = 1 "
            "WHERE id = ?", (session_id,))
    else:
        await conn.execute(
            f"UPDATE fire_lab_sessions SET {col} = {col} + 1, well_open = 0, tree_open = 0 "
            "WHERE id = ?", (session_id,))
    await conn.commit()
    cur = await conn.execute(
        f"SELECT {col} AS v FROM fire_lab_sessions WHERE id = ?", (session_id,))
    row = await cur.fetchone()
    return int(row['v'] or 0) if row else 0


async def set_fire_lab_blessing(session_id: int) -> None:
    """Благословение Древа Огня на остаток сессии (после визита в Древо)."""
    conn = await get_db()
    await conn.execute(
        "UPDATE fire_lab_sessions SET blessing = 1 WHERE id = ?", (session_id,))
    await conn.commit()


async def get_fire_lab_fish_used(session_id: int) -> int:
    """Сколько попыток рыбалки потрачено в текущем визите в Колодец."""
    conn = await get_db()
    cur = await conn.execute(
        "SELECT fish_used FROM fire_lab_sessions WHERE id = ?", (session_id,))
    row = await cur.fetchone()
    return int(row['fish_used'] or 0) if row else 0


async def inc_fire_lab_fish_used(session_id: int) -> int:
    """+1 попытка рыбалки; атомарно допускает только в пределах лимита за визит.

    Возвращает НОВОЕ значение (0 — попытка не зачлась: лимит уже исчерпан).
    """
    conn = await get_db()
    cap = int(getattr(config, "FIRE_LAB_WELL_FISH_TRIES", 6) or 6)
    cur = await conn.execute(
        "UPDATE fire_lab_sessions SET fish_used = fish_used + 1 "
        "WHERE id = ? AND fish_used < ?", (session_id, cap))
    if not cur.rowcount:
        await conn.commit()
        return 0
    await conn.commit()
    return await get_fire_lab_fish_used(session_id)


async def mark_fire_fish_caught(user_id: int, item_id: int) -> bool:
    """Отметить пойманную праздничную рыбу (UNIQUE per user+item).

    Возвращает True, если этот вид пойман впервые (для текста «Новая рыба!»).
    """
    conn = await get_db()
    cur = await conn.execute(
        "SELECT 1 FROM user_fire_fish WHERE user_id = ? AND item_id = ?",
        (user_id, item_id))
    fresh = await cur.fetchone() is None
    if fresh:
        await conn.execute(
            "INSERT OR IGNORE INTO user_fire_fish (user_id, item_id) VALUES (?, ?)",
            (user_id, item_id))
        await conn.commit()
    return fresh


async def count_fire_fish_kinds(user_id: int) -> int:
    """Сколько видов праздничной рыбы пилот поймал за время события."""
    conn = await get_db()
    cur = await conn.execute(
        "SELECT COUNT(*) AS c FROM user_fire_fish WHERE user_id = ?", (user_id,))
    row = await cur.fetchone()
    return int(row['c'] or 0)


FIRE_KEEPER_GEAR_NAMES = (  # экип набора «Чтящий Предков»
    "Огненный венец", "Плащ Памяти", "Перчатки стража посевов", "Вилы",
)


async def fire_keeper_progress(user_id: int) -> dict:
    """Прогресс набора «Чтящий Предков»: {'gears': {имя: bool}, 'seeds': bool,
    'recipes': {имя: bool}, 'done': bool}."""
    conn = await get_db()
    gears = {}
    for nm in FIRE_KEEPER_GEAR_NAMES:
        cur = await conn.execute("SELECT id FROM items WHERE name = ?", (nm,))
        it = await cur.fetchone()
        ok = False
        if it:
            inv = await get_inventory_item(user_id, it['id'])
            ok = bool(inv and int(inv['quantity'] or 0) > 0)
        gears[nm] = ok
    cur = await conn.execute("SELECT id FROM items WHERE name = ?",
                             (getattr(config, "FIRE_PUMPKIN_SEED_NAME", "Семечко тыквы"),))
    seed_ok = False
    seed_row = await cur.fetchone()
    if seed_row:
        inv = await get_inventory_item(user_id, seed_row['id'])
        seed_ok = bool(inv and int(inv['quantity'] or 0) > 0)
    recipes = {}
    for rname in ("Тыквенный пирог", "Обжигающая трость"):
        cur = await conn.execute(
            "SELECT id FROM recipes WHERE name = ?", (rname,))
        rrow = await cur.fetchone()
        recipes[rname] = bool(rrow and await has_user_recipe(
            user_id, int(rrow['id'])))
    done = all(gears.values()) and seed_ok and all(recipes.values())
    return {"gears": gears, "seeds": seed_ok, "recipes": recipes, "done": done}


async def check_fire_keeper(user_id: int) -> tuple[int, str, str]:
    """Одна точка проверки набора «Чтящий Предков»; вызывается после любого
    получения/использования компонента.

    Возвращает (level|None, имя_уровня|None, имя_предыдущего|None).
    """
    prog = await fire_keeper_progress(user_id)
    if not prog["done"]:
        return None, None, None
    return await set_achievement_progress(
        user_id, "fire_keeper", 1)


async def touch_fire_lab_session(session_id: int) -> None:
    """Отметить активность игрока в сессии (продление TTL)."""
    conn = await get_db()
    await conn.execute(
        "UPDATE fire_lab_sessions SET last_active_at = datetime('now') WHERE id = ?",
        (session_id,))
    await conn.commit()


async def get_active_fire_lab_session(user_id: int):
    """Активная сессия лабиринта игрока (или None).

    Ленивое закрытие по TTL: если сессия активна, но последнее действие игрока
    старше `FIRE_LAB_SESSION_TTL_SEC` (1 ч) — сессия закрывается со статусом
    `expired` и активной не считается (повторный вход — снова платный).
    """
    conn = await get_db()
    cur = await conn.execute(
        "SELECT * FROM fire_lab_sessions WHERE user_id = ? AND status = 'active' "
        "ORDER BY id DESC LIMIT 1", (user_id,))
    s = await cur.fetchone()
    if not s:
        return None
    ttl = int(getattr(config, "FIRE_LAB_SESSION_TTL_SEC", 3600) or 3600)
    last = s['last_active_at'] or s['entered_at']
    if last:
        try:
            from datetime import datetime, timedelta
            from utils.helpers import MOSCOW_TZ
            # SQLite datetime('now') = UTC; приводим к UTC-timezone-aware
            last_dt = datetime.fromisoformat(last.replace(' ', 'T')).replace(tzinfo=timezone.utc)
        except Exception:
            last_dt = None
        if last_dt:
            from datetime import timezone as _tz
            now = datetime.now(_tz.utc)
            if now - last_dt > timedelta(seconds=ttl):
                await end_fire_lab_session(int(s['id']), 'expired')
                return None
    return s


async def end_fire_lab_session(session_id: int, status: str) -> None:
    """Закрыть сессию лабиринта со статусом dead/left/finished/expired/event_closed."""
    conn = await get_db()
    await conn.execute(
        "UPDATE fire_lab_sessions SET status = ?, ended_at = datetime('now') "
        "WHERE id = ?", (status, session_id))
    await conn.commit()


async def get_fire_lab_tier(user_id: int) -> int:
    """Тир «Огненного эха» пилота (0..FIRE_LAB_TIER_MAX)."""
    conn = await get_db()
    cur = await conn.execute("SELECT tier FROM fire_lab_tier WHERE user_id = ?", (user_id,))
    row = await cur.fetchone()
    return int(row['tier'] or 0) if row else 0


async def inc_fire_lab_tier(user_id: int) -> int:
    """+1 к Тиру за полное прохождение 25 комнат; кап FIRE_LAB_TIER_MAX.

    Возвращает новый Тир. runs (полных прогонов) учитывает все, даже после капа.
    """
    conn = await get_db()
    cap = int(getattr(config, "FIRE_LAB_TIER_MAX", 5) or 5)
    cur = await conn.execute(
        "INSERT INTO fire_lab_tier (user_id, tier, runs, updated_at) "
        "VALUES (?, 1, 1, datetime('now')) "
        "ON CONFLICT(user_id) DO UPDATE SET "
        "tier = CASE WHEN tier < ? THEN tier + 1 ELSE tier END, "
        "runs = runs + 1, updated_at = datetime('now')",
        (user_id, cap))
    await conn.commit()
    return await get_fire_lab_tier(user_id)


def firelab_tier_enemy_bonus(tier: int) -> int:
    """Доп. HP всем врагам на указанном Тире."""
    t = max(0, int(tier or 0))
    step = int(getattr(config, "FIRE_LAB_TIER_HP_STEP", 2) or 2)
    last = int(getattr(config, "FIRE_LAB_TIER_HP_LAST", 8) or 8)
    step_mid = int(getattr(config, "FIRE_LAB_TIER_HP_STEP_MID", 4) or 4)
    hp10 = int(getattr(config, "FIRE_LAB_TIER_HP_10", 16) or 16)
    if t <= 0:
        return 0
    if t <= 4:
        return t * step
    if t == 5:
        return 4 * step + last
    if t >= 6 and t <= 9:
        return 4 * step + last + (t - 5) * step_mid
    # 10+
    return 4 * step + last + 4 * step_mid + hp10


def firelab_tier_loot_mult(tier: int) -> float:
    """Множитель шансов лута."""
    t = max(0, int(tier or 0))
    step = float(getattr(config, "FIRE_LAB_TIER_LOOT_STEP", 0.02) or 0.02)
    last = float(getattr(config, "FIRE_LAB_TIER_LOOT_LAST", 0.10) or 0.10)
    if t <= 0:
        return 1.0
    if t <= 4:
        return 1.0 + step * t
    if t == 5:
        return 1.0 + step * 4.0 + last
    if t >= 6 and t <= 9:
        return 1.0 + step * 4.0 + last + step * (t - 5)
    # 10+
    return 1.0 + step * 4.0 + last + step * 4.0 + last


# ============ ОКЛАДЫ ЗА ДОЛЖНОСТИ (ролевые, раз в месяц 28-го) ============

async def get_role_salary_map() -> dict:
    """Справочник окладов по должностям: {role: НМ/мес}. Нули отбрасываются."""
    conn = await get_db()
    cursor = await conn.execute("SELECT role, amount FROM role_salaries")
    rows = await cursor.fetchall()
    return {r['role']: int(r['amount'] or 0) for r in rows if int(r['amount'] or 0) > 0}


def _role_pay_out(amounts: list) -> int:
    """Оклад по должностям: самая высокооплачиваемая полностью, остальные −50%.

    Роли с одинаковой суммой считаются как есть: первая из них проходит как «макс»,
    вторая режется наполовину. Округление вниз (int).
    """
    amounts = sorted(int(a) for a in amounts if int(a) > 0)
    if not amounts:
        return 0
    return amounts[-1] + sum(int(a * 0.5) for a in amounts[:-1])


async def get_user_db_roles(telegram_id: int) -> list:
    """Реальные роли из user_roles (без подмены супер-админом из ADMIN_IDS).

    get_user_role() для владельца возвращает только ['super_admin'], из-за чего
    его фактические оплачиваемые должности (у super_admin оклада нет) не
    участвовали в расчёте окладов. Оклады считают по этой функции.
    """
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT role FROM user_roles WHERE telegram_id = ?", (telegram_id,))
    return [row['role'] for row in await cursor.fetchall()]


async def role_salary_info(user_id: int) -> dict:
    """Оклады пилота для профиля: {'entries': [{role, amount}...], 'total': int}.

    entries отсортированы по убыванию; первая запись — должность, идущая в полном
    размере, остальные в информационных целях показываются как есть (вычитание 50%
    применяется только к выплате).
    """
    sals = await get_role_salary_map()
    roles = await get_user_db_roles(user_id)
    entries = [{"role": r, "amount": sals[r]} for r in roles if r in sals]
    entries.sort(key=lambda e: e["amount"], reverse=True)
    return {"entries": entries, "total": _role_pay_out([e["amount"] for e in entries])}


async def pay_role_salaries() -> dict:
    """Ежемесячные оклады за должности ИЗ КАЗНЫ (вызов — 28-го числа, main.scheduled_jobs).

    Берутся роли на дату выплаты: несколько должностей → самая высокооплачиваемая
    полностью, остальные −50% (см. _role_pay_out). Нехватка казны уходит в salary_debt
    и догоняется тем же циклом, что и зарплаты. Защита от дублей: табель
    role_salary_paid(user_id, месяц). Хранитель/глава клана оклада не имеют —
    в справочнике их нет.

    Возвращает {'paid': [...], 'debt': [...], 'reserves': int, 'skipped': int}.
    """
    month = datetime.now(MOSCOW_TZ).strftime("%Y-%m")
    conn = await get_db()
    cursor = await conn.execute("SELECT DISTINCT telegram_id FROM user_roles")
    ids = [r['telegram_id'] for r in await cursor.fetchall()]

    sals = await get_role_salary_map()
    from utils.permissions import get_user_role
    paid, debt, skipped = [], [], 0
    reserves = 0

    for uid in ids:
        roles = await get_user_db_roles(uid)
        total = _role_pay_out([sals[r] for r in roles if r in sals])
        if total <= 0:
            skipped += 1
            continue
        done = await (await conn.execute(
            "SELECT 1 FROM role_salary_paid WHERE user_id = ? AND month = ?",
            (uid, month))).fetchone()
        if done:
            continue
        before = (await (await conn.execute(
            "SELECT salary_debt FROM users WHERE user_id = ?", (uid,))).fetchone())['salary_debt'] or 0
        await _cash_from_treasury(uid, total, "salary", "Оклад по должности (28-е число)")
        after = (await (await conn.execute(
            "SELECT salary_debt FROM users WHERE user_id = ?", (uid,))).fetchone())['salary_debt'] or 0
        await conn.execute(
            "INSERT OR IGNORE INTO role_salary_paid (user_id, month, amount) VALUES (?, ?, ?)",
            (uid, month, total))
        if after > before:
            short = after - before
            reserves += short
            debt.append((uid, total, short))
        else:
            paid.append((uid, total))
    await conn.commit()
    return {"paid": paid, "debt": debt, "reserves": reserves, "skipped": skipped}


async def list_role_holders() -> list:
    """Все занятые роли: [{telegram_id, role, first_name, username}], по алфавиту игроков."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT ur.telegram_id, ur.role, u.first_name, u.username "
        "FROM user_roles ur LEFT JOIN users u ON u.user_id = ur.telegram_id "
        "ORDER BY u.first_name, ur.telegram_id, ur.role"
    )
    return [
        {'telegram_id': r['telegram_id'], 'role': r['role'],
         'first_name': r['first_name'], 'username': r['username']}
        for r in await cursor.fetchall()
    ]


async def get_role_salary_recipients() -> list:
    """Список получателей окладов за должности (для раздела «Зарплаты»).

    Возвращает [{user_id, first_name, username, roles: [ключ роли...],
    total}] — total по формуле _role_pay_out (самая дорогая полностью,
    остальные −50%). Роли без оклада в справочнике не попадают; пилоты без
    оплачиваемых ролей отбрасываются.
    """
    conn = await get_db()
    sals = await get_role_salary_map()
    cursor = await conn.execute(
        "SELECT DISTINCT ur.telegram_id, u.first_name, u.username "
        "FROM user_roles ur LEFT JOIN users u ON u.user_id = ur.telegram_id "
        "ORDER BY u.first_name"
    )
    out = []
    for r in await cursor.fetchall():
        cur = await conn.execute(
            "SELECT role FROM user_roles WHERE telegram_id = ?", (r['telegram_id'],))
        roles = [row['role'] for row in await cur.fetchall()]
        paid_roles = [ro for ro in roles if ro in sals]
        if not paid_roles:
            continue
        paid_roles.sort(key=lambda ro: sals[ro], reverse=True)
        out.append({
            'user_id': r['telegram_id'],
            'first_name': r['first_name'],
            'username': r['username'],
            'roles': paid_roles,
            'total': _role_pay_out([sals[ro] for ro in paid_roles]),
        })
    return out


async def pay_role_salary_on_revoke(user_id: int, role: str):
    """Пропорциональная выплата оклада при досрочном снятии должности.

    Считается маржинальная доля должности в окладной формуле (самая дорогая роль
    идёт полностью, остальные −50%), умноженная на долю дней текущего месяца, что
    пилот пробыл в должности (от выдачи до снятия). Если полный оклад за месяц уже
    выплачен (28-е) — выплаты нет. Повторное снятие в том же месяце не платит снова
    (табель role_dismissal_paid). Выплата — из казны (нехватка → salary_debt).

    Вызывается ДО удаления строки user_roles. Возвращает
    {'amount', 'days', 'total_days'} либо None, если платить нечего.
    """
    sals = await get_role_salary_map()
    if sals.get(role, 0) <= 0:
        return None
    conn = await get_db()
    roles = await get_user_db_roles(user_id)
    if role not in roles:
        return None
    marginal = (_role_pay_out([sals[r] for r in roles if r in sals])
                - _role_pay_out([sals[r] for r in roles if r in sals and r != role]))
    if marginal <= 0:
        return None

    now = datetime.now(MOSCOW_TZ)
    month = now.strftime("%Y-%m")
    if await (await conn.execute(
            "SELECT 1 FROM role_salary_paid WHERE user_id = ? AND month = ?",
            (user_id, month))).fetchone():
        return None
    if await (await conn.execute(
            "SELECT 1 FROM role_dismissal_paid WHERE user_id = ? AND role = ? AND month = ?",
            (user_id, role, month))).fetchone():
        return None

    row = await (await conn.execute(
        "SELECT created_at FROM user_roles WHERE telegram_id = ? AND role = ?",
        (user_id, role))).fetchone()
    import calendar
    total_days = calendar.monthrange(now.year, now.month)[1]
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    granted = month_start
    raw = (row or {}).get("created_at")
    if raw:
        try:
            from datetime import timezone
            g = datetime.strptime(str(raw)[:19], "%Y-%m-%d %H:%M:%S")
            g = g.replace(tzinfo=timezone.utc).astimezone(MOSCOW_TZ)
            if g > granted:
                granted = g
        except ValueError:
            pass
    days = max(1, min((now.date() - granted.date()).days + 1, total_days))
    payout = int(marginal * days / total_days)
    if payout <= 0:
        return None
    await _cash_from_treasury(
        user_id, payout, "salary",
        f"Пропорциональный оклад при снятии должности ({role})")
    await conn.execute(
        "INSERT OR IGNORE INTO role_dismissal_paid (user_id, role, month, amount) "
        "VALUES (?, ?, ?, ?)", (user_id, role, month, payout))
    await conn.commit()
    return {"amount": payout, "days": days, "total_days": total_days}


async def award_news_publication(user_id: int) -> bool:
    """Гонорар ГосСМИ: +NEWS_PUBLISH_BONUS НМ за публикацию журналисту/редактору.

    Кап NEWS_PUBLISH_CAP публикаций в месяц на игрока — дальше считаем, но не платим.
    Гонорар идёт из казны (нехватка — в salary_debt). Хранитель (super_admin) без
    оклада — без гонорара. Возвращает True, если начислено.
    """
    from config import NEWS_PUBLISH_BONUS, NEWS_PUBLISH_CAP, ADMIN_IDS
    from utils.permissions import get_user_role
    if user_id in ADMIN_IDS:
        return False
    roles = await get_user_role(user_id)
    if not any(r in ("journalist", "editor") for r in roles):
        return False
    month = datetime.now(MOSCOW_TZ).strftime("%Y-%m")
    conn = await get_db()
    row = await (await conn.execute(
        "SELECT count FROM news_pub_paid WHERE user_id = ? AND month = ?",
        (user_id, month))).fetchone()
    cnt = (row['count'] or 0) if row else 0
    await conn.execute(
        "INSERT INTO news_pub_paid (user_id, month, count) VALUES (?, ?, ?) "
        "ON CONFLICT(user_id, month) DO UPDATE SET count = news_pub_paid.count + 1",
        (user_id, month, cnt + 1))
    await conn.commit()
    if cnt >= NEWS_PUBLISH_CAP or user_id in ADMIN_IDS:
        return False
    await _cash_from_treasury(user_id, NEWS_PUBLISH_BONUS, "news", "Гонорар за публикацию ГосСМИ")
    return True


# ============ НАЛОГ НА ОТЧЁТЫ ============

async def get_report_tax_percent() -> int:
    """Текущая ставка налога с отчётов в процентах (по умолчанию 15)."""
    conn = await get_db()
    cursor = await conn.execute("SELECT value FROM settings WHERE key = 'report_tax_percent'")
    row = await cursor.fetchone()
    if not row:
        return 15
    try:
        return int(row['value'])
    except (TypeError, ValueError):
        return 15


async def set_report_tax_percent(percent: int):
    """Базовая ставка налога с отчётов: не ниже config.REPORT_TAX_MIN_PERCENT."""
    conn = await get_db()
    percent = max(config.REPORT_TAX_MIN_PERCENT, min(100, int(percent)))
    await conn.execute(
        "INSERT INTO settings (key, value) VALUES ('report_tax_percent', ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (str(percent),)
    )
    await conn.commit()


# ============ ПОРОГ АВТОПРОВЕРКИ ОТЧЁТОВ ============

REPORT_AUTO_APPROVE_SETTING_KEY = "report_auto_approve_troops"


async def get_report_auto_approve_troops() -> int:
    """Порог автопроверки отчётов: отчёты до этого значения (войск за сутки)
    принимаются автоматически, больше — уходят на проверку админу/МВД.
    Дефолт — 100 (как в config.REPORT_AUTO_APPROVE_TROOPS)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT value FROM settings WHERE key = ?", (REPORT_AUTO_APPROVE_SETTING_KEY,)
    )
    row = await cursor.fetchone()
    if not row:
        return 100
    try:
        return int(row['value'])
    except (TypeError, ValueError):
        return 100


async def set_report_auto_approve_troops(value: int):
    conn = await get_db()
    await conn.execute(
        "INSERT INTO settings (key, value) VALUES (?, ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (REPORT_AUTO_APPROVE_SETTING_KEY, str(value))
    )
    await conn.commit()


# ============ СУТОЧНЫЙ ЛИМИТ ОПЛАТЫ ОТЧЁТОВ ============

REPORT_DAILY_PAY_CAP_SETTING_KEY = "report_daily_pay_cap"


async def get_report_daily_pay_cap() -> int:
    """Сколько войск максимум можно начислить за одни сутки по всем отчётам пилота.

    По умолчанию 4000 (config.REPORT_DAILY_PAY_CAP). 0 — без ограничения.
    Ограничивается только оплата за сутки; значение «всего» не ограничивается
    (в регионе за пару месяцев накапливаются десятки тысяч).
    """
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT value FROM settings WHERE key = ?", (REPORT_DAILY_PAY_CAP_SETTING_KEY,)
    )
    row = await cursor.fetchone()
    if not row:
        return config.REPORT_DAILY_PAY_CAP
    try:
        return max(0, int(row['value']))
    except (TypeError, ValueError):
        return config.REPORT_DAILY_PAY_CAP


async def set_report_daily_pay_cap(value: int):
    conn = await get_db()
    await conn.execute(
        "INSERT INTO settings (key, value) VALUES (?, ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (REPORT_DAILY_PAY_CAP_SETTING_KEY, str(max(0, int(value))))
    )
    await conn.commit()


# ============ ЧАТ ОПОВЕЩЕНИЙ (ТОПИК СУПЕРГРУППЫ) ============

NEWS_CHAT_SETTING_KEY = "news_chat_id"
NEWS_TOPIC_SETTING_KEY = "news_topic_id"


async def _get_setting_int(key: str, default=None):
    conn = await get_db()
    cursor = await conn.execute("SELECT value FROM settings WHERE key = ?", (key,))
    row = await cursor.fetchone()
    if not row or row['value'] in (None, ''):
        return default
    try:
        return int(row['value'])
    except (TypeError, ValueError):
        return default


async def get_city_fire_photo() -> str | None:
    """Праздничная картинка общего вида города (file_id) или None."""
    return await get_setting("city_fire_photo")


async def set_city_fire_photo(file_id: str | None):
    """Задать (file_id) или убрать (None) праздничную картинку города."""
    conn = await get_db()
    if file_id:
        await set_setting("city_fire_photo", file_id)
    else:
        await conn.execute("DELETE FROM settings WHERE key = ?", ("city_fire_photo",))
        await conn.commit()


CUBE_PHOTO_KINDS = ("cube_entry", "cube_shop")
SEASON_PHOTO_KINDS = ("city", "lake", "fountain", "glade", "clearing", "logging") + CUBE_PHOTO_KINDS
TOD_PHOTO_KINDS = ("city",) + CUBE_PHOTO_KINDS
CITY_TOD_ORDER = ("dawn", "day", "sunset", "night")


def _season_setting_key(kind: str) -> str:
    if kind not in SEASON_PHOTO_KINDS:
        raise ValueError(f"unknown season photo kind: {kind}")
    return f"{kind}_season_photos"


async def get_season_photos(kind: str = "city") -> dict:
    """Картинки по сезонам для вида («city» — общий вид города, «lake» — озеро):
    {сезон: {время суток: file_id}}."""
    raw = await get_setting(_season_setting_key(kind))
    try:
        data = json.loads(raw) if raw else {}
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


async def update_season_photo(season: str, tod: str, file_id: str | None, kind: str = "city"):
    """Задать (file_id) или убрать (None) картинку вида для сезона и времени суток."""
    key = _season_setting_key(kind)
    data = await get_season_photos(kind)
    slot = data.setdefault(season, {})
    if file_id:
        slot[tod] = file_id
    else:
        slot.pop(tod, None)
    if not slot:
        data.pop(season, None)
    conn = await get_db()
    if data:
        await set_setting(key, json.dumps(data, ensure_ascii=False))
    else:
        await conn.execute("DELETE FROM settings WHERE key = ?", (key,))
        await conn.commit()


async def season_photo_now(kind: str = "city", now=None) -> str | None:
    """Картинка вида для текущего сезона и времени суток (по МСК).
    Если на это время суток слота нет, берётся другой слот того же сезона."""
    from utils.helpers import season_key, time_of_day_key
    season = season_key(now)
    tod = time_of_day_key(now)
    slots = (await get_season_photos(kind)).get(season) or {}
    for key in (tod,) + tuple(k for k in CITY_TOD_ORDER if k != tod):
        if slots.get(key):
            return slots[key]
    return None


async def get_city_season_photos() -> dict:
    return await get_season_photos("city")


async def update_city_season_photo(season: str, tod: str, file_id: str | None):
    await update_season_photo(season, tod, file_id, "city")


async def city_season_photo_now(now=None) -> str | None:
    return await season_photo_now("city", now)


def _tod_setting_key(kind: str) -> str:
    if kind not in TOD_PHOTO_KINDS:
        raise ValueError(f"unknown tod photo kind: {kind}")
    return f"{kind}_tod_photos"


async def get_tod_photos(kind: str = "city") -> dict:
    """Картинки вида без привязки к сезону: {время суток: file_id}."""
    raw = await get_setting(_tod_setting_key(kind))
    try:
        data = json.loads(raw) if raw else {}
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


async def update_tod_photo(tod: str, file_id: str | None, kind: str = "city"):
    """Задать (file_id) или убрать (None) картинку вида для времени суток, без сезона."""
    key = _tod_setting_key(kind)
    data = await get_tod_photos(kind)
    if file_id:
        data[tod] = file_id
    else:
        data.pop(tod, None)
    conn = await get_db()
    if data:
        await set_setting(key, json.dumps(data, ensure_ascii=False))
    else:
        await conn.execute("DELETE FROM settings WHERE key = ?", (key,))
        await conn.commit()


async def tod_photo_now(kind: str = "city", now=None) -> str | None:
    """Картинка вида без сезона для текущего времени суток (по МСК).
    Если слота на это время нет, берётся другой слот той же группы."""
    from utils.helpers import time_of_day_key
    tod = time_of_day_key(now)
    slots = await get_tod_photos(kind)
    for key in (tod,) + tuple(k for k in CITY_TOD_ORDER if k != tod):
        if slots.get(key):
            return slots[key]
    return None


def _holiday_setting_key(kind: str) -> str:
    if kind not in CUBE_PHOTO_KINDS:
        raise ValueError(f"unknown holiday photo kind: {kind}")
    return f"{kind}_holiday_photo"


async def get_holiday_photo(kind: str) -> str | None:
    """Праздничная картинка вида (file_id) или None."""
    return await get_setting(_holiday_setting_key(kind))


async def set_holiday_photo(kind: str, file_id: str | None):
    """Праздничная картинка вида (None — убрать)."""
    key = _holiday_setting_key(kind)
    if file_id:
        await set_setting(key, file_id)
    else:
        conn = await get_db()
        await conn.execute("DELETE FROM settings WHERE key = ?", (key,))
        await conn.commit()


async def cube_photo_now(kind: str, preview: bool = False, now=None) -> str | None:
    """Картинка входа в куб или лавки: праздничная (пока ивент идёт или предпросмотр),
    затем слот «сезон × время суток», затем «время суток» без сезона. None — без картинки."""
    if newyear_event_visible(preview):
        holiday = await get_holiday_photo(kind)
        if holiday:
            return holiday
    season = await season_photo_now(kind, now)
    if season:
        return season
    return await tod_photo_now(kind, now)


async def get_setting(key: str, default: str = None) -> str | None:
    """Строковое значение из таблицы settings (или default, если ключа нет)."""
    conn = await get_db()
    cursor = await conn.execute("SELECT value FROM settings WHERE key = ?", (key,))
    row = await cursor.fetchone()
    if not row or row['value'] in (None, ''):
        return default
    return row['value']


async def set_setting(key: str, value: str):
    """Сохранить строковое значение в settings (upsert + commit)."""
    conn = await get_db()
    await conn.execute(
        "INSERT INTO settings (key, value) VALUES (?, ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (key, str(value))
    )
    await conn.commit()


async def set_news_chat(chat_id: int, topic_id: int = None):
    """Куда слать игровые оповещения: чат + (для форума) топик.

    Пустое значение chat_id отключает оповещения.
    """
    conn = await get_db()
    if chat_id:
        await conn.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (NEWS_CHAT_SETTING_KEY, str(int(chat_id)))
        )
    else:
        await conn.execute("DELETE FROM settings WHERE key = ?", (NEWS_CHAT_SETTING_KEY,))
    if topic_id:
        await conn.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (NEWS_TOPIC_SETTING_KEY, str(int(topic_id)))
        )
    else:
        await conn.execute("DELETE FROM settings WHERE key = ?", (NEWS_TOPIC_SETTING_KEY,))
    await conn.commit()
    await _reset_chat_guard_cache()


async def get_news_chat() -> tuple:
    """(chat_id, topic_id) для оповещений. Пусто — оповещения выключены.

    Значение из настроек важнее переменной окружения: её можно задать прямо в боте.
    """
    chat_id = await _get_setting_int(NEWS_CHAT_SETTING_KEY)
    if chat_id is None and config.NEWS_CHAT_ID:
        chat_id = int(config.NEWS_CHAT_ID)
    topic_id = await _get_setting_int(NEWS_TOPIC_SETTING_KEY)
    if chat_id is None:
        return None, None
    return chat_id, topic_id


# Чаты, в которых бот работает кроме личных сообщений (список через запятую).
ALLOWED_CHATS_SETTING_KEY = "allowed_chats"


async def _reset_chat_guard_cache():
    """Сбросить кэш белого списка чатов, чтобы новый чат заработал сразу."""
    try:
        from utils.chat_guard import reset_cache
        reset_cache()
    except Exception:
        pass


async def get_allowed_chats() -> list:
    """Белый список чатов, где бот отвечает (сверх личных сообщений)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT value FROM settings WHERE key = ?", (ALLOWED_CHATS_SETTING_KEY,)
    )
    row = await cursor.fetchone()
    if not row or not row['value']:
        return []
    out = []
    for raw in str(row['value']).replace(';', ',').split(','):
        raw = raw.strip()
        if not raw:
            continue
        digits = raw.lstrip('-')
        if digits.isdigit():
            out.append(int(raw))
    return out


async def set_allowed_chats(chats: list):
    conn = await get_db()
    value = ','.join(str(int(c)) for c in chats if c)
    await conn.execute(
        "INSERT INTO settings (key, value) VALUES (?, ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (ALLOWED_CHATS_SETTING_KEY, value)
    )
    await conn.commit()
    await _reset_chat_guard_cache()


# ============ НАЛОГ НА ПРОДАЖИ ============

async def get_sale_tax_percent() -> int:
    """Налог с продаж товаров игроков в процентах (по умолчанию 15)."""
    conn = await get_db()
    cursor = await conn.execute("SELECT value FROM settings WHERE key = 'sale_tax_percent'")
    row = await cursor.fetchone()
    if not row:
        return 15
    try:
        return int(row['value'])
    except (TypeError, ValueError):
        return 15


async def set_sale_tax_percent(percent: int):
    conn = await get_db()
    await conn.execute(
        "INSERT INTO settings (key, value) VALUES ('sale_tax_percent', ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (str(percent),)
    )
    await conn.commit()


# ============ СПЕЦ-ОТДЕЛ ============

# Код доступа к спец-отделу (задаётся админом с правами can_manage_shop).
SPECIAL_DEPT_CODE_KEY = "special_dept_code"


async def get_special_dept_code() -> str:
    """Текущий код доступа к спец-отделу (пустая строка — спец-отдел закрыт)."""
    conn = await get_db()
    cursor = await conn.execute("SELECT value FROM settings WHERE key = ?", (SPECIAL_DEPT_CODE_KEY,))
    row = await cursor.fetchone()
    return row['value'] if row else ""


async def set_special_dept_code(code: str):
    """Задать/сменить код доступа к спец-отделу ('' — закрыть отдел)."""
    conn = await get_db()
    await conn.execute(
        "INSERT INTO settings (key, value) VALUES (?, ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (SPECIAL_DEPT_CODE_KEY, code)
    )
    await conn.commit()


async def get_special_fails(user_id: int) -> int:
    """Сколько раз сегодня игрок вводил неверный код спец-отдела."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT special_fails_today FROM users WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    return row['special_fails_today'] if row else 0


async def add_special_fail(user_id: int) -> int:
    """Увеличить счётчик неверных кодов на 1. Возвращает новое значение."""
    conn = await get_db()
    await conn.execute(
        "UPDATE users SET special_fails_today = special_fails_today + 1 WHERE user_id = ?",
        (user_id,)
    )
    await conn.commit()
    return await get_special_fails(user_id)


async def register_special_fail(user_id: int) -> bool:
    """Зарегистрировать неверный ввод кода.

    При достижении лимита спец-отдел блокируется на 24 часа, счётчик обнуляется.
    Возвращает True, если игрок только что получил бан.
    """
    fails = await add_special_fail(user_id)
    if fails >= SPECIAL_DEPT_ATTEMPTS_LIMIT:
        await set_special_blocked(user_id, SPECIAL_DEPT_BLOCK_MINUTES)
        await reset_special_fails(user_id)
        return True
    return False


async def reset_special_fails(user_id: int):
    """Обнулить счётчик неверных кодов (после успешной попытки)."""
    conn = await get_db()
    await conn.execute(
        "UPDATE users SET special_fails_today = 0 WHERE user_id = ?", (user_id,))
    await conn.commit()


async def is_special_blocked(user_id: int) -> bool:
    """Забанен ли игрок (покупки в спец-отделе закрыты на 24 часа)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT special_blocked_until FROM users WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    if not row or not row['special_blocked_until']:
        return False
    until = row['special_blocked_until']
    try:
        until_ts = float(until)
    except (TypeError, ValueError):
        return False
    return time.time() < until_ts


async def set_special_blocked(user_id: int, minutes: int):
    """Установить бан покупок в спец-отделе на `minutes` минут."""
    conn = await get_db()
    until_ts = time.time() + minutes * 60
    await conn.execute(
        "UPDATE users SET special_blocked_until = ? WHERE user_id = ?",
        (str(until_ts), user_id)
    )
    await conn.commit()


async def clear_special_blocked(user_id: int):
    """Снять бан (после успешного ввода кода)."""
    conn = await get_db()
    await conn.execute(
        "UPDATE users SET special_blocked_until = NULL WHERE user_id = ?", (user_id,))
    await conn.commit()
    await reset_special_fails(user_id)


async def special_dept_block_left_minutes(user_id: int) -> int:
    """Сколько минут осталось до снятия бана (0 — не забанен)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT special_blocked_until FROM users WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    if not row or not row['special_blocked_until']:
        return 0
    until = row['special_blocked_until']
    try:
        until_ts = float(until)
    except (TypeError, ValueError):
        return 0
    left = int((until_ts - time.time()) // 60)
    return max(0, left)


# ============ БИБЛИОТЕКА НОРДХАЙМА ============

# Разделы библиотеки и типы карт
LIBRARY_SECTIONS = ("history", "laws", "religion", "fiction", "encyclopedias")
CARD_BASIC_SECTIONS = ("history", "laws", "fiction")   # обычный билет
CARD_BASIC_COST = 300
CARD_SILVER_COST = 1000
CARD_SILVER_STATUS = "veteran"

from datetime import datetime, timedelta, timezone
from utils.helpers import MOSCOW_TZ


async def activate_library_card(user_id: int, card_type: str, days: int = 30):
    """Активирует (или продлевает) читательский билет пользователя."""
    conn = await get_db()
    now = datetime.now(MOSCOW_TZ)
    expires = (now + timedelta(days=days)).isoformat()
    await conn.execute(
        """INSERT INTO library_cards (user_id, card_type, expires_at) VALUES (?, ?, ?)
           ON CONFLICT(user_id, card_type) DO UPDATE SET expires_at = excluded.expires_at""",
        (user_id, card_type, expires)
    )
    await conn.commit()


async def get_library_cards(user_id: int) -> list:
    """Активные карты пользователя (не просроченные)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT * FROM library_cards WHERE user_id = ? AND expires_at > ?",
        (user_id, datetime.now(MOSCOW_TZ).isoformat())
    )
    rows = await cursor.fetchall()
    return [dict(r) for r in rows]


async def can_access_sections(user_id: int) -> list:
    """Какие разделы библиотеки открыты пользователю.

    Без карты — пусто; обычная карта — история/законы/художественная;
    серебряная карта — все разделы.
    """
    cards = await get_library_cards(user_id)
    types = {c['card_type'] for c in cards}
    if "silver" in types:
        return list(LIBRARY_SECTIONS)
    if "basic" in types:
        return list(CARD_BASIC_SECTIONS)
    return []


async def has_library_access(user_id: int) -> bool:
    """Есть ли у пользователя хоть какой-то активный читательский билет."""
    return bool(await get_library_cards(user_id))


async def add_library_book(section: str, title: str, author: str, description: str,
                           cover_file_id: str = None, file_id: str = None,
                           file_type: str = None, url: str = None, added_by: int = 0) -> int:
    conn = await get_db()
    cursor = await conn.execute(
        """INSERT INTO library_books
           (section, title, author, description, cover_file_id, file_id, file_type, url, added_by)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (section, title, author, description, cover_file_id, file_id, file_type, url, added_by)
    )
    await conn.commit()
    return cursor.lastrowid


async def get_library_books(section: str) -> list:
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT * FROM library_books WHERE section = ? ORDER BY title",
        (section,)
    )
    return await cursor.fetchall()


async def get_library_book(book_id: int):
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM library_books WHERE id = ?", (book_id,))
    return await cursor.fetchone()


async def delete_library_book(book_id: int):
    conn = await get_db()
    await conn.execute("DELETE FROM library_books WHERE id = ?", (book_id,))
    await conn.commit()


async def add_interaction(from_user: int, to_user: int, interaction_type: str):
    conn = await get_db()
    state_changes = {
        "помощь": 5,
        "похвала": 3,
        "поддержка": 2,
        "вызов": -3,
    }
    change = state_changes.get(interaction_type, 0)
    state_str = str(change) if change != 0 else "0"

    await conn.execute(
        "INSERT INTO interactions (from_user, to_user, interaction_type, state_change) VALUES (?, ?, ?, ?)",
        (from_user, to_user, interaction_type, state_str)
    )

    if change != 0:
        await conn.execute(
            "UPDATE users SET state = MAX(0, MIN(100, state + ?)) WHERE user_id = ?",
            (change, to_user)
        )

    await conn.commit()
    return change


async def set_user_state(user_id: int, state_text: str, minutes: int, caused_by: int = None, reason: str = "",
                         meta: dict = None):
    """Добавить/обновить одно состояние в списке состояний игрока.

    Остальные состояния сохраняются. state_effects — dict {ключ: effects}.
    """
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    effects_data = {"applied_at": now, "minutes": minutes, "caused_by": caused_by, "reason": reason}
    if meta:
        effects_data.update(meta)
    conn = await get_db()
    cursor = await conn.execute("SELECT state, state_effects FROM users WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    old_state = row['state'] if row else "нормально"
    effects = _load_state_effects(row['state'] if row else "", row['state_effects'] if row else "{}")
    effects[state_text] = effects_data
    new_state = _state_col_value(effects)

    await conn.execute(
        "UPDATE users SET state = ?, state_effects = ? WHERE user_id = ?",
        (new_state, json.dumps(effects, ensure_ascii=False), user_id)
    )
    await conn.execute(
        "INSERT INTO state_log (user_id, old_state, new_state, reason, caused_by) VALUES (?, ?, ?, ?, ?)",
        (user_id, old_state, new_state, reason or "изменение состояния", caused_by)
    )
    await conn.commit()


async def remove_user_state(user_id: int, state_text: str, caused_by: int = None, reason: str = "состояние снято"):
    """Снять одно состояние игрока, остальные сохраняются."""
    conn = await get_db()
    cursor = await conn.execute("SELECT state, state_effects FROM users WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    if not row:
        return
    old_state = row['state'] if row else "нормально"
    effects = _load_state_effects(row['state'] if row else "", row['state_effects'] if row else "{}")
    if state_text not in effects:
        return
    del effects[state_text]
    new_state = _state_col_value(effects)
    await conn.execute(
        "UPDATE users SET state = ?, state_effects = ? WHERE user_id = ?",
        (new_state, json.dumps(effects, ensure_ascii=False), user_id)
    )
    if old_state != new_state:
        await conn.execute(
            "INSERT INTO state_log (user_id, old_state, new_state, reason, caused_by) VALUES (?, ?, ?, ?, ?)",
            (user_id, old_state, new_state, reason, caused_by)
        )
    await conn.commit()


async def clear_user_state(user_id: int, caused_by: int = None, reason: str = "состояние снято"):
    """Снять все состояния: вернуть игрока в «нормально»."""
    conn = await get_db()
    cursor = await conn.execute("SELECT state, state_effects FROM users WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    old_state = row['state'] if row else "нормально"
    old_effects = row['state_effects'] if row else "{}"
    if old_state == "нормально":
        return

    await conn.execute(
        "UPDATE users SET state = 'нормально', state_effects = ? WHERE user_id = ?",
        (json.dumps({}), user_id)
    )
    await conn.execute(
        "INSERT INTO state_log (user_id, old_state, new_state, reason, caused_by) VALUES (?, ?, ?, ?, ?)",
        (user_id, old_state, "нормально", reason, caused_by)
    )
    await conn.commit()


async def drop_expired_state(user_id: int, state_col: str, state_effects: str) -> str:
    """Снять все истёкшие состояния. Возвращает актуальный state (через запятую).

    state_effects — JSON dict {ключ: {"applied_at", "minutes", ...}} либо legacy
    плоский формат {"applied_at": "...", "minutes": 60}.
    """
    old_effects = _load_state_effects(state_col, state_effects)
    if not old_effects:
        return "нормально"
    now = datetime.now()
    remaining = {}
    for key, eff in old_effects.items():
        try:
            applied = datetime.strptime(eff['applied_at'], "%Y-%m-%d %H:%M:%S")
            minutes = int(eff.get('minutes', 0))
        except (ValueError, TypeError, KeyError):
            remaining[key] = eff
            continue
        if applied + timedelta(minutes=minutes) <= now:
            await clear_user_state(user_id, eff.get('caused_by'), f"срок действия истёк ({key})")
        else:
            remaining[key] = eff
    return _state_col_value(remaining)


async def count_reports_today(user_id: int) -> int:
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT COUNT(*) AS cnt FROM reports "
        f"WHERE user_id = ? AND {_report_day('created_at')} = ?",
        (user_id, _today_msk())
    )
    row = await cursor.fetchone()
    return row['cnt'] if row else 0


def _wall_today_key() -> str:
    """Ключ текущих игровых суток (10:00 МСК) для лимита «N изречений в сутки»."""
    return today_report_day()


async def count_wall_posts_today(user_id: int) -> int:
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT COUNT(*) AS cnt FROM wall_posts WHERE user_id = ? AND created_day = ?",
        (user_id, _wall_today_key())
    )
    row = await cursor.fetchone()
    return row['cnt'] if row else 0


def wall_post_tier(cost: int) -> int:
    """Номер ценовой ступени по стоимости изречения (0 — бесплатное)."""
    if cost <= 0:
        return 0
    if cost <= 30:
        return 1
    if cost <= 90:
        return 2
    return 3


async def add_wall_post(user_id: int, text: str) -> dict | None:
    """Добавить изречение на стену. Возвращает dict с post_id/cost/tier
    или None, если дневной лимит исчерпан."""
    from config import WALL_TEXT_MAX_LEN, WALL_FREE_PER_DAY, WALL_PAID_STEPS, WALL_REVIEW_TOTAL
    text = text.strip()
    if not text or len(text) > WALL_TEXT_MAX_LEN:
        return None
    count = await count_wall_posts_today(user_id)
    # Ачивка «Стена» (писатель): каждый уровень даёт +1 к дневному лимиту.
    limit = WALL_REVIEW_TOTAL + await get_achievement_level(user_id, "writer")
    if count >= limit:
        return None
    cost = 0
    if count >= WALL_FREE_PER_DAY:
        paid_index = count - WALL_FREE_PER_DAY
        for quota, price in WALL_PAID_STEPS:
            if paid_index < quota:
                cost = price
                break
            paid_index -= quota
    had_nm = True
    if cost > 0:
        user = await get_user(user_id)
        had_nm = bool(user and user['nordmarks'] >= cost)
        if had_nm:
            await remove_nordmarks(user_id, cost, "wall", "Изречение на стене")
    if not had_nm:
        return {"post_id": None, "cost": cost, "tier": wall_post_tier(cost), "need_nm": True}
    conn = await get_db()
    cursor = await conn.execute(
        "INSERT INTO wall_posts (user_id, text, created_day, tier, cost) VALUES (?, ?, ?, ?, ?)",
        (user_id, text, _wall_today_key(), wall_post_tier(cost), cost)
    )
    await conn.commit()
    return {"post_id": cursor.lastrowid, "cost": cost, "tier": wall_post_tier(cost), "need_nm": False}


async def get_wall_posts(page: int = 0, page_size: int = 5) -> list:
    """Страница изречений (свежие сверху): id, text, author (user), cost, tier, created_at."""
    from config import WALL_PAGE_SIZE
    conn = await get_db()
    limit = page_size if page_size else WALL_PAGE_SIZE
    offset = page * limit
    cursor = await conn.execute(
        "SELECT w.*, u.username, u.callsign, u.first_name, u.last_name "
        "FROM wall_posts w LEFT JOIN users u ON u.user_id = w.user_id "
        "ORDER BY w.id DESC LIMIT ? OFFSET ?",
        (limit, offset)
    )
    rows = await cursor.fetchall()
    return [dict(r) for r in rows]


async def get_wall_post(post_id: int) -> dict | None:
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT w.*, u.username, u.callsign, u.first_name, u.last_name "
        "FROM wall_posts w LEFT JOIN users u ON u.user_id = w.user_id "
        "WHERE w.id = ?",
        (post_id,)
    )
    row = await cursor.fetchone()
    return dict(row) if row else None


async def count_wall_posts() -> int:
    conn = await get_db()
    cursor = await conn.execute("SELECT COUNT(*) AS cnt FROM wall_posts")
    row = await cursor.fetchone()
    return row['cnt'] if row else 0


async def delete_wall_post(post_id: int) -> dict | None:
    """Удалить изречение. Возвращает dict {author_id, refund} — возврат ⅓
    цены автору платного изречения (бесплатные — без возврата)."""
    post = await get_wall_post(post_id)
    if not post:
        return None
    await _delete_wall_rows(post_id)
    refund = post['cost'] // 3 if post['cost'] > 0 else 0
    if refund > 0:
        await add_nordmarks(post['user_id'], refund, "wall_refund", "Возврат за удалённое изречение (⅓)")
    return {"author_id": post['user_id'], "refund": refund, "cost": post['cost']}


async def _delete_wall_rows(post_id: int):
    conn = await get_db()
    await conn.execute("DELETE FROM wall_posts WHERE id = ?", (post_id,))
    await conn.commit()


# ============ АРХИВ СТЕНЫ ИЗРЕЧЕНИЙ ============

WALL_ARCHIVE_WEEK_SETTING_KEY = "wall_last_checked_week"

_WALL_MONTHS = {
    1: "Январь", 2: "Февраль", 3: "Март", 4: "Апрель", 5: "Май", 6: "Июнь",
    7: "Июль", 8: "Август", 9: "Сентябрь", 10: "Октябрь", 11: "Ноябрь", 12: "Декабрь",
}


def _wall_archive_title(start_day: str, end_day: str) -> str:
    """Заголовок записи архива стены — «неделя · месяц · год».

    Одна календарная неделя: «Неделя 38 · Сентябрь 2026». Несколько недель
    (стена копилась и не архивировалась): период по датам с диапазоном недель
    «02.09 — 20.09 2026 · Недели 36–38».
    """
    try:
        sd = datetime.strptime(start_day[:10], "%Y-%m-%d")
        ed = datetime.strptime(end_day[:10], "%Y-%m-%d")
    except (TypeError, ValueError):
        return f"Архив {start_day} — {end_day}"
    sy, sw, _ = sd.isocalendar()
    ey, ew, _ = ed.isocalendar()
    if sy == ey and sw == ew:
        return f"Неделя {sw} · {_WALL_MONTHS.get(ed.month, ed.month)} {ed.year}"
    if sy == ey:
        weeks = f"Недели {sw}" + (f"–{ew}" if ew != sw else "")
        return f"{sd:%d.%m} — {ed:%d.%m} {ed.year} · {weeks}"
    return f"{sd:%d.%m.%Y} — {ed:%d.%m.%Y}"


async def _all_wall_posts() -> list:
    """Все изречения на стене (свежие сверху) с авторами — как get_wall_posts.

    Период архива считается по created_day (сутки по МСК), у старых записей
    пустой — запасёмся и created_at.
    """
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT w.*, u.username, u.callsign, u.first_name, u.last_name "
        "FROM wall_posts w LEFT JOIN users u ON u.user_id = w.user_id "
        "ORDER BY w.id DESC"
    )
    return await cursor.fetchall()


async def add_wall_archive(title: str, period_start: str, period_end: str,
                           post_count: int) -> int:
    conn = await get_db()
    cursor = await conn.execute(
        "INSERT INTO wall_archives (title, period_start, period_end, post_count) "
        "VALUES (?, ?, ?, ?)",
        (title, period_start, period_end, post_count)
    )
    await conn.commit()
    return cursor.lastrowid


async def _copy_wall_posts_to_archive(archive_id: int, posts: list):
    conn = await get_db()
    rows = [
        (archive_id, p['id'], p['user_id'], p['text'], p['created_at'],
         (p.get('created_day') or ''), p.get('cost') or 0, p.get('tier') or 0)
        for p in posts
    ]
    if rows:
        await conn.executemany(
            "INSERT INTO wall_archive_posts "
            "(archive_id, post_id, user_id, text, created_at, created_day, cost, tier) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            rows
        )
    await conn.commit()


async def clear_wall_posts() -> int:
    """Очистить стену после архивации. Возвращает число удалённых записей."""
    conn = await get_db()
    cursor = await conn.execute("DELETE FROM wall_posts")
    await conn.commit()
    return cursor.rowcount


async def count_wall_archives() -> int:
    conn = await get_db()
    cursor = await conn.execute("SELECT COUNT(*) AS n FROM wall_archives")
    row = await cursor.fetchone()
    return row['n'] if row else 0


async def get_wall_archives(page: int = 0, page_size: int = 8) -> list:
    """Записи архива (новые сверху): id, title, период, число изречений."""
    conn = await get_db()
    offset = max(0, page) * page_size
    cursor = await conn.execute(
        "SELECT id, title, period_start, period_end, post_count, archived_at "
        "FROM wall_archives ORDER BY id DESC LIMIT ? OFFSET ?",
        (page_size, offset)
    )
    return await cursor.fetchall()


async def get_wall_archive(archive_id: int) -> dict | None:
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT id, title, period_start, period_end, post_count, archived_at "
        "FROM wall_archives WHERE id = ?",
        (archive_id,)
    )
    return await cursor.fetchone()


async def count_wall_archive_posts(archive_id: int) -> int:
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT COUNT(*) AS n FROM wall_archive_posts WHERE archive_id = ?",
        (archive_id,)
    )
    row = await cursor.fetchone()
    return row['n'] if row else 0


async def get_wall_archive_posts(archive_id: int, page: int = 0,
                                 page_size: int = 5) -> list:
    """Страница изречений внутри записи архива (свежие сверху) — как на стене."""
    conn = await get_db()
    offset = max(0, page) * page_size
    cursor = await conn.execute(
        "SELECT p.*, u.username, u.callsign, u.first_name, u.last_name "
        "FROM wall_archive_posts p LEFT JOIN users u ON u.user_id = p.user_id "
        "WHERE p.archive_id = ? ORDER BY p.post_id DESC LIMIT ? OFFSET ?",
        (archive_id, page_size, offset)
    )
    return await cursor.fetchall()


async def maybe_archive_wall_weekly():
    """Еженедельная проверка стены (пн 10:00 МСК, вызывается из суточного цикла).

    Раз в календарную неделю (ключ в settings, смена недели — триггер): если
    изречений на стене больше одной страницы (WALL_PAGE_SIZE) — собрать всё в
    архив с периодом от первой до последней записи и очистить стену. Если
    меньше или ровно страница — стену не трогаем, следующая проверка через
    неделю: период архива тогда покроет несколько недель одним периодом.

    Возвращает None, если проверка на этой неделе уже была; dict с результатом
    иначе: {"archived": bool, "count": int, "archive_id": int | None}.
    """
    from datetime import datetime
    from utils.helpers import MOSCOW_TZ
    from config import WALL_PAGE_SIZE
    conn = await get_db()
    now = datetime.now(MOSCOW_TZ)
    year, week, _ = now.isocalendar()
    week_key = f"{year}-W{week:02d}"

    cursor = await conn.execute(
        "SELECT value FROM settings WHERE key = ?", (WALL_ARCHIVE_WEEK_SETTING_KEY,))
    row = await cursor.fetchone()
    if row and row['value'] == week_key:
        return None

    await conn.execute(
        "INSERT INTO settings (key, value) VALUES (?, ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
        (WALL_ARCHIVE_WEEK_SETTING_KEY, week_key))
    await conn.commit()

    total = await count_wall_posts()
    if total <= WALL_PAGE_SIZE:
        return {"archived": False, "count": total, "archive_id": None}

    posts = await _all_wall_posts()
    days = []
    for p in posts:
        d = (p.get('created_day') or '').strip()
        if not d:
            d = (p.get('created_at') or '')[:10]
        if d:
            days.append(d)
    period_start = min(days)
    period_end = max(days)
    title = _wall_archive_title(period_start, period_end)
    archive_id = await add_wall_archive(title, period_start, period_end, len(posts))
    await _copy_wall_posts_to_archive(archive_id, posts)
    cleared = await clear_wall_posts()
    return {"archived": True, "count": cleared, "archive_id": archive_id}


async def wall_author_name(user) -> str:
    """Имя автора изречения: позывной, @username, иначе реальное имя."""
    if not user:
        return "Неизвестный"
    from bot.handlers.profile import _pilot_name
    return _pilot_name(user)


def _report_day(date_expr: str) -> str:
    """Отчётные сутки по Нордхайму: от выплаты до выплаты (10:00 МСК → 10:00 МСК).

    created_at хранится в UTC. Сутки начинаются в 10:00 МСК, поэтому к времени
    отчёта прибавляется смещение «+3 часа минус 10 часов» = −7:00, и берётся
    дата. Отчёт, сданный в 04:00 МСК, попадает в ПРЕДЫДУЩИЕ сутки (те, что
    закрылись в 10:00) — он честно заработан ночью.
    """
    from config import REPORT_DAY_START_HOUR, REPORT_DAY_START_MINUTE
    offset_minutes = 3 * 60 - REPORT_DAY_START_HOUR * 60 - REPORT_DAY_START_MINUTE
    sign = "+" if offset_minutes >= 0 else "-"
    return (f"date({date_expr}, '{sign}{abs(offset_minutes)} minutes')")


def report_day_value_of(created_at: str) -> str:
    """Отчётные сутки 'YYYY-MM-DD' для created_at (UTC) — ровно то же правило, что у
    SQL _report_day. Нужна вне SQL: например, для похвалы (день самого отчёта) и
    для отображения. None, если дата не разобралась."""
    from config import REPORT_DAY_START_HOUR, REPORT_DAY_START_MINUTE
    try:
        dt = datetime.strptime(str(created_at)[:19], "%Y-%m-%d %H:%M:%S")
    except (ValueError, TypeError):
        return None
    offset_minutes = 3 * 60 - REPORT_DAY_START_HOUR * 60 - REPORT_DAY_START_MINUTE
    return (dt + timedelta(minutes=offset_minutes)).strftime("%Y-%m-%d")


def today_report_day() -> str:
    """Текущие отчётные сутки 'YYYY-MM-DD' — то же, что SQL _TODAY_MSK, но в Python.

    Нужно для правила «одобрил отчёт за прошлые сутки после 10:00 → плати сразу»:
    отчёт из более ранних суток, чем сегодняшние, утренний цикл уже пропустил.
    """
    return report_day_value_of(datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S"))


def _utc_now_str() -> str:
    """Текущее время UTC строкой, как created_at: 'YYYY-MM-DD HH:MM:SS'."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")


def _today_msk() -> str:
    """Текущие отчётные сутки 'YYYY-MM-DD' — ЕДИНЫЙ источник «сейчас» для денег.

    Раньше здесь стоял готовый SQL-фрагмент date('now', '-420 minutes'), а рядом
    жил его Python-двойник today_report_day(). Две реализации «сейчас» — это
    риск: на такой разъезд попадает решение «платить сразу или в 10:00», то есть
    деньги. Теперь эталон один (Python), а в SQL уходит строкой-параметром.
    """
    return today_report_day()


# Готовая SQL-строка «текущие сутки». Оставлена только для случаев, где запрос
# НЕ принимает параметры; везде, где решаются деньги или доступ, используй
# _today_msk() как '?'-параметр.
_TODAY_MSK = _report_day("'now'")


def report_day_bounds() -> tuple:
    """Границы текущих отчётных суток как datetime в МСК: (начало, конец).

    Начало — ближайший прошедший 10:00 МСК, конец — следующий. Отчёты внутри
    этого окна оплачиваются вместе в 10:00.
    """
    from config import REPORT_DAY_START_HOUR, REPORT_DAY_START_MINUTE
    msk = timezone(timedelta(hours=3))
    now = datetime.now(msk)
    start = now.replace(hour=REPORT_DAY_START_HOUR, minute=REPORT_DAY_START_MINUTE,
                        second=0, microsecond=0)
    if now < start:
        start -= timedelta(days=1)
    return start, start + timedelta(days=1)


def report_day_label_for(day: str) -> str:
    """Заголовок отчётных СУТОК конкретного отчёта по его дню 'YYYY-MM-DD'.

    Нужно там, где показывают сутки конкретного отчёта (карточка на проверке,
    «принять», «поправить цифры»): у отчёта, сданного до 10:00 МСК, сутки
    ПРЕДЫДУЩИЕ, и надпись про текущие сутки вводила в заблуждение — админ видел
    «30.09 — 01.10» для отчёта за 29-е число. Метка берётся из дня самого
    отчёта, поэтому совпадает с решением об оплате в approve_report.
    """
    from config import REPORT_DAY_START_HOUR, REPORT_DAY_START_MINUTE
    try:
        d = datetime.strptime(str(day)[:10], "%Y-%m-%d")
    except (ValueError, TypeError):
        return report_day_label()
    start = d.replace(hour=REPORT_DAY_START_HOUR, minute=REPORT_DAY_START_MINUTE)
    end = start + timedelta(days=1)
    fmt = "%d.%m %H:%M"
    return f"{start.strftime(fmt)} — {end.strftime(fmt)}"


def shift_report_day(day: str, delta_days: int) -> str:
    """Сдвинуть день отчётных суток 'YYYY-MM-DD' на N суток."""
    try:
        d = datetime.strptime(str(day)[:10], "%Y-%m-%d")
    except (ValueError, TypeError):
        return day
    return (d + timedelta(days=delta_days)).strftime("%Y-%m-%d")


def report_day_label(offset_days: int = 0) -> str:
    """Заголовок ТЕКУЩИХ отчётных суток (со сдвигом): «28.09 10:00 — 29.09 10:00»."""
    return report_day_label_for(shift_report_day(today_report_day(), offset_days))


def created_at_msk(created_at: str) -> str:
    """Время сдачи отчёта по МСК для интерфейса: «30.09 08:40».

    created_at в базе — UTC (SQLite CURRENT_TIMESTAMP), поэтому без пересчёта
    админ видел сдачу в 05:40 вместо 08:40.
    """
    try:
        dt = datetime.strptime(str(created_at)[:19], "%Y-%m-%d %H:%M:%S")
    except (ValueError, TypeError):
        return "—"
    msk = timezone(timedelta(hours=3))
    return dt.replace(tzinfo=timezone.utc).astimezone(msk).strftime("%d.%m %H:%M")


async def _report_base_total(conn, user_id: int, exclude_id: int = None):
    """Сколько пилот накопил в ПРОШЛЫХ отчётных сутках — максимум поля «всего».

    В оплате это поле больше не участвует: «всего» — это остаток очков пилота в
    регионе, а не обязательный счётчик (очки могут уйти на оборону, регион может
    смениться). Функция оставлена для статистики и справки.

    Отклонённые отчёты в базу не идут: иначе отклонённая завышенная заявка
    вводила бы в заблуждение при разборе.
    """
    sql = ("SELECT MAX(total_troops) AS base FROM reports "
           "WHERE user_id = ? AND status != 'rejected' AND total_troops IS NOT NULL "
           f"AND {_report_day('created_at')} < ?")
    params = [user_id, _today_msk()]
    if exclude_id:
        sql += " AND id != ?"
        params.append(exclude_id)
    row = await (await conn.execute(sql, tuple(params))).fetchone()
    return row['base'] if row else None


def _report_cycle_day_of(created_at: str) -> str:
    """Отчётные сутки ('YYYY-MM-DD') конкретного отчёта по его created_at (UTC).

    Нужна, когда отчёт одобряют в следующие сутки: лимит считается по суткам САМОГО
    отчёта, а не по текущим. Должна совпадать с report_day_value_of: раньше метка
    UTC трактовалась как МСК, и отчёты, сданные ночью/утром (до границы в МСК),
    получали НЕВЕРНЫЕ сутки именно там, где лимит решает судьбу выплаты.
    """
    return report_day_value_of(created_at)


async def _report_assigned_today(conn, user_id: int, exclude_id: int = None,
                                 cycle_day: str = None) -> int:
    """Сумма заявок «за сутки» по всем не-отклонённым отчётам суток.

    ⚠️ Это СПРАВОЧНАЯ величина, а не сумма к выплате: несколько отчётов за сутки
    больше не складываются (см. report_payout_context — платит последний).
    Нужна для показа в админке и в форме отчёта.
    """
    if cycle_day:
        day_sql = "?"
        params = [user_id, cycle_day]
    else:
        day_sql = "?"
        params = [user_id, _today_msk()]
    sql = ("SELECT COALESCE(SUM(COALESCE(credited_troops, troops_reported)), 0) AS s FROM reports "
           "WHERE user_id = ? AND status != 'rejected' "
           f"AND {_report_day('created_at')} = {day_sql}")
    if exclude_id:
        sql += " AND id != ?"
        params.append(exclude_id)
    row = await (await conn.execute(sql, tuple(params))).fetchone()
    return row['s'] if row else 0


async def _last_report_id_of_day(conn, user_id: int, cycle_day: str = None):
    """id ПОСЛЕДНЕГО не-отклонённого отчёта суток — тот, чьё «за сутки» и платится.

    Сортировка (created_at, id) — та же, что у региональной статистики, чтобы
    «последний отчёт» понимался везде одинаково. Отклонённые не считаются: если
    последний отчёт отклонили, последним становится предыдущий.
    """
    row = await (await conn.execute(
        "SELECT id FROM reports WHERE user_id = ? AND status != 'rejected' "
        f"AND {_report_day('created_at')} = ? "
        "ORDER BY created_at DESC, id DESC LIMIT 1",
        (user_id, cycle_day or _today_msk()))).fetchone()
    return row['id'] if row else None


async def _report_paid_today(conn, user_id: int, cycle_day: str = None,
                             exclude_id: int = None) -> int:
    """Сколько УЖЕ реально выплачено за эти сутки (отчёты с paid = 1).

    Нужно, чтобы при смене «последнего» отчёта (например, его отклонили и
    последним стал предыдущий) не выплатить за сутки дважды.

    Статус здесь ВАЖЕН: фильтра status != 'rejected' быть не должно. Отчёт, который
    уже оплатили, а потом отклонили, всё равно принёс пилоту деньги — забыв его в
    подсчёте, мы бы выплатили предыдущему отчёту сверху.

    Fallback на troops_reported — не формальность: у выплаченных отчётов, созданных
    ДО v0.22.0, credited_troops бывает NULL, и сумма по ним вышла бы нулевой, то
    есть «уже выплачено» обнулилось и сутки можно было бы заплатить сверху. У
    погашенных отчётов credited_troops = 0 (не NULL), поэтому fallback им не мешает.
    """
    sql = ("SELECT COALESCE(SUM(COALESCE(credited_troops, troops_reported, 0)), 0) AS s "
           "FROM reports WHERE user_id = ? AND paid = 1 "
           f"AND {_report_day('created_at')} = ?")
    params = [user_id, cycle_day or _today_msk()]
    if exclude_id:
        sql += " AND id != ?"
        params.append(exclude_id)
    row = await (await conn.execute(sql, tuple(params))).fetchone()
    return row['s'] if row else 0


async def report_day_credited_total(user_id: int, exclude_id: int = None, day: str = None) -> int:
    """Сколько начислено за отчётные сутки — берём ПОСЛЕДНИЙ одобренный отчёт.

    Раньше здесь была сумма по всем одобренным отчётам суток, но с v0.22.0 платится
    не сумма, а «за сутки» из последнего отчёта (суточное — снимок). Похвала в общий
    чат обязана считаться от того же числа, что и выплата, иначе пилот, сдавший три
    отчёта, получал бы публичную похвалу за тройной фарм, которого ему не платили.

    Висящие (pending) отчёты не считаются: похвала приходит только за принятые.
    Порядок тот же, что у выплаты, — (created_at, id).

    day — конкретные отчётные сутки 'YYYY-MM-DD'. По умолчанию — текущие. День САМОГО
    отчёта нужен, когда отчёт одобряют на следующих сутках: иначе очка пилота за вчера
    не попадут в «сегодня», и похвала не уйдёт.
    """
    conn = await get_db()
    params = [user_id, day if day is not None else _today_msk()]
    sql = ("SELECT COALESCE(credited_troops, troops_reported, 0) AS s "
           "FROM reports WHERE user_id = ? AND status = 'approved' "
           f"AND {_report_day('created_at')} = ?")
    if exclude_id:
        sql += " AND id != ?"
        params.append(exclude_id)
    sql += " ORDER BY created_at DESC, id DESC LIMIT 1"
    row = await (await conn.execute(sql, tuple(params))).fetchone()
    return row['s'] if row else 0


async def get_report_notify_tier(user_id: int, day: str = None) -> int:
    """Максимальный уровень похвалы, уже отправленный за отчётные сутки (0 — не было).

    day — сутки 'YYYY-MM-DD' (по умолчанию текущие).
    """
    conn = await get_db()
    row = await (await conn.execute(
        "SELECT tier FROM report_notify_tiers WHERE user_id = ? AND day = ?",
        (user_id, day if day is not None else _today_msk())
    )).fetchone()
    return row['tier'] if row else 0


async def bump_report_notify_tier(user_id: int, tier: int, day: str = None) -> int:
    """Запомнить отправленный уровень похвалы за сутки. Возвращает уровень после записи.

    Уровень только растёт: повторное оповещение того же уровня за сутки невозможно,
    но переход на следующий (например, 160 → 350 за день) проходит.

    day — сутки 'YYYY-MM-DD' (по умолчанию текущие).
    """
    conn = await get_db()
    await conn.execute(
        "INSERT INTO report_notify_tiers (user_id, day, tier) VALUES (?, ?, ?) "
        "ON CONFLICT(user_id, day) DO UPDATE SET tier = MAX(tier, excluded.tier), "
        "updated_at = CURRENT_TIMESTAMP",
        (user_id, day if day is not None else _today_msk(), tier)
    )
    await conn.commit()
    return await get_report_notify_tier(user_id, day=day)


async def report_payout_context(user_id: int, daily_claim: int, total_claim: int = 0,
                                exclude_id: int = None, cycle_day: str = None) -> dict:
    """Расчёт суммы к оплате за отчёт: платим ЗА СУТКИ, в которые пилот сдал отчёт.

    Правило: к оплате идёт заявка «за сутки» (суточный фарм), и только она. Поле
    «всего» в оплате НЕ участвует — это остаток очков пилота в регионе, а не
    обязательный счётчик.

    НЕСКОЛЬКО ОТЧЁТОВ ЗА СУТКИ НЕ СУММИРУЮТСЯ (правило владельца 2026-10-03).
    Суточное — это снимок, а не приход: за сутки оно копится с нуля до своего
    максимума, и каждый следующий отчёт показывает БОЛЬШЕЕ значение, заменяя
    предыдущее. Платится поэтому «за сутки» из ПОСЛЕДНЕГО отчёта суток, а не
    сумма заявок. Иначе пилот, сдавший три отчёта за день, получил бы тройную
    выплату за один и тот же суточный фарм.

    Из этого следует важное для выплат:
      • отчёт, который НЕ последний в своих сутках, платит 0 (superseded) — но
        он остаётся в истории и считается статистикой;
      • потолок report_daily_pay_cap (по умолчанию 4000) теперь ограничивает
        ОДИН итоговый снимок, а не сумму за сутки;
      • за сутки платят один раз: из снимка вычитается уже выплаченное за эти сутки
        (already_paid, см. ниже), результат не опускается ниже нуля.

    cycle_day — конкретные отчётные сутки 'YYYY-MM-DD' вместо текущих. Нужен при
    одобрении отчёта из прошлых суток: и «последний отчёт», и уже выплаченное
    считаются по тем суткам, в которых отчёт был сдан.

    Возвращает: payable (к оплате), claim (заявка), assigned_today (справочно, сумма
    заявок суток), cap, capped_by_limit, room_today, superseded, is_last,
    already_paid, total_claim (справочно), base (справочно), base_known,
    prev_day_total, day_label.
    """
    conn = await get_db()
    day = cycle_day or today_report_day()
    assigned = await _report_assigned_today(conn, user_id, exclude_id, day)
    claim = max(0, daily_claim or 0)

    cap = await get_report_daily_pay_cap()
    # 0 — без ограниления.
    cap = cap if (cap or 0) > 0 else None

    # Платит только последний отчёт суток.
    #   exclude_id is None → это предпросмотр НОВОЙ заявки (форма отчёта): новая
    #     заявка по определению последняя, платится она.
    #   exclude_id задан → это уже существующий отчёт (одобрение/правка): он
    #     последний, если в сутках нет более свежих не-отклонённых отчётов.
    if exclude_id is None:
        is_last = True
    else:
        last_id = await _last_report_id_of_day(conn, user_id, day)
        is_last = last_id is None or last_id == exclude_id

    already_paid = await _report_paid_today(conn, user_id, day, exclude_id)

    if not is_last:
        # Не последний отчёт суток: платить нечего, его заявку уже перекрыл
        # более свежий снимок.
        payable = 0
    else:
        payable = min(claim, cap) if cap is not None else claim
        # За сутки платят ОДИН раз: из снимка вычитается всё, что по этим суткам уже
        # выплачено, и результат не опускается ниже нуля. Без вычитания сутки
        # переплачивались бы: снимок 50 оплачен в 10:00, пилот сдал отчёт на 900 —
        # и к уже выданным 50 прибавилось бы ещё 900.
        # Ноль означает и «последний отчёт отклонили, заплатили предыдущий»: деньги
        # за сутки уже у пилота, повторная выплата была бы двойной.
        payable = max(0, payable - already_paid)

    return {
        "payable": max(0, payable),
        "claim": claim,
        "total_claim": max(0, total_claim or 0),
        "assigned_today": assigned,
        "cap": cap,
        "capped_by_limit": cap is not None and claim > cap,
        "room_today": None if cap is None else max(0, cap - max(assigned, already_paid)),
        "superseded": not is_last,
        "is_last": is_last,
        "already_paid": already_paid,
        "base": await _report_base_total(conn, user_id, exclude_id),
        "base_known": True,
        "prev_day_total": await report_prev_day_total(user_id),
        "cycle_day": day,
        "day_label": report_day_label_for(cycle_day) if cycle_day else report_day_label(),
    }


async def report_prev_day_total(user_id: int) -> int:
    """Сколько пилот сдал за ПРОШЛЫЕ отчётные сутки (снимок, не сумма заявок).

    Подставляется в форму отчёта, чтобы пилот видел, с чем сравнивать сегодняшний
    фарм, и не путал накопленное «всего» с суточным заработком.

    С v0.22.0 берётся ПОСЛЕДНИЙ не-отклонённый отчёт прошлых суток, а не сумма
    заявок: суточное — снимок (см. report_payout_context), и сравнивать сегодняшний
    снимок с вчерашней суммой нескольких отчётов бессмысленно — она никогда бы не
    совпала с оплатой. Порядок тот же, что у выплаты, — (created_at, id).
    """
    conn = await get_db()
    row = await (await conn.execute(
        "SELECT COALESCE(credited_troops, troops_reported, 0) AS s "
        "FROM reports WHERE user_id = ? AND status != 'rejected' "
        f"AND {_report_day('created_at')} = date(?, '-1 day') "
        "ORDER BY created_at DESC, id DESC LIMIT 1",
        (user_id, _today_msk())
    )).fetchone()
    return row['s'] if row else 0


async def correct_report_numbers(report_id: int, troops_reported: int, total_troops: int,
                                 corrected_by: int = None) -> dict:
    """Исправить цифры отчёта: «за сутки» и «всего» (для супер-админа).

    Пилоты часто путают поля (пишут «всё накопленное» в «за сутки»), и такая заявка
    искажает статистику. Здесь заявка заменяется на проверенную, а credited_troops
    ПЕРЕСЧИТЫВАЕТСЯ по правилу report_payout_context — как при обычной сдаче, поэтому
    оплата остаётся в пределах суточного лимита.

    Править можно только отчёты в статусе pending: одобренные и выплаченные не трогаем.
    Возвращает контекст оплаты после правки (claim/payable/assigned_today) либо
    {'error': ...}.

    Счёт идёт по суткам САМОГО отчёта (по его created_at): висящий отчёт за прошлые
    сутки не должен показывать лимит и «уже засчитано» сегодняшнего дня.
    """
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT user_id, troops_reported, total_troops, status, created_at FROM reports WHERE id = ?",
        (report_id,)
    )
    row = await cursor.fetchone()
    if not row:
        return {"error": "Отчёт не найден."}
    if row['status'] != 'pending':
        return {"error": f"Отчёт #{report_id} уже не в очереди "
                         f"(статус: {row['status']}) — править нельзя."}

    ctx = await report_payout_context(row['user_id'], troops_reported, total_troops,
                                      exclude_id=report_id,
                                      cycle_day=_report_cycle_day_of(row['created_at']))
    await conn.execute(
        "UPDATE reports SET troops_reported = ?, total_troops = ?, credited_troops = ? "
        "WHERE id = ?",
        (troops_reported, total_troops, ctx["payable"], report_id)
    )
    await conn.commit()
    ctx['old_daily'] = row['troops_reported']
    ctx['old_total'] = row['total_troops']
    return ctx


async def add_report(user_id: int, screenshot_file_id: str, troops_reported: int, total_troops: int = 0, region: str = ""):
    """Добавить отчёт. Возвращает (report_id, credited_troops).

    troops_reported — заявка «за сутки», total_troops — заявка «всего»,
    credited_troops — сумма к оплате (см. report_payout_context).

    Регион нормализуется здесь, а не в хендлере: колонка TEXT, а региональная
    статистика группирует по ней (`GROUP BY region`), поэтому «07» и «7» стали бы
    двумя разными регионами и силы пилота разъехались бы между ними. add_report —
    единственная точка записи в reports, поэтому гарантия тут одна и не обходится.
    """
    region_text = str(region or "").strip()
    if region_text.isdigit():
        region = str(int(region_text))
    ctx = await report_payout_context(user_id, troops_reported, total_troops)
    conn = await get_db()
    cursor = await conn.execute(
        "INSERT INTO reports (user_id, screenshot_file_id, troops_reported, total_troops, region, credited_troops) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (user_id, screenshot_file_id, troops_reported, total_troops, region, ctx["payable"])
    )
    await conn.commit()
    return cursor.lastrowid, ctx["payable"]


async def approve_report(report_id: int, reviewed_by: int, troops: int = None,
                         reviewer_name: str = None):
    """Одобрить отчёт и выдать баф «Активный пилот» на следующие сутки, если за сутки
    отчёта набрано ACTIVE_PILOT_MIN_TROOPS очков (см. grant_active_buff)."""
    result = await _approve_report_core(report_id, reviewed_by, troops, reviewer_name)
    if result:
        conn = await get_db()
        cur = await conn.execute("SELECT user_id, created_at FROM reports WHERE id = ?", (report_id,))
        row = await cur.fetchone()
        if row:
            await grant_active_buff(row['user_id'], _report_cycle_day_of(row['created_at']))
    return result


async def _approve_report_core(report_id: int, reviewed_by: int, troops: int = None,
                               reviewer_name: str = None):
    """Одобрить отчёт. Возвращает сумму к начислению (войск) или False, если отчёт не найден.

    Сумма к начислению = «за сутки» из ПОСЛЕДНЕГО по времени отчёта отчётных суток,
    в пределах суточного лимита (правило report_payout_context). Более ранние отчёты
    суток выплату не получают: суточное копится от нуля до максимума и каждый следующий
    отчёт его ЗАМЕНЯЕТ, а не складывается с предыдущими. Если последний отчёт ещё не
    одобрен, выплата суток ждёт его — платить не за тот снимок нельзя.

    Сумма ПЕРЕСЧИТЫВАЕТСЯ в момент одобрения, а не берётся из credited_troops: пока
    отчёт висел, пилот мог сдать ещё отчёты за эти сутки. Пересчёт гарантирует, что
    лимит не превысится.

    Лимит берётся по суткам САМОГО отчёта, а не по текущим: отчёт, сданный вчера и
    одобренный сегодня, считается по вчерашнему лимиту — иначе сегодняшние отчёты
    пилота урезали бы вчерашний фарм.

    Переданный troops может только УМЕНЬШИТЬ сумму (частичное одобрение админом),
    но не увеличить её выше заявки.

    МОМЕНТ ОПЛАТЫ (v0.18.6, правило владельца): отчёт за сутки, чей «расчётный»
    10:00 ещё НЕ наступил (отчёт текущих суток), оплачивается раз в сутки в 10:00 МСК
    функцией payout_reports(). А вот отчёт, одобренный ПОСЛЕ того, как его 10:00 уже
    прошло (это всегда отчёт из прошлых суток: утренний цикл его пропустил), а заняться
    им некому до завтра — платится СРАЗУ при одобрении, чтобы пилот не ждал почти
    сутки уже заработанного. Мгновенная оплата идёт через _apply_report_payout, той же
    формулой, что и суточная: войска + опыт 1:1, нордмарки за вычетом налога в казну.
    """
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT user_id, troops_reported, created_at FROM reports WHERE id = ?", (report_id,)
    )
    row = await cursor.fetchone()
    if not row:
        # Не 0, а тоже число: вызывающий код трактует результат как сумму к оплате, а
        # False == 0 в Python — раньше пилот получал «К оплате 0: суточный лимит уже
        # выбран» вместо «отчёт не найден». Отчёт мог исчезнуть только гонкой с БД, но
        # врать о причине нельзя.
        logger.warning("approve_report: отчёт %s не найден", report_id)
        return 0

    # Имя проверяющего фиксируем снимком: в карточке отчёта пилот видит имя в боте,
    # а не Telegram ID. reviewed_by = 0 — автоодобрение, имени нет.
    if reviewer_name is None and reviewed_by:
        reviewer_name = await get_user_display_name(reviewed_by) or None
    reviewed_at = _utc_now_str()

    # Лимит считаем по суткам САМОГО отчёта: одобрение часто приходит на следующие
    # сутки, и по текущим суткам лимит уже съеден другими отчётами пилота.
    ctx = await report_payout_context(row['user_id'], row['troops_reported'],
                                      exclude_id=report_id,
                                      cycle_day=_report_cycle_day_of(row['created_at']))
    amount = ctx["payable"]
    if troops is not None:
        amount = min(amount, max(0, troops))

    # Правило «одобрил после расчётных 10:00 → плати сразу». Условие: отчёт за
    # сутки РАНЬШЕ текущих — ровно тогда его 10:00 уже прошло. Одобрение и «захват»
    # (paid=1) делаем в ОДНОМ запросе (WHERE status='pending'): суточный цикл видит
    # только approved+paid=0, поэтому гонки «оплатили дважды» быть не может.
    report_day = report_day_value_of(row['created_at'])
    if report_day is not None and report_day < today_report_day():
        cur = await conn.execute(
            "UPDATE reports SET status = 'approved', reviewed_by = ?, reviewed_by_name = ?, "
            "reviewed_at = ?, credited_troops = ?, paid = 1 "
            "WHERE id = ? AND status = 'pending'",
            (reviewed_by, reviewer_name, reviewed_at, amount, report_id)
        )
        claimed = cur.rowcount
        if claimed:
            if ctx["superseded"]:
                # Отчёт перекрыт более свежим снимком: денег не приносит. Но paid=1
                # ему НЕ ставим — если тот, кто его перекрыл, потом отклонит, этот
                # отчёт снова станет последним, и его пересчитает
                # _reopen_report_day() (см. reject_report).
                await conn.execute(
                    "UPDATE reports SET paid = 0 WHERE id = ?", (report_id,))
            else:
                await _apply_report_payout(conn, row['user_id'], [report_id], amount)
                # Более ранние отчёты тех же суток выплату не получают: она уже учтена
                # по последнему отчёту. Помечаем оплаченными, чтобы суточный цикл их
                # потом не подхватил и не выплатил повторно.
                await _suppress_superseded(conn, row['user_id'], report_id,
                                           cycle_day=report_day, credited=0)
        await conn.commit()
        return amount if claimed else 0

    cur = await conn.execute(
        "UPDATE reports SET status = 'approved', reviewed_by = ?, reviewed_by_name = ?, "
        "reviewed_at = ?, credited_troops = ?, paid = 0 "
        "WHERE id = ? AND status = 'pending'",
        (reviewed_by, reviewer_name, reviewed_at, amount, report_id)
    )
    await conn.commit()
    return amount if cur.rowcount else 0


async def _suppress_superseded(conn, user_id: int, winner_id: int,
                               cycle_day: str = None, credited: int = 0) -> int:
    """Погасить более ранние ОДОБРЕННЫЕ отчёты тех же суток, что и winner_id.

    Они не приносят денег: их заявку «за сутки» перекрыл более свежий снимок
    (см. report_payout_context). Ставим paid=1 и credited_troops=credited, чтобы
    суточный цикл их больше не видел и не выплатил повторно. Возвращает число
    погашенных отчётов.

    Только status='approved' — и это важно: PENDING нельзя гасить. Отчёт, который
    ещё не рассмотрен, не может быть «перекрыт снимком» в смысле выплаты, и его
    credited_troops = 0 пережил бы отклонение того, кто его перекрывал: сутки
    остались бы с принятым отчётом и нулевой выплатой.
    """
    cur = await conn.execute(
        "UPDATE reports SET paid = 1, credited_troops = ? "
        f"WHERE user_id = ? AND status = 'approved' AND id != ? AND paid = 0 "
        f"AND {_report_day('created_at')} = ?",
        (credited, user_id, winner_id, cycle_day or _today_msk())
    )
    return cur.rowcount or 0


async def _apply_report_payout(conn, user_id: int, report_ids: list, troops_total: int) -> dict:
    """Начислить пилоту оплату за уже «захваченные» отчёты (одна функция для суточного
    цикла и мгновенной оплаты при одобрении).

    report_ids считаются ПРИНАДЛЕЖАЩИМИ этому циклу выплаты: вызывающий обязан
    пометить их paid=1 до/внутри вызова и не звать функцию дважды для одного отчёта.
    Возвращает итог для уведомления (как у payout_reports) либо None при troops_total
    <= 0 (ничего начислять). НЕ делает conn.commit() — вызывающий завершает сделку.
    """
    placeholders = ", ".join("?" * len(report_ids))
    if troops_total <= 0:
        await conn.execute(f"UPDATE reports SET paid = 1 WHERE id IN ({placeholders})", report_ids)
        return None
    # Ставка индивидуальная: у пилота с медалью налог ниже (report_tax_percent_for).
    tax_percent = await report_tax_percent_for(user_id)
    tax = int(troops_total * tax_percent / 100)
    nordmarks = troops_total - tax
    # Войска = накопленный опыт (звание). xp_balance = тратимый опыт, 1:1 с фармом
    # и без налога: налог платится только с выплачиваемых нордмарок.
    await conn.execute(
        "UPDATE users SET troops = troops + ?, xp_balance = COALESCE(xp_balance, 0) + ? "
        "WHERE user_id = ?",
        (troops_total, troops_total, user_id)
    )
    await conn.execute("UPDATE users SET nordmarks = nordmarks + ? WHERE user_id = ?", (nordmarks, user_id))
    await conn.execute(
        "INSERT INTO transactions (to_user, amount, tx_type, description) VALUES (?, ?, ?, ?)",
        (user_id, nordmarks, "report",
         f"Оплата по отчётам (шт: {len(report_ids)}, за вычетом налога)")
    )
    await conn.execute("UPDATE treasury SET balance = balance + ? WHERE id = 1", (tax,))
    if tax > 0:
        await conn.execute(
            "INSERT INTO transactions (to_user, amount, tx_type, description) VALUES (?, ?, ?, ?)",
            (TREASURY_ID, tax, "treasury", f"Налог {tax_percent}% с отчётов")
        )
    await conn.execute(f"UPDATE reports SET paid = 1 WHERE id IN ({placeholders})", report_ids)
    cur = await conn.execute(
        "SELECT troops, nordmarks, promoted_rank, COALESCE(xp_balance, 0) AS xp_balance "
        "FROM users WHERE user_id = ?", (user_id,)
    )
    u = await cur.fetchone()
    if u:
        rank = get_effective_rank(u['troops'], u['promoted_rank'])
        await grant_all_rank_statuses(user_id, rank)
    return {
        'user_id': user_id,
        'troops': troops_total,
        'xp': troops_total,
        'xp_balance': u['xp_balance'] if u else troops_total,
        'nordmarks': nordmarks,
        'tax': tax,
        'count': len(report_ids),
        'total_troops': u['troops'] if u else troops_total,
        'total_nordmarks': u['nordmarks'] if u else nordmarks,
    }


async def grant_activity_xp(user_id: int, amount: int, light: bool = False,
                             senior_amount: int = None) -> dict:
    """Опыт за обычные активности: звание (troops) и xp_balance одновременно.

    Ограничения: суточный лимит ACTIVITY_XP_DAILY_CAP на все активности вместе
    (сутки — игровые, как у отчётов), потолок MAX_SELF_RANK_TROOPS (выше опыт
    за активности не растёт), туристам опыт не начисляется. С звания
    ACTIVITY_XP_LIGHT_CUTOFF_RANK лёгкие действия (light=True) опыт не дают, а
    действия с senior_amount получают эту (меньшую) сумму. Отчёты эти ограничения
    не касаются. Возвращает {'granted': N, 'limit_hit': bool}; limit_hit=True
    только первый раз за сутки, чтобы сообщение не повторялось.
    """
    from config import (ACTIVITY_XP_DAILY_CAP, MAX_SELF_RANK_TROOPS,
                        ACTIVITY_XP_LIGHT_CUTOFF_RANK, RANKS)
    empty = {'granted': 0, 'limit_hit': False}
    amount = int(amount or 0)
    if amount <= 0 or await user_is_tourist(user_id):
        return empty
    conn = await get_db()
    cur = await conn.execute("SELECT troops, promoted_rank FROM users WHERE user_id = ?", (user_id,))
    u = await cur.fetchone()
    if not u:
        return empty
    order = [name for name, _ in RANKS]
    current = get_effective_rank(u['troops'] or 0, u['promoted_rank'])
    senior = order.index(current) >= order.index(ACTIVITY_XP_LIGHT_CUTOFF_RANK)
    if light and senior:
        return empty
    if senior and senior_amount is not None:
        amount = int(senior_amount)
    day = today_report_day()
    cur = await conn.execute(
        "SELECT amount, limit_notified FROM activity_xp_daily WHERE user_id = ? AND day = ?",
        (user_id, day))
    d = await cur.fetchone()
    today_amount = d['amount'] if d else 0
    notified = bool(d['limit_notified']) if d else False

    granted = min(amount,
                  max(0, ACTIVITY_XP_DAILY_CAP - today_amount),
                  max(0, MAX_SELF_RANK_TROOPS - (u['troops'] or 0)))
    limit_hit = granted < amount
    if granted > 0:
        await conn.execute(
            "UPDATE users SET troops = troops + ?, xp_balance = COALESCE(xp_balance, 0) + ? "
            "WHERE user_id = ?", (granted, granted, user_id))
        await conn.execute(
            "INSERT INTO activity_xp_daily (user_id, day, amount) VALUES (?, ?, ?) "
            "ON CONFLICT(user_id, day) DO UPDATE SET amount = amount + excluded.amount",
            (user_id, day, granted))
        rank = get_effective_rank((u['troops'] or 0) + granted, u['promoted_rank'])
        await grant_all_rank_statuses(user_id, rank)

    show_limit = limit_hit and not notified
    if show_limit:
        await conn.execute(
            "INSERT INTO activity_xp_daily (user_id, day, amount, limit_notified) VALUES (?, ?, 0, 1) "
            "ON CONFLICT(user_id, day) DO UPDATE SET limit_notified = 1",
            (user_id, day))
    await conn.commit()
    return {'granted': granted, 'limit_hit': show_limit}


async def payout_reports() -> list:
    """Суточное начисление за одобренные отчёты — в 10:00 МСК, в начале новых суток.

    Платится НЕ сумма отчётов, а «за сутки» только из ПОСЛЕДНЕГО одобренного отчёта
    каждых отчётных суток пилота (правило владельца: суточное — это снимок, оно
    копится с нуля до максимума, и каждый следующий отчёт заменяет предыдущий).
    Поэтому группируем по (пилот, сутки), а не по одному пилоту: иначе три отчёта
    за одни сутки сложились бы в тройную выплату за один суточный фарм.

    Если последний отчёт суток ещё не одобрен (висят earlier-одобренные) — сутки
    не выплачиваются: ждём одобрения последнего, иначе заплатили бы не за тот снимок.

    К выплате берётся credited_troops последнего отчёта — это дельта, посчитанная при
    одобрении (заявка под капом минус уже выплаченное за сутки). Поэтому здесь НЕ
    вычитается уже выплаченное повторно: subtraction живёт в approve_report /
    report_payout_context, иначе сутки платились бы на выплаченное меньше.

      • войска (users.troops) — это накопленный опыт, по нему звание;
      • опыт (users.xp_balance) — тратимый, копится 1:1 с суточным фармом и НЕ облагается
        налогом: госналог берётся только с выплачиваемых денег;
      • нордмарки = войска за вычетом налога в казну.
    Помечает отчёты оплаченными. Возвращает итоги для уведомлений:
    [{'user_id', 'troops', 'xp', 'nordmarks', 'tax', 'count', 'total_troops', 'total_nordmarks'}]
    """
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT r.user_id, r.id AS report_id, r.created_at, "
        "COALESCE(r.credited_troops, r.troops_reported) AS troops, "
        f"{_report_day('r.created_at')} AS cycle_day "
        "FROM reports r WHERE r.status = 'approved' AND r.paid = 0"
    )
    rows = await cursor.fetchall()
    if not rows:
        return []

    # Кто сдавал отчёты в эти сутки — чтобы отличить «ещё не одобрен последний» от
    # «одобрены все». Не-отклонённые: отклонённый последний не блокирует выплату.
    by_day = {}
    for r in rows:
        by_day.setdefault((r['user_id'], r['cycle_day']), []).append(r)
    unapproved = {}
    for key in by_day:
        uid, day = key
        row = await (await conn.execute(
            "SELECT COUNT(*) AS c FROM reports WHERE user_id = ? AND status = 'pending' "
            f"AND {_report_day('created_at')} = ?",
            (uid, day))).fetchone()
        unapproved[key] = row['c'] if row else 0

    results = []
    for (uid, day), day_rows in by_day.items():
        if unapproved[(uid, day)]:
            continue  # последний ещё не одобрен — платить пока не за что
        # Последний = максимум по (created_at, id), тот же порядок, что в статистике.
        last = max(day_rows, key=lambda r: (r['created_at'], r['report_id']))
        # Сумма к выплате УЖЕ посчитана при одобрении и лежит в credited_troops:
        # approve_report записал туда дельту (заявка под капом минус уже выплаченное
        # за сутки). Вычитать already_paid здесь второй раз нельзя — получилось бы
        # двойное уменьшение (отчёт, одобренный после выплаты части суток, заплатил бы
        # заявку минус выплаченное минус выплаченное). Fallback на troops_reported —
        # для строк, созданных до v0.22.0, где credited_troops ещё NULL.
        amount = max(0, last['troops'] or 0)
        ids = [r['report_id'] for r in day_rows]
        cur = await conn.execute(
            f"UPDATE reports SET paid = 1 WHERE id IN ({', '.join('?' * len(ids))})", ids)
        claimed = cur.rowcount
        if amount > 0 and claimed:
            res = await _apply_report_payout(conn, uid, ids, amount)
            if res:
                results.append(res)
    await conn.commit()
    return results


async def _reopen_report_day(conn, user_id: int, cycle_day: str) -> dict:
    """Пересчитать нового последнего по суткам после отклонения отчёта.

    Зачем: у отчёта, который был последним, `credited_troops` = полная его доля, и он
    оплачен. Если его отклонить, последним становится предыдущий — а его
    `credited_troops` был посчитан, когда он ещё был superseded (0), и он помечен
    paid=1. Без этого пересчёта сутки просто не платились бы: отчёт принят, а деньги
    не выданы (проверено smoke_094/smoke_124).

    Пересчитываем по тем же правилам, что и одобрение: снимок под капом минус уже
    выплаченное за сутки, но не ниже нуля. Если сутки уже закрылись (их 10:00
    прошло) — платим сразу, иначе отчёт ждёт суточного цикла в 10:00.

    Молчим, если нового последнего нет, он не принят или уже оплачен: платить
    нечего, а пересчитывать чужое одобрение нельзя.
    """
    last_id = await _last_report_id_of_day(conn, user_id, cycle_day)
    if last_id is None:
        return {}
    row = await (await conn.execute(
        "SELECT troops_reported, status, paid FROM reports WHERE id = ?",
        (last_id,))).fetchone()
    if not row or row['status'] != 'approved' or row['paid']:
        return {}

    claim = max(0, row['troops_reported'] or 0)
    cap = await get_report_daily_pay_cap()
    cap = cap if (cap or 0) > 0 else None
    already = await _report_paid_today(conn, user_id, cycle_day, exclude_id=last_id)
    amount = max(0, (min(claim, cap) if cap is not None else claim) - already)
    instant = bool(cycle_day) and cycle_day < today_report_day()
    await conn.execute(
        f"UPDATE reports SET credited_troops = ?, paid = {1 if instant else 0} WHERE id = ?",
        (amount, last_id))
    if instant:
        await _apply_report_payout(conn, user_id, [last_id], amount)
        await _suppress_superseded(conn, user_id, last_id,
                                   cycle_day=cycle_day, credited=0)
    return {'report_id': last_id, 'amount': amount, 'instant': instant}


async def reject_report(report_id: int, reviewed_by: int, reason: str = None,
                        reviewer_name: str = None):
    """Отклонить отчёт.

    reason — причина отклонения: её видит пилот в карточке отчёта (обязательна
    в интерфейсе проверки, здесь не проверяется — бывают системные вызовы).
    reviewer_name — имя проверяющего на момент решения (снимок, не ID).
    """
    conn = await get_db()
    row = await (await conn.execute(
        "SELECT user_id, created_at FROM reports WHERE id = ?", (report_id,))).fetchone()
    if reviewer_name is None and reviewed_by:
        reviewer_name = await get_user_display_name(reviewed_by) or None
    reason = (reason or "").strip() or None
    await conn.execute(
        "UPDATE reports SET status = 'rejected', reviewed_by = ?, reviewed_by_name = ?, "
        "reviewed_at = ?, reject_reason = ? WHERE id = ?",
        (reviewed_by, reviewer_name, _utc_now_str(), reason, report_id)
    )
    await conn.commit()
    # Отклонение могло отдать сутки предыдущему отчёту — пересчитываем его долю.
    if row:
        await _reopen_report_day(conn, row['user_id'],
                                 _report_cycle_day_of(row['created_at']))
        await conn.commit()


async def get_pending_reports():
    conn = await get_db()
    # Второй ключ обязателен: у отчётов, сданных в одну секунду, created_at совпадает,
    # и без r.id SQLite возвращал их в произвольном порядке — «Следующий ▶️» в админке
    # показывал тот же отчёт снова (очередь «перемешивалась» между запросами).
    cursor = await conn.execute(
        """SELECT r.*, u.first_name, u.username, u.callsign FROM reports r
           JOIN users u ON r.user_id = u.user_id
           WHERE r.status = 'pending' ORDER BY r.created_at, r.id"""
    )
    return await cursor.fetchall()


async def get_approved_reports(limit: int = 20) -> list:
    """Последние принятые (approved) отчёты — для вкладки «Принятые отчёты»."""
    conn = await get_db()
    cursor = await conn.execute(
        """SELECT r.*, u.first_name, u.username, u.callsign FROM reports r
           JOIN users u ON r.user_id = u.user_id
           WHERE r.status = 'approved'
           ORDER BY r.created_at DESC, r.id DESC LIMIT ?""",
        (limit,)
    )
    return await cursor.fetchall()


async def count_approved_reports(unpaid_only: bool = False) -> int:
    """Сколько принятых отчётов (unpaid_only=True — среди них ещё не оплаченных)."""
    conn = await get_db()
    cur = await conn.execute(
        "SELECT COUNT(*) AS n FROM reports WHERE status = 'approved' "
        + ("AND paid = 0" if unpaid_only else ""))
    row = await cur.fetchone()
    return row['n'] if row else 0


async def get_rejected_reports_fresh(days: int = None) -> list:
    """Свежие (за последние N дней) отклонённые отчёты — вкладка админки «Отклонённые».

    Свежесть считаем по времени РЕШЕНИЯ (reviewed_at); у старых записей колонки нет —
    тогда по времени сдачи (created_at). Заодно подтягиваем автора (для карточки) и
    храним имя проверяющего (reviewed_by_name) — ID в интерфейс не показываем.
    """
    if not days:
        from config import REJECTED_REPORTS_FRESH_DAYS
        days = REJECTED_REPORTS_FRESH_DAYS
    conn = await get_db()
    cutoff = (datetime.now(timezone.utc)
              - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
    cur = await conn.execute(
        """SELECT r.*, u.first_name, u.username, u.callsign FROM reports r
           JOIN users u ON r.user_id = u.user_id
           WHERE r.status = 'rejected'
             AND COALESCE(r.reviewed_at, r.created_at) >= ?
           ORDER BY COALESCE(r.reviewed_at, r.created_at) DESC, r.id DESC""",
        (cutoff,))
    return await cur.fetchall()


async def count_rejected_reports_fresh(days: int = None) -> int:
    """Сколько отклонённых отчётов попадает в список «свежих» (за N дней)."""
    if not days:
        from config import REJECTED_REPORTS_FRESH_DAYS
        days = REJECTED_REPORTS_FRESH_DAYS
    conn = await get_db()
    cutoff = (datetime.now(timezone.utc)
              - timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
    row = await (await conn.execute(
        "SELECT COUNT(*) AS n FROM reports WHERE status = 'rejected' "
        "AND COALESCE(reviewed_at, created_at) >= ?", (cutoff,))).fetchone()
    return row['n'] if row else 0


async def delete_rejected_report(report_id: int) -> bool:
    """Удалить отклонённый отчёт навсегда (только супер-админ, только rejected).

    Принятые и висящие отчёты не трогаем: по ним считаются выплаты и статистика.
    Возвращает True, если запись действительно удалена.
    """
    conn = await get_db()
    cur = await conn.execute(
        "DELETE FROM reports WHERE id = ? AND status = 'rejected'", (report_id,))
    await conn.commit()
    return cur.rowcount > 0


async def get_user_reports(user_id: int):
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT * FROM reports WHERE user_id = ? ORDER BY created_at DESC",
        (user_id,)
    )
    return await cursor.fetchall()


async def count_reports_all() -> int:
    """Сколько отчётов сдано за всё время (счётчик архива Здания МВД)."""
    conn = await get_db()
    cur = await conn.execute("SELECT COUNT(*) AS n FROM reports")
    row = await cur.fetchone()
    return row['n'] if row else 0


async def get_reports_page(offset: int, limit: int) -> list:
    """Страница архива отчётов (Здание МВД): новые сверху, с автором.

    Как в get_pending_reports: второй ключ ORDER BY (r.id) обязателен —
    у отчётов в одну секунду created_at совпадает, и порядок «плавает».
    """
    conn = await get_db()
    cursor = await conn.execute(
        """SELECT r.*, u.first_name, u.username, u.callsign FROM reports r
           JOIN users u ON r.user_id = u.user_id
           ORDER BY r.created_at DESC, r.id DESC LIMIT ? OFFSET ?""",
        (limit, offset)
    )
    return await cursor.fetchall()


async def get_report_with_user(report_id: int):
    """Один отчёт с данными автора — карточка архива Здания МВД."""
    conn = await get_db()
    cursor = await conn.execute(
        """SELECT r.*, u.first_name, u.username, u.callsign FROM reports r
           JOIN users u ON r.user_id = u.user_id WHERE r.id = ?""",
        (report_id,)
    )
    return await cursor.fetchone()


async def get_report_neighbors(report_id: int):
    """Соседи отчёта в порядке архива (новые сверху): (prev_id, next_id).

    prev — более новый отчёт (выше в списке), next — более старый (ниже).
    Порядок тот же, что у get_reports_page (created_at DESC, id DESC), поэтому
    сравнение идёт по паре (created_at, id) — иначе отчёты одной секунды «плывут».
    """
    conn = await get_db()
    cur_prev = await conn.execute(
        """SELECT id FROM reports
           WHERE (created_at, id) > (SELECT created_at, id FROM reports WHERE id = ?)
           ORDER BY created_at ASC, id ASC LIMIT 1""",
        (report_id,)
    )
    prev_row = await cur_prev.fetchone()
    cur_next = await conn.execute(
        """SELECT id FROM reports
           WHERE (created_at, id) < (SELECT created_at, id FROM reports WHERE id = ?)
           ORDER BY created_at DESC, id DESC LIMIT 1""",
        (report_id,)
    )
    next_row = await cur_next.fetchone()
    return (prev_row['id'] if prev_row else None,
            next_row['id'] if next_row else None)



async def recompute_region_stats():
    """Пересчитывает статистику по регионам из одобренных отчётов.

    Раскладка строится по ПОСЛЕДНЕМУ одобренному отчёту каждого пилота: его регион и
    его поле «всего» (сколько очков у него накоплено). Поэтому показания пилотов
    складываются в сумму по региону, а переезд пилота сразу переносит и его силы, и
    его самого: старый регион теряет и войска, и пилота, новый — получает.

      • СИЛЫ (troops_total)  — сумма «всего» пилотов региона. Это остаток, а не поток
                                 за сутки, поэтому возраст отчёта не важен: накопленное
                                 не испаряется само, и силы не обнуляются, когда отчёт
                                 старше суток. Окна 24 часа тут НЕТ.
      • ПИЛОТЫ (pilots_count) — сколько пилотов сейчас стоят в регионе. Раньше
                                 считалось за окно 72 часа, из-за чего переехавший
                                 пилот учитывался в старом и новом регионах сразу, и
                                 сумма пилотов по регионам превышала число людей.
                                 Окна 72 часов тут тоже НЕТ.
    """
    conn = await get_db()
    await conn.execute("DELETE FROM region_stats")

    cur = await conn.execute("""
        SELECT region,
               COALESCE(SUM(stock), 0) AS troops,
               COUNT(*) AS pilots
        FROM (
            SELECT r.region, COALESCE(r.total_troops, 0) AS stock,
                   ROW_NUMBER() OVER (
                       PARTITION BY r.user_id
                       ORDER BY r.created_at DESC, r.id DESC
                   ) AS rn
            FROM reports r
            WHERE r.status = 'approved'
              AND r.region IS NOT NULL AND r.region != ''
        )
        WHERE rn = 1
        GROUP BY region
    """)
    regions = {}
    for row in await cur.fetchall():
        regions[row['region']] = (row['troops'], row['pilots'])

    for region, (troops, pilots) in regions.items():
        await conn.execute(
            "INSERT INTO region_stats (region, troops_total, pilots_count, computed_at) "
            "VALUES (?, ?, ?, datetime('now'))",
            (region, troops, pilots)
        )
    await conn.commit()
    return len(regions)


async def get_region_stats():
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT * FROM region_stats ORDER BY region"
    )
    return await cursor.fetchall()


async def get_users_for_rank_promotion():
    """Игроки, чьи войска достаточны для звания выше «Старший Лейтенант»
    и выше уже присвоенного админом (если оно есть). Пилот возвращается в список,
    когда дорастает до следующего звания, — повторное повышение возможно."""
    from config import RANKS, AUTO_RANK_NAMES
    auto_cap = next((req for name, req in RANKS if name == AUTO_RANK_NAMES[-1]), 0)
    rank_order = [name for name, _ in RANKS]
    result = []
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT user_id, first_name, username, troops, promoted_rank FROM users WHERE troops >= ?",
        (auto_cap,)
    )
    for row in await cursor.fetchall():
        next_rank = None
        for rank_name, required in RANKS:
            if rank_name in AUTO_RANK_NAMES:
                continue
            if row['troops'] >= required:
                next_rank = rank_name
            else:
                break
        assigned = row['promoted_rank']
        if next_rank and assigned in rank_order and \
                rank_order.index(assigned) >= rank_order.index(next_rank):
            continue
        if next_rank:
            result.append({
                "user_id": row['user_id'],
                "first_name": row['first_name'],
                "username": row['username'],
                "troops": row['troops'],
                "next_rank": next_rank,
            })
    return result


async def get_pilot_base_damage(user_id: int) -> tuple:
    """Базовый урон пилота в бою: (минимум, максимум) по его званию.

    Считается по званию (войска + админ-назначение), а не по выданным статусам:
    у Хранителя (sort_order 100) user_has_status_tag считает «есть» любой статус,
    поэтому по статусам он получил бы асий урон независимо от звания.

    Логика: берётся самый высокий статус из шкалы RANK_DAMAGE_TIERS, который
    положен званию не выше текущего. Турист (sort_order -10, ещё без звания)
    может совсем не нанести урона. Если звание неизвестно — PILOT_NO_WEAPON_DMG.
    """
    from config import (PILOT_NO_WEAPON_DMG, RANK_DAMAGE_TIERS, RANKS,
                        RANK_STATUS_TAGS)

    # Порядок тегов — от сильного к слабому (ace → … → recruit).
    tag_to_req = {}
    for rname, req in RANKS:
        tag = RANK_STATUS_TAGS.get(rname)
        if tag:
            tag_to_req[tag] = max(tag_to_req.get(tag, 0), req)
    tag_to_req["recruit"] = max(tag_to_req.get("recruit", 0),
                                RANKS[0][1])

    user = await get_user(user_id)
    if not user:
        return tuple(PILOT_NO_WEAPON_DMG)
    rank = get_effective_rank(user['troops'] or 0, user['promoted_rank'])
    rank_req = RANKS[0][1]
    for rname, req in RANKS:
        if rname == rank:
            rank_req = req
            break

    if await user_is_tourist(user_id):
        return tuple(RANK_DAMAGE_TIERS["tourist"])

    for tag, dmg in RANK_DAMAGE_TIERS.items():
        if tag == "tourist":
            continue
        req = tag_to_req.get(tag)
        if req is not None and req <= rank_req:
            return tuple(dmg)
    return tuple(PILOT_NO_WEAPON_DMG)


async def get_pilot_crit_chance(user_id: int) -> float:
    """Базовый шанс крита пилота по званию, в %.

    Считается ровно по той же логике и по той же шкале, что
    get_pilot_base_damage, только берёт RANK_CRIT_CHANCE. Это сделано
    специально одной функцией, а не «крил = урон / константа», чтобы
    пороги звания всегда совпадали: игрок, которому уже положен асий урон,
    автоматически получает и асий крит, а не что-то промежуточное.
    """
    from config import (PILOT_NO_WEAPON_DMG, RANKS, RANK_CRIT_CHANCE,
                        RANK_STATUS_TAGS)

    tag_to_req = {}
    for rname, req in RANKS:
        tag = RANK_STATUS_TAGS.get(rname)
        if tag:
            tag_to_req[tag] = max(tag_to_req.get(tag, 0), req)
    tag_to_req["recruit"] = max(tag_to_req.get("recruit", 0), RANKS[0][1])

    user = await get_user(user_id)
    if not user:
        return float(RANK_CRIT_CHANCE.get("recruit", 0.0))
    rank = get_effective_rank(user['troops'] or 0, user['promoted_rank'])
    rank_req = RANKS[0][1]
    for rname, req in RANKS:
        if rname == rank:
            rank_req = req
            break

    if await user_is_tourist(user_id):
        return float(RANK_CRIT_CHANCE.get("tourist", 0.0))

    for tag, chance in RANK_CRIT_CHANCE.items():
        if tag == "tourist":
            continue
        req = tag_to_req.get(tag)
        if req is not None and req <= rank_req:
            return float(chance)
    return 0.0


async def grant_status_for_rank(user_id: int, rank_name: str, granted_by: int = 0):
    """Выдать игроку статус, закреплённый за званием, если его ещё нет.

    Впервые выданный статус становится выбранным (активным), чтобы статус
    «появился» вместе со званием. Возвращает статус или None.
    """
    from config import RANK_STATUS_TAGS
    tag = RANK_STATUS_TAGS.get(rank_name)
    if not tag:
        return None
    if not await get_user(user_id):
        return None
    status = await get_status_by_tag(tag)
    if not status:
        return None
    if await user_has_status_tag(user_id, tag):
        return None
    await grant_status(user_id, status['id'], granted_by)
    await set_selected_status(user_id, status['id'])
    return status


async def grant_all_rank_statuses(user_id: int, rank_name: str, granted_by: int = 0) -> int:
    """Выдать статусы за текущее звание и все пройденные ступени (кумулятивно).

    Статус за звание закреплён только за частью шкалы (RANK_STATUS_TAGS); без
    кумулятивности игрок, перешагнувший закреплённую ступень (например Ефрейтор →
    «Пилот 2 класса») и остановившийся перед следующей закреплённой (Ст. Сержант),
    навсегда терял бы статус. Здесь выдаётся всё, что положено за текущее звание
    и ниже по шкале. Возвращает число впервые выданных статусов.
    """
    from config import RANKS, RANK_STATUS_TAGS
    rank_req = None
    for rname, req in RANKS:
        if rname == rank_name:
            rank_req = req
            break
    if rank_req is None:
        return 0
    granted = 0
    for rname, req in RANKS:
        if req > rank_req:
            break
        if RANK_STATUS_TAGS.get(rname):
            if await grant_status_for_rank(user_id, rname, granted_by):
                granted += 1
    return granted


async def ensure_rank_statuses_for_troops(user_id: int):
    """Выдать статус по текущему званию игрока (по войскам или админ-назначению)."""
    user = await get_user(user_id)
    if not user:
        return None
    rank = get_effective_rank(
        user['troops'],
        user['promoted_rank'] if 'promoted_rank' in user.keys() else None
    )
    return await grant_status_for_rank(user_id, rank)


async def backfill_rank_statuses():
    """Разово выдать статусы по текущим званиям всех пилотов (войска и админ-звания).

    Выдача кумулятивная: статусы за текущее звание и все пройденные ступени.
    Возвращает число игроков, которым выдано хотя бы по одному статусу.
    Идемпотентна.
    """
    conn = await get_db()
    cursor = await conn.execute("SELECT user_id, troops, promoted_rank FROM users")
    rows = await cursor.fetchall()
    granted = 0
    for row in rows:
        rank = get_effective_rank(row['troops'], row['promoted_rank'])
        if await grant_all_rank_statuses(row['user_id'], rank) > 0:
            granted += 1
    return granted


FINE_CHARGE_PERCENT = 10


async def _ensure_fines_table(conn):
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS fines (id INTEGER PRIMARY KEY AUTOINCREMENT, "
        "user_id INTEGER NOT NULL, amount_total INTEGER NOT NULL, amount_left INTEGER NOT NULL, "
        "reason TEXT NOT NULL, issued_by INTEGER, status TEXT NOT NULL DEFAULT 'active', "
        "created_at TEXT DEFAULT (datetime('now')), last_charge_day TEXT)")


def fine_charge_base(amount_total: int) -> int:
    """Суточное списание штрафа: 10% от исходной суммы (округление вверх, минимум 1)."""
    return max(1, -(-int(amount_total) * FINE_CHARGE_PERCENT // 100))


async def create_fine(user_id: int, amount: int, reason: str, issued_by: int) -> int:
    conn = await get_db()
    await _ensure_fines_table(conn)
    cur = await conn.execute(
        "INSERT INTO fines (user_id, amount_total, amount_left, reason, issued_by) VALUES (?, ?, ?, ?, ?)",
        (user_id, int(amount), int(amount), reason, issued_by))
    await conn.commit()
    return cur.lastrowid


async def get_active_fines(user_id: int) -> list:
    conn = await get_db()
    await _ensure_fines_table(conn)
    cur = await conn.execute(
        "SELECT * FROM fines WHERE user_id = ? AND status = 'active' ORDER BY id", (user_id,))
    return await cur.fetchall()


async def get_all_active_fines() -> list:
    conn = await get_db()
    await _ensure_fines_table(conn)
    cur = await conn.execute("SELECT * FROM fines WHERE status = 'active' ORDER BY id")
    return await cur.fetchall()


async def has_unpaid_fines(user_id: int) -> bool:
    return bool(await get_active_fines(user_id))


async def fines_block_text(user_id: int):
    """Текст отказа для должника (покупки, переводы, передача) или None, если всё можно."""
    if not await has_unpaid_fines(user_id):
        return None
    from utils.localization import t
    return t("fine.blocked")


async def pay_fine(user_id: int, fine_id: int, amount: int = None):
    """Оплата штрафа пилотом. amount=None — всё, что осталось. Возвращает (ok, сообщение, списано)."""
    conn = await get_db()
    await _ensure_fines_table(conn)
    cur = await conn.execute("SELECT * FROM fines WHERE id = ? AND user_id = ?", (fine_id, user_id))
    fine = await cur.fetchone()
    if not fine or fine["status"] != "active":
        return False, "not_found", 0
    user = await get_user(user_id)
    balance = int(user["nordmarks"] or 0) if user else 0
    left = int(fine["amount_left"])
    want = left if amount is None else min(int(amount), left)
    if want <= 0:
        return False, "nothing", 0
    if balance < want:
        return False, "no_money", 0
    taken = await remove_nordmarks(user_id, want, "fine", f"Оплата штрафа #{fine_id}: {fine['reason']}")
    new_left = left - taken
    status = "paid" if new_left <= 0 else "active"
    await conn.execute("UPDATE fines SET amount_left = ?, status = ? WHERE id = ?",
                       (new_left, status, fine_id))
    await conn.commit()
    return True, ("paid_full" if status == "paid" else "paid_part"), taken


async def cancel_fine(fine_id: int) -> bool:
    conn = await get_db()
    await _ensure_fines_table(conn)
    cur = await conn.execute(
        "UPDATE fines SET status = 'cancelled' WHERE id = ? AND status = 'active'", (fine_id,))
    await conn.commit()
    return cur.rowcount > 0


async def process_fines_daily(game_day: str) -> list:
    """Суточное списание по активным штрафам (один раз за игровые сутки).

    Списывается 10% от исходной суммы (не больше остатка). Если на счёте меньше
    полного суточного платежа — в этот день ничего не списывается, штраф ждёт.
    Возвращает события для уведомлений: dict(user_id, taken, left, closed, fine_id, reason).
    """
    conn = await get_db()
    await _ensure_fines_table(conn)
    cur = await conn.execute(
        "SELECT * FROM fines WHERE status = 'active' AND (last_charge_day IS NULL OR last_charge_day != ?) "
        "ORDER BY id", (game_day,))
    events = []
    for fine in await cur.fetchall():
        uid = fine["user_id"]
        base = fine_charge_base(fine["amount_total"])
        user = await get_user(uid)
        balance = int(user["nordmarks"] or 0) if user else 0
        if balance < base:
            continue
        due = min(base, int(fine["amount_left"]))
        taken = await remove_nordmarks(uid, due, "fine", f"Суточное списание по штрафу #{fine['id']}: {fine['reason']}")
        new_left = int(fine["amount_left"]) - taken
        closed = new_left <= 0
        await conn.execute(
            "UPDATE fines SET amount_left = ?, status = ?, last_charge_day = ? WHERE id = ?",
            (new_left, "paid" if closed else "active", game_day, fine["id"]))
        await conn.commit()
        events.append({"user_id": uid, "taken": taken, "left": new_left, "closed": closed,
                       "fine_id": fine["id"], "reason": fine["reason"]})
    return events


async def get_user_lang(user_id: int) -> str:
    """Язык интерфейса пилота: 'ru' или 'en' (по умолчанию русский)."""
    conn = await get_db()
    cur = await conn.execute("SELECT lang FROM users WHERE user_id = ?", (user_id,))
    row = await cur.fetchone()
    lang = (row["lang"] if row else None) or "ru"
    return lang if lang in ("ru", "en") else "ru"


async def set_user_lang(user_id: int, lang: str) -> None:
    if lang not in ("ru", "en"):
        raise ValueError(f"Неизвестный язык: {lang}")
    conn = await get_db()
    await conn.execute("UPDATE users SET lang = ? WHERE user_id = ?", (lang, user_id))
    await conn.commit()


async def promote_user_rank(user_id: int, rank_name: str, promoted_by: int):
    """Присвоить звание решением админа (порог войск не проверяется — свободное решение).

    Закреплённый за званием статус выдаётся автоматически.
    """
    conn = await get_db()
    await conn.execute(
        "UPDATE users SET promoted_rank = ? WHERE user_id = ?",
        (rank_name, user_id)
    )
    await conn.commit()
    from utils.permissions import log_action
    await log_action(promoted_by, 'promote_rank', user_id, f"rank={rank_name}")
    await grant_all_rank_statuses(user_id, rank_name, promoted_by)


async def add_building(name: str, description: str, price: int, category: str,
                       production_type: str = None, production_item_id: int = None,
                       production_time_hours: int = 24, requires_resources: int = 0,
                       photo_file_id: str = None):
    conn = await get_db()
    cursor = await conn.execute(
        """INSERT INTO buildings (name, description, photo_file_id, price, category,
           production_type, production_item_id, production_time_hours, requires_resources)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
        (name, description, photo_file_id, price, category, production_type,
         production_item_id, production_time_hours, requires_resources)
    )
    await conn.commit()
    return cursor.lastrowid


async def get_building(building_id: int):
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM buildings WHERE id = ?", (building_id,))
    return await cursor.fetchone()


async def get_all_buildings():
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM buildings")
    return await cursor.fetchall()


async def buy_building(user_id: int, building_id: int) -> tuple:
    building = await get_building(building_id)
    if not building:
        return False, "Здание не найдено"

    user = await get_user(user_id)
    if not user:
        return False, "Пользователь не найден"

    if user['nordmarks'] < building['price']:
        return False, f"Недостаточно средств. Нужно: {building['price']} НМ"

    conn = await get_db()
    existing = await conn.execute(
        "SELECT id FROM user_buildings WHERE user_id = ? AND building_id = ?",
        (user_id, building_id)
    )
    if await existing.fetchone():
        return False, "У тебя уже есть это здание"

    await remove_nordmarks(user_id, building['price'], "building_purchase", f"Покупка здания: {building['name']}")
    await conn.execute(
        "INSERT INTO user_buildings (user_id, building_id) VALUES (?, ?)",
        (user_id, building_id)
    )
    await conn.commit()
    return True, f"Ты купил здание: {building['name']}!"


async def get_user_buildings(user_id: int):
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT b.*, ub.level, ub.purchased_at FROM user_buildings ub
        JOIN buildings b ON ub.building_id = b.id
        WHERE ub.user_id = ?
    """, (user_id,))
    return await cursor.fetchall()


async def get_transactions_history(user_id: int, page: int = 0, per_page: int = 15):
    """История транзакций постранично (от новых к старым).

    Возвращает (rows, has_next): rows — пер_page записей c OFFSET page*per_page,
    has_next — есть ли следующая страница (запрошен лишний ряд).
    """
    conn = await get_db()
    off = max(0, int(page)) * per_page
    cursor = await conn.execute("""
        SELECT * FROM transactions
        WHERE from_user = ? OR to_user = ?
        ORDER BY created_at DESC, id DESC
        LIMIT ? OFFSET ?
    """, (user_id, user_id, per_page + 1, off))
    rows = await cursor.fetchall()
    has_next = len(rows) > per_page
    return rows[:per_page], has_next


def _citizens_sql(user_id_expr: str = "users.user_id") -> str:
    """Единый SQL-фрагмент «гражданство»: старший статус пилота (sort_order >= 1).

    Одно определение гражданства во всём коде: отсекает «Туриста» (-10) и игроков
    без статусов, но пропускает legacy-«Пилот» (2) и «Хранителя» (100). Используется
    и в списках штаба (get_all_users/get_unassigned_pilots/count_unassigned_pilots),
    и в citizen_user_ids() — списки и проверка в действии не разойдутся.
    """
    return f"""EXISTS (
        SELECT 1 FROM user_statuses us_c
        JOIN statuses s_c ON us_c.status_id = s_c.id
        WHERE us_c.user_id = {user_id_expr}
          AND s_c.sort_order = (
              SELECT MAX(s2.sort_order) FROM user_statuses us2
              JOIN statuses s2 ON us2.status_id = s2.id
              WHERE us2.user_id = us_c.user_id
          )
          AND s_c.sort_order >= 1
    )"""


async def get_all_users(citizens_only: bool = False):
    """Все пользователи; citizens_only=True — только гражданские (sort_order >= 1)."""
    conn = await get_db()
    sql = "SELECT user_id, username, first_name, last_name, wing, last_active FROM users"
    if citizens_only:
        sql += " WHERE " + _citizens_sql()
    cursor = await conn.execute(sql)
    return await cursor.fetchall()


async def add_resource_source(user_id: int, item_id: int, building_id: int = None, interval_days: int = 3):
    conn = await get_db()
    await conn.execute(
        "INSERT INTO resource_sources (user_id, item_id, building_id, interval_days) VALUES (?, ?, ?, ?)",
        (user_id, item_id, building_id, interval_days)
    )
    await conn.commit()


async def harvest_resources(user_id: int):
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT rs.*, i.name as item_name FROM resource_sources rs
        JOIN items i ON rs.item_id = i.id
        WHERE rs.user_id = ? AND (
            rs.last_harvest IS NULL
            OR datetime(rs.last_harvest, '+' || rs.interval_days || ' days') <= datetime('now')
        )
    """, (user_id,))
    sources = await cursor.fetchall()

    harvested = []
    for source in sources:
        await add_inventory_item(user_id, source['item_id'], 1)
        await conn.execute(
            "UPDATE resource_sources SET last_harvest = datetime('now') WHERE id = ?",
            (source['id'],)
        )
        harvested.append(source['item_name'])

    await conn.commit()
    return harvested


# ============ СТАТУСЫ ============

async def create_status(name: str, access_tag: str = None, description: str = None,
                        created_by: int = None, sort_order: int = 0):
    conn = await get_db()
    try:
        cursor = await conn.execute(
            "INSERT INTO statuses (name, access_tag, description, created_by, sort_order) VALUES (?, ?, ?, ?, ?)",
            (name, access_tag, description, created_by, sort_order)
        )
        await conn.commit()
        return True, cursor.lastrowid
    except Exception:
        return False, "Статус с таким названием уже существует"


async def ensure_base_statuses():
    """Создаёт базовые статусы иерархии, если их нет.

    Особые: Турист (гость, -10), Хранитель (доверенное лицо командования, 100).
    Карьера пилота: Рекрут (1) → Пилот 2 класса (2) → Пилот 1 класса (3) →
    Ветеран (5) → Мастер-пилот (6) → Ас (9).
    sort_order выставляются принудительно (синхронизирует старые БД).
    """
    base = [
        ("Турист", "tourist", "Гость Нордхайма. Права ограничены.", -10),
        ("Рекрут", "recruit", "Кандидат в пилоты. Живёт в общем кубрике. "
                              "Сдаёт отчёты, покупает, проходит обучение.", 1),
        ("Пилот 2 класса", "pilot2", "Базовый статус пилота ВВС Нордхайма.", 2),
        ("Пилот 1 класса", "pilot1", "Пилот, допущенный к задачам повышенной сложности.", 3),
        ("Ветеран", "veteran", "Ветеран боевых действий.", 5),
        ("Мастер-пилот", "master_pilot", "Мастер лётного дела и подземелий.", 6),
        ("Ас", "ace", "Ас ВВС Нордхайма.", 9),
        ("Хранитель", "keeper", "Доверенное лицо командования. Полный доступ.", 100),
        # Легионер (v0.21.0) — НЕ ступень карьеры, а отдельная роль: сортировка
        # в иерархии его НЕ поднимает, потому что настоящий кеп живёт во флаге
        # users.legioner (см. effective_access_top). sort_order = 5 (как у
        # Ветерана) нужен лишь затем, чтобы витрина и MAX(sort_order) вели себя
        # разумно, пока флаг выключен. В canonical dict его нет намеренно:
        # принудительная канонизация не должна была бы его перетирать.
        ("🦅 Легионер", "legioner", "Пилот с гражданством чужого государства. "
                                    "Обычная служба, но доступы не выше Ветерана "
                                    "и права голоса нет.", 5),
    ]
    conn = await get_db()
    for name, tag, desc, level in base:
        cursor = await conn.execute("SELECT id FROM statuses WHERE access_tag = ?", (tag,))
        if await cursor.fetchone():
            continue
        await create_status(name, tag, desc, sort_order=level)
        await conn.commit()

    # Принудительная канонизация уровней базовой иерархии (идиот-безопасно).
    canonical = {"tourist": -10, "recruit": 1, "pilot2": 2, "pilot1": 3,
                 "veteran": 5, "master_pilot": 6, "ace": 9, "keeper": 100}
    for tag, level in canonical.items():
        await conn.execute(
            "UPDATE statuses SET sort_order = ? WHERE access_tag = ?", (level, tag))
    await conn.commit()


async def ensure_base_status(user_id: int):
    """Базовый статус «Турист» для каждого нового игрока.

    Гражданство «Пилот» выдаёт суперадмин вручную после проверки.
    """
    conn = await get_db()
    cursor = await conn.execute("SELECT id FROM statuses WHERE access_tag = 'tourist'")
    row = await cursor.fetchone()
    if row:
        status_id = row['id']
    else:
        created, status_id = await create_status(
            "Турист", "tourist", "Гость Нордхайма. Права ограничены.",
            sort_order=-10)
        if not created:
            cursor = await conn.execute("SELECT id FROM statuses WHERE access_tag = 'tourist'")
            status_id = (await cursor.fetchone())['id']

    try:
        await conn.execute(
            "INSERT INTO user_statuses (user_id, status_id) VALUES (?, ?)",
            (user_id, status_id)
        )
        await conn.commit()
        await refresh_ap_max(user_id)
    except Exception:
        pass

    if not await get_selected_status(user_id):
        await set_selected_status(user_id, status_id)


async def delete_status(status_id: int):
    conn = await get_db()
    await conn.execute("DELETE FROM user_statuses WHERE status_id = ?", (status_id,))
    await conn.execute("DELETE FROM statuses WHERE id = ?", (status_id,))
    await conn.commit()


async def get_all_statuses():
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM statuses ORDER BY id")
    return await cursor.fetchall()


async def get_status(status_id: int):
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM statuses WHERE id = ?", (status_id,))
    return await cursor.fetchone()


async def get_status_by_tag(tag: str):
    if not tag:
        return None
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM statuses WHERE access_tag = ?", (tag,))
    return await cursor.fetchone()


async def grant_status(user_id: int, status_id: int, granted_by: int = None):
    conn = await get_db()
    try:
        await conn.execute(
            "INSERT INTO user_statuses (user_id, status_id, granted_by) VALUES (?, ?, ?)",
            (user_id, status_id, granted_by)
        )
        await conn.commit()
        await refresh_ap_max(user_id)
        return True, "Статус выдан"
    except Exception as e:
        error = str(e).lower()
        if "foreign key" in error:
            return False, "Игрок не найден — выдавать статус можно только зарегистрированным участникам (нужно /start)"
        return False, "У игрока уже есть этот статус"


async def revoke_status(user_id: int, status_id: int):
    conn = await get_db()
    await conn.execute(
        "DELETE FROM user_statuses WHERE user_id = ? AND status_id = ?",
        (user_id, status_id)
    )
    await conn.commit()
    await refresh_ap_max(user_id)


# ОД за статус карьеры: +10 к максимуму и к дневному порогу восстановления за каждую ступень.
CAREER_AP_STEP = {"pilot2": 1, "pilot1": 2, "veteran": 3, "master_pilot": 4, "ace": 5}
CAREER_AP_PER_STEP = 10


async def career_ap_bonus(user_id: int) -> int:
    """Бонус ОД за высшую ступень карьеры пилота (Турист, Хранитель, Легионер — без бонуса)."""
    rows = await get_user_statuses(user_id)
    step = max((CAREER_AP_STEP.get(r['access_tag'], 0) for r in rows), default=0)
    return step * CAREER_AP_PER_STEP


async def refresh_ap_max(user_id: int) -> int:
    """Пересчитывает users.ap_max = AP_MAX + бонус статуса. Возвращает бонус."""
    from config import AP_MAX
    bonus = await career_ap_bonus(user_id)
    conn = await get_db()
    await conn.execute("UPDATE users SET ap_max = ? WHERE user_id = ?", (AP_MAX + bonus, user_id))
    await conn.commit()
    return bonus


async def sync_career_ap_max() -> int:
    """Старт бота: пересчитывает ap_max всем пилотам (статусы могли выдаться до этой правки)."""
    conn = await get_db()
    ids = [r['user_id'] for r in await (await conn.execute("SELECT user_id FROM users")).fetchall()]
    for uid in ids:
        await refresh_ap_max(uid)
    return len(ids)


async def get_user_statuses(user_id: int):
    """Все статусы игрока + флаг выбранного."""
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT s.*, us.is_selected
        FROM user_statuses us
        JOIN statuses s ON us.status_id = s.id
        WHERE us.user_id = ?
        ORDER BY s.id
    """, (user_id,))
    return await cursor.fetchall()


async def visible_user_statuses(user_id: int) -> list:
    """Статусы, которые игрок может выбрать для показа. Статус «Турист» скрыт у тех,
    кто уже не турист (рекрут и выше): строка статуса могла остаться от регистрации."""
    rows = await get_user_statuses(user_id)
    if await user_is_tourist(user_id):
        return rows
    return [r for r in rows if r['access_tag'] != 'tourist']


async def get_selected_status(user_id: int):
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT s.* FROM user_statuses us
        JOIN statuses s ON us.status_id = s.id
        WHERE us.user_id = ? AND us.is_selected = 1
        LIMIT 1
    """, (user_id,))
    row = await cursor.fetchone()
    if row and row['access_tag'] == 'tourist' and not await user_is_tourist(user_id):
        cursor = await conn.execute("""
            SELECT s.* FROM user_statuses us
            JOIN statuses s ON us.status_id = s.id
            WHERE us.user_id = ? AND COALESCE(s.access_tag, '') != 'tourist'
            ORDER BY s.sort_order DESC, s.id DESC LIMIT 1
        """, (user_id,))
        row = await cursor.fetchone()
    return row


async def set_selected_status(user_id: int, status_id: int):
    conn = await get_db()
    await conn.execute("UPDATE user_statuses SET is_selected = 0 WHERE user_id = ?", (user_id,))
    await conn.execute(
        "UPDATE user_statuses SET is_selected = 1 WHERE user_id = ? AND status_id = ?",
        (user_id, status_id)
    )
    await conn.commit()
    return True


# Потолок доступа для легионера: «не выше Ветерана». Взят из config, а не
# зашит числом, чтобы каноническая иерархия осталась единственным источником
# истины (veteran = 5).
LEGIONER_ACCESS_TAG = "legioner"


def _legioner_access_sort_order() -> int:
    """sort_order, до которого ограничены доступы легионера."""
    from config import LEGIONER_ACCESS_CAP_ORDER

    return LEGIONER_ACCESS_CAP_ORDER


async def is_legioner(user_id: int) -> bool:
    """Помечен ли игрок как легионер (по флагу, а не по sort_order статуса)."""
    conn = await get_db()
    row = await (await conn.execute(
        "SELECT legioner FROM users WHERE user_id = ?", (user_id,))).fetchone()
    return bool(row and row['legioner'])


async def set_legioner(user_id: int, value: bool) -> bool:
    """Поставить/снять флаг легионера. True — включить, False — снять.

    Кепит права доступа и голосование. Строка статуса «🦅 Легионер» в
    user_statuses выдаётся отдельно (вариант А: кнопка в админ-карточке
    выдаёт и статус, и флаг), потому что именно статус игрок выбирает себе
    сам в профиле как отображаемый.
    """
    conn = await get_db()
    cur = await conn.execute(
        "UPDATE users SET legioner = ? WHERE user_id = ?",
        (1 if value else 0, user_id))
    await conn.commit()
    return cur.rowcount > 0


async def effective_access_top(user_id: int):
    """Верхняя ступень доступа игрока С УЧЁТОМ кепа легионера.

    Единая точка правды для всех гейтов: витрины магазина, покупки, локаций,
    КВП, профиля, жилья и НИИ. Легионеру доступы не выше Ветерана, поэтому
    возвращается константа, а не его реальный MAX(sort_order).

    None — у игрока вообще нет статусов.
    """
    conn = await get_db()
    row = await (await conn.execute("SELECT legioner FROM users WHERE user_id = ?",
                                    (user_id,))).fetchone()
    if row and row['legioner']:
        return _legioner_access_sort_order()
    row = await (await conn.execute("""
        SELECT MAX(s.sort_order) as top FROM user_statuses us
        JOIN statuses s ON us.status_id = s.id
        WHERE us.user_id = ?
    """, (user_id,))).fetchone()
    return row['top'] if row else None


# Доступ по рангу: открыт, если у игрока есть статус не слабее требуемого (sort_order >=)
async def user_has_status_tag(user_id: int, tag: str) -> bool:
    if not tag:
        return True
    conn = await get_db()
    # уровень (sort_order) требуемого тега
    cursor = await conn.execute(
        "SELECT sort_order FROM statuses WHERE access_tag = ?", (tag,))
    req = await cursor.fetchone()
    if not req:
        return False
    # самый сильный статус игрока, с кепом легионера
    top = await effective_access_top(user_id)
    if top is None:
        return False
    return top >= req['sort_order']


async def user_status_visibility_top(user_id: int):
    """Верхняя граница sort_order для видимости предметов магазина.

    Для мотивации и «неожиданности» новинок игрок видит товары своего статуса
    и одной следующей ступени иерархии (требуется статус не далее следующего),
    а предметы на две ступени выше и дальше — скрываются.

    Считается от effective_access_top(), поэтому легионер видит ровно витрину
    Ветерана: кеп ставится ДО расчёта «+1 ступень», иначе он сдвинул бы границу.

    Возвращает sort_order этого статуса-«витрины»; None — если у игрока нет
    статусов (видны только товары без требования).
    """
    top = await effective_access_top(user_id)
    if top is None:
        return None
    cursor = await get_db()
    cursor = await cursor.execute(
        "SELECT MIN(sort_order) AS nxt FROM statuses WHERE sort_order > ?", (top,))
    nxt = (await cursor.fetchone())['nxt']
    if nxt is None:
        return top  # у игрока максимальный статус — видна вся витрина
    return nxt


async def create_award(name: str, description: str = None, emoji: str = "🏅",
                       created_by: int = None, **bonuses):
    """Создать награду. Бонусы — kwargs: bonus_attack/defense/dodge/fishing/hp,
    bonus_crit (%, шанс крита), bonus_shop_discount (%, скидка в магазине),
    bonus_report_tax (п.п. налога)."""
    allowed = {"bonus_attack", "bonus_defense", "bonus_dodge", "bonus_fishing",
               "bonus_hp", "bonus_crit", "bonus_shop_discount", "bonus_report_tax",
               "reward_nm", "monthly_nm"}
    clean = {k: max(0, int(v or 0)) for k, v in bonuses.items() if k in allowed}
    cols = ["name", "description", "emoji", "created_by"] + list(clean)
    conn = await get_db()
    try:
        cursor = await conn.execute(
            f"INSERT INTO awards ({', '.join(cols)}) "
            f"VALUES ({', '.join('?' * len(cols))})",
            (name, description, emoji, created_by, *clean.values())
        )
        await conn.commit()
        return True, cursor.lastrowid
    except Exception:
        return False, "Награда с таким названием уже существует"


async def get_award_recipient_counts() -> dict:
    """Сколько разных пилотов получили каждую награду: {award_id: количество}."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT award_id, COUNT(DISTINCT user_id) AS c FROM user_awards GROUP BY award_id")
    return {int(r['award_id']): int(r['c']) for r in await cursor.fetchall()}


async def get_all_awards(include_achievements: bool = True) -> list:
    """Все награды. include_achievements=False — без строк-уровней достижений.

    Строки ачивок (awards с заполненным achievement_key) в обычных админ-списках
    наград лишние: их десятки, они раздувают вывод и путают с медалями.
    """
    conn = await get_db()
    if include_achievements:
        cursor = await conn.execute("SELECT * FROM awards ORDER BY id")
    else:
        cursor = await conn.execute(
            "SELECT * FROM awards WHERE achievement_key IS NULL ORDER BY id")
    return await cursor.fetchall()


async def get_achievement_awards() -> list:
    """Строки-уровни достижений (awards с achievement_key), по ачивке и уровню."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT * FROM awards WHERE achievement_key IS NOT NULL "
        "ORDER BY achievement_key, achievement_level")
    return await cursor.fetchall()


async def get_award(award_id: int):
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM awards WHERE id = ?", (award_id,))
    return await cursor.fetchone()


async def delete_award(award_id: int):
    conn = await get_db()
    await conn.execute("DELETE FROM user_awards WHERE award_id = ?", (award_id,))
    await conn.execute("DELETE FROM awards WHERE id = ?", (award_id,))
    await conn.commit()


async def update_award(award_id: int, **fields) -> bool:
    """Обновление награды: описание, картинка, процентные бонусы. None = очистить."""
    allowed = {"description", "image", "bonus_attack", "bonus_defense",
               "bonus_dodge", "bonus_fishing", "bonus_hp", "bonus_crit",
               "bonus_shop_discount", "bonus_report_tax",
               "reward_nm", "monthly_nm"}
    updates = {k: v for k, v in fields.items() if k in allowed}
    if not updates:
        return False
    conn = await get_db()
    sets = ", ".join(f"{k} = ?" for k in updates)
    await conn.execute(
        f"UPDATE awards SET {sets} WHERE id = ?",
        (*updates.values(), award_id)
    )
    await conn.commit()
    return True


AWARD_NAME_MAX = 60


async def award_rename_blocked_reason(award) -> str | None:
    """Почему награду нельзя переименовать (None — можно).

    Системные награды код находит по имени и пересоздаёт при старте, поэтому
    переименование породило бы дубль: уровни достижений и значки ВУСП/туриста.
    """
    if award is None:
        return "Награда не найдена."
    if award["achievement_key"]:
        return "Это награда за уровень достижения: её название задаёт система."
    if award["name"] in (KVP_BADGE_NAME, config.TOURIST_BOOKLET_AWARD):
        return "Системную награду нельзя переименовать: код находит её по названию."
    return None


async def rename_award(award_id: int, new_name: str) -> tuple:
    """Переименовать награду. Возвращает (True, None) или (False, причина)."""
    award = await get_award(award_id)
    reason = await award_rename_blocked_reason(award)
    if reason:
        return False, reason
    name = (new_name or "").strip()
    if not name:
        return False, "Название не может быть пустым."
    if len(name) > AWARD_NAME_MAX:
        return False, f"Название длиннее {AWARD_NAME_MAX} символов."
    conn = await get_db()
    taken = await (await conn.execute(
        "SELECT id FROM awards WHERE name = ? AND id != ?", (name, award_id))).fetchone()
    if taken:
        return False, "Награда с таким названием уже существует."
    await conn.execute("UPDATE awards SET name = ? WHERE id = ?", (name, award_id))
    await conn.commit()
    return True, None


async def get_award_bonus(user_id: int) -> dict:
    """Суммарные бонусы всех наград игрока (в %; hp — в единицах HP).

    shop_discount — суммарная скидка в магазине в % (потолок AWARD_MAX_SHOP_DISCOUNT),
    report_tax — суммарное снижение налога с отчёта в процентных пунктах.
    """
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT COALESCE(SUM(a.bonus_attack), 0) AS attack,
               COALESCE(SUM(a.bonus_defense), 0) AS defense,
               COALESCE(SUM(a.bonus_dodge), 0) AS dodge,
               COALESCE(SUM(a.bonus_fishing), 0) AS fishing,
               COALESCE(SUM(a.bonus_hp), 0) AS hp,
               COALESCE(SUM(a.bonus_shop_discount), 0) AS shop_discount,
               COALESCE(SUM(a.bonus_report_tax), 0) AS report_tax,
               COALESCE(SUM(a.bonus_crit), 0) AS crit
        FROM user_awards ua
        JOIN awards a ON ua.award_id = a.id
        WHERE ua.user_id = ?
    """, (user_id,))
    row = await cursor.fetchone()
    if not row:
        return {"attack": 0, "defense": 0, "dodge": 0, "fishing": 0, "hp": 0,
                "shop_discount": 0, "report_tax": 0, "crit": 0}
    return dict(row)


async def shop_price_for(user_id: int, price: int, category: str = None) -> int:
    """Цена товара для конкретного пилота с учётом скидок от медалей.

    ЕДИНСТВЕННОЕ место, где считается итоговая цена: и карточка товара, и
    списание НМ обязаны звать его, иначе покажут одну сумму, а снимут другую.
    Скидка медалей — в процентах, потолок AWARD_MAX_SHOP_DISCOUNT. Округление
    вниз, но не ниже 1 НМ: иначе копеечный товар становится бесплатным.

    category — категория товара: для «library_card» дополнительно применяется
    скидка достижения «Стена» (ticket_pct, доступна на 4-м уровне) поверх
    медальной, без общего потолка.

    Поверх всего применяется скидка от состояний (например, благословение
    Белого Волка Севера −3%), у неё отдельного потолка нет.
    """
    from config import AWARD_MAX_SHOP_DISCOUNT
    from utils.states import get_shop_discount_pct
    price = int(price or 0)
    if price <= 0:
        return max(0, price)
    # Скидка от состояний (благословение Белого Волка Севера) применяется поверх.

    def _with_state(value: int) -> int:
        if state_pct > 0:
            return max(1, value * (100 - state_pct) // 100)
        return value

    state_pct = await get_shop_discount_pct(user_id) if user_id else 0
    discount = (await get_award_bonus(user_id))['shop_discount']
    if category == "library_card":
        ticket = await get_achievement_bonus(user_id, "writer", "ticket_pct")
        if ticket > 0:
            discount += ticket
            # Медальную часть ограничивает общий потолок, часть от достижения — нет.
            medal_part = min(int(discount - ticket), AWARD_MAX_SHOP_DISCOUNT)
            price = max(1, price * (100 - medal_part) // 100)
            return _with_state(max(1, price * (100 - int(ticket)) // 100))
    if discount <= 0:
        return _with_state(price)
    discount = min(int(discount), AWARD_MAX_SHOP_DISCOUNT)
    return _with_state(max(1, price * (100 - discount) // 100))


async def report_tax_percent_for(user_id: int) -> int:
    """Ставка налога с отчёта для пилота: общая минус снижения от медалей.

    Снижение задано в процентных пунктах (медаль -5 при ставке 15% → 10%).
    Ниже AWARD_MIN_REPORT_TAX не опускаем — отчёт не должен стать бесплатным.
    """
    from config import AWARD_MIN_REPORT_TAX
    base = await get_report_tax_percent()
    reduction = (await get_award_bonus(user_id))['report_tax']
    if reduction <= 0:
        return base
    return max(AWARD_MIN_REPORT_TAX, base - int(reduction))


async def set_callsign(user_id: int, callsign: str):
    """Устанавливает игровой позывной пилота (показывается в карточке)."""
    conn = await get_db()
    await conn.execute("UPDATE users SET callsign = ? WHERE user_id = ?",
                       (callsign or None, user_id))
    await conn.commit()


async def set_callsign_free_used(user_id: int, used: int = 1):
    """Отмечает, что бесплатная смена/установка позывного использована (1 раз)."""
    conn = await get_db()
    await conn.execute("UPDATE users SET callsign_free_used = ? WHERE user_id = ?",
                       (1 if used else 0, user_id))
    await conn.commit()


async def get_callsign_free_used(user_id: int) -> bool:
    """Проверяет, использовалась ли бесплатная установка позывного."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT callsign_free_used FROM users WHERE user_id = ?",
        (user_id,))
    row = await cursor.fetchone()
    if not row:
        return False
    val = row['callsign_free_used'] if isinstance(row, dict) or hasattr(row, 'keys') else (row[0] if row else 0)
    try:
        return int(val or 0) == 1
    except (ValueError, TypeError):
        return False


async def set_wing(user_id: int, wing: str = None):
    """Устанавливает авиакрыло пилота ('1'/'2'/'3'); None — перевести в «Резерв».

    Пилот без формирования (или при снятии крыла) попадает в крыло 'reserve'
    (🪖 Резерв): командиры набирают себе пилотов именно оттуда.
    """
    conn = await get_db()
    await conn.execute("UPDATE users SET wing = ? WHERE user_id = ?",
                       (wing if wing else 'reserve', user_id))
    await conn.commit()


# ============ ФОРМИРОВАНИЯ ВВС (редактор в штабе) ============

async def load_wings_cache():
    """Перечитать формирования из БД в кэш utils.wings (метки штаба/профиля).

    Айос.также при старте (после init_db) и после каждого изменения.
    """
    from utils.wings import set_wings
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT key, num, abbr, name, callsign, emoji, sort_order "
        "FROM wings ORDER BY sort_order, key")
    set_wings(await cursor.fetchall())


async def get_wing_rows() -> list:
    """Все формирования (ключ + поля) в порядке сортировки."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT key, num, abbr, name, callsign, emoji, sort_order "
        "FROM wings ORDER BY sort_order, key")
    return await cursor.fetchall()


async def get_wing_row(key: str):
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT key, num, abbr, name, callsign, emoji, sort_order "
        "FROM wings WHERE key = ?", (key,))
    return await cursor.fetchone()


async def create_wing(num: str, abbr: str, name: str, callsign: str,
                      emoji: str, sort_order: int = None) -> tuple:
    """Создать новое формирование ВВС из штаба.

    Формат нового формирования по ТЗ: сначала ЧИСЛО, потом две ЗАГЛАВНЫЕ
    буквы — сокращение от полного названия (например «5 ИШ» → «Истребители
    Шторма»), затем позывной. Возвращает (ok, текст).
    """
    num = str(num or "").strip()
    abbr = str(abbr or "").strip().upper()
    name = str(name or "").strip()
    callsign = str(callsign or "").strip()
    emoji = str(emoji or "").strip()
    import re
    if not re.fullmatch(r"\d{1,3}", num):
        return False, "❌ Число формирования — это номер (например 5), а не текст."
    if not re.fullmatch(r"[А-ЯЁ]{2}", abbr):
        return False, ("❌ Аббревиатура — ровно ДВЕ ЗАГЛАВНЫЕ буквы, сокращение "
                       "полного названия (например ИШ → «Истребители Шторма»).")
    if not name:
        return False, "❌ Полное название формирования не может быть пустым."
    key = f"{int(num)} {abbr}"
    conn = await get_db()
    try:
        await conn.execute(
            "INSERT INTO wings (key, num, abbr, name, callsign, emoji, sort_order) "
            "VALUES (?, ?, ?, ?, ?, ?, ?)",
            (key, str(int(num)), abbr, name, callsign, emoji, sort_order or 999))
        await conn.commit()
    except Exception:
        return False, "❌ Такое формирование уже есть (тот же номер и аббревиатура)."
    await load_wings_cache()
    return True, f"✅ Создано формирование: {emoji or ''} {key} «{callsign or name}»".strip()


async def update_wing(key: str, name: str = None, callsign: str = None,
                      emoji: str = None) -> bool:
    """Переименовать формирование / сменить позывной / эмодзи (но не номер и аббревиатуру)."""
    conn = await get_db()
    sets, params = [], []
    if name is not None:
        sets.append("name = ?")
        params.append(str(name or "").strip())
    if callsign is not None:
        sets.append("callsign = ?")
        params.append(str(callsign or "").strip())
    if emoji is not None:
        sets.append("emoji = ?")
        params.append(str(emoji or "").strip())
    if not sets:
        return False
    params.append(key)
    await conn.execute(f"UPDATE wings SET {', '.join(sets)} WHERE key = ?", params)
    await conn.commit()
    await load_wings_cache()
    return True


async def delete_wing(key: str) -> tuple:
    """Удалить формирование. Занятое (состав/командир/заместитель) — нельзя."""
    conn = await get_db()
    members = await get_wing_members(key)
    if members:
        return False, "❌ В формировании есть пилоты — сначала переведи их."
    cmd = await (await conn.execute(
        "SELECT user_id FROM wing_commanders WHERE wing = ?", (key,))).fetchone()
    if cmd:
        return False, "❌ Сначала сними командира формирования."
    dep = await (await conn.execute(
        "SELECT user_id FROM wing_deputies WHERE wing = ?", (key,))).fetchone()
    if dep:
        return False, "❌ Сначала сними заместителя формирования."
    row = await get_wing_row(key)
    if not row:
        return False, "❌ Формирование не найдено."
    await conn.execute("DELETE FROM wings WHERE key = ?", (key,))
    await conn.commit()
    await load_wings_cache()
    return True, f"✅ Формирование «{row['num']} {row['abbr']}» удалено."


async def get_wing_members(wing: str = None) -> list:
    """Telegram-id пилотов конкретного крыла (wing='1'/'2'/'3').

    Если крыло не указано — все пилоты, состоящие в любом авиакрыле.
    """
    conn = await get_db()
    if wing:
        cursor = await conn.execute("SELECT user_id FROM users WHERE wing = ?", (wing,))
    else:
        cursor = await conn.execute(
            "SELECT user_id FROM users WHERE wing IS NOT NULL AND wing != ''"
        )
    return [row['user_id'] for row in await cursor.fetchall()]


async def get_wing_commander(wing: str):
    """Telegram-id командира конкретного крыла (wing='1'/'2'/'3') или None."""
    conn = await get_db()
    cursor = await conn.execute("SELECT user_id FROM wing_commanders WHERE wing = ?", (wing,))
    row = await cursor.fetchone()
    return row['user_id'] if row else None


async def get_wing_commanders() -> dict:
    """Словарь {крыло: telegram-id командира} по всем крыльям."""
    conn = await get_db()
    cursor = await conn.execute("SELECT wing, user_id FROM wing_commanders")
    return {row['wing']: row['user_id'] for row in await cursor.fetchall()}


async def get_wing_commander_by_user(user_id: int):
    """Ключ крыла ('1'/'2'/'3'), которым командует пилот, или None."""
    conn = await get_db()
    cursor = await conn.execute("SELECT wing FROM wing_commanders WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    return row['wing'] if row else None


async def set_wing_commander(wing: str, user_id: int = None):
    """Назначить командира крыла; user_id=None — снять (удалить запись)."""
    conn = await get_db()
    if user_id is None:
        await conn.execute("DELETE FROM wing_commanders WHERE wing = ?", (wing,))
    else:
        await conn.execute(
            "INSERT INTO wing_commanders (wing, user_id) VALUES (?, ?) "
            "ON CONFLICT(wing) DO UPDATE SET user_id = excluded.user_id",
            (wing, user_id)
        )
    await conn.commit()


async def get_wing_deputy(wing: str):
    """Telegram-id заместителя командира крыла или None."""
    conn = await get_db()
    cursor = await conn.execute("SELECT user_id FROM wing_deputies WHERE wing = ?", (wing,))
    row = await cursor.fetchone()
    return row['user_id'] if row else None


async def get_wing_deputies() -> dict:
    """Словарь {крыло: telegram-id заместителя} по всем крыльям."""
    conn = await get_db()
    cursor = await conn.execute("SELECT wing, user_id FROM wing_deputies")
    return {row['wing']: row['user_id'] for row in await cursor.fetchall()}


async def get_wing_deputy_by_user(user_id: int):
    """Ключ крыла ('1'/'2'/'3'), в которой пилот — заместитель, или None."""
    conn = await get_db()
    cursor = await conn.execute("SELECT wing FROM wing_deputies WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    return row['wing'] if row else None


async def set_wing_deputy(wing: str, user_id: int = None):
    """Назначить заместителя командира крыла; user_id=None — снять.

    Пилот не может быть заместителем двух крыльев сразу: прежняя запись снимается.
    """
    conn = await get_db()
    if user_id is None:
        await conn.execute("DELETE FROM wing_deputies WHERE wing = ?", (wing,))
    else:
        await conn.execute("DELETE FROM wing_deputies WHERE user_id = ?", (user_id,))
        await conn.execute(
            "INSERT INTO wing_deputies (wing, user_id) VALUES (?, ?) "
            "ON CONFLICT(wing) DO UPDATE SET user_id = excluded.user_id",
            (wing, user_id)
        )
    await conn.commit()


async def get_wing_staff_wing(user_id: int):
    """Крыло, в котором пилот — командир или заместитель (командир важнее), иначе None."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT wing, 'commander' AS role FROM wing_commanders WHERE user_id = ? "
        "UNION ALL "
        "SELECT wing, 'deputy' AS role FROM wing_deputies WHERE user_id = ?",
        (user_id, user_id)
    )
    row = await cursor.fetchone()
    return row['wing'] if row else None


async def get_wing_staff_role(user_id: int) -> str:
    """'commander' / 'deputy' / '' — должность пилота в крыле."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT 'commander' AS role FROM wing_commanders WHERE user_id = ? "
        "UNION ALL "
        "SELECT 'deputy' AS role FROM wing_deputies WHERE user_id = ? LIMIT 1",
        (user_id, user_id)
    )
    row = await cursor.fetchone()
    return row['role'] if row else ''


async def count_unassigned_pilots(citizens_only: bool = False) -> int:
    """Сколько пилотов ещё не в составе ни одного крыла — их можно взять в состав."""
    conn = await get_db()
    sql = ("SELECT COUNT(*) AS n FROM users "
           "WHERE (wing IS NULL OR wing = '' OR wing = 'none')")
    if citizens_only:
        sql += " AND " + _citizens_sql()
    cursor = await conn.execute(sql)
    row = await cursor.fetchone()
    return row['n'] if row else 0


async def get_unassigned_pilots(limit: int = None, offset: int = 0,
                                citizens_only: bool = False) -> list:
    """Пилоты в Резерве (wing='reserve') — их командир может принять в крыло.

    Старые NULL/'' трактуем как Резерв тоже (переходный период до миграции).
    """
    conn = await get_db()
    sql = ("SELECT user_id, username, first_name, last_name, wing, last_active FROM users "
           "WHERE (wing IS NULL OR wing = '' OR wing = 'none' OR wing = 'reserve')")
    if citizens_only:
        sql += " AND " + _citizens_sql()
    sql += " ORDER BY user_id"
    params = []
    if limit is not None:
        sql += " LIMIT ? OFFSET ?"
        params = [limit, offset]
    cursor = await conn.execute(sql, tuple(params))
    return await cursor.fetchall()


def is_reserve_wing(wing) -> bool:
    """Крыло/пул Резерва: старые NULL/''/'none' и CURRENT 'reserve'."""
    return wing in (None, "", "none", "reserve")


def is_stale_reserve_pilot(user, now=None) -> bool:
    """Пилот Резерва, не заходивший в бота дольше RESERVE_STALE_DAYS.

    users.last_active = 0/NULL/отсутствует → никогда не было активности:
    такой пилот тоже помечается. Вне Резерва метка не ставится.
    """
    if user is None:
        return False
    keys = user.keys() if hasattr(user, "keys") else ()
    wing = user["wing"] if "wing" in keys else None
    if not is_reserve_wing(wing):
        return False
    try:
        last = float(user["last_active"] if "last_active" in keys else 0)
    except (TypeError, ValueError):
        last = 0.0
    if last <= 0:
        return True
    moment = time.time() if now is None else now
    return moment - last > config.RESERVE_STALE_DAYS * 86400


async def get_wing_member_rows(wing: str, limit: int = None, offset: int = 0) -> list:
    """Пилоты крыла (для «убрать из состава» и выбора заместителя).

    Помимо идентификационных полей возвращает и troops (накопленные войска
    пилота) — пригодилось в «Составе формирования».
    """
    conn = await get_db()
    sql = ("SELECT user_id, username, first_name, last_name, wing, troops FROM users "
           "WHERE wing = ? ORDER BY user_id")
    params = [wing]
    if limit is not None:
        sql += " LIMIT ? OFFSET ?"
        params += [limit, offset]
    cursor = await conn.execute(sql, tuple(params))
    return await cursor.fetchall()


async def count_wing_members(wing: str) -> int:
    conn = await get_db()
    cursor = await conn.execute("SELECT COUNT(*) AS n FROM users WHERE wing = ?", (wing,))
    row = await cursor.fetchone()
    return row['n'] if row else 0


async def wing_members_report_farms(wing: str) -> list:
    """Пилоты крыла (строй-строки users) + их фарм за сутки: 'prev_farm' и 'today_farm'.

    Фарм берётся из последнего ПРИНЯТОГО отчёта за конкретные отчётные сутки
    (10:00 МСК → 10:00 МСК) — ровно как считается выплата (report_day_credited_total,
    с v0.22.0 это последний снимок, а не сумма отчётов). Текущие сутки показывают
    только уже одобренное — отчёт, висящий на проверке, в цифру не идёт. Нужно
    командирам крыльев: видят, кто реально фармит, а кто нет, без пересчёта по
    одному пилоту.

    Дополнительно каждый пилот несёт 'region' — регион из его ПОСЛЕДНЕГО принятого
    отчёта (как в recompute_region_stats, старшинство по created_at, затем id) и
    'troops' — накопленный объём войск из users.
    """
    conn = await get_db()
    today = today_report_day()
    prev_day = report_day_value_of(
        (datetime.now(timezone.utc) - timedelta(days=1)).strftime("%Y-%m-%d %H:%M:%S")
    )
    day_expr = _report_day('created_at')
    # Снимок, а не сумма: rn = 1 оставляет последний принятый отчёт каждых суток.
    # Раньше здесь стоял SUM(...) GROUP BY user_id, day — командир видел сумму всех
    # отчётов пилота за сутки, то есть цифру, которой никогда не выплачивалось.
    cursor = await conn.execute(f"""
        SELECT user_id, day, farm FROM (
            SELECT user_id, {day_expr} AS day,
                   COALESCE(credited_troops, troops_reported, 0) AS farm,
                   ROW_NUMBER() OVER (
                       PARTITION BY user_id, {day_expr}
                       ORDER BY created_at DESC, id DESC
                   ) AS rn
            FROM reports
            WHERE status = 'approved'
        )
        WHERE rn = 1
          AND day IN (?, ?)
          AND user_id IN (SELECT user_id FROM users WHERE wing = ?)
    """, (prev_day, today, wing))
    farms = {}
    for row in await cursor.fetchall():
        farms.setdefault(row['user_id'], {})[row['day']] = row['farm']

    # Регион: последний принятый отчёт пилота (регион не пуст). Та же раскладка,
    # что в recompute_region_stats: ORDER BY created_at DESC, id DESC, rn = 1.
    cur = await conn.execute("""
        SELECT user_id, region, total_troops FROM (
            SELECT r.user_id, r.region, COALESCE(r.total_troops, 0) AS total_troops,
                   ROW_NUMBER() OVER (
                       PARTITION BY r.user_id
                       ORDER BY r.created_at DESC, r.id DESC
                   ) AS rn
            FROM reports r
            WHERE r.status = 'approved'
              AND r.region IS NOT NULL AND r.region != ''
        )
        WHERE rn = 1
          AND user_id IN (SELECT user_id FROM users WHERE wing = ?)
    """, (wing,))
    regions = {row['user_id']: (row['region'], row['total_troops'] or 0)
               for row in await cur.fetchall()}

    members = await get_wing_member_rows(wing)
    result = []
    for u in members:
        d = dict(u)
        d['prev_farm'] = farms.get(u['user_id'], {}).get(prev_day, 0) or 0
        d['today_farm'] = farms.get(u['user_id'], {}).get(today, 0) or 0
        region_info = regions.get(u['user_id'])
        d['region'] = region_info[0] if region_info else None
        # Сколько сил пилот заявил в регионе («всего» его последнего принятого отчёта) —
        # именно эта цифра складывается в силы региона в recompute_region_stats.
        d['region_troops'] = region_info[1] if region_info else None
        result.append(d)
    return result


# Чёрный список сообщений: эти пилоты не попадают под блокировку ни при каких условиях.
MESSAGE_EXEMPT_ROLES = {'super_admin', 'representative', 'moderator', 'mvd_helper', 'wing_commander'}


async def message_block_exempt(user_id: int) -> bool:
    """Пилота нельзя занести в чёрный список и его сообщения не блокируются:
    супер-админ, представитель, МВД (модератор/помощник) и командующие крыльев."""
    from config import ADMIN_IDS
    if user_id in ADMIN_IDS:
        return True
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT role FROM user_roles WHERE telegram_id = ?", (user_id,))
    roles = {row['role'] for row in await cursor.fetchall()}
    if roles & MESSAGE_EXEMPT_ROLES:
        return True
    cursor = await conn.execute(
        "SELECT 1 FROM wing_commanders WHERE user_id = ?", (user_id,))
    return await cursor.fetchone() is not None


async def add_message_block(owner_id: int, blocked_id: int) -> str:
    """Занести пилота в чёрный список. Возвращает 'ok', 'exists', 'self' или 'exempt'."""
    if owner_id == blocked_id:
        return 'self'
    if await message_block_exempt(blocked_id):
        return 'exempt'
    conn = await get_db()
    cursor = await conn.execute(
        "INSERT OR IGNORE INTO user_message_blocks (owner_id, blocked_id) VALUES (?, ?)",
        (owner_id, blocked_id))
    await conn.commit()
    return 'ok' if cursor.rowcount else 'exists'


async def remove_message_block(owner_id: int, blocked_id: int) -> bool:
    conn = await get_db()
    cursor = await conn.execute(
        "DELETE FROM user_message_blocks WHERE owner_id = ? AND blocked_id = ?",
        (owner_id, blocked_id))
    await conn.commit()
    return cursor.rowcount > 0


async def list_message_blocks(owner_id: int) -> list:
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT b.blocked_id, u.username, u.first_name, u.callsign "
        "FROM user_message_blocks b LEFT JOIN users u ON u.user_id = b.blocked_id "
        "WHERE b.owner_id = ? ORDER BY b.created_at, b.blocked_id", (owner_id,))
    return [dict(row) for row in await cursor.fetchall()]


async def message_block_applies(recipient_id: int, sender_id: int) -> bool:
    """True, если получатель заблокировал отправителя и отправитель не под защитой."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT 1 FROM user_message_blocks WHERE owner_id = ? AND blocked_id = ?",
        (recipient_id, sender_id))
    if await cursor.fetchone() is None:
        return False
    return not await message_block_exempt(sender_id)


FROST_STATE_MINUTES = 1440
FROST_STATE_NAMES = ("снежная корка", "обморожение", "ледяной покров", "ледяная глыба")
# порог попаданий за игровые сутки -> какие состояния выдаются
FROST_THRESHOLDS = {
    3: ("снежная корка",),
    6: ("обморожение", "ледяной покров"),
    12: ("ледяная глыба",),
}
# места, куда «ледяная глыба» не пускает: парк, лес, копи, курс выживания, доска контрактов (подземелья)
FROST_BLOCKED_LOCATIONS = ("park", "forest", "mine", "kvp", "contracts")


async def ensure_frost_location_blocks(conn=None):
    """Добавляет «ледяную глыбу» в блокирующие состояния нужных мест (разово, идемпотентно)."""
    own = conn is None
    if own:
        conn = await get_db()
    for key in FROST_BLOCKED_LOCATIONS:
        cursor = await conn.execute("SELECT blocking_states FROM locations WHERE key = ?", (key,))
        row = await cursor.fetchone()
        if not row:
            continue
        blocks = json.loads(row['blocking_states'] or '[]')
        if "ледяная глыба" not in blocks:
            blocks.append("ледяная глыба")
            await conn.execute("UPDATE locations SET blocking_states = ? WHERE key = ?",
                               (json.dumps(blocks, ensure_ascii=False), key))
    await conn.commit()


async def add_frost_hit(user_id: int) -> list:
    """Засчитывает попадание снежком за игровые сутки (сброс в 10:00 МСК).
    Возвращает список состояний, выданных именно на этом попадании (по порогам)."""
    day = today_report_day()
    conn = await get_db()
    cursor = await conn.execute("SELECT frost_hits, frost_day FROM users WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    if not row:
        return []
    hits = (int(row['frost_hits'] or 0) if row['frost_day'] == day else 0) + 1
    await conn.execute("UPDATE users SET frost_hits = ?, frost_day = ? WHERE user_id = ?",
                       (hits, day, user_id))
    await conn.commit()
    applied = []
    holder = await is_snow_regalia_holder(user_id)
    for threshold, names in FROST_THRESHOLDS.items():
        if hits == threshold:
            for name in names:
                if holder and name == SNOW_REGALIA_IMMUNE_STATE:
                    continue
                await set_user_state(user_id, name, FROST_STATE_MINUTES,
                                     reason=f"снежки: {hits} попаданий за сутки")
                applied.append(name)
    return applied


async def cure_frost(user_id: int) -> list:
    """Снимает морозные состояния (душ любого уровня). Возвращает снятые."""
    conn = await get_db()
    cursor = await conn.execute("SELECT state, state_effects FROM users WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    if not row:
        return []
    effects = _load_state_effects(row['state'], row['state_effects'])
    removed = []
    for name in FROST_STATE_NAMES:
        if name in effects:
            await remove_user_state(user_id, name, reason="отогрелся: душ")
            removed.append(name)
    return removed


def snow_season_started(now_msk=None) -> bool:
    """Сезон снежков уже начался (по МСК, с SNOW_SEASON_START_MSK)."""
    from datetime import datetime
    from utils.helpers import MOSCOW_TZ
    start = datetime.strptime(config.SNOW_SEASON_START_MSK, "%Y-%m-%d %H:%M").replace(tzinfo=MOSCOW_TZ)
    now = now_msk or datetime.now(MOSCOW_TZ)
    return now >= start


async def snow_level(user_id: int) -> int:
    """Уровень достижения «Снежки» (0 — ещё нет)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT level FROM user_achievements WHERE user_id = ? AND akey = 'snowball'", (user_id,))
    row = await cursor.fetchone()
    return int(row['level'] or 0) if row else 0


def snow_ap_drop(level: int) -> int:
    """ОД, которые снимает удачный снежок: 1 на старте, дальше +1 за уровень (до 4)."""
    return max(1, min(4, level))


SNOW_ICY_POWER = 4  # снежок силы 4 ОД — только при 4 уровне «Снежков» → «ледяной снежок»


def snow_is_icy(power: int) -> bool:
    return int(power or 0) >= SNOW_ICY_POWER


def snow_accuracy(level: int) -> int:
    return config.SNOW_ACC_PER_LEVEL * max(0, level)


SNOW_AP_FLOOR = 35           # снежки не снимают ОД ниже этого порога (нельзя вывести пилота в ноль)
SNOW_FORT_COST = 20          # снежков на строительство крепости
SNOW_FORT_ABSORB = 15        # попаданий, которые крепость принимает (снежок 1 уровня)
SNOW_FORT_ABSORB_STEP = {2: 2, 3: 2, 4: 4}  # прибавка прочности за уровень снежка, из которых строят
SNOWMAN_COST = 10            # снежков на одного снеговика
SNOWMAN_MAX = 2              # полный комплект
SNOWMAN_ATTACK_PCT = 4       # +п.п. к шансу попасть за каждый снеговик
SNOWMAN_DODGE_PCT = 3        # +п.п. к уклонению от чужого снежка за каждый снеговик


def snow_fort_absorb(power: int) -> int:
    """Прочность крепости по самому слабому снежку, из которых её строят (1 уровень — базовая)."""
    level = max(1, min(4, int(power or 1)))
    return SNOW_FORT_ABSORB + sum(SNOW_FORT_ABSORB_STEP[k] for k in range(2, level + 1))


async def get_snow_defense(user_id: int) -> dict:
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT snowmen, fort, fort_absorb, fort_icy FROM snow_defense WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    if not row:
        return {"snowmen": 0, "fort": 0, "fort_absorb": 0, "fort_icy": 0}
    return {"snowmen": int(row['snowmen'] or 0), "fort": int(row['fort'] or 0),
            "fort_absorb": int(row['fort_absorb'] or 0), "fort_icy": int(row['fort_icy'] or 0)}


async def _save_snow_defense(conn, user_id: int, snowmen: int, fort: int, fort_absorb: int, fort_icy: int):
    await conn.execute(
        "INSERT INTO snow_defense (user_id, snowmen, fort, fort_absorb, fort_icy) VALUES (?, ?, ?, ?, ?) "
        "ON CONFLICT(user_id) DO UPDATE SET snowmen = excluded.snowmen, "
        "fort = excluded.fort, fort_absorb = excluded.fort_absorb, fort_icy = excluded.fort_icy",
        (user_id, snowmen, fort, fort_absorb, fort_icy))


def snow_lepka_cost(snowmen: int) -> int:
    """ОД за лепку: при полном комплекте снеговиков на 1 меньше."""
    return config.SNOW_LEPKA_AP - (1 if snowmen >= SNOWMAN_MAX else 0)


SNOW_TOURIST_EXTRA_AP = 1  # туристы не привычны к снегу: лепка дороже на 1 ОД


async def snow_lepka_cost_for(user_id: int) -> int:
    """ОД за лепку: снеговики и баф «Активный пилот» снижают, туристы платят +1 (минимум 1 ОД)."""
    base = snow_lepka_cost((await get_snow_defense(user_id))["snowmen"])
    cost = base - await active_pilot_discount(user_id)
    if await user_is_tourist(user_id):
        cost += SNOW_TOURIST_EXTRA_AP
    return max(1, cost)


SNOW_DEFENSE_STATES = ("empty", "snowman1", "snowman2", "fort", "fort_snowman1", "fort_snowman2",
                       "ice", "ice_snowman1", "ice_snowman2")
SNOW_DEFENSE_SETTING = "snow_defense_photos"


async def get_snow_defense_photos() -> dict:
    """Картинки вкладки «Снежная оборона»: {состояние площадки: file_id}."""
    raw = await get_setting(SNOW_DEFENSE_SETTING)
    try:
        data = json.loads(raw) if raw else {}
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


async def update_snow_defense_photo(state: str, file_id: str | None):
    """Задать (file_id) или убрать (None) картинку состояния площадки."""
    if state not in SNOW_DEFENSE_STATES:
        raise ValueError(f"unknown snow defense state: {state}")
    data = await get_snow_defense_photos()
    if file_id:
        data[state] = file_id
    else:
        data.pop(state, None)
    conn = await get_db()
    if data:
        await set_setting(SNOW_DEFENSE_SETTING, json.dumps(data, ensure_ascii=False))
    else:
        await conn.execute("DELETE FROM settings WHERE key = ?", (SNOW_DEFENSE_SETTING,))
        await conn.commit()


def snow_defense_state(defense: dict) -> str:
    """Ключ картинки вкладки «Снежная оборона» (см. bot/handlers/snow.py)."""
    fort = bool(defense.get("fort"))
    snowmen = int(defense.get("snowmen") or 0)
    icy = fort and bool(defense.get("fort_icy"))
    base = ("ice" if icy else "fort") if fort else "empty"
    if snowmen <= 0:
        return base if fort else "empty"
    return f"{base}_snowman{snowmen}" if fort else f"snowman{snowmen}"


async def _take_snowballs(conn, user_id: int, count: int) -> bool:
    cursor = await conn.execute("SELECT COUNT(*) AS c FROM snowballs WHERE user_id = ?", (user_id,))
    if int((await cursor.fetchone())['c'] or 0) < count:
        return False
    await conn.execute(
        "DELETE FROM snowballs WHERE id IN "
        "(SELECT id FROM snowballs WHERE user_id = ? ORDER BY id LIMIT ?)", (user_id, count))
    return True


async def build_snow_fort(user_id: int):
    """Построить крепость за SNOW_FORT_COST снежков. Возвращает (ok, код)."""
    defense = await get_snow_defense(user_id)
    if defense["fort"]:
        return False, "fort_built"
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT id, power FROM snowballs WHERE user_id = ? ORDER BY id LIMIT ?", (user_id, SNOW_FORT_COST))
    rows = await cursor.fetchall()
    if len(rows) < SNOW_FORT_COST:
        await conn.rollback()
        return False, "no_snowballs"
    await conn.execute(
        f"DELETE FROM snowballs WHERE id IN ({','.join('?' * len(rows))})", [r['id'] for r in rows])
    weakest = min(int(r['power'] or 1) for r in rows)
    await _save_snow_defense(conn, user_id, defense["snowmen"], 1, snow_fort_absorb(weakest),
                             1 if snow_is_icy(weakest) else 0)
    await conn.commit()
    return True, "ok"


async def build_snowman(user_id: int):
    """Слепить снеговика за SNOWMAN_COST снежков. Возвращает (ok, код)."""
    defense = await get_snow_defense(user_id)
    if defense["snowmen"] >= SNOWMAN_MAX:
        return False, "max_snowmen"
    conn = await get_db()
    if not await _take_snowballs(conn, user_id, SNOWMAN_COST):
        await conn.rollback()
        return False, "no_snowballs"
    await _save_snow_defense(conn, user_id, defense["snowmen"] + 1, defense["fort"],
                             defense["fort_absorb"], defense["fort_icy"])
    await conn.commit()
    return True, "ok"


async def snow_stats(user_id: int) -> dict:
    """Статистика бросков: попадания (прогресс «Снежков») и промахи."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT progress FROM user_achievements WHERE user_id = ? AND akey = 'snowball'", (user_id,))
    row = await cursor.fetchone()
    cursor = await conn.execute("SELECT snow_misses FROM users WHERE user_id = ?", (user_id,))
    urow = await cursor.fetchone()
    return {"hits": int(row['progress'] or 0) if row else 0,
            "misses": int(urow['snow_misses'] or 0) if urow else 0}


async def make_snowball(user_id: int):
    """Слепить снежок. ОД — snow_lepka_cost (3, при полном комплекте снеговиков 2).
    Сила снежка — по уровню лепящего. Возвращает (ok, сила) или (False, код ошибки)."""
    user = await get_user(user_id)
    if not user:
        return False, "no_user"
    cost = await snow_lepka_cost_for(user_id)
    if (user['ap'] or 0) < cost:
        return False, "no_ap"
    power = snow_ap_drop(await snow_level(user_id))
    conn = await get_db()
    await conn.execute("UPDATE users SET ap = ap - ? WHERE user_id = ?", (cost, user_id))
    await conn.execute("INSERT INTO snowballs (user_id, power) VALUES (?, ?)", (user_id, power))
    await conn.commit()
    return True, power


async def snowball_count(user_id: int) -> int:
    conn = await get_db()
    cursor = await conn.execute("SELECT COUNT(*) AS c FROM snowballs WHERE user_id = ?", (user_id,))
    return int((await cursor.fetchone())['c'] or 0)


async def snow_targets(user_id: int, limit: int = 30) -> list:
    """Пилоты, заходившие в бота за последние SNOW_TARGET_DAYS суток (кроме себя)."""
    cutoff = time.time() - config.SNOW_TARGET_DAYS * 86400
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT user_id, username, first_name, callsign, gender FROM users "
        "WHERE user_id != ? AND last_active >= ? ORDER BY last_active DESC LIMIT ?",
        (user_id, cutoff, limit))
    return [dict(r) for r in await cursor.fetchall()]


async def _snow_focus(conn, thrower_id: int, target_id: int) -> dict:
    """Фокус метателя на цели: при смене цели объявления в общий чат начинаются заново.

    Возвращает, что уже объявлено по текущей цели: fort_announced (про крепость),
    pilot_announced (про первое результативное попадание в пилота).
    """
    row = await (await conn.execute(
        "SELECT target_id, fort_announced, pilot_announced FROM snow_focus WHERE thrower_id = ?",
        (thrower_id,))).fetchone()
    if row and int(row['target_id']) == int(target_id):
        return {"fort_announced": bool(row['fort_announced']),
                "pilot_announced": bool(row['pilot_announced'])}
    await conn.execute(
        "INSERT INTO snow_focus (thrower_id, target_id, fort_announced, pilot_announced) VALUES (?, ?, 0, 0) "
        "ON CONFLICT(thrower_id) DO UPDATE SET target_id = excluded.target_id, "
        "fort_announced = 0, pilot_announced = 0",
        (thrower_id, target_id))
    return {"fort_announced": False, "pilot_announced": False}


SNOW_RATING_HIT = 1    # очки рейтинга за успешное попадание
SNOW_RATING_AP = 2     # за результативное: ОД у цели списаны
SNOW_RATING_FORT = 4   # за разрушение крепости (сверх попадания)
SNOW_RATING_PAGE = 15


SNOW_REGALIA_NAME = "Регалия Снеголепника"
SNOW_REGALIA_HOLDER_KEY = "snow_regalia_holder"
SNOW_REGALIA_RESET_KEY = "snow_rating_reset_day"
SNOW_REGALIA_AP_BONUS = 1       # держатель: +1 ОД к снятию при попадании снежком
SNOW_REGALIA_DODGE_PCT = 3      # держатель: +3 п.п. уклонения от чужих снежков
SNOW_REGALIA_IMMUNE_STATE = "ледяная глыба"


async def _add_snow_rating(conn, user_id: int, points: int):
    from datetime import datetime, timezone
    await conn.execute(
        "INSERT INTO snow_rating (user_id, points, reached_at) VALUES (?, ?, ?) "
        "ON CONFLICT(user_id) DO UPDATE SET points = points + excluded.points, "
        "reached_at = excluded.reached_at",
        (user_id, points, datetime.now(timezone.utc).isoformat(timespec="microseconds")))


async def snow_rating_count() -> int:
    conn = await get_db()
    cursor = await conn.execute("SELECT COUNT(*) AS c FROM snow_rating WHERE points > 0")
    return int((await cursor.fetchone())['c'] or 0)


async def snow_rating_page(page: int, size: int = SNOW_RATING_PAGE) -> list:
    """Участники рейтинга (очки > 0) по убыванию очков: страница из size записей."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT r.user_id, r.points, u.username, u.first_name, u.last_name, u.callsign, u.gender "
        "FROM snow_rating r JOIN users u ON u.user_id = r.user_id "
        "WHERE r.points > 0 ORDER BY r.points DESC, r.user_id LIMIT ? OFFSET ?",
        (size, max(0, page) * size))
    return [dict(r) for r in await cursor.fetchall()]


async def snow_rating_place(user_id: int) -> tuple:
    """(место, очки) пилота; место None, если очков нет."""
    conn = await get_db()
    cursor = await conn.execute("SELECT points FROM snow_rating WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    points = int(row['points'] or 0) if row else 0
    if points <= 0:
        return None, 0
    cursor = await conn.execute("SELECT COUNT(*) AS c FROM snow_rating WHERE points > ?", (points,))
    return int((await cursor.fetchone())['c'] or 0) + 1, points


async def snow_regalia_holder():
    """user_id держателя регалии (None — пока никто)."""
    raw = await get_setting(SNOW_REGALIA_HOLDER_KEY)
    return int(raw) if raw else None


async def is_snow_regalia_holder(user_id: int) -> bool:
    return (await snow_regalia_holder()) == user_id


async def snow_rating_leader():
    """Первое место рейтинга: больше очков; при равенстве — кто раньше набрал это количество."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT user_id FROM snow_rating WHERE points > 0 "
        "ORDER BY points DESC, reached_at ASC, user_id LIMIT 1")
    row = await cursor.fetchone()
    return int(row['user_id']) if row else None


async def refresh_snow_regalia() -> dict:
    """Регалия переходит к первому месту рейтинга. Без очков держатель остаётся."""
    leader = await snow_rating_leader()
    holder = await snow_regalia_holder()
    if leader is None or leader == holder:
        return {"changed": False, "holder": holder}
    await set_setting(SNOW_REGALIA_HOLDER_KEY, str(leader))
    await log_activity(leader, "snow_regalia", f"{SNOW_REGALIA_NAME}: получена (первое место в рейтинге)")
    if holder is not None:
        await log_activity(holder, "snow_regalia", f"{SNOW_REGALIA_NAME}: потеряна (обогнали)")
    return {"changed": True, "holder": leader, "prev": holder}


async def snow_rating_weekly_reset() -> bool:
    """Понедельник игровых суток: очки рейтинга обнуляются. Регалия остаётся у держателя."""
    from datetime import datetime
    day = today_report_day()
    if datetime.strptime(day, "%Y-%m-%d").weekday() != 0:
        return False
    if await get_setting(SNOW_REGALIA_RESET_KEY) == day:
        return False
    conn = await get_db()
    await conn.execute("DELETE FROM snow_rating")
    await conn.commit()
    await set_setting(SNOW_REGALIA_RESET_KEY, day)
    return True


async def snow_regalia_daily() -> dict:
    """Ежедневная проверка в 10:00 МСК: сначала лидер прошлой недели, потом сброс недели."""
    refreshed = await refresh_snow_regalia()
    reset = await snow_rating_weekly_reset()
    return {"refreshed": refreshed, "reset": reset}


async def throw_snowball(thrower_id: int, target_id: int, roll: float = None):
    """Кинуть самый старый снежок в цель.

    Шанс попадания = SNOW_BASE_HIT + точность лепящего − уклонение цели (в границах
    SNOW_HIT_MIN..SNOW_HIT_MAX). roll — 0..100 для тестов, иначе случайный.
    Снежок тратится в любом случае. При попадании цель теряет ОД по силе снежка, но не
    ниже SNOW_AP_FLOOR (если у неё меньше порога — ОД не теряет), и засчитывается прогресс
    достижения «Снежки». Морозный счётчик растёт на любом попадании мимо крепости.
    Возвращает dict или None, если снежков нет.
    """
    import random
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT id, power FROM snowballs WHERE user_id = ? ORDER BY id LIMIT 1", (thrower_id,))
    row = await cursor.fetchone()
    if not row:
        return None
    await conn.execute("DELETE FROM snowballs WHERE id = ?", (row['id'],))
    await conn.commit()
    focus = await _snow_focus(conn, thrower_id, target_id)

    level = await snow_level(thrower_id)
    dodge = await get_player_dodge(target_id)
    if await is_snow_regalia_holder(target_id):
        dodge += SNOW_REGALIA_DODGE_PCT
    power = int(row['power']) + (SNOW_REGALIA_AP_BONUS if await is_snow_regalia_holder(thrower_id) else 0)
    attacker = await get_snow_defense(thrower_id)
    victim = await get_snow_defense(target_id)
    attack_bonus = SNOWMAN_ATTACK_PCT * attacker["snowmen"]
    defense_bonus = SNOWMAN_DODGE_PCT * victim["snowmen"]
    chance = max(config.SNOW_HIT_MIN,
                 min(config.SNOW_HIT_MAX,
                     config.SNOW_BASE_HIT + snow_accuracy(level) + attack_bonus
                     - dodge - defense_bonus))
    value = (random.random() * 100) if roll is None else roll
    hit = value < chance
    result = {"hit": hit, "power": power, "chance": chance,
              "ap_taken": 0, "new_level": None, "frost": [],
              "absorbed": False, "fort_destroyed": False,
              "chat_fort": False, "chat_hit": False}
    if not hit:
        await conn.execute("UPDATE users SET snow_misses = snow_misses + 1 WHERE user_id = ?",
                           (thrower_id,))
        await conn.commit()
        return result
    new_level, new_name, _lost = await bump_achievement(thrower_id, "snowball", 1)
    if new_level:
        result["new_level"] = new_name
    if victim["fort"] and victim["fort_absorb"] > 0:
        # Крепость принимает попадание: без урона по ОД и без холода
        left = victim["fort_absorb"] - 1
        result["absorbed"] = True
        result["fort_destroyed"] = left <= 0
        await _save_snow_defense(conn, target_id, victim["snowmen"],
                                 0 if left <= 0 else 1, max(0, left),
                                 victim["fort_icy"] if left > 0 else 0)
        result["chat_fort"] = not focus["fort_announced"]
        if result["chat_fort"]:
            await conn.execute("UPDATE snow_focus SET fort_announced = 1 WHERE thrower_id = ?", (thrower_id,))
        gain = SNOW_RATING_HIT + (SNOW_RATING_FORT if result["fort_destroyed"] else 0)
        result["rating_gain"] = gain
        await _add_snow_rating(conn, thrower_id, gain)
        await conn.commit()
        result["regalia"] = await refresh_snow_regalia()
        return result
    cursor = await conn.execute("SELECT ap FROM users WHERE user_id = ?", (target_id,))
    before = int((await cursor.fetchone())['ap'] or 0)
    after = max(before - result["power"], min(before, SNOW_AP_FLOOR))
    await conn.execute("UPDATE users SET ap = ? WHERE user_id = ?", (after, target_id))
    result["ap_taken"] = before - after
    result["chat_hit"] = result["ap_taken"] >= 1 and not focus["pilot_announced"]
    if result["chat_hit"]:
        await conn.execute("UPDATE snow_focus SET pilot_announced = 1 WHERE thrower_id = ?", (thrower_id,))
    gain = SNOW_RATING_HIT + (SNOW_RATING_AP if result["ap_taken"] >= 1 else 0)
    result["rating_gain"] = gain
    await _add_snow_rating(conn, thrower_id, gain)
    await conn.commit()
    result["frost"] = await add_frost_hit(target_id)
    result["regalia"] = await refresh_snow_regalia()
    return result


REPUTATION_FLOOR = -500  # ниже не опускается: ниже нуля — ненависть (−500) … подозрительность (−50)
REPUTATION_LEVELS = ((REPUTATION_FLOOR, "hatred"), (-300, "enmity"), (-150, "distrust"),
                     (-50, "hostile"), (0, "neutral"), (50, "friendly"), (300, "comrade"),
                     (1000, "friendship"), (3000, "worship"), (5000, "exalted"))  # (порог очков, уровень), по возрастанию
ARTEL_REP_PER_LOG = 2  # очков артели за распил одного бревна
ARTEL_REP_CAP = 300  # с порога «Товарищество» очки за распил не начисляются (другие способы — позже)


def reputation_level(points: int) -> str:
    """Уровень репутации по очкам: hatred … hostile / neutral / friendly / comrade / friendship / worship / exalted."""
    key = REPUTATION_LEVELS[0][1]
    for threshold, name in REPUTATION_LEVELS:
        if int(points or 0) >= threshold:
            key = name
    return key


def reputation_next(points: int):
    """Следующий уровень: (ключ, порог очков) или None на максимуме."""
    for threshold, name in REPUTATION_LEVELS:
        if int(points or 0) < threshold:
            return name, threshold
    return None


async def get_reputation(user_id: int, faction: str) -> int:
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT points FROM reputation WHERE user_id = ? AND faction = ?", (user_id, faction))
    row = await cursor.fetchone()
    return int(row['points'] or 0) if row else 0


async def add_reputation(user_id: int, faction: str, delta: int) -> dict:
    """Начислить (или снять) очки репутации фракции. Возвращает dict: points, level, old_level."""
    old = await get_reputation(user_id, faction)
    points = max(REPUTATION_FLOOR, old + int(delta))
    conn = await get_db()
    await conn.execute(
        "INSERT INTO reputation (user_id, faction, points) VALUES (?, ?, ?) "
        "ON CONFLICT(user_id, faction) DO UPDATE SET points = excluded.points",
        (user_id, faction, points))
    await conn.commit()
    return {"points": points, "level": reputation_level(points), "old_level": reputation_level(old)}


async def artel_quest_state(user_id: int) -> dict:
    """Задание артели: сделано ли, открыто ли (репутация) и сколько ингредиентов у пилота."""
    conn = await get_db()
    cursor = await conn.execute("SELECT artel_quest_done FROM users WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    done = bool(row and row['artel_quest_done'])
    points = await get_reputation(user_id, "artel")
    have = {}
    for name, _qty in config.ARTEL_QUEST_COST:
        item = await get_item_by_name(name)
        inv = await get_inventory_item(user_id, item['id']) if item else None
        have[name] = int(inv['quantity'] or 0) if inv else 0
    return {"done": done, "open": points >= config.ARTEL_QUEST_REP_MIN, "have": have}


async def turn_in_artel_quest(user_id: int) -> tuple:
    """Сдать ингредиенты артели: списывает их и выдаёт свиток рецепта похлёбки. Возвращает (ok, код)."""
    state = await artel_quest_state(user_id)
    if state["done"]:
        return False, "done"
    if not state["open"]:
        return False, "locked"
    for name, qty in config.ARTEL_QUEST_COST:
        if state["have"][name] < qty:
            return False, "short"
    scroll = await get_item_by_name(RECIPE_ITEM_PREFIX + config.ARTEL_SOUP_NAME)
    if not scroll:
        return False, "no_scroll"
    for name, qty in config.ARTEL_QUEST_COST:
        item = await get_item_by_name(name)
        await remove_inventory_item(user_id, item['id'], qty)
    await add_inventory_item(user_id, scroll['id'], 1)
    conn = await get_db()
    await conn.execute("UPDATE users SET artel_quest_done = 1 WHERE user_id = ?", (user_id,))
    await conn.commit()
    return True, "ok"


async def axe_quest_state(user_id: int) -> dict:
    """Заказ топора у мастеров: сделан ли, открыт ли («Товарищество») и сколько ингредиентов."""
    conn = await get_db()
    cursor = await conn.execute("SELECT axe_quest_done FROM users WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    done = bool(row and row['axe_quest_done'])
    points = await get_reputation(user_id, "artel")
    have = {}
    for name, _qty in config.AXE_QUEST_COST:
        item = await get_item_by_name(name)
        inv = await get_inventory_item(user_id, item['id']) if item else None
        have[name] = int(inv['quantity'] or 0) if inv else 0
    return {"done": done, "open": points >= config.AXE_QUEST_REP_MIN, "have": have}


async def turn_in_axe_quest(user_id: int) -> tuple:
    """Сдать ингредиенты заказа топора: списывает их и выдаёт «Топор Мастера Лесоруба». Возвращает (ok, код)."""
    state = await axe_quest_state(user_id)
    if state["done"]:
        return False, "done"
    if not state["open"]:
        return False, "locked"
    for name, qty in config.AXE_QUEST_COST:
        if state["have"][name] < qty:
            return False, "short"
    axe = await get_item_by_name(config.AXE_MASTER_NAME)
    if not axe:
        return False, "no_item"
    for name, qty in config.AXE_QUEST_COST:
        item = await get_item_by_name(name)
        await remove_inventory_item(user_id, item['id'], qty)
    await add_inventory_item(user_id, axe['id'], 1)
    conn = await get_db()
    await conn.execute("UPDATE users SET axe_quest_done = 1 WHERE user_id = ?", (user_id,))
    await conn.commit()
    return True, "ok"


async def add_user_role(user_id: int, role: str, granted_by: int = None):
    """Выдать роль пилоту (INSERT OR IGNORE) — например, wing_commander."""
    conn = await get_db()
    await conn.execute(
        "INSERT OR IGNORE INTO user_roles (telegram_id, role, granted_by) VALUES (?, ?, ?)",
        (user_id, role, granted_by)
    )
    await conn.commit()


async def remove_user_role(user_id: int, role: str):
    """Снять роль с пилота.

    Окладным должностям перед удалением начисляется пропорциональный оклад за
    отработанные в текущем месяце дни (см. pay_role_salary_on_revoke).
    """
    payout = await pay_role_salary_on_revoke(user_id, role)
    conn = await get_db()
    await conn.execute("DELETE FROM user_roles WHERE telegram_id = ? AND role = ?",
                       (user_id, role))
    await conn.commit()
    return payout


async def _award_cash_payout(user_id: int, award: dict, amount: int) -> None:
    """Выплата денежной премии награды ИЗ КАЗНЫ.

    Не создаёт НМ из воздуха: казна списывается, игрок получает на счёт, в бан
    пишется транзакция. Если казны не хватает — платим чем есть, остаток копится
    в salary_debt (казна остаётся должна игроку) и будет отдан тем же циклом,
    что и зарплаты (см. pay_salaries / get_salaries_due).
    """
    amount = int(amount or 0)
    if amount <= 0:
        return
    name = award['name'] if award and award.get('name') else 'награда'
    conn = await get_db()
    balance = await get_treasury_balance()
    if balance >= amount:
        paid = amount
        await conn.execute("UPDATE treasury SET balance = balance - ? WHERE id = 1", (paid,))
        await conn.execute(
            "UPDATE users SET nordmarks = nordmarks + ? WHERE user_id = ?", (paid, user_id))
        await conn.execute(
            "INSERT INTO transactions (from_user, to_user, amount, tx_type, description) "
            "VALUES (?, ?, ?, ?, ?)",
            (TREASURY_ID, user_id, paid, "award",
             f"Награда «{name}»: {paid} НМ из казны")
        )
        await conn.commit()
    elif balance > 0:
        paid = balance
        await conn.execute("UPDATE treasury SET balance = 0 WHERE id = 1")
        await conn.execute(
            "UPDATE users SET nordmarks = nordmarks + ? WHERE user_id = ?", (paid, user_id))
        await conn.execute(
            "INSERT INTO transactions (from_user, to_user, amount, tx_type, description) "
            "VALUES (?, ?, ?, ?, ?)",
            (TREASURY_ID, user_id, paid, "award",
             f"Награда «{name}»: {paid} НМ из казны (частично)")
        )
        await conn.commit()
        await add_salary_debt(user_id, amount - paid)
    else:
        await add_salary_debt(user_id, amount)


async def _cash_from_treasury(user_id: int, amount: int, tx_type: str,
                              description: str) -> None:
    """Выплата ИЗ КАЗНЫ с механизмом долга (тот же, что у зарплат).

    Не создаёт НМ из воздуха: казна списывается, игрок получает на счёт, пишется
    транзакция. Если казны не хватает — платим чем есть, остаток копится в
    salary_debt (казна остаётся должна игроку) и догоняется циклом зарплат
    (см. pay_salaries / get_salaries_due). Универсален для окладов, гонораров
    за публикации и премий наград.
    """
    amount = int(amount or 0)
    if amount <= 0:
        return
    conn = await get_db()
    balance = await get_treasury_balance()
    if balance >= amount:
        paid = amount
        await conn.execute("UPDATE treasury SET balance = balance - ? WHERE id = 1", (paid,))
        await conn.execute(
            "UPDATE users SET nordmarks = nordmarks + ? WHERE user_id = ?", (paid, user_id))
        await conn.execute(
            "INSERT INTO transactions (from_user, to_user, amount, tx_type, description) "
            "VALUES (?, ?, ?, ?, ?)",
            (TREASURY_ID, user_id, paid, tx_type, description))
        await conn.commit()
    elif balance > 0:
        paid = balance
        await conn.execute("UPDATE treasury SET balance = 0 WHERE id = 1")
        await conn.execute(
            "UPDATE users SET nordmarks = nordmarks + ? WHERE user_id = ?", (paid, user_id))
        await conn.execute(
            "INSERT INTO transactions (from_user, to_user, amount, tx_type, description) "
            "VALUES (?, ?, ?, ?, ?)",
            (TREASURY_ID, user_id, paid, tx_type, description + " (частично)"))
        await conn.commit()
        await add_salary_debt(user_id, amount - paid)
    else:
        await add_salary_debt(user_id, amount)


async def grant_award(user_id: int, award_id: int, granted_by: int = None,
                      comment: str = None):
    """Выдать награду. Возвращает (ok, текст).

    ВАЖНО: это единственная точка выдачи наград, но оповещение в общий чат здесь
    НЕ отправляется (нет доступа к боту) — после успешной выдачи вызывающий обязан
    вызвать utils.notify.notify_award(bot, user, "эмодзи Название", user_id).

    Денежная премия награды (awards.reward_nm) выплачивается из казны отдельным
    шагом — деньги на счёт игрока НЕ создаются из ничего.
    """
    conn = await get_db()
    try:
        await conn.execute(
            "INSERT INTO user_awards (user_id, award_id, granted_by, comment) VALUES (?, ?, ?, ?)",
            (user_id, award_id, granted_by, comment)
        )
        await conn.commit()
    except Exception as e:
        error = str(e).lower()
        if "foreign key" in error:
            return False, "Игрок не найден — регистрация нужна через /start"
        return False, "Не удалось выдать награду"

    award = await (await conn.execute(
        "SELECT id, name, reward_nm FROM awards WHERE id = ?", (award_id,))).fetchone()
    if award and (award['reward_nm'] or 0) > 0:
        await _award_cash_payout(user_id, award, award['reward_nm'])
        return True, f"Награда выдана (+{award['reward_nm']} НМ из казны)"
    return True, "Награда выдана"


async def revoke_award(user_award_id: int):
    conn = await get_db()
    await conn.execute("DELETE FROM user_awards WHERE id = ?", (user_award_id,))
    await conn.commit()


async def get_user_awards(user_id: int):
    """Награды игрока (с данными награды и датой выдачи)."""
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT ua.id as grant_id, ua.comment, ua.created_at AS granted_at,
               a.id AS award_id, a.name, a.description, a.emoji, a.image,
               a.bonus_attack, a.bonus_defense, a.bonus_dodge, a.bonus_fishing,
               a.bonus_hp, a.bonus_crit, a.bonus_shop_discount, a.bonus_report_tax,
               a.reward_nm, a.monthly_nm
        FROM user_awards ua
        JOIN awards a ON ua.award_id = a.id
        WHERE ua.user_id = ?
        ORDER BY ua.created_at DESC
    """, (user_id,))
    return await cursor.fetchall()


async def get_achievement_level_award(akey: str, level: int):
    """Строка награды за уровень достижения (название и описание уровня) или None."""
    conn = await get_db()
    return await (await conn.execute(
        "SELECT id, name, description, emoji FROM awards "
        "WHERE achievement_key = ? AND achievement_level = ?",
        (akey, level))).fetchone()


async def get_user_medals(user_id: int):
    """Медали пилота: медали, нашивки, значки. Награды за уровни достижений сюда не входят —
    они показываются на вкладке «Достижения» (см. get_user_achievements)."""
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT ua.id as grant_id, ua.comment, ua.created_at AS granted_at,
               a.id AS award_id, a.name, a.description, a.emoji, a.image,
               a.bonus_attack, a.bonus_defense, a.bonus_dodge, a.bonus_fishing,
               a.bonus_hp, a.bonus_crit, a.bonus_shop_discount, a.bonus_report_tax,
               a.reward_nm, a.monthly_nm
        FROM user_awards ua
        JOIN awards a ON ua.award_id = a.id
        WHERE ua.user_id = ? AND a.achievement_key IS NULL
        ORDER BY ua.created_at DESC
    """, (user_id,))
    return await cursor.fetchall()


async def get_award_recipients(award_id: int):
    """Кому выдали конкретную награду."""
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT u.user_id, u.username, u.first_name, ua.comment, ua.created_at AS granted_at
        FROM user_awards ua
        JOIN users u ON ua.user_id = u.user_id
        WHERE ua.award_id = ?
        ORDER BY ua.created_at DESC
    """, (award_id,))
    return await cursor.fetchall()


async def pay_award_monthly() -> dict:
    """Ежемесячные наградные выплаты ИЗ КАЗНЫ.

    Деньги не создаются из воздуха: каждая награда с awards.monthly_nm > 0
    платит владельцам раз в календарный месяц (YYYY-MM по Москве), если за этот
    месяц ещё не платили (таблица award_monthly_paid). Нехватка казны уходит
    в salary_debt и догоняется циклом зарплат.

    Возвращает {'paid': [...], 'debt': [...], 'skipped': [...]}.
    """
    month = datetime.now(MOSCOW_TZ).strftime("%Y-%m")
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT ua.user_id, a.id AS award_id, a.name, a.monthly_nm
        FROM user_awards ua
        JOIN awards a ON ua.award_id = a.id
        WHERE a.monthly_nm IS NOT NULL AND a.monthly_nm > 0
          AND NOT EXISTS (
              SELECT 1 FROM award_monthly_paid amp
              WHERE amp.user_id = ua.user_id AND amp.award_id = ua.award_id
                AND amp.month = ?
          )
    """, (month,))
    rows = await cursor.fetchall()

    paid, debt, skipped = [], [], []
    for row in rows:
        award = {"id": row['award_id'], "name": row['name']}
        before_debt = (await (await conn.execute(
            "SELECT salary_debt FROM users WHERE user_id = ?", (row['user_id'],))).fetchone())['salary_debt'] or 0
        await _award_cash_payout(row['user_id'], award, row['monthly_nm'])
        after_debt = (await (await conn.execute(
            "SELECT salary_debt FROM users WHERE user_id = ?", (row['user_id'],))).fetchone())['salary_debt'] or 0
        await conn.execute(
            "INSERT OR IGNORE INTO award_monthly_paid (user_id, award_id, month) "
            "VALUES (?, ?, ?)",
            (row['user_id'], row['award_id'], month))
        if after_debt > before_debt:
            debt.append((row['user_id'], row['award_id'],
                         award['name'], after_debt - before_debt))
        else:
            paid.append((row['user_id'], row['award_id'], award['name'], row['monthly_nm']))
    await conn.commit()
    return {"paid": paid, "debt": debt, "skipped": skipped}


# ============ ЛОКАЦИИ (статусный доступ + блокирующие состояния) ============

async def get_location(location_id: int):
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM locations WHERE id = ?", (location_id,))
    return await cursor.fetchone()


async def get_location_by_key(key: str):
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM locations WHERE key = ?", (key,))
    return await cursor.fetchone()


async def get_all_locations():
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM locations ORDER BY sort_order, id")
    return await cursor.fetchall()


async def create_location(key: str, name: str, description: str = None,
                          access_mode: str = "all", required_status: str = None,
                          blocking_states: list = None):
    conn = await get_db()
    try:
        await conn.execute(
            "INSERT INTO locations (key, name, description, access_mode, required_status, blocking_states) "
            "VALUES (?, ?, ?, ?, ?, ?)",
            (key, name, description, access_mode, required_status,
             json.dumps(blocking_states or [], ensure_ascii=False))
        )
        await conn.commit()
        return True, None
    except Exception as e:
        return False, str(e)


async def update_location_access(location_id: int, access_mode: str = None,
                                 required_status: str = None,
                                 blocking_states: list = None):
    conn = await get_db()
    loc = await get_location(location_id)
    if not loc:
        return False
    cur_mode = access_mode if access_mode is not None else loc['access_mode']
    cur_req = required_status if required_status is not None else loc['required_status']
    cur_block = blocking_states if blocking_states is not None else json.loads(loc['blocking_states'] or '[]')
    await conn.execute(
        "UPDATE locations SET access_mode = ?, required_status = ?, blocking_states = ? WHERE id = ?",
        (cur_mode, cur_req, json.dumps(cur_block, ensure_ascii=False), location_id)
    )
    await conn.commit()
    return True


_LOC_UNSET = object()


async def update_location_content(location_id: int, *, name=_LOC_UNSET,
                                  description=_LOC_UNSET, preview_photo=_LOC_UNSET):
    """Обновить название/описание/картинку локации. _LOC_UNSET — поле не трогаем."""
    conn = await get_db()
    loc = await get_location(location_id)
    if not loc:
        return False
    cur_name = name if name is not _LOC_UNSET else loc['name']
    cur_desc = description if description is not _LOC_UNSET else loc['description']
    cur_photo = preview_photo if preview_photo is not _LOC_UNSET else loc['preview_photo']
    await conn.execute(
        "UPDATE locations SET name = ?, description = ?, preview_photo = ? WHERE id = ?",
        (cur_name, cur_desc, cur_photo, location_id)
    )
    await conn.commit()
    return True


LOCATION_PHOTO_KEYS = ("dawn", "day", "sunset", "night")
# Ключи фото подземелья: вход по времени суток + комнаты-препятствия К.В.П.
DUNGEON_PHOTO_KEYS = LOCATION_PHOTO_KEYS + ("water", "rope")


async def update_dungeon_photos(dungeon_id: int, photos: dict):
    """Задать file_id картинок подземелья (ключи DUNGEON_PHOTO_KEYS).

    Один конкретный слот: update_dungeon_photos(id, {'day': file_id}).
    Сброс слота ('—'): update_dungeon_photos(id, {'day': None}).
    """
    conn = await get_db()
    dng = await get_dungeon(dungeon_id)
    if not dng:
        return False
    cur = {}
    for k in DUNGEON_PHOTO_KEYS:
        cur[k] = dng[f"photo_{k}"]
    cur.update({k: v for k, v in photos.items() if k in DUNGEON_PHOTO_KEYS})
    await conn.execute(
        "UPDATE dungeons SET photo_dawn = ?, photo_day = ?, photo_sunset = ?, "
        "photo_night = ?, photo_water = ?, photo_rope = ? WHERE id = ?",
        (cur["dawn"], cur["day"], cur["sunset"], cur["night"], cur["water"], cur["rope"], dungeon_id)
    )
    await conn.commit()
    return True


async def update_location_photos(location_id: int, photos: dict):
    """Задать file_id картинок здания по времени суток (ключи LOCATION_PHOTO_KEYS).

    Один конкретный слот: update_location_photos(id, {'day': file_id}).
    Сброс слота ('—'): update_location_photos(id, {'day': None}).
    """
    conn = await get_db()
    loc = await get_location(location_id)
    if not loc:
        return False
    cur = {}
    for k in LOCATION_PHOTO_KEYS:
        cur[k] = loc[f"photo_{k}"]
    cur.update({k: v for k, v in photos.items() if k in LOCATION_PHOTO_KEYS})
    await conn.execute(
        "UPDATE locations SET photo_dawn = ?, photo_day = ?, photo_sunset = ?, photo_night = ? WHERE id = ?",
        (cur["dawn"], cur["day"], cur["sunset"], cur["night"], location_id)
    )
    await conn.commit()
    return True


# Сезоны картинок локаций (совпадают с SEASON_MONTHS в utils/helpers.py).
LOCATION_SEASONS = ("winter", "spring", "summer", "autumn")


def location_season_photos_raw(loc) -> dict:
    """Сезонные фото локации: {сезон: {время суток: file_id}} из season_photos."""
    try:
        data = json.loads(loc.get("season_photos") or "{}")
        if isinstance(data, dict):
            return {s: (d if isinstance(d, dict) else {}) for s, d in data.items()}
    except (ValueError, TypeError):
        pass
    return {}


async def update_location_season_photo(location_id: int, season: str, tod: str, file_id):
    """Задать (или убрать при None) картинку локации на сезон + время суток.

    Убирает запись, когда в сезоне не остаётся ни одного слота ('—').
    """
    if season not in LOCATION_SEASONS or tod not in LOCATION_PHOTO_KEYS:
        return False
    conn = await get_db()
    loc = await get_location(location_id)
    if not loc:
        return False
    photos = location_season_photos_raw(loc)
    slot = dict(photos.get(season) or {})
    if file_id is None:
        slot.pop(tod, None)
        if slot:
            photos[season] = slot
        else:
            photos.pop(season, None)
    else:
        slot[tod] = file_id
        photos[season] = slot
    await conn.execute(
        "UPDATE locations SET season_photos = ? WHERE id = ?",
        (json.dumps(photos, ensure_ascii=False), location_id)
    )
    await conn.commit()
    return True


async def clear_location_season_photos(location_id: int) -> bool:
    """Сбросить все сезонные картинки локации."""
    conn = await get_db()
    if not await get_location(location_id):
        return False
    await conn.execute("UPDATE locations SET season_photos = NULL WHERE id = ?", (location_id,))
    await conn.commit()
    return True


async def clear_location_season(location_id: int, season: str) -> bool:
    """Сбросить картинки одного сезона локации."""
    if season not in LOCATION_SEASONS:
        return False
    conn = await get_db()
    loc = await get_location(location_id)
    if not loc:
        return False
    photos = location_season_photos_raw(loc)
    if season in photos:
        photos.pop(season, None)
        await conn.execute(
            "UPDATE locations SET season_photos = ? WHERE id = ?",
            (json.dumps(photos, ensure_ascii=False), location_id)
        )
        await conn.commit()
    return True


def location_photo_for_tod(loc, season: str, tod: str, newyear_preview: bool = False):
    """file_id фото локации на момент показа.

    Приоритет: новогодняя картинка (ивент идёт или предпросмотр хранителя,
    см. newyear_event_visible) → праздничная картинка Круговорота (только пока
    идёт праздник и лабиринт открыт, см. fire_event_visible) → слот «сезон × время
    суток» (с фолбэком по суткам внутри сезона) → обычные слоты photo_<tod> → None.
    """
    if loc.get("newyear_photo") and newyear_event_visible(newyear_preview):
        return loc["newyear_photo"]
    if loc.get("fire_photo") and fire_event_visible():
        return loc["fire_photo"]
    slots = location_season_photos_raw(loc).get(season) or {}
    for key in (tod, "dawn", "day", "sunset", "night"):
        if slots.get(key):
            return slots[key]
    for key in (f"photo_{tod}", "photo_dawn", "photo_day", "photo_sunset", "photo_night"):
        if loc.get(key):
            return loc[key]
    return None


def location_glade_photo(loc):
    """file_id отдельной картинки опушки леса (None → показываем локальный файл).

    Опушка намеренно не наследует фото входа в лес: это самостоятельная картинка
    (место сбора грибов), задаётся админом отдельной кнопкой в редакторе.
    """
    if not loc:
        return None
    return loc.get("glade_photo") or None


async def update_location_newyear_photo(location_id: int, file_id):
    """Новогодняя картинка локации (file_id) или None — вернуть обычные картинки."""
    conn = await get_db()
    if not await get_location(location_id):
        return False
    await conn.execute("UPDATE locations SET newyear_photo = ? WHERE id = ?",
                       (file_id, location_id))
    await conn.commit()
    return True


def fireworks_active() -> bool:
    """Окно фейерверка на главной картинке города (FIREWORKS_START + длительность, МСК)."""
    from utils.helpers import MOSCOW_TZ
    from datetime import timedelta
    msk = datetime.now(MOSCOW_TZ)
    y, mo, d, hh, mm = config.FIREWORKS_START
    start = msk.replace(year=y, month=mo, day=d, hour=hh, minute=mm, second=0, microsecond=0)
    end = start + timedelta(hours=int(config.FIREWORKS_DURATION_HOURS or 0))
    return start <= msk < end


async def get_city_fireworks() -> tuple[str, str] | None:
    """(тип, file_id) картинки фейерверка на главной: тип 'photo' или 'animation' (гифка)."""
    raw = await get_setting("city_fireworks")
    if not raw:
        return None
    if ":" not in raw:
        return ("photo", raw)
    kind, file_id = raw.split(":", 1)
    if kind not in ("photo", "animation") or not file_id:
        return None
    return (kind, file_id)


async def set_city_fireworks(file_id: str | None, kind: str = "photo"):
    """Картинка фейерверка на главной (None — убрать). kind: 'photo' или 'animation' (гифка)."""
    if file_id:
        await set_setting("city_fireworks", f"{kind}:{file_id}")
    else:
        conn = await get_db()
        await conn.execute("DELETE FROM settings WHERE key = ?", ("city_fireworks",))
        await conn.commit()


async def cube_on_death(user_id: int) -> bool:
    """Учёт гибели в Ледяном кубе. True — это первая гибель, и рыцарь должен написать пилоту.

    Фракция открывается один раз (intro_seen = 1), повторные гибели ничего не меняют.
    """
    conn = await get_db()
    await conn.execute(
        "INSERT INTO cube_progress (user_id, deaths) VALUES (?, 1) "
        "ON CONFLICT(user_id) DO UPDATE SET deaths = deaths + 1",
        (user_id,))
    cur = await conn.execute(
        "SELECT intro_seen FROM cube_progress WHERE user_id = ?", (user_id,))
    row = await cur.fetchone()
    first = not bool(row and row['intro_seen'])
    if first:
        await conn.execute(
            "UPDATE cube_progress SET intro_seen = 1 WHERE user_id = ?", (user_id,))
    await conn.commit()
    return first


CUBE_KEY_COMPENSATION_SETTING = "cube_key_compensation_v1"


async def grant_cube_compensation_keys() -> list:
    """Одноразовая компенсация: пилотам, которые заходили в куб, но оплот не открыли (нет гибели и прохода),
    выдаётся один ключ ледяного куба, чтобы можно было войти. Возвращает их user_id (для уведомления)."""
    if await get_setting(CUBE_KEY_COMPENSATION_SETTING):
        return []
    key = await get_item_by_name(config.KNIGHTS_KEY_NAME)
    if not key:
        return []
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT d.user_id FROM (SELECT user_id FROM cube_daily UNION SELECT user_id FROM cube_runs) d "
        "LEFT JOIN cube_progress p ON p.user_id = d.user_id "
        "WHERE COALESCE(p.intro_seen, 0) = 0 ORDER BY d.user_id")
    users = [int(r["user_id"]) for r in await cursor.fetchall()]
    for uid in users:
        await add_inventory_item(uid, key["id"], 1)
    await set_setting(CUBE_KEY_COMPENSATION_SETTING, "1")
    return users


async def cube_open_faction(user_id: int) -> None:
    """Открывает оплот рыцарей без гибели: после прохода куба до конца (чтобы можно было купить ключ)."""
    conn = await get_db()
    await conn.execute(
        "INSERT INTO cube_progress (user_id, deaths, intro_seen) VALUES (?, 0, 1) "
        "ON CONFLICT(user_id) DO UPDATE SET intro_seen = 1",
        (user_id,))
    await conn.commit()


async def cube_faction_open(user_id: int) -> bool:
    """Открыта ли фракция «Рыцари Покрова» и магазин «Походный оплот РП» (после первой гибели)."""
    conn = await get_db()
    cur = await conn.execute(
        "SELECT intro_seen FROM cube_progress WHERE user_id = ?", (user_id,))
    row = await cur.fetchone()
    return bool(row and row['intro_seen'])


async def cube_take_entry_intro(user_id: int) -> bool:
    """Вступление магистра на входе в куб: True один раз — при первом заходе на вход после открытия фракции."""
    if not await cube_faction_open(user_id):
        return False
    conn = await get_db()
    cur = await conn.execute(
        "UPDATE cube_progress SET entry_intro_shown = 1 WHERE user_id = ? AND entry_intro_shown = 0",
        (user_id,))
    await conn.commit()
    return cur.rowcount > 0


async def ensure_cube_pool(pool: list) -> int:
    """Пул комнат куба (коды и типы) — один раз, дальше не меняется. Возвращает число добавленных."""
    conn = await get_db()
    cur = await conn.execute("SELECT COUNT(*) AS c FROM cube_pool")
    if int((await cur.fetchone())["c"]):
        return 0
    for room in pool:
        await conn.execute("INSERT INTO cube_pool (code, room_type) VALUES (?, ?)",
                           (room["code"], room["type"]))
    await conn.commit()
    return len(pool)


async def cube_pool_rows() -> list:
    conn = await get_db()
    cur = await conn.execute("SELECT code, room_type FROM cube_pool ORDER BY code")
    return [{"code": r["code"], "type": r["room_type"]} for r in await cur.fetchall()]


def _cube_day() -> str:
    from datetime import datetime, timedelta, timezone
    return datetime.now(timezone(timedelta(hours=3))).date().isoformat()


async def cube_take_attempt(user_id: int) -> str:
    """Списывает попытку захода: ok, limit (5 в сутки исчерпаны) или no_key (нет ключа и бесплатного не осталось)."""
    conn = await get_db()
    day = _cube_day()
    cur = await conn.execute(
        "SELECT attempts, free_used FROM cube_daily WHERE user_id = ? AND day = ?", (user_id, day))
    row = await cur.fetchone()
    attempts = int(row["attempts"]) if row else 0
    free_used = int(row["free_used"]) if row else 0
    if attempts >= config.CUBE_ATTEMPTS_PER_DAY:
        return "limit"
    rep = await get_reputation(user_id, config.CUBE_FACTION_KEY)
    if free_used < config.CUBE_FREE_KEY_PER_DAY and rep >= config.CUBE_FREE_KEY_MIN_REP:
        free_used += 1
    else:
        key = await get_item_by_name(config.KNIGHTS_KEY_NAME)
        inv = await get_inventory_item(user_id, key["id"]) if key else None
        if not inv or int(inv["quantity"] or 0) < 1:
            return "no_key"
        await remove_inventory_item(user_id, key["id"], 1)
    await conn.execute(
        "INSERT INTO cube_daily (user_id, day, attempts, free_used) VALUES (?, ?, ?, ?) "
        "ON CONFLICT(user_id, day) DO UPDATE SET attempts = ?, free_used = ?",
        (user_id, day, attempts + 1, free_used, attempts + 1, free_used))
    await conn.commit()
    return "ok"


async def get_cube_run(user_id: int) -> dict | None:
    conn = await get_db()
    cur = await conn.execute("SELECT * FROM cube_runs WHERE user_id = ?", (user_id,))
    row = await cur.fetchone()
    return dict(row) if row else None


async def in_dungeon_run(user_id: int) -> bool:
    """Идёт ли забег в подземелье (крысы, Ледяной куб): слоты зелий в забеге не меняются."""
    if await get_active_run(user_id):
        return True
    return await get_cube_run(user_id) is not None


async def cube_loadout_snapshot(user_id: int) -> list:
    """Расходники из слотов зелий, которые пилот берёт в забег: [{slot, id, name, heal, cure_frostbite}, ...].

    Набор фиксируется при входе в куб и не меняется до конца забега (как запись в cube_runs.loadout).
    """
    result = []
    for slot, row in await get_equipment_slot_items(user_id, include_smoke=False):
        result.append({"slot": slot, "id": int(row["id"]), "name": row["name"], "heal": int(row["heal"] or 0),
                       "cure_frostbite": int(row["cure_frostbite"] or 0)})
    iid = (await get_equipment(user_id)).get("weapon_aux")
    if iid:
        aux = await get_item(iid)
        if aux and aux["name"] in config.NEWYEAR_AUX_CONSUMABLES:
            result.append({"slot": "firework", "id": int(aux["id"]), "name": aux["name"],
                           "heal": 0, "dmg": config.NEWYEAR_AUX_CONSUMABLES[aux["name"]]})
    return result


async def start_cube_run(user_id: int, codes: list, types: list, hp: int, loadout: list = None) -> None:
    conn = await get_db()
    await conn.execute(
        "INSERT OR REPLACE INTO cube_runs (user_id, codes, types, pos, hp, hp_max_delta, armor_bonus, "
        "sub_boss_defeated, normal_since_charge, enemy_key, enemy_hp, glade_used, loadout) "
        "VALUES (?, ?, ?, 0, ?, 0, 0, 0, 0, NULL, 0, 0, ?)",
        (user_id, json.dumps(codes), json.dumps(types), hp, json.dumps(loadout or [])))
    await conn.commit()


async def update_cube_run(user_id: int, **fields) -> None:
    conn = await get_db()
    sets = ", ".join(f"{k} = ?" for k in fields)
    await conn.execute(f"UPDATE cube_runs SET {sets} WHERE user_id = ?", (*fields.values(), user_id))
    await conn.commit()


async def end_cube_run(user_id: int) -> None:
    conn = await get_db()
    await conn.execute("DELETE FROM cube_runs WHERE user_id = ?", (user_id,))
    await conn.commit()


async def get_cube_power(user_id: int) -> int:
    """Сила куба пилота: сколько заходов пройдено до конца (усиливает врагов куба)."""
    conn = await get_db()
    cur = await conn.execute("SELECT power FROM cube_power WHERE user_id = ?", (user_id,))
    row = await cur.fetchone()
    return int(row["power"]) if row else 0


async def add_cube_power(user_id: int) -> int:
    conn = await get_db()
    await conn.execute(
        "INSERT INTO cube_power (user_id, power) VALUES (?, 1) "
        "ON CONFLICT(user_id) DO UPDATE SET power = power + 1", (user_id,))
    await conn.commit()
    return await get_cube_power(user_id)


async def get_sharpen(user_id: int) -> dict:
    """Заточка оружия кузнеца: боёв осталось, прибавка к урону, использована ли бесплатная."""
    conn = await get_db()
    cur = await conn.execute("SELECT battles_left, power, free_used FROM cube_sharpen WHERE user_id = ?", (user_id,))
    row = await cur.fetchone()
    if not row:
        return {"battles_left": 0, "power": 0, "free_used": 0}
    return {"battles_left": int(row["battles_left"]), "power": int(row["power"]), "free_used": int(row["free_used"])}


async def set_sharpen(user_id: int, battles: int, power: int) -> None:
    conn = await get_db()
    await conn.execute(
        "INSERT INTO cube_sharpen (user_id, battles_left, power, free_used) VALUES (?, ?, ?, 1) "
        "ON CONFLICT(user_id) DO UPDATE SET battles_left = excluded.battles_left, power = excluded.power, "
        "free_used = 1",
        (user_id, battles, power))
    await conn.commit()


async def sharpen_power(user_id: int) -> int:
    """Прибавка урона от заточки сейчас (0, если бои закончились)."""
    s = await get_sharpen(user_id)
    return s["power"] if s["battles_left"] > 0 else 0


async def sharpen_tick(user_id: int) -> None:
    """Один бой прошёл: заточка теряет один бой."""
    conn = await get_db()
    await conn.execute(
        "UPDATE cube_sharpen SET battles_left = battles_left - 1 WHERE user_id = ? AND battles_left > 0",
        (user_id,))
    await conn.commit()


async def get_city_newyear_photo() -> str | None:
    return await get_setting("city_newyear_photo")


async def set_city_newyear_photo(file_id: str | None):
    """Новогодняя картинка общего вида города (None — убрать)."""
    if file_id:
        await set_setting("city_newyear_photo", file_id)
    else:
        conn = await get_db()
        await conn.execute("DELETE FROM settings WHERE key = ?", ("city_newyear_photo",))
        await conn.commit()


async def update_location_fire_photo(location_id: int, file_id):
    """Праздничная картинка локации (file_id) или None — вернуть обычные картинки."""
    conn = await get_db()
    if not await get_location(location_id):
        return False
    await conn.execute("UPDATE locations SET fire_photo = ? WHERE id = ?",
                       (file_id, location_id))
    await conn.commit()
    return True


async def update_location_glade_photo(location_id: int, file_id):
    """Задать (file_id) или убрать (None) картинку опушки леса."""
    conn = await get_db()
    if not await get_location(location_id):
        return False
    await conn.execute("UPDATE locations SET glade_photo = ? WHERE id = ?",
                       (file_id, location_id))
    await conn.commit()
    return True


async def update_location_clearing_photo(location_id: int, file_id):
    """Задать (file_id) или убрать (None) картинку прогалины."""
    conn = await get_db()
    if not await get_location(location_id):
        return False
    await conn.execute("UPDATE locations SET clearing_photo = ? WHERE id = ?",
                       (file_id, location_id))
    await conn.commit()
    return True


MINE_LEVEL_PHOTO_COLUMNS = {1: "mine_level_photo", 2: "mine_level2_photo", 3: "mine_level3_photo"}


def location_mine_level_photo(loc, level: int = 1):
    """file_id отдельной картинки уровня шахт 1–3 (None → локальный файл по сезону).

    Уровни шахт намеренно не наследуют фото входа в копь: это самостоятельные
    картинки, задаются админом отдельными кнопками в редакторе локации.
    """
    if not loc:
        return None
    column = MINE_LEVEL_PHOTO_COLUMNS.get(level, "mine_level_photo")
    if isinstance(loc, dict):
        return loc.get(column) or None
    try:
        return loc[column]
    except Exception:
        try:
            return dict(loc).get(column)
        except Exception:
            return None


async def update_location_mine_level_photo(location_id: int, file_id, level: int = 1):
    """Задать (file_id) или убрать (None) картинку уровня шахт 1–3."""
    conn = await get_db()
    if not await get_location(location_id):
        return False
    column = MINE_LEVEL_PHOTO_COLUMNS.get(level, "mine_level_photo")
    await conn.execute(f"UPDATE locations SET {column} = ? WHERE id = ?",
                       (file_id, location_id))
    await conn.commit()
    return True


def location_storage_photo(loc):
    """file_id отдельной картинки зала «Городские склады» (None → локальный файл)."""
    if not loc:
        return None
    if isinstance(loc, dict):
        return loc.get('storage_photo') or None
    try:
        return loc['storage_photo']
    except Exception:
        try:
            return dict(loc).get('storage_photo')
        except Exception:
            return None


async def update_location_storage_photo(location_id: int, file_id):
    """Задать (file_id) или убрать (None) картинку зала «Городские склады»."""
    conn = await get_db()
    if not await get_location(location_id):
        return False
    await conn.execute("UPDATE locations SET storage_photo = ? WHERE id = ?",
                       (file_id, location_id))
    await conn.commit()
    return True


def location_logging_photo(loc):
    """file_id картинки Лесозаготовки (None → сезонный локальный файл).

    Как и опушка с прогалиной, Лесозаготовка — самостоятельная картинка,
    задаётся админом отдельной кнопкой в редакторе картинок локации «Лес».
    """
    if not loc:
        return None
    if isinstance(loc, dict):
        return loc.get('logging_photo') or None
    try:
        return loc['logging_photo']
    except Exception:
        try:
            return dict(loc).get('logging_photo')
        except Exception:
            return None


async def update_location_logging_photo(location_id: int, file_id):
    """Задать (file_id) или убрать (None) картинку Лесозаготовки."""
    conn = await get_db()
    if not await get_location(location_id):
        return False
    await conn.execute("UPDATE locations SET logging_photo = ? WHERE id = ?",
                       (file_id, location_id))
    await conn.commit()
    return True


def location_artel_photo(loc):
    """file_id картинки мастера артели (задание у распила); None — фон лесозаготовки."""
    if not loc:
        return None
    if isinstance(loc, dict):
        return loc.get('artel_photo') or None
    try:
        return loc['artel_photo']
    except Exception:
        try:
            return dict(loc).get('artel_photo')
        except Exception:
            return None


async def update_location_artel_photo(location_id: int, file_id):
    """Задать (file_id) или убрать (None) картинку мастера артели."""
    conn = await get_db()
    if not await get_location(location_id):
        return False
    await conn.execute("UPDATE locations SET artel_photo = ? WHERE id = ?",
                       (file_id, location_id))
    await conn.commit()
    return True


async def add_city_storage(item_id: int, qty: int, source: str = "sale") -> None:
    """Накопительно кладёт на городской склад qty единиц ресурса и пишет журнал поступления.

    Продажа ресурса в казну не «сжигает» его: город копит проданное (руду,
    самоцветы, а позже дерево/уголь и т.п.). Позже склад пойдёт на строительство.
    source — откуда поступило (по умолчанию выкуп казной у пилота).
    """
    if not item_id or qty <= 0:
        return
    conn = await get_db()
    await conn.execute(
        "INSERT INTO city_storage (item_id, qty, updated_at) "
        "VALUES (?, ?, CURRENT_TIMESTAMP) "
        "ON CONFLICT(item_id) DO UPDATE SET "
        "qty = qty + excluded.qty, updated_at = CURRENT_TIMESTAMP",
        (item_id, qty))
    await conn.execute(
        "INSERT INTO city_storage_log (item_id, qty, source, item_name) "
        "VALUES (?, ?, ?, (SELECT name FROM items WHERE id = ?))",
        (item_id, qty, source, item_id))
    await conn.commit()


async def get_city_storage_log(item_id: int = None, limit: int = 50) -> list:
    """Журнал поступлений на городской склад (новые сверху), опционально по предмету."""
    conn = await get_db()
    if item_id:
        cur = await conn.execute(
            "SELECT l.created_at, l.qty, l.source, i.name FROM city_storage_log l "
            "JOIN items i ON i.id = l.item_id WHERE l.item_id = ? ORDER BY l.id DESC LIMIT ?",
            (item_id, limit))
    else:
        cur = await conn.execute(
            "SELECT l.created_at, l.qty, l.source, i.name FROM city_storage_log l "
            "JOIN items i ON i.id = l.item_id ORDER BY l.id DESC LIMIT ?", (limit,))
    return await cur.fetchall()


async def get_city_storage() -> list:
    """Содержимое городского склада: строки с qty>0, по названию предмета."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT cs.item_id AS item_id, cs.qty AS qty, i.name AS name, "
        "i.category AS category "
        "FROM city_storage cs JOIN items i ON i.id = cs.item_id "
        "WHERE cs.qty > 0 ORDER BY i.name")
    return await cursor.fetchall()


async def user_has_exact_status(user_id: int, tag: str) -> bool:
    """Игрок имеет ровно этот статус в списке своих статусов (по access_tag)."""
    if not tag:
        return False
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT 1 FROM user_statuses us
        JOIN statuses s ON us.status_id = s.id
        WHERE us.user_id = ? AND s.access_tag = ?
    """, (user_id, tag))
    return await cursor.fetchone() is not None


async def users_with_top_status_tag(tag: str) -> set:
    """Игроки, у которых СТАРШИЙ статус (max sort_order) — именно этот тег.

    Нужно для отметки туристов: «Турист» есть почти у всех (выдаётся при
    регистрации), но гостем считается только тот, у кого он и есть старший.
    """
    if not tag:
        return set()
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT us.user_id, s.access_tag FROM user_statuses us
        JOIN statuses s ON us.status_id = s.id
        WHERE s.sort_order = (
            SELECT MAX(s2.sort_order) FROM user_statuses us2
            JOIN statuses s2 ON us2.status_id = s2.id
            WHERE us2.user_id = us.user_id
        )
    """)
    return {r['user_id'] for r in await cursor.fetchall() if r['access_tag'] == tag}


async def user_is_tourist(user_id: int) -> bool:
    """Пилот ещё турист: его старший статус — «Турист» (гражданства нет)."""
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT s.access_tag FROM user_statuses us
        JOIN statuses s ON us.status_id = s.id
        WHERE us.user_id = ?
        ORDER BY s.sort_order DESC, s.id DESC LIMIT 1
    """, (user_id,))
    row = await cursor.fetchone()
    return bool(row) and row['access_tag'] == 'tourist'


async def citizen_user_ids() -> set:
    """user_id'ы пилотов с гражданством: старший статус не ниже «Рекрута» (sort_order >= 1).

    Единое определение гражданства для всего кода через _citizens_sql():
    отсекает «Туриста» (-10) и игроков вообще без статусов, но не трогает
    legacy-статус «Пилот» (2) и «Хранителя» (100) — Хранитель это такой же пилот,
    просто с правами.
    """
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT user_id FROM users WHERE " + _citizens_sql()
    )
    return {r['user_id'] for r in await cursor.fetchall()}


async def location_denial_reason(user_id: int, key: str) -> str | None:
    """Причина отказа в доступе к локации (текст для игрока) или None, если вход открыт.

    Порядок тот же, что у can_enter_location: сначала статус, потом состояние.
    Причина состояния называет само состояние и сколько минут осталось.
    """
    from utils.localization import t
    loc = await get_location_by_key(key)
    if not loc:
        return None

    mode = loc['access_mode']
    status_ok = True
    if mode == "min":
        status_ok = await user_has_status_tag(user_id, loc['required_status'])
    elif mode == "exact":
        status_ok = await user_has_exact_status(user_id, loc['required_status'])
    if not status_ok:
        status = await get_status_by_tag(loc['required_status'])
        status_name = status['name'] if status else (loc['required_status'] or "—")
        return t("locks.need_status", loc=loc['name'], status=status_name)

    from utils.states import place_blocked, get_state_info, blocking_states_for
    info = await get_state_info(user_id)
    if place_blocked(info['names'], key):
        blockers = blocking_states_for(info, key)
    else:
        blocking = json.loads(loc['blocking_states'] or '[]')
        blockers = [s for s in info['states'] if s['key'] in blocking] if blocking else []
    if blockers:
        return t("locks.state_blocks", loc=loc['name'], states=_blockers_text(blockers))
    return None


def _blockers_text(blockers: list) -> str:
    parts = []
    for s in blockers:
        left = f" ({s['minutes_left']} мин.)" if s.get('minutes_left') is not None else ""
        parts.append(f"{s['emoji']} {s['title']}{left}")
    return ", ".join(parts)


async def can_enter_location(user_id: int, key: str) -> bool:
    """Проверка доступа к локации: статусный режим + блокирующие состояния.

    НЕ проверяет специфичные условия типа читательского билета (это делает
    сам обработчик локации поверх этой функции).
    """
    return await location_denial_reason(user_id, key) is None


async def location_access_label(mode: str, req_status: str) -> str:
    if mode == "all" or not mode:
        return "🌐 Всем"
    if mode == "exact":
        return f"🎯 Только: {req_status}"
    return f"📈 {req_status} и выше"


# ============ ГОРОДСКОЙ ПАРК (статуи) ============

# Порядок вариантов картинки статуи по времени суток.
PARK_TOD_KEYS = ("dawn", "day", "sunset", "night")


async def get_park_statues():
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM park_statues ORDER BY sort_order, id")
    rows = await cursor.fetchall()
    return [dict(r) for r in rows]


async def get_park_statue(statue_id: int):
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM park_statues WHERE id = ?", (statue_id,))
    row = await cursor.fetchone()
    return dict(row) if row else None


async def add_park_statue(name: str, description: str, images: dict, created_by: int):
    """Добавляет статую. images: {'dawn': file_id|None, 'day': ..., 'sunset': ..., 'night': ...}."""
    conn = await get_db()
    cursor = await conn.execute("SELECT COALESCE(MAX(sort_order), 0) + 1 AS n FROM park_statues")
    row = await cursor.fetchone()
    await conn.execute(
        "INSERT INTO park_statues (name, description, image_dawn, image_day, image_sunset, image_night, created_by, sort_order) "
        "VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (name, description,
         images.get('dawn'), images.get('day'), images.get('sunset'), images.get('night'),
         created_by, row['n'])
    )
    await conn.commit()


async def delete_park_statue(statue_id: int):
    conn = await get_db()
    await conn.execute("DELETE FROM park_statues WHERE id = ?", (statue_id,))
    await conn.commit()


def park_statue_season_images(statue: dict | None) -> dict:
    """Сезонные картинки статуи: {сезон: {время суток: file_id}}."""
    raw = (statue or {}).get("season_images")
    try:
        data = json.loads(raw) if raw else {}
    except ValueError:
        return {}
    return data if isinstance(data, dict) else {}


async def update_park_statue_season(statue_id: int, season: str, tod: str, file_id: str | None):
    """Задать (file_id) или убрать (None) картинку статуи для сезона и времени суток."""
    statue = await get_park_statue(statue_id)
    if not statue:
        return
    data = park_statue_season_images(statue)
    slot = data.setdefault(season, {})
    if file_id:
        slot[tod] = file_id
    else:
        slot.pop(tod, None)
    if not slot:
        data.pop(season, None)
    conn = await get_db()
    await conn.execute("UPDATE park_statues SET season_images = ? WHERE id = ?",
                       (json.dumps(data, ensure_ascii=False) if data else None, statue_id))
    await conn.commit()


async def update_park_statue(statue_id: int, **fields):
    """Обновляет одно или несколько полей статуи (name/description/image_*)."""
    if not fields:
        return
    allowed = {'name', 'description', 'image_dawn', 'image_day', 'image_sunset', 'image_night'}
    sets = {k: v for k, v in fields.items() if k in allowed}
    if not sets:
        return
    conn = await get_db()
    assignments = ", ".join(f"{k} = ?" for k in sets)
    await conn.execute(
        f"UPDATE park_statues SET {assignments} WHERE id = ?",
        list(sets.values()) + [statue_id]
    )
    await conn.commit()


# ============ УЛОВ (рыбалка): рыба с весом ============

async def add_fish_catch(user_id: int, item_id: int, weight: int = 1,
                         kind: str = "fish", expires_at: str | None = None) -> int:
    """Записывает пойманный улов с весом/типом.

    kind='fish' — рыба сразу в инвентаре (v0.47.4), срок сырой еды 4 дня; если expires_at
    передан (покупка на рынке), используется он. Вес больше не учитывается.
    kind='resource' — ресурс/находка, портится не портится (expires_at=None).
    """
    conn = await get_db()
    if kind == "fish":
        await add_inventory_item(user_id, item_id, 1, expires_at=expires_at)
        return item_id
    cursor = await conn.execute(
        "INSERT INTO fish_catches (user_id, item_id, weight, kind, expires_at) "
        "VALUES (?, ?, ?, ?, ?)",
        (user_id, item_id, weight, kind or "fish", expires_at)
    )
    await conn.commit()
    return cursor.lastrowid


async def spoil_expired_catches(user_id: int) -> int:
    """Протухшая сырая рыба (срок 4 дня) → один предмет «Испорченная еда».

    Каждая испорченная рыба даёт одну штуку. Возвращает число превращённых уловов.
    """
    conn = await get_db()
    now = int(time.time())
    cur = await conn.execute(
        "SELECT id FROM fish_catches WHERE user_id = ? AND sold_at IS NULL "
        "AND expires_at IS NOT NULL AND CAST(expires_at AS REAL) <= ?",
        (user_id, now))
    rows = await cur.fetchall()
    if not rows:
        return 0
    spoiled = await get_item_by_name(config.FIRE_SPOILED_FOOD_NAME)
    if not spoiled:
        # Без целевого предмета улов не трогаем: иначе рыба пропадает без следа.
        return 0
    for row in rows:
        await conn.execute("DELETE FROM fish_catches WHERE id = ?", (row['id'],))
        await add_inventory_item(user_id, spoiled['id'], 1)
    await conn.commit()
    return len(rows)


async def get_fish_catches(user_id: int):
    """Свежие (непротухшие) непроданные уловы игрока вместе с данными предмета.

    Протухшая рыба превращается в «Испорченную еду» (см. spoil_expired_catches) и
    не может быть использована в рецептах кухни.
    """
    conn = await get_db()
    now = int(time.time())
    await spoil_expired_catches(user_id)
    cursor = await conn.execute("""
        SELECT fc.id, fc.user_id, fc.item_id, fc.weight, fc.kind, fc.created_at, fc.expires_at,
               i.name, i.sell_price, i.rarity, i.description
        FROM fish_catches fc
        JOIN items i ON i.id = fc.item_id
        WHERE fc.user_id = ? AND fc.sold_at IS NULL
        ORDER BY fc.id
    """, (user_id,))
    rows = await cursor.fetchall()
    result = []
    for r in rows:
        r = dict(r)
        kind = r.get('kind', 'fish') or 'fish'
        r['kind'] = kind
        exp = r.get('expires_at')
        try:
            expi = int(float(exp)) if exp else None
        except (TypeError, ValueError):
            expi = None
        if kind == 'resource' or expi is None:
            # Уловы ресурсов и уловы до введения срока годности не портятся.
            if kind != 'resource':
                expi = now + RAW_FISH_SHELF_SEC
            else:
                expi = None
        r['remaining_sec'] = max(0, expi - now) if expi else 0
        result.append(r)
    return result


async def take_fish_catch(user_id: int, item_id: int, weight: int):
    """Забирает один свежий улов (для продажи на рынок) и возвращает его данные.

    Возвращает None, если свежего улова нет. Улов удаляется из fish_catches,
    а оставшийся срок годности можно «заморозить» для маркета.
    """
    conn = await get_db()
    now = int(time.time())
    cursor = await conn.execute(
        "SELECT id, expires_at FROM fish_catches WHERE user_id = ? AND item_id = ? "
        "AND weight = ? AND sold_at IS NULL "
        "AND (expires_at IS NULL OR CAST(expires_at AS REAL) > ?) "
        "ORDER BY id LIMIT 1",
        (user_id, item_id, weight, now)
    )
    row = await cursor.fetchone()
    if not row:
        return None
    await conn.execute("DELETE FROM fish_catches WHERE id = ?", (row['id'],))
    await conn.commit()
    return dict(row)


async def get_fish_catch(catch_id: int):
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT fc.*, i.name, i.sell_price, i.rarity
        FROM fish_catches fc JOIN items i ON i.id = fc.item_id
        WHERE fc.id = ?
    """, (catch_id,))
    return await cursor.fetchone()


async def sell_one_fish_catch(user_id: int, item_id: int, weight: int) -> bool:
    """Списывает один свежий непроданный улов рыбы с данным весом. True — если был."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT id FROM fish_catches WHERE user_id = ? AND item_id = ? AND weight = ? "
        "AND sold_at IS NULL "
        "AND (expires_at IS NULL OR CAST(expires_at AS REAL) > ?) "
        "ORDER BY id LIMIT 1",
        (user_id, item_id, weight, int(time.time()))
    )
    row = await cursor.fetchone()
    if not row:
        return False
    await conn.execute("DELETE FROM fish_catches WHERE id = ?", (row['id'],))
    await conn.commit()
    return True


def fish_sold_day_key() -> str:
    """Текущие игровые сутки (10:00 МСК) для лимитов выкупа казной — рыба и лес."""
    return today_report_day()


def _subproduct_names() -> set:
    """Субпродукты: продукты разделки, измельчения и переработки (ломтики, филе, порошки, эссенции)."""
    from utils.cutting import FISH_PRODUCTS, MEAT_PRODUCTS, MUSH_PRODUCTS
    from utils.crafting import (
        MUSHROOM_HEAL_POWDER_NAME, MUSHROOM_ESSENCE_NAME, MUSHROOM_POISON_POWDER_NAME,
        BERRY_HEAL_POWDER_NAME, BERRY_ESSENCE_NAME, BERRY_POISON_POWDER_NAME,
    )
    names = {v for d in (FISH_PRODUCTS, MEAT_PRODUCTS, MUSH_PRODUCTS) for v in d.values() if v}
    names.update({MUSHROOM_HEAL_POWDER_NAME, MUSHROOM_ESSENCE_NAME, MUSHROOM_POISON_POWDER_NAME,
                  BERRY_HEAL_POWDER_NAME, BERRY_ESSENCE_NAME, BERRY_POISON_POWDER_NAME})
    return names


async def sale_bucket(item) -> str | None:
    """Корзина суточного лимита казны: fish / meat / mush / sub / dish или None (без лимита)."""
    from utils.cutting import MEAT_SOURCE, MUSHROOM_TIER
    from utils.crafting import BERRY_POWDER_SPECS
    d = dict(item)
    name = d.get("name") or ""
    if name in MEAT_SOURCE:
        return "meat"
    if name in MUSHROOM_TIER or name in FOREST_RAW_MUSHROOMS or name in BERRY_POWDER_SPECS:
        return "mush"
    conn = await get_db()
    try:
        in_berry_pool = await (await conn.execute(
            "SELECT 1 FROM forest_berry_zone WHERE item_id = ? LIMIT 1", (d.get("id"),))).fetchone()
    except Exception:
        in_berry_pool = None
    if in_berry_pool:
        return "mush"
    if await is_water_fish_name(name):
        return "fish"
    if name in _subproduct_names():
        return "sub"
    if d.get("category") == "consumable" and not d.get("drink_effect") and name not in config.COOKED_NON_FOOD:
        row = await (await conn.execute(
            "SELECT 1 FROM recipes WHERE result_item_name = ? AND required_expansion = 'kitchen' LIMIT 1",
            (name,))).fetchone()
        if row:
            return "dish"
    return None


async def sale_limit(bucket: str) -> int:
    """Суточный лимит корзины в НМ. Для грибов и ягод — из настроек леса (админка)."""
    from config import (FISH_TREASURY_DAILY_LIMIT, MEAT_TREASURY_DAILY_LIMIT,
                        SUBPRODUCT_TREASURY_DAILY_LIMIT, DISH_TREASURY_DAILY_LIMIT, FOREST_SOLD_DAILY_LIMIT)
    if bucket == "mush":
        stored = await get_forest_setting("sold_daily_limit", FOREST_SOLD_DAILY_LIMIT)
        try:
            return max(0, int(stored))
        except (TypeError, ValueError):
            return FOREST_SOLD_DAILY_LIMIT
    return {"fish": FISH_TREASURY_DAILY_LIMIT, "meat": MEAT_TREASURY_DAILY_LIMIT,
            "sub": SUBPRODUCT_TREASURY_DAILY_LIMIT, "dish": DISH_TREASURY_DAILY_LIMIT}[bucket]


async def sale_amount(user_id: int, bucket: str) -> int:
    """Сколько НМ пилот уже выручил казне по корзине сегодня (игровые сутки)."""
    conn = await get_db()
    row = await (await conn.execute(
        "SELECT amount FROM sale_daily WHERE user_id = ? AND bucket = ? AND day = ?",
        (user_id, bucket, fish_sold_day_key()))).fetchone()
    return int(row['amount']) if row else 0


async def sale_left(user_id: int, bucket: str) -> int:
    """Сколько НМ ещё можно выручить казне по корзине сегодня."""
    return max(0, await sale_limit(bucket) - await sale_amount(user_id, bucket))


async def add_sale_amount(user_id: int, bucket: str, amount: int):
    """Учитывает выручку казне по корзине за сутки."""
    conn = await get_db()
    await conn.execute(
        "INSERT INTO sale_daily (user_id, bucket, day, amount) VALUES (?, ?, ?, ?) "
        "ON CONFLICT(user_id, bucket, day) DO UPDATE SET amount = amount + excluded.amount",
        (user_id, bucket, fish_sold_day_key(), amount))
    await conn.commit()


async def fish_sold_today(user_id: int) -> int:
    """Сколько НМ игрок уже выручил за рыбу «скупщику» сегодня (МСК)."""
    return await sale_amount(user_id, "fish")


async def fish_sale_daily_left(user_id: int) -> bool:
    """Открыта ли ещё возможность выкупа рыбы казной сегодня.

    Сбрасывает счётчик при смене суток (фолбэк, если daily_ap_recovery
    не успел или пользователь новый).
    """
    return await sale_left(user_id, "fish") > 0


async def fish_kind_sold_today(user_id: int, item_id: int) -> bool:
    """Продавал ли игрок сегодня (игровые сутки) этот вид рыбы казне."""
    conn = await get_db()
    row = await (await conn.execute(
        "SELECT qty FROM fish_kind_daily WHERE user_id = ? AND day = ? AND item_id = ?",
        (user_id, fish_sold_day_key(), item_id))).fetchone()
    return bool(row and (row['qty'] or 0) > 0)


async def mark_fish_kind_sold(user_id: int, item_id: int, qty: int = 1):
    """Учитывает проданные единицы вида рыбы за сутки (для правила «одна штука в сутки сверх лимита»)."""
    conn = await get_db()
    await conn.execute(
        "INSERT INTO fish_kind_daily (user_id, day, item_id, qty) VALUES (?, ?, ?, ?) "
        "ON CONFLICT(user_id, day, item_id) DO UPDATE SET qty = qty + excluded.qty",
        (user_id, fish_sold_day_key(), item_id, qty))
    await conn.commit()


async def fish_treasury_left(user_id: int) -> int:
    """Сколько НМ ещё можно выручить казне за рыбу (сырую и жареную) сегодня."""
    return await sale_left(user_id, "fish")


async def add_fish_sale_amount(user_id: int, amount: int):
    """Учитывает вырученные НМ за рыбу в суточном лимите выкупа."""
    await add_sale_amount(user_id, "fish", amount)


# ──────────────── Выкуп грибов казной: суточный лимит (v0.18.16) ────────────────
# Лес — единственный источник грибов, и без потолка он перебивал рыбалку: выручка
# за сутки не ограничена. Казна покупает грибы (сырые и жареные) не больше
# FOREST_SOLD_DAILY_LIMIT НМ в сутки на игрока — по аналогии с рыбой. Счётчик
# сбрасывается при смене суток МСК. Рынок игроков лимит не затрагивает.


def is_forest_mushroom_name(name: str) -> bool:
    """Гриб ли это по названию — сырой из пула леса или жареный."""
    if not name:
        return False
    return name in FOREST_RAW_MUSHROOMS


async def is_forest_mushroom(item: dict) -> bool:
    """Гриб ли предмет — с учётом грибов, добавленных админом в пул леса."""
    if not item:
        return False
    if is_forest_mushroom_name(item['name']):
        return True
    conn = await get_db()
    row = await (await conn.execute(
        "SELECT 1 FROM forest_mushrooms WHERE item_id = ? AND excluded = 0",
        (item['id'],)
    )).fetchone()
    return row is not None


async def forest_sold_today(user_id: int) -> int:
    """Сколько НМ игрок уже выручил за грибы и ягоды сегодня (МСК)."""
    return await sale_amount(user_id, "mush")


async def forest_sale_daily_left(user_id: int) -> int:
    """Сколько НМ ещё можно выручить за грибы сегодня (0 — лимит выбран).

    Лимит берётся из настроек леса (forest_settings 'sold_daily_limit'), поэтому
    правится из админки без правки кода; при отсутствии записи — из конфига.
    """
    return await sale_left(user_id, "mush")


async def add_forest_sale_amount(user_id: int, amount: int):
    """Учитывает вырученные НМ за грибы и ягоды в суточном лимите выкупа."""
    await add_sale_amount(user_id, "mush", amount)


async def migrate_legacy_junk():
    """Переносит старые копии мусора (сапог, водоросли) из инвентаря в улов.

    v0.13.3: всё, что добыто рыбалкой, хранится в fish_catches (kind='resource',
    вес 1, без срока годности). До этого «мусор» выдавался в items/inventory.
    """
    conn = await get_db()
    names = ("Старый сапог", "Кусочек водорослей")
    placeholders = ",".join("?" * len(names))
    cursor = await conn.execute(
        f"SELECT id, name, is_available FROM items WHERE name IN ({placeholders})", names)
    items = {r['name']: r['id'] for r in await cursor.fetchall()}
    if not items:
        return 0
    moved = 0
    for name, item_id in items.items():
        rows = await (await conn.execute(
            "SELECT id, user_id, quantity FROM inventory WHERE item_id = ? AND quantity > 0",
            (item_id,))).fetchall()
        for r in rows:
            for _ in range(r['quantity']):
                await conn.execute(
                    "INSERT INTO fish_catches (user_id, item_id, weight, kind, expires_at) "
                    "VALUES (?, ?, 1, 'resource', NULL)",
                    (r['user_id'], item_id)
                )
                moved += 1
            await conn.execute("DELETE FROM inventory WHERE id = ?", (r['id'],))
    if moved:
        await conn.commit()
    return moved


# ============ МАРКЕТ УЛОВА: рыба, выставленная на продажу в магазине ============

async def add_fish_offer(seller_id: int, item_id: int, weight: int,
                         price: int, remaining_sec: int, base_price: int = 0) -> int:
    """Выставляет свежий улов в магазин. Срок годности «замирает» на остатке."""
    conn = await get_db()
    cursor = await conn.execute(
        "INSERT INTO market_fish (seller_id, item_id, weight, price, remaining_sec, base_price) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (seller_id, item_id, weight, price, max(1, remaining_sec), base_price)
    )
    await conn.commit()
    return cursor.lastrowid


async def get_fish_offers():
    """Активные объявления пойманной рыбы в магазине (со сведениями о предмете)."""
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT mf.id, mf.seller_id, mf.item_id, mf.weight, mf.price, mf.remaining_sec,
               i.name, i.rarity
        FROM market_fish mf
        JOIN items i ON i.id = mf.item_id
        ORDER BY mf.id
    """)
    return await cursor.fetchall()


# ──────────────── Рынок: обычные предметы (market_items) ────────────────

async def place_item_offer(seller_id: int, item_id: int, price: int, qty: int = 1, shop_qty: int = 0) -> int:
    """Выставляет обычный предмет на рыночную витрину. Возвращает id объявления.

    qty — сколько единиц в одном лоте (пак руды = 5). price — цена за весь лот.
    shop_qty — сколько единиц лота куплено в магазине (флаг переходит к покупателю).
    """
    conn = await get_db()
    lot = max(1, int(qty))
    cursor = await conn.execute(
        "INSERT INTO market_items (seller_id, item_id, price, qty, shop_qty) VALUES (?, ?, ?, ?, ?)",
        (seller_id, item_id, price, lot, max(0, min(int(shop_qty or 0), lot)))
    )
    await conn.commit()
    return cursor.lastrowid


async def get_item_offers():
    """Активные объявления обычных предметов на рынке (со сведениями о предмете)."""
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT mi.id, mi.seller_id, mi.item_id, mi.price, mi.qty,
               i.name, i.rarity, i.sell_price
        FROM market_items mi
        JOIN items i ON i.id = mi.item_id
        ORDER BY mi.id
    """)
    return await cursor.fetchall()


async def get_item_offer(offer_id: int):
    """Одно объявление обычного предмета (со сведениями о предмете)."""
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT mi.*, i.name, i.rarity, i.sell_price
        FROM market_items mi
        JOIN items i ON i.id = mi.item_id
        WHERE mi.id = ?
    """, (offer_id,))
    return await cursor.fetchone()


async def remove_item_offer(offer_id: int) -> bool:
    """Удаляет объявление обычного предмета (куплено или снято)."""
    conn = await get_db()
    cursor = await conn.execute("DELETE FROM market_items WHERE id = ?", (offer_id,))
    await conn.commit()
    return cursor.rowcount > 0


async def claim_item_offer(offer_id: int) -> bool:
    """Забирает объявление обычного предмета: True только тому, кто удалил строку первым."""
    conn = await get_db()
    cursor = await conn.execute("DELETE FROM market_items WHERE id = ?", (offer_id,))
    await conn.commit()
    return cursor.rowcount == 1


async def place_item_lot(user_id: int, item_id: int, pack: int, total: int) -> bool:
    """Выкладка лота на рынок: списание пака из инвентаря и объявление — одним куском под локом.

    False — в инвентаре не хватает штук пака (ничего не списано).
    """
    async with inventory_limit_lock():
        inv = await get_inventory_item(user_id, item_id)
        if not inv or inv['quantity'] < pack:
            return False
        purchased = shop_units_leaving(inv['quantity'], inv['shop_qty'], pack)
        await remove_inventory_item(user_id, item_id, pack)
        lot_id = await place_item_offer(user_id, item_id, total, qty=pack, shop_qty=purchased)
    item = await get_item(item_id)
    name = item['name'] if item else f"#{item_id}"
    await log_activity(user_id, "market_list",
                       f"«{name}» ×{pack} за {total} НМ (лот #{lot_id})")
    return True


async def get_fish_offer(offer_id: int):
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT mf.*, i.name, i.rarity, i.sell_price
        FROM market_fish mf
        JOIN items i ON i.id = mf.item_id
        WHERE mf.id = ?
    """, (offer_id,))
    return await cursor.fetchone()


async def remove_fish_offer(offer_id: int) -> bool:
    """Удаляет объявление (рыба куплена или снята)."""
    conn = await get_db()
    cursor = await conn.execute("DELETE FROM market_fish WHERE id = ?", (offer_id,))
    await conn.commit()
    return cursor.rowcount > 0


async def claim_fish_offer(offer_id: int) -> bool:
    """Забирает объявление рыбы: True только тому, кто удалил строку первым."""
    conn = await get_db()
    cursor = await conn.execute("DELETE FROM market_fish WHERE id = ?", (offer_id,))
    await conn.commit()
    return cursor.rowcount == 1


async def restore_fish_offer(offer) -> None:
    """Возвращает на витрину объявление, забранное при неудачной покупке (тот же id)."""
    conn = await get_db()
    await conn.execute(
        "INSERT OR IGNORE INTO market_fish (id, seller_id, item_id, weight, price, remaining_sec, "
        "base_price, created_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
        (offer['id'], offer['seller_id'], offer['item_id'], offer['weight'], offer['price'],
         offer['remaining_sec'], offer['base_price'] or 0, offer['created_at'])
    )
    await conn.commit()


# ---------- Пулы рыбалки по водоёмам (water_fish) ----------

# Дефолтные веса рыб по водоёмам (имена → день, ночь). Админ может править
# веса/картинку/цену через редактор рыбалки; тогда строка помечается admin_tuned
# и на старте не перезаписывается.
WATER_FISH_DEFAULTS = {
    "lake": [
        ("Сиг", 65, 63),
        ("Муксун", 25, 23),
        ("Чир", 10, 9),
        ("Налим", 0, 5),
    ],
    "reservoir": [
        ("Мерцающий сом", 70, 70),
        ("Искрящийся угорь", 25, 25),
        ("Светящаяся форель", 5, 5),
    ],
}
WATER_LABELS = {"lake": "Озеро в парке", "reservoir": "Подземное водохранилище",
                "fire_well": "🪣 Колодец (Круговорот)"}

# Находки со дна без наживки (мусор): имя → базовый шанс выпадения %.
# Шансы и картинки правятся админом в редакторе рыбалки (таблица water_junk),
# стартовая синхронизация не перезаписывает правки (admin_tuned).
JUNK_ITEM_NAMES = ("Кусочек водорослей", "Старый сапог")
JUNK_DEFAULT_CHANCES = {"Кусочек водорослей": 15, "Старый сапог": 2}
JUNK_EMOJI = {"Кусочек водорослей": "🥬", "Старый сапог": "👢"}


async def ensure_water_fish():
    """Идемпотентно засевает water_fish из дефолтов. Правившие админом строки
    (admin_tuned=1) не перезаписываются."""
    conn = await get_db()
    changed = False
    for water, entries in WATER_FISH_DEFAULTS.items():
        for name, day_w, night_w in entries:
            item = await get_item_by_name(name)
            if not item:
                continue
            cursor = await conn.execute(
                "SELECT id, admin_tuned, day_weight, night_weight, excluded FROM water_fish "
                "WHERE water = ? AND item_id = ?",
                (water, item['id'])
            )
            row = await cursor.fetchone()
            if row is None:
                await conn.execute(
                    "INSERT INTO water_fish (water, item_id, day_weight, night_weight) "
                    "VALUES (?, ?, ?, ?)",
                    (water, item['id'], day_w, night_w)
                )
                changed = True
            elif not row['excluded'] and not row['admin_tuned'] and (
                    row['day_weight'] != day_w or row['night_weight'] != night_w
            ):
                await conn.execute(
                    "UPDATE water_fish SET day_weight = ?, night_weight = ? WHERE id = ?",
                    (day_w, night_w, row['id'])
                )
                changed = True
    # Находки со дна (без наживки): шанс и картинка на водоём.
    # Существующие строки не трогаем — только добираем отсутствующие,
    # поэтому правки админа (admin_tuned) переживают перезапуски.
    # Засев один раз: после этого админ вправе убрать любую находку, и она не вернётся.
    if not await get_setting(JUNK_SEEDED_KEY):
        for _water in WATER_LABELS:
            if _water == "fire_well":
                continue  # у колодца свои находки (см. миграцию fire_well_junk_v1 ниже)
            for _jname in JUNK_ITEM_NAMES:
                _jc = await conn.execute(
                    "SELECT id FROM water_junk WHERE water = ? AND name = ?",
                    (_water, _jname)
                )
                if not (await _jc.fetchone()):
                    await conn.execute(
                        "INSERT INTO water_junk (water, name, chance) VALUES (?, ?, ?)",
                        (_water, _jname, JUNK_DEFAULT_CHANCES.get(_jname, 0))
                    )
                    changed = True
        await conn.commit()
        await set_setting(JUNK_SEEDED_KEY, "1")
    # Колодец: без наживки со дна поднимается проволока или сено — это находки колодца
    # в общей таблице water_junk (правятся в редакторе рыбалки). Одноразово: старые
    # озёрные строки колодца (водоросли/сапог, не правленные админом) убираем.
    if not await get_setting("fire_well_junk_v1"):
        await conn.execute(
            "DELETE FROM water_junk WHERE water = 'fire_well' AND admin_tuned = 0")
        _well_p = float(getattr(config, "FIRE_LAB_NOBAIT_FIND_P", 0.12) or 0) * 100
        _well_table = tuple(getattr(config, "FIRE_LAB_NOBAIT_FIND", ()))
        _well_sum = sum(w for _, w in _well_table) or 1
        for _wname, _wweight in _well_table:
            _wc = await conn.execute(
                "SELECT id FROM water_junk WHERE water = 'fire_well' AND name = ?", (_wname,))
            if not await _wc.fetchone():
                await conn.execute(
                    "INSERT INTO water_junk (water, name, chance) VALUES ('fire_well', ?, ?)",
                    (_wname, round(_well_p * _wweight / _well_sum)))
        await conn.commit()
        await set_setting("fire_well_junk_v1", "1")
        changed = True
    if changed:
        await conn.commit()
    return changed


async def get_water_junk_rows(water: str):
    """Находки со дна водоёма для админ-карточки."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT id, water, name, chance, photo_file_id, admin_tuned "
        "FROM water_junk WHERE water = ? ORDER BY id",
        (water,)
    )
    return await cursor.fetchall()


async def get_water_junk_map(water: str) -> dict:
    """name → {'chance': %, 'photo_file_id': ...|None} в порядке добавления.
    Пустой водоём — пустой словарь: удалённые админом находки не возвращаются."""
    rows = await get_water_junk_rows(water)
    return {r['name']: {"chance": r['chance'] or 0,
                        "photo_file_id": r['photo_file_id']} for r in rows}


JUNK_SEEDED_KEY = "water_junk_seeded"
JUNK_NEW_DEFAULT_CHANCE = 5


async def get_junk_pool(water: str) -> list:
    """Предметы-ресурсы, которых ещё нет среди находок водоёма (для «Добавить из пула»)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT id, name, sell_price FROM items WHERE category = 'resource' "
        "AND name NOT IN (SELECT name FROM water_junk WHERE water = ?) "
        "ORDER BY name", (water,))
    return await cursor.fetchall()


async def get_water_junk_row(junk_id: int):
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT id, water, name, chance, photo_file_id FROM water_junk WHERE id = ?",
        (junk_id,))
    return await cursor.fetchone()


async def add_water_junk(water: str, name: str, chance: int = JUNK_NEW_DEFAULT_CHANCE) -> int:
    """Добавляет находку водоёма по имени предмета. 0 — уже есть / ошибка."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT id FROM water_junk WHERE water = ? AND name = ?", (water, name))
    if await cursor.fetchone():
        return 0
    cursor = await conn.execute(
        "INSERT INTO water_junk (water, name, chance, admin_tuned) VALUES (?, ?, ?, 1)",
        (water, name, max(0, min(100, int(chance)))))
    await conn.commit()
    return cursor.lastrowid or 0


async def remove_water_junk(junk_id: int) -> bool:
    conn = await get_db()
    cursor = await conn.execute("DELETE FROM water_junk WHERE id = ?", (junk_id,))
    await conn.commit()
    return cursor.rowcount > 0


async def create_water_junk(water: str, name: str, sell_price: int, chance: int,
                            description: str = None, added_by: int = None,
                            photo_file_id: str = None) -> int:
    """Создаёт новую находку: предмет-ресурс (скрыт из магазина) + строка водоёма.
    Фото (если задано) кладётся и в строку водоёма, и в предмет «Хранилища».
    Возвращает id строки water_junk или 0, если такое имя уже есть в водоёме."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT id FROM water_junk WHERE water = ? AND name = ?", (water, name))
    if await cursor.fetchone():
        return 0
    item = await get_item_by_name(name)
    if not item:
        cursor = await conn.execute(
            """INSERT INTO items (name, description, photo_file_id, price, sell_price, rarity,
               category, stock, added_by, market_ok, is_available)
               VALUES (?, ?, ?, 0, ?, 1, 'resource', -1, ?, 1, 0)""",
            (name, description, photo_file_id, int(sell_price), added_by))
    cursor = await conn.execute(
        "INSERT INTO water_junk (water, name, chance, photo_file_id, admin_tuned) "
        "VALUES (?, ?, ?, ?, 1)",
        (water, name, max(0, min(100, int(chance))), photo_file_id))
    await conn.commit()
    return cursor.lastrowid or 0


async def update_water_junk(water: str, name: str, field: str, value) -> bool:
    """Правка находки водоёма (chance / photo_file_id). Помечает admin_tuned,
    чтобы стартовая синхронизация не вернула дефолтные значения."""
    conn = await get_db()
    if field not in ("chance", "photo_file_id"):
        return False
    if field == "chance":
        await conn.execute(
            "UPDATE water_junk SET chance = ?, admin_tuned = 1 "
            "WHERE water = ? AND name = ?",
            (max(0, int(value)), water, name)
        )
    else:
        await conn.execute(
            "UPDATE water_junk SET photo_file_id = ?, admin_tuned = 1 "
            "WHERE water = ? AND name = ?",
            (value or None, water, name)
        )
    await conn.commit()
    return True


async def get_water_fish_rows(water: str):
    """Все рыбы водоёма для админ-редактора (с данными предмета)."""
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT wf.id, wf.water, wf.item_id, wf.day_weight, wf.night_weight,
               wf.photo_file_id, wf.admin_tuned, wf.kind, wf.super_rare,
               i.name, i.sell_price, i.rarity, i.price, i.market_ok
        FROM water_fish wf
        JOIN items i ON i.id = wf.item_id
        WHERE wf.water = ? AND wf.excluded = 0
        ORDER BY wf.id
    """, (water,))
    return await cursor.fetchall()


async def get_water_fish_row(wf_id: int):
    """Одна рыба водоёма с данными предмета (для карточки админа)."""
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT wf.id, wf.water, wf.item_id, wf.day_weight, wf.night_weight,
               wf.photo_file_id, wf.admin_tuned, wf.kind, wf.super_rare,
               i.name, i.sell_price, i.rarity, i.price, i.market_ok
        FROM water_fish wf
        JOIN items i ON i.id = wf.item_id
        WHERE wf.id = ?
    """, (wf_id,))
    return await cursor.fetchone()


async def get_water_fish_pool(water: str):
    """Пулы: список рыб водоёма с весами (день/ночь), фото и ценой продажи."""
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT wf.id, wf.item_id, wf.day_weight, wf.night_weight, wf.photo_file_id, wf.kind,
               wf.super_rare,
               i.name, i.sell_price, i.rarity
        FROM water_fish wf
        JOIN items i ON i.id = wf.item_id
        WHERE wf.water = ? AND wf.excluded = 0 AND (wf.day_weight > 0 OR wf.night_weight > 0)
        ORDER BY wf.id
    """, (water,))
    return await cursor.fetchall()


async def get_water_fish_photo_by_name(water: str, name: str):
    """Telegram photo_file_id рыбы в водоёме (или None)."""
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT wf.photo_file_id FROM water_fish wf
        JOIN items i ON i.id = wf.item_id
        WHERE wf.water = ? AND i.name = ? AND wf.photo_file_id IS NOT NULL
        LIMIT 1
    """, (water, name))
    row = await cursor.fetchone()
    return row['photo_file_id'] if row else None


async def get_water_fish_kind(water: str, name: str) -> str:
    """Тип записи водоёма: 'fish' или 'resource' (по умолчанию 'fish')."""
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT wf.kind FROM water_fish wf
        JOIN items i ON i.id = wf.item_id
        WHERE wf.water = ? AND i.name = ?
        LIMIT 1
    """, (water, name))
    row = await cursor.fetchone()
    kind = (row['kind'] if row else None) or 'fish'
    return kind if kind in ("fish", "resource") else "fish"


async def update_water_fish_field(wf_id: int, field: str, value) -> bool:
    """Правка рыбы в водоёме (day_weight/night_weight/kind/photo_file_id). Помечает admin_tuned."""
    conn = await get_db()
    if field in ("day_weight", "night_weight"):
        await conn.execute(
            f"UPDATE water_fish SET {field} = ?, admin_tuned = 1 WHERE id = ?",
            (int(value), wf_id)
        )
    elif field == "kind":
        kind = "resource" if str(value) == "resource" else "fish"
        await conn.execute(
            "UPDATE water_fish SET kind = ?, admin_tuned = 1 WHERE id = ?",
            (kind, wf_id)
        )
    elif field == "photo_file_id":
        await conn.execute(
            "UPDATE water_fish SET photo_file_id = ?, admin_tuned = 1 WHERE id = ?",
            (value or None, wf_id)
        )
    elif field == "super_rare":
        await conn.execute(
            "UPDATE water_fish SET super_rare = ?, admin_tuned = 1 WHERE id = ?",
            (1 if value else 0, wf_id)
        )
    else:
        return False
    await conn.commit()
    return True


async def set_water_fish_sell_price(wf_id: int, sell_price: int) -> bool:
    """Цена продажи рыбы (обновляет items.sell_price). Помечает admin_tuned."""
    conn = await get_db()
    cursor = await conn.execute("SELECT item_id FROM water_fish WHERE id = ?", (wf_id,))
    row = await cursor.fetchone()
    if not row:
        return False
    await conn.execute("UPDATE items SET sell_price = ? WHERE id = ?", (int(sell_price), row['item_id']))
    await conn.execute("UPDATE water_fish SET admin_tuned = 1 WHERE id = ?", (wf_id,))
    await conn.commit()
    return True


async def add_water_fish(water: str, item_id: int, day_weight: int = 1,
                         night_weight: int = 1) -> int | None:
    """Добавляет рыбу в водоём (или возвращает убранную). Помечает admin_tuned,
    чтобы стартовая синхронизация не перезаписала настройки. Возвращает wf_id."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT id FROM water_fish WHERE water = ? AND item_id = ?",
        (water, item_id)
    )
    row = await cursor.fetchone()
    if row:
        wf_id = row['id']
        await conn.execute(
            "UPDATE water_fish SET excluded = 0, day_weight = ?, night_weight = ?, "
            "admin_tuned = 1 WHERE id = ?",
            (int(day_weight), int(night_weight), wf_id)
        )
    else:
        cursor = await conn.execute(
            "INSERT INTO water_fish (water, item_id, day_weight, night_weight, admin_tuned) "
            "VALUES (?, ?, ?, ?, 1)",
            (water, item_id, int(day_weight), int(night_weight))
        )
        wf_id = cursor.lastrowid
    await conn.commit()
    return wf_id


async def remove_water_fish(wf_id: int) -> bool:
    """Убирает рыбу из водоёма (мягкое удаление: excluded=1)."""
    conn = await get_db()
    cursor = await conn.execute(
        "UPDATE water_fish SET excluded = 1, admin_tuned = 1 WHERE id = ?", (wf_id,)
    )
    await conn.commit()
    return cursor.rowcount > 0


async def create_water_fish(water: str, name: str, sell_price: int,
                            day_weight: int = 1, night_weight: int = 1,
                            description: str = None,
                            photo_file_id: str = None,
                            added_by: int = None,
                            super_rare: int = 0) -> tuple:
    """Создаёт новую рыбу прямо в водоёме: предмет (категория fishing) +
    запись пула water_fish. Предмет НЕ попадает в магазин (is_available=0) и
    ловится только в этом водоёме; строка помечается admin_tuned, чтобы
    стартовая синхронизация её не перезаписала.

    Возвращает (ok, result): True, {item_id, wf_id} либо False, текст ошибки."""
    conn = await get_db()
    try:
        cursor = await conn.execute(
            """INSERT INTO items (name, description, photo_file_id, price,
               sell_price, rarity, category, stock, added_by, market_ok)
               VALUES (?, ?, ?, 0, ?, 1, 'fishing', -1, ?, 1)""",
            (name, description, photo_file_id, int(sell_price), added_by)
        )
        item_id = cursor.lastrowid
        await conn.execute(
            "UPDATE items SET is_available = 0 WHERE id = ?", (item_id,))
        cursor = await conn.execute(
            """INSERT INTO water_fish (water, item_id, day_weight, night_weight,
               photo_file_id, admin_tuned, super_rare)
               VALUES (?, ?, ?, ?, ?, 1, ?)""",
            (water, item_id, int(day_weight), int(night_weight), photo_file_id,
             1 if super_rare else 0)
        )
        wf_id = cursor.lastrowid
        await conn.commit()
        return True, {"item_id": item_id, "wf_id": wf_id}
    except Exception:
        await conn.rollback()
        return False, "Не удалось создать рыбу — проверь параметры."


async def get_water_fish_candidates(water: str):
    """Рыбы и ресурсы (предметы категорий fishing/resource/consumable вне магазина),
    которых ещё нет в водоёме, — для кнопки «Добавить рыбу»."""
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT i.id, i.name, i.sell_price, i.rarity, i.category
        FROM items i
        WHERE i.category IN ('fishing', 'resource', 'consumable')
          AND i.is_available = 0
          AND i.id NOT IN (
              SELECT item_id FROM water_fish WHERE water = ? AND excluded = 0
          )
        ORDER BY i.name
    """, (water,))
    return await cursor.fetchall()


# ──────────────── Лес на окраине: грибы (v0.18.15) ────────────────

# Пул грибов леса: имя → (вес в пуле, тип). Сумма весов 96 — это НЕ проценты:
# находка гриба задаётся константой FOREST_EMPTY_CHANCE в bot/handlers/forest.py
# (10% «ничего не нашёл»), а оставшиеся 90% делятся между грибами по их весам.
# Крайняя редкость — у Ежовика гребенчатого, самая частая — Опёнок.
FOREST_DEFAULTS = [
    ("Опёнок", 25, "edible"),
    ("Подберёзовик", 18, "edible"),
    ("Лисичка", 15, "edible"),
    ("Белый гриб", 12, "edible"),
    ("Гиропор", 8, "edible"),
    ("Ежовик гребенчатый", 4, "edible"),
    ("Мухомор", 9, "toxic"),
    ("Бледная поганка", 5, "toxic"),
]

# Параметры сырых грибов: имя → (цена, продажа, редкость, heal, тип).
# heal > 0 у съедобных — можно съесть сырым (в бою подземелья, как зелья);
# ядовитые — ресурс (есть нельзя).
FOREST_RAW_MUSHROOMS = {
    "Опёнок": (20, 3, 1, 4, "edible"),
    "Подберёзовик": (30, 5, 1, 6, "edible"),
    "Лисичка": (45, 8, 2, 8, "edible"),
    "Белый гриб": (60, 12, 2, 10, "edible"),
    "Гиропор": (120, 20, 3, 14, "edible"),
    "Ежовик гребенчатый": (200, 35, 4, 18, "edible"),
    "Мухомор": (15, 3, 2, 0, "toxic"),
    "Бледная поганка": (20, 4, 2, 0, "toxic"),
}

# Остальные предметы леса: имя → (описание, цена, продажа, редкость, категория, heal, market_ok).
# Все вне магазина (is_available=0): добываются только в лесу/через крафт.
FOREST_ITEM_SEEDS = [
    ("Мясо кабана",
     "Свежее мясо кабана с лесной охоты. В сыром виде есть нельзя — прожарь на кухне.",
     40, 10, 2, "resource", 0, 1),
    ("Мясо медведя",
     "Тяжёлое мясо медведя с лесной охоты. В сыром виде есть нельзя — прожарь или разделай на кухне.",
     60, 15, 3, "resource", 0, 1),
    ("Мясо змеи",
     "Мясо лесной змеи. Не самое вкусное, но сытное — разделай на кухне.",
     30, 8, 2, "resource", 0, 1),
    ("Шкура кабана",
     "Сырая и тяжёлая шкура старого кабана. Битва была не зря — пригодится для крафта.",
     60, 15, 3, "resource", 0, 1),
    ("Клык кабана",
     "Опасный изогнутый клык старого кабана. Редкая добыча — набитые мастера возьмут такой в работу.",
     100, 40, 4, "resource", 0, 1),
    ("Бутылочка с ядом",
     "Мутное зелье, сваренное из ядовитых лесных грибов. На рынок выставлять нельзя — "
     "пригодится кузнецу для улучшения оружия (например, ножа).",
     150, 75, 2, "resource", 0, 0),
    ("Грибной целебный порошок",
     "Сухой целебный порошок из перетёртых лесных грибов. Базовый ресурс для алхимии и крафта.",
     15, 5, 2, "resource", 0, 1),
    ("Грибная эссенция",
     "Концентрированная вытяжка из редких лесных грибов. Ценный ингредиент для особых рецептов.",
     120, 45, 3, "resource", 0, 1),
    ("Ядовитый грибной порошок",
     "Едкий порошок из высушенных ядовитых грибов. Опасный ресурс для ядов и ремесла.",
     20, 6, 2, "resource", 0, 1),
]

# Прямая добыча с врагов — только с них и ниоткуда: вне магазина (is_available=0),
# вне рынка игроков (market_ok=0) и помечена loot_only, чтобы админ видел пометку
# «Только лут с врагов» и случайно не вернул её в продажу. Продать в казну за
# деньги по-прежнему можно, крафт и выдача с врагов работают как раньше.
FOREST_ENEMY_DROPS = ("Мясо кабана", "Шкура кабана", "Клык кабана")


async def ensure_forest_items():
    """Идемпотентно создаёт предметы леса (грибы, добыча кабана, жареные блюда, яд).

    Все предметы вне магазина (is_available=0): добываются только в лесу или
    через рецепты. Съедобные грибы можно выставлять на рынок (market_ok=1).
    """
    conn = await get_db()
    added = False

    # Сырые грибы: категория по типу (съедобный — расходник с лечением в бою).
    for name, (price, sell, rare, heal, kind) in FOREST_RAW_MUSHROOMS.items():
        cursor = await conn.execute("SELECT COUNT(*) as c FROM items WHERE name = ?", (name,))
        if (await cursor.fetchone())['c'] == 0:
            category = "consumable" if kind == "edible" else "resource"
            desc = (
                "Лесной гриб: можно съесть сырым (+%d HP в бою подземелья). Лучше пожарить на кухне."
                % heal if heal else
                "Ядовитый лесной гриб: есть нельзя. Понадобится, чтобы сварить «Бутылочку с ядом»."
            )
            await add_item(name=name, description=desc, price=price, sell_price=sell,
                           rarity=rare, category=category, stock=-1, added_by=0,
                           ap_cost=0, damage=0, heal=heal, market_ok=1)
            added = True
    # Синхронизация сырых грибов у существующих БД: лечение (как жареная рыба)
    # и скрытие из магазина (is_available=0) — грибы только из леса.
    for name, (price, sell, rare, heal, kind) in FOREST_RAW_MUSHROOMS.items():
        cursor = await conn.execute(
            "SELECT id FROM items WHERE name = ? AND (heal != ? OR is_available != 0)",
            (name, heal if kind == "edible" else 0)
        )
        rows = await cursor.fetchall()
        for r in rows:
            await conn.execute(
                "UPDATE items SET is_available = 0, heal = ? WHERE id = ?",
                (heal if kind == "edible" else 0, r['id'])
            )
            added = True

    # Мясо/шкура/клык кабана, жареные блюда, бутылочка с ядом.
    for (name, desc, price, sell, rare, category, heal, market_ok) in FOREST_ITEM_SEEDS:
        cursor = await conn.execute("SELECT COUNT(*) as c FROM items WHERE name = ?", (name,))
        if (await cursor.fetchone())['c'] == 0:
            item_id = await add_item(name=name, description=desc, price=price, sell_price=sell,
                                     rarity=rare, category=category, stock=-1, added_by=0,
                                     ap_cost=0, damage=0, heal=heal, market_ok=market_ok)
            await update_item(item_id, is_available=0)
            added = True

    # Добыча кабана — строго loot-only: не в магазине и не на рынке игроков.
    # Идемпотентно, поэтому уже созданные строки тоже чинятся (флаг ставится при каждом
    # старте, независимо от того, создан предмет сейчас или давно).
    for name in FOREST_ENEMY_DROPS:
        await conn.execute(
            "UPDATE items SET is_available = 0, market_ok = 0, loot_only = 1 WHERE name = ?",
            (name,))

    # Грибные порошки и эссенция — только через переработку на кухне: в магазин
    # не выкладываются (is_available=0, stock=-1), при продаже скупщику уходят
    # на городские склады (category='resource').
    for name in ("Грибной целебный порошок", "Грибная эссенция", "Ядовитый грибной порошок"):
        await conn.execute(
            "UPDATE items SET is_available = 0, stock = -1, category = 'resource' WHERE name = ?",
            (name,))

    if added:
        await conn.commit()
    return added


async def ensure_mine_items():
    """Идемпотентно создаёт предметы Железной копи (кирка, руда, самоцветы).

    Кирка — товар магазина (is_available=1), руда — добыча шахты (вне магазина,
    market_ok=0, но без loot_only: её выкупает казна), самоцветы — прямой лут
    Летучей мыши (loot_only=1, market_ok=0).
    """
    conn = await get_db()
    added = False
    for (name, desc, price, sell, rare, category, heal) in MINE_ITEM_SEEDS + MINE_L2_ITEM_SEEDS:
        cursor = await conn.execute("SELECT id FROM items WHERE name = ?", (name,))
        row = await cursor.fetchone()
        is_drop = name in MINE_ENEMY_DROPS
        in_shop = name in MINE_SHOP_ITEMS
        market = 1 if name in MINE_MARKET_ORES else 0
        if row is None:
            item_id = await add_item(name=name, description=desc, price=price, sell_price=sell,
                                     rarity=rare, category=category, stock=-1, added_by=0,
                                     ap_cost=0, damage=0, heal=heal, market_ok=market)
            await update_item(item_id, is_available=1 if in_shop else 0,
                              loot_only=1 if is_drop else 0)
            added = True
        else:
            await conn.execute(
                "UPDATE items SET is_available = ?, market_ok = ?, loot_only = ?, heal = ? "
                "WHERE id = ?",
                (1 if in_shop else 0, market, 1 if is_drop else 0, heal, row['id']))
    if added:
        await conn.commit()
    return added


async def ensure_mine_enemies():
    """Идемпотентно засевает врагов копи (Летучая мышь) из MINE_BAT_SEED.

    Сначала создаёт предметы добычи, чтобы дропы мыши нашли свои item_id.
    """
    await ensure_mine_items()
    bat = await _ensure_source_enemies("mine", MINE_BAT_SEED)
    worm = await _ensure_source_enemies("mine", MINE_WORM_SEED)
    return bat or worm


async def ensure_logging_items():
    """Идемпотентно создаёт предметы Лесозаготовки (топор, бревна, дропы).

    Топор — товар магазина (is_available=1, та же категория mining, что и
    Кирка). Бревна — ресурс (вне магазина, market_ok=0, без loot_only:
    их выкупает казна). Дропы змеи и неясыти — прямой лут (loot_only=1,
    market_ok=0). Доски и паки дров — ресурсы переработки: казна выкупает
    их И игроки торгуют между собой (market_ok=1, вне магазина).
    """
    conn = await get_db()
    added = False
    for (name, desc, price, sell, rare, category, heal) in LOGGING_ITEM_SEEDS:
        cursor = await conn.execute("SELECT id FROM items WHERE name = ?", (name,))
        row = await cursor.fetchone()
        is_drop = name in LOGGING_ENEMY_DROPS
        in_shop = name in LOGGING_SHOP_ITEMS
        marketable = name in LOGGING_MARKET_RESOURCES
        market_ok = 1 if marketable else 0
        if row is None:
            item_id = await add_item(name=name, description=desc, price=price, sell_price=sell,
                                     rarity=rare, category=category, stock=-1, added_by=0,
                                     ap_cost=0, damage=0, heal=heal, market_ok=market_ok)
            await update_item(item_id, is_available=1 if in_shop else 0,
                              loot_only=1 if is_drop else 0)
            added = True
        else:
            # market_ok обновляем ТОЛЬКО у ресурсов переработки: у прочих
            # предметов ветки не трогаем, чтобы не затирать админские правки.
            if marketable:
                await conn.execute(
                    "UPDATE items SET is_available = ?, market_ok = 1, loot_only = ?, heal = ? "
                    "WHERE id = ?",
                    (1 if in_shop else 0, 1 if is_drop else 0, heal, row['id']))
            else:
                await conn.execute(
                    "UPDATE items SET is_available = ?, market_ok = 0, loot_only = ?, heal = ? "
                    "WHERE id = ?",
                    (1 if in_shop else 0, 1 if is_drop else 0, heal, row['id']))
    if added:
        await conn.commit()
    return added


async def ensure_logging_enemies():
    """Идемпотентно засевает врагов Лесозаготовки (Змея и Неясыть).

    Сначала создаёт предметы добычи, чтобы дропы нашли свои item_id.
    """
    await ensure_logging_items()
    created_snake = await _ensure_source_enemies("logging", LOGGING_SNAKE_SEED)
    created_owl = await _ensure_source_enemies("logging", LOGGING_OWL_SEED)
    return created_snake or created_owl


async def ensure_forest_mushrooms():
    """Идемпотентно засевает пул грибов леса из FOREST_DEFAULTS.

    Правившие админом строки (admin_tuned=1) и удалённые (excluded=1)
    не перезаписываются — как water_fish.
    """
    conn = await get_db()
    changed = False
    for name, chance, kind in FOREST_DEFAULTS:
        item = await get_item_by_name(name)
        if not item:
            continue
        cursor = await conn.execute(
            "SELECT id, admin_tuned, chance, excluded FROM forest_mushrooms WHERE item_id = ?",
            (item['id'],)
        )
        row = await cursor.fetchone()
        if row is None:
            await conn.execute(
                "INSERT INTO forest_mushrooms (item_id, chance, kind) VALUES (?, ?, ?)",
                (item['id'], chance, kind)
            )
            changed = True
        elif not row['excluded'] and not row['admin_tuned'] and row['chance'] != chance:
            await conn.execute(
                "UPDATE forest_mushrooms SET chance = ? WHERE id = ?", (chance, row['id'])
            )
            changed = True
    if changed:
        await conn.commit()
    # v0.18.18: после сида каталога разложить его по зонам (поляна + опушка).
    # Здесь, а не только в main.py, чтобы любой вход — и тесты — видел готовые пулы.
    await ensure_forest_zones()
    return changed


FOREST_POOL_SEASONS = ("all", "winter", "spring", "summer", "autumn")
FOREST_EDIT_SEASON_KEY = "forest_edit_season"


async def get_forest_edit_season() -> str:
    """Сезон, который сейчас правит админ в пулах леса (грибы и ягоды). 'all' — общий список."""
    value = await get_setting(FOREST_EDIT_SEASON_KEY)
    return value if value in FOREST_POOL_SEASONS else "all"


async def set_forest_edit_season(season: str) -> None:
    await set_setting(FOREST_EDIT_SEASON_KEY, season if season in FOREST_POOL_SEASONS else "all")


async def _migrate_forest_pool_seasons(conn) -> None:
    """Пулы леса по сезонам: старые таблицы (ключ без сезона) переводятся на схему с season.
    Старые строки становятся сезоном 'all' — игра ведёт себя как раньше."""
    cur = await conn.execute("PRAGMA table_info(forest_zone_pool)")
    cols = [r["name"] for r in await cur.fetchall()]
    if cols and "season" not in cols:
        await conn.execute("ALTER TABLE forest_zone_pool RENAME TO forest_zone_pool_old")
        await conn.execute("""
            CREATE TABLE forest_zone_pool (
                area TEXT NOT NULL DEFAULT 'clearing',
                season TEXT NOT NULL DEFAULT 'all',
                mushroom_id INTEGER NOT NULL,
                chance INTEGER DEFAULT 10,
                PRIMARY KEY (area, season, mushroom_id)
            )
        """)
        await conn.execute(
            "INSERT INTO forest_zone_pool (area, season, mushroom_id, chance) "
            "SELECT area, 'all', mushroom_id, chance FROM forest_zone_pool_old")
        await conn.execute("DROP TABLE forest_zone_pool_old")
    cur = await conn.execute("PRAGMA table_info(forest_berry_zone)")
    cols = [r["name"] for r in await cur.fetchall()]
    if cols and "season" not in cols:
        await conn.execute("ALTER TABLE forest_berry_zone RENAME TO forest_berry_zone_old")
        await conn.execute("""
            CREATE TABLE forest_berry_zone (
                area TEXT NOT NULL, season TEXT NOT NULL DEFAULT 'all', ref TEXT NOT NULL,
                item_id INTEGER, chance INTEGER NOT NULL DEFAULT 0, admin_tuned INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (area, season, ref)
            )
        """)
        await conn.execute(
            "INSERT INTO forest_berry_zone (area, season, ref, item_id, chance, admin_tuned) "
            "SELECT area, 'all', ref, item_id, chance, admin_tuned FROM forest_berry_zone_old")
        await conn.execute("DROP TABLE forest_berry_zone_old")
    await conn.commit()


def _season_now() -> str:
    from utils.helpers import season_key
    return season_key()


async def get_forest_mushroom_pool(area: str = "clearing"):
    """Грибы зоны леса для сбора: с шансом зоны, фото, ценой и лечением предмета.

    Шансы берутся из forest_zone_pool — свой вес у гриба в каждой зоне (на опушке
    и на поляне один и тот же гриб может стоить по-разному). 'chance' в
    forest_mushrooms — вес гриба в зоне 'clearing' (историческое поле).
    """
    if area not in FOREST_AREAS:
        area = "clearing"
    conn = await get_db()
    season = _season_now()
    sql = """
        SELECT fm.id, fm.item_id, zp.mushroom_id, zp.chance, fm.photo_file_id, fm.kind,
               i.name, i.sell_price, i.rarity, i.heal
        FROM forest_zone_pool zp
        JOIN forest_mushrooms fm ON fm.id = zp.mushroom_id
        JOIN items i ON i.id = fm.item_id
        WHERE zp.area = ? AND zp.season = ? AND fm.excluded = 0 AND zp.chance > 0
        ORDER BY fm.id
    """
    rows = await (await conn.execute(sql, (area, season))).fetchall()
    # Зимой — только свои грибы (пустой список = грибов нет). В остальные сезоны — общий, если своего нет.
    if not rows and season != "winter":
        rows = await (await conn.execute(sql, (area, "all"))).fetchall()
    return rows


# ──────────────── Зоны леса: опушка и лесная поляна (v0.18.18) ────────────────
# Лес разделён на две зоны. Опушка — простое начало: только четыре первых
# съедобных гриба и Бледная поганка, кабана нет, туристов пускаем. Лесная поляна
# — «второй уровень»: весь пул грибов и кабан, туристам закрыта (не местные,
# легко заблудиться). Всё содержимое зон правится в админ-редакторе леса.
FOREST_AREAS = ("glade", "clearing")

# Значения по умолчанию (используются, пока строки в forest_zones не созданы):
# опушка — 4 ОД и туристы допущены; поляна — 5 ОД, только пилоты, кабан.
FOREST_AREA_DEFAULTS = {
    "glade": {
        "title": "Опушка леса",
        "ap_cost": 4,
        "allow_tourists": 1,
        "boar_enabled": 0,
        "boar_chance": 0,
        "boar_every": 0,
        "enabled": 1,
    },
    "clearing": {
        "title": "Прогалина",
        "ap_cost": 5,
        "allow_tourists": 0,
        "boar_enabled": 1,
        # 0 = брать шанс и гарантию из карточки врага («⚔️ Враги» → лес).
        # Ненулевое значение перекрывает карточку — удобно, если поляна опаснее.
        "boar_chance": 0,
        "boar_every": 0,
        "enabled": 1,
    },
}

# Пул опушки по умолчанию: только четыре базовых съедобных гриба (на опушке нет ядовитых).
FOREST_GLADE_DEFAULTS = [
    ("Опёнок", 40),
    ("Подберёзовик", 30),
    ("Лисичка", 18),
    ("Белый гриб", 8),
]

FOREST_ZONE_FIELDS = ("title", "ap_cost", "allow_tourists", "boar_enabled",
                      "boar_chance", "boar_every", "enabled")
_FOREST_ZONE_INT = ("ap_cost", "allow_tourists", "boar_enabled",
                    "boar_chance", "boar_every", "enabled")


async def get_forest_zones() -> dict:
    """Настройки всех зон леса: {area: {...}}. Дефолты подставляются за строку из БД."""
    zones = {}
    for area, defaults in FOREST_AREA_DEFAULTS.items():
        row = dict(defaults)
        row["key"] = area
        zones[area] = row
    conn = await get_db()
    for row in await (await conn.execute("SELECT * FROM forest_zones")).fetchall():
        if row["key"] in zones:
            for field in FOREST_ZONE_FIELDS:
                if row[field] is not None:
                    zones[row["key"]][field] = row[field]
    return zones


async def get_forest_zone(area: str) -> dict:
    """Настройки одной зоны леса (с дефолтами)."""
    return (await get_forest_zones()).get(area) or dict(
        FOREST_AREA_DEFAULTS.get(area) or FOREST_AREA_DEFAULTS["clearing"], key=area)


async def update_forest_zone(area: str, **fields) -> bool:
    """Правка настроек зоны: цена ОД, туристы, кабан, открытость, название."""
    if area not in FOREST_AREAS:
        return False
    data = {k: v for k, v in fields.items() if k in FOREST_ZONE_FIELDS}
    if not data:
        return False
    for k in _FOREST_ZONE_INT:
        if k in data:
            data[k] = max(0 if k != "ap_cost" else 1, int(data[k] or 0))
    sets = ", ".join(f"{k} = ?" for k in data)
    conn = await get_db()
    await conn.execute(
        f"INSERT INTO forest_zones (key, {', '.join(data)}) VALUES (?, "
        f"{', '.join('?' * len(data))}) "
        f"ON CONFLICT(key) DO UPDATE SET {', '.join(f'{k} = excluded.{k}' for k in data)}",
        (area, *data.values()),
    )
    await conn.commit()
    return True


async def get_forest_setting(key: str, default=None):
    """Общая настройка леса (например, выкуп казной 'sold_daily_limit')."""
    conn = await get_db()
    row = await (await conn.execute(
        "SELECT value FROM forest_settings WHERE key = ?", (key,))).fetchone()
    if not row or row["value"] is None:
        return default
    return row["value"]


async def set_forest_setting(key: str, value):
    conn = await get_db()
    await conn.execute(
        "INSERT INTO forest_settings (key, value) VALUES (?, ?) "
        "ON CONFLICT(key) DO UPDATE SET value = excluded.value", (key, str(value)))
    await conn.commit()
    return True


async def get_forest_zone_pool(area: str, season: str = "all") -> list:
    """Грибы зоны для админ-редактора (вес зоны + данные предмета) за сезон (all — общий)."""
    if area not in FOREST_AREAS:
        area = "clearing"
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT fm.id, fm.item_id, zp.mushroom_id, zp.chance, fm.photo_file_id,
               fm.admin_tuned, fm.kind, i.name, i.sell_price, i.rarity, i.price,
               i.market_ok, i.heal
        FROM forest_zone_pool zp
        JOIN forest_mushrooms fm ON fm.id = zp.mushroom_id
        JOIN items i ON i.id = fm.item_id
        WHERE zp.area = ? AND zp.season = ?
        ORDER BY fm.id
    """, (area, season))
    return await cursor.fetchall()


async def get_forest_zone_candidates(area: str, season: str = "all") -> list:
    """Грибы каталога, которых ещё нет в зоне за сезон (для добавления)."""
    if area not in FOREST_AREAS:
        area = "clearing"
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT fm.id AS mushroom_id, fm.item_id, fm.kind, i.name, i.sell_price
        FROM forest_mushrooms fm
        JOIN items i ON i.id = fm.item_id
        WHERE fm.excluded = 0
          AND fm.id NOT IN (SELECT mushroom_id FROM forest_zone_pool WHERE area = ? AND season = ?)
        ORDER BY fm.id
    """, (area, season))
    return await cursor.fetchall()


async def add_forest_mushroom_to_zone(area: str, mushroom_id: int, chance: int = 10,
                                      season: str = "all") -> bool:
    """Добавить гриб каталога в зону за сезон с весом (chance=0 — не выпадает)."""
    if area not in FOREST_AREAS or season not in FOREST_POOL_SEASONS:
        return False
    conn = await get_db()
    row = await (await conn.execute(
        "SELECT id FROM forest_mushrooms WHERE id = ?", (mushroom_id,))).fetchone()
    if not row:
        return False
    await conn.execute(
        "INSERT INTO forest_zone_pool (area, season, mushroom_id, chance) VALUES (?, ?, ?, ?) "
        "ON CONFLICT(area, season, mushroom_id) DO UPDATE SET chance = excluded.chance",
        (area, season, mushroom_id, max(0, int(chance or 0))))
    await conn.commit()
    return True


async def remove_forest_mushroom_from_zone(area: str, mushroom_id: int, season: str = "all") -> bool:
    """Убрать гриб из зоны за сезон (в каталоге он остаётся)."""
    if area not in FOREST_AREAS:
        return False
    conn = await get_db()
    await conn.execute(
        "DELETE FROM forest_zone_pool WHERE area = ? AND season = ? AND mushroom_id = ?",
        (area, season, mushroom_id))
    await conn.commit()
    return True


async def set_forest_zone_chance(area: str, mushroom_id: int, chance: int,
                                 season: str = "all") -> bool:
    """Задать вес гриба в зоне за сезон (0 — не выпадает, но остаётся в списке)."""
    if area not in FOREST_AREAS:
        return False
    conn = await get_db()
    cur = await conn.execute(
        "UPDATE forest_zone_pool SET chance = ? WHERE area = ? AND season = ? AND mushroom_id = ?",
        (max(0, int(chance or 0)), area, season, mushroom_id))
    await conn.commit()
    return cur.rowcount > 0


async def ensure_forest_zones():
    """Разовый перенос старого пула леса в зону поляны и засев пула опушки.

    До v0.18.18 пул был один и общий. Теперь «поляна» повторяет его как есть, а
    опушка получает четыре первых съедобных гриба + Бледную поганку. Повторный
    запуск ничего не перетирает: веса админа в forest_zone_pool остаются.
    """
    conn = await get_db()
    # v0.18.19: цена ОД опушки 3→4, поляны 4→5. Правим только строки, оставшиеся
    # на старых дефолтах, — чтобы не затереть цену, которую поменял админ.
    for area, old_cost, new_cost in (("glade", 3, 4), ("clearing", 4, 5)):
        await conn.execute(
            "UPDATE forest_zones SET ap_cost = ? WHERE key = ? AND ap_cost = ?",
            (new_cost, area, old_cost))
    await conn.execute(
        "INSERT OR IGNORE INTO forest_zone_pool (area, mushroom_id, chance) "
        "SELECT 'clearing', id, chance FROM forest_mushrooms WHERE excluded = 0")
    has_glade = await (await conn.execute(
        "SELECT 1 FROM forest_zone_pool WHERE area = 'glade' LIMIT 1")).fetchone()
    if not has_glade:
        for name, chance in FOREST_GLADE_DEFAULTS:
            item = await get_item_by_name(name)
            if not item:
                continue
            row = await (await conn.execute(
                "SELECT id FROM forest_mushrooms WHERE item_id = ? AND excluded = 0",
                (item['id'],))).fetchone()
            if not row:
                continue
            await conn.execute(
                "INSERT OR IGNORE INTO forest_zone_pool (area, mushroom_id, chance) "
                "VALUES ('glade', ?, ?)", (row['id'], chance))
    for area, defaults in FOREST_AREA_DEFAULTS.items():
        await conn.execute(
            "INSERT OR IGNORE INTO forest_zones (key, title, ap_cost, allow_tourists, "
            "boar_enabled, boar_chance, boar_every, enabled) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (area, defaults['title'], defaults['ap_cost'], defaults['allow_tourists'],
             defaults['boar_enabled'], defaults['boar_chance'], defaults['boar_every'],
             defaults['enabled']))
    # v0.43.13: «Лесная поляна» → «Прогалина» (одно название глубокой зоны).
    # Меняем только старый заголовок по умолчанию, правки админа не трогаем.
    await conn.execute(
        "UPDATE forest_zones SET title = 'Прогалина' WHERE key = 'clearing' AND title = 'Лесная поляна'")
    limit = await (await conn.execute(
        "SELECT 1 FROM forest_settings WHERE key = 'sold_daily_limit'")).fetchone()
    if not limit:
        from config import FOREST_SOLD_DAILY_LIMIT
        await conn.execute(
            "INSERT OR IGNORE INTO forest_settings (key, value) VALUES ('sold_daily_limit', ?)",
            (str(FOREST_SOLD_DAILY_LIMIT),))
    await conn.commit()
    return True

async def get_forest_mushroom_rows():
    """Все грибы леса для админ-редактора (с данными предмета)."""
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT fm.id, fm.item_id, fm.chance, fm.photo_file_id, fm.admin_tuned, fm.kind,
               i.name, i.sell_price, i.rarity, i.price, i.market_ok, i.heal
        FROM forest_mushrooms fm
        JOIN items i ON i.id = fm.item_id
        WHERE fm.excluded = 0
        ORDER BY fm.id
    """)
    return await cursor.fetchall()


async def get_forest_mushroom_row(f_id: int):
    """Один гриб леса с данными предмета (для карточки админа)."""
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT fm.id, fm.item_id, fm.chance, fm.photo_file_id, fm.admin_tuned, fm.kind,
               i.name, i.sell_price, i.rarity, i.price, i.market_ok, i.heal
        FROM forest_mushrooms fm
        JOIN items i ON i.id = fm.item_id
        WHERE fm.id = ?
    """, (f_id,))
    return await cursor.fetchone()


async def update_forest_mushroom_field(f_id: int, field: str, value) -> bool:
    """Правка гриба леса (chance/kind/photo_file_id). Помечает admin_tuned.

    Переключение типа edible ⇄ toxic меняет и категорию предмета: съедобный —
    расходник с лечением, ядовитый — ресурс (есть нельзя).
    """
    conn = await get_db()
    if field == "chance":
        await conn.execute(
            "UPDATE forest_mushrooms SET chance = ?, admin_tuned = 1 WHERE id = ?",
            (int(value), f_id)
        )
    elif field == "kind":
        kind = "toxic" if str(value) == "toxic" else "edible"
        await conn.execute(
            "UPDATE forest_mushrooms SET kind = ?, admin_tuned = 1 WHERE id = ?",
            (kind, f_id)
        )
        cursor = await conn.execute("SELECT item_id FROM forest_mushrooms WHERE id = ?", (f_id,))
        row = await cursor.fetchone()
        if row:
            await conn.execute(
                "UPDATE items SET category = ?, heal = 0 WHERE id = ?",
                ("resource" if kind == "toxic" else "consumable", row['item_id'])
            )
    elif field == "photo_file_id":
        await conn.execute(
            "UPDATE forest_mushrooms SET photo_file_id = ?, admin_tuned = 1 WHERE id = ?",
            (value or None, f_id)
        )
    else:
        return False
    await conn.commit()
    return True


async def set_forest_mushroom_sell_price(f_id: int, sell_price: int) -> bool:
    """Цена продажи гриба (обновляет items.sell_price). Помечает admin_tuned."""
    conn = await get_db()
    cursor = await conn.execute("SELECT item_id FROM forest_mushrooms WHERE id = ?", (f_id,))
    row = await cursor.fetchone()
    if not row:
        return False
    await conn.execute("UPDATE items SET sell_price = ? WHERE id = ?", (int(sell_price), row['item_id']))
    await conn.execute("UPDATE forest_mushrooms SET admin_tuned = 1 WHERE id = ?", (f_id,))
    await conn.commit()
    return True


async def add_forest_mushroom(item_id: int, chance: int = 10) -> int | None:
    """Добавляет гриб в пул леса (или возвращает удалённый). Помечает admin_tuned."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT id FROM forest_mushrooms WHERE item_id = ?", (item_id,)
    )
    row = await cursor.fetchone()
    if row:
        f_id = row['id']
        await conn.execute(
            "UPDATE forest_mushrooms SET excluded = 0, chance = ?, admin_tuned = 1 WHERE id = ?",
            (int(chance), f_id)
        )
    else:
        cursor = await conn.execute(
            "INSERT INTO forest_mushrooms (item_id, chance, admin_tuned) VALUES (?, ?, 1)",
            (item_id, int(chance))
        )
        f_id = cursor.lastrowid
    await conn.commit()
    return f_id


async def remove_forest_mushroom(f_id: int) -> bool:
    """Убирает гриб из пула леса (мягкое удаление: excluded=1)."""
    conn = await get_db()
    cursor = await conn.execute(
        "UPDATE forest_mushrooms SET excluded = 1, admin_tuned = 1 WHERE id = ?", (f_id,)
    )
    await conn.commit()
    return cursor.rowcount > 0


async def create_forest_mushroom(name: str, description: str, sell_price: int,
                                 chance: int = 10, kind: str = "edible",
                                 photo_file_id: str = None,
                                 added_by: int = None) -> tuple:
    """Создаёт новый гриб леса: предмет (вне магазина) + запись пула.

    Возвращает (ok, result): True, {item_id, f_id} либо False, текст ошибки."""
    conn = await get_db()
    try:
        category = "consumable" if kind == "edible" else "resource"
        heal = 0
        cursor = await conn.execute(
            """INSERT INTO items (name, description, photo_file_id, price,
               sell_price, rarity, category, stock, added_by, market_ok)
               VALUES (?, ?, ?, ?, ?, 1, ?, -1, ?, 1)""",
            (name, description, photo_file_id, int(sell_price) * 2, int(sell_price),
             category, added_by)
        )
        item_id = cursor.lastrowid
        await conn.execute(
            "UPDATE items SET is_available = 0, heal = ? WHERE id = ?", (heal, item_id))
        cursor = await conn.execute(
            """INSERT INTO forest_mushrooms (item_id, chance, kind, photo_file_id, admin_tuned)
               VALUES (?, ?, ?, ?, 1)""",
            (item_id, int(chance), kind, photo_file_id)
        )
        f_id = cursor.lastrowid
        # v0.18.18: новый гриб сразу попадает в пул поляны (там полный набор).
        # На опушку его добавит админ кнопкой в редакторе зоны.
        await conn.execute(
            "INSERT OR IGNORE INTO forest_zone_pool (area, mushroom_id, chance) "
            "VALUES ('clearing', ?, ?)", (f_id, int(chance)))
        await conn.commit()
        return True, {"item_id": item_id, "f_id": f_id}
    except Exception:
        await conn.rollback()
        return False, "Не удалось создать гриб — проверь параметры."


# Зимние грибы и ягоды леса (решение владельца 2026-12-07). Формат гриба:
# (имя, описание, цена, казна, редкость, шанс в пуле %, тип, лечение в бою).
WINTER_MUSHROOM_SEEDS = [
    ("Трутовик берёзовый", "Трутовик с берёзы: плотный и тёплый, лечит в бою. Зимний гриб леса.",
     24, 4, 1, 18, "edible", 6),
    ("Зимний опёнок", "Опёнок, который растёт под снегом. Зимний гриб леса.",
     26, 5, 1, 15, "edible", 4),
    ("Чага", "Чёрный наплыв на берёзе: лесная лечебная добавка.",
     52, 9, 2, 10, "edible", 8),
    ("Вешенка устричная", "Вешенка с мягкой мякотью, растёт на стволах зимой.",
     64, 13, 2, 8, "edible", 10),
    ("Дрожалка оранжевая", "Яркая дрожалка с ветвей: редкая зимняя находка.",
     130, 22, 3, 6, "edible", 14),
    ("Шепот Ильмы", "Аурикулярия уховидная, которую в Нордхайме зовут Шепотом Ильмы. Самый редкий съедобный зимний гриб.",
     210, 38, 4, 3, "edible", 18),
    ("Чешуйчатка", "Ядовитый зимний гриб с чешуйчатой шляпкой. Есть нельзя.",
     18, 3, 2, 18, "toxic", 0),
    ("Ложноопёнок серо-жёлтый", "Ядовитый ложноопёнок, похожий на опёнка. Редкий и опасный.",
     40, 7, 3, 9, "toxic", 0),
    ("Галерина окаймлённая", "Смертельно ядовитый гриб. Супер редкий, только для ремесла.",
     90, 15, 4, 3, "toxic", 0),
]

# Зимние ягоды: (имя, описание, цена, казна, редкость, шанс в пуле %, тип).
WINTER_BERRY_SEEDS = [
    ("Брусника", "Брусника из зимнего леса. Съедобная: идёт на ягодный порошок.", 14, 7, 1, 30, "edible"),
    ("Клюква", "Клюква из болотистых низин. Съедобная: идёт на ягодный порошок.", 20, 10, 2, 18, "edible"),
    ("Можжевельник", "Можжевеловые ягоды с колючих кустов. Съедобные: идут на ягодный порошок.", 24, 12, 2, 12, "edible"),
    ("Боярышник", "Яркие ягоды боярышника: редкая зимняя находка. Идут на ягодный порошок и эссенцию.", 36, 18, 3, 5, "edible"),
    ("Паслён сладко-горький", "Ядовитая ягода. Есть нельзя, идёт на ядовитый ягодный порошок.", 20, 4, 2, 20, "toxic"),
    ("Бересклет бородавчатый", "Очень ядовитая ягода. Идёт на ядовитую ягодную эссенцию.", 80, 14, 4, 5, "toxic"),
]

# Ингредиенты переработки ягод и ядовитой грибной эссенции: (имя, описание, цена, казна, редкость).
WINTER_PROCESS_ITEM_SEEDS = [
    ("Ягодный порошок", "Сухой порошок из лесных ягод. Универсальный ингредиент для будущих рецептов.", 15, 5, 2),
    ("Ягодная эссенция", "Концентрат из редких ягод. Универсальный ингредиент для будущих рецептов.", 120, 45, 3),
    ("Ядовитый ягодный порошок", "Едкий порошок из ядовитых ягод. Ингредиент для ядов и ремесла.", 20, 6, 2),
    ("Ядовитая ягодная эссенция", "Концентрат из ядовитых ягод. Опасный ингредиент для особых рецептов.", 150, 50, 4),
    ("Ядовитая грибная эссенция", "Концентрат из ядовитых зимних грибов. Опасный ингредиент для особых рецептов.", 150, 50, 4),
]

WINTER_POOL_AREAS = ("glade", "clearing")
# На опушке зимой только базовые съедобные (редкость 1); остальное — на прогалине.
WINTER_GLADE_MUSHROOMS = ("Трутовик берёзовый", "Зимний опёнок")
WINTER_GLADE_BERRIES = ("Брусника",)


async def ensure_winter_forest() -> None:
    """Создаёт зимние грибы, ягоды и ингредиенты переработки и кладёт их в зимние пулы.

    Идемпотентно: что уже есть в каталоге, не трогается. Летние пулы не меняются:
    созданный гриб сначала попадает в летний пул поляны (так устроено в create_forest_mushroom),
    поэтому строки этого сезона удаляются сразу.
    """
    conn = await get_db()
    for name, desc, price, sell, rarity, chance, kind, heal in WINTER_MUSHROOM_SEEDS:
        existing = await get_item_by_name(name)
        if existing:
            continue
        ok, res = await create_forest_mushroom(name, desc, sell, chance=chance, kind=kind)
        if not ok:
            continue
        item_id, f_id = res["item_id"], res["f_id"]
        await update_item(item_id, price=price, rarity=rarity, heal=heal)
        await conn.execute("DELETE FROM forest_zone_pool WHERE mushroom_id = ? AND season = 'all'", (f_id,))
        for area in WINTER_POOL_AREAS:
            if area == "glade" and name not in WINTER_GLADE_MUSHROOMS:
                continue
            await add_forest_mushroom_to_zone(area, f_id, chance, season="winter")
    for name, desc, price, sell, rarity, chance, kind in WINTER_BERRY_SEEDS:
        if await get_item_by_name(name):
            continue
        item_id = await create_berry_item("clearing", name, sell, chance, description=desc, season="winter")
        if not item_id:
            continue
        await update_item(item_id, price=price, rarity=rarity)
        if name in WINTER_GLADE_BERRIES:
            await add_berry_to_zone("glade", item_id, chance, season="winter")
    for name, desc, price, sell, rarity in WINTER_PROCESS_ITEM_SEEDS:
        if await get_item_by_name(name):
            continue
        item_id = await add_item(name=name, description=desc, price=price, sell_price=sell,
                                 rarity=rarity, category="resource", stock=-1, added_by=0,
                                 ap_cost=0, damage=0, heal=0, market_ok=0)
        await update_item(item_id, is_available=0)
    await conn.commit()


async def ensure_glade_basic_only() -> None:
    """Однократно: опушка — только базовые грибы и ягоды, без ядовитого.

    Чистит пул опушки в уже засеянной базе: ядовитые грибы (летом и зимой), зимние грибы
    не из базового набора и зимние ягоды, кроме базовых. Прогалина не меняется.
    """
    if await get_setting("glade_basic_only_v1"):
        return
    conn = await get_db()
    await conn.execute(
        "DELETE FROM forest_zone_pool WHERE area = 'glade' AND mushroom_id IN "
        "(SELECT id FROM forest_mushrooms WHERE kind = 'toxic')")
    mph = ",".join("?" * len(WINTER_GLADE_MUSHROOMS))
    await conn.execute(
        "DELETE FROM forest_zone_pool WHERE area = 'glade' AND season = 'winter' AND mushroom_id IN "
        f"(SELECT fm.id FROM forest_mushrooms fm JOIN items i ON i.id = fm.item_id WHERE i.name NOT IN ({mph}))",
        WINTER_GLADE_MUSHROOMS)
    bph = ",".join("?" * len(WINTER_GLADE_BERRIES))
    await conn.execute(
        "DELETE FROM forest_berry_zone WHERE area = 'glade' AND season = 'winter' AND item_id IN "
        f"(SELECT id FROM items WHERE name NOT IN ({bph}))",
        WINTER_GLADE_BERRIES)
    await conn.commit()
    chances = {seed[0]: seed[5] for seed in WINTER_BERRY_SEEDS}
    for name in WINTER_GLADE_BERRIES:
        item = await get_item_by_name(name)
        if item:
            await add_berry_to_zone("glade", item["id"], chances[name], season="winter")
    await set_setting("glade_basic_only_v1", "1")


FRIED_FIREWOOD_HEAL_PCT = 15
FRIED_FIREWOOD_SELL_BONUS = 10
FRIED_PREFIXES_DB = ("Жареный ", "Жареная ", "Жареное ", "Жареные ")


async def ensure_fried_firewood_v1() -> None:
    """Однократно: жареные блюда требуют пак дров, лечат на 15% сильнее и продаются на +10 НМ.

    Меняет рецепты кухни с результатом «Жареный/Жареная/Жареное/Жареные» (добавляет 1 пак дров)
    и предметы этих блюд (heal +15%, sell_price +10). Пироги и настойки не трогаются.
    """
    if await get_setting("fried_firewood_v1"):
        return
    conn = await get_db()
    rows = await (await conn.execute(
        "SELECT id, result_item_name, ingredients FROM recipes WHERE required_expansion = 'kitchen'")).fetchall()
    for r in rows:
        if not (r["result_item_name"] or "").startswith(FRIED_PREFIXES_DB):
            continue
        ings = json.loads(r["ingredients"] or "[]")
        if any(i[0] == config.LOGGING_FIREWOOD_NAME for i in ings):
            continue
        ings.append([config.LOGGING_FIREWOOD_NAME, 1])
        await conn.execute(
            "UPDATE recipes SET ingredients = ? WHERE id = ?",
            (json.dumps(ings, ensure_ascii=False), r["id"]))
    items = await (await conn.execute("SELECT id, name, heal, sell_price FROM items")).fetchall()
    for it in items:
        if not it["name"].startswith(FRIED_PREFIXES_DB):
            continue
        heal = round(int(it["heal"] or 0) * (100 + FRIED_FIREWOOD_HEAL_PCT) / 100)
        await conn.execute(
            "UPDATE items SET heal = ?, sell_price = ? WHERE id = ?",
            (heal, int(it["sell_price"] or 0) + FRIED_FIREWOOD_SELL_BONUS, it["id"]))
    await conn.commit()
    await set_setting("fried_firewood_v1", "1")


KITCHEN_FIREWOOD_V2_NAMES = (
    "Леденец из ягод", "Малая настойка здоровья", "Предания предков", "Рыбный пирог",
    "Сварить яд", "Тыквенный пирог", "Улучшенная настойка здоровья",
    "Универсальный бодрящий настой", "Энергетик",
)


async def ensure_kitchen_recipes_v2() -> None:
    """Однократно: пак дров в рецептах кухни (пироги, настойки, энергетик, леденец).

    «Сварить яд»: вместо мухомора и бледной поганки — 3 ядовитого грибного порошка и 1 ядовитая грибная эссенция.
    """
    if await get_setting("kitchen_firewood_v2"):
        return
    conn = await get_db()
    for name in KITCHEN_FIREWOOD_V2_NAMES:
        row = await (await conn.execute("SELECT id, ingredients FROM recipes WHERE name = ?", (name,))).fetchone()
        if not row:
            continue
        if name == "Сварить яд":
            ings = [
                ["Бутылка чистой воды", 1],
                ["Ядовитый грибной порошок", 3],
                ["Ядовитая грибная эссенция", 1],
                [config.LOGGING_FIREWOOD_NAME, 1],
            ]
        else:
            ings = json.loads(row["ingredients"] or "[]")
            if any(i[0] == config.LOGGING_FIREWOOD_NAME for i in ings):
                continue
            ings.append([config.LOGGING_FIREWOOD_NAME, 1])
        await conn.execute(
            "UPDATE recipes SET ingredients = ? WHERE id = ?",
            (json.dumps(ings, ensure_ascii=False), row["id"]))
    await conn.commit()
    await set_setting("kitchen_firewood_v2", "1")


RETIRED_RECIPE_REFUND = 50  # НМ за каждый выученный и снятый рецепт (решение владельца 2026-12-09)
RETIRED_FRIED_FISH_MEAT = (
    "Жареный сиг", "Жареный муксун", "Жареный чир", "Жареный налим", "Жареный сом",
    "Жареный угорь", "Жареная форель", "Жареное мясо кабана", "Жареное мясо моллюска",
)


async def retire_fried_fish_meat_recipes() -> None:
    """Скрывает старые рецепты жареной рыбы и мяса (решение владельца 2026-12-09).

    Рецепт и предмет «Рецепт: …» выставляются недоступными (строки не удаляются), а у пилотов
    удаляются выученные рецепты (user_recipes). Крафт, уже лежащий на руках, остаётся.
    Однократно: флаг retired_fried_fish_meat_v1.
    """
    if await get_setting("retired_fried_fish_meat_v1"):
        return
    conn = await get_db()
    recipe_ids = {}
    refund: dict[int, int] = {}
    for name in RETIRED_FRIED_FISH_MEAT:
        recipe = await (await conn.execute("SELECT id FROM recipes WHERE name = ?", (name,))).fetchone()
        if recipe:
            recipe_ids[name] = recipe["id"]
            holders = await (await conn.execute(
                "SELECT user_id FROM user_recipes WHERE recipe_id = ?", (recipe["id"],))).fetchall()
            for h in holders:
                refund[h["user_id"]] = refund.get(h["user_id"], 0) + RETIRED_RECIPE_REFUND
    total = sum(refund.values())
    if total > await get_treasury_balance():
        # Казна не покрывает компенсацию: ничего не меняем, миграция повторится на следующем старте.
        print(f"retire_fried_fish_meat: казна {await get_treasury_balance()} < {total}, отложено")
        return
    for name, rid in recipe_ids.items():
        await conn.execute("UPDATE recipes SET is_available = 0 WHERE id = ?", (rid,))
    for name in RETIRED_FRIED_FISH_MEAT:
        await conn.execute(
            "UPDATE items SET is_available = 0 WHERE name = ? AND category = 'recipes'",
            (RECIPE_ITEM_PREFIX + name,))
    await conn.commit()
    await _pay_retired_recipe_refunds(refund, recipe_ids.values(),
                                      "Компенсация за снятый рецепт жареной рыбы/мяса")
    await set_setting("retired_fried_fish_meat_v1", "1")


async def _pay_retired_recipe_refunds(refund: dict, recipe_ids, reason: str) -> None:
    """Выплата компенсации по одному пилоту: деньги и удаление его рецептов идут парой.

    Если выплата падает на середине, уже оплаченные пилоты свои рецепты потеряли,
    а неоплаченные их сохранили — повторный запуск миграции доплатит только им.
    """
    conn = await get_db()
    ids = list(recipe_ids)
    for uid, amount in refund.items():
        await transfer_from_treasury(uid, amount, reason)
        if ids:
            await conn.execute(
                f"DELETE FROM user_recipes WHERE user_id = ? AND recipe_id IN ({','.join('?' * len(ids))})",
                (uid, *ids))
        await conn.commit()


RETIRED_FRIED_MUSHROOMS = (
    "Жареный опёнок", "Жареный подберёзовик", "Жареные лисички",
    "Жареный белый гриб", "Жареный гиропор", "Жареный ежовик гребенчатый",
)


async def retire_fried_mushrooms() -> None:
    """Скрывает простые жареные грибы (решение владельца 2026-12-09): у пилотов рецепты удаляются,
    компенсация 50 НМ за каждый рецепт из казны. Если казны не хватает — миграция откладывается.
    Однократно: флаг retired_fried_mushrooms_v1."""
    if await get_setting("retired_fried_mushrooms_v1"):
        return
    conn = await get_db()
    recipe_ids, refund = {}, {}
    for name in RETIRED_FRIED_MUSHROOMS:
        recipe = await (await conn.execute("SELECT id FROM recipes WHERE name = ?", (name,))).fetchone()
        if recipe:
            recipe_ids[name] = recipe["id"]
            for h in await (await conn.execute(
                    "SELECT user_id FROM user_recipes WHERE recipe_id = ?", (recipe["id"],))).fetchall():
                refund[h["user_id"]] = refund.get(h["user_id"], 0) + RETIRED_RECIPE_REFUND
    total = sum(refund.values())
    if total > await get_treasury_balance():
        print(f"retire_fried_mushrooms: казна не покрывает {total}, отложено")
        return
    for name, rid in recipe_ids.items():
        await conn.execute("UPDATE recipes SET is_available = 0 WHERE id = ?", (rid,))
    for name in RETIRED_FRIED_MUSHROOMS:
        await conn.execute(
            "UPDATE items SET is_available = 0 WHERE name = ? AND category = 'recipes'",
            (RECIPE_ITEM_PREFIX + name,))
    await conn.commit()
    await _pay_retired_recipe_refunds(refund, recipe_ids.values(),
                                      "Компенсация за снятый рецепт жареного гриба")
    await set_setting("retired_fried_mushrooms_v1", "1")


async def ensure_cooked_base_dishes() -> None:
    """Создаёт предметы шести базовых блюд и синхронизирует лечение и цены с COOKED_BASE_DISHES.

    Вызывается при каждом старте: правка значений в одной таблице меняет и предмет, и рецепт.
    Блюда крафтятся на кухне, в магазин напрямую не выставляются (is_available = 0).
    """
    conn = await get_db()
    for name, vals in COOKED_BASE_DISHES.items():
        item = await get_item_by_name(name)
        if item is None:
            item_id = await add_item(
                name=name, description=f"Блюдо кухни: {name}. Лечит в бою подземелья.",
                price=vals["price"], sell_price=vals["sell"], rarity=1, category="consumable",
                stock=-1, added_by=0, ap_cost=0, damage=0, heal=vals["heal"], market_ok=1)
            await update_item(item_id, is_available=0)
        else:
            await conn.execute(
                "UPDATE items SET heal = ?, price = ?, sell_price = ?, category = 'consumable' WHERE name = ?",
                (vals["heal"], vals["price"], vals["sell"], name))
    if await get_item_by_name(config.ARTEL_SOUP_NAME) is None:
        item_id = await add_item(
            name=config.ARTEL_SOUP_NAME,
            description="Похлёбка артели: съешь, и рубка деревьев −2 ОД на 10 попыток.",
            price=0, sell_price=0, rarity=2, category="consumable",
            stock=-1, added_by=0, ap_cost=0, damage=0, heal=0, market_ok=0)
        await update_item(item_id, is_available=0)
    await conn.commit()


async def get_forest_mushroom_candidates():
    """Расходники/ресурсы (вне магазина), которых ещё нет в пуле леса, —
    для кнопки «➕ Добавить гриб»."""
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT i.id, i.name, i.sell_price, i.rarity, i.category
        FROM items i
        WHERE i.category IN ('resource', 'consumable')
          AND i.is_available = 0
          AND i.id NOT IN (SELECT item_id FROM forest_mushrooms WHERE excluded = 0)
        ORDER BY i.name
    """)
    return await cursor.fetchall()


# ============ ВРАГИ ЛЕСА И РЫБАЛКИ (единый админ-редактор) ============
# Набор колонок у forest_enemies и fishing_enemies одинаковый, поэтому все
# запросы идут через общие функции с ключом источника ('forest' / 'fishing').
# Враги подземелья остаются в dungeon_enemies — их боевой код не трогаем.

ENEMY_SOURCE_TABLES = {"forest": "forest_enemies", "fishing": "fishing_enemies",
                       "mine": "mine_enemies", "logging": "logging_enemies",
                       "firelab": "firelab_enemies", "newyear": "newyear_enemies"}

# Поля врага, которые админ правит через бота.
SOURCE_ENEMY_FIELDS = ("name", "hp", "dmg_min", "dmg_max", "dodge", "armor",
                       "loss_ap", "bleed_chance", "bleed_dmg", "chance",
                       "pity_target", "reward_nm", "description", "image",
                       "photo_key", "enabled", "spot", "on_hit_effects")

ENEMY_SEED_FIELDS = ("key", "spot", "name", "hp", "dmg_min", "dmg_max", "dodge",
                     "loss_ap", "bleed_chance", "bleed_dmg", "chance",
                     "pity_target", "reward_nm", "description", "photo_key",
                     "on_hit_effects", "armor")


def _enemy_source_table(source: str) -> str:
    table = ENEMY_SOURCE_TABLES.get(source)
    if not table:
        raise ValueError(f"Неизвестный источник врагов: {source}")
    return table


async def _ensure_tree_tables(conn):
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS fire_tree_ledger (user_id INTEGER NOT NULL, "
        "item_name TEXT NOT NULL, collected INTEGER NOT NULL DEFAULT 0, "
        "donated INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (user_id, item_name))")
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS fire_tree_talisman (user_id INTEGER PRIMARY KEY)")


async def get_tree_ledger(user_id: int) -> dict:
    """{название: {'collected': n, 'donated': n}} для пожертвований Древу."""
    conn = await get_db()
    await _ensure_tree_tables(conn)
    cur = await conn.execute(
        "SELECT item_name, collected, donated FROM fire_tree_ledger WHERE user_id = ?", (user_id,))
    return {r["item_name"]: {"collected": r["collected"], "donated": r["donated"]}
            for r in await cur.fetchall()}


def _tree_need(name: str) -> int:
    for item, need in config.FIRE_TREE_DONATION:
        if item == name:
            return int(need)
    return 0


async def tree_collect_allowed(user_id: int, name: str) -> bool:
    """Можно ли ещё добыть предмет пожертвования: только во время события и не больше требуемого."""
    if name not in config.FIRE_DONATION_ONLY:
        return True
    if not fire_event_active():
        return False
    ledger = await get_tree_ledger(user_id)
    return ledger.get(name, {}).get("collected", 0) < _tree_need(name)


async def tree_record_collect(user_id: int, name: str) -> None:
    """Учитывает добытый предмет пожертвования (если он такой)."""
    if name not in config.FIRE_DONATION_ONLY:
        return
    conn = await get_db()
    await _ensure_tree_tables(conn)
    await conn.execute(
        "INSERT INTO fire_tree_ledger (user_id, item_name, collected) VALUES (?, ?, 1) "
        "ON CONFLICT(user_id, item_name) DO UPDATE SET collected = collected + 1",
        (user_id, name))
    await conn.commit()


async def tree_donation_progress(user_id: int) -> dict:
    """Прогресс пожертвований: {название: (сдано, нужно)} и флаг, получен ли талисман."""
    ledger = await get_tree_ledger(user_id)
    prog = {name: (ledger.get(name, {}).get("donated", 0), need)
            for name, need in config.FIRE_TREE_DONATION}
    conn = await get_db()
    await _ensure_tree_tables(conn)
    cur = await conn.execute("SELECT 1 FROM fire_tree_talisman WHERE user_id = ?", (user_id,))
    return {"items": prog, "talisman": bool(await cur.fetchone())}


async def tree_donate(user_id: int, name: str, qty: int = 1):
    """Сдаёт предмет дереву. Когда сданы все требуемые — выдаёт талисман памяти один раз.

    Возвращает (ok, сообщение, талисман_выдан_сейчас).
    """
    need = _tree_need(name)
    if need <= 0:
        return False, "Этот предмет древу не нужен.", False
    conn = await get_db()
    await _ensure_tree_tables(conn)
    cur = await conn.execute("SELECT 1 FROM fire_tree_talisman WHERE user_id = ?", (user_id,))
    if await cur.fetchone():
        return False, "Ты уже всё пожертвовал — талисман памяти получен.", False
    ledger = await get_tree_ledger(user_id)
    donated = ledger.get(name, {}).get("donated", 0)
    left = need - donated
    if left <= 0:
        return False, f"«{name}» уже сдано полностью.", False
    item = await get_item_by_name(name)
    inv = await get_inventory_item(user_id, item["id"]) if item else None
    have = int(inv["quantity"] or 0) if inv else 0
    qty = min(int(qty), left, have)
    if qty <= 0:
        return False, f"У тебя нет «{name}».", False
    await remove_inventory_item(user_id, item["id"], qty)
    await conn.execute(
        "INSERT INTO fire_tree_ledger (user_id, item_name, donated) VALUES (?, ?, ?) "
        "ON CONFLICT(user_id, item_name) DO UPDATE SET donated = donated + ?",
        (user_id, name, qty, qty))
    await conn.commit()
    progress = await tree_donation_progress(user_id)
    granted = False
    if all(d >= n for d, n in progress["items"].values()):
        tal = await get_item_by_name(config.FIRE_TALISMAN_NAME)
        if tal:
            await add_inventory_item(user_id, tal["id"], 1)
            await conn.execute("INSERT OR IGNORE INTO fire_tree_talisman (user_id) VALUES (?)",
                               (user_id,))
            await conn.commit()
            granted = True
    return True, f"Сдано: {qty} × {name}.", granted


async def get_talisman_regen(user_id: int) -> int:
    """Регенерация за ход от надетого талисмана памяти (0, если не надет)."""
    eq = await get_equipment(user_id)
    item_id = eq.get("talisman")
    if not item_id:
        return 0
    item = await get_item(item_id)
    if item and item["name"] == config.FIRE_TALISMAN_NAME:
        return int(config.FIRE_TALISMAN_REGEN)
    return 0


async def ensure_fire_tree_items():
    """Предметы пожертвования и талисмана: скрыты, без цены продажи, не на рынке.

    Испорченная еда: прежнее имя «Испорченная рыба» переименовываем в общее.
    """
    conn = await get_db()
    specs = (
        (config.FIRE_MUSHROOM_NAME, "Огненный гриб леса. Можно только пожертвовать Древу.", "resource"),
        (config.FIRE_BERRY_NAME, "Горсть Пылающих ягод. Можно только пожертвовать Древу.", "resource"),
        (config.FIRE_ORE_NAME, "Пламенная руда из шахты. Можно только пожертвовать Древу.", "resource"),
    )
    for name, desc, cat in specs:
        if not await get_item_by_name(name):
            await add_item(name=name, description=desc, price=0, sell_price=0, rarity=2,
                           category=cat, stock=-1, added_by=0, ap_cost=0, damage=0, heal=0)
        await conn.execute(
            "UPDATE items SET sell_price = 0, market_ok = 0, is_available = 0 WHERE name = ?",
            (name,))
    if not await get_item_by_name(config.FIRE_TALISMAN_NAME):
        await add_item(name=config.FIRE_TALISMAN_NAME,
                       description="Талисман памяти: маленький кулон-дерево. +1 регенерация за ход, "
                                   "пока надет. Получается один раз за пожертвования Древу.",
                       price=0, sell_price=0, rarity=3, category="equipment", stock=-1,
                       added_by=0, ap_cost=0, damage=0, heal=0, armor=0)
    tal = await get_item_by_name(config.FIRE_TALISMAN_NAME)
    await conn.execute(
        "UPDATE items SET equip_slot = 'talisman', sell_price = 0, market_ok = 0, "
        "is_available = 0 WHERE id = ?", (tal["id"],))
    await conn.commit()


BEAR_REF = "bear"


def _berry_ref(item_id: int) -> str:
    return f"item:{int(item_id)}"


async def ensure_forest_berry_pool():
    """Таблица ягод поиска по зонам (как у грибов): шансы правит админ. Засев — один раз."""
    conn = await get_db()
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS forest_berry_zone (area TEXT NOT NULL, season TEXT NOT NULL DEFAULT 'all', "
        "ref TEXT NOT NULL, item_id INTEGER, chance INTEGER NOT NULL DEFAULT 0, "
        "admin_tuned INTEGER NOT NULL DEFAULT 0, PRIMARY KEY (area, season, ref))")
    await _migrate_forest_pool_seasons(conn)
    if not await get_setting("forest_berry_pool_v1"):
        for area, entries in config.FOREST_BERRY_TABLE.items():
            for name, pct in entries:
                if name == "bear":
                    await conn.execute(
                        "INSERT OR IGNORE INTO forest_berry_zone (area, ref, item_id, chance) "
                        "VALUES (?, ?, NULL, ?)", (area, BEAR_REF, int(pct)))
                    continue
                item = await get_item_by_name(name)
                if item:
                    await conn.execute(
                        "INSERT OR IGNORE INTO forest_berry_zone (area, ref, item_id, chance) "
                        "VALUES (?, ?, ?, ?)", (area, _berry_ref(item["id"]), item["id"], int(pct)))
        await conn.commit()
        await set_setting("forest_berry_pool_v1", "1")
    # Медведь: включаем один раз; после этого админ решает сам (флаг в настройках).
    if not await get_setting("bear_enabled_v1"):
        await conn.execute("UPDATE forest_enemies SET enabled = 1 WHERE key = 'bear'")
        await conn.commit()
        await set_setting("bear_enabled_v1", "1")


async def ensure_fire_mushroom_pool():
    """Огненный гриб — на прогалину с весом 15; по 1 снимаем с пяти самых редких грибов. Один раз.

    Пустота на прогалине — 0% (см. FOREST_EMPTY_BY_AREA): её 10% уходят грибу, остальные 5% — редким.
    """
    if await get_setting("fire_mushroom_pool_v1"):
        return
    item = await get_item_by_name(config.FIRE_MUSHROOM_NAME)
    if not item:
        return
    conn = await get_db()
    await conn.execute(
        "INSERT OR IGNORE INTO forest_mushrooms (item_id, chance, kind, admin_tuned) "
        "VALUES (?, 15, 'toxic', 1)", (item["id"],))
    fm = await (await conn.execute(
        "SELECT id, excluded FROM forest_mushrooms WHERE item_id = ?", (item["id"],))).fetchone()
    if fm["excluded"]:
        await set_setting("fire_mushroom_pool_v1", "1")
        return
    await conn.execute(
        "INSERT OR IGNORE INTO forest_zone_pool (area, mushroom_id, chance) VALUES ('clearing', ?, 15)",
        (fm["id"],))
    rare = await (await conn.execute(
        "SELECT zp.mushroom_id FROM forest_zone_pool zp WHERE zp.area = 'clearing' "
        "AND zp.mushroom_id != ? ORDER BY zp.chance ASC, zp.mushroom_id LIMIT 5", (fm["id"],))).fetchall()
    for row in rare:
        await conn.execute(
            "UPDATE forest_zone_pool SET chance = MAX(0, chance - 1) "
            "WHERE area = 'clearing' AND mushroom_id = ?", (row["mushroom_id"],))
    await conn.commit()
    await set_setting("fire_mushroom_pool_v1", "1")


async def get_berry_pool(area: str, season: str = "all") -> list:
    """Строки пула ягод зоны за сезон (admin): [{'ref', 'name', 'chance', 'item_id'}] в порядке добавления."""
    conn = await get_db()
    cur = await conn.execute(
        "SELECT z.ref, z.item_id, z.chance, i.name FROM forest_berry_zone z "
        "LEFT JOIN items i ON i.id = z.item_id WHERE z.area = ? AND z.season = ? ORDER BY z.rowid",
        (area, season))
    return _berry_rows(await cur.fetchall())


async def get_berry_pool_now(area: str) -> list:
    """Пул ягод для сбора сейчас: список текущего сезона, а если его нет — общий."""
    season = _season_now()
    conn = await get_db()
    sql = ("SELECT z.ref, z.item_id, z.chance, i.name FROM forest_berry_zone z "
           "LEFT JOIN items i ON i.id = z.item_id WHERE z.area = ? AND z.season = ? ORDER BY z.rowid")
    rows = await (await conn.execute(sql, (area, season))).fetchall()
    # Зимой — только свои ягоды (пустой список = ягод нет). В остальные сезоны — общий, если своего нет.
    if not rows and season != "winter":
        rows = await (await conn.execute(sql, (area, "all"))).fetchall()
    return _berry_rows(rows)


def _berry_rows(rows) -> list:
    out = []
    for r in rows:
        name = "Медведь" if r["ref"] == BEAR_REF else (r["name"] or f"#{r['item_id']}")
        out.append({"ref": r["ref"], "name": name, "chance": int(r["chance"] or 0),
                    "item_id": r["item_id"]})
    return out


async def berry_zone_total(area: str, season: str = "all") -> int:
    return sum(r["chance"] for r in await get_berry_pool(area, season))


async def set_berry_chance(area: str, ref: str, chance: int, season: str = "all") -> bool:
    conn = await get_db()
    cur = await conn.execute(
        "UPDATE forest_berry_zone SET chance = ?, admin_tuned = 1 "
        "WHERE area = ? AND season = ? AND ref = ?",
        (max(0, min(100, int(chance))), area, season, ref))
    await conn.commit()
    return cur.rowcount > 0


async def add_berry_to_zone(area: str, item_id: int, chance: int, season: str = "all") -> bool:
    conn = await get_db()
    cur = await conn.execute(
        "INSERT OR IGNORE INTO forest_berry_zone (area, season, ref, item_id, chance, admin_tuned) "
        "VALUES (?, ?, ?, ?, ?, 1)",
        (area, season, _berry_ref(item_id), item_id, max(0, min(100, int(chance)))))
    await conn.commit()
    return cur.rowcount > 0


async def remove_berry_from_zone(area: str, ref: str, season: str = "all") -> bool:
    conn = await get_db()
    cur = await conn.execute(
        "DELETE FROM forest_berry_zone WHERE area = ? AND season = ? AND ref = ?", (area, season, ref))
    await conn.commit()
    return cur.rowcount > 0


async def get_berry_candidates(area: str, season: str = "all") -> list:
    """Ресурсы, которых ещё нет в пуле зоны за сезон (для «Добавить из списка»)."""
    conn = await get_db()
    cur = await conn.execute(
        "SELECT id, name, sell_price FROM items WHERE category = 'resource' "
        "AND id NOT IN (SELECT item_id FROM forest_berry_zone WHERE area = ? AND season = ? "
        "AND item_id IS NOT NULL) ORDER BY name", (area, season))
    return await cur.fetchall()


async def create_berry_item(area: str, name: str, sell_price: int, chance: int,
                            description: str = None, added_by: int = None, season: str = "all") -> int:
    """Создаёт новую ягоду: ресурс вне магазина, цена продажи 0 (только пожертвование не нужно).
    Добавляет в пул зоны. Возвращает id предмета или 0, если такое имя уже есть."""
    if await get_item_by_name(name):
        return 0
    await add_item(name=name, description=description or "Ягода леса.", price=0,
                   sell_price=int(sell_price), rarity=1, category="resource", stock=-1,
                   added_by=added_by, ap_cost=0, damage=0, heal=0)
    item = await get_item_by_name(name)
    conn = await get_db()
    await conn.execute("UPDATE items SET is_available = 0, market_ok = 0 WHERE id = ?", (item["id"],))
    await conn.commit()
    await add_berry_to_zone(area, item["id"], chance, season)
    return int(item["id"])


async def ensure_forest_berry_items():
    """Ягоды (горсть) и шкура медведя: предметы-ресурсы вне магазина. Идемпотентно."""
    # (имя, описание, цена продажи, редкость). Ягоды — обычные (r1), шкура
    # медведя — трофей уровня шкур кабана/волка (r3).
    specs = (
        (config.FOREST_BERRY_BLUEBERRY, "Горсть спелой черники из леса.", 3, 1),
        (config.FOREST_BERRY_RASPBERRY, "Горсть лесной малины — растёт глубже в лесу.", 5, 1),
        (config.FOREST_BERRY_STRAWBERRY, "Горсть душистой земляники — редкая находка прогалины.", 8, 1),
        (config.FOREST_BEAR_SKIN_NAME, "Шкура медведя — трофей из леса.", 40, 3),
    )
    conn = await get_db()
    for name, desc, sell, rarity in specs:
        if not await get_item_by_name(name):
            await add_item(name=name, description=desc, price=sell * 2, sell_price=sell,
                           rarity=rarity, category="resource", stock=-1, added_by=0,
                           ap_cost=0, damage=0, heal=0)
        await conn.execute("UPDATE items SET is_available = 0 WHERE name = ?", (name,))
    await conn.commit()


async def ensure_clan_cape_item():
    """Клановая накидка: экипировка слота «Клановая накидка». Продаётся в клановой
    лавке (админ добавляет её туда), в общей лавке не появляется."""
    name = config.CLAN_CAPE_NAME
    if not await get_item_by_name(name):
        await add_item(name=name,
                       description="Клановая накидка: носится на плечах, знак клана. "
                                   "Покупается в клановой лавке.",
                       price=0, sell_price=0, rarity=2, category="equipment", stock=-1,
                       added_by=0, ap_cost=0, damage=0, heal=0, armor=0)
    item = await get_item_by_name(name)
    conn = await get_db()
    await conn.execute(
        "UPDATE items SET equip_slot = 'clan_cape', dodge_bonus = ?, is_available = 0 WHERE id = ?",
        (int(config.CLAN_CAPE_DODGE), item['id']))
    await conn.commit()


async def ensure_berry_candy_recipe():
    """Рецепт «Леденец из ягод»: черника + малина + сахар. Создаётся скрытым:
    открывает и продаёт его админ в менеджере рецептов. Свиток тоже скрыт."""
    name = "Леденец из ягод"
    ings = [[config.FOREST_BERRY_BLUEBERRY, 1], [config.FOREST_BERRY_RASPBERRY, 1],
            [config.FIRE_SUGAR_NAME, 1]]
    conn = await get_db()
    if not await (await conn.execute("SELECT id FROM recipes WHERE name = ?", (name,))).fetchone():
        await conn.execute(
            "INSERT INTO recipes (name, description, result_item_name, result_quantity, "
            "required_expansion, required_level, ingredients, ap_cost, production_time, "
            "rarity, is_available) VALUES (?, ?, ?, 1, 'kitchen', 1, ?, 2, 30, 2, 0)",
            (name, "Праздничный леденец из черники, малины и сахара.",
             config.FIRE_LAB_CANDY_NAME, json.dumps(ings, ensure_ascii=False)))
        await conn.commit()
    scroll_name = RECIPE_ITEM_PREFIX + name
    if not await get_item_by_name(scroll_name):
        await add_item(name=scroll_name,
                       description="📜 Обучает рецепту: Леденец из ягод.",
                       price=0, sell_price=0, rarity=2, category="recipes", stock=-1,
                       added_by=0, ap_cost=0, damage=0, heal=0)
    await conn.execute(
        "UPDATE items SET is_available = 0 WHERE name = ? AND category = 'recipes'",
        (scroll_name,))
    # «Предания предков» — только награда достижения «Рыбак древних», в магазине не продаётся.
    await conn.execute(
        "UPDATE items SET is_available = 0 WHERE name = ? AND category = 'recipes'",
        (RECIPE_ITEM_PREFIX + config.FIRE_PREDKI_NAME,))
    await conn.commit()


# Праздничные блюда для достижения «Повар Круговорота»: 2 пирога и леденец.
FIRE_COOK_ACH_KEY = "fire_cook"
FIRE_COOK_RESULTS = (config.FIRE_LAB_PIE_NAME, "Рыбный пирог", config.FIRE_LAB_CANDY_NAME)


async def track_fire_cook(user_id: int, result_name: str) -> int:
    """Учитывает сделанное праздничное блюдо (каждый вид один раз). Возвращает
    уровень достижения «Повар Круговорота» (0, если ещё не выдано)."""
    if result_name not in FIRE_COOK_RESULTS:
        return 0
    conn = await get_db()
    await conn.execute(
        "CREATE TABLE IF NOT EXISTS fire_cook_crafts (user_id INTEGER NOT NULL, "
        "result TEXT NOT NULL, PRIMARY KEY (user_id, result))")
    await conn.execute(
        "INSERT OR IGNORE INTO fire_cook_crafts (user_id, result) VALUES (?, ?)",
        (user_id, result_name))
    await conn.commit()
    cur = await conn.execute(
        "SELECT COUNT(*) AS c FROM fire_cook_crafts WHERE user_id = ?", (user_id,))
    count = int((await cur.fetchone())['c'])
    lvl, _n, _ = await set_achievement_progress(user_id, FIRE_COOK_ACH_KEY, count)
    return lvl


async def get_accessory_bonus(user_id: int) -> dict:
    """Броня талисмана и клановой накидки. Их уклонение (dodge_bonus) уже учтено
    в get_player_dodge (все надетые предметы), а броня считается только по слотам
    головы/тела/рук/ног — поэтому здесь добираем только броню аксессуаров."""
    eq = await get_equipment(user_id)
    out = {"armor": 0}
    for slot in ("talisman", "clan_cape"):
        item_id = eq.get(slot)
        if not item_id:
            continue
        item = await get_item(item_id)
        if not item:
            continue
        out["armor"] += int(item["armor"] or 0)
    return out


async def ensure_forest_enemies():
    """Идемпотентно засевает врагов леса (кабан и Белый Волк Севера).

    Правившие админом строки (admin_tuned=1) не перезаписываются. Отдельно
    мигрируем legacy-шанс кабана: раньше он жёстко равнялся 100/PITY (8.33%) —
    если значение всё ещё равно этому дефолту, ставим новый базовый шанс
    (config.FOREST_BOAR_CHANCE), не трогая ручные правки. Убираем legacy-строку
    серого волка (key='wolf'): его заменил Белый Волк Севера (key='white_wolf').
    """
    await ensure_forest_items()
    await ensure_forest_berry_items()
    await ensure_clan_cape_item()
    await ensure_berry_candy_recipe()
    await ensure_fire_tree_items()
    await ensure_forest_berry_pool()
    await ensure_fire_mushroom_pool()
    conn = await get_db()
    await conn.execute("DELETE FROM forest_enemies WHERE key = 'wolf'")
    await conn.commit()
    created_boar = await _ensure_source_enemies("forest", FOREST_BOAR_SEED)
    created_wolf = await _ensure_source_enemies("forest", FOREST_WHITE_WOLF_SEED)
    created_bear = await _ensure_source_enemies("forest", config.FOREST_BEAR_SEED)
    created = created_boar or created_wolf or created_bear
    legacy_chance = round(100 / config.FOREST_BOAR_PITY_TARGET, 2)
    await conn.execute(
        "UPDATE forest_enemies SET chance = ? "
        "WHERE key = 'boar' AND ROUND(chance, 2) = ?",
        (config.FOREST_BOAR_CHANCE, legacy_chance))
    await conn.commit()
    return created


async def ensure_firelab_enemies() -> bool:
    """Идемпотентно засевает врагов Огненного Лабиринта (4 обычных + босс).

    ENEMY_SEED_FIELDS не знает колонку armor — после посева дотягиваем её
    отдельным UPDATE (только нетронутые админом строки admin_tuned=0).
    """
    conn = await get_db()
    created = False
    for seed in getattr(config, "FIRELAB_ENEMY_SEEDS", ()):
        ok = await _ensure_source_enemies("firelab", seed)
        created = created or ok
        armor = int(seed.get("armor") or 0)
        await conn.execute(
            "UPDATE firelab_enemies SET armor = ? WHERE key = ? AND admin_tuned = 0",
            (armor, seed.get("key")))
        await _fill_empty_source_drops("firelab", seed)
    await conn.commit()
    return created


async def _fill_empty_source_drops(source: str, seed: dict):
    """Досеивает дропы из сида, если у строки врага список пуст.

    Нужно для врагов, созданных раньше своих предметов: тогда в сиде предмет
    не находился по имени и дроп не записался. Пустой список у этих врагов
    не задуман, поэтому метка admin_tuned здесь не защищает; непустой список
    (правка админа) не трогается.
    """
    conn = await get_db()
    table = _enemy_source_table(source)
    cur = await conn.execute(
        f"SELECT id, drops, admin_tuned FROM {table} WHERE key = ?", (seed.get("key"),))
    row = await cur.fetchone()
    if not row:
        return
    if (row['drops'] or '[]').strip() not in ('', '[]'):
        return
    drops = []
    for item_name, chance in seed.get("loot") or ():
        item = await get_item_by_name(item_name)
        if item:
            drops.append({"item_id": item['id'], "chance": round(float(chance) / 100, 4), "qty": 1})
    if drops:
        await conn.execute(f"UPDATE {table} SET drops = ? WHERE id = ?",
                           (json.dumps(drops, ensure_ascii=False), row['id']))
        await conn.commit()


async def ensure_firelab_items() -> dict:
    """Идемпотентно создаёт предметы Фазы 3 «Дней Пламенного Круговорота».

    Ручные правки админа не перетираются — предмет заводится только при
    отсутствии по имени. Возвращает {имя: item_id} для быстрых проверок.

    Новое: 3 рыбы (fishing, торгуемые), еда (пирог, леденец), ресурсы
    (сено, ветка) и предмет-рецепт для крафта тыквенного пирога (рецепт-
    строка создаётся недоступной — состав согласует владелец на Фазе 4).
    """
    if not await get_setting("firelab_keys_rarity_v1"):
        conn0 = await get_db()
        await conn0.execute("UPDATE items SET rarity = 3 WHERE name = ?", (config.FIRE_KEYS_NAME,))
        await conn0.commit()
        await set_setting("firelab_keys_rarity_v1", "1")
    out: dict = {}
    items = (
        # (name, description, price, sell_price, rarity, category, heal, loot_only)
        (config.FIRE_LAB_FISH_OSETR_NAME,
         "Тихий осетр из колодца Огненного Лабиринта: чешуя мерцает дымкой. "
         "Ценится как обычный улов.", 0, 30, 2, "fishing", 0, 0),
        (config.FIRE_LAB_FISH_SOUL_NAME,
         "Костяная душа рыбы: холодеет даже сквозь колодец. Такие в Нордхайме "
         "не вылавливают — прорываются.", 0, 45, 3, "fishing", 0, 0),
        (config.FIRE_LAB_FISH_CARP_NAME,
         "Карп, что не испугался пламени: тёплый, как тлеющие угли. Самая "
         "редкая праздничная рыба.", 0, 90, 4, "fishing", 0, 0),
        (config.FIRE_LAB_PIE_NAME,
         "Ломоть тыквенного пирога с праздничного стола: тёплая корочка, "
         "внутри — золотистая тыква и искры корицы. +15 HP в бою и "
         "затухающая регенерация (50% от лечения на 3 хода).",
         0, 15, 2, "consumable",
         int(getattr(config, "FIRE_LAB_PIE_HEAL", 15) or 15), 1),
        (config.FIRE_LAB_CANDY_NAME,
         "Леденец из праздника Круговорота: обжигает язык, гасит голод и "
         "чуть-чуть лечит. +12 HP в бою.",
         0, 10, 1, "consumable",
         int(getattr(config, "FIRE_LAB_CANDY_HEAL", 12) or 12), 1),
        (config.FIRE_PREDKI_NAME,
         "Праздничный рыбный пирог «Предания предков»: три вида рыб Колодца "
         "под золотистой корочкой. +60 HP в бою, затухающая регенерация "
         "(50% от лечения на 4 хода) и уворот +5% на сутки "
         "(баф не продлевается повторным применением).",
         0, 300, 4, "consumable",
         int(getattr(config, "FIRE_PREDKI_HEAL", 60) or 60), 1),
        (config.FIRE_LAB_HAY_NAME,
         "Сено из развилок Лабиринта: Пугало смотрит на него с уважением. "
         "Ресурс для будущих поделок.", 0, 5, 1, "resource", 0, 1),
        (config.FIRE_LAB_BRANCH_NAME,
         "Чёрная ветка, сплетённая паутиной Хуба: лёгкая, но сломать не просто. "
         "Ресурс для будущих поделок.", 0, 4, 1, "resource", 0, 1),
        (config.FIRE_LAB_RECIPE_NAME,
         "Праздничный рецепт из сундука: свиток с правилами тыквенного "
         "пирога. Используй, чтобы выучить рецепт навсегда.",
         0, 0, 3, "recipes", 0, 1),
        # --- Фаза 4: посадка/ингредиенты ---
        (config.FIRE_PUMPKIN_SEED_NAME,
         "Семечко тыквы из Огненного Лабиринта. Посади в кадку в жилье — "
         "вырастет тыква (созревает 30 суток, потом плоды раз в 3 дня).",
         25, 12, 2, "seeds", 0, 0),
        (config.FIRE_PUMPKIN_NAME,
         "Спелая тыква с праздничной плантации: золотистая, тугая, слегка "
         "тёплая. Ингредиент для пирога.",
         0, 12, 1, "resource", 0, 0),
        (config.FIRE_CROW_FEATHER_NAME,
         "Чёрное перо ворона из Лабиринта: пахнет гарью и остаётся холодным "
         "на ощупь. Ресурс для будущих поделок.",
         0, 6, 1, "resource", 0, 1),
        (config.FIRE_WIRE_NAME,
         "Крепкий моток железной проволоки со склада: для ремёсел и токов "
         "огня. Ингредиент Обжигающей трости.",
         40, 20, 1, "resource", 0, 0),
        (config.FIRE_SUGAR_NAME,
         "Мешочек белого сахара с рынка. Ингредиент праздничной выпечки.",
         6, 3, 1, "consumable", 0, 0),
        (config.FIRE_EGGS_NAME,
         "Парочка свежих яиц с птичьего двора. В тесто — по рецепту.",
         12, 6, 1, "consumable", 0, 0),
        # --- Фаза 4: экипировка (броня 2 + бонус по слоту) ---
        (config.FIRE_CROWN_NAME,
         "Тлеющий венец стража Круговорота: тёплые ветки в короне углей. "
         f"Броня 2, лечение расходников +{getattr(config, 'FIRE_CROWN_HEAL_BONUS_PCT', 25)}%.",
         0, 150, 3, "equipment", 0, 1),
        (config.FIRE_CLOAK_NAME,
         "Плащ, сотканный из дыма и памяти домов. Броня 2, уклонение "
         f"+{getattr(config, 'FIRE_CLOAK_DODGE', 5)}%.",
         0, 130, 3, "equipment", 0, 1),
        (config.FIRE_GLOVES_NAME,
         "Рукавицы стражей посевов: жар не проведёшь. Броня 2, уклонение "
         f"+{getattr(config, 'FIRE_GLOVES_DODGE', 3)}%.",
         0, 110, 3, "equipment", 0, 1),
        # --- Фаза 4: оружие ---
        (config.FIRE_KEYS_NAME,
         "Вилы стража посевов: одиночная зубастая работа. "
         f"К удару +{getattr(config, 'FIRE_KEYS_DMG', 2)}, шанс кровотечения "
         f"{getattr(config, 'FIRE_KEYS_BLEED_P', 10)}% (−{getattr(config, 'FIRE_KEYS_BLEED_DMG', 2)} HP/ход).",
         180, 90, 3, "weapon", 0, 0),
        (config.FIRE_CANE_NAME,
         "Сержантская трость, закованная в РПУ: поджигает врага при ударе. "
         f"К удару +{getattr(config, 'FIRE_CANE_DMG', 3)}, шанс поджога "
         f"{getattr(config, 'FIRE_CANE_BURN_P', 20)}% "
         f"(−{getattr(config, 'FIRE_CANE_BURN_DMG', 2)} HP/ход). Только крафт.",
         0, 220, 4, "weapon", 0, 1),
        (config.FIRE_LANTERN_NAME,
         "Лампа Круговорота — награда тем, кто помнит предков. Ставится в "
         "личное жильё (медитация и Пламя Памяти).",
         0, 0, 5, "special", 0, 1),
        (config.FIRE_AMBER_NAME,
         "Кусок янтаря с тёплым пламенем внутри. Можно продать за 100 НМ "
         "или сберечь как ресурс будущих крафтов.",
         0, 100, 3, "resource", 0, 0),
        (config.FIRE_TREE_CLAN_ESSENCE_NAME,
         "Большой кристалл янтаря из Древа Круговорота: тёплый, как очаг всех "
         "домов разом. Продаётся скупщику за 500 НМ или пойдёт на склад клана "
         "под будущие крафты.",
         0, int(getattr(config, "FIRE_TREE_CLAN_ESSENCE_SELL", 500) or 500),
         4, "resource", 0, 0),
        (config.FIRE_FLAME_DEVICE_NAME,
         "Ручное пламенеющее устройство: тлеет, точно маленький майак. "
         "Сердце Обжигающей трости.",
         0, 60, 3, "resource", 0, 1),
        ("Рецепт: Обжигающая трость",
         "Свиток, снятый с алтаря Тыквы: правила заковки трости в огонь. "
         "Используй, чтобы выучить рецепт навсегда.",
         0, 0, 3, "recipes", 0, 1),
    )
    for name, desc, price, sell, rarity, cat, heal, loot_only in items:
        item = await get_item_by_name(name)
        if not item:
            item_id = await add_item(
                name=name, description=desc, price=price, sell_price=sell,
                rarity=rarity, category=cat, stock=-1, added_by=0,
                ap_cost=0, damage=0, heal=heal, armor=0,
                drink_effect=None, weapon_effect=None, loot_only=loot_only)
            item = await get_item(item_id)
            await _firelab_seed_extras(name, int(item['id']))
        out[name] = int(item['id'])

    # Рыбы Колодца — в общий пул водной рыбалки (water='fire_well'), чтобы
    # админ-редактор рыбалки мог править веса/фото/цену как у обычных рыб.
    # Веса = базовые шансы улова из FIRE_LAB_FISH_TABLE (60/25/15).
    conn = await get_db()
    for fish_name, weight in getattr(config, "FIRE_LAB_FISH_TABLE", ()):
        fish_item = await get_item_by_name(fish_name)
        if not fish_item:
            continue
        await conn.execute(
            "INSERT INTO water_fish (water, item_id, day_weight, night_weight) "
            "VALUES ('fire_well', ?, ?, ?) "
            "ON CONFLICT(water, item_id) DO NOTHING",
            (fish_item['id'], weight, weight))

    # Рецепты праздника:
    #  • «Тыквенный пирог» — Тыква + Мука + Соль + Сахар + Яйца×2 (владелец
    #    поправит состав в менеджере рецептов);
    #  • «Обжигающая трость» — Сержантская трость + моток железной проволоки +
    #    Ручное пламенеющее устройство (состав из ТЗ, верстак).
    conn = await get_db()
    cur = await conn.execute(
        "SELECT id, ingredients FROM recipes WHERE name = ?", ("Тыквенный пирог",))
    row = await cur.fetchone()
    pie_ings = [("Тыква", 1), ("Мука", 1), ("Соль", 1),
                ("Сахар", 1), (config.FIRE_EGGS_NAME, 2)]
    if not row:
        await conn.execute(
            "INSERT INTO recipes (name, description, result_item_name, "
            "result_quantity, required_expansion, required_level, ingredients, "
            "ap_cost, production_time, rarity, is_available) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ("Тыквенный пирог",
             "Праздничный пирог из тыквы. Ингредиенты уточнит Хранитель.",
             config.FIRE_LAB_PIE_NAME, 2, "kitchen", 2,
             json.dumps(pie_ings, ensure_ascii=False), 3, 60, 3, 1))
    elif not row['ingredients'] or row['ingredients'] == "[]":
        await conn.execute(
            "UPDATE recipes SET ingredients = ? WHERE name = ?",
            (json.dumps(pie_ings, ensure_ascii=False), "Тыквенный пирог"))
    cur = await conn.execute(
        "SELECT id FROM recipes WHERE name = ?", ("Обжигающая трость",))
    if not await cur.fetchone():
        flame_device = getattr(config, "FIRE_FLAME_DEVICE_NAME",
                               "Ручное пламенеющее устройство")
        await conn.execute(
            "INSERT INTO recipes (name, description, result_item_name, "
            "result_quantity, required_expansion, required_level, ingredients, "
            "ap_cost, production_time, rarity, is_available) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            ("Обжигающая трость",
             "Офицерский стержень чести, закованный в огонь: Сержантская "
             "трость + моток железной проволоки + ручное пламенеющее "
             "устройство. Слегка поджигает врага при ударе.",
             config.FIRE_CANE_NAME, 1, "workbench", 1,
             json.dumps([("Сержантская трость", 1),
                         (config.FIRE_WIRE_NAME, 1),
                         (flame_device, 1)],
                        ensure_ascii=False),
             8, 120, 4, 1))
    # «Предания предков» — рыбный пирог из всех трёх видов рыб Колодца
    # (1 редкая + 2 средней + 4 обычной). Рецепт открыт всем пилотам:
    # сложность — собрать улов, а не найти свиток.
    cur = await conn.execute(
        "SELECT id FROM recipes WHERE name = ?", (config.FIRE_PREDKI_NAME,))
    if not await cur.fetchone():
        await conn.execute(
            "INSERT INTO recipes (name, description, result_item_name, "
            "result_quantity, required_expansion, required_level, ingredients, "
            "ap_cost, production_time, rarity, is_available) "
            "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (config.FIRE_PREDKI_NAME,
             "Праздничный рыбный пирог: предания говорят, что такой пекли "
             "ещё до основания Нордхайма. +60 HP, регенерация на 4 хода, "
             "уворот +5% на сутки.",
             config.FIRE_PREDKI_NAME, 1, "kitchen", 2,
             json.dumps([
                 (config.FIRE_LAB_FISH_CARP_NAME, 1),
                 (config.FIRE_LAB_FISH_SOUL_NAME, 2),
                 (config.FIRE_LAB_FISH_OSETR_NAME, 4),
                 ("Соль", 1), ("Мука", 1), (config.FIRE_EGGS_NAME, 2),
             ], ensure_ascii=False),
             5, 120, 4, 1))
    # Рецепт виден только при включённом празднике (FIRE_LAB_ENABLED) и выдаётся
    # наградой ачивки «Рыбак древних» (поймать все три праздничные рыбы).
    await conn.execute(
        "UPDATE recipes SET is_available = ? WHERE name = ?",
        (1 if getattr(config, "FIRE_LAB_ENABLED", False) else 0,
         config.FIRE_PREDKI_NAME))
    await conn.commit()
    # Праздничные предметы НЕ продаются в магазине (только лут/крафт/улов);
    # рынок/скупка работают как у обычного улова. Безопасно повторять.
    await conn.execute(
        "UPDATE items SET is_available = 0 WHERE name IN ("
        + ",".join("?" * len(out)) + ")", tuple(out.keys()))
    # «Предания предков» — тоже не магазинный (крафт-результат)
    await conn.execute(
        "UPDATE items SET is_available = 0 WHERE name = ?",
        (config.FIRE_PREDKI_NAME,))
    await conn.commit()
    return out


async def _firelab_seed_extras(name: str, item_id: int):
    """После создания предмета Фазы 4 — его спец-колонки (новое создание only),
    чтобы ручные правки админа не перетирались."""
    c = config
    if name == c.FIRE_PUMPKIN_SEED_NAME:
        await update_item(item_id, plant_name=c.FIRE_PUMPKIN_NAME)
    elif name == c.FIRE_PREDKI_NAME:
        await update_item(item_id, regen=int(c.FIRE_PREDKI_REGEN),
                          regen_turns=int(c.FIRE_PREDKI_REGEN_TURNS),
                          dodge_buff_pct=int(c.FIRE_PREDKI_DODGE_PCT))
    elif name == c.FIRE_LANTERN_NAME:
        # Лампа — мебель для личного жилья (expansion 'lantern', генератор Ф4б).
        await update_item(item_id, category="furniture")
    elif name == c.FIRE_CROWN_NAME:
        await update_item(item_id, equip_slot="head", armor=2,
                          heal_bonus_pct=int(c.FIRE_CROWN_HEAL_BONUS_PCT))
    elif name == c.FIRE_CLOAK_NAME:
        await update_item(item_id, equip_slot="body", armor=2,
                          dodge_bonus=int(c.FIRE_CLOAK_DODGE))
    elif name == c.FIRE_GLOVES_NAME:
        await update_item(item_id, equip_slot="hands", armor=2,
                          dodge_bonus=int(c.FIRE_GLOVES_DODGE))
    elif name == c.FIRE_KEYS_NAME:
        await update_item(item_id, damage=int(c.FIRE_KEYS_DMG),
                          weapon_effect="bleed",
                          weapon_effect_chance=int(c.FIRE_KEYS_BLEED_P),
                          weapon_effect_dmg=int(c.FIRE_KEYS_BLEED_DMG))
    elif name == c.FIRE_CANE_NAME:
        await update_item(item_id, damage=int(c.FIRE_CANE_DMG),
                          weapon_effect="burn",
                          weapon_effect_chance=int(c.FIRE_CANE_BURN_P),
                          weapon_effect_dmg=int(c.FIRE_CANE_BURN_DMG))


async def ensure_fishing_enemies():
    """Идемпотентно засевает врагов рыбалки (мутировавший моллюск) из MOLLUSK_SEED."""
    await ensure_mollusk_items()
    return await _ensure_source_enemies("fishing", MOLLUSK_SEED)


async def ensure_mollusk_items():
    """Идемпотентно создаёт предметы моллюска (из его добычи и готового блюда).

    Мясо и жемчужина — прямой лут с врага, поэтому строго loot-only: вне магазина,
    вне рынка игроков (market_ok=0), с пометкой loot_only. Жареное мясо — крафт,
    оно остаётся торгуемым.
    """
    conn = await get_db()
    added = False
    for (name, desc, price, sell, rare, category, heal) in MOLLUSK_ITEM_SEEDS:
        cursor = await conn.execute("SELECT id FROM items WHERE name = ?", (name,))
        row = await cursor.fetchone()
        if row is None:
            item_id = await add_item(name=name, description=desc, price=price, sell_price=sell,
                                     rarity=rare, category=category, stock=-1, added_by=0,
                                     ap_cost=0, damage=0, heal=heal,
                                     market_ok=0 if name in MOLLUSK_ENEMY_DROPS else 1)
            await update_item(item_id, is_available=0,
                              loot_only=1 if name in MOLLUSK_ENEMY_DROPS else 0)
            added = True
        else:
            is_drop = name in MOLLUSK_ENEMY_DROPS
            await conn.execute(
                "UPDATE items SET is_available = 0, heal = ?, market_ok = ?, loot_only = ? "
                "WHERE id = ?",
                (heal, 0 if is_drop else 1, 1 if is_drop else 0, row['id']))
    if added:
        await conn.commit()
    return added


async def _ensure_source_enemies(source: str, seed: dict) -> bool:
    """Создаёт строку врага по сиду, если её ещё нет (по ключу key)."""
    conn = await get_db()
    table = _enemy_source_table(source)
    cursor = await conn.execute(
        f"SELECT id FROM {table} WHERE key = ?", (seed.get("key"),))
    if await cursor.fetchone():
        return False
    values = {k: seed.get(k) for k in ENEMY_SEED_FIELDS}
    values["armor"] = int(values.get("armor") or 0)
    # v0.38.0: эффекты при ударе — JSON-массив на строке врага.
    if isinstance(values.get("on_hit_effects"), list):
        values["on_hit_effects"] = json.dumps(values["on_hit_effects"],
                                              ensure_ascii=False)
    # Дропы сида: имена предметов → item_id (часть может отсутствовать в БД).
    drops = []
    for item_name, chance in seed.get("loot") or ():
        item = await get_item_by_name(item_name)
        if item:
            drops.append({"item_id": item['id'], "chance": round(float(chance) / 100, 4), "qty": 1})
    cols = list(ENEMY_SEED_FIELDS) + ["drops"]
    vals = [values[k] for k in ENEMY_SEED_FIELDS] + [json.dumps(drops, ensure_ascii=False)]
    await conn.execute(
        f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({','.join(['?'] * len(cols))})",
        vals)
    if "enabled" in seed:
        # enabled не входит в ENEMY_SEED_FIELDS: выключенный при засеве зверь иначе встал бы включённым.
        await conn.execute(f"UPDATE {table} SET enabled = ? WHERE key = ?",
                           (int(seed["enabled"]), seed.get("key")))
    await conn.commit()
    return True


async def get_source_enemies(source: str, spot: str = None, enabled_only: bool = False):
    """Враги источника (лес/рыбалка) для игрового кода и админ-редактора."""
    conn = await get_db()
    table = _enemy_source_table(source)
    sql = f"SELECT * FROM {table} WHERE 1=1"
    params = []
    if spot is not None:
        sql += " AND spot = ?"
        params.append(spot)
    if enabled_only:
        sql += " AND enabled = 1"
    sql += " ORDER BY id"
    cursor = await conn.execute(sql, params)
    return await cursor.fetchall()


async def get_source_enemy(source: str, enemy_id: int):
    conn = await get_db()
    table = _enemy_source_table(source)
    cursor = await conn.execute(f"SELECT * FROM {table} WHERE id = ?", (enemy_id,))
    return await cursor.fetchone()


async def get_source_enemy_by_key(source: str, key: str, spot: str = None):
    """Враг по техническому ключу ('boar', 'mollusk') — используется игровым кодом."""
    conn = await get_db()
    table = _enemy_source_table(source)
    sql = f"SELECT * FROM {table} WHERE key = ?"
    params = [key]
    if spot is not None:
        sql += " AND spot = ?"
        params.append(spot)
    cursor = await conn.execute(sql, params)
    return await cursor.fetchone()


async def get_source_enemy_drops(source: str, enemy_id: int) -> list:
    """Дропы врага как список dict (формат как у dungeon_enemies)."""
    enemy = await get_source_enemy(source, enemy_id)
    if not enemy or not enemy.get('drops'):
        return []
    try:
        drops = json.loads(enemy['drops'])
    except (json.JSONDecodeError, TypeError):
        return []
    return drops if isinstance(drops, list) else []


ENEMY_PLACE_TITLES = {"forest": "лес", "fishing": "водоём", "mine": "Железная копь",
                      "logging": "лесозаготовка", "firelab": "Огненный Лабиринт",
                      "newyear": "Новогодний ивент"}
AREA_TITLES = {"glade": "опушка леса", "clearing": "прогалина леса"}
WATER_TITLES = {"reservoir": "водохранилище"}


def _has_drop(drops_raw, item_id: int, name: str) -> bool:
    try:
        drops = json.loads(drops_raw or '[]')
    except (TypeError, ValueError):
        return False
    if not isinstance(drops, list):
        return False
    return any(isinstance(d, dict) and (d.get('item_id') == item_id or d.get('item') == name)
               for d in drops)


async def get_item_sources(item_id: int) -> list:
    """Откуда получить предмет: строки для карточки «Хранилища» (видно только админу)."""
    item = await get_item(item_id)
    if not item:
        return []
    name = item['name']
    conn = await get_db()
    out = []

    for source, table in ENEMY_SOURCE_TABLES.items():
        cur = await conn.execute(f"SELECT name, drops FROM {table} WHERE enabled = 1 ORDER BY id")
        for r in await cur.fetchall():
            if _has_drop(r['drops'], item_id, name):
                out.append(f"враг «{r['name']}» — {ENEMY_PLACE_TITLES.get(source, source)}")
    cur = await conn.execute("SELECT name, drops FROM dungeon_enemies "
                             "WHERE drops IS NOT NULL AND drops != '[]' ORDER BY id")
    for r in await cur.fetchall():
        if _has_drop(r['drops'], item_id, name):
            out.append(f"враг «{r['name']}» — подземелье")

    cur = await conn.execute("SELECT zone FROM forest_mushrooms WHERE item_id = ? AND excluded = 0",
                             (item_id,))
    for r in await cur.fetchall():
        out.append(f"гриб леса — {AREA_TITLES.get(r['zone'], r['zone'])}")
    for area in AREA_TITLES:
        for row in await get_berry_pool(area):
            if row['item_id'] == item_id:
                out.append(f"ягоды леса — {AREA_TITLES[area]}, шанс {row['chance']}%")

    cur = await conn.execute("SELECT water FROM water_fish WHERE item_id = ?", (item_id,))
    for r in await cur.fetchall():
        out.append(f"рыбалка — {WATER_TITLES.get(r['water'], 'водоём')}")
    cur = await conn.execute("SELECT water FROM water_junk WHERE name = ?", (name,))
    for r in await cur.fetchall():
        out.append(f"рыбалка, находка — {WATER_TITLES.get(r['water'], 'водоём')}")

    if any(n == name for n, _ in config.FIRE_LAB_FISH_TABLE):
        out.append("Огненный Лабиринт — колодец, улов")
    if any(n == name for n, _ in config.FIRE_LAB_NOBAIT_FIND):
        out.append("Огненный Лабиринт — колодец без наживки")
    if name == config.FIRE_ORE_NAME:
        out.append(f"Железная копь — добыча киркой, шанс {config.FIRE_ORE_CHANCE}%")
    for offer in config.FIRE_EXCHANGE_OFFERS:
        if isinstance(offer[0], str):
            give_text, get = f"{offer[1]} «{offer[0]}»", offer[2]
        else:
            give_text = " + ".join(f"{q} «{nm}»" for nm, q in offer[0])
            get = offer[1]
        if get == name:
            out.append(f"праздничная лавка Лабиринта — за {give_text}")

    cur = await conn.execute("SELECT name FROM recipes WHERE result_item_name = ? ORDER BY id", (name,))
    for r in await cur.fetchall():
        out.append(f"крафт по рецепту «{r['name']}»")

    return list(dict.fromkeys(out))


async def set_source_enemy_drops(source: str, enemy_id: int, drops: list):
    conn = await get_db()
    table = _enemy_source_table(source)
    await conn.execute(
        f"UPDATE {table} SET drops = ?, admin_tuned = 1 WHERE id = ?",
        (json.dumps(drops, ensure_ascii=False), enemy_id))
    await conn.commit()


async def add_source_enemy_drop(source: str, enemy_id: int, item_id: int, chance: float, qty: int = 1):
    """Добавляет дроп врагу (item_id + шанс 0–1 + кол-во); тот же предмет — заменяется."""
    drops = await get_source_enemy_drops(source, enemy_id)
    entry = {"item_id": item_id, "chance": max(0.0, min(1.0, float(chance))), "qty": max(1, int(qty))}
    for d in drops:
        if d.get('item_id') == item_id:
            d.update(entry)
            await set_source_enemy_drops(source, enemy_id, drops)
            return
    drops.append(entry)
    await set_source_enemy_drops(source, enemy_id, drops)


async def remove_source_enemy_drop(source: str, enemy_id: int, index: int) -> bool:
    drops = await get_source_enemy_drops(source, enemy_id)
    if not 0 <= index < len(drops):
        return False
    del drops[index]
    await set_source_enemy_drops(source, enemy_id, drops)
    return True


def _parse_on_hit_effects(raw) -> list:
    """JSON-строка on_hit_effects → список dict (валидация kind — в onhit)."""
    if not raw:
        return []
    try:
        data = json.loads(raw)
    except (ValueError, TypeError):
        return []
    return data if isinstance(data, list) else []


async def get_source_enemy_on_hit_effects(source: str, enemy_id: int) -> list:
    """Эффекты при ударе врага-источника (лес/рыбалка/копь/лесозаготовка)."""
    enemy = await get_source_enemy(source, enemy_id)
    if not enemy:
        return []
    return _parse_on_hit_effects(enemy.get('on_hit_effects'))


async def set_source_enemy_on_hit_effects(source: str, enemy_id: int, effects: list):
    """Правит эффекты при ударе врага-источника; помечает admin_tuned=1."""
    conn = await get_db()
    table = _enemy_source_table(source)
    await conn.execute(
        f"UPDATE {table} SET on_hit_effects = ?, admin_tuned = 1 WHERE id = ?",
        (json.dumps(effects, ensure_ascii=False), enemy_id))
    await conn.commit()


async def get_enemy_on_hit_effects(enemy_id: int) -> list:
    """Эффекты при ударе врага подземелья (dungeon_enemies)."""
    enemy = await get_enemy(enemy_id)
    if not enemy:
        return []
    return _parse_on_hit_effects(enemy.get('on_hit_effects'))


async def set_enemy_on_hit_effects(enemy_id: int, effects: list):
    conn = await get_db()
    await conn.execute(
        "UPDATE dungeon_enemies SET on_hit_effects = ? WHERE id = ?",
        (json.dumps(effects, ensure_ascii=False), enemy_id))
    await conn.commit()


async def get_enemy_effect_resist(enemy_id: int) -> dict:
    """Иммунитеты и сопротивления врага к эффектам: {"immune": [...], "resist": {вид: доля}}."""
    from utils.effects import parse_resist
    enemy = await get_enemy(enemy_id)
    if not enemy:
        return parse_resist(None)
    return parse_resist(enemy.get('effect_resist'))


async def set_enemy_effect_resist(enemy_id: int, resist: dict):
    conn = await get_db()
    await conn.execute(
        "UPDATE dungeon_enemies SET effect_resist = ? WHERE id = ?",
        (json.dumps(resist, ensure_ascii=False), enemy_id))
    await conn.commit()


async def update_source_enemy(source: str, enemy_id: int, **fields) -> bool:
    """Правка врага через админ-бота; помечает admin_tuned=1."""
    conn = await get_db()
    table = _enemy_source_table(source)
    sets, vals = [], []
    for key, val in fields.items():
        if key not in SOURCE_ENEMY_FIELDS:
            continue
        sets.append(f"{key} = ?")
        vals.append(val)
    if not sets:
        return False
    sets.append("admin_tuned = 1")
    vals.append(enemy_id)
    await conn.execute(f"UPDATE {table} SET {', '.join(sets)} WHERE id = ?", vals)
    await conn.commit()
    return True


async def add_source_enemy(source: str, **fields) -> int:
    """Создаёт врага в источнике (админ-редактор). Возвращает id."""
    conn = await get_db()
    table = _enemy_source_table(source)
    cols, vals = [], []
    for key in ENEMY_SEED_FIELDS + ("drops", "enabled"):
        if key not in fields:
            continue
        val = fields[key]
        if key == "drops" and isinstance(val, list):
            val = json.dumps(val, ensure_ascii=False)
        if key == "on_hit_effects" and isinstance(val, list):
            val = json.dumps(val, ensure_ascii=False)
        cols.append(key)
        vals.append(val)
    cursor = await conn.execute(
        f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({','.join(['?'] * len(cols))})", vals)
    await conn.commit()
    return cursor.lastrowid


async def delete_source_enemy(source: str, enemy_id: int) -> bool:
    conn = await get_db()
    table = _enemy_source_table(source)
    cursor = await conn.execute(f"DELETE FROM {table} WHERE id = ?", (enemy_id,))
    await conn.commit()
    return cursor.rowcount > 0


async def get_fishing_spots() -> list:
    """Водоёмы с врагами рыбалки: список (spot, число врагов)."""
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT spot, COUNT(*) AS c FROM fishing_enemies
        WHERE enabled = 1 GROUP BY spot ORDER BY spot
    """)
    return await cursor.fetchall()


def enemy_encounter_hit(chance: float, roll: float, attempts: int = 0, pity: int = 0) -> bool:
    """Встреча с врагом: шанс в процентах + бросок (0–100) + гарантия.

    attempts — число спокойных попыток подряд, pity — встреча гарантирована
    на pity-й попытке (0 = без гарантии, только шанс)."""
    if pity > 0 and attempts + 1 >= pity:
        return True
    return roll < float(chance)


def roll_enemy_drops(drops: list, rolls: list = None, loot_bonus_pct: float = 0) -> list:
    """Бросок дропов врага: возвращает список выпавших [{item_id, chance, qty}].

    Каждый дроп бросается НЕЗАВИСИМО (как в данжах), поэтому редкий предмет
    остаётся достижимым: мясо 70% и жемчужина 2% — разные броски.
    rolls — готовые значения бросков (для тестов), иначе random.random().
    Пустой список = выпало несколько предметов; [] = ничего не выпало.
    loot_bonus_pct — бонус к шансу дропа (например, «Зверь Севера»): шанс
    каждого дропа умножается на (1 + pct/100), не выше 1.0.
    """
    picked = []
    for i, d in enumerate(drops or ()):
        if not isinstance(d, dict):
            continue
        roll = rolls[i] if rolls is not None and i < len(rolls) else random.random()
        chance = float(d.get('chance') or 0)
        if loot_bonus_pct and chance > 0:
            chance = min(1.0, chance * (1 + loot_bonus_pct / 100.0))
        if roll < chance:
            picked.append(d)
    return picked


# ─── Лес: счётчик попыток с момента последней встречи кабана ───

async def get_forest_boar_attempts(user_id: int) -> int:
    """Число попыток сбора грибов с последней встречи кабана (для гарантии 1/12)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT forest_attempts_since_boar FROM users WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    return int(row['forest_attempts_since_boar']) if row and row['forest_attempts_since_boar'] else 0


async def set_forest_boar_attempts(user_id: int, attempts: int):
    conn = await get_db()
    await conn.execute(
        "UPDATE users SET forest_attempts_since_boar = ? WHERE user_id = ?",
        (max(0, int(attempts)), user_id)
    )
    await conn.commit()


async def reset_forest_boar_counter(user_id: int):
    """Сброс счётчика после встречи кабана (начало боя)."""
    await set_forest_boar_attempts(user_id, 0)


# ─── Лес: счётчик попыток с момента последней встречи волка (гарантия 1/24) ───

async def get_forest_wolf_attempts(user_id: int) -> int:
    """Число поисков грибов с последней встречи волка (для гарантии 1/24)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT forest_attempts_since_wolf FROM users WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    return int(row['forest_attempts_since_wolf']) if row and row['forest_attempts_since_wolf'] else 0


async def set_forest_wolf_attempts(user_id: int, attempts: int):
    conn = await get_db()
    await conn.execute(
        "UPDATE users SET forest_attempts_since_wolf = ? WHERE user_id = ?",
        (max(0, int(attempts)), user_id)
    )
    await conn.commit()


async def reset_forest_wolf_counter(user_id: int):
    """Сброс счётчика после встречи волка (начало боя)."""
    await set_forest_wolf_attempts(user_id, 0)


# ─── Железная копи: счётчик попыток с момента последней встречи мыши (1/12) ───

async def get_mine_bat_attempts(user_id: int) -> int:
    """Число попыток добычи руды с последней встречи Летучей мыши (гарантия 1/12)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT mine_attempts_since_bat FROM users WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    return int(row['mine_attempts_since_bat']) if row and row['mine_attempts_since_bat'] else 0


async def set_mine_bat_attempts(user_id: int, attempts: int):
    conn = await get_db()
    await conn.execute(
        "UPDATE users SET mine_attempts_since_bat = ? WHERE user_id = ?",
        (max(0, int(attempts)), user_id)
    )
    await conn.commit()


async def reset_mine_bat_counter(user_id: int):
    """Сброс счётчика после встречи мыши (начало боя)."""
    await set_mine_bat_attempts(user_id, 0)


async def get_logging_snake_attempts(user_id: int) -> int:
    """Число попыток рубки с последней встречи Змеи (гарантия раз в N)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT logging_attempts_since_snake FROM users WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    return int(row['logging_attempts_since_snake']) if row and row['logging_attempts_since_snake'] else 0


async def set_logging_snake_attempts(user_id: int, attempts: int):
    conn = await get_db()
    await conn.execute(
        "UPDATE users SET logging_attempts_since_snake = ? WHERE user_id = ?",
        (max(0, int(attempts)), user_id)
    )
    await conn.commit()


async def reset_logging_snake_counter(user_id: int):
    """Сброс счётчика после встречи Змеи (начало боя)."""
    await set_logging_snake_attempts(user_id, 0)


async def get_logging_owl_attempts(user_id: int) -> int:
    """Число попыток рубки с последней встречи Неясыти (гарантия раз в N)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT logging_attempts_since_owl FROM users WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    return int(row['logging_attempts_since_owl']) if row and row['logging_attempts_since_owl'] else 0


async def set_logging_owl_attempts(user_id: int, attempts: int):
    conn = await get_db()
    await conn.execute(
        "UPDATE users SET logging_attempts_since_owl = ? WHERE user_id = ?",
        (max(0, int(attempts)), user_id)
    )
    await conn.commit()


async def reset_logging_owl_counter(user_id: int):
    """Сброс счётчика после встречи Неясыти (начало боя)."""
    await set_logging_owl_attempts(user_id, 0)


async def remove_ap_or_floor(user_id: int, amount: int) -> int:
    """Списывает ОД, но не ниже нуля (для штрафа за проигрыш кабану).

    Возвращает фактически списанное количество ОД."""
    amount = max(0, int(amount))
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT ap FROM users WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    if not row:
        return 0
    had = int(row['ap'] or 0)
    removed = min(had, amount)
    await conn.execute(
        "UPDATE users SET ap = MAX(ap - ?, 0) WHERE user_id = ?", (amount, user_id))
    await conn.commit()
    return removed


# ──────────────── Рынок: слоты продажи + лицензия ────────────────

async def get_market_slots_info(user_id: int) -> dict:
    """Информация о слотах продажи: total, active_count, license_active, license_expires."""
    from config import MARKET_BASE_SLOTS, MARKET_LICENSE_SLOTS
    from utils.helpers import MOSCOW_TZ
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT market_license_expires FROM users WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    now_str = datetime.now(MOSCOW_TZ).strftime("%Y-%m-%d %H:%M:%S")
    license_expires = row['market_license_expires'] if row and 'market_license_expires' in row.keys() else None
    license_active = False
    if license_expires:
        try:
            license_active = license_expires > now_str
        except TypeError:
            license_active = False
    total = MARKET_BASE_SLOTS + (MARKET_LICENSE_SLOTS if license_active else 0)
    total += await get_achievement_bonus(user_id, "trader", "market_slots")

    cursor = await conn.execute(
        "SELECT COUNT(*) as c FROM market_fish WHERE seller_id = ?", (user_id,))
    fish_count = (await cursor.fetchone())['c']
    cursor = await conn.execute(
        "SELECT COUNT(*) as c FROM market_items WHERE seller_id = ?", (user_id,))
    item_count = (await cursor.fetchone())['c']
    return {"total_slots": total, "active_count": fish_count + item_count,
            "license_active": license_active, "license_expires": license_expires}


async def count_user_market_offers(user_id: int) -> int:
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT COUNT(*) as c FROM market_fish WHERE seller_id = ?", (user_id,))
    fish_count = (await cursor.fetchone())['c']
    cursor = await conn.execute(
        "SELECT COUNT(*) as c FROM market_items WHERE seller_id = ?", (user_id,))
    item_count = (await cursor.fetchone())['c']
    return fish_count + item_count


async def activate_market_license(user_id: int):
    """Активировать торговую лицензию на 30 дней (или продлить)."""
    from config import MARKET_LICENSE_DAYS
    from utils.helpers import MOSCOW_TZ
    conn = await get_db()
    now = datetime.now(MOSCOW_TZ)
    expires = (now + timedelta(days=MARKET_LICENSE_DAYS)).strftime("%Y-%m-%d %H:%M:%S")
    cursor = await conn.execute(
        "SELECT market_license_expires FROM users WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    if row and 'market_license_expires' in row.keys() and row['market_license_expires']:
        try:
            old_exp = datetime.strptime(row['market_license_expires'], "%Y-%m-%d %H:%M:%S")
            if old_exp > now:
                expires = (old_exp + timedelta(days=MARKET_LICENSE_DAYS)).strftime("%Y-%m-%d %H:%M:%S")
        except (TypeError, ValueError):
            pass
    await conn.execute(
        "UPDATE users SET market_license_expires = ? WHERE user_id = ?", (expires, user_id))
    await conn.commit()


async def ensure_market_license_item():
    """Идемпотентно добавляет «Торговую лицензию» в магазин."""
    from config import MARKET_LICENSE_PRICE
    cursor = await (await get_db()).execute(
        "SELECT COUNT(*) as c FROM items WHERE name = ?", ("Торговая лицензия",))
    if (await cursor.fetchone())['c'] > 0:
        return False
    await add_item(
        name="Торговая лицензия",
        description="Даёт +2 слота для продажи на рыбном рынке на 30 дней. "
                    "Продлевается при повторной покупке.",
        price=MARKET_LICENSE_PRICE, sell_price=0, rarity=3,
        category="license", stock=-1, added_by=0, ap_cost=0, damage=0, heal=0,
    )
    return True


# ──────────────── Налог на недвижимость ────────────────

async def get_housing_tax_rate(housing_type: str) -> int:
    """Ставка налога (НМ/мес) по типу жилья."""
    from config import HOUSING_TAX
    return HOUSING_TAX.get(housing_type, 0)


async def is_housing_tax_paid(user_id: int) -> bool:
    """Оплачен ли налог за текущий месяц.

    tax_last_check == текущий месяц означает, что месяц уже обработан суточным
    прогоном или ручной оплатой. Но если денег не хватило, tax_unpaid_months
    увеличивается — значит налог именно оплачен не был.
    """
    from utils.helpers import MOSCOW_TZ
    h = await get_player_housing(user_id)
    current_month = datetime.now(MOSCOW_TZ).strftime("%Y-%m")
    return (h.get('tax_last_check') or '') == current_month and (h.get('tax_unpaid_months') or 0) == 0


async def pay_housing_tax(user_id: int) -> tuple:
    """Оплатить налог за текущий месяц. Возвращает (ok: bool, msg: str)."""
    from utils.helpers import MOSCOW_TZ
    h = await get_player_housing(user_id)
    ht = h['housing_type']
    rate = await get_housing_tax_rate(ht)
    if rate <= 0:
        return False, "🏠 Налог на муниципальное жильё не взимается."
    user = await get_user(user_id)
    if not user:
        return False, "❌ Пользователь не найден."
    now = datetime.now(MOSCOW_TZ)
    current_month = now.strftime("%Y-%m")
    last_check = h.get('tax_last_check')
    if last_check == current_month:
        return False, f"✅ Налог за {current_month} уже оплачен."
    if user['nordmarks'] < rate:
        need = rate - user['nordmarks']
        return False, (
            f"❌ Недостаточно! Нужно {rate} НМ, у тебя {user['nordmarks']} НМ "
            f"(не хватает {need})."
        )
    await remove_nordmarks(user_id, rate, "housing_tax", f"Оплата налога за жильё ({ht})")
    conn = await get_db()
    await conn.execute(
        "UPDATE player_housing SET tax_last_check = ?, tax_unpaid_months = 0 "
        "WHERE user_id = ?", (current_month, user_id))
    await conn.commit()
    return True, f"✅ Налог за {current_month} оплачен: {rate} НМ."


async def pay_housing_debt(user_id: int) -> tuple:
    """Погасить всю накопленную задолженность по налогу. Возвращает (ok: bool, msg: str)."""
    from utils.helpers import MOSCOW_TZ
    h = await get_player_housing(user_id)
    ht = h['housing_type']
    rate = await get_housing_tax_rate(ht)
    if rate <= 0:
        return False, "🏠 Налог на муниципальное жильё не взимается."
    unpaid = h.get('tax_unpaid_months') or 0
    if unpaid <= 0:
        return False, "✅ Задолженности по налогу нет."
    debt = unpaid * rate
    user = await get_user(user_id)
    if not user:
        return False, "❌ Пользователь не найден."
    if user['nordmarks'] < debt:
        need = debt - user['nordmarks']
        return False, (
            f"❌ Недостаточно! Нужно {debt} НМ для долга, у тебя {user['nordmarks']} НМ "
            f"(не хватает {need})."
        )
    await remove_nordmarks(user_id, debt, "housing_tax",
                           f"Погашение долга по налогу на жильё ({unpaid} мес.)")
    conn = await get_db()
    await conn.execute(
        "UPDATE player_housing SET tax_unpaid_months = 0 WHERE user_id = ?", (user_id,))
    await conn.commit()
    return True, f"✅ Задолженность погашена: {unpaid} мес. × {rate} НМ = {debt} НМ."


async def run_housing_tax():
    """Суточный прогон: списание налога, начисление просрочки, изъятие жилья.

    Возвращает список user_id, у кого изъято жильё.
    """
    from config import HOUSING_TAX
    from bot.handlers.housing import FURNITURE_BY_EXPANSION
    from utils.helpers import MOSCOW_TZ
    conn = await get_db()
    now = datetime.now(MOSCOW_TZ)
    current_month = now.strftime("%Y-%m")
    forfeited = []

    cursor = await conn.execute(
        "SELECT ph.user_id, ph.housing_type, ph.tax_last_check, ph.tax_unpaid_months "
        "FROM player_housing ph WHERE ph.housing_type != 'municipal'"
    )
    rows = await cursor.fetchall()
    for r in rows:
        uid = r['user_id']
        ht = r['housing_type']
        rate = HOUSING_TAX.get(ht, 0)
        if rate <= 0:
            continue
        last_check = r['tax_last_check']
        unpaid = r['tax_unpaid_months'] or 0
        if last_check == current_month:
            continue

        user = await get_user(uid)
        if user and user['nordmarks'] >= rate:
            await remove_nordmarks(uid, rate, "housing_tax",
                                   f"Ежемесячный налог за жильё ({ht})")
            unpaid = 0
        else:
            unpaid += 1

        await conn.execute(
            "UPDATE player_housing SET tax_last_check = ?, tax_unpaid_months = ? "
            "WHERE user_id = ?", (current_month, unpaid, uid))
        await conn.commit()

        if unpaid >= 3:
            slots = await get_housing_slots(uid)
            for i, s in slots.items():
                et, lvl = s.get("expansion_type"), s.get("expansion_level", 1)
                await set_housing_slot(uid, i, None)
                if s.get("embedded"):
                    continue
                fname = FURNITURE_BY_EXPANSION.get((et, lvl))
                if fname:
                    fi = await get_item_by_name(fname)
                    if fi:
                        await add_inventory_item(uid, fi["id"], 1)
            await set_player_housing(uid, "municipal")
            await conn.execute(
                "UPDATE player_housing SET tax_unpaid_months = 0 WHERE user_id = ?", (uid,))
            await conn.commit()
            await log_activity(uid, "housing_forfeit", "Жильё изъято за неуплату налога")
            forfeited.append(uid)

    return forfeited


# ============ СИД: ТЕСТОВЫЕ ТОВАРЫ ============

DEFAULT_ITEMS = [
    # (name, description, price, sell_price, rarity, category, stock, ap_cost, damage, heal)
    ("Энергетик", "Восстанавливает силы: даёт +AP при использовании.", 50, 25, 1, "consumable", 100, 50, 0, 0),
    ("Лётный шлем", "Защищает пилота в бою.", 120, 60, 3, "equipment", 10, 0, 0, 0, 4),
    ("Малая настойка здоровья", "Восстанавливает 20 HP. Применяется в бою подземелья.", 40, 20, 2, "consumable", 30, 0, 0, 20),
]


async def seed_default_items():
    """Заполняет магазин базовым набором товаров, если он пуст и не было своих товаров."""
    conn = await get_db()
    cursor = await conn.execute("SELECT COUNT(*) as c FROM items")
    row = await cursor.fetchone()
    if row['c'] > 0:
        return False

    for entry in DEFAULT_ITEMS:
        name, desc, price, sell_price, rarity, category, stock, ap_cost, damage, heal = entry[:10]
        armor = entry[10] if len(entry) > 10 else 0
        await add_item(
            name=name, description=desc, price=price, sell_price=sell_price,
            rarity=rarity, category=category, stock=stock, added_by=0, ap_cost=ap_cost,
            damage=damage, heal=heal, armor=armor,
        )
    # Куда надевается базовая броня (fresh-BD: миграция выше в init_db ещё не видела эти строки)
    await conn.execute("UPDATE items SET equip_slot = 'head' WHERE name = 'Лётный шлем' AND equip_slot IS NULL")
    await conn.execute("UPDATE items SET equip_slot = 'body' WHERE category = 'equipment' AND armor > 0 AND equip_slot IS NULL")
    await conn.commit()
    return True


# ============ ДАНЖ: ТЕСТОВЫЙ ДАНЖ ============

# Формат врага в конфиге (кортеж):
#   (name, hp, atk, reward, is_boss, drops, image, poison_chance, poison_dmg,
#    dodge, bleed_chance, bleed_dmg, frostbite_chance, description)
# Кровотечение: урон каждый ход, спадает через 3 хода. Обморожение: снижает
# лечение (×0.5), само проходит через 4 хода или сразу от напитка cure_frostbite.
DEFAULT_DUNGEON = {
    "name": "Крысиный Подвал",
    "description": "Тёмный подвал под штабом. Крысы мутировали и захватили его. "
                   "Ходят слухи, что в глубине подвала есть подземное водохранилище с невиданной рыбой.",
    "floors": [
        {
            # Этаж 1: 9 комнат + 10-я — «Крысиный капитан» (промежуточный босс).
            "rooms": 9,
            "enemies": [
                ("Крыса", 15, 3, 0, False, [{"item": "Хвост крысы", "chance": 0.15, "qty": 1}], "assets/img/enemies/rat.jpg", 0, 0, 7),
                ("Ядовитая крыса", 20, 5, 0, False, [{"item": "Хвост крысы", "chance": 0.25, "qty": 1}], "assets/img/enemies/poison_rat.jpg", 35, 5, 7),
                ("Кристальный паук", 18, 4, 0, False, [
                    {"item": "Паутина паука", "chance": 0.15, "qty": 1},
                    {"item": "Осколок кристалла", "chance": 0.05, "qty": 1},
                    {"item": "Лапка кристального паука", "chance": 0.05, "qty": 1},
                    {"item": "Лапка паука", "chance": 0.2, "qty": 1},
                ], "assets/img/enemies/crystal_spider.jpg", 0, 0, 12),
            ],
            "boss": ("Крысиный капитан", 45, 7, 10, True, [
                {"item": "Хвост крысы", "chance": 0.4, "qty": 2},
                {"item": "Паутина паука", "chance": 0.2, "qty": 1},
                {"item": "Осколок кристалла", "chance": 0.1, "qty": 1},
            ], None, 0, 0, 8, 0, 0, 0,
             "Старый главарь крысиной армады. Носит ржавый шлем от кастрюли и "
             "считает себя генералом: отдаёт команды, но подопечные его не слушают. "
             "Пока он жив — крысы будут лезть со всех сторон."),
        },
        {
            # Этаж 2: 8 комнат + 9-я — «Король крыс» (главный босс).
            "rooms": 8,
            "enemies": [
                ("Прислужник короля", 22, 5, 0, False, [
                    {"item": "Хвост крысы", "chance": 0.3, "qty": 1},
                    {"item": "Кусочек королевского сыра", "chance": 0.08, "qty": 1},
                ], None, 0, 0, 9, 25, 3, 0,
                 "Личный гонец Короля крыс. Крыса, которая научилась держать палку. "
                 "Плохо говорит, хорошо дерётся — и очень больно кусается."),
                ("Чумная крыса", 25, 6, 0, False, [
                    {"item": "Хвост крысы", "chance": 0.35, "qty": 1},
                    {"item": "Коготь чумной крысы", "chance": 0.1, "qty": 1},
                ], None, 20, 3, 8, 35, 4, 0,
                 "Носитель заразы. Укус оставляет рваные раны, которые долго кровоточат. "
                 "Если она прокусит броню — считай, ты уже истекаешь кровью."),
                ("Морозный паук", 26, 5, 0, False, [
                    {"item": "Паутина паука", "chance": 0.15, "qty": 1},
                    {"item": "Лапка паука", "chance": 0.2, "qty": 1},
                    {"item": "Сосулька-паутина", "chance": 0.05, "qty": 1},
                ], None, 15, 3, 10, 0, 0, 35,
                 "Мутировавший паук с ледяной жилы. Плетёт паутину из мороза: "
                 "затянет жертву — и та начинает мёрзнуть даже в летнем подвале."),
            ],
            "boss": ("Король крыс", 80, 9, 20, True, [
                {"item": "Хвост крысы", "chance": 0.5, "qty": 3},
                {"item": "Осколок кристалла", "chance": 0.3, "qty": 1},
                {"item": "Метка Короля крыс", "chance": 0.1, "qty": 1},
            ], "assets/img/enemies/rat_king.jpg", 0, 0, 12, 30, 5, 0,
             "Повелитель крыс и хозяин подвала. Набрал вес, но не потерял хватку. "
             "Один свист — и на защиту логова поднимается вся крысиная армада."),
        },
    ],
}


def _legacy_effects_json(poison_chance=0, poison_dmg=0, bleed_chance=0,
                         bleed_dmg=0, frostbite_chance=0) -> str:
    """Собирает JSON on_hit_effects из legacy-полей кортежа сида данжа."""
    effects = []
    if int(bleed_chance or 0) > 0:
        eff = {"kind": "bleed", "chance": int(bleed_chance)}
        if int(bleed_dmg or 0) > 0:
            eff["dmg"] = int(bleed_dmg)
        effects.append(eff)
    if int(poison_chance or 0) > 0:
        eff = {"kind": "poison", "chance": int(poison_chance)}
        if int(poison_dmg or 0) > 0:
            eff["dmg"] = int(poison_dmg)
        effects.append(eff)
    if int(frostbite_chance or 0) > 0:
        effects.append({
            "kind": "frostbite", "chance": int(frostbite_chance),
            "rounds": config.ON_HIT_EFFECTS["frostbite"].get("default_rounds", 4),
        })
    return json.dumps(effects, ensure_ascii=False)


def _enemy_to_fields(enemy):
    """Раскладывает кортеж врага DEFAULT_DUNGEON в словарь полей БД.

    Позиции: name, hp, atk, reward, is_boss, drops, image, poison_chance,
    poison_dmg, dodge, bleed_chance, bleed_dmg, frostbite_chance, description.
    """
    (name, hp, atk, reward, is_boss, drops) = enemy[:6]
    poison_chance = enemy[7] if len(enemy) > 7 else 0
    poison_dmg = enemy[8] if len(enemy) > 8 else 0
    bleed_chance = enemy[10] if len(enemy) > 10 else 0
    bleed_dmg = enemy[11] if len(enemy) > 11 else 0
    frostbite_chance = enemy[12] if len(enemy) > 12 else 0
    return {
        "name": name,
        "hp": hp,
        "attack": atk,
        "reward_nm": reward,
        "is_boss": int(is_boss),
        "drops": drops,
        "image": enemy[6] if len(enemy) > 6 else None,
        "poison_chance": poison_chance,
        "poison_dmg": poison_dmg,
        "dodge": enemy[9] if len(enemy) > 9 else 0,
        "bleed_chance": bleed_chance,
        "bleed_dmg": bleed_dmg,
        "frostbite_chance": frostbite_chance,
        "description": enemy[13] if len(enemy) > 13 else None,
        # v0.38.0: единая система эффектов при ударе — JSON из legacy-полей.
        "on_hit_effects": _legacy_effects_json(
            poison_chance, poison_dmg, bleed_chance, bleed_dmg, frostbite_chance),
    }


DUNGEON_ENEMY_INSERT_COLS = (
    "dungeon_id, floor, name, hp, attack, reward_nm, is_boss, drops, image, "
    "poison_chance, poison_dmg, dodge, bleed_chance, bleed_dmg, frostbite_chance, "
    "description, on_hit_effects"
)


async def seed_dungeon():
    conn = await get_db()
    cursor = await conn.execute("SELECT COUNT(*) as c FROM dungeons")
    row = await cursor.fetchone()
    if row['c'] > 0:
        return False

    rooms_map = ",".join(["?"] * len(DEFAULT_DUNGEON["floors"]))
    rooms_vals = [floor_data.get("rooms", 10) for floor_data in DEFAULT_DUNGEON["floors"]]
    cur = await conn.execute(
        "INSERT INTO dungeons (name, description, floors_count, rooms_per_floor, rooms_map) VALUES (?, ?, ?, ?, ?)",
        (DEFAULT_DUNGEON["name"], DEFAULT_DUNGEON["description"],
         len(DEFAULT_DUNGEON["floors"]), rooms_vals[0] if rooms_vals else 10,
         json.dumps(rooms_vals, ensure_ascii=False))
    )
    dungeon_id = cur.lastrowid

    for floor_idx, floor_data in enumerate(DEFAULT_DUNGEON["floors"], 1):
        for enemy in floor_data["enemies"]:
            f = _enemy_to_fields(enemy)
            await conn.execute(
                f"INSERT INTO dungeon_enemies ({DUNGEON_ENEMY_INSERT_COLS}) "
                f"VALUES ({','.join(['?'] * 17)})",
                (dungeon_id, floor_idx, f["name"], f["hp"], f["attack"], f["reward_nm"],
                 f["is_boss"], json.dumps(f["drops"], ensure_ascii=False), f["image"],
                 f["poison_chance"], f["poison_dmg"], f["dodge"],
                 f["bleed_chance"], f["bleed_dmg"], f["frostbite_chance"],
                 f["description"], f["on_hit_effects"])
            )
        boss = floor_data["boss"]
        bf = _enemy_to_fields(boss)
        await conn.execute(
            f"INSERT INTO dungeon_enemies ({DUNGEON_ENEMY_INSERT_COLS}) "
            f"VALUES ({','.join(['?'] * 17)})",
            (dungeon_id, floor_idx, bf["name"], bf["hp"], bf["attack"], bf["reward_nm"],
             bf["is_boss"], json.dumps(bf["drops"], ensure_ascii=False), bf["image"],
             bf["poison_chance"], bf["poison_dmg"], bf["dodge"],
             bf["bleed_chance"], bf["bleed_dmg"], bf["frostbite_chance"],
             bf["description"], bf["on_hit_effects"])
        )

    await conn.commit()
    return True


# ============ ДАНЖ: КУРС ВЫЖИВАНИЯ ДЛЯ ПИЛОТОВ (К.В.П.) ============

KVP_DUNGEON_NAME = "Курс Выживания для Пилотов (К.В.П.)"
KVP_BADGE_NAME = "Значок В.У.С.П."
# Эксклюзивная награда босса курса. Заменила «Офицерский стек» (⚔️2), который был
# его старой версией: та же роль в игре, но слабее и без эффекта. Единственный
# источник трости — босс К.В.П., один раз на аккаунт (см. kvp.py CANE_CHANCE).
KVP_CANE_NAME = "Сержантская трость"
KVP_MAX_COMPLETIONS = 5
KVP_OD_COST = 5  # стоимость прохождения препятствия (одиночное действие)

# Предметы, которые нельзя передать другому игроку. Трость КВП — личная награда за
# босса: её можно продать скупщику (sell_price), но нельзя ни отдать, ни выставить
# на рынок. Проверка идёт по названию, а не по флагу loot_only: лут (кабан, моллюск)
# игроками передаётся свободно.
UNTRANSFERABLE_ITEMS = frozenset({KVP_CANE_NAME, config.PASSPORT_ITEM_NAME, config.OMS_FLASK_NAME})

# Враги курса: (name, hp, atk, reward, is_boss, drops, image, poison_chance, poison_dmg, dodge, description)
KVP_ENEMIES = [
    ("Ефрейтор", 15, 2, 0, False, [], None, 0, 0, 5,
     "Если Ефрейтор без оружия спотыкается о собственную нерасторопность, курс считается пройденным."),
    ("Старший сержант", 40, 5, 0, True, [], None, 0, 0, 10,
     "Командир курса. Самый страшный босс — способен отчитать так, что хочется покинуть часть."),
]


async def seed_kvp():
    """Создаёт тренировочный данж К.В.П. с врагами (Ефрейтор, Старший сержант), если его нет."""
    conn = await get_db()
    cursor = await conn.execute("SELECT id FROM dungeons WHERE name = ?", (KVP_DUNGEON_NAME,))
    existing = await cursor.fetchone()
    if existing:
        # Разовая миграция текста описания (не трогаем ручные правки админа).
        await conn.execute(
            "UPDATE dungeons SET description = ? WHERE id = ? AND description = ?",
            ("Курс выживания для пилотов. Набор испытаний для пилотов ВВС Нордхайма.",
             existing['id'],
             "Тренировочный полигон для пилотов: 8 комнат со случайными препятствиями и боссом.")
        )
        # Синхронизируем боевые характеристики врагов курса с кодом (HP/АТК/уклонение),
        # не трогая описания и картинки, которые мог править админ.
        # Врагов, которых правил админ через бота (admin_tuned=1), не перезаписываем.
        for (name, hp, atk, reward, is_boss, drops, image, pc, pd, dodge, desc) in KVP_ENEMIES:
            await conn.execute(
                "UPDATE dungeon_enemies SET hp = ?, attack = ?, dodge = ? "
                "WHERE dungeon_id = ? AND name = ? AND is_boss = ? AND admin_tuned = 0",
                (hp, atk, dodge, existing['id'], name, int(is_boss))
            )
        await conn.commit()
        return existing['id']

    cur = await conn.execute(
        "INSERT INTO dungeons (name, description, floors_count, rooms_per_floor, is_training) VALUES (?,?,?,?,?)",
        (KVP_DUNGEON_NAME,
         "Курс выживания для пилотов. Набор испытаний для пилотов ВВС Нордхайма.",
         1, 8, 1)
    )
    dungeon_id = cur.lastrowid

    for name, hp, atk, reward, is_boss, drops, image, poison_chance, poison_dmg, dodge, desc in KVP_ENEMIES:
        await conn.execute(
            "INSERT INTO dungeon_enemies (dungeon_id, floor, name, hp, attack, reward_nm, is_boss, drops, image, poison_chance, poison_dmg, dodge, description, on_hit_effects) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (dungeon_id, 1, name, hp, atk, reward, int(is_boss),
             json.dumps(drops, ensure_ascii=False), image, poison_chance, poison_dmg, dodge, desc,
             _legacy_effects_json(poison_chance, poison_dmg))
        )
    await conn.commit()
    return dungeon_id


async def get_kvp_dungeon():
    """Возвращает тренировочный данж К.В.П. или None."""
    dungeons = await get_all_dungeons(training=True)
    return dungeons[0] if dungeons else None


async def ensure_kvp_items():
    """Обеспечивает эксклюзивный предмет К.В.П. — «Сержантскую трость».

    Трость заменила «Офицерский стек» (v0.18.0): стек был её более слабой версией
    (⚔️2 без эффекта), и он же был прописан сидом — из-за чего предмет нельзя было
    вывести из игры, он воскресал при каждом старте. Теперь трость создаётся
    только если её ещё нет: параметры, выставленные админом (цена, остаток,
    эффект), не перетираются.

    Трость не продаётся в магазине (loot_only), единственный источник — босс
    курса, один раз на аккаунт (см. kvp.py CANE_CHANCE).
    """
    conn = await get_db()
    cursor = await conn.execute("SELECT id FROM items WHERE name = ?", (KVP_CANE_NAME,))
    if await cursor.fetchone():
        return
    await add_item(
        name=KVP_CANE_NAME,
        description=("Трость Старшего сержанта. Замахнётся — и противник на пару "
                     "ходов теряет бой."),
        price=200, sell_price=100, rarity=2, category="weapon",
        stock=-1, added_by=0, ap_cost=0,
        damage=3, heal=0, armor=0, drink_effect=None,
        weapon_effect="stun", loot_only=1,
    )


async def ensure_duel_items():
    """Товары Дома Дуэлей: дуэльные перчатки (отдельный слот) и клубная карта.

    Оба предмета продаются в обычном магазине с доступа с пилота второго класса.
    Перчатки — экипировка (слот 'duel', категория 'duel_gear', урон 7): работают
    только в дуэлях, в PvE не учитываются. Карта — членский билет клуба.
    Идемпотентно: если предмет уже есть, параметры админа не перетираются.
    """
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT id FROM items WHERE name = ?", (config.DUEL_GLOVES_NAME,))
    if not await cursor.fetchone():
        await add_item(
            name=config.DUEL_GLOVES_NAME,
            description=("Перчатки для дуэлей в Доме Дуэлей. Работают только в "
                         "поединках на арене, в других боях бесполезны."),
            price=config.DUEL_GLOVES_PRICE, sell_price=config.DUEL_GLOVES_SELL,
            rarity=3, category="duel_gear", stock=-1, added_by=0, ap_cost=0,
            damage=config.DUEL_GLOVES_DAMAGE, heal=0, armor=0,
            equip_slot="duel", required_status=config.DUEL_ACCESS_TAG,
        )
    cursor = await conn.execute(
        "SELECT id FROM items WHERE name = ?", (config.DUEL_CLUB_CARD_NAME,))
    if not await cursor.fetchone():
        await add_item(
            name=config.DUEL_CLUB_CARD_NAME,
            description=("Членский билет Дома Дуэлей. Даёт право вызывать "
                         "пилотов на арену и принимать вызовы."),
            price=config.DUEL_CLUB_CARD_PRICE, sell_price=config.DUEL_CLUB_CARD_SELL,
            rarity=2, category="duel_card", stock=-1, added_by=0, ap_cost=0,
            required_status=config.DUEL_ACCESS_TAG,
        )
    # v0.23.3: цены предметов снижены и порог доступа опущен до pilot2. Уже
    # созданные на проде строки правим только пока они на СТАРЫХ значениях —
    # ручные правки админа (иная цена/статус) не затираются.
    await conn.execute(
        "UPDATE items SET price = ?, sell_price = ? "
        "WHERE name = ? AND price = ? AND sell_price = ?",
        (config.DUEL_GLOVES_PRICE, config.DUEL_GLOVES_SELL,
         config.DUEL_GLOVES_NAME, 400, 200))
    await conn.execute(
        "UPDATE items SET price = ?, sell_price = ? "
        "WHERE name = ? AND price = ? AND sell_price = ?",
        (config.DUEL_CLUB_CARD_PRICE, config.DUEL_CLUB_CARD_SELL,
         config.DUEL_CLUB_CARD_NAME, 300, 150))
    await conn.execute(
        "UPDATE items SET required_status = ? "
        "WHERE required_status = 'pilot1' AND name IN (?, ?)",
        (config.DUEL_ACCESS_TAG, config.DUEL_GLOVES_NAME, config.DUEL_CLUB_CARD_NAME))
    await conn.commit()


async def cleanup_mojibake_duel_items() -> int:
    """Удаляет дубли товаров арены, появившиеся до v0.23.6 из-за битой кодировки
    config (UTF-8, прочитанный как cp1251 и сохранённый обратно как UTF-8).

    Такие строки невалидны и задваивают товары в магазине арены. Возвращает
    число убранных строк. Если у предмета есть владельцы — прячет его (is_available=0),
    иначе удаляет.
    """
    conn = await get_db()
    junk_names = []
    for name in (config.DUEL_GLOVES_NAME, config.DUEL_CLUB_CARD_NAME):
        try:
            junk_names.append(name.encode("utf-8").decode("cp1251"))
        except (UnicodeEncodeError, UnicodeDecodeError):
            pass
    if not junk_names:
        return 0
    placeholders = ",".join("?" * len(junk_names))
    cursor = await conn.execute(
        f"SELECT id FROM items WHERE name IN ({placeholders})", tuple(junk_names))
    ids = [r['id'] for r in await cursor.fetchall()]
    if not ids:
        return 0
    removed = 0
    for item_id in ids:
        cursor = await conn.execute(
            "SELECT 1 FROM inventory WHERE item_id = ? LIMIT 1", (item_id,))
        if await cursor.fetchone():
            await conn.execute(
                "UPDATE items SET is_available = 0 WHERE id = ?", (item_id,))
        else:
            await conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
        removed += 1
    await conn.commit()
    return removed


def _demojibake(text: str):
    """Восстанавливает строку, дважды перекодированную UTF-8 → cp1251 → UTF-8.

    Возвращает исправленный текст или None, если строка не является mojibake
    (или не восстанавливается). Надёжный признак: cp1251-байты строки снова
    читаются как UTF-8. Для корректного русского текста это почти никогда не
    проходит, поэтому ложных срабатываний практически нет.
    """
    if not text:
        return None
    try:
        fixed = text.encode("cp1251").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return None
    return fixed if fixed and fixed != text else None


async def _merge_item_refs(conn, bad_id: int, good_id: int):
    """Переносит все ссылки на предмет bad_id на предмет good_id (слияние дублей).

    Инвентарь сливается с суммированием количеств; остальные ссылки (снаряжение,
    дропы, рецепты, лоты, очереди) перепривязываются. Сама строка items удаляется
    вызывающим кодом.
    """
    # Инвентарь: у кого есть оба предмета — складываем количества.
    await conn.execute(
        "UPDATE inventory SET quantity = quantity + "
        "(SELECT b.quantity FROM inventory b WHERE b.user_id = inventory.user_id AND b.item_id = ?) "
        "WHERE item_id = ? AND EXISTS "
        "(SELECT 1 FROM inventory b WHERE b.user_id = inventory.user_id AND b.item_id = ?)",
        (bad_id, good_id, bad_id))
    await conn.execute(
        "DELETE FROM inventory WHERE item_id = ? AND EXISTS "
        "(SELECT 1 FROM inventory g WHERE g.user_id = inventory.user_id AND g.item_id = ?)",
        (bad_id, good_id))
    await conn.execute("UPDATE inventory SET item_id = ? WHERE item_id = ?", (good_id, bad_id))

    # Прочие однострочные ссылки на предмет.
    for table, col in (("player_dungeon_inventory", "item_id"),
                       ("dungeon_rewards", "item_id"),
                       ("dungeon_items", "item_id"),
                       ("resource_sources", "item_id"),
                       ("fish_catches", "item_id"),
                       ("market_items", "item_id"),
                       ("market_fish", "item_id"),
                       ("water_fish", "item_id"),
                       ("production_queue", "recipe_item_id"),
                       ("buildings", "production_item_id")):
        await conn.execute(f"UPDATE {table} SET {col} = ? WHERE {col} = ?", (good_id, bad_id))
    await conn.execute("UPDATE trades SET from_item_id = ? WHERE from_item_id = ?", (good_id, bad_id))
    await conn.execute("UPDATE trades SET to_item_id = ? WHERE to_item_id = ?", (good_id, bad_id))

    # Снаряжение игроков (JSON-слоты).
    cur = await conn.execute(
        "SELECT user_id, equipment FROM users WHERE equipment IS NOT NULL AND equipment != '{}'")
    for row in await cur.fetchall():
        try:
            eq = json.loads(row["equipment"])
        except (ValueError, TypeError):
            continue
        changed = False
        for slot, val in list(eq.items()):
            if val == bad_id:
                eq[slot] = good_id
                changed = True
        if changed:
            await conn.execute("UPDATE users SET equipment = ? WHERE user_id = ?",
                               (json.dumps(eq, ensure_ascii=False), row["user_id"]))

    # Дропы врагов (JSON-список с item_id).
    cur = await conn.execute(
        "SELECT id, drops FROM dungeon_enemies WHERE drops IS NOT NULL AND drops != '[]'")
    for row in await cur.fetchall():
        try:
            dlist = json.loads(row["drops"])
        except (ValueError, TypeError):
            continue
        if not isinstance(dlist, list):
            continue
        changed = False
        for d in dlist:
            if isinstance(d, dict) and d.get("item_id") is not None and int(d["item_id"]) == bad_id:
                d["item_id"] = good_id
                changed = True
        if changed:
            await conn.execute(
                "UPDATE dungeon_enemies SET drops = ?, admin_tuned = 1 WHERE id = ?",
                (json.dumps(dlist, ensure_ascii=False), row["id"]))

    # Ингредиенты рецептов (JSON-список).
    cur = await conn.execute(
        "SELECT id, ingredients FROM recipes WHERE ingredients IS NOT NULL AND ingredients != '[]'")
    for row in await cur.fetchall():
        try:
            ing = json.loads(row["ingredients"])
        except (ValueError, TypeError):
            continue
        if not isinstance(ing, list):
            continue
        changed = False
        for e in ing:
            if isinstance(e, dict) and e.get("item_id") is not None and int(e["item_id"]) == bad_id:
                e["item_id"] = good_id
                changed = True
        if changed:
            await conn.execute("UPDATE recipes SET ingredients = ? WHERE id = ?",
                               (json.dumps(ing, ensure_ascii=False), row["id"]))


async def repair_mojibake_entities() -> dict:
    """Чинит записи с битой кодировкой (UTF-8, прочитанный как cp1251).

    Причина: раньше config.py на короткое время был дважды перекодирован, и
    `ensure_*` засеяли предметы/награды с «крякозябрами» — появлялись дубли товаров
    (например, «Буклет туриста» и его битый двойник). Здесь:
      * если у битой записи есть корректный двойник по имени — переносим все ссылки
        на двойника и удаляем битую строку (слияние);
      * иначе — восстанавливаем имя/описание на месте.
    Идемпотентно. Возвращает отчёт по категориям.
    """
    conn = await get_db()
    report = {"items_merged": 0, "items_fixed": 0,
              "awards_merged": 0, "awards_fixed": 0}

    cur = await conn.execute("SELECT id, name, description FROM items")
    for row in await cur.fetchall():
        fixed = _demojibake(row["name"])
        if not fixed:
            continue
        cur2 = await conn.execute(
            "SELECT id FROM items WHERE name = ? AND id != ?", (fixed, row["id"]))
        twin = await cur2.fetchone()
        if twin:
            await _merge_item_refs(conn, row["id"], twin["id"])
            await conn.execute("DELETE FROM items WHERE id = ?", (row["id"],))
            report["items_merged"] += 1
        else:
            desc_fixed = _demojibake(row["description"]) or row["description"]
            await conn.execute(
                "UPDATE items SET name = ?, description = ? WHERE id = ?",
                (fixed, desc_fixed, row["id"]))
            report["items_fixed"] += 1

    cur = await conn.execute("SELECT id, name, description FROM awards")
    for row in await cur.fetchall():
        fixed = _demojibake(row["name"])
        if not fixed:
            continue
        cur2 = await conn.execute(
            "SELECT id FROM awards WHERE name = ? AND id != ?", (fixed, row["id"]))
        twin = await cur2.fetchone()
        if twin:
            await conn.execute(
                "UPDATE user_awards SET award_id = ? WHERE award_id = ?", (twin["id"], row["id"]))
            await conn.execute(
                "UPDATE award_monthly_paid SET award_id = ? WHERE award_id = ?",
                (twin["id"], row["id"]))
            await conn.execute("DELETE FROM awards WHERE id = ?", (row["id"],))
            report["awards_merged"] += 1
        else:
            desc_fixed = _demojibake(row["description"]) or row["description"]
            await conn.execute(
                "UPDATE awards SET name = ?, description = ? WHERE id = ?",
                (fixed, desc_fixed, row["id"]))
            report["awards_fixed"] += 1

    await conn.commit()
    return report


async def ensure_kvp_award():
    KVP_BADGE_DESCRIPTION = (
        "Выживание, уклонение, сопротивление и побег. Постоянный бонус: "
        "+2% урона и +3% уклонения в подземельях."
    )
    await create_award(
        name=KVP_BADGE_NAME,
        description=KVP_BADGE_DESCRIPTION,
        emoji="🎖️",
        created_by=None,
    )
    conn = await get_db()
    cursor = await conn.execute("SELECT id FROM awards WHERE name = ?", (KVP_BADGE_NAME,))
    row = await cursor.fetchone()
    if row:
        await conn.execute(
            "UPDATE awards SET description = ? WHERE id = ? AND description != ?",
            (KVP_BADGE_DESCRIPTION, row['id'], KVP_BADGE_DESCRIPTION)
        )
        # Дефолтные бонусы нашивки (2% атаки, 3% уклонения) — только пока не настроены
        # (колонки имеют DEFAULT 0, поэтому «не настроен» = 0/0).
        await conn.execute(
            "UPDATE awards SET bonus_attack = ?, bonus_dodge = ? "
            "WHERE id = ? AND bonus_attack = 0 AND bonus_dodge = 0",
            (2, 3, row['id'])
        )
        await conn.commit()


# ── Буклет туриста ─────────────────────────────────────────────────────────────

async def get_booklet_item():
    """Предмет «Буклет туриста» из каталога (None, если ещё не создан)."""
    return await get_item_by_name(config.TOURIST_BOOKLET_NAME)


async def ensure_tourist_booklet():
    """Создаёт предмет «Буклет туриста» и награду «Опытный турист», если их нет.

    Как и ensure_kvp_items: предмет создаётся только при отсутствии, ручные правки
    админа (цена, описание) не перетираются. Буклет в сувенирной категории — виден
    и туристам, и гражданам; продажа отключена (sell_price = 0).
    """
    item = await get_booklet_item()
    if not item:
        await add_item(
            name=config.TOURIST_BOOKLET_NAME,
            description=config.TOURIST_BOOKLET_DESCRIPTION,
            price=config.TOURIST_BOOKLET_PRICE,
            sell_price=config.TOURIST_BOOKLET_SELL_PRICE,
            rarity=1, category="souvenirs",
            stock=-1, added_by=0, ap_cost=0,
            damage=0, heal=0, armor=0, drink_effect=None,
            weapon_effect=None, loot_only=0,
        )
    await create_award(
        name=config.TOURIST_BOOKLET_AWARD,
        description=config.TOURIST_BOOKLET_AWARD_DESCRIPTION,
        emoji=config.TOURIST_BOOKLET_AWARD_EMOJI,
        created_by=None,
        reward_nm=config.TOURIST_BOOKLET_REWARD_NM,
    )
    # У уже существующей награды (созданной до появления премий) проставляем
    # разовую премию один раз — при условии, что её ещё не настраивал админ
    # (0 = не настроено). Дальше премией рулит редактор наград.
    conn = await get_db()
    await conn.execute(
        "UPDATE awards SET reward_nm = ? WHERE name = ? AND reward_nm = 0",
        (config.TOURIST_BOOKLET_REWARD_NM, config.TOURIST_BOOKLET_AWARD)
    )
    await conn.commit()


SEAWEED_ITEM_NAME = "Кусочек водорослей"


async def sync_seaweed_item_photo() -> bool:
    """Главное фото предмета «Кусочек водорослей» = фото озёрного мусора (water_junk).

    Админ грузит картинку в озёрный мусор; предмет (карточка, инвентарь, магазин) берёт
    её же. Водохранилищный мусор без своего фото падает на фото предмета — картинка та же.
    Идемпотентно: пишет только при отличии. Возвращает True, если значение обновлено.
    """
    conn = await get_db()
    lake = await (await conn.execute(
        "SELECT photo_file_id FROM water_junk WHERE water = 'lake' AND name = ?",
        (SEAWEED_ITEM_NAME,))).fetchone()
    photo = lake['photo_file_id'] if lake and lake['photo_file_id'] else None
    if not photo:
        return False
    cursor = await conn.execute(
        "UPDATE items SET photo_file_id = ? WHERE name = ? AND COALESCE(photo_file_id, '') != ?",
        (photo, SEAWEED_ITEM_NAME, photo))
    await conn.commit()
    return cursor.rowcount > 0


# ── Достижение «Теперь Я Гендальф Белый!» (редкое, 🧙, один уровень) ─────────
# Описание и бонус уровня — в ACHIEVEMENTS_DEF["gandalf"]; строку awards создаёт
# ensure_achievements(). Скидка 1% в магазине — bonus_shop_discount уровня (в процентах),
# её суммирует get_award_bonus(), так что одна строка user_awards = одна скидка.
# Выдаётся ретро всем, кто использовал «Мука» (по activity_log).
GANDALF_AKEY = "gandalf"
GANDALF_AWARD_NAME = "Теперь Я Гендальф Белый!"
GANDALF_AWARD_DISCOUNT_PCT = 1
GANDALF_FLOUR_NAME = "Мука"
# Id строки уровня хранится в settings: переименование не создаст дубль.
GANDALF_AWARD_SETTING = "gandalf_award_id"
GANDALF_RETRO_SETTING = "gandalf_retro_granted"


async def ensure_gandalf_achievement() -> int | None:
    """Ачивка «Гендальф»: переносит старую награду, один раз выдаёт по «Мука», ведёт user_achievements.

    Нужен ensure_achievements() (создаёт строку уровня). Возвращает id строки уровня.
    Идемпотентно: строка ищется по achievement_key/уровню, а не по имени. Старая награда
    (id из settings), если она осталась отдельной строкой, сливается в строку уровня:
    выдачи переносятся без дублей, сама строка удаляется. Ретро помечено в settings.
    """
    conn = await get_db()
    row = await (await conn.execute(
        "SELECT id FROM awards WHERE achievement_key = ? AND achievement_level = 1",
        (GANDALF_AKEY,))).fetchone()
    if not row:
        return None
    award_id = row['id']

    saved = await get_setting(GANDALF_AWARD_SETTING)
    if saved and str(saved).isdigit() and int(saved) != award_id:
        legacy_id = int(saved)
        legacy = await (await conn.execute(
            "SELECT id FROM awards WHERE id = ? AND achievement_key IS NULL", (legacy_id,))).fetchone()
        if legacy:
            await conn.execute(
                "UPDATE user_awards SET award_id = ? WHERE award_id = ? AND user_id NOT IN "
                "(SELECT user_id FROM user_awards WHERE award_id = ?)",
                (award_id, legacy_id, award_id))
            await conn.execute("DELETE FROM user_awards WHERE award_id = ?", (legacy_id,))
            await conn.execute("DELETE FROM awards WHERE id = ?", (legacy_id,))
            await conn.commit()
    await set_setting(GANDALF_AWARD_SETTING, str(award_id))

    if not await get_setting(GANDALF_RETRO_SETTING):
        await conn.execute(
            "INSERT INTO user_awards (user_id, award_id, granted_by, comment) "
            "SELECT DISTINCT al.user_id, ?, NULL, 'Ретро: использовал «Мука»' "
            "FROM activity_log al JOIN users u ON u.user_id = al.user_id "
            "WHERE al.action = 'item_use' AND al.details LIKE ? "
            "AND NOT EXISTS (SELECT 1 FROM user_awards ua "
            "WHERE ua.user_id = al.user_id AND ua.award_id = ?)",
            (award_id, f"%Использовал «{GANDALF_FLOUR_NAME}»%", award_id))
        await conn.commit()
        await set_setting(GANDALF_RETRO_SETTING, "1")

    await conn.execute(
        "INSERT INTO user_achievements (user_id, akey, level, progress, updated_at) "
        "SELECT DISTINCT ua.user_id, ?, 1, 1, datetime('now') FROM user_awards ua "
        "WHERE ua.award_id = ? "
        "ON CONFLICT(user_id, akey) DO NOTHING",
        (GANDALF_AKEY, award_id))
    await conn.commit()
    return award_id


async def ensure_passport_item():
    """Создаёт предмет «Паспорт Нордхайма» (категория «Документы»), если его нет.

    Предмет не продаётся, не выставляется на рынок и не показывается в магазине
    (is_available = 0): паспорт появляется у пилота только при выдаче главой КГБ.
    """
    item = await get_item_by_name(config.PASSPORT_ITEM_NAME)
    if not item:
        await add_item(
            name=config.PASSPORT_ITEM_NAME,
            description="Личный документ пилота Нордхайма. Не продаётся и не передаётся.",
            price=0, sell_price=0, rarity=2, category=config.PASSPORT_CATEGORY,
            stock=-1, added_by=0, ap_cost=0, damage=0, heal=0, armor=0,
            drink_effect=None, weapon_effect=None, loot_only=0,
        )
        item = await get_item_by_name(config.PASSPORT_ITEM_NAME)
    if item and item['is_available']:
        await update_item(item['id'], is_available=0)


async def get_passport(user_id: int):
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM passports WHERE user_id = ?", (user_id,))
    return await cursor.fetchone()


async def passport_number_taken(series: str, number: str, exclude_user: int = None) -> bool:
    """Занята ли пара серия+номер другим пилотом (при выдаче своему же — не занята)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT user_id FROM passports WHERE series = ? AND number = ?", (series, number))
    row = await cursor.fetchone()
    return bool(row) and (exclude_user is None or int(row['user_id']) != int(exclude_user))


async def get_passport_map() -> dict:
    """{user_id: паспорт} для всех пилотов, у кого выдан паспорт."""
    conn = await get_db()
    cursor = await conn.execute("SELECT user_id, series, number FROM passports")
    return {int(r['user_id']): dict(r) for r in await cursor.fetchall()}


async def get_passport_archive() -> list:
    """Все выданные паспорта (текущие) для архива КГБ, по дате выдачи (новые сверху)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT p.user_id, p.series, p.number, p.issue_date, p.issued_at, "
        "COALESCE(u.first_name, u.username, CAST(p.user_id AS TEXT)) AS name "
        "FROM passports p LEFT JOIN users u ON u.user_id = p.user_id "
        "ORDER BY p.issued_at DESC, p.user_id DESC")
    return [dict(r) for r in await cursor.fetchall()]


async def get_passport_history(user_id: int) -> list:
    """Старые паспорта пилота (серия, номер, дата выдачи), от новых к старым."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT series, number, issue_date, replaced_at FROM passport_history "
        "WHERE user_id = ? ORDER BY id DESC", (user_id,))
    return [dict(r) for r in await cursor.fetchall()]


async def issue_passport(user_id: int, data: dict, issued_by: int) -> None:
    """Сохраняет паспорт пилота и кладёт предмет в инвентарь.

    При перевыдачи старый паспорт уходит в passport_history: только серия, номер и
    дата выдачи. Полные данные старого паспорта не сохраняются.
    """
    conn = await get_db()
    old = await get_passport(user_id)
    if old:
        await conn.execute(
            "INSERT INTO passport_history (user_id, series, number, issue_date, replaced_by) "
            "VALUES (?, ?, ?, ?, ?)",
            (user_id, old['series'], old['number'], old['issue_date'], issued_by))
    await conn.execute(
        """INSERT OR REPLACE INTO passports
           (user_id, series, number, full_name, position, rank, sex, marital_status,
            birth_date, issue_date, distinguishing_marks, photo_file_id, issued_by, issued_at)
           VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, datetime('now'))""",
        (user_id, data['series'], data['number'], data['full_name'], data['position'],
         data['rank'], data['sex'], data['marital_status'], data['birth_date'],
         data['issue_date'], data['distinguishing_marks'], data.get('photo_file_id'),
         issued_by))
    await conn.commit()
    item = await get_item_by_name(config.PASSPORT_ITEM_NAME)
    if item:
        inv = await get_inventory_item(user_id, item['id'])
        if not inv or (inv['quantity'] or 0) < 1:
            await add_inventory_item(user_id, item['id'], 1)


async def has_booklet(user_id: int) -> bool:
    """Есть ли у игрока «Буклет туриста» в инвентаре."""
    item = await get_booklet_item()
    if not item:
        return False
    inv = await get_inventory_item(user_id, item['id'])
    return bool(inv and inv['quantity'] > 0)


async def mark_booklet_visit(user_id: int, location_key: str):
    """Отмечает локацию в буклете, если ключ входит в список буклета и буклет есть.

    Пишется только НОВОЕ посещение (после покупки) — ретроспективы нет: без буклета
    в инвентаре записи не создаются.
    """
    if location_key not in config.TOURIST_BOOKLET_LOCATIONS:
        return
    if not await has_booklet(user_id):
        return
    conn = await get_db()
    await conn.execute(
        "INSERT OR IGNORE INTO booklet_visits (user_id, location_key, visited_at) "
        "VALUES (?, ?, datetime('now'))",
        (user_id, location_key)
    )
    await conn.commit()


async def get_booklet_visits(user_id: int) -> set:
    """Набор посещённых ключей локаций буклета."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT location_key FROM booklet_visits WHERE user_id = ?", (user_id,))
    return {row['location_key'] for row in await cursor.fetchall()}


async def is_booklet_claimed(user_id: int) -> bool:
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT 1 FROM booklet_claims WHERE user_id = ?", (user_id,))
    return bool(await cursor.fetchone())


async def get_locations_by_keys(keys) -> dict:
    """{location_key: name} для переданных ключей (порядок key_dict Preserves)."""
    if not keys:
        return {}
    conn = await get_db()
    placeholders = ",".join("?" * len(list(keys)))
    cursor = await conn.execute(
        f"SELECT key, name FROM locations WHERE key IN ({placeholders})",
        tuple(keys))
    return {row['key']: row['name'] for row in await cursor.fetchall()}


async def claim_booklet_reward(user_id: int) -> tuple:
    """Выдача награды буклета: значок + 20 НМ, один раз на аккаунт.

    Возвращает (ok, текст). Проверяются все 9 локаций и отсутствие повторной
    выдачи; предмет не списывается — буклет остаётся как сувенир.
    """
    if await is_booklet_claimed(user_id):
        return False, "Награда за буклет уже получена."

    visits = await get_booklet_visits(user_id)
    needed = set(config.TOURIST_BOOKLET_LOCATIONS)
    missing = needed - visits
    if missing:
        names = await get_locations_by_keys(missing)
        labels = [names[k] or k for k in config.TOURIST_BOOKLET_LOCATIONS if k in missing]
        return False, (
            f"Посетил не все локации: не хватает — {', '.join(labels)}.\n"
            f"Собери {len(config.TOURIST_BOOKLET_LOCATIONS)}/{len(config.TOURIST_BOOKLET_LOCATIONS)}."
        )

    conn = await get_db()
    cursor = await conn.execute(
        "SELECT id FROM awards WHERE name = ?", (config.TOURIST_BOOKLET_AWARD,))
    award = await cursor.fetchone()
    if not award:
        return False, "Награда ещё не настроена — сообщи командованию."

    # Отмечаем получение и выдаём значок через grant_award: единственную точку
    # выдачи наград. Разовая премия (reward_nm) платится из казны, а не
    # создаётся из воздуха. При неудаче откатываем отметку — игрок повторит.
    try:
        await conn.execute(
            "INSERT INTO booklet_claims (user_id, claimed_at) VALUES (?, datetime('now'))",
            (user_id,))
        await conn.commit()
    except Exception:
        await conn.rollback()
        return False, "Не удалось получить награду — попробуй ещё раз."

    granted, _ = await grant_award(
        user_id, award['id'], None,
        comment=f"Буклет туриста: все {len(config.TOURIST_BOOKLET_LOCATIONS)} локаций")
    if not granted:
        await conn.execute("DELETE FROM booklet_claims WHERE user_id = ?", (user_id,))
        await conn.commit()
        return False, "Не удалось получить награду — попробуй ещё раз."

    await log_activity(
        user_id, "booklet_claim",
        f"Буклет туриста: награда «{config.TOURIST_BOOKLET_AWARD}», "
        f"+{config.TOURIST_BOOKLET_REWARD_NM} НМ из казны"
    )
    return True, (
        f"🧭 {config.TOURIST_BOOKLET_AWARD_EMOJI} «{config.TOURIST_BOOKLET_AWARD}» получен!\n"
        f"Все локации Нордхайма отмечены, командование не забудет такого гостя.\n\n"
        f"💰 Награда: +{config.TOURIST_BOOKLET_REWARD_NM} НМ (из казны)"
    )


async def ensure_kvp_user(user_id: int):
    """Гарантирует наличие строки прогресса К.В.П. для игрока."""
    conn = await get_db()
    await conn.execute(
        "INSERT OR IGNORE INTO player_kvp (user_id) VALUES (?)", (user_id,))
    await conn.commit()


async def get_kvp_progress(user_id: int):
    """Прогресс К.В.П.: {'completions', 'badge_awarded', 'stick_dropped'} или нулевые значения."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT completions, badge_awarded, stick_dropped FROM player_kvp WHERE user_id = ?",
        (user_id,)
    )
    row = await cursor.fetchone()
    if not row:
        return {"completions": 0, "badge_awarded": 0, "stick_dropped": 0}
    return dict(row)


async def increment_kvp_completions(user_id: int):
    await ensure_kvp_user(user_id)
    conn = await get_db()
    await conn.execute(
        "UPDATE player_kvp SET completions = completions + 1 WHERE user_id = ?", (user_id,))
    await conn.commit()


async def mark_kvp_badge(user_id: int):
    await ensure_kvp_user(user_id)
    conn = await get_db()
    await conn.execute(
        "UPDATE player_kvp SET badge_awarded = 1 WHERE user_id = ?", (user_id,))
    await conn.commit()


async def mark_kvp_stick(user_id: int):
    await ensure_kvp_user(user_id)
    conn = await get_db()
    await conn.execute(
        "UPDATE player_kvp SET stick_dropped = 1 WHERE user_id = ?", (user_id,))
    await conn.commit()


async def user_has_award_name(user_id: int, award_name: str) -> bool:
    """Есть ли у игрока награда с данным названием (постоянный бонус, экипировка не нужна)."""
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT 1 FROM user_awards ua
        JOIN awards a ON ua.award_id = a.id
        WHERE ua.user_id = ? AND a.name = ?
        LIMIT 1
    """, (user_id, award_name))
    return (await cursor.fetchone()) is not None


async def get_all_dungeons(training=None):
    """Все активные подземелья. training=None — все, True — только тренировочные, False — только боевые."""
    conn = await get_db()
    q = "SELECT * FROM dungeons WHERE is_active = 1"
    if training is not None:
        q += " AND is_training = ?"
        cursor = await conn.execute(q, (int(training),))
    else:
        cursor = await conn.execute(q)
    return await cursor.fetchall()


async def get_dungeon(dungeon_id: int):
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM dungeons WHERE id = ?", (dungeon_id,))
    return await cursor.fetchone()


async def get_dungeon_rooms_map(dungeon_id: int) -> list:
    """Число обычных комнат до босса по этажам данжа (JSON-массив, e.g. [9, 8]).

    Босс этажа встречается, когда room_number >= rooms_map[floor-1].
    Для старых данжей без rooms_map — фолбэк на rooms_per_floor.
    """
    dng = await get_dungeon(dungeon_id)
    if not dng:
        return []
    raw = dng.get('rooms_map') if 'rooms_map' in (dng.keys() if hasattr(dng, 'keys') else []) else None
    if not raw:
        return [int(dng['rooms_per_floor'] or 10)]
    try:
        rooms = json.loads(raw)
        if not isinstance(rooms, list) or not rooms:
            return [int(dng['rooms_per_floor'] or 10)]
        return [int(r) for r in rooms]
    except (ValueError, TypeError):
        return [int(dng['rooms_per_floor'] or 10)]


async def get_floor_enemies(dungeon_id: int, floor: int):
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT * FROM dungeon_enemies WHERE dungeon_id = ? AND floor = ?",
        (dungeon_id, floor)
    )
    return await cursor.fetchall()


async def get_enemy(enemy_id: int):
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM dungeon_enemies WHERE id = ?", (enemy_id,))
    return await cursor.fetchone()


async def get_dungeon_enemies(dungeon_id: int):
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT * FROM dungeon_enemies WHERE dungeon_id = ? ORDER BY is_boss, floor, id",
        (dungeon_id,)
    )
    return await cursor.fetchall()


# Поля врага, которые админ правит через бота.
ENEMY_EDITABLE_FIELDS = ("hp", "attack", "dodge", "armor", "poison_chance",
                         "poison_dmg", "reward_nm", "drops",
                         "bleed_chance", "bleed_dmg", "frostbite_chance",
                         "description", "image")


async def update_enemy_fields(enemy_id: int, **fields):
    """Правит характеристики врага через админ-бота; помечает admin_tuned=1,
    чтобы стартовая синхронизация (ensure_dungeon_enemy_drops / seed_kvp)
    больше не перезаписывала эти значения."""
    conn = await get_db()
    sets, vals = [], []
    for key, val in fields.items():
        if key not in ENEMY_EDITABLE_FIELDS:
            continue
        if key == "drops" and isinstance(val, list):
            val = json.dumps(val, ensure_ascii=False)
        sets.append(f"{key} = ?")
        vals.append(val)
    if not sets:
        return False
    sets.append("admin_tuned = 1")
    vals.append(enemy_id)
    await conn.execute(
        f"UPDATE dungeon_enemies SET {', '.join(sets)} WHERE id = ?", vals)
    await conn.commit()
    return True


async def get_enemy_drops(enemy_id: int) -> list:
    """Дропы врага как список dict; пустой список, если дропов нет."""
    enemy = await get_enemy(enemy_id)
    if not enemy or not enemy.get('drops'):
        return []
    try:
        drops = json.loads(enemy['drops'])
    except (json.JSONDecodeError, TypeError):
        return []
    return drops if isinstance(drops, list) else []


async def set_enemy_drops(enemy_id: int, drops: list):
    """Сохраняет список дропов врага (JSON) и помечает admin_tuned=1."""
    conn = await get_db()
    await conn.execute(
        "UPDATE dungeon_enemies SET drops = ?, admin_tuned = 1 WHERE id = ?",
        (json.dumps(drops, ensure_ascii=False), enemy_id))
    await conn.commit()


async def add_enemy_drop(enemy_id: int, item_id: int, chance: float, qty: int):
    """Добавляет дроп: item_id + шанс (0–1) + кол-во. Существующий item_id — заменяется."""
    drops = await get_enemy_drops(enemy_id)
    entry = {"item_id": item_id, "chance": chance, "qty": max(1, int(qty))}
    for d in drops:
        if d.get('item_id') == item_id:
            d.update(entry)
            await set_enemy_drops(enemy_id, drops)
            return
    drops.append(entry)
    await set_enemy_drops(enemy_id, drops)


async def remove_enemy_drop(enemy_id: int, index: int) -> bool:
    """Удаляет дроп по индексу. True, если удалено."""
    drops = await get_enemy_drops(enemy_id)
    if not 0 <= index < len(drops):
        return False
    del drops[index]
    await set_enemy_drops(enemy_id, drops)
    return True


async def start_dungeon_run(user_id: int, dungeon_id: int):
    conn = await get_db()
    # Удаляем старые забеги игрока вместе со связанным инвентарём,
    # иначе INSERT OR REPLACE упадёт с FOREIGN KEY constraint
    cursor = await conn.execute(
        "SELECT id FROM player_dungeon_run WHERE user_id = ?",
        (user_id,)
    )
    old_runs = await cursor.fetchall()
    for run in old_runs:
        await conn.execute(
            "DELETE FROM player_dungeon_inventory WHERE run_id = ?",
            (run['id'],)
        )
        await conn.execute(
            "DELETE FROM player_dungeon_run WHERE id = ?",
            (run['id'],)
        )

    bonus = await get_award_bonus(user_id)

    await conn.execute(
        "INSERT INTO player_dungeon_run (user_id, dungeon_id, floor, room_number, hp, hp_max, is_active, started_at) VALUES (?,?,?,?,?,?,?,?)",
        (user_id, dungeon_id, 1, 0, 100 + bonus['hp'], 100 + bonus['hp'], 1, int(time.time()))
    )
    await conn.commit()


def _parse_sqlite_ts(value) -> float | None:
    """SQLite CURRENT_TIMESTAMP = 'YYYY-MM-DD HH:MM:SS' в UTC."""
    from datetime import datetime, timezone
    if isinstance(value, (int, float)):
        return float(value)
    if isinstance(value, str):
        try:
            return datetime.strptime(value, "%Y-%m-%d %H:%M:%S").replace(
                tzinfo=timezone.utc
            ).timestamp()
        except Exception:
            try:
                return datetime.fromisoformat(value).replace(
                    tzinfo=timezone.utc
                ).timestamp()
            except Exception:
                return None
    return None


async def get_active_run(user_id: int):
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT * FROM player_dungeon_run WHERE user_id = ? AND is_active = 1",
        (user_id,)
    )
    run = await cursor.fetchone()
    if run is None:
        return None
    # Принудительный сброс протухших забегов: если пилот застрял (или просто
    # вышел из подземелья в город и забыл про забег) — через час забег сам
    # завершается и больше не блокирует рыбалку и другие зоны.
    started_ts = _parse_sqlite_ts(run.get('started_at'))
    if started_ts is not None and time.time() - started_ts > DUNGEON_RUN_STALE_SEC:
        await finalize_run_for(user_id, run['id'], "dungeon_timeout",
                               "Забег сброшен: вышло время пребывания в подземелье",
                               loot_nm=run.get('loot_nm') or 0)
        return None
    return run


async def finalize_run_for(user_id: int, run_id: int, reason: str, note: str,
                           loot_nm: int = 0):
    """Завершает забег: переносит собранный лут и НМ в инвентарь и делает забег неактивным."""
    items = await transfer_run_items_to_inventory(user_id, run_id)
    if loot_nm > 0:
        await add_nordmarks(user_id, loot_nm, reason, "Вынесено из подземелья")
    await end_run(run_id, 0)
    try:
        await log_activity(user_id, reason, note)
    except Exception:
        pass
    return items, loot_nm


async def update_run_hp(run_id: int, hp: int):
    conn = await get_db()
    await conn.execute("UPDATE player_dungeon_run SET hp = ? WHERE id = ?", (hp, run_id))
    await conn.commit()


async def advance_room(run_id: int):
    conn = await get_db()
    await conn.execute(
        "UPDATE player_dungeon_run SET room_number = room_number + 1 WHERE id = ?",
        (run_id,)
    )
    await conn.commit()


async def advance_floor(run_id: int, floor: int):
    """Переводит забег на следующий этаж: сбрасывает комнаты на 0."""
    conn = await get_db()
    await conn.execute(
        "UPDATE player_dungeon_run SET floor = ?, room_number = 0 WHERE id = ?",
        (floor, run_id)
    )
    await conn.commit()


async def end_run(run_id: int, is_active: int = 0):
    conn = await get_db()
    await conn.execute("UPDATE player_dungeon_run SET is_active = ? WHERE id = ?", (is_active, run_id))
    await conn.commit()


async def add_run_item(run_id: int, item_id: int, quantity: int = 1):
    conn = await get_db()
    await conn.execute("""
        INSERT INTO player_dungeon_inventory (run_id, item_id, quantity)
        VALUES (?, ?, ?)
        ON CONFLICT(run_id, item_id) DO UPDATE SET quantity = quantity + excluded.quantity
    """, (run_id, item_id, quantity))
    await conn.commit()


async def add_run_nordmarks(run_id: int, amount: int):
    """Копит найденные в забеге нордмарки (начисляются при выходе из подземелья)."""
    if amount <= 0:
        return
    conn = await get_db()
    await conn.execute(
        "UPDATE player_dungeon_run SET loot_nm = loot_nm + ? WHERE id = ?",
        (amount, run_id)
    )
    await conn.commit()


async def get_run_items(run_id: int):
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT i.name, pdi.quantity FROM player_dungeon_inventory pdi JOIN items i ON pdi.item_id = i.id WHERE pdi.run_id = ?",
        (run_id,)
    )
    return await cursor.fetchall()


async def clear_run_items(run_id: int):
    conn = await get_db()
    await conn.execute("DELETE FROM player_dungeon_inventory WHERE run_id = ?", (run_id,))


async def transfer_run_items_to_inventory(user_id: int, run_id: int) -> list:
    """Переносит найденный в забеге лут (player_dungeon_inventory) в реальный
    инвентарь игрока и чистит временный. Возвращает [(название, кол-во)]."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT item_id, quantity FROM player_dungeon_inventory WHERE run_id = ?",
        (run_id,)
    )
    rows = await cursor.fetchall()
    transferred = []
    for r in rows:
        await add_inventory_item(user_id, r['item_id'], r['quantity'])
        cur2 = await conn.execute("SELECT name FROM items WHERE id = ?", (r['item_id'],))
        it = await cur2.fetchone()
        name = it['name'] if it else f"#{r['item_id']}"
        transferred.append((name, r['quantity']))
    await conn.execute("DELETE FROM player_dungeon_inventory WHERE run_id = ?", (run_id,))
    await conn.commit()
    return transferred
    await conn.commit()


async def get_player_weapon_damage(user_id: int) -> int:
    """Урон активного оружия игрока (слот 'weapon' в equipment)."""
    eq = await get_equipment(user_id)
    weapon_id = eq.get('weapon')
    if not weapon_id:
        return 0
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT damage FROM items WHERE id = ? AND category = 'weapon'",
        (weapon_id,)
    )
    row = await cursor.fetchone()
    return row['damage'] if row else 0


async def get_player_duel_gear_damage(user_id: int) -> int:
    """Урон дуэльного снаряжения (слот 'duel' в equipment).

    Применяется ТОЛЬКО в дуэлях: обычное оружие на арене не используется.
    """
    eq = await get_equipment(user_id)
    item_id = eq.get('duel')
    if not item_id:
        return 0
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT damage FROM items WHERE id = ? AND category = 'duel_gear'",
        (item_id,)
    )
    row = await cursor.fetchone()
    return row['damage'] if row else 0


async def get_equipped_weapon(user_id: int):
    """Полная запись активного оружия игрока (слот 'weapon') или None."""
    eq = await get_equipment(user_id)
    weapon_id = eq.get('weapon')
    if not weapon_id:
        return None
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT * FROM items WHERE id = ? AND category = 'weapon'",
        (weapon_id,)
    )
    return await cursor.fetchone()


async def apply_weapon_poison(user_id: int, item_id: int, chance: int, dmg: int, fights: int) -> None:
    """Наносит яд на оружие. Повторное нанесение обновляет счётчик боёв, а не складывает его."""
    conn = await get_db()
    await conn.execute(
        "INSERT INTO weapon_poison (user_id, item_id, chance, dmg, fights_left) VALUES (?, ?, ?, ?, ?) "
        "ON CONFLICT(user_id, item_id) DO UPDATE SET chance = excluded.chance, "
        "dmg = excluded.dmg, fights_left = excluded.fights_left",
        (user_id, item_id, int(chance), int(dmg), int(fights)))
    await conn.commit()


async def get_weapon_poison(user_id: int, item_id: int):
    """Активный яд на предмете (fights_left > 0) или None."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT chance, dmg, fights_left FROM weapon_poison "
        "WHERE user_id = ? AND item_id = ? AND fights_left > 0",
        (user_id, item_id))
    return await cursor.fetchone()


async def consume_weapon_poison_fight(user_id: int) -> None:
    """Бой закончился: если на экипированном оружии есть яд, один бой списывается."""
    weapon = await get_equipped_weapon(user_id)
    if not weapon:
        return
    conn = await get_db()
    await conn.execute(
        "UPDATE weapon_poison SET fights_left = fights_left - 1 "
        "WHERE user_id = ? AND item_id = ? AND fights_left > 0",
        (user_id, weapon['id']))
    await conn.commit()


async def get_player_armor(user_id: int) -> int:
    """Суммарная защита брони: голова + тело + руки + ноги."""
    eq = await get_equipment(user_id)
    ids = [eq[s] for s in ARMOR_SLOTS if eq.get(s)]
    if not ids:
        return 0
    ph = ",".join("?" * len(ids))
    conn = await get_db()
    cursor = await conn.execute(
        f"SELECT COALESCE(SUM(armor), 0) AS s FROM items WHERE id IN ({ph})", ids
    )
    row = await cursor.fetchone()
    return row['s'] if row else 0


# Базовое уклонение пилота (%) — остальное добавляют награды.
PLAYER_BASE_DODGE = 3


# Потолок суммарного шанса крита, %. Выше 75 делать смысла нет: при множителе
# 1.4 крит и так бьёт очень сильно, а 100% сделало бы бой полностью случайным.
MAX_CRIT_CHANCE = 75


async def get_player_crit_chance(user_id: int) -> float:
    """Суммарный шанс крита пилота в %.

    Складывается из трёх источников (решение владельца 2026-10-03):
    базовый шанс по званию (RANK_CRIT_CHANCE), crit_chance надетого снаряжения
    и bonus_crit наград. Результат ограничен MAX_CRIT_CHANCE.

    Шанс может быть дробным (шаг базовой шкалы — 1.5%), поэтому возвращается
    float, а не int.
    """
    chance = await get_pilot_crit_chance(user_id)
    chance += await get_player_gear_crit_chance(user_id)
    chance += int((await get_award_bonus(user_id)).get('crit') or 0)
    return max(0.0, min(float(MAX_CRIT_CHANCE), chance))


async def get_player_gear_crit_chance(user_id: int) -> float:
    """Суммарный crit_chance по всем надетым предметам (в %)."""
    eq = await get_equipment(user_id)
    ids = [i for i in eq.values() if i]
    if not ids:
        return 0.0
    ph = ",".join("?" * len(ids))
    conn = await get_db()
    cursor = await conn.execute(
        f"SELECT COALESCE(SUM(crit_chance), 0) AS s FROM items WHERE id IN ({ph})", ids
    )
    row = await cursor.fetchone()
    return float(row['s'] or 0) if row else 0.0


async def get_player_crit_mult(user_id: int) -> float:
    """Множитель урона при крите: базовый PILOT_CRIT_MULT плюс crit_mult
    надетого снаряжения. Если снаряжение ничего не добавляет — базовый.
    """
    mult = float(PILOT_CRIT_MULT or 1.0)
    eq = await get_equipment(user_id)
    ids = [i for i in eq.values() if i]
    if ids:
        ph = ",".join("?" * len(ids))
        conn = await get_db()
        cursor = await conn.execute(
            f"SELECT COALESCE(SUM(crit_mult), 0) AS s FROM items WHERE id IN ({ph})", ids
        )
        row = await cursor.fetchone()
        extra = float(row['s'] or 0) if row else 0.0
        if extra:
            mult += extra
    return max(1.0, mult)


async def get_player_dodge(user_id: int, dodge_mult: float = 1.0) -> int:
    """Уклонение пилота в %: база 3% + награды + экип (items.dodge_bonus)
    + суточный баф от праздничного пирога, × состояния."""
    dodge = PLAYER_BASE_DODGE
    dodge += (await get_award_bonus(user_id))['dodge']
    if await dodge_buff_active(user_id):
        user = await get_user(user_id)
        dodge += int((user or {}).get('dodge_buff_pct') or 0)
    eq = await get_equipment(user_id)
    ids = [i for i in eq.values() if i]
    if ids:
        conn = await get_db()
        ph = ",".join("?" * len(ids))
        cursor = await conn.execute(
            f"SELECT COALESCE(SUM(dodge_bonus), 0) AS s FROM items WHERE id IN ({ph})",
            ids)
        row = await cursor.fetchone()
        dodge += int(row['s'] or 0) if row else 0
    dodge += (await get_fire_set_status(user_id))['dodge']
    if dodge_mult != 1.0:
        dodge = int(round(dodge * dodge_mult))
    return max(0, dodge)


async def get_fire_set_status(user_id: int) -> dict:
    """Праздничный сет (одежда + оружие): сколько надето и какие бонусы активны.

    Одежда: Плащ Памяти, Перчатки стража посевов, Огненный венец.
    Оружие: Вилы, Обжигающая трость.
    Уворот: 2 предмета сета → +2%, 4 и больше → +4%.
    Регенерация в бою Лабиринта: 3 предмета одежды и 1 оружие → +1 HP за ход.
    """
    clothing_names = (config.FIRE_CLOAK_NAME, config.FIRE_GLOVES_NAME, config.FIRE_CROWN_NAME)
    weapon_names = (config.FIRE_KEYS_NAME, config.FIRE_CANE_NAME)
    eq = await get_equipment(user_id)
    ids = [i for i in eq.values() if i]
    names = []
    if ids:
        conn = await get_db()
        ph = ",".join("?" * len(ids))
        cursor = await conn.execute(f"SELECT name FROM items WHERE id IN ({ph})", ids)
        names = [r['name'] for r in await cursor.fetchall()]
    clothing = sum(1 for n in names if n in clothing_names)
    weapons = sum(1 for n in names if n in weapon_names)
    total = clothing + weapons
    dodge = 4 if total >= 4 else (2 if total >= 2 else 0)
    regen = int(getattr(config, "FIRE_SET_REGEN_HP", 1) or 0) if clothing >= 3 and weapons >= 1 else 0
    return {'clothing': clothing, 'weapons': weapons, 'total': total,
            'dodge': dodge, 'regen': regen}


async def get_player_heal_bonus_pct(user_id: int) -> int:
    """% к лечению расходников от надетого экипа (items.heal_bonus_pct), потолок 100%."""
    eq = await get_equipment(user_id)
    ids = [i for i in eq.values() if i]
    if not ids:
        return 0
    conn = await get_db()
    ph = ",".join("?" * len(ids))
    cursor = await conn.execute(
        f"SELECT COALESCE(SUM(heal_bonus_pct), 0) AS s FROM items WHERE id IN ({ph})",
        ids)
    row = await cursor.fetchone()
    pct = int(row['s'] or 0) if row else 0
    return max(0, min(100, pct))


# ============ Суточный баф уворота от расходников («Предания предков») ============

async def dodge_buff_active(user_id: int) -> bool:
    """Активен ли суточный баф уворота (users.dodge_buff_until > сейчас)."""
    user = await get_user(user_id)
    raw = (user or {}).get('dodge_buff_until')
    if not raw:
        return False
    try:
        return float(raw) > datetime.now(MOSCOW_TZ).timestamp()
    except (TypeError, ValueError):
        return False


async def activate_dodge_buff(user_id: int, pct: int) -> bool:
    """Активировать суточный баф уворота (+pct %) на FIRE_PREDKI_DODGE_HOURS.

    Возвращает True, если баф активирован сейчас; False — если он УЖЕ активен
    (повторное применение пирога баф НЕ продлевает — по ТЗ владельца).
    """
    if await dodge_buff_active(user_id):
        return False
    from datetime import timedelta
    until = (datetime.now(MOSCOW_TZ)
             + timedelta(hours=int(getattr(config, "FIRE_PREDKI_DODGE_HOURS", 24) or 24))
             ).timestamp()
    await update_user(user_id, dodge_buff_until=str(int(until)),
                      dodge_buff_pct=int(pct or 0))
    await log_activity(user_id, "firelab",
                       f"Баф уворота +{pct}% на сутки (праздничный пирог)")
    return True


async def get_player_armor_with_bonus(user_id: int) -> int:
    """Защита брони с учётом % бонуса защиты от наград."""
    armor = await get_player_armor(user_id)
    if armor <= 0:
        return 0
    bonus = await get_award_bonus(user_id)
    return int(round(armor * (1 + bonus['defense'] / 100.0)))


# ============ ДОМ ДУЭЛЕЙ (PvP) ============

async def get_user_duel_stats(user_id: int) -> dict:
    """Личный рейтинг и счётчик побед/поражений игрока."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT duel_rating, duel_wins, duel_losses FROM users WHERE user_id = ?",
        (user_id,))
    row = await cursor.fetchone()
    if not row:
        return {'rating': 0, 'wins': 0, 'losses': 0}
    return {
        'rating': row['duel_rating'] or 0,
        'wins': row['duel_wins'] or 0,
        'losses': row['duel_losses'] or 0,
    }


async def get_duel(duel_id: int):
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM duel_runs WHERE id = ?", (duel_id,))
    return await cursor.fetchone()


async def _expire_duel(duel_id: int):
    conn = await get_db()
    await conn.execute(
        "UPDATE duel_runs SET status = 'expired', updated_at = CURRENT_TIMESTAMP "
        "WHERE id = ?", (duel_id,))
    await conn.commit()


async def get_active_duel(user_id: int):
    """Незавершённый поединок игрока (invited/active) или None.

    Просроченный вызов и зависший бой лениво переводятся в 'expired', чтобы
    игрок не остался заблокированным навсегда (см. DUEL_CHALLENGE_TIMEOUT_SEC
    и DUEL_STALE_SEC).
    """
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT * FROM duel_runs WHERE (challenger_id = ? OR opponent_id = ?) "
        "AND status IN ('invited', 'active') ORDER BY id DESC LIMIT 1",
        (user_id, user_id))
    row = await cursor.fetchone()
    if row is None:
        return None
    ts = _parse_sqlite_ts(row.get('updated_at')) or _parse_sqlite_ts(row.get('created_at'))
    if ts is not None:
        limit = (config.DUEL_CHALLENGE_TIMEOUT_SEC
                 if row['status'] == 'invited' else config.DUEL_STALE_SEC)
        if time.time() - ts > limit:
            await _expire_duel(row['id'])
            return None
    return row


async def expire_stale_duels() -> int:
    """Принудительно гасит все зависшие дуэли: неотвеченный вызов дольше
    DUEL_CHALLENGE_TIMEOUT_SEC и незавершённый бой дольше DUEL_STALE_SEC.

    Нужно, чтобы брошенные поединки не висели в БД вечно, если ни один из
    участников не зайдёт в арену (ленивая чистка в get_active_duel тогда не
    сработает). Возвращает число погашенных строк.
    """
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT id, status, updated_at, created_at FROM duel_runs "
        "WHERE status IN ('invited', 'active')")
    rows = await cursor.fetchall()
    now = time.time()
    expired = 0
    for row in rows:
        ts = (_parse_sqlite_ts(row.get('updated_at'))
              or _parse_sqlite_ts(row.get('created_at')))
        if ts is None:
            continue
        limit = (config.DUEL_CHALLENGE_TIMEOUT_SEC
                 if row['status'] == 'invited' else config.DUEL_STALE_SEC)
        if now - ts > limit:
            await conn.execute(
                "UPDATE duel_runs SET status = 'expired', updated_at = CURRENT_TIMESTAMP "
                "WHERE id = ?", (row['id'],))
            expired += 1
    if expired:
        await conn.commit()
    return expired


async def create_duel_challenge(challenger_id: int, opponent_id: int):
    """Бросает вызов на дуэль. None, если у кого-то уже идёт поединок."""
    if challenger_id == opponent_id:
        return None
    if await get_active_duel(challenger_id) or await get_active_duel(opponent_id):
        return None
    conn = await get_db()
    cursor = await conn.execute(
        "INSERT INTO duel_runs (challenger_id, opponent_id, status) VALUES (?, ?, 'invited')",
        (challenger_id, opponent_id))
    await conn.commit()
    return cursor.lastrowid


async def accept_duel(duel_id: int, user_id: int, ch_hp: int, ch_max: int,
                      op_hp: int, op_max: int) -> bool:
    """Принимает вызов (только приглашённый). True при успехе."""
    row = await get_duel(duel_id)
    if not row or row['status'] != 'invited' or row['opponent_id'] != user_id:
        return False
    conn = await get_db()
    await conn.execute(
        "UPDATE duel_runs SET status = 'active', challenger_hp = ?, "
        "challenger_hp_max = ?, opponent_hp = ?, opponent_hp_max = ?, turn = 1, "
        "updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (ch_hp, ch_max, op_hp, op_max, duel_id))
    await conn.commit()
    return True


async def decline_duel(duel_id: int):
    conn = await get_db()
    await conn.execute(
        "UPDATE duel_runs SET status = 'declined', updated_at = CURRENT_TIMESTAMP "
        "WHERE id = ?", (duel_id,))
    await conn.commit()


async def set_duel_zone(duel_id: int, user_id: int, atk: str, def_zone: str) -> bool:
    """Запоминает зоны атаки/защиты игрока в текущем раунде."""
    row = await get_duel(duel_id)
    if not row or row['status'] != 'active':
        return False
    if user_id == row['challenger_id']:
        col_a, col_d = 'challenger_atk', 'challenger_def'
    elif user_id == row['opponent_id']:
        col_a, col_d = 'opponent_atk', 'opponent_def'
    else:
        return False
    conn = await get_db()
    await conn.execute(
        f"UPDATE duel_runs SET {col_a} = ?, {col_d} = ?, "
        "updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (atk, def_zone, duel_id))
    await conn.commit()
    return True


def duel_round_ready(row) -> bool:
    """Оба участника сделали выбор зон в текущем раунде."""
    return bool(row['challenger_atk'] and row['challenger_def']
                and row['opponent_atk'] and row['opponent_def'])


async def apply_duel_round(duel_id: int, ch_hp: int, op_hp: int, turn: int):
    """Фиксирует итог раунда: новые HP, очистка зон, следующий ход."""
    conn = await get_db()
    await conn.execute(
        "UPDATE duel_runs SET challenger_hp = ?, opponent_hp = ?, turn = ?, "
        "challenger_atk = NULL, challenger_def = NULL, opponent_atk = NULL, "
        "opponent_def = NULL, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (ch_hp, op_hp, turn, duel_id))
    await conn.commit()


async def finish_duel(duel_id: int, winner_id, rating_delta: int):
    conn = await get_db()
    await conn.execute(
        "UPDATE duel_runs SET status = 'finished', winner_id = ?, rating_delta = ?, "
        "updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (winner_id, rating_delta, duel_id))
    await conn.commit()


async def apply_duel_result(user_id: int, rating_delta: int, result: str):
    """result: 'win' | 'loss' | 'draw'. Обновляет рейтинг и счётчики."""
    conn = await get_db()
    if result == 'win':
        await conn.execute(
            "UPDATE users SET duel_rating = duel_rating + ?, duel_wins = duel_wins + 1 "
            "WHERE user_id = ?", (rating_delta, user_id))
    elif result == 'loss':
        await conn.execute(
            "UPDATE users SET duel_rating = duel_rating + ?, duel_losses = duel_losses + 1 "
            "WHERE user_id = ?", (rating_delta, user_id))
    else:
        await conn.execute(
            "UPDATE users SET duel_rating = duel_rating + ? WHERE user_id = ?",
            (rating_delta, user_id))
    await conn.commit()


async def has_duel_club_card(user_id: int) -> bool:
    """Есть ли у игрока клубная карта Дома Дуэлей."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT 1 FROM inventory inv JOIN items i ON inv.item_id = i.id "
        "WHERE inv.user_id = ? AND i.name = ? LIMIT 1",
        (user_id, config.DUEL_CLUB_CARD_NAME))
    return await cursor.fetchone() is not None


async def get_duel_rating_top(limit: int = 10):
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT user_id, duel_rating, duel_wins, duel_losses FROM users "
        "WHERE duel_rating != 0 OR duel_wins != 0 OR duel_losses != 0 "
        "ORDER BY duel_rating DESC, duel_wins DESC LIMIT ?", (limit,))
    return await cursor.fetchall()


async def get_duel_opponents(exclude_id: int, limit: int = 20):
    """Пилоты, которых можно вызвать: статус не ниже требуемого для арены."""
    conn = await get_db()
    req = await (await conn.execute(
        "SELECT sort_order FROM statuses WHERE access_tag = ?",
        (config.DUEL_ACCESS_TAG,))).fetchone()
    if not req:
        return []
    cursor = await conn.execute("""
        SELECT u.user_id, u.username, u.callsign, u.first_name, u.last_name,
               u.duel_rating, u.duel_wins, u.duel_losses, u.last_active,
               MAX(s.sort_order) AS top
        FROM users u
        JOIN user_statuses us ON us.user_id = u.user_id
        JOIN statuses s ON us.status_id = s.id
        WHERE u.user_id != ?
        GROUP BY u.user_id
        HAVING top >= ?
        ORDER BY u.duel_rating DESC, u.duel_wins DESC, u.user_id
        LIMIT ?
    """, (exclude_id, req['sort_order'], limit))
    return await cursor.fetchall()


async def touch_user_active(user_id: int, ts: float = None):
    """Отметить время последней активности игрока (epoch, сек)."""
    conn = await get_db()
    await conn.execute(
        "UPDATE users SET last_active = ? WHERE user_id = ?",
        (time.time() if ts is None else ts, user_id))
    await conn.commit()


async def sync_user_identity(user_id: int, username: str, first_name: str, last_name: str):
    """Обновить юзернейм и имя из Telegram, если они сменились (запись только при изменении)."""
    username, first_name, last_name = username or "", first_name or "", last_name or ""
    conn = await get_db()
    await conn.execute(
        "UPDATE users SET username = ?, first_name = ?, last_name = ? WHERE user_id = ? "
        "AND (COALESCE(username, '') <> ? OR COALESCE(first_name, '') <> ? OR COALESCE(last_name, '') <> ?)",
        (username, first_name, last_name, user_id, username, first_name, last_name))
    await conn.commit()


# Слоты снаряжения в users.equipment.
ARMOR_SLOTS = ("head", "body", "hands", "legs", "pants")
# Дымовая шашка — расходник побега (отдельный слот, до DUNGEON_SMOKE_MAX за забег).
SMOKE_ITEM_NAME = "Дымовая шашка"
EQUIPMENT_SLOT_LABELS = {
    "weapon": "Основное оружие",
    "weapon_aux": "Вспомогательное оружие",
    "head": "Голова",
    "body": "Тело",
    "hands": "Руки",
    "legs": "Ноги",
    "pants": "Штаны",
    "potion1": "Активный слот 1",
    "potion2": "Активный слот 2",
    "potion3": "Активный слот 3",
    "smoke": "Дымовая шашка",
    "duel": "🥊 Дуэльное снаряжение",
    "talisman": "Талисман",
    "clan_cape": "Клановая накидка",
}
# Слоты, которые сейчас заблокированы (откроются позже).
EQUIPMENT_LOCKED_SLOTS = {"potion3"}


def item_fits_slot(item, slot: str) -> bool:
    """Подходит ли предмет в слот снаряжения (для списка подходящего в инвентаре)."""
    category = item['category']
    if slot == 'weapon':
        return category == 'weapon'
    if slot in ARMOR_SLOTS:
        if category != 'equipment' or not (item['armor'] or 0):
            return False
        if hasattr(item, 'keys'):
            eq_slot = item['equip_slot'] if 'equip_slot' in item.keys() and item['equip_slot'] else 'body'
        else:
            eq_slot = item.get('equip_slot') or 'body'
        return eq_slot == slot
    if slot in ('potion1', 'potion2'):
        return (category == 'consumable' and item.get('name') != SMOKE_ITEM_NAME
                and item_is_battle_consumable(item))
    if slot == 'smoke':
        return category == 'consumable' and item['name'] == SMOKE_ITEM_NAME
    if slot == 'duel':
        # Дуэльное снаряжение — только в отдельный слот (в PvE не влияет).
        return category == 'duel_gear'
    if slot in ('talisman', 'clan_cape', 'weapon_aux'):
        # Талисман, накидка и дальнобойный слот (фейерверк) — экипировка с явным equip_slot.
        try:
            eq_slot = item['equip_slot']
        except (KeyError, IndexError, TypeError):
            eq_slot = None
        return category == 'equipment' and eq_slot == slot
    return False


async def get_equipment(user_id: int) -> dict:
    """Возвращает активное снаряжение игрока: {slot: item_id}."""
    conn = await get_db()
    cursor = await conn.execute("SELECT equipment FROM users WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    if not row or not row['equipment']:
        return {}
    try:
        eq = json.loads(row['equipment'])
        if not isinstance(eq, dict):
            return {}
        # Миграция старого одиночного слота 'armor' → 'body'
        if 'armor' in eq and not eq.get('body'):
            eq['body'] = eq.pop('armor')
        return {slot: v for slot, v in eq.items() if v}
    except (ValueError, TypeError):
        return {}


async def set_equipment_slot(user_id: int, slot: str, item_id: int):
    """Устанавливает предмет в слот снаряжения. slot: 'weapon' | 'armor'."""
    eq = await get_equipment(user_id)
    eq[slot] = item_id
    await conn_update_equipment(user_id, eq)


async def clear_equipment_slot(user_id: int, slot: str):
    """Снимает предмет из слота снаряжения."""
    eq = await get_equipment(user_id)
    eq.pop(slot, None)
    await conn_update_equipment(user_id, eq)


async def conn_update_equipment(user_id: int, eq: dict):
    conn = await get_db()
    await conn.execute(
        "UPDATE users SET equipment = ? WHERE user_id = ?",
        (json.dumps(eq, ensure_ascii=False), user_id)
    )
    await conn.commit()


async def get_item_by_name(name: str):
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM items WHERE name = ?", (name,))
    return await cursor.fetchone()


async def get_user_contract_count(user_id: int) -> int:
    """Количество контрактов на зачистку у игрока."""
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT COALESCE(inv.quantity, 0) as qty
        FROM inventory inv JOIN items i ON inv.item_id = i.id
        WHERE inv.user_id = ? AND i.name = 'Контракт на зачистку' AND inv.quantity > 0
    """, (user_id,))
    row = await cursor.fetchone()
    return row['qty'] if row else 0


async def get_user_potions(user_id: int):
    """Зелья здоровья в обычном инвентаре игрока."""
    conn = await get_db()
    cursor = await conn.execute("""
        SELECT i.id, i.name, i.heal, i.photo_file_id, inv.quantity
        FROM inventory inv JOIN items i ON inv.item_id = i.id
        WHERE inv.user_id = ? AND i.category = 'consumable' AND i.heal > 0 AND inv.quantity > 0
        ORDER BY i.heal DESC
    """, (user_id,))
    return await cursor.fetchall()


async def get_equipment_slot_items(user_id: int, include_smoke: bool = False):
    """Предметы в активных слотах зелий (potion1/potion2), с наличием в инвентаре.

    include_smoke=True также добавляет слот дымовой шашки (для боевых клавиатур
    обычных врагов; его нет в бою с боссом: от босса не убежать).
    """
    eq = await get_equipment(user_id)
    slots = [('potion1', eq.get('potion1')), ('potion2', eq.get('potion2'))]
    if include_smoke:
        slots.append(('smoke', eq.get('smoke')))
    result = []
    for slot, item_id in slots:
        if not item_id:
            continue
        conn = await get_db()
        cursor = await conn.execute("""
            SELECT i.id, i.name, i.heal, i.cure_poison, i.cure_frostbite, i.drink_effect,
                   COALESCE(inv.quantity, 0) as quantity
            FROM items i LEFT JOIN inventory inv ON inv.item_id = i.id AND inv.user_id = ?
            WHERE i.id = ? AND i.category = 'consumable'
        """, (user_id, item_id))
        row = await cursor.fetchone()
        if slot != 'smoke' and row and not item_is_battle_consumable(row):
            continue
        if row and row['quantity'] > 0:
            result.append((slot, row))
    return result


async def ensure_battle_potion_slots() -> int:
    """Снимает из слотов зелий предметы без боевого эффекта (старый энергетик). Сам предмет остаётся в инвентаре."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT user_id, equipment FROM users WHERE equipment IS NOT NULL AND equipment != ''")
    rows = await cursor.fetchall()
    cleaned = 0
    for row in rows:
        try:
            eq = json.loads(row['equipment'])
        except (TypeError, ValueError):
            continue
        if not isinstance(eq, dict):
            continue
        changed = False
        for slot in ('potion1', 'potion2'):
            item_id = eq.get(slot)
            if not item_id:
                continue
            item_cursor = await conn.execute("SELECT * FROM items WHERE id = ?", (item_id,))
            item = await item_cursor.fetchone()
            if item and not item_is_battle_consumable(item):
                eq.pop(slot, None)
                changed = True
        if changed:
            await conn.execute(
                "UPDATE users SET equipment = ? WHERE user_id = ?",
                (json.dumps(eq, ensure_ascii=False), row['user_id']))
            cleaned += 1
    if cleaned:
        await conn.commit()
    return cleaned


async def ensure_dungeon_shop_items():
    """Идемпотентно добавляет предметы данжа (зелье в магазин, трофеи) — для существующих БД."""
    conn = await get_db()
    added = False

    cursor = await conn.execute("SELECT COUNT(*) as c FROM items WHERE name = ?", ("Малая настойка здоровья",))
    if (await cursor.fetchone())['c'] == 0:
        await add_item(
            name="Малая настойка здоровья",
            description="Восстанавливает 20 HP. Применяется в бою подземелья.",
            price=40, sell_price=20, rarity=2, category="consumable",
            stock=30, added_by=0, ap_cost=0, damage=0, heal=20,
        )
        added = True

    cursor = await conn.execute("SELECT COUNT(*) as c FROM items WHERE name = ?", ("Антидот",))
    if (await cursor.fetchone())['c'] == 0:
        antidote_id = await add_item(
            name="Антидот",
            description="Снимает отравление. Применяется в бою подземелья, если враг тебя отравил.",
            price=60, sell_price=30, rarity=2, category="consumable",
            stock=20, added_by=0, ap_cost=0, damage=0, heal=0,
        )
        await update_item(antidote_id, cure_poison=1)
        added = True

    cursor = await conn.execute("SELECT COUNT(*) as c FROM items WHERE name = ?", (SMOKE_ITEM_NAME,))
    if (await cursor.fetchone())['c'] == 0:
        await add_item(
            name=SMOKE_ITEM_NAME,
            description="Дымовая шашка для побега в подземелье: с ней шанс убежать 95%. "
                        "Ставится в отдельный слот снаряжения; с собой за забег можно взять не больше 2 шт.",
            price=80, sell_price=40, rarity=2, category="consumable",
            stock=-1, added_by=0, ap_cost=0, damage=0, heal=0,
        )
        added = True

    cursor = await conn.execute("SELECT COUNT(*) as c FROM items WHERE name = ?", ("Хвост крысы",))
    if (await cursor.fetchone())['c'] == 0:
        await add_item(
            name="Хвост крысы",
            description="Трофей с крыс подземелья. Используется для производства настоек.",
            price=10, sell_price=5, rarity=2, category="resource",
            stock=-1, added_by=0, ap_cost=0, damage=0, heal=0,
        )
        added = True

    cursor = await conn.execute("SELECT COUNT(*) as c FROM items WHERE name = ?", ("Паутина паука",))
    if (await cursor.fetchone())['c'] == 0:
        await add_item(
            name="Паутина паука", description="Трофей с пауков подземелья. Используется в производстве.",
            price=15, sell_price=7, rarity=2,
            category="resource", stock=-1, added_by=0, ap_cost=0, damage=0, heal=0,
        )
        added = True

    cursor = await conn.execute("SELECT COUNT(*) as c FROM items WHERE name = ?", ("Осколок кристалла",))
    if (await cursor.fetchone())['c'] == 0:
        await add_item(
            name="Осколок кристалла", description="Очень редкий трофей с кристальных пауков. Нужен для крафта.",
            price=40, sell_price=20, rarity=3,
            category="resource", stock=-1, added_by=0, ap_cost=0, damage=0, heal=0,
        )
        added = True

    # Трофеи 2-го этажа Крысиного Подвала (v0.12.0).
    for trophy in (
        ("Кусочек королевского сыра", "Пахучий ломоть сыра, который ворует свита Короля крыс.", 25, 12, 3),
        ("Коготь чумной крысы", "Коготь, оставляющий рваные раны. Приносит удачу на рыбалке.", 35, 17, 3),
        ("Сосулька-паутина", "Застывшая паутина морозного паука. Ингредиент для будущего крафта.", 45, 22, 3),
        ("Метка Короля крыс", "Клеймо, которое Король крыс ставит верным слугам. Любопытный трофей.", 150, 75, 4),
    ):
        cursor = await conn.execute("SELECT COUNT(*) as c FROM items WHERE name = ?", (trophy[0],))
        if (await cursor.fetchone())['c'] == 0:
            await add_item(
                name=trophy[0], description=trophy[1], price=trophy[2], sell_price=trophy[3],
                rarity=trophy[4], category="resource", stock=-1,
                added_by=0, ap_cost=0, damage=0, heal=0,
            )
            added = True

    # Трофеи данжа: появляются в магазине, только когда кто-то продаёт их из инвентаря.
    # Продажа игроком добавляет stock (+1) и включает is_available; при остатке 0 товар снова скрыт.
    await conn.execute("UPDATE items SET is_available = 0, stock = 0 WHERE name IN "
                       "('Хвост крысы','Паутина паука','Осколок кристалла',"
                       "'Кусочек королевского сыра','Коготь чумной крысы',"
                       "'Сосулька-паутина','Метка Короля крыс')")

    # --- Рыбалка ---
    for (fname, fdesc, fprice, fsell, frarity) in (
        ("Удочка из орешника", "Простая лёгкая удочка. Ранг 1: +10% к шансу улова.", 200, 100, 1),
        ("Удочка для зимней рыбалки", "Удочка для лунки: зимой озеро во льду, ловить можно только через лунку этой удочкой. Ранг 2: +20% к шансу улова.", 350, 175, 2),
        ("Черви", "Наживка для рыбалки: +15% к шансу улова. Расходуется при забросе, используется только для рыбалки.", 10, 5, 1),
    ):
        cursor = await conn.execute("SELECT COUNT(*) as c FROM items WHERE name = ?", (fname,))
        if (await cursor.fetchone())['c'] == 0:
            await add_item(
                name=fname, description=fdesc, price=fprice, sell_price=fsell, rarity=frarity,
                category="fishing", stock=-1, added_by=0, ap_cost=0, damage=0, heal=0,
            )
            added = True

    cursor = await conn.execute("SELECT COUNT(*) as c FROM items WHERE name = ?", ("Лапка кристального паука",))
    if (await cursor.fetchone())['c'] == 0:
        await add_item(
            name="Лапка кристального паука",
            description="Редкий дроп с кристальных пауков. Наживка для рыбалки: +25% к шансу улова.",
            price=60, sell_price=30, rarity=3,
            category="fishing", stock=0, added_by=0, ap_cost=0, damage=0, heal=0,
        )
        added = True

    for (fname, fdesc, fsell, frarity) in (
        ("Сиг", "Обычная рыба из паркового озера. Сырьё для будущей готовки.", 15, 1),
        ("Муксун", "Редкая рыба из паркового озера. Ценится на рынке.", 35, 2),
        ("Чир", "Очень редкая рыба из паркового озера. Деликатес.", 80, 3),
        ("Налим", "Ночная рыба из паркового озера. Очень редкий улов.", 120, 3),
    ):
        cursor = await conn.execute("SELECT COUNT(*) as c FROM items WHERE name = ?", (fname,))
        if (await cursor.fetchone())['c'] == 0:
            await add_item(
                name=fname, description=fdesc, price=fsell * 2, sell_price=fsell, rarity=frarity,
                category="fishing", stock=-1, added_by=0, ap_cost=0, damage=0, heal=0,
            )
            added = True

    # Мусор со дна озера (без наживки): водоросли — расходник (+1 ОД) и сырьё для
    # будущих энергетиков, появляются в магазине, когда их продаёт пилот (stock=0);
    # сапог — продажа за 15 НМ, в магазин не попадает.
    for (jname, jdesc, jprice, jsell, jstock) in (
            ("Кусочек водорослей", "Съешь и немного взбодришься: +1 ОД при использовании. Улов без наживки.", 5, 3, 0),
            ("Старый сапог", "Проржавевший сапог со дна паркового озера. Продаётся за гроши.", 0, 15, -1),
    ):
        cursor = await conn.execute("SELECT COUNT(*) as c FROM items WHERE name = ?", (jname,))
        if (await cursor.fetchone())['c'] == 0:
            jap_cost = 1 if jname == "Кусочек водорослей" else 0
            await add_item(
                name=jname, description=jdesc, price=jprice, sell_price=jsell, rarity=1,
                category="consumable" if jap_cost else "resource",
                stock=jstock, added_by=0, ap_cost=jap_cost, damage=0, heal=0,
            )
            added = True

    # Миграция для существующих БД: водоросли — расходник с +1 ОД (были resource).
    await conn.execute(
        "UPDATE items SET category = 'consumable', ap_cost = 1, "
        "description = 'Съешь и немного взбодришься: +1 ОД при использовании. Улов без наживки.' "
        "WHERE name = 'Кусочек водорослей'"
    )

    # Рыба — только из рыбалки, в магазин не попадает (stock=-1 безлимит, но
    # is_available=0). Лапка и водоросли — трофей: появляются на рынке после
    # продажи игроком (is_available поднимается в inv_sell). Сапог — безлимит,
    # в магазине не нужен.
    await conn.execute("UPDATE items SET is_available = 0 WHERE name IN "
                       "('Сиг','Муксун','Чир','Налим','Лапка кристального паука',"
                       "'Кусочек водорослей','Старый сапог')")

    cursor = await conn.execute("SELECT COUNT(*) as c FROM items WHERE name = ?", ("Контракт на зачистку",))
    if (await cursor.fetchone())['c'] == 0:
        contract_id = await add_item(
            name="Контракт на зачистку",
            description="Задание на зачистку Крысиного подвала. Даёт право на один вход. Только для Ветеранов.",
            price=100, sell_price=50, rarity=3, category="special",
            stock=50, added_by=0, ap_cost=0, damage=0, heal=0,
        )
        await update_item(contract_id, required_status="veteran")
        added = True

    for (sname, sdesc, sprice, srarity, sstock) in (
        ("Магнит «Нордхайм»", "Сувенир с видами Нордхайма.", 15, 1, 50),
        ("Кружка «Аркхольм»", "Сувенирная кружка с гербом города.", 25, 2, 30),
        ("Открытка «Город Аркхольм»", "Почтовая открытка с панорамой Аркхольма.", 10, 1, 100),
    ):
        cursor = await conn.execute("SELECT COUNT(*) as c FROM items WHERE name = ?", (sname,))
        if (await cursor.fetchone())['c'] == 0:
            await add_item(
                name=sname, description=sdesc, price=sprice, sell_price=sprice // 2, rarity=srarity,
                category="souvenirs", stock=sstock, added_by=0, ap_cost=0, damage=0, heal=0,
            )
            added = True

    # --- Читательские билеты библиотеки ---
    cursor = await conn.execute("SELECT COUNT(*) as c FROM items WHERE name = ?", ("Читательский билет",))
    if (await cursor.fetchone())['c'] == 0:
        await add_item(
            name="Читательский билет",
            description="Даёт доступ к разделам «История», «Законы» и «Художественная литература» библиотеки на 30 дней.",
            price=300, sell_price=0, rarity=2, category="library_card",
            stock=-1, added_by=0, ap_cost=0, damage=0, heal=0,
        )
        added = True

    cursor = await conn.execute("SELECT COUNT(*) as c FROM items WHERE name = ?", ("Серебряный читательский билет",))
    if (await cursor.fetchone())['c'] == 0:
        silver_id = await add_item(
            name="Серебряный читательский билет",
            description="Открывает ВСЕ разделы библиотеки на 30 дней. Только для Ветеранов.",
            price=1000, sell_price=0, rarity=3, category="library_card",
            stock=-1, added_by=0, ap_cost=0, damage=0, heal=0,
        )
        await update_item(silver_id, required_status="veteran")
        added = True

    return added


async def _rename_spoiled_food():
    """«Испорченная рыба» → общее «Испорченная еда» (одно имя для любой испорченной еды)."""
    conn = await get_db()
    old = await get_item_by_name("Испорченная рыба")
    if old and not await get_item_by_name(config.FIRE_SPOILED_FOOD_NAME):
        await conn.execute("UPDATE items SET name = ? WHERE id = ?",
                           (config.FIRE_SPOILED_FOOD_NAME, old["id"]))
        await conn.commit()


async def ensure_life_items():
    """Идемпотентно добавляет предметы жилья, мебели, семян, ресурсов и продовольствия."""
    await _rename_spoiled_food()
    conn = await get_db()
    added = False

    # Кадка переименована: «Кадка с растением» → «Кадка для растений» (и в старых БД).
    # Делаем до сидирования ниже, чтобы не появился дубль с новым именем.
    await conn.execute(
        "UPDATE items SET name = 'Кадка для растений' WHERE name = 'Кадка с растением'"
    )

    def _item(name: str):
        return name

    # (имя, описание, цена, продажа, рарность, категория, stock, heal, required_status, is_available)
    items = [
        ("Студия", "Квартира-студия: одна комната и свободная планировка. 1 слот расширений.",
         500, 250, 2, "housing", -1, 0, "pilot2", 1),
        ("Квартира", "Просторная двухкомнатная квартира. 2 слота расширений.",
         1500, 750, 3, "housing", -1, 0, "pilot1", 1),
        ("Улучшенное жильё", "Просторное жильё с несколькими комнатами. Ветеранская планировка: 3 слота расширений.",
         3000, 1500, 4, "housing", -1, 0, "veteran", 1),
        ("Особняк", "Роскошный особняк для Мастер-пилота. 6 слотов расширений и свобода в оформлении.",
         5000, 2500, 5, "housing", -1, 0, "master_pilot", 1),
        ("Кухня 1 уровня", "Простая кухня: можно жарить рыбу.",
         100, 50, 1, "furniture", -1, 0, "pilot2", 1),
        ("Кухня 2 уровня", "Кухня с плитой: варка настоек.",
         300, 150, 2, "furniture", -1, 0, "pilot1", 1),
        ("Кухня 3 уровня", "Кухня с полным набором инструментов: энергетики и редкие настойки.",
         800, 400, 3, "furniture", -1, 0, "master_pilot", 1),
        ("Верстак", "Рабочее место для сборки простых предметов.",
         150, 75, 1, "furniture", -1, 0, "pilot2", 1),
        ("Кадка для растений", "Кадка для выращивания растений. Пустая — в неё сажаются семена.",
         200, 100, 1, "furniture", -1, 0, "pilot2", 1),
        ("Душевая", "Простая душевая кабина. Раз в сутки можно принять душ: +25 ОД.",
         450, 225, 1, "furniture", -1, 0, "pilot1", 1),
        ("Ванная с душем", "Просторная ванная комната с душем. Раз в сутки можно принять ванну: +50 ОД.",
         950, 475, 2, "furniture", -1, 0, "veteran", 1),
        ("Яблочное семечко", "Семечко яблони. Посади в кадку в жилье — вырастет яблоня.",
         30, 15, 1, "seeds", 10, 0, "pilot2", 1),
        ("Бутылка чистой воды", "Чистая вода из артезианской скважины. Основа для настоек и энергетиков.",
         20, 10, 1, "resource", -1, 0, "pilot2", 1),
        ("Соль", "Каменная соль из лавки. Специи для готовки рыбы: ни одно жареное блюдо не обходится без щепотки.",
         5, 2, 1, "consumable", -1, 0, None, 1),
        ("Мука", "Мука с парковской мельницы. Для выпечки: без неё не испечёшь рыбный пирог.",
         8, 4, 1, "consumable", -1, 0, None, 1),
        ("Лапка паука", "Высушенная лапка обычного паука. Ингредиент для комбинированной наживки.",
         10, 5, 1, "resource", 0, 0, None, 0),
        (config.FIRE_SPOILED_FOOD_NAME, "Протухшая еда всех видов. Слегка восстанавливает HP, но навлекает несварение.",
         1, 3, 1, "consumable", -1, 5, None, 0),
        ("Яблоко", "Свежее яблоко из кадки. +15 HP в бою. Иногда из него выпадает семечко.",
         20, 10, 1, "consumable", -1, 15, None, 0),
        ("Улучшенная настойка здоровья", "Мощный эликсир: +50 HP в бою подземелья.",
         80, 40, 3, "consumable", 20, 50, None, 1),
        ("Комбинированная наживка", "Сборная наживка с верстака: +30% к шансу улова. Расходуется при забросе.",
         30, 15, 2, "fishing", -1, 0, None, 0),
        # Пиво «Мерцание Севера»: фирменный напиток города. Пьётся где угодно,
        # в бою подземелья дополнительно даёт +HP. 3-я бутылка за сутки → «пьян»;
        # 6-я → «очень пьян» (блок расходников, всех входов, 6 часов).
        ("Пиво \"Мерцание Севера\"", "Фирменное холодное пиво Нордхайма. "
         "Восстанавливает 10 HP в бою подземелья. Пьётся где угодно, но держи себя в руках: "
         "3 бутылки за сутки — и ты пьян, 6 — совсем плохо.",
         40, 20, 1, "consumable", -1, 10, None, 1),
    ]
    for (name, desc, price, sell, rarity, category, stock, heal, req_status, is_avail) in items:
        cursor = await conn.execute("SELECT COUNT(*) as c FROM items WHERE name = ?", (name,))
        if (await cursor.fetchone())['c'] == 0:
            item_id = await add_item(
                name=name, description=desc, price=price, sell_price=sell, rarity=rarity,
                category=category, stock=stock, added_by=0, ap_cost=0, damage=0, heal=heal,
            )
            if req_status:
                await update_item(item_id, required_status=req_status)
            if not is_avail:
                await update_item(item_id, is_available=0)
            added = True

    # --- Обувь с верстака (v0.15.7): «Пара сапог» из старой обуви, паутины,
    # клея и набора игл. Клей и набор игл продаются в лавке, пара сапог —
    # только через рецепт верстака (is_available=0, как жареная рыба). ---
    for (name, desc, price, sell, rarity, category) in (
        ("Клей", "Клей из смолы и рыбьего желатина: скрепляет что угодно — вплоть до подошвы.",
         40, 20, 2, "consumable"),
        ("Набор игл", "Швейные иглы разных размеров. Для ремонта и сборки снаряжения.",
         35, 17, 2, "resource"),
    ):
        cursor = await conn.execute("SELECT COUNT(*) as c FROM items WHERE name = ?", (name,))
        if (await cursor.fetchone())['c'] == 0:
            await add_item(
                name=name, description=desc, price=price, sell_price=sell, rarity=rarity,
                category=category, stock=-1, added_by=0, ap_cost=0, damage=0, heal=0,
            )
            added = True

    cursor = await conn.execute("SELECT COUNT(*) as c FROM items WHERE name = ?", ("Пара сапог",))
    if (await cursor.fetchone())['c'] == 0:
        boots_id = await add_item(
            name="Пара сапог",
            description="Прочные сапоги, собранные на верстаке из старых сапог и паутины паука. Броня ног: 2.",
            price=120, sell_price=40, rarity=2, category="equipment", stock=-1,
            added_by=0, ap_cost=0, damage=0, heal=0, armor=2, equip_slot="legs",
        )
        await update_item(boots_id, is_available=0)
        added = True
    # Подстраховка старых БД: слот и броня ног.
    await conn.execute("UPDATE items SET equip_slot = 'legs' WHERE name = 'Пара сапог' AND equip_slot IS NULL")
    await conn.execute("UPDATE items SET armor = 2 WHERE name = 'Пара сапог' AND (armor IS NULL OR armor = 0)")

    # --- Рыбный пирог (v0.22.11): 5 карасей + сиг + муксун. Единственное блюдо
    # с регенерацией: +80 HP и 60% от лечения тиками в следующие 3 хода боя. ---
    cursor = await conn.execute("SELECT COUNT(*) as c FROM items WHERE name = 'Рыбный пирог'")
    if (await cursor.fetchone())['c'] == 0:
        pie_id = await add_item(
            name="Рыбный пирог",
            description=("Запечённый пирог с карасём, сигом и муксуном. "
                         "+80 HP в бою подземелья и регенерация 60% от лечения следующие "
                         "3 хода. Срок годности 10 дней."),
            price=400, sell_price=200, rarity=3, category="consumable", stock=-1,
            added_by=0, ap_cost=0, damage=0, heal=80, regen=60,
        )
        await update_item(pie_id, is_available=0)
        added = True
    await conn.execute("UPDATE items SET heal = 80 WHERE name = 'Рыбный пирог' AND heal != 80")
    await conn.execute("UPDATE items SET regen = 60 WHERE name = 'Рыбный пирог' AND regen != 60")
    await conn.execute("UPDATE items SET is_available = 0 WHERE name = 'Рыбный пирог'")
    await conn.execute(
        "UPDATE items SET description = REPLACE(description, 'Срок годности 4 суток', "
        "'Срок годности 10 дней') WHERE name = 'Рыбный пирог'")

    # Типы напитков: привязываем действие на состояние к напиткам по имени
    # (миграция старых БД + сидирование новых). Один напиток — одно действие.
    drink_sync = {
        "alcohol_weak": ("Пиво \"Мерцание Севера\"",),
    }
    for effect, names in drink_sync.items():
        await conn.execute(
            "UPDATE items SET drink_effect = ? WHERE name IN ({})".format(
                ",".join("?" * len(names))), (effect,) + tuple(names)
        )

    # Синхронизация цен/статусов для уже существующих жилья-предметов (напр. в старых БД v0.5.0-ранний).
    housing_sync = {
        "Студия": {"price": 500, "sell_price": 250, "required_status": "pilot2"},
        "Квартира": {"price": 1500, "sell_price": 750, "required_status": "pilot1"},
        "Улучшенное жильё": {"price": 3000, "sell_price": 1500, "required_status": "veteran"},
        "Особняк": {"price": 5000, "sell_price": 2500, "required_status": "master_pilot"},
    }
    for name, vals in housing_sync.items():
        await conn.execute(
            "UPDATE items SET price = ?, sell_price = ?, required_status = ? WHERE name = ?",
            (vals["price"], vals["sell_price"], vals["required_status"], name)
        )

    # Синхронизация HP жареных блюд: итог с учётом +15% (v0.46.2). Значения абсолютные,
    # поэтому не зависят от того, сколько раз миграция уже применялась.

    # Лапка паука добавлен в дропы кристального паука в DEFAULT_DUNGEON
    # (синхронизируется через ensure_dungeon_enemy_drops на старте).
    await conn.commit()
    # Старые виды протухшей рыбы → «Испорченная рыба» (после того, как предмет засеян).
    await merge_spoiled_fish()
    return added


async def ensure_dungeon_reservoir_items():
    """Идемпотентно добавляет предметы водохранилища подземелья (v0.12.0).

    Рыба водохранилища ловится только в подземном водохранилище и в магазин
    не попадает. Напитки-лечение снимают обморожение в бою подземелья.
    """
    conn = await get_db()
    added = False

    # Рыба водохранилища: (имя, описание, цена, продажа, рарность).
    reservoir_fish = (
        ("Мерцающий сом", "Рыба из подземного водохранилища. Тёмная чешуя мерцает, как вода. Обычный, но вкусный улов.",
         240, 120, 2),
        ("Искрящийся угорь", "Редкая рыба-электрик из подземного водохранилища. При разряде светится изнутри.",
         500, 250, 3),
        ("Светящаяся форель", "Секретная рыба водохранилища. Сияет холодным светом, как маленькая луна. Такой почти никто не видел.",
         800, 400, 4),
    )
    for (fname, fdesc, fprice, fsell, frarity) in reservoir_fish:
        cursor = await conn.execute("SELECT COUNT(*) as c FROM items WHERE name = ?", (fname,))
        if (await cursor.fetchone())['c'] == 0:
            await add_item(
                name=fname, description=fdesc, price=fprice, sell_price=fsell, rarity=frarity,
                category="fishing", stock=-1, added_by=0, ap_cost=0, damage=0, heal=0,
            )
            added = True
        await conn.execute("UPDATE items SET is_available = 0 WHERE name = ?", (fname,))

    # Напитки-лечение обморожения. (имя, описание, цена, продажа, рарность, heal, drink_effect).
    cure_frostbite_drinks = (
        ("Огненная вода (водка)", "Крепкая, жгучая, «настоящая» — греет до костей. "
         "В бою подземелья снимает обморожение и восстанавливает 10 HP. Не злоупотребляй.",
         70, 35, 2, 10, "alcohol_strong"),
        ("Горячий ягодный морс", "Горячий морс из северных ягод. Согревает и лечит: "
         "в бою подземелья снимает обморожение и восстанавливает 10 HP.",
         35, 17, 1, 10, "none"),
    )
    for (dname, ddesc, dprice, dsell, drarity, dheal, deffect) in cure_frostbite_drinks:
        cursor = await conn.execute("SELECT COUNT(*) as c FROM items WHERE name = ?", (dname,))
        if (await cursor.fetchone())['c'] == 0:
            item_id = await add_item(
                name=dname, description=ddesc, price=dprice, sell_price=dsell, rarity=drarity,
                category="consumable", stock=-1, added_by=0, ap_cost=0, damage=0, heal=dheal,
            )
            await update_item(item_id, drink_effect=deffect, cure_frostbite=1)
            added = True
        else:
            await conn.execute(
                "UPDATE items SET drink_effect = ?, cure_frostbite = 1, heal = ? WHERE name = ?",
                (deffect, dheal, dname)
            )

    await conn.commit()
    return added


async def ensure_knights_items():
    """Предметы лавки рыцарей «Походный оплот РП»: бальзам (расходник, снимает обморожение,
    уворот +% на бой) и ключ на вход в Ледяной куб. Создаются скрытыми (is_available = 0):
    видны игрокам только когда откроется сама лавка."""
    conn = await get_db()
    added = False
    cursor = await conn.execute(
        "SELECT id FROM items WHERE name = ?", (config.KNIGHTS_BALSAM_NAME,))
    row = await cursor.fetchone()
    if row is None:
        item_id = await add_item(
            name=config.KNIGHTS_BALSAM_NAME,
            description="Тёплый бальзам от рыцарей Покрова. В бою снимает обморожение "
                        f"и даёт уворот +{config.KNIGHTS_BALSAM_DODGE_PCT}% на весь бой.",
            price=config.KNIGHTS_BALSAM_PRICE, sell_price=0, rarity=2,
            category="consumable", stock=-1, added_by=0, ap_cost=0, damage=0, heal=0,
        )
        await update_item(item_id, drink_effect="none", cure_frostbite=1,
                          battle_dodge_pct=config.KNIGHTS_BALSAM_DODGE_PCT, is_available=0)
        added = True

    cursor = await conn.execute(
        "SELECT id FROM items WHERE name = ?", (config.KNIGHTS_KEY_NAME,))
    if await cursor.fetchone() is None:
        item_id = await add_item(
            name=config.KNIGHTS_KEY_NAME,
            description="Ключ на вход в Ледяной куб. Покупается в лавке рыцарей.",
            price=config.KNIGHTS_KEY_PRICE, sell_price=0, rarity=2,
            category="special", stock=-1, added_by=0, ap_cost=0, damage=0, heal=0,
        )
        await update_item(item_id, is_available=0)
        added = True

    cursor = await conn.execute(
        "SELECT id FROM items WHERE name = ?", (config.KNIGHTS_PROGRAMMATOR_NAME,))
    if await cursor.fetchone() is None:
        item_id = await add_item(
            name=config.KNIGHTS_PROGRAMMATOR_NAME,
            description="Программатор куба: заряжается после четырёх обычных комнат и вводит "
                        "две последние цифры кода, чтобы попасть в нужную комнату.",
            price=config.CUBE_PROGRAMMATOR_PRICE, sell_price=0, rarity=3,
            category="special", stock=-1, added_by=0, ap_cost=0, damage=0, heal=0,
        )
        await update_item(item_id, is_available=0)
        added = True

    cursor = await conn.execute(
        "SELECT id FROM items WHERE name = ?", (config.OMS_FLASK_NAME,))
    if await cursor.fetchone() is None:
        item_id = await add_item(
            name=config.OMS_FLASK_NAME,
            description="Склянка из особого морозостойкого стекла. Наполняется водой у озера "
                        "Ледяного куба; покупается в лавке рыцарей. Не передаётся и не продаётся.",
            price=config.OMS_FLASK_PRICE, sell_price=0, rarity=2,
            category="resource", stock=-1, added_by=0, ap_cost=0, damage=0, heal=0,
        )
        await update_item(item_id, is_available=0, market_ok=0)
        added = True

    cursor = await conn.execute(
        "SELECT id FROM items WHERE name = ?", (config.OMS_WATER_FLASK_NAME,))
    if await cursor.fetchone() is None:
        item_id = await add_item(
            name=config.OMS_WATER_FLASK_NAME,
            description=f"Кристально чистая морозная вода из озера Ледяного куба. В бою: +{config.CUBE_WATER_HEAL} HP "
                        f"и +{config.CUBE_WATER_AP} ОД. Склянка исчезает после применения.",
            price=0, sell_price=0, rarity=3,
            category="consumable", stock=-1, added_by=0, ap_cost=0, damage=0, heal=config.CUBE_WATER_HEAL,
        )
        await update_item(item_id, is_available=0)
        added = True
    return added


# Враги ледяного куба (решение владельца 2026-12-29): имена утверждены, статы — сильнее врагов
# Огненного Круговорота (см. config.FIRELAB_*_HP/DMG/DODGE/ARMOR). Ключи не меняем, их ждёт код боя.
# (ключ, имя, HP, урон мин, урон макс, броня, уклонение %)
CUBE_PLACEHOLDER_ENEMIES = (
    ("cube_basic_1", "Осколок Четвёртого Отражения", 34, 4, 6, 1, 12),
    ("cube_basic_2", "Ледяной Сквозняк", 35, 3, 6, 1, 18),
    ("cube_basic_3", "Хрустальный Лисоволк", 38, 4, 7, 1, 10),
    ("cube_strong_1", "Сбившийся Хронометр", 55, 6, 10, 2, 12),
    ("cube_strong_2", "Пленник Погонипа", 65, 7, 11, 3, 10),
    ("cube_strong_3", "Йольский Кот", 60, 7, 12, 2, 22),
    ("cube_sub_boss", "Крампус, Сборщик Долгов Севера", 110, 9, 14, 3, 8),
    ("cube_boss", "Мятежный Магистр Покрова Торвальд Снелинд", 160, 11, 18, 5, 8),
    ("cube_bars", "Снежный барс", 40, 4, 4, 0, 0),
)


def cube_enemy_on_hit_effects(key: str) -> list:
    """Эффекты при ударе врага куба: обморожение с шансом из config.CUBE_ENEMY_FROSTBITE_CHANCE."""
    chance = int(config.CUBE_ENEMY_FROSTBITE_CHANCE.get(key) or 0)
    if chance <= 0:
        return []
    return [{"kind": "frostbite", "chance": chance,
             "rounds": config.ON_HIT_EFFECTS["frostbite"].get("default_rounds", 4)}]


async def ensure_cube_placeholder_enemies() -> int:
    """Враги ледяного куба: создаёт скрытыми (enabled = 0) и обновляет статы, имена и
    эффекты при ударе, пока запись не правили в админке (admin_tuned = 0). Идемпотентно."""
    added = 0
    conn = await get_db()
    for key, name, hp, dmg_min, dmg_max, armor, dodge in CUBE_PLACEHOLDER_ENEMIES:
        on_hit = json.dumps(cube_enemy_on_hit_effects(key), ensure_ascii=False)
        row = await get_source_enemy_by_key("newyear", key, "cube")
        if row is None:
            await add_source_enemy("newyear", key=key, spot="cube", name=name, hp=hp,
                                   dmg_min=dmg_min, dmg_max=dmg_max, armor=armor, dodge=dodge,
                                   description="Заглушка до утверждения владельца.", enabled=0,
                                   on_hit_effects=on_hit)
            added += 1
        elif not int(row["admin_tuned"] or 0):
            await conn.execute(
                "UPDATE newyear_enemies SET name = ?, hp = ?, dmg_min = ?, dmg_max = ?, armor = ?, dodge = ?, "
                "on_hit_effects = ? WHERE id = ?", (name, hp, dmg_min, dmg_max, armor, dodge, on_hit, row["id"]))
            await conn.commit()
    return added


async def ensure_cube_items() -> int:
    """Ресурсы полянки куба: снежная костяника (ягода), мерцающий костяной порошок, потусторонняя эссенция.
    Вне магазина и рынка (is_available = 0, market_ok = 0). Идемпотентно."""
    added = 0
    specs = (
        (config.CUBE_CRANBERRY_NAME, "Снежная костяника с полянки куба. Идёт на мерцающий костяной порошок.",
         "resource", 3),
        (config.CUBE_CRANBERRY_POWDER_NAME, "Порошок из снежной костяники. Ингредиент праздничных рецептов.",
         "resource", 3),
        (config.CUBE_OTHERWORLD_ESSENCE_NAME, "Редчайшая эссенция с той стороны куба.", "resource", 4),
        (config.CUBE_CRYSTAL_NAME, "Кристалл, мерцающий холодом из пещеры куба. Идёт в крафт, обмен у кузнеца "
                                   "и на амулет у древа.", "resource", 4),
    )
    for name, desc, category, rarity in specs:
        if await get_item_by_name(name):
            continue
        item_id = await add_item(name=name, description=desc, price=0, sell_price=0, rarity=rarity,
                                 category=category, stock=-1, added_by=0, ap_cost=0, damage=0, heal=0)
        await update_item(item_id, is_available=0, market_ok=0)
        added += 1
    return added


async def ensure_cube_loot_items() -> int:
    """Предметы лута врагов куба, которых ещё нет в базе (игрушки, осколки, детали, сфера, игла, лопатка).
    Создаются скрытыми (is_available = 0). Уже существующие предметы (ключ, руда, костяника, сет) не трогает."""
    conn = await get_db()
    specs = [
        ("Снежный мандарин", "special", "Ёлочная игрушка из морозного стекла."),
        ("Морозный колокольчик", "special", "Ёлочная игрушка из морозного стекла."),
        ("Застывший огонёк", "special", "Ёлочная игрушка из морозного стекла."),
        ("Искрящаяся сосулька", "special", "Ёлочная игрушка из морозного стекла."),
        ("Парящий ворон", "special", "Ёлочная игрушка из морозного стекла."),
        ("Башня оплота", "special", "Ёлочная игрушка из морозного стекла."),
        ("Снежный пик", "special", "Ёлочная игрушка из морозного стекла."),
        ("Снежная сова", "special", "Ёлочная игрушка из морозного стекла."),
        ("Северный волчонок", "special", "Ёлочная игрушка из морозного стекла."),
        ("Игрушечный самолётик", "special", "Ёлочная игрушка из морозного стекла."),
        ("Маленький осколок изначального льда", "resource", "Осколок льда, из которого родилось всё, что стоит в Покрове."),
        ("Страница древней книги", "resource", "Пожелтевшая страница, исписанная неизвестным шрифтом."),
        ("Бутылёк с чернилами", "resource", "Чернила, которые не высыхают."),
        ("Писчее перо", "resource", "Перо с тяжёлым наконечником."),
        ("Кусок пушистой искрящейся шерсти", "resource", "Шерсть йольского кота, искрит в темноте."),
        ("Коготь", "resource", "Коготь йольского кота."),
        ("Главная шестерня", "resource", "Деталь сбившегося хронометра."),
        ("Древняя пружина", "resource", "Деталь сбившегося хронометра."),
        ("Ёмкость с густым маслом", "resource", "Деталь сбившегося хронометра."),
        ("Управляющий контур", "resource", "Деталь сбившегося хронометра."),
        ("Древняя батарея", "resource", "Деталь сбившегося хронометра."),
        ("Морозная пыль севера", "resource", "Пыль, которую оставляют враги куба."),
        ("Странная нить", "resource", "Нить неизвестного происхождения."),
        ("Обрывок страницы", "resource", "Кусок страницы из куба."),
        ("Долговой мешок", "resource", "Мешок Крампуса, полный долговых расписок."),
        ("Эссенция расслоения", "resource", "Редкая эссенция, которую отдал Мятежный Магистр."),
        ("Загадочная сфера непонятной природы", "special", "Загадочная сфера тёмного льда. Непонятно, зачем она нужна."),
    ]
    added = 0
    for name, category, desc in specs:
        cursor = await conn.execute("SELECT id FROM items WHERE name = ?", (name,))
        if await cursor.fetchone() is None:
            item_id = await add_item(name=name, description=desc, price=0, sell_price=0, rarity=2,
                                     category=category, stock=-1, added_by=0, ap_cost=0, damage=0, heal=0)
            await update_item(item_id, is_available=0)
            added += 1
    cursor = await conn.execute("SELECT id FROM items WHERE name = ?", ("Саперная лопатка специальная",))
    if await cursor.fetchone() is None:
        item_id = await add_item(name="Саперная лопатка специальная", description="СЛС: урон 4, без бонусов.",
                                 price=0, sell_price=0, rarity=2, category="weapon", stock=-1, added_by=0,
                                 ap_cost=0, damage=4, heal=0)
        await update_item(item_id, is_available=0)
        added += 1
    cursor = await conn.execute("SELECT id FROM items WHERE name = ?", ("Игла признания",))
    if await cursor.fetchone() is None:
        item_id = await add_item(name="Игла признания",
                                 description="Метательный кинжал для вспомогательного слота. Урон 3, без эффектов, тратится.",
                                 price=0, sell_price=0, rarity=3, category="equipment", stock=-1, added_by=0,
                                 ap_cost=0, damage=3, heal=0)
        await update_item(item_id, is_available=0, equip_slot="weapon_aux")
        added += 1
    return added


async def cube_unique_claimed(user_id: int, item_name: str) -> bool:
    """Был ли предмет «один раз на пилота» уже выдан (таблица cube_unique_drops)."""
    conn = await get_db()
    await conn.execute("CREATE TABLE IF NOT EXISTS cube_unique_drops (user_id INTEGER NOT NULL, "
                       "item_name TEXT NOT NULL, PRIMARY KEY (user_id, item_name))")
    cursor = await conn.execute("SELECT 1 FROM cube_unique_drops WHERE user_id = ? AND item_name = ?",
                                (user_id, item_name))
    return await cursor.fetchone() is not None


async def cube_unique_mark(user_id: int, item_name: str):
    conn = await get_db()
    await conn.execute("INSERT OR IGNORE INTO cube_unique_drops (user_id, item_name) VALUES (?, ?)",
                       (user_id, item_name))
    await conn.commit()


async def ensure_newyear_gift_items():
    """Предметы подарка новогоднего ивента, которых ещё нет в базе (мандарин, шампанское,
    звёздочка для ёлки). Создаются скрытыми (is_available = 0). Ключ куба — ensure_knights_items."""
    conn = await get_db()
    descriptions = {
        "Мандарин": ("Сочный новогодний мандарин. Эффект — в следующем обновлении праздника.", "consumable"),
        "Шампанское Сияние Севера": ("Игристое к новому году. Эффект — в следующем обновлении праздника.",
                                     "consumable"),
        "Звездочка для елки": ("Навершие для новогодней ёлки. Нужно собрать с пятью елочными игрушками.",
                               "special"),
    }
    added = False
    for name, (desc, category) in descriptions.items():
        cursor = await conn.execute("SELECT id FROM items WHERE name = ?", (name,))
        if await cursor.fetchone() is None:
            item_id = await add_item(
                name=name, description=desc, price=0, sell_price=0, rarity=2,
                category=category, stock=-1, added_by=0, ap_cost=0, damage=0, heal=0,
            )
            await update_item(item_id, is_available=0)
            added = True
    return added


async def newyear_gift_claimed(user_id: int) -> bool:
    conn = await get_db()
    cursor = await conn.execute("SELECT 1 FROM newyear_gifts WHERE user_id = ?", (user_id,))
    return await cursor.fetchone() is not None


async def claim_newyear_gift(user_id: int) -> list | None:
    """Выдать подарок один раз: (название, количество) по каждой позиции или None, если уже получен
    или предмета нет в базе. Запись в newyear_gifts ставится атомарно (INSERT OR IGNORE)."""
    from datetime import datetime
    conn = await get_db()
    cursor = await conn.execute(
        "INSERT OR IGNORE INTO newyear_gifts (user_id, claimed_at) VALUES (?, ?)",
        (user_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    await conn.commit()
    if cursor.rowcount == 0:
        return None
    given = []
    for name, qty in config.NEWYEAR_GIFT_ITEMS:
        item = await get_item_by_name(name)
        if not item:
            await conn.execute("DELETE FROM newyear_gifts WHERE user_id = ?", (user_id,))
            await conn.commit()
            return None
        await add_inventory_item(user_id, item["id"], qty)
        given.append((name, qty))
    await log_activity(user_id, "newyear_gift", "Подарок новогоднего ивента: " +
                       ", ".join(f"«{n}» x{q}" for n, q in given))
    return given


async def ensure_newyear_outfit_items():
    """Комплекты «Ледяной Прецептор» и «Морозный Сенешаль», супер-глефа и фейерверк (A2).
    Создаются скрытыми (is_available = 0): видны, когда откроется источник (лавка рыцарей, куб)."""
    conn = await get_db()
    added = False
    for spec in tuple(config.NEWYEAR_OUTFIT_ITEMS) + tuple(config.NEWYEAR_SUPER_SET_ITEMS):
        cursor = await conn.execute("SELECT id FROM items WHERE name = ?", (spec["name"],))
        existing = await cursor.fetchone()
        if existing is not None:
            if spec.get("weapon_effect") or spec.get("weapon_effect2"):
                await update_item(existing["id"], **_newyear_weapon_effect_fields(spec))
            continue
        is_weapon = spec["slot"] == "weapon"
        is_aux = spec["slot"] == "weapon_aux"
        item_id = await add_item(
            name=spec["name"], description=f"Снаряжение новогоднего ивента ({spec['slot']}).",
            price=0, sell_price=0, rarity=3,
            category="weapon" if is_weapon else "equipment",
            stock=-1, added_by=0, ap_cost=0, damage=int(spec.get("damage", 0)), heal=0,
            armor=int(spec.get("armor", 0)),
        )
        fields = {"is_available": 0}
        if not is_weapon:
            fields["equip_slot"] = spec["slot"]
        fields.update(_newyear_weapon_effect_fields(spec))
        await update_item(item_id, **fields)
        added = True
    return added


def _newyear_weapon_effect_fields(spec: dict) -> dict:
    """Поля эффектов оружия из спецификации предмета ивента (оба эффекта глефы)."""
    fields = {}
    if spec.get("weapon_effect"):
        fields["weapon_effect"] = spec["weapon_effect"]
        fields["weapon_effect_chance"] = int(spec.get("weapon_effect_chance", 0))
        fields["weapon_effect_dmg"] = int(spec.get("weapon_effect_dmg", 0))
    if spec.get("weapon_effect2"):
        fields["weapon_effect2"] = spec["weapon_effect2"]
        fields["weapon_effect2_chance"] = int(spec.get("weapon_effect2_chance", 0))
        fields["weapon_effect2_dmg"] = int(spec.get("weapon_effect2_dmg", 0))
    return fields


async def ensure_newyear_forge_items():
    """Ингредиенты кузни ордена и бумага-разрешение (A2, кузня 2026-12-24). Всё скрыто (is_available = 0).
    Старые рецепты объединения (версия 0.51.0, скрытые) удаляются: кузня заменила их."""
    conn = await get_db()
    added = False
    for name, desc, category, rarity in (
            (config.NEWYEAR_ICE_NAME, "Редкий лёд из шахты праздника (заглушка).", "resource", 3),
            (config.NEWYEAR_BOSS_DROP_NAME, "Дроп босса Ледяного куба (заглушка).", "resource", 3),
            (config.NEWYEAR_FORGE_PAPER_NAME,
             "Официальное разрешение рыцарей Покрова на вход в кузню ордена. Пропадает при использовании.",
             "special", 3)):
        cursor = await conn.execute("SELECT id FROM items WHERE name = ?", (name,))
        if await cursor.fetchone() is None:
            item_id = await add_item(name=name, description=desc, price=0, sell_price=0, rarity=rarity,
                                     category=category, stock=-1, added_by=0, ap_cost=0,
                                     damage=0, heal=0)
            await update_item(item_id, is_available=0)
            added = True
    results = [config.NEWYEAR_SUPER_GLAIVE_NAME] + [spec["name"] for spec in config.NEWYEAR_SUPER_SET_ITEMS]
    cur = await conn.execute(
        "DELETE FROM recipes WHERE is_available = 0 AND result_item_name IN ({})".format(
            ",".join("?" * len(results))), results)
    if cur.rowcount:
        added = True
    await conn.commit()
    return added


def _newyear_staff_names() -> tuple:
    """Посох Морозного Сенешаля и его улучшенная версия: в кузне берётся улучшенный, если он есть."""
    return config.NEWYEAR_SENESCHAL_SET[-1], config.NEWYEAR_IMPROVED_STAFF_NAME


async def _newyear_held_names(user_id: int, names: tuple) -> set:
    conn = await get_db()
    marks = ",".join("?" * len(names))
    cur = await conn.execute(
        f"SELECT DISTINCT it.name AS name FROM inventory inv JOIN items it ON it.id = inv.item_id "
        f"WHERE inv.user_id = ? AND inv.quantity > 0 AND it.name IN ({marks})",
        (user_id, *names))
    return {row["name"] for row in await cur.fetchall()}


async def newyear_super_set_unlocked(user_id: int) -> bool:
    """Секретный комплект открыт, если у пилота есть оба полных комплекта (Ледяной Прецептор и
    Морозный Сенешаль) в инвентаре. Посох можно заменить улучшенным. Проверка текущего инвентаря."""
    staff, improved = _newyear_staff_names()
    have = await _newyear_held_names(user_id, tuple(config.NEWYEAR_PRECEPTOR_SET)
                                     + tuple(config.NEWYEAR_SENESCHAL_SET) + (improved,))
    needed = [n for n in tuple(config.NEWYEAR_PRECEPTOR_SET) + tuple(config.NEWYEAR_SENESCHAL_SET)
              if n != staff]
    return all(n in have for n in needed) and (staff in have or improved in have)


async def newyear_forge_paper_check(user_id: int) -> bool:
    """Бумага-разрешение в кузню: один раз, когда у пилота оба полных комплекта. True — выдана сейчас."""
    if not await newyear_super_set_unlocked(user_id):
        return False
    conn = await get_db()
    cur = await conn.execute(
        "INSERT OR IGNORE INTO newyear_forge_paper (user_id, granted_at) VALUES (?, ?)",
        (user_id, datetime.now().isoformat(timespec="seconds")))
    await conn.commit()
    if cur.rowcount <= 0:
        return False
    paper = await get_item_by_name(config.NEWYEAR_FORGE_PAPER_NAME)
    if paper:
        await add_inventory_item(user_id, paper["id"], 1)
    return True


async def newyear_forge_has_access(user_id: int) -> bool:
    conn = await get_db()
    cur = await conn.execute("SELECT 1 FROM newyear_forge_access WHERE user_id = ?", (user_id,))
    return await cur.fetchone() is not None


async def newyear_forge_use_paper(user_id: int) -> str:
    """Использование бумаги: она пропадает, кузня открывается. Коды: ok, already, no_paper."""
    if await newyear_forge_has_access(user_id):
        return "already"
    paper = await get_item_by_name(config.NEWYEAR_FORGE_PAPER_NAME)
    if not paper or not await remove_inventory_item(user_id, paper["id"], 1):
        return "no_paper"
    conn = await get_db()
    await conn.execute(
        "INSERT OR IGNORE INTO newyear_forge_access (user_id, opened_at) VALUES (?, ?)",
        (user_id, datetime.now().isoformat(timespec="seconds")))
    await conn.commit()
    return "ok"


async def newyear_forge_deposits(user_id: int) -> dict:
    conn = await get_db()
    cur = await conn.execute(
        "SELECT item_name, qty FROM newyear_forge_deposits WHERE user_id = ?", (user_id,))
    return {row["item_name"]: int(row["qty"] or 0) for row in await cur.fetchall()}


async def newyear_forge_deposit(user_id: int, name: str) -> str:
    """Внести в кузню ингредиент из инвентаря (не больше нужного). Коды: ok, full, none, bad."""
    needs = dict(config.NEWYEAR_FORGE_NEEDS)
    if name not in needs:
        return "bad"
    have = (await newyear_forge_deposits(user_id)).get(name, 0)
    remaining = needs[name] - have
    if remaining <= 0:
        return "full"
    item = await get_item_by_name(name)
    inv = await get_inventory_item(user_id, item["id"]) if item else None
    take = min(int(inv["quantity"] or 0) if inv else 0, remaining)
    if take <= 0:
        return "none"
    if not await remove_inventory_item(user_id, item["id"], take):
        return "none"
    conn = await get_db()
    await conn.execute(
        "INSERT INTO newyear_forge_deposits (user_id, item_name, qty) VALUES (?, ?, ?) "
        "ON CONFLICT(user_id, item_name) DO UPDATE SET qty = qty + excluded.qty",
        (user_id, name, take))
    await conn.commit()
    return "ok"


async def newyear_forge_create(user_id: int) -> str:
    """Создание супер-комплекта: элементы обоих комплектов и ингредиенты расходуются, выдаётся весь
    «Облачение Первозданного Покрова» вместе с глефой. Коды: ok, no_access, not_ready, no_sets."""
    if not await newyear_forge_has_access(user_id):
        return "no_access"
    deposits = await newyear_forge_deposits(user_id)
    if any(deposits.get(name, 0) < need for name, need in config.NEWYEAR_FORGE_NEEDS):
        return "not_ready"
    if not await newyear_super_set_unlocked(user_id):
        return "no_sets"
    staff, improved = _newyear_staff_names()
    held = await _newyear_held_names(user_id, (staff, improved))
    staff_used = improved if improved in held else staff
    consume = [n for n in tuple(config.NEWYEAR_PRECEPTOR_SET) + tuple(config.NEWYEAR_SENESCHAL_SET)
               if n != staff] + [staff_used]
    items = {name: await get_item_by_name(name) for name in consume}
    for name, item in items.items():
        inv = await get_inventory_item(user_id, item["id"]) if item else None
        if not inv or int(inv["quantity"] or 0) < 1:
            return "no_sets"
    for name, item in items.items():
        await remove_inventory_item(user_id, item["id"], 1)
    conn = await get_db()
    await conn.execute("DELETE FROM newyear_forge_deposits WHERE user_id = ?", (user_id,))
    await conn.commit()
    give = [spec["name"] for spec in config.NEWYEAR_SUPER_SET_ITEMS] + [config.NEWYEAR_SUPER_GLAIVE_NAME]
    for name in give:
        item = await get_item_by_name(name)
        if item:
            await add_inventory_item(user_id, item["id"], 1)
    return "ok"


async def ensure_newyear_event_items():
    """Заглушки праздничной рыбы и елочных игрушек (A11). Создаются скрытыми, названия
    владелец поменяет позже. Рыба в водоёмах и рецепт сборки ёлки — отдельные шаги."""
    conn = await get_db()
    added = False
    for old, new in config.NEWYEAR_FISH_RENAMES.items():
        cursor = await conn.execute("SELECT id FROM items WHERE name = ?", (old,))
        new_row = await conn.execute("SELECT id FROM items WHERE name = ?", (new,))
        if await cursor.fetchone() is not None and await new_row.fetchone() is None:
            await conn.execute("UPDATE items SET name = ?, description = ? WHERE name = ?",
                               (new, "Рыба из озера ледяного куба. Описание уточнится.", old))
            await conn.commit()
            added = True
    names = [(n, "Рыба из озера ледяного куба. Описание уточнится.")
             for n in config.NEWYEAR_FISH_NAMES]
    names += [(config.NEWYEAR_FISH_SUPER,
               "Суперредкая рыба куба. Нельзя съесть. Обменивается у Мастера железного льда (обмен не сделан).")]
    names += [(n, "Елочная игрушка для новогодней ёлки (заглушка).")
              for n in config.NEWYEAR_ORNAMENT_NAMES]
    for name, desc in names:
        cursor = await conn.execute("SELECT id FROM items WHERE name = ?", (name,))
        if await cursor.fetchone() is None:
            item_id = await add_item(
                name=name, description=desc, price=0, sell_price=0, rarity=2,
                category="resource", stock=-1, added_by=0, ap_cost=0, damage=0, heal=0,
            )
            extra = {"market_ok": 0} if name == config.NEWYEAR_FISH_SUPER else {}
            await update_item(item_id, is_available=0, **extra)
            added = True
    return added


async def lottery_buy(user_id: int, qty: int) -> tuple[str, list]:
    """Купить qty билетов новогодней лотереи (номера — по порядку).
    Возвращает (код, номера): ok, no_money, bad_qty."""
    if qty < 1 or qty > config.LOTTERY_MAX_PER_BUY:
        return "bad_qty", []
    total = config.LOTTERY_TICKET_PRICE * qty
    user = await get_user(user_id)
    if not user or int(user["nordmarks"] or 0) < total:
        return "no_money", []
    await transfer_to_treasury(user_id, total, f"Новогодняя лотерея: {qty} билет(ов)")
    conn = await get_db()
    numbers = []
    from datetime import datetime
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    for _ in range(qty):
        cur = await conn.execute(
            "SELECT COALESCE(MAX(number), ?) + 1 AS n FROM lottery_tickets",
            (config.LOTTERY_FIRST_NUMBER - 1,))
        number = int((await cur.fetchone())["n"])
        await conn.execute(
            "INSERT INTO lottery_tickets (number, user_id, bought_at) VALUES (?, ?, ?)",
            (number, user_id, now))
        numbers.append(number)
    await conn.commit()
    await log_activity(user_id, "lottery", f"Купил билеты лотереи: {', '.join(map(str, numbers))}")
    return "ok", numbers


async def lottery_user_numbers(user_id: int) -> list:
    conn = await get_db()
    cur = await conn.execute(
        "SELECT number FROM lottery_tickets WHERE user_id = ? ORDER BY number", (user_id,))
    return [int(r["number"]) for r in await cur.fetchall()]


async def lottery_sold_numbers() -> list:
    """Все проданные номера (для розыгрыша и подсчёта)."""
    conn = await get_db()
    cur = await conn.execute("SELECT number FROM lottery_tickets ORDER BY number")
    return [int(r["number"]) for r in await cur.fetchall()]


async def lottery_draw_done() -> bool:
    """Розыгрыш уже проведён (есть хотя бы один победитель в lottery_winners)."""
    conn = await get_db()
    cursor = await conn.execute("SELECT 1 FROM lottery_winners LIMIT 1")
    return await cursor.fetchone() is not None


async def lottery_draw(prizes=None, rng=None) -> list:
    """Розыгрыш среди билетов пилотов, которые ещё не выигрывали: [(номер, user_id, приз)].

    Призы разыгрываются по порядку (от крупного к мелкому). Выигравший пилот выбывает из этого
    и всех следующих розыгрышей вместе со всеми своими билетами. Победители пишутся в lottery_winners.
    """
    import random
    from datetime import datetime, timezone
    rng = rng or random
    prizes = list(config.LOTTERY_PRIZES if prizes is None else prizes)
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT number, user_id FROM lottery_tickets "
        "WHERE user_id NOT IN (SELECT user_id FROM lottery_winners) ORDER BY number")
    tickets = [(int(r["number"]), int(r["user_id"])) for r in await cursor.fetchall()]
    result = []
    draw_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    for prize in prizes:
        if not tickets:
            break
        number, uid = rng.choice(tickets)
        result.append((number, uid, prize))
        tickets = [(n, u) for n, u in tickets if u != uid]
        await conn.execute(
            "INSERT INTO lottery_winners (user_id, number, prize, draw_at) VALUES (?, ?, ?, ?)",
            (uid, number, prize, draw_at))
    await conn.commit()
    return result


async def ensure_dungeon_enemy_drops():
    """Синхронизирует врагов существующего данжа с DEFAULT_DUNGEON (дропы, HP, награды,
    этажи, описания боссов, новые статусные поля кровотечения/обморожения)."""
    conn = await get_db()

    dungeons = await get_all_dungeons(training=False)
    if not dungeons:
        return
    dungeon_id = dungeons[0]['id']

    # Комнат по этажам (JSON) и число этажей — из конфига.
    rooms_vals = [floor_data.get("rooms", 10) for floor_data in DEFAULT_DUNGEON["floors"]]
    await conn.execute(
        "UPDATE dungeons SET rooms_map = ?, rooms_per_floor = ?, floors_count = ? WHERE id = ?",
        (json.dumps(rooms_vals, ensure_ascii=False), rooms_vals[0], len(DEFAULT_DUNGEON["floors"]), dungeon_id)
    )

    expected = set()
    for floor_idx, floor_data in enumerate(DEFAULT_DUNGEON["floors"], 1):
        for enemy in floor_data["enemies"] + [floor_data["boss"]]:
            f = _enemy_to_fields(enemy)
            expected.add(f["name"])
            drops_json = json.dumps(f["drops"], ensure_ascii=False)
            cursor = await conn.execute(
                "SELECT admin_tuned FROM dungeon_enemies WHERE dungeon_id = ? AND name = ? AND is_boss = ?",
                (dungeon_id, f["name"], f["is_boss"])
            )
            existing = await cursor.fetchone()
            if existing is None:
                await conn.execute(
                    f"INSERT INTO dungeon_enemies ({DUNGEON_ENEMY_INSERT_COLS}) "
                    f"VALUES ({','.join(['?'] * 17)})",
                    (dungeon_id, floor_idx, f["name"], f["hp"], f["attack"], f["reward_nm"],
                     f["is_boss"], drops_json, f["image"],
                     f["poison_chance"], f["poison_dmg"], f["dodge"],
                     f["bleed_chance"], f["bleed_dmg"], f["frostbite_chance"],
                     f["description"], f["on_hit_effects"])
                )
            else:
                # Этаж синхронизируем всегда (нужен для переезда боссов между ярусами).
                # Описание/картинка тоже правится админом через бота — поэтому их,
                # как и боевую статистику, не трогаем, если врага калибровал админ.
                base = "floor = ?"
                base_vals = [floor_idx]
                if not existing['admin_tuned']:
                    base += ", description = ?, hp = ?, attack = ?, reward_nm = ?, drops = ?, image = ?, " \
                            "poison_chance = ?, poison_dmg = ?, dodge = ?, " \
                            "bleed_chance = ?, bleed_dmg = ?, frostbite_chance = ?, on_hit_effects = ?"
                    base_vals += [f["description"], f["hp"], f["attack"], f["reward_nm"],
                                  drops_json, f["image"],
                                  f["poison_chance"], f["poison_dmg"], f["dodge"],
                                  f["bleed_chance"], f["bleed_dmg"], f["frostbite_chance"],
                                  f["on_hit_effects"]]
                base_vals += [dungeon_id, f["name"], f["is_boss"]]
                await conn.execute(
                    f"UPDATE dungeon_enemies SET {base} "
                    f"WHERE dungeon_id = ? AND name = ? AND is_boss = ?",
                    base_vals
                )

    # Удаляем врагов, которых больше нет в конфиге (старый состав).
    # Врагов, которых правил админ через бота, не трогаем.
    cursor = await conn.execute(
        "SELECT id, name FROM dungeon_enemies WHERE dungeon_id = ? AND name NOT IN (%s) AND admin_tuned = 0"
        % ",".join("?" * len(expected)), (dungeon_id, *expected)
    )
    to_delete = await cursor.fetchall()
    for row in to_delete:
        await conn.execute("DELETE FROM dungeon_enemies WHERE id = ?", (row['id'],))

    await conn.commit()


# ============ ЖИЛЬЁ, РЕЦЕПТЫ, РАСТЕНИЯ ============

# Типы жилья и число слотов расширений.
KUBRIK_DESC = ('Жилой бокс «Кубрик Кубик»: индивидуальное пространство 4 на 4 метра, '
               'уголок приватности рекрута в огромном здании казённого жилого модуля '
               'эскадрилий. Есть электричество и отопление, остальные удобства — на этаже, '
               'слева и справа в конце коридора.')
STUDIO_DESC = ('Квартира-студия в рабочем районе: стены не могут похвастаться толщиной, '
               'а звуки улицы вряд ли дадут долго спать поутру. Зато не надо ждать очередь '
               'в ванну и составлять расписание на пользование плитой. Маленький духовой шкаф, '
               'совмещённый с плиткой, уже входит в стоимость — социальная программа '
               '«Забота Нордхайма».')
APARTMENT_DESC = ('Двухкомнатная квартира — жильё среднего класса. Просторные комнаты '
                  'и довольно толстые стены, чтобы не отвлекаться на крики или странные '
                  'музыкальные предпочтения соседей. Отдельное помещение для кухни '
                  'и совмещённый санузел.')
HOUSING_TYPES = {
    "municipal": {"name": "Кубрик", "slots": 0, "desc": KUBRIK_DESC},
    "studio": {"name": "Студия", "slots": 1, "desc": STUDIO_DESC},
    "apartment": {"name": "Квартира", "slots": 2, "desc": APARTMENT_DESC},
    "improved": {"name": "Улучшенное жильё", "slots": 3},
    "mansion": {"name": "Особняк", "slots": 6},
}
HOUSING_ORDER = ["municipal", "studio", "apartment", "improved", "mansion"]

# Стадии роста растения: (название, длительность_суток). Последняя — без конца.
PLANT_STAGES = [
    ("Семя", 2),
    ("Росток", 4),
    ("Саженец", 8),
    ("Цветущее", 16),
    ("Плодоносящее", None),
]
FRUIT_EVERY_DAYS = 2
# Интервал плодов по семечку (переопределяет FRUIT_EVERY_DAYS); заполняется ниже.
PLANT_FRUIT_DAYS: dict = {}
APPLE_SEED_NAME = "Яблочное семечко"
APPLE_NAME = "Яблоко"
# Название растения в кадке: seed_name → как называется выросшее растение
# (семечко — это товар в магазине, в кадке выращивается само растение).
# Неизвестные семечки показываются своим названием (как раньше).
PLANT_NAMES = {
    "Яблочное семечко": "Яблоня",
}
# Что даёт сбор с растения: seed_name → название предмета-плода.
# Новое семечко без записи по умолчанию даёт яблоко (как было в жилье).
PLANT_HARVEST = {
    "Яблочное семечко": APPLE_NAME,
}
# v0.41.2 Огненный Лабиринт (Фаза 4): тыква — праздничное растение.
if getattr(config, "FIRE_PUMPKIN_SEED_NAME", None):
    _pumpkin_plant = getattr(config, "FIRE_PUMPKIN_NAME", "Тыква")
    PLANT_NAMES[config.FIRE_PUMPKIN_SEED_NAME] = _pumpkin_plant
    PLANT_HARVEST[config.FIRE_PUMPKIN_SEED_NAME] = _pumpkin_plant
    # Тыква плодоносит реже яблони: плод раз в 3 суток (у яблони — FRUIT_EVERY_DAYS = 2).
    PLANT_FRUIT_DAYS[config.FIRE_PUMPKIN_SEED_NAME] = 3


def fruit_every_days(seed_name: str | None) -> int:
    """Раз в сколько суток растение даёт плод (по семечку, иначе FRUIT_EVERY_DAYS)."""
    return PLANT_FRUIT_DAYS.get(seed_name or "", FRUIT_EVERY_DAYS)


def plant_harvest_name(seed_name: str | None) -> str:
    """Название плода, который даёт растение этого семечка."""
    return PLANT_HARVEST.get(seed_name or "", APPLE_NAME)
FOOD_SHELF_DAYS = 4  # срок годности жареной рыбы (96 часов)
# Срок годности сырой (неприготовленной) рыбы: 4 дня с момента поимки.
RAW_FISH_SHELF_DAYS = 4
RAW_FISH_SHELF_SEC = RAW_FISH_SHELF_DAYS * 86400


async def ensure_player_housing(user_id: int):
    """Возвращает жильё игрока, создавая муниципальную квартиру для пилота при первом обращении."""
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM player_housing WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    if row:
        return dict(row)
    await conn.execute(
        "INSERT OR IGNORE INTO player_housing (user_id, housing_type) VALUES (?, 'municipal')",
        (user_id,)
    )
    await conn.commit()
    return {"user_id": user_id, "housing_type": "municipal", "purchased_at": None}


async def get_player_housing(user_id: int):
    return await ensure_player_housing(user_id)


async def set_player_housing(user_id: int, housing_type: str,
                             housing_label: str = None, housing_slots: int = None):
    conn = await get_db()
    if housing_slots is None:
        # Если число слотов не задано — берём дефолт типа (и снимаем прежний лимит).
        await conn.execute(
            "INSERT OR REPLACE INTO player_housing "
            "(user_id, housing_type, purchased_at, housing_label, housing_slots) "
            "VALUES (?, ?, datetime('now'), ?, NULL)",
            (user_id, housing_type, housing_label)
        )
    else:
        await conn.execute(
            "INSERT OR REPLACE INTO player_housing "
            "(user_id, housing_type, purchased_at, housing_label, housing_slots) "
            "VALUES (?, ?, datetime('now'), ?, ?)",
            (user_id, housing_type, housing_label, housing_slots)
        )
    await conn.commit()


async def get_housing_slots(user_id: int) -> dict:
    """Слоты расширений жилья: {slot_index: row}."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT * FROM housing_slots WHERE user_id = ? ORDER BY slot_index", (user_id,)
    )
    rows = await cursor.fetchall()
    return {row['slot_index']: dict(row) for row in rows}


async def get_housing_expansions_installed(user_id: int) -> int:
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT expansions_installed FROM player_housing WHERE user_id = ?", (user_id,)
    )
    row = await cursor.fetchone()
    return row['expansions_installed'] if row else 0


async def increment_housing_expansions(user_id: int):
    conn = await get_db()
    await conn.execute(
        "UPDATE player_housing SET expansions_installed = expansions_installed + 1 WHERE user_id = ?",
        (user_id,)
    )
    await conn.commit()


async def set_housing_slot(user_id: int, slot_index: int, expansion_type: str = None,
                           expansion_level: int = 1, plant_data: dict = None,
                           embedded: bool = False):
    conn = await get_db()
    if not expansion_type:
        await conn.execute(
            "DELETE FROM housing_slots WHERE user_id = ? AND slot_index = ?",
            (user_id, slot_index)
        )
    else:
        pd = json.dumps(plant_data or {}, ensure_ascii=False)
        await conn.execute(
            "INSERT INTO housing_slots (user_id, slot_index, expansion_type, expansion_level, plant_data, embedded) "
            "VALUES (?, ?, ?, ?, ?, ?) "
            "ON CONFLICT(user_id, slot_index) DO UPDATE SET "
            "expansion_type = excluded.expansion_type, expansion_level = excluded.expansion_level, "
            "plant_data = excluded.plant_data, embedded = excluded.embedded",
            (user_id, slot_index, expansion_type, expansion_level, pd, 1 if embedded else 0)
        )
    await conn.commit()


# ---------- Достижения (ачивки) ----------
# ТЗ владельца (2026-10-08, документ в PLAN.md). Каждая ачивка = 4 уровня
# (строки `awards`), прогресс ведётся в `user_achievements`. Пороговые бонусы
# уровней: числа ниже — стартовые значения (в ТЗ заданы точно только наценки
# торговца), их можно точечно менять в DEF, ensure_achievements() пересинхронизи-
# рованная описания и бонусы на старте бота.

BONUS_BONUS_LABELS = {
    "snow_ap": "ОД с удачного попадания снежком",
    "snow_acc": "точность снежков, п.п.",
    "heal_pct": "к лечению",
    "craft_ap_pct": "скидка ОД крафта",
    "ap_bonus": "к восстановлению ОД",
    "loot_pct": "к шансу добычи",
    "dmg_forest": "к урону по лесным существам",
    "rarity_pct": "к шансу редких находок",
    "dmg_dungeon": "к урону в подземельях",
    "bonus_dodge": "к уклонению",
    "bonus_fishing": "к шансу рыбалки",
    "poison_res_pct": "к сопротивлению яду",
    "markup_pct": "к наценке рынка",
    "market_slots": "к слотам рынка",
    "ticket_pct": "скидка на читательский билет",
    "regen_hp": "постоянная регенерация HP",
    "super_rare": "доступ к супер-редкой рыбе",
    "logging_pct": "% к шансу рубки деревьев",
    "logging_ap": "ОД на рубку дерева",
    "mining_ap": "ОД на удар киркой",
    "bonus_shop_discount": "скидка в магазине, %",
}


def describe_achievement_bonus(bonus: dict) -> str:
    """Человекочитаемое описание бонусов уровня ачивки для экранов."""
    parts = []
    for key, val in (bonus or {}).items():
        label = BONUS_BONUS_LABELS.get(key)
        if not label:
            continue
        if key in ("super_rare", "regen_hp") and val == 1:
            parts.append(label)
        else:
            parts.append(f"+{val} {label}")
    return ", ".join(parts) if parts else ""


ACHIEVEMENTS_DEF = {
    "snowball": {
        "title": "Снежки", "emoji": "❄️", "metric": "удачных попаданий",
        "levels": [
            {"level": 1, "threshold": 10, "name": "Снежный хулиган",
             "bonus": {"snow_ap": 1, "snow_acc": 3}},
            {"level": 2, "threshold": 25, "name": "Морозный проказник",
             "bonus": {"snow_ap": 2, "snow_acc": 6}},
            {"level": 3, "threshold": 50, "name": "Ледяной снайпер",
             "bonus": {"snow_ap": 3, "snow_acc": 9}},
            {"level": 4, "threshold": 100, "name": "Северный каратель",
             "bonus": {"snow_ap": 4, "snow_acc": 12}},
        ],
    },
    "cooking": {
        "title": "Готовка", "emoji": "🍳", "metric": "приготовлено блюд",
        "levels": [
            {"level": 1, "threshold": 10, "name": "Соль белая смерть",
             "bonus": {"heal_pct": 3}},
            {"level": 2, "threshold": 50, "name": "Главное вовремя перевернуть",
             "bonus": {"heal_pct": 6}},
            {"level": 3, "threshold": 200, "name": "Горячее сырым не бывает",
             "bonus": {"heal_pct": 10}},
            {"level": 4, "threshold": 500, "name": "Друг Фьерна",
             "bonus": {"heal_pct": 15}},
        ],
    },
    "craft": {
        "title": "Крафт", "emoji": "🔨", "metric": "создано вещей",
        "levels": [
            {"level": 1, "threshold": 5, "name": "Я у мамы инженер",
             "bonus": {"craft_ap_pct": 5}},
            {"level": 2, "threshold": 25, "name": "Кулибин",
             "bonus": {"craft_ap_pct": 10}},
            {"level": 3, "threshold": 100, "name": "Левша",
             "bonus": {"craft_ap_pct": 15}},
            {"level": 4, "threshold": 300, "name": "Подмастерье Хрофта",
             "bonus": {"craft_ap_pct": 20}},
        ],
    },
    "books": {
        "title": "Библиотека", "emoji": "📚", "metric": "изучено книг",
        "levels": [
            {"level": 1, "threshold": 3, "name": "Трёхкнижник", "bonus": {}},
            {"level": 2, "threshold": 10, "name": "Увлечённый", "bonus": {}},
            {"level": 3, "threshold": 25, "name": "Буквоед", "bonus": {}},
            {"level": 4, "threshold": 50, "name": "Библиарий Тиды", "bonus": {}},
        ],
    },
    "mining": {
        "title": "Шахты", "emoji": "⛏️", "metric": "добыто руды",
        "levels": [
            {"level": 1, "threshold": 10, "name": "Осколок",
             "bonus": {}},
            {"level": 2, "threshold": 50, "name": "Старатель",
             "bonus": {"mining_ap": -1}},
            {"level": 3, "threshold": 150, "name": "Армадило",
             "bonus": {"mining_ap": -2}},
            {"level": 4, "threshold": 400, "name": "Глашатай Скади",
             "bonus": {"mining_ap": -3}},
        ],
    },
    "logging": {
        "title": "Лесозаготовка", "emoji": "🪓", "metric": "срублено деревьев",
        "levels": [
            {"level": 1, "threshold": 10, "name": "Обух",
             "bonus": {"logging_pct": 2}},
            {"level": 2, "threshold": 50, "name": "Колун",
             "bonus": {"logging_pct": 4, "logging_ap": -1}},
            {"level": 3, "threshold": 200, "name": "Мастер Лесоруб",
             "bonus": {"logging_pct": 7, "logging_ap": -2}},
            {"level": 4, "threshold": 500, "name": "Хозяин Леса",
             "bonus": {"logging_pct": 10, "logging_ap": -3}},
        ],
    },
    "writer": {
        "title": "Стена", "emoji": "✍️", "metric": "постов на стене",
        "levels": [
            {"level": 1, "threshold": 10, "name": "Словоплёт", "bonus": {}},
            {"level": 2, "threshold": 40, "name": "Графоман", "bonus": {}},
            {"level": 3, "threshold": 100, "name": "Чернильная душа", "bonus": {}},
            {"level": 4, "threshold": 300, "name": "Родственник К. Л. М.",
             "bonus": {"ticket_pct": 50}},
        ],
    },
    "trader": {
        "title": "Рынок", "emoji": "🏪", "metric": "выставлено и куплено товаров",
        "levels": [
            {"level": 1, "threshold": 10, "name": "Челнок",
             "bonus": {"markup_pct": 2, "market_slots": 0}},
            {"level": 2, "threshold": 25, "name": "Лавочник",
             "bonus": {"markup_pct": 4, "market_slots": 0}},
            {"level": 3, "threshold": 50, "name": "Купец",
             "bonus": {"markup_pct": 6, "market_slots": 1}},
            {"level": 4, "threshold": 150, "name": "Весы Лагума",
             "bonus": {"markup_pct": 11, "market_slots": 2}},
        ],
    },
    "fountain": {
        "title": "Фонтан", "emoji": "⛲", "metric": "использований фонтана",
        "levels": [
            {"level": 1, "threshold": 10, "name": "Вся эта жизнь",
             "bonus": {"ap_bonus": 1}},
            {"level": 2, "threshold": 30, "name": "Это не ложка…",
             "bonus": {"ap_bonus": 2}},
            {"level": 3, "threshold": 60, "name": "Взгляд внутрь",
             "bonus": {"ap_bonus": 3}},
            {"level": 4, "threshold": 240, "name": "42",
             "bonus": {"ap_bonus": 4}},
        ],
    },
    "hunter": {
        "title": "Охота", "emoji": "🐗", "metric": "добыто лесных зверей",
        "levels": [
            {"level": 1, "threshold": 10, "name": "Глупец",
             "bonus": {"loot_pct": 3}},
            {"level": 2, "threshold": 30, "name": "Смельчак",
             "bonus": {"loot_pct": 6}},
            {"level": 3, "threshold": 50, "name": "Храбрец",
             "bonus": {"loot_pct": 10}},
            {"level": 4, "threshold": 150, "name": "Зверь Севера",
             "bonus": {"loot_pct": 15, "dmg_forest": 10}},
        ],
    },
    "mushrooms": {
        "title": "Грибы", "emoji": "🍄", "metric": "грибов собрано",
        "levels": [
            {"level": 1, "threshold": 25, "name": "Любопытный",
             "bonus": {"rarity_pct": 2}},
            {"level": 2, "threshold": 75, "name": "Грибник",
             "bonus": {"rarity_pct": 4}},
            {"level": 3, "threshold": 300, "name": "Тихий охотник",
             "bonus": {"rarity_pct": 7}},
            {"level": 4, "threshold": 600, "name": "Лесник Хельды",
             "bonus": {"rarity_pct": 10}},
        ],
    },
    "berries": {
        "title": "Собиратель ягод", "emoji": "🫐", "metric": "горстей ягод собрано",
        "levels": [
            {"level": 1, "threshold": 10, "name": "Уже не цветочки",
             "bonus": {"rarity_pct": 2}},
            {"level": 2, "threshold": 60, "name": "Для здоровья глазок",
             "bonus": {"rarity_pct": 2}},
            {"level": 3, "threshold": 240, "name": "Варенья наварю!",
             "bonus": {"rarity_pct": 4}},
            {"level": 4, "threshold": 600, "name": "Повелитель Ягод!",
             "bonus": {"rarity_pct": 8}},
        ],
    },
    "monsters": {
        "title": "Монстры", "emoji": "👹",
        "metric": "повержено чудовищ (подземелья и шахты)",
        "levels": [
            {"level": 1, "threshold": 15, "name": "Претендент",
             "bonus": {"dmg_dungeon": 3}},
            {"level": 2, "threshold": 50, "name": "Ретиарий",
             "bonus": {"dmg_dungeon": 6}},
            {"level": 3, "threshold": 120, "name": "Мимик",
             "bonus": {"dmg_dungeon": 10}},
            {"level": 4, "threshold": 300, "name": "Монстр",
             "bonus": {"dmg_dungeon": 15, "bonus_dodge": 2}},
        ],
    },
    "fishing": {
        "title": "Рыбалка", "emoji": "🎣", "metric": "рыбы поймано",
        "levels": [
            {"level": 1, "threshold": 15, "name": "Новичок",
             "bonus": {"bonus_fishing": 3, "rarity_pct": 2}},
            {"level": 2, "threshold": 40, "name": "Любитель",
             "bonus": {"bonus_fishing": 6, "rarity_pct": 4}},
            {"level": 3, "threshold": 100, "name": "Бывалый",
             "bonus": {"bonus_fishing": 10, "rarity_pct": 7}},
            {"level": 4, "threshold": 300, "name": "Друг Инъёрда",
             "bonus": {"bonus_fishing": 15, "rarity_pct": 10, "super_rare": 1}},
        ],
    },
    "raider": {
        "title": "Глубины", "emoji": "🏚️",
        "metric": "побеждено финальных боссов подземелий",
        "levels": [
            {"level": 1, "threshold": 10, "name": "Разведчик",
             "bonus": {"dmg_dungeon": 3}},
            {"level": 2, "threshold": 25, "name": "Сталкер",
             "bonus": {"dmg_dungeon": 6}},
            {"level": 3, "threshold": 60, "name": "Тень",
             "bonus": {"dmg_dungeon": 10}},
            {"level": 4, "threshold": 120, "name": "Хранитель подземелий",
             "bonus": {"dmg_dungeon": 15}},
        ],
    },
    "money": {
        "title": "Золото", "emoji": "💰",
        "metric": "средств на счету (единовременный максимум)",
        "levels": [
            {"level": 1, "threshold": 500, "name": "Копилка", "bonus": {}},
            {"level": 2, "threshold": 5000, "name": "Сундук", "bonus": {}},
            {"level": 3, "threshold": 20000, "name": "Сын дракона", "bonus": {}},
            {"level": 4, "threshold": 50000, "name": "Золотой запас Севера", "bonus": {}},
        ],
    },
    "reports": {
        "title": "НИИ", "emoji": "📋", "metric": "рассмотрено обращений в НИИ",
        "levels": [
            {"level": 1, "threshold": 1, "name": "Внимательный",
             "bonus": {}, "reward_nm": 20},
            {"level": 2, "threshold": 10, "name": "Испытатель",
             "bonus": {}, "reward_nm": 200},
             {"level": 3, "threshold": 30, "name": "Наладчик",
              "bonus": {}, "reward_nm": 500},
             {"level": 4, "threshold": 60, "name": "Глас Хрофта",
              "bonus": {}, "reward_nm": 0,
              "reward_item": "Рецепт высшего качества"},
        ],
    },
    "duels": {
        "title": "Дуэли", "emoji": "⚔️", "metric": "побед в дуэлях",
        "levels": [
            {"level": 1, "threshold": 1, "name": "Вызов",
             "bonus": {"bonus_dodge": 1}},
            {"level": 2, "threshold": 7, "name": "Клинок",
             "bonus": {"bonus_dodge": 2}},
            {"level": 3, "threshold": 30, "name": "Мастер клинка",
             "bonus": {"bonus_dodge": 3}},
            {"level": 4, "threshold": 100, "name": "Клык Волка",
             "bonus": {"bonus_dodge": 3}},
        ],
    },
    "elixir": {
        "title": "Эликсиры", "emoji": "🧪", "metric": "применений эликсира",
        "levels": [
            {"level": 1, "threshold": 5, "name": "Живая вода",
             "bonus": {"heal_pct": 5}},
            {"level": 2, "threshold": 20, "name": "Здравница",
             "bonus": {"heal_pct": 10}},
            {"level": 3, "threshold": 70, "name": "Неуязвимый",
             "bonus": {"heal_pct": 15}},
            {"level": 4, "threshold": 200, "name": "Дар Инъёрда",
             "bonus": {"regen_hp": 1}},
        ],
    },
    "antidote": {
        "title": "Антидоты", "emoji": "🛡️", "metric": "применений антидота",
        "levels": [
            {"level": 1, "threshold": 5, "name": "Заветы Митридата",
             "bonus": {"poison_res_pct": 10}},
            {"level": 2, "threshold": 25, "name": "Чистый",
             "bonus": {"poison_res_pct": 20}},
            {"level": 3, "threshold": 60, "name": "Адаптированный",
             "bonus": {"poison_res_pct": 30}},
            {"level": 4, "threshold": 200, "name": "Щит Хельды",
             "bonus": {"poison_res_pct": 40}},
        ],
    },
    "fire_fisher": {
        "title": "Праздничная рыбалка", "emoji": "🪣",
        "metric": "видов праздничной рыбы поймано (осетр, душа, карп)",
        "levels": [
            {"level": 1, "threshold": int(getattr(config, "FIRE_FISHER_THRESHOLD", 3) or 3),
             "name": "Рыбак древних", "bonus": {},
             "reward_nm": int(getattr(config, "FIRE_FISHER_REWARD_NM", 150) or 150),
             "reward_recipe": getattr(config, "FIRE_PREDKI_NAME", "Предания предков")},
        ],
    },
    "fire_cook": {
        "title": "Повар Круговорота", "emoji": "🍳",
        "metric": "праздничных блюд сделано: оба пирога и леденец (каждого вида)",
        "levels": [
            {"level": 1, "threshold": 3, "name": "Повар Круговорота", "bonus": {},
             "reward_nm": 0},
        ],
    },
    "fire_keeper": {
        "title": "Круговорот", "emoji": "🪔",
        "metric": "собраны все 7 знаков почитания предков (экип, семя, рецепты)",
        "levels": [
            {"level": 1, "threshold": 1, "name": "Чтящий Предков", "bonus": {},
             "reward_nm": 0,
             "reward_item": getattr(config, "FIRE_LANTERN_NAME", "Лампа Круговорота")},
        ],
    },
    # Редкая ачивка: выдаётся ретро по журналу «Использовал «Мука»» (ensure_gandalf_achievement).
    "gandalf": {
        "title": "Теперь Я Гендальф Белый!", "emoji": "🧙",
        "metric": "использований «Мука»",
        "levels": [
            {"level": 1, "threshold": 1, "name": "Теперь Я Гендальф Белый!",
             "bonus": {"bonus_shop_discount": GANDALF_AWARD_DISCOUNT_PCT}},
        ],
    },
}


async def ensure_achievements():
    """Идемпотентно засевает награды-уровни достижений и синхронизирует их.

    Строки awards для ачивок живут единым списком с обычными наградами: выдача
    уровня идёт через grant_award(), ревока — через revoke_award(), так что
    «Список наград пилота» и бонусы медалей работают как для ручных наград.
    """
    conn = await get_db()
    for akey, spec in ACHIEVEMENTS_DEF.items():
        for lvl in spec["levels"]:
            bonus = dict(lvl.get("bonus", {}))
            bonus_cols = {}
            for col in ("bonus_dodge", "bonus_fishing", "bonus_shop_discount"):
                if col in bonus:
                    bonus_cols[col] = bonus.pop(col)
            desc = (f"{spec['metric']} — {lvl['threshold']}. Уровень {lvl['level']}."
                    + (f" Бонус: {describe_achievement_bonus(lvl.get('bonus', {}))}." if lvl.get("bonus") else ""))
            if lvl.get("reward_item"):
                desc += f" Награда: предмет «{lvl['reward_item']}»."
            if lvl.get("reward_recipe"):
                desc += f" Награда: рецепт «{lvl['reward_recipe']}»."
            await create_award(
                name=lvl["name"],
                description=desc,
                emoji=spec["emoji"],
                created_by=None,
                reward_nm=lvl.get("reward_nm", 0),
                **bonus_cols,
            )
            row = await (await conn.execute(
                "SELECT id FROM awards WHERE name = ?", (lvl["name"],))).fetchone()
            if row:
                sql = ("UPDATE awards SET achievement_key = ?, achievement_level = ?, "
                       "bonus_json = ?, description = ?")
                params = [akey, lvl["level"], json.dumps(bonus, ensure_ascii=False), desc]
                if bonus_cols:
                    sql += ", " + ", ".join(f"{k} = ?" for k in bonus_cols)
                    params += [bonus_cols[k] for k in bonus_cols]
                sql += " WHERE id = ?"
                params.append(row["id"])
                await conn.execute(sql, params)
    await conn.commit()


async def _achievement_level_progress(conn, user_id: int, akey: str):
    cursor = await conn.execute(
        "SELECT level, progress FROM user_achievements WHERE user_id = ? AND akey = ?",
        (user_id, akey))
    row = await cursor.fetchone()
    return (row["level"], row["progress"]) if row else (0, 0)


async def _apply_achievement_threshold(conn, user_id: int, akey: str,
                                       spec: dict, level: int, progress: int):
    """Повышает уровень ачивки по прогрессу: ревока прошлого уровня и выдача нового."""
    target = None
    for lvl in spec["levels"]:
        if progress >= lvl["threshold"]:
            target = lvl
        else:
            break
    if not target or target["level"] == level:
        return None, None, None
    prev_name = None
    if level:
        prev = await (await conn.execute(
            "SELECT id, name FROM awards WHERE achievement_key = ? AND achievement_level = ?",
            (akey, level))).fetchone()
        if prev:
            prev_name = prev["name"]
            ua = await (await conn.execute(
                "SELECT id FROM user_awards WHERE user_id = ? AND award_id = ?",
                (user_id, prev["id"]))).fetchone()
            if ua:
                await revoke_award(ua["id"])
    await conn.execute(
        "UPDATE user_achievements SET level = ?, updated_at = datetime('now') "
        "WHERE user_id = ? AND akey = ?",
        (target["level"], user_id, akey))
    await conn.commit()
    award = await (await conn.execute(
        "SELECT id FROM awards WHERE achievement_key = ? AND achievement_level = ?",
        (akey, target["level"]))).fetchone()
    if award:
        await grant_award(user_id, award["id"], granted_by=0, comment="Достижение")
    # Редкий предмет за уровень ачивки (владелец создаёт его сам): ищем по
    # имени и кладём в инвентарь. Пока предмет не создан — тихо пропускаем.
    reward_item_name = target.get("reward_item")
    if reward_item_name:
        item_row = await (await conn.execute(
            "SELECT id FROM items WHERE name = ?", (reward_item_name,))).fetchone()
        if item_row:
            await add_inventory_item(user_id, item_row["id"], 1)
    # Рецепт за уровень ачивки (например, «Предания предков» за все три рыбы).
    reward_recipe_name = target.get("reward_recipe")
    if reward_recipe_name:
        recipe_row = await (await conn.execute(
            "SELECT id FROM recipes WHERE name = ?", (reward_recipe_name,))).fetchone()
        if recipe_row:
            await conn.execute(
                "INSERT OR IGNORE INTO user_recipes (user_id, recipe_id) VALUES (?, ?)",
                (user_id, recipe_row["id"]))
            await conn.commit()
    return target["level"], target["name"], prev_name


async def bump_achievement(user_id: int, akey: str, delta: int = 1):
    """Прибавить delta к прогрессу достижения; при прохождении порога выдаёт уровень.

    Возвращает (новый_уровень, название_нового_уровня, название_отобранного)
    или (None, None, None), если уровень не сменился. Игровые точки просто
    вызывают эту функцию после успешного события.
    """
    spec = ACHIEVEMENTS_DEF.get(akey)
    if not spec or delta <= 0:
        return None, None, None
    conn = await get_db()
    await conn.execute(
        "INSERT INTO user_achievements (user_id, akey, level, progress, updated_at) "
        "VALUES (?, ?, 0, ?, datetime('now')) "
        "ON CONFLICT(user_id, akey) DO UPDATE SET "
        "progress = progress + ?, updated_at = datetime('now')",
        (user_id, akey, delta, delta))
    await conn.commit()
    level, progress = await _achievement_level_progress(conn, user_id, akey)
    return await _apply_achievement_threshold(conn, user_id, akey, spec, level, progress)


async def set_achievement_progress(user_id: int, akey: str, value: int):
    """Установить прогресс с сохранением максимума (вверх от текущего).

    Нужен для «единовременных» ачивок вроде money — текущий баланс приходит
    вниз при тратах, но прогресс никогда не уменьшается.
    """
    spec = ACHIEVEMENTS_DEF.get(akey)
    if not spec or value <= 0:
        return None, None, None
    conn = await get_db()
    await conn.execute(
        "INSERT INTO user_achievements (user_id, akey, level, progress, updated_at) "
        "VALUES (?, ?, 0, ?, datetime('now')) "
        "ON CONFLICT(user_id, akey) DO UPDATE SET "
        "progress = MAX(progress, ?), updated_at = datetime('now')",
        (user_id, akey, value, value))
    await conn.commit()
    level, progress = await _achievement_level_progress(conn, user_id, akey)
    return await _apply_achievement_threshold(conn, user_id, akey, spec, level, progress)


async def get_achievement_progress(user_id: int, akey: str):
    """(level, progress) для конкретной ачивки (0, 0), если ещё не начата."""
    conn = await get_db()
    return await _achievement_level_progress(conn, user_id, akey)


async def get_achievement_level(user_id: int, akey: str) -> int:
    level, _ = await get_achievement_progress(user_id, akey)
    return level


async def get_achievement_bonus(user_id: int, akey: str, key: str) -> int:
    """Точечный бонус текущего уровня ачивки (0, если уровень не открыт)."""
    level, _ = await get_achievement_progress(user_id, akey)
    if level <= 0:
        return 0
    spec = ACHIEVEMENTS_DEF.get(akey)
    if not spec:
        return 0
    for lvl in spec["levels"]:
        if lvl["level"] == level:
            return int(lvl.get("bonus", {}).get(key, 0) or 0)
    return 0


async def grant_active_buff(user_id: int, cycle_day: str) -> bool:
    """Если за отчётные сутки cycle_day набрано ACTIVE_PILOT_MIN_TROOPS очков, баф
    «Активный пилот» выдаётся на следующие игровые сутки (с 10:00 до 10:00 МСК)."""
    if not cycle_day:
        return False
    total = await report_day_credited_total(user_id, day=cycle_day)
    if int(total or 0) < config.ACTIVE_PILOT_MIN_TROOPS:
        return False
    nxt = (datetime.strptime(cycle_day, "%Y-%m-%d") + timedelta(days=1)).strftime("%Y-%m-%d")
    conn = await get_db()
    await conn.execute("UPDATE users SET active_buff_day = ? WHERE user_id = ?", (nxt, user_id))
    await conn.commit()
    return True


async def is_active_pilot(user_id: int) -> bool:
    """Баф «Активный пилот» действует сейчас: выдан на текущие игровые сутки."""
    conn = await get_db()
    cur = await conn.execute("SELECT active_buff_day FROM users WHERE user_id = ?", (user_id,))
    row = await cur.fetchone()
    return bool(row) and row['active_buff_day'] == today_report_day()


async def buff_pending_tomorrow(user_id: int) -> bool:
    """Условие уже выполнено сегодня — баф будет на следующие сутки."""
    total = await report_day_credited_total(user_id)
    return int(total or 0) >= config.ACTIVE_PILOT_MIN_TROOPS


async def active_pilot_discount(user_id: int) -> int:
    return config.ACTIVE_PILOT_AP_DISCOUNT if await is_active_pilot(user_id) else 0


async def ap_cost_active(user_id: int, base: int) -> int:
    """Цена активности для конкретного пилота: база − баф «Активный пилот», минимум 1 ОД.
    Для тех, у кого бафа нет, цена остаётся базовой."""
    base = int(base)
    if base <= 0:
        return base
    return max(1, base - await active_pilot_discount(user_id))


async def ice_coat_ap_extra(user_id: int) -> int:
    """Надбавка ОД к ресурсным активностям от «ледяного покрова» (0, если состояния нет)."""
    states = await _refresh_user_states(user_id)
    return config.ICE_COAT_RESOURCE_AP if "ледяной покров" in states else 0


async def resource_ap_cost(user_id: int, base: int) -> int:
    """Цена ресурсной активности (рыбалка, сбор в лесу): ap_cost_active + надбавка «ледяного покрова»."""
    return await ap_cost_active(user_id, base) + await ice_coat_ap_extra(user_id)


async def arm_hurt_left(user_id: int) -> int:
    """Сколько попыток рубки/руды ещё идут с надбавкой после ушиба руки."""
    conn = await get_db()
    cur = await conn.execute("SELECT arm_hurt_left FROM users WHERE user_id = ?", (user_id,))
    row = await cur.fetchone()
    return int(row['arm_hurt_left'] or 0) if row else 0


async def set_arm_hurt(user_id: int, attempts: int):
    conn = await get_db()
    await conn.execute("UPDATE users SET arm_hurt_left = ? WHERE user_id = ?",
                       (max(0, int(attempts)), user_id))
    await conn.commit()


async def consume_arm_hurt(user_id: int):
    """Одна попытка рубки/руды состоялась — счётчик ушиба уменьшается."""
    conn = await get_db()
    await conn.execute(
        "UPDATE users SET arm_hurt_left = arm_hurt_left - 1 "
        "WHERE user_id = ? AND COALESCE(arm_hurt_left, 0) > 0", (user_id,))
    await conn.commit()


async def gather_ap_cost(user_id: int, activity: str, base: int) -> int:
    """Стоимость попытки рубки/руды: базовая − бонус достижения (*_ap) − баф «Активный пилот»
    + надбавка после ушиба руки (ARM_HURT_AP, пока счётчик не выйдет).

    Бонусы складываются. Минимум 1 ОД. Бонус достижения зависит только от текущего
    уровня, поэтому при повышении уровня старый бонус не копится.
    """
    bonus = await get_achievement_bonus(user_id, activity, f"{activity}_ap")
    discount = await active_pilot_discount(user_id)
    hurt = config.ARM_HURT_AP if await arm_hurt_left(user_id) > 0 else 0
    if activity == "mining" and await _has_pickaxe2(user_id):
        discount += 1
    if activity == "logging" and await gather_buff_left(user_id) > 0:
        discount += config.ARTEL_SOUP_AP_BONUS
    if activity == "logging" and await _has_axe_master(user_id):
        discount += config.AXE_MASTER_AP_BONUS
    ice = await ice_coat_ap_extra(user_id) if activity in ("logging", "mining") else 0
    return max(1, int(base) + int(bonus) - discount + hurt) + ice


async def gather_buff_left(user_id: int) -> int:
    """Сколько попыток рубки деревьев ещё идут с баффом похлёбки."""
    conn = await get_db()
    cur = await conn.execute("SELECT gather_buff_left FROM users WHERE user_id = ?", (user_id,))
    row = await cur.fetchone()
    return int(row['gather_buff_left'] or 0) if row else 0


async def consume_gather_buff(user_id: int):
    """Одна попытка рубки деревьев состоялась — счётчик баффа похлёбки уменьшается."""
    conn = await get_db()
    await conn.execute(
        "UPDATE users SET gather_buff_left = gather_buff_left - 1 "
        "WHERE user_id = ? AND COALESCE(gather_buff_left, 0) > 0", (user_id,))
    await conn.commit()


async def _has_axe_master(user_id: int) -> bool:
    """Есть ли у пилота «Топор Мастера Лесоруба» (даёт −1 ОД на рубку деревьев)."""
    item = await get_item_by_name(config.AXE_MASTER_NAME)
    if not item:
        return False
    inv = await get_inventory_item(user_id, item['id'])
    return bool(inv and inv['quantity'] >= 1)


async def _has_pickaxe2(user_id: int) -> bool:
    """Есть ли у пилота кирка второго ранга (даёт −1 ОД на руду)."""
    item = await get_item_by_name(config.MINE_PICKAXE2_NAME)
    if not item:
        return False
    inv = await get_inventory_item(user_id, item['id'])
    return bool(inv and inv['quantity'] >= 1)


async def get_user_achievements(user_id: int) -> list:
    """Данные для экрана «Достижения»: показываем только достижения, которые есть у пилота."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT akey, level, progress FROM user_achievements WHERE user_id = ?",
        (user_id,))
    rows = {r["akey"]: r for r in await cursor.fetchall()}
    result = []
    for akey, spec in ACHIEVEMENTS_DEF.items():
        r = rows.get(akey)
        if not r:
            continue
        result.append({
            "akey": akey,
            "title": spec["title"],
            "emoji": spec["emoji"],
            "metric": spec["metric"],
            "levels": spec["levels"],
            "level": r["level"],
            "progress": r["progress"],
        })
    return result


# ---------- Рецепты ----------

RECIPES_DEF = [
    {"name": "Сварить яд", "desc": "Мутное зелье из ядовитых лесных грибов: основа для улучшения оружия кузнецом.",
     "result": "Бутылочка с ядом", "qty": 1, "exp": "kitchen", "lvl": 2,
     "ingredients": [("Бутылка чистой воды", 1), ("Ядовитый грибной порошок", 3), ("Ядовитая грибная эссенция", 1), ("Пак дров", 1)], "ap": 10, "time": 30, "rarity": 2},
    {"name": "Комбинированная наживка", "desc": "Собирается на верстаке. +30% к шансу улова.",
     "result": "Комбинированная наживка", "qty": 1, "exp": "workbench", "lvl": 1,
     "ingredients": [("Лапка паука", 1), ("Черви", 1)], "ap": 5, "time": 20, "rarity": 1},
    {"name": "Пара сапог", "desc": "Сборка обуви на верстаке: два старых сапога со дна, "
     "паутина паука, клей и набор игл. Броня ног: 2.",
     "result": "Пара сапог", "qty": 1, "exp": "workbench", "lvl": 1,
     "ingredients": [("Старый сапог", 2), ("Паутина паука", 1), ("Клей", 1), ("Набор игл", 1)],
     "ap": 6, "time": 45, "rarity": 2},
    {"name": config.VILY_UPG_NAME,
     "desc": "Вилы, заточенные и гравированные на верстаке: +1 к удару, кровотечение сильнее.",
     "result": config.VILY_UPG_NAME, "qty": 1, "exp": "workbench", "lvl": 1,
     "ingredients": [(config.FIRE_KEYS_NAME, 1), ("Жильный кварц", 1), ("Бутылка чистой воды", 1),
                     ("Уголь", 1), ("Доска", 1), (config.ENGRAVE_TOOL_NAME, 1)],
     "ap": 8, "time": 60, "rarity": 3},
    {"name": "Малая настойка здоровья", "desc": "Восстанавливает 20 HP в бою подземелья.",
     "result": "Малая настойка здоровья", "qty": 1, "exp": "kitchen", "lvl": 2,
     "ingredients": [("Бутылка чистой воды", 1), ("Осколок кристалла", 1), ("Пак дров", 1)], "ap": 10, "time": 30, "rarity": 1},
    {"name": "Энергетик", "desc": "+50 ОД при использовании.",
     "result": "Энергетик", "qty": 1, "exp": "kitchen", "lvl": 3,
     "ingredients": [("Бутылка чистой воды", 1), ("Кусочек водорослей", 4), ("Пак дров", 1)], "ap": 15, "time": 45, "rarity": 1},
    {"name": "Улучшенная настойка здоровья", "desc": "Восстанавливает 50 HP в бою подземелья. Редкий рецепт.",
     "result": "Улучшенная настойка здоровья", "qty": 1, "exp": "kitchen", "lvl": 3,
     "ingredients": [("Яблоко", 1), ("Бутылка чистой воды", 1), ("Осколок кристалла", 1), ("Кусочек водорослей", 2), ("Пак дров", 1)],
     "ap": 20, "time": 60, "rarity": 3},
    {"name": "Рыбный пирог", "desc": "Праздничный пирог из пяти карасей, сига и муксуна: "
     "+80 HP в бою подземелья и регенерация 60% от лечения следующие 3 хода. Срок годности 10 дней.",
     "result": "Рыбный пирог", "qty": 1, "exp": "kitchen", "lvl": 2,
     "ingredients": [("Карась", 5), ("Сиг", 1), ("Муксун", 1), ("Соль", 1), ("Мука", 1), ("Пак дров", 1)],
     "ap": 8, "time": 40, "rarity": 3},
    # Базовые блюда из расходников переработки (решение владельца 2026-12-09): соль, пак дров,
    # мука (рыба) и расходник. Лечение, цена и ОД — в COOKED_BASE_DISHES (единый источник).
    {"name": "Жареные рыбные ломтики", "desc": "Жареные рыбные ломтики: базовое блюдо из рыбных ломтиков.",
     "result": "Жареные рыбные ломтики", "qty": 1, "exp": "kitchen", "lvl": 1,
     "ingredients": [("Соль", 1), ("Пак дров", 1), ("Мука", 1), ("Рыбные ломтики", 4)], "ap": 5, "time": 10, "rarity": 1},
    {"name": "Рыбный стейк", "desc": "Рыбный стейк из рыбного филе.",
     "result": "Рыбный стейк", "qty": 1, "exp": "kitchen", "lvl": 1,
     "ingredients": [("Соль", 1), ("Пак дров", 1), ("Мука", 1), ("Рыбное филе", 1)], "ap": 8, "time": 20, "rarity": 2},
    {"name": "Изысканный рыбный стейк", "desc": "Изысканный рыбный стейк из изысканного рыбного филе.",
     "result": "Изысканный рыбный стейк", "qty": 1, "exp": "kitchen", "lvl": 1,
     "ingredients": [("Соль", 1), ("Пак дров", 1), ("Мука", 1), ("Изысканное рыбное филе", 1)], "ap": 10, "time": 30, "rarity": 3},
    {"name": "Жареные мясные ломтики", "desc": "Жареные мясные ломтики: базовое блюдо из мясных ломтиков.",
     "result": "Жареные мясные ломтики", "qty": 1, "exp": "kitchen", "lvl": 1,
     "ingredients": [("Соль", 1), ("Пак дров", 1), ("Мясные ломтики", 3)], "ap": 5, "time": 10, "rarity": 1},
    {"name": "Мясной стейк", "desc": "Мясной стейк из мясного филе.",
     "result": "Мясной стейк", "qty": 1, "exp": "kitchen", "lvl": 1,
     "ingredients": [("Соль", 1), ("Пак дров", 1), ("Мясное филе", 1)], "ap": 8, "time": 20, "rarity": 2},
    {"name": "Изысканный мясной стейк", "desc": "Изысканный мясной стейк из изысканного мясного филе.",
     "result": "Изысканный мясной стейк", "qty": 1, "exp": "kitchen", "lvl": 1,
     "ingredients": [("Соль", 1), ("Пак дров", 1), ("Изысканное мясное филе", 1)], "ap": 10, "time": 30, "rarity": 3},
    # Блюда из грибных расходников (решение владельца 2026-12-09): соль, пак дров, мука и расходник.
    {"name": "Обычное рагу из грибов", "desc": "Рагу из грибных кубиков: базовое блюдо из грибов.",
     "result": "Обычное рагу из грибов", "qty": 1, "exp": "kitchen", "lvl": 1,
     "ingredients": [("Мука", 1), ("Соль", 1), ("Пак дров", 1), ("Грибные кубики", 4)], "ap": 5, "time": 10, "rarity": 1},
    {"name": "Грибное жаркое", "desc": "Жаркое из грибных долек.",
     "result": "Грибное жаркое", "qty": 1, "exp": "kitchen", "lvl": 1,
     "ingredients": [("Грибные дольки", 1), ("Мука", 1), ("Соль", 1), ("Пак дров", 1)], "ap": 8, "time": 20, "rarity": 2},
    {"name": "Грибное карпачо", "desc": "Карпачо из изысканных грибных слайсов.",
     "result": "Грибное карпачо", "qty": 1, "exp": "kitchen", "lvl": 1,
     "ingredients": [("Изысканные грибные слайсы", 1), ("Соль", 1), ("Мука", 1), ("Пак дров", 1)], "ap": 10, "time": 30, "rarity": 3},
    # Награда мастеров артели (v0.48.9): рецепт выдаётся за задание, в магазине не продаётся.
    {"name": "Грибная похлёбка", "desc": "Похлёбка на всю артель из грибных кубиков, воды и соли. "
     "Съеденная даёт −2 ОД на рубку деревьев на 10 попыток.",
     "result": "Грибная похлёбка", "qty": 1, "exp": "kitchen", "lvl": 1,
     "ingredients": [("Грибные кубики", 20), ("Бутылка чистой воды", 3), ("Соль", 1)],
     "ap": 5, "time": 30, "rarity": 2},
]

# Рецепты, которые выдаются наградой и в магазине не продаются (свиток не создаётся).
RECIPE_REWARD_ONLY = ("Грибная похлёбка",)

# Шесть базовых блюд: лечение (HP), цена покупки, цена продажи (НМ). Единый источник значений:
# предметы-результаты синхронизируются с этой таблицей при каждом старте.
COOKED_BASE_DISHES = {
    "Жареные рыбные ломтики": {"heal": 20, "price": 40, "sell": 30},
    "Рыбный стейк": {"heal": 55, "price": 120, "sell": 90},
    "Изысканный рыбный стейк": {"heal": 120, "price": 300, "sell": 225},
    "Жареные мясные ломтики": {"heal": 20, "price": 40, "sell": 20},
    "Мясной стейк": {"heal": 45, "price": 90, "sell": 45},
    "Изысканный мясной стейк": {"heal": 100, "price": 220, "sell": 110},
    "Обычное рагу из грибов": {"heal": 20, "price": 40, "sell": 20},
    "Грибное жаркое": {"heal": 45, "price": 120, "sell": 60},
    "Грибное карпачо": {"heal": 100, "price": 300, "sell": 150},
}


async def ensure_recipes():
    """Идемпотентно засевает рецепты и синхронизирует уже существующие.

    Рецепты обновляются по названию: если строка уже есть — перезаписываем состав
    и описание, иначе добавляем новый. Это нужно, чтобы смена рецептуры
    (например, добавление соли в жареную рыбу) доезжала до существующих БД.

    Переименование (ключ 'old' у рецепта) меняет name у существующей строки
    В СИЛУ id, а не добавляет новую строку. Иначе игроки потеряли бы выученные
    рецепты (user_recipes ссылается на id), а купленные предметы-рецепты со
    старым названием стали бы мёртвыми: learn_recipe_from_item() ищет рецепт
    по имени и отвечает «Рецепт не найден».
    """
    conn = await get_db()
    changed = False
    for r in RECIPES_DEF:
        old = r.get('old')
        if old:
            old_row = await (await conn.execute(
                "SELECT id FROM recipes WHERE name = ? AND required_expansion = ? "
                "AND required_level = ?", (old, r['exp'], r['lvl']))).fetchone()
            if old_row:
                new_row = await (await conn.execute(
                    "SELECT id FROM recipes WHERE name = ? AND required_expansion = ? "
                    "AND required_level = ?", (r['name'], r['exp'], r['lvl']))).fetchone()
                if new_row:
                    # Целевое имя уже занято (напр. товар продавался, а рецепт назывался
                    # иначе): переносим выученное на актуальную строку, старую гасим,
                    # чтобы в базе не осталось двух рецептов с одним названием.
                    await conn.execute(
                        "INSERT OR IGNORE INTO user_recipes (user_id, recipe_id) "
                        "SELECT user_id, ? FROM user_recipes WHERE recipe_id = ?",
                        (new_row['id'], old_row['id']))
                    await conn.execute(
                        "UPDATE recipes SET is_available = 0 WHERE id = ?", (old_row['id'],))
                else:
                    await conn.execute(
                        "UPDATE recipes SET name = ? WHERE id = ?",
                        (r['name'], old_row['id']))
                changed = True
        cursor = await conn.execute(
            "SELECT id FROM recipes WHERE name = ? AND required_expansion = ? AND required_level = ?",
            (r['name'], r['exp'], r['lvl']))
        row = await cursor.fetchone()
        ingredients = json.dumps(r['ingredients'], ensure_ascii=False)
        if row:
            await conn.execute(
                "UPDATE recipes SET description = ?, result_item_name = ?, result_quantity = ?, "
                "ingredients = ?, ap_cost = ?, production_time = ?, rarity = ? WHERE id = ?",
                (r['desc'], r['result'], r.get('qty', 1), ingredients,
                 r['ap'], r['time'], r.get('rarity', 1), row['id']))
            changed = True
        else:
            await conn.execute(
                "INSERT INTO recipes (name, description, result_item_name, result_quantity, "
                "required_expansion, required_level, ingredients, ap_cost, production_time, rarity) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (r['name'], r['desc'], r['result'], r.get('qty', 1), r['exp'], r['lvl'],
                 ingredients, r['ap'], r['time'], r.get('rarity', 1))
            )
            changed = True
    if changed:
        await conn.commit()
    return changed


async def get_recipes(expansion: str = None, level: int = None):
    """Доступные рецепты. Если задан уровень — рецепты, открываемые расширением этого уровня."""
    conn = await get_db()
    q = "SELECT * FROM recipes WHERE is_available = 1"
    params = []
    if expansion:
        q += " AND required_expansion = ?"
        params.append(expansion)
        if level is not None:
            q += " AND required_level <= ?"
            params.append(level)
    q += " ORDER BY required_level, rarity, id"
    cursor = await conn.execute(q, params)
    return await cursor.fetchall()


async def get_recipe(recipe_id: int):
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM recipes WHERE id = ?", (recipe_id,))
    return await cursor.fetchone()


# ---------- Менеджер рецептов (v0.22.13): создание/правка/удаление ----------
# Рецепты, созданные в админ-панели, лежат в той же таблице recipes, но НЕ
# должны перезатираться ensure_recipes(): она работает только по RECIPES_DEF
# (по имени+расширению+уровню), поэтому менеджерные строки она не трогает.
# Товар-рецепт «Рецепт: <название>» вносится в лавку напрямую (sync-версия
# ensure_recipe_shop_items для одной строки).

async def list_recipes_for_admin() -> list:
    """Все рецепты (включая скрытые), для админ-менеджера рецептов."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT * FROM recipes ORDER BY required_expansion, required_level, id")
    return await cursor.fetchall()


def _norm_recipe_ingredients(ingredients):
    """Приводит ингредиенты рецепта к списку пар [name, qty].

    Крафт (housing.py) читает ingredients как `for ing_name, qty in ...` —
    пары, как в RECIPES_DEF. Менеджер рецептов хранит словари
    {'name': ..., 'qty': ...} — здесь они выравниваются к общему формату.
    """
    norm = []
    for ing in ingredients:
        if isinstance(ing, dict):
            norm.append([ing["name"], ing["qty"]])
        else:
            norm.append([ing[0], ing[1]])
    return norm


async def upsert_recipe(name: str, desc: str, result_item_name: str,
                        result_quantity: int, required_expansion: str,
                        required_level: int, ingredients: list,
                        ap_cost: int, production_time: int, rarity: int,
                        recipe_id: int = None) -> int:
    """Создаёт новый рецепт или обновляет существующий по id. Возвращает id."""
    conn = await get_db()
    ing_json = json.dumps(list(_norm_recipe_ingredients(ingredients)), ensure_ascii=False)
    if recipe_id:
        row = await (await conn.execute(
            "SELECT id FROM recipes WHERE id = ?", (recipe_id,))).fetchone()
        if row:
            await conn.execute(
                "UPDATE recipes SET name = ?, description = ?, result_item_name = ?, "
                "result_quantity = ?, required_expansion = ?, required_level = ?, "
                "ingredients = ?, ap_cost = ?, production_time = ?, rarity = ?, "
                "is_available = 1 WHERE id = ?",
                (name, desc, result_item_name, result_quantity, required_expansion,
                 required_level, ing_json, ap_cost, production_time, rarity, recipe_id))
            await conn.commit()
            return recipe_id
    cursor = await conn.execute(
        "INSERT INTO recipes (name, description, result_item_name, result_quantity, "
        "required_expansion, required_level, ingredients, ap_cost, production_time, "
        "rarity, is_available) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 1)",
        (name, desc, result_item_name, result_quantity, required_expansion,
         required_level, ing_json, ap_cost, production_time, rarity))
    await conn.commit()
    return cursor.lastrowid


async def ensure_recipe_shop_item(recipe: dict, price: int = None):
    """Синхронизирует товар-рецепт «Рецепт: <name>» с рецептом (менеджер).

    Создаёт предмет категории 'recipes', если его нет, иначе обновляет цену/
    описание/редкость и включает в магазине. Цена при создании — из
    RECIPE_ITEM_PRICES (менеджерные рецепты получают дефолт 100), при обновлении
    сохраняется цена, уже стоящая на товаре, если явно не передана `price` —
    иначе админская настройка цены терялась бы при правке других полей.
    """
    item_name = RECIPE_ITEM_PREFIX + recipe['name']
    desc = (f"📜 Обучает рецепту: {recipe['name']}.\n"
            f"{recipe['description'] or ''}\n"
            f"Используй из инвентаря, чтобы выучить рецепт и крафтить в жилье.")
    conn = await get_db()
    item = await get_item_by_name(item_name)
    if price is None:
        price = item['price'] if item else RECIPE_ITEM_PRICES.get(recipe['name'], 100)
    if item:
        await conn.execute(
            "UPDATE items SET description = ?, price = ?, sell_price = ?, rarity = ?, "
            "category = 'recipes', is_available = 1 WHERE id = ?",
            (desc, price, price // 2, recipe.get('rarity', 1), item['id']))
    else:
        await add_item(item_name, desc, price, price // 2, recipe.get('rarity', 1),
                       'recipes', -1, 0)
    await conn.commit()


async def find_recipe(name: str, required_expansion: str,
                      required_level: int) -> dict:
    """Строка рецепта по имени+расширению+уровню (проверка дубликатов)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT id, is_available FROM recipes WHERE name = ? "
        "AND required_expansion = ? AND required_level = ?",
        (name, required_expansion, required_level))
    return await cursor.fetchone()


async def set_recipe_visible(recipe_id: int, visible: bool) -> bool:
    """Показать/скрыть рецепт и его товар «Рецепт: …» в лавке (менеджер)."""
    conn = await get_db()
    recipe = await get_recipe(recipe_id)
    if not recipe:
        return False
    flag = 1 if visible else 0
    await conn.execute(
        "UPDATE recipes SET is_available = ? WHERE id = ?", (flag, recipe_id))
    await conn.execute(
        "UPDATE items SET is_available = ? WHERE name = ? AND category = 'recipes'",
        (flag, RECIPE_ITEM_PREFIX + recipe['name']))
    await conn.commit()
    return True


async def delete_recipe(recipe_id: int) -> bool:
    """Удаление рецепта менеджером: гасит рецепт и товар «Рецепт: …» в лавке.

    Строка остаётся в базе (is_available = 0), чтобы не терять выученные
    записи игроков (user_recipes ссылается на id). Пилоты, уже выучившие
    рецепт, теряют доступ к крафту — это и есть «удаление» из игры.
    """
    conn = await get_db()
    recipe = await get_recipe(recipe_id)
    if not recipe:
        return False
    await conn.execute(
        "UPDATE recipes SET is_available = 0 WHERE id = ?", (recipe_id,))
    await conn.execute(
        "UPDATE items SET is_available = 0 WHERE name = ? AND category = 'recipes'",
        (RECIPE_ITEM_PREFIX + recipe['name'],))
    await conn.commit()
    return True


# ---------- Книги рецептов (менеджер) ----------

async def set_recipe_book(book_item_id: int, recipe_ids) -> int:
    """Привязывает предмет-книгу к набору рецептов (перезаписывает набор)."""
    conn = await get_db()
    await conn.execute(
        "DELETE FROM recipe_book_items WHERE book_item_id = ?", (book_item_id,))
    seen = []
    for rid in recipe_ids:
        rid = int(rid)
        if rid in seen:
            continue
        seen.append(rid)
        await conn.execute(
            "INSERT OR IGNORE INTO recipe_book_items (book_item_id, recipe_id) "
            "VALUES (?, ?)", (book_item_id, rid))
    await conn.commit()
    return len(seen)


async def get_recipe_book_recipes(book_item_id: int) -> list:
    """Рецепты, которые открывает книга (включая скрытые — фильтрует вызывающий)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT r.* FROM recipe_book_items b JOIN recipes r ON r.id = b.recipe_id "
        "WHERE b.book_item_id = ? ORDER BY r.required_expansion, r.required_level, r.name",
        (book_item_id,))
    return await cursor.fetchall()


async def list_recipe_books() -> list:
    """Все предметы-книги (включая скрытые) с числом рецептов — для админ-списка."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT i.*, COUNT(b.recipe_id) AS recipes_count FROM items i "
        "JOIN recipe_book_items b ON b.book_item_id = i.id "
        "GROUP BY i.id ORDER BY i.name")
    return await cursor.fetchall()


async def set_recipe_book_visible(book_item_id: int, visible: bool) -> bool:
    conn = await get_db()
    exists = await (await conn.execute(
        "SELECT 1 FROM recipe_book_items WHERE book_item_id = ?", (book_item_id,))).fetchone()
    if not exists:
        return False
    await conn.execute(
        "UPDATE items SET is_available = ? WHERE id = ?",
        (1 if visible else 0, book_item_id))
    await conn.commit()
    return True


async def delete_recipe_book(book_item_id: int) -> bool:
    """Скрывает книгу из лавки; связка с рецептами остаётся (мягкое удаление)."""
    conn = await get_db()
    exists = await (await conn.execute(
        "SELECT 1 FROM recipe_book_items WHERE book_item_id = ?", (book_item_id,))).fetchone()
    if not exists:
        return False
    await conn.execute(
        "UPDATE items SET is_available = 0 WHERE id = ?", (book_item_id,))
    await conn.commit()
    return True


# ---------- Учёт и списание ингредиентов (в т.ч. уловов рыбы) ----------

async def get_ingredient_map(user_id: int) -> dict:
    """Название → количество: инвентарь + непроданные уловы рыбы.

    Рыба ловится в таблицу fish_catches, а не в items/inventory, поэтому
    рецепты кухни не могли «видеть» улов. Объединяем обе базы.
    """
    counts: dict = {}
    inv = [dict(i) for i in await get_inventory(user_id)]
    now = time.time()
    for i in inv:
        # Срок годности: протухшее сырьё в рецепты не идёт (например, купленная рыба).
        exp = i.get('expires_at')
        try:
            expi = float(exp) if exp else None
        except (TypeError, ValueError):
            expi = None
        if expi and expi <= now:
            continue
        counts[i['name']] = counts.get(i['name'], 0) + i['quantity']
    catches = await get_fish_catches(user_id)
    for c in catches:
        counts[c['name']] = counts.get(c['name'], 0) + 1
    return counts


async def remove_fish_catches_by_name(user_id: int, name: str, qty: int) -> bool:
    """Списывает qty непроданных уловов рыбы по названию. True — если хватило."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT fc.id FROM fish_catches fc JOIN items i ON i.id = fc.item_id "
        "WHERE fc.user_id = ? AND i.name = ? AND fc.sold_at IS NULL "
        "AND (fc.expires_at IS NULL OR CAST(fc.expires_at AS REAL) > ?) "
        "ORDER BY fc.id LIMIT ?",
        (user_id, name, time.time(), qty)
    )
    rows = await cursor.fetchall()
    if len(rows) < qty:
        return False
    ids = [r['id'] for r in rows]
    await conn.execute(
        f"DELETE FROM fish_catches WHERE id IN ({','.join('?' * len(ids))})", ids
    )
    await conn.commit()
    return True


async def consume_ingredient(user_id: int, name: str, qty: int) -> bool:
    """Списывает ингредиент по названию: сначала инвентарь, затем уловы рыбы."""
    item = await get_item_by_name(name)
    remaining = qty
    if item:
        inv = await get_inventory_item(user_id, item['id'])
        if inv and inv['quantity'] > 0:
            from_inv = min(remaining, inv['quantity'])
            if not await remove_inventory_item(user_id, item['id'], from_inv):
                return False
            remaining -= from_inv
    if remaining > 0:
        return await remove_fish_catches_by_name(user_id, name, remaining)
    return True


async def fish_inventory_to_catch(user_id: int, item_id: int) -> bool:
    """Одна штука рыбы из инвентаря → улов с тем же сроком (для выкладки на рынок с заморозкой свежести)."""
    await process_food_expiry(user_id)
    inv = await get_inventory_item(user_id, item_id)
    if not inv or inv['quantity'] < 1 or not inv['expires_at']:
        return False
    if float(inv['expires_at']) <= time.time():
        return False
    conn = await get_db()
    cursor = await conn.execute(
        "UPDATE inventory SET quantity = quantity - 1 "
        "WHERE user_id = ? AND item_id = ? AND quantity >= 1", (user_id, item_id))
    if cursor.rowcount != 1:
        await conn.rollback()
        return False
    await conn.execute(
        "DELETE FROM inventory WHERE user_id = ? AND item_id = ? AND quantity <= 0", (user_id, item_id))
    await conn.execute(
        "INSERT INTO fish_catches (user_id, item_id, weight, kind, expires_at) VALUES (?, ?, 1, 'fish', ?)",
        (user_id, item_id, inv['expires_at']))
    await conn.commit()
    return True


async def get_cuttable_qty(user_id: int, item_id: int) -> int:
    """Сколько штук предмета можно разделать: инвентарь плюс свежие непроданные уловы."""
    await process_food_expiry(user_id)
    inv = await get_inventory_item(user_id, item_id)
    qty = int(inv['quantity']) if inv and inv['quantity'] else 0
    catches = await get_fish_catches(user_id)
    return qty + sum(1 for c in catches if c['item_id'] == item_id)


async def consume_cuttable(user_id: int, item_id: int, qty: int) -> bool:
    """Списывает qty штук для разделки: сначала инвентарь, затем свежие уловы (срок годности сохраняется)."""
    await process_food_expiry(user_id)
    item = await get_item(item_id)
    if not item:
        return False
    conn = await get_db()
    now = time.time()
    inv = await (await conn.execute(
        "SELECT quantity FROM inventory WHERE user_id = ? AND item_id = ?", (user_id, item_id))).fetchone()
    from_inv = min(qty, int(inv['quantity'])) if inv and inv['quantity'] else 0
    rest = qty - from_inv
    catch_ids = []
    if rest:
        cur = await conn.execute(
            "SELECT fc.id FROM fish_catches fc JOIN items i ON i.id = fc.item_id "
            "WHERE fc.user_id = ? AND i.name = ? AND fc.sold_at IS NULL "
            "AND (fc.expires_at IS NULL OR CAST(fc.expires_at AS REAL) > ?) "
            "ORDER BY fc.id LIMIT ?",
            (user_id, item['name'], now, rest))
        catch_ids = [r['id'] for r in await cur.fetchall()]
        if len(catch_ids) < rest:
            return False
    # Одна транзакция: либо списано всё, либо ничего (коммит один, в конце).
    if from_inv:
        cur = await conn.execute(
            "UPDATE inventory SET quantity = quantity - ? WHERE user_id = ? AND item_id = ? AND quantity >= ?",
            (from_inv, user_id, item_id, from_inv))
        if cur.rowcount != 1:
            await conn.rollback()
            return False
        await conn.execute(
            "DELETE FROM inventory WHERE user_id = ? AND item_id = ? AND quantity <= 0", (user_id, item_id))
    if catch_ids:
        await conn.execute(
            f"DELETE FROM fish_catches WHERE id IN ({','.join('?' * len(catch_ids))})", catch_ids)
    await conn.commit()
    return True


# ---------- Порча жареной рыбы ----------

def _is_number(value) -> bool:
    try:
        float(value)
        return True
    except (TypeError, ValueError):
        return False


async def process_food_expiry(user_id: int) -> int:
    """Протухшая рыба (жареная в инвентаре и сырая в уловах) → «Испорченная еда».

    Возвращает число превращённых штук.
    """
    fish_spoiled = await spoil_expired_catches(user_id)
    conn = await get_db()
    now = time.time()
    cursor = await conn.execute(
        "SELECT inv.id, inv.item_id, inv.quantity, inv.expires_at, i.name FROM inventory inv "
        "JOIN items i ON inv.item_id = i.id "
        "WHERE inv.user_id = ? AND inv.expires_at IS NOT NULL AND inv.expires_at != ''",
        (user_id,)
    )
    rows = await cursor.fetchall()
    converted = 0
    if not any(float(r['expires_at']) < now for r in rows if _is_number(r['expires_at'])):
        return fish_spoiled
    spoiled_item = await get_item_by_name(config.FIRE_SPOILED_FOOD_NAME)
    if not spoiled_item:
        # на случай если ещё не заведён
        cur = await conn.execute("SELECT id FROM items WHERE name LIKE 'Испорченный%' LIMIT 1")
        r = await cur.fetchone()
        if r:
            spoiled_item = {'id': r['id']}
    for row in rows:
        try:
            exp = float(row['expires_at'])
        except (TypeError, ValueError):
            continue
        if exp >= now or not spoiled_item:
            continue
        await conn.execute("DELETE FROM inventory WHERE id = ?", (row['id'],))
        await add_inventory_item(user_id, spoiled_item['id'], row['quantity'])
        converted += row['quantity']
    if converted:
        await conn.commit()
    return converted + fish_spoiled


async def get_inventory_with_expiry(user_id: int):
    """Инвентарь с данными о сроке годности (для карточек предметов)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT i.*, inv.quantity, inv.expires_at FROM inventory inv "
        "JOIN items i ON inv.item_id = i.id "
        "WHERE inv.user_id = ? AND inv.quantity > 0 "
        "ORDER BY i.category, i.rarity DESC",
        (user_id,)
    )
    return await cursor.fetchall()


# ---------- Растение (кадка) ----------

async def plant_seed(user_id: int, slot_index: int, seed_item_id: int):
    """Сажает семечко в пустую кадку. Возвращает (получилось, сообщение)."""
    seed = await get_item(seed_item_id)
    if not seed or seed['category'] != 'seeds':
        return False, "Это не семечко."
    inv = await get_inventory_item(user_id, seed_item_id)
    if not inv or inv['quantity'] < 1:
        return False, "Семечка нет в инвентаре."
    now = time.time()
    seed_plant_name = seed.get('plant_name') or PLANT_NAMES.get(seed['name'], seed['name'])
    plant_data = {
        "seed": seed['name'],
        "plant_name": seed_plant_name,
        "stage_started_at": now,
        "last_harvest_at": None,
        "fruits": 0,
    }
    await set_housing_slot(user_id, slot_index, "plant_pot", 1, plant_data)
    await remove_inventory_item(user_id, seed_item_id, 1)
    return True, seed['name']


FRUIT_MAX = 5


def plant_stage_info(data: dict, now: float):
    """Данные о текущем состоянии растения: стадия, накопленные плоды, время до следующего плода.

    Логика плодов: созревшее дерево даёт по 1 плоду каждые 2 суток, максимум 5.
    Пока плоды не собраны — таймер стоит (новые плоды не появляются).
    data: {seed, stage_started_at (epoch), last_harvest_at (epoch|None)}
    """
    data = dict(data or {})
    started = float(data.get('stage_started_at') or now)
    elapsed = max(0.0, now - started)

    boundaries = []
    cum = 0
    for _name, days in PLANT_STAGES[:-1]:
        cum += days * 86400
        boundaries.append(cum)

    stage = 0
    for i, b in enumerate(boundaries, start=1):
        if elapsed >= b:
            stage = i
        else:
            break

    fruits = 0
    next_in = 0.0

    if stage < 4:
        next_in = boundaries[stage] - elapsed
    else:
        t4 = started + boundaries[3]
        base = float(data.get('last_harvest_at') or t4)
        interval = fruit_every_days(data.get('seed')) * 86400
        since_base = max(0.0, now - base)
        fruits = min(FRUIT_MAX, int(since_base // interval))
        if fruits >= FRUIT_MAX:
            next_in = 0.0  # кап 5 — ждём сбора, таймер не идёт
        else:
            next_in = interval - (since_base % interval)

    return {
        "stage": stage,
        "next_in": max(0.0, next_in),
        "fruit_ready": fruits > 0,
        "fruits": fruits,
        "data": data,
    }


async def harvest_plant(user_id: int, slot_index: int):
    """Собирает ВСЕ накопленные плоды (макс. 5). Возвращает (получилось, сообщение)."""
    slots = await get_housing_slots(user_id)
    slot = slots.get(slot_index)
    if not slot or slot.get('expansion_type') != 'plant_pot':
        return False, "Кадки с растением здесь нет."
    data = json.loads(slot.get('plant_data') or '{}')
    info = plant_stage_info(data, time.time())
    fruits = info['fruits']
    if fruits <= 0:
        return False, "Плодов ещё нет."
    fruit_name = plant_harvest_name(data.get('seed'))
    fruit = await get_item_by_name(fruit_name)
    if not fruit:
        return False, f"«{fruit_name}» не настроено в базе. Сообщи хранителю."
    await add_inventory_item(user_id, fruit['id'], fruits)
    # Таймер обновляется только при сборе
    data['last_harvest_at'] = time.time()
    data.pop('fruits', None)
    data.pop('next_fruit_at', None)
    await set_housing_slot(user_id, slot_index, "plant_pot", 1, data)
    return True, (fruit, fruits)


# ---------- Клановый сад (Фаза 5) ----------

def clan_garden_plots(level: int | None) -> int:
    """Сколько грядок даёт сад этого уровня (по умолчанию — как 1-й уровень)."""
    plots = getattr(config, "CLAN_GARDEN_PLOTS", {}) or {}
    return int(plots.get(int(level or 1)) or plots.get(1) or 2)


async def get_clan_garden(clan_id: int) -> dict:
    """Грядки клана: plot_index → строка (пустых грядок в таблице нет)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT * FROM clan_garden WHERE clan_id = ? ORDER BY plot_index",
        (clan_id,))
    rows = await cursor.fetchall()
    return {int(r["plot_index"]): dict(r) for r in rows}


def clan_plot_info(plot, now: float | None = None) -> dict:
    """Состояние растения на грядке (стадии/плоды — те же, что в жилье)."""
    if not plot:
        return plant_stage_info({}, now or time.time())
    now = now or time.time()
    data = {
        "seed": plot.get("seed_name"),
        "plant_name": plot.get("plant_name"),
        "stage_started_at": float(plot.get("stage_started_at") or now),
        "last_harvest_at": plot.get("last_harvest_at"),
    }
    info = plant_stage_info(data, now)
    info["data"] = data
    return info


async def plant_clan_seed(clan_id: int, user_id: int, plot_index: int,
                          seed_item_id: int, max_plots: int):
    """Посадка семечка на общую грядку (семя — из личного инвентаря).

    Возвращает (получилось, сообщение). Грядка запоминает, кто посадил.
    """
    plot_index = int(plot_index or 0)
    if plot_index < 1 or plot_index > int(max_plots or 0):
        return False, "Такой грядки в саду нет."
    seed = await get_item(seed_item_id)
    if not seed or seed.get("category") != "seeds":
        return False, "Это не семечко."
    inv = await get_inventory_item(user_id, seed_item_id)
    if not inv or int(inv["quantity"] or 0) < 1:
        return False, "Семечка нет в инвентаре."

    plant_name = seed.get("plant_name") or PLANT_NAMES.get(seed["name"], seed["name"])
    conn = await get_db()
    cursor = await conn.execute(
        "INSERT OR IGNORE INTO clan_garden "
        "(clan_id, plot_index, seed_name, plant_name, planted_by, stage_started_at) "
        "VALUES (?, ?, ?, ?, ?, ?)",
        (clan_id, plot_index, seed["name"], plant_name, user_id, time.time()))
    await conn.commit()
    if cursor.rowcount != 1:
        return False, "Грядка уже занята."
    if not await remove_inventory_item(user_id, seed_item_id, 1):
        # Откат: не оставляем «призрак» посадки без списанного семечка.
        await conn.execute(
            "DELETE FROM clan_garden WHERE clan_id = ? AND plot_index = ?",
            (clan_id, plot_index))
        await conn.commit()
        return False, "Не удалось списать семечко."
    return True, seed["name"]


async def harvest_clan_plot(clan_id: int, plot_index: int):
    """Сбор плодов с одной грядки в клановый склад.

    Возвращает (успех, данные {name, qty} или текст ошибки). Оптимистичный
    лок по `last_harvest_at` не даёт собрать один и тот же урожай дважды.
    """
    garden = await get_clan_garden(clan_id)
    plot = garden.get(int(plot_index or 0))
    if not plot:
        return False, "Грядка пуста."

    now = time.time()
    info = clan_plot_info(plot, now)
    fruits = int(info["fruits"])
    if fruits <= 0:
        return False, "Плодов ещё нет."

    fruit_name = plant_harvest_name(plot.get("seed_name"))
    fruit = await get_item_by_name(fruit_name)
    if not fruit:
        return False, f"«{fruit_name}» не настроено в базе. Сообщи хранителю."

    prev = plot.get("last_harvest_at")
    conn = await get_db()
    if prev is None:
        cursor = await conn.execute(
            "UPDATE clan_garden SET last_harvest_at = ? "
            "WHERE clan_id = ? AND plot_index = ? AND last_harvest_at IS NULL",
            (now, clan_id, int(plot_index)))
    else:
        cursor = await conn.execute(
            "UPDATE clan_garden SET last_harvest_at = ? "
            "WHERE clan_id = ? AND plot_index = ? AND last_harvest_at = ?",
            (now, clan_id, int(plot_index), prev))
    await conn.commit()
    if cursor.rowcount != 1:
        return False, "Урожай уже собрали."

    await add_clan_storage(clan_id, fruit["id"], fruits)
    return True, {"name": fruit["name"], "qty": fruits, "item_id": fruit["id"]}


# ---------- Фонтан (восстановление ОД раз в сутки) ----------

async def can_use_fountain(user_id: int) -> bool:
    user = await get_user(user_id)
    if not user:
        return False
    today = today_report_day()
    return not (user.get('fountain_used_day') == today and (user.get('fountain_used_today') or 0) >= 1)


async def mark_fountain_used(user_id: int):
    today = today_report_day()
    user = await get_user(user_id)
    # Обе ветки раньше возвращали 1: счётчик не рос, если фонтан в один день
    # почему-то обошёл can_use_fountain. Считаем честно, ограничение — 1/сут.
    used = ((user.get('fountain_used_today') or 0) + 1) if user and user.get('fountain_used_day') == today else 1
    await update_user(user_id, fountain_used_day=today, fountain_used_today=used)


# ---------- Душевая (восстановление ОД раз в сутки) ----------

async def can_use_shower(user_id: int) -> bool:
    user = await get_user(user_id)
    if not user:
        return False
    today = today_report_day()
    return not (user.get('shower_used_day') == today and (user.get('shower_used_today') or 0) >= 1)


async def mark_shower_used(user_id: int):
    today = today_report_day()
    user = await get_user(user_id)
    used = ((user.get('shower_used_today') or 0) + 1) if user and user.get('shower_used_day') == today else 1
    await update_user(user_id, shower_used_day=today, shower_used_today=used)


# ============ ЛАМПА КРУГОВОРОТА (Ф4б: генератор в личном жилье) ============

async def has_lantern_installed(user_id: int) -> bool:
    """Лампа Круговорота стоит в личном жильё (расширение 'lantern')."""
    slots = await get_housing_slots(user_id)
    return any((s or {}).get('expansion_type') == 'lantern' for s in slots.values())


async def can_meditate_lantern(user_id: int) -> bool:
    """Медитация у Лампы — раз в сутки (независимо от душа/фонтана)."""
    user = await get_user(user_id)
    if not user:
        return False
    return user.get('lantern_medit_day') != today_report_day()


async def mark_lantern_meditated(user_id: int):
    await update_user(user_id, lantern_medit_day=today_report_day())


async def use_lantern_meditation(user_id: int) -> int:
    """🪔 Медитация: +AP раз в сутки. Возвращает сколько ОД начислено (0 — уже сегодня)."""
    if not await has_lantern_installed(user_id):
        return 0
    if not await can_meditate_lantern(user_id):
        return 0
    ap = int(getattr(config, "FIRE_LANTERN_MEDIT_AP", 20) or 20)
    await mark_lantern_meditated(user_id)
    await add_ap(user_id, ap, reason="Лампа Круговорота: медитация")
    await log_activity(user_id, "firelab", f"Медитация у Лампы: +{ap} ОД")
    return ap


async def set_lantern_amber_next(user_id: int, ts: float | None = None):
    """Точка следующего Пламени Памяти (unix ts). None — не стоит (новая Лампа)."""
    if ts is None:
        from datetime import timedelta
        ts = (datetime.now(MOSCOW_TZ)
              + timedelta(days=int(getattr(config, "FIRE_LANTERN_AMBER_DAYS", 7) or 7))
              ).timestamp()
    await update_user(user_id, lantern_amber_at=str(int(ts)))


async def get_lantern_amber_at(user_id: int) -> float | None:
    """unix ts следующего янтаря (или None, если таймер не начат)."""
    user = await get_user(user_id)
    raw = (user or {}).get('lantern_amber_at')
    if not raw:
        return None
    try:
        return float(raw)
    except (TypeError, ValueError):
        return None


async def grant_lantern_amber_if_due(user_id: int) -> int:
    """Если Лампа стоит и время пришло — Пламя Памяти в инвентарь (+1 шт.

    Возвращает количество янтарей, начисленных сейчас (0 — не пора).
    """
    from utils.helpers import MOSCOW_TZ
    if not await has_lantern_installed(user_id):
        return 0
    granted = 0
    amber = await get_item_by_name(
        getattr(config, "FIRE_AMBER_NAME", "Пламя Памяти"))
    if not amber:
        return 0
    ts = await get_lantern_amber_at(user_id)
    if ts is None:
        await set_lantern_amber_next(user_id)
        return 0
    now = datetime.now(MOSCOW_TZ).timestamp()
    days = int(getattr(config, "FIRE_LANTERN_AMBER_DAYS", 7) or 7)
    step_ts = days * 86400
    while now >= ts:
        await add_inventory_item(user_id, amber['id'], 1)
        granted += 1
        await log_activity(user_id, "firelab", "Пламя Памяти из Лампы (+1 янтарь)")
        ts += step_ts
    if granted:
        await update_user(user_id, lantern_amber_at=str(int(ts)))
    return granted


async def get_lantern_owners() -> list[int]:
    """Все пилоты с установленной Лампой (для ежедневного цикла)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT DISTINCT user_id FROM housing_slots WHERE expansion_type = 'lantern'")
    return [int(r['user_id']) for r in await cursor.fetchall()]


# ============ Картинки праздника (админ-менеджер, file_id) ============

FIRE_PHOTO_KEYS = ("entry", "fork", "well", "tree", "shop")

FIRE_PHOTO_LABELS = {
    "entry": "🚪 Вход в Лабиринт",
    "fork": "🔀 Развилка (выбор пути)",
    "well": "🪣 Колодец",
    "tree": "🌳 Древо Огня (комната)",
    "shop": "🛍 Лавка Круговорота (обмен на входе)",
}


async def get_fire_photo(key: str) -> str | None:
    """file_id картинки праздника из Картинки-менеджера (или None)."""
    conn = await get_db()
    cur = await conn.execute(
        "SELECT value FROM settings WHERE key = ?", (f"fire_photo:{key}",))
    row = await cur.fetchone()
    return (row['value'] or None) if row else None


async def set_fire_photo(key: str, file_id: str | None):
    """Задать (file_id) или убрать (None) картинку точки праздника."""
    conn = await get_db()
    skey = f"fire_photo:{key}"
    if file_id is None:
        await conn.execute("DELETE FROM settings WHERE key = ?", (skey,))
    else:
        await conn.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (skey, file_id))
    await conn.commit()


# ============ Сувенир праздника туристу (разово, бесплатно) ============

async def grant_fire_souvenir(user_id: int) -> bool:
    """Разовый бесплатный леденец туристу у входа в Лабиринт.

    Возвращает True, если сувенир выдан сейчас (первый раз); False — уже был.
    Отметка хранится в таблице fire_souvenirs (user_id PK).
    """
    conn = await get_db()
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS fire_souvenirs (
            user_id INTEGER PRIMARY KEY,
            granted_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur = await conn.execute(
        "SELECT 1 FROM fire_souvenirs WHERE user_id = ?", (user_id,))
    if await cur.fetchone():
        return False
    await conn.execute(
        "INSERT OR IGNORE INTO fire_souvenirs (user_id) VALUES (?)", (user_id,))
    await conn.commit()
    return True


# ============ ДРЕВО ПЛАМЕННОГО КРУГОВОРОТА (клановое расширение 'tree') ============

async def count_clan_lanterns(clan_id: int) -> int:
    """Сколько чланов клана имеют Лампу Круговорота (в инвентаре, qty>0)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT id FROM items WHERE name = ?",
        (getattr(config, "FIRE_LANTERN_NAME", "Лампа Круговорота"),))
    lamp = await cursor.fetchone()
    if not lamp:
        return 0
    cursor = await conn.execute("""
        SELECT COUNT(DISTINCT cm.user_id) AS c
        FROM clan_members cm
        JOIN inventory i ON i.user_id = cm.user_id AND i.item_id = ? AND i.quantity > 0
        WHERE cm.clan_id = ?
    """, (lamp['id'], clan_id))
    row = await cursor.fetchone()
    return int(row['c'] or 0)


FIRE_TREE_MEDIT_TABLE_SQL = """
    CREATE TABLE IF NOT EXISTS clan_tree_medit (
        clan_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        medit_day TEXT NOT NULL DEFAULT '',
        PRIMARY KEY (clan_id, user_id)
    )
"""


async def can_meditate_clan_tree(clan_id: int, user_id: int) -> bool:
    """Медитация у Древа — раз в сутки у каждого члена (в доп. к домашней Лампе)."""
    conn = await get_db()
    today = today_report_day()
    await conn.execute(FIRE_TREE_MEDIT_TABLE_SQL)
    cur = await conn.execute(
        "SELECT medit_day FROM clan_tree_medit WHERE clan_id = ? AND user_id = ?",
        (clan_id, user_id))
    row = await cur.fetchone()
    return not (row and row['medit_day'] == today)


async def get_clan_tree_medit_day(clan_id: int, user_id: int) -> str | None:
    """Последний день медитации у Древа (для подсказки «приходи завтра»)."""
    conn = await get_db()
    await conn.execute(FIRE_TREE_MEDIT_TABLE_SQL)
    cur = await conn.execute(
        "SELECT medit_day FROM clan_tree_medit WHERE clan_id = ? AND user_id = ?",
        (clan_id, user_id))
    row = await cur.fetchone()
    return row['medit_day'] if row else None


async def use_clan_tree_meditation(clan_id: int, user_id: int) -> int:
    """🧘 Медитация у Древа: +AP раз в сутки (у каждого члена своя отметка).

    Возвращает сколько ОД начислено (0 — уже сегодня).
    """
    if not await can_meditate_clan_tree(clan_id, user_id):
        return 0
    ap = int(getattr(config, "FIRE_TREE_CLAN_MEDIT_AP", 20) or 20)
    conn = await get_db()
    await conn.execute(FIRE_TREE_MEDIT_TABLE_SQL)
    await conn.execute(
        "INSERT INTO clan_tree_medit (clan_id, user_id, medit_day) VALUES (?, ?, ?) "
        "ON CONFLICT(clan_id, user_id) DO UPDATE SET medit_day = ?",
        (clan_id, user_id, today_report_day(), today_report_day()))
    await conn.commit()
    await add_ap(user_id, ap, reason="Древо Круговорота: медитация")
    await log_activity(user_id, "firelab",
                       f"Медитация у Древа клана #{clan_id}: +{ap} ОД")
    return ap


async def set_clan_tree_essence_next(clan_id: int, ts: float | None = None):
    """Точка следующей Эссенции Памяти (unix ts); старт — с установки Древа."""
    if ts is None:
        ts = (datetime.now(MOSCOW_TZ)
              + timedelta(days=int(getattr(config, "FIRE_TREE_CLAN_ESSENCE_DAYS", 30) or 30))
              ).timestamp()
    await update_clan(clan_id, tree_amber_at=str(int(ts)))


async def get_clan_tree_essence_at(clan_id: int) -> float | None:
    """unix ts следующей Эссенции (или None — таймер не запущен)."""
    conn = await get_db()
    cur = await conn.execute(
        "SELECT tree_amber_at FROM clans WHERE id = ?", (clan_id,))
    row = await cur.fetchone()
    raw = (row or {}).get('tree_amber_at')
    if not raw:
        return None
    try:
        return float(raw)
    except (TypeError, ValueError):
        return None


async def collect_clan_tree_essence(clan_id: int) -> tuple[bool, str]:
    """Сбор Эссии Памяти главой (кнопка). Двa способа хранить — независимо:

    Возвращает (ok, сообщение). Складывается в клановый склад или инвентарь —
    решает вызывающий код, этот хелпер только проверяет таймер и переставляет.
    """
    from utils.helpers import MOSCOW_TZ
    conn = await get_db()
    cur = await conn.execute(
        "SELECT tree_amber_at FROM clans WHERE id = ?", (clan_id,))
    row = await cur.fetchone()
    if not row or not row['tree_amber_at']:
        return False, "⏳ Древо ещё начало жить — таймер Эссии уже запущен, ждём."
    try:
        ts = float(row['tree_amber_at'])
    except (TypeError, ValueError):
        return False, "⚠️ Таймер Эссии повреждён — сообщи хранителю."
    now = datetime.now(MOSCOW_TZ).timestamp()
    if now < ts:
        left_days = (ts - now) / 86400
        return False, (f"⏳ Эссенция Памяти ещё зреет: осталось ~{max(0, int(left_days)) + 1} сут.")
    await set_clan_tree_essence_next(clan_id)
    return True, "🌿 Эссенция Памяти созрела!"


# ============ ЛОГ АКТИВНОСТИ ИГРОКОВ ============

async def log_ap_change(user_id: int, delta: int, reason: str = None):
    """Записать изменение ОД в ap_log (delta со знаком).

    Вызывать ДО применения изменения: ap_before = текущее значение ОД,
    ap_after = ap_before + delta. Так трейл каждый раз честный. Для аудита
    экономики: видно, откуда пришли и куда ушли очки действий. Некритичная
    операция — сбой записи лога не ломает игру.
    """
    conn = await get_db()
    try:
        cursor = await conn.execute("SELECT ap FROM users WHERE user_id = ?", (user_id,))
        row = await cursor.fetchone()
        if not row:
            return
        before = row['ap']
        after = max(0, before + delta)
        await conn.execute(
            "INSERT INTO ap_log (user_id, delta, ap_before, ap_after, reason) "
            "VALUES (?, ?, ?, ?, ?)",
            (user_id, delta, before, after, reason)
        )
        await conn.commit()
    except Exception:
        logger.exception("ap_log: не удалось записать user=%s delta=%s", user_id, delta)


async def log_activity(user_id: int, action: str, details: str = None):
    """Записать событие из жизни игрока (для просмотра админом)."""
    conn = await get_db()
    try:
        await conn.execute(
            "INSERT INTO activity_log (user_id, action, details) VALUES (?, ?, ?)",
            (user_id, action, details)
        )
        await conn.commit()
    except Exception:
        logger.exception("activity_log: не удалось записать user=%s action=%s", user_id, action)


async def get_user_activity(user_id: int, limit: int = 50):
    """Последние действия игрока."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT id, action, details, created_at FROM activity_log "
        "WHERE user_id = ? ORDER BY id DESC LIMIT ?",
        (user_id, limit)
    )
    return await cursor.fetchall()


async def get_recent_activity(limit: int = 30):
    """Последние действия всех игроков (общий поток)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT a.id, a.user_id, a.action, a.details, a.created_at, "
        "u.username, u.first_name "
        "FROM activity_log a "
        "LEFT JOIN users u ON u.user_id = a.user_id "
        "ORDER BY a.id DESC LIMIT ?",
        (limit,)
    )
    return await cursor.fetchall()


async def get_activity_by_action(action: str, limit: int = 30):
    """Последние действия игроков по конкретному типу (фильтр общего потока)."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT a.id, a.user_id, a.action, a.details, a.created_at, "
        "u.username, u.first_name "
        "FROM activity_log a "
        "LEFT JOIN users u ON u.user_id = a.user_id "
        "WHERE a.action = ? ORDER BY a.id DESC LIMIT ?",
        (action, limit)
    )
    return await cursor.fetchall()


async def get_activity_like(pattern: str, limit: int = 30):
    """Последние действия по маске действия (например 'dungeon%')."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT a.id, a.user_id, a.action, a.details, a.created_at, "
        "u.username, u.first_name "
        "FROM activity_log a "
        "LEFT JOIN users u ON u.user_id = a.user_id "
        "WHERE a.action LIKE ? ORDER BY a.id DESC LIMIT ?",
        (pattern, limit)
    )
    return await cursor.fetchall()


async def prune_activity_log(days: int = config.ACTIVITY_LOG_RETENTION_DAYS):
    """Удалить из activity_log записи старше заданного числа дней (защита от роста таблицы)."""
    conn = await get_db()
    deleted = await conn.execute(
        "DELETE FROM activity_log WHERE created_at < datetime('now', ?)",
        (f"-{days} days",)
    )
    await conn.commit()
    return deleted.rowcount


PRUNABLE_LOG_TABLES = ("combat_log", "sale_log", "item_transfers", "encounters_log", "craft_log")


async def prune_log_table(table: str, days: int) -> int:
    """Удалить записи журнала старше days суток. Только таблицы из PRUNABLE_LOG_TABLES."""
    if table not in PRUNABLE_LOG_TABLES:
        raise ValueError(f"таблица {table} не входит в журналы с ограничением роста")
    conn = await get_db()
    deleted = await conn.execute(
        f"DELETE FROM {table} WHERE created_at < datetime('now', ?)",
        (f"-{days} days",)
    )
    await conn.commit()
    return deleted.rowcount


# ============ ЛОГИРОВАНИЕ ПЕРЕХОДОВ ПО ЛОКАЦИЯМ ============

async def log_location_visit(user_id: int, location_key: str):
    """Записать вход игрока в локацию (для анализа популярности аспектов игры).

    Пишет строку в location_visits и увеличивает счётчик visits у локации.
    Некритичная операция — сбой записи не ломает игру.
    """
    conn = await get_db()
    try:
        await conn.execute(
            "INSERT INTO location_visits (user_id, location_key) VALUES (?, ?)",
            (user_id, location_key)
        )
        await conn.execute(
            "UPDATE locations SET visits = COALESCE(visits, 0) + 1 WHERE key = ?",
            (location_key,)
        )
        await conn.commit()
    except Exception:
        logger.exception("location_visits: не удалось записать user=%s loc=%s", user_id, location_key)


# ============ СЛУЧАЙНЫЕ ВСТРЕЧИ (скелет, см. utils/encounters.py) ============

async def count_encounters_today(user_id: int) -> int:
    """Сколько встреч игрок получил за текущие отчётные сутки (10:00 МСК)."""
    conn = await get_db()
    cursor = await conn.execute(
        f"SELECT COUNT(*) AS c FROM encounters_log WHERE user_id = ? "
        f"AND {_report_day('created_at')} = ?",
        (user_id, _today_msk())
    )
    row = await cursor.fetchone()
    return row['c'] if row else 0


async def last_encounter_at(user_id: int):
    """Время последней встречи игрока (created_at, UTC строкой) или None."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT MAX(created_at) AS last FROM encounters_log WHERE user_id = ?",
        (user_id,)
    )
    row = await cursor.fetchone()
    return row['last'] if row else None


async def log_encounter(user_id: int, location_key: str, encounter_key: str, outcome: str):
    """Записать встречу игрока (для дневного лимита и кулдауна)."""
    conn = await get_db()
    await conn.execute(
        "INSERT INTO encounters_log (user_id, location_key, encounter_key, outcome) "
        "VALUES (?, ?, ?, ?)",
        (user_id, location_key, encounter_key, outcome)
    )
    await conn.commit()


async def get_location_visit_stats(days: int = None):
    """Агрегированная популярность локаций: ключ, имя, число входов, число игроков.

    days=None — за всё время, иначе за последние N дней. Сортировка по входам.
    """
    conn = await get_db()
    where = ""
    params = ()
    if days:
        where = "WHERE v.created_at >= datetime('now', ?)"
        params = (f"-{days} days",)
    cursor = await conn.execute(
        "SELECT v.location_key, "
        "COALESCE(l.name, v.location_key) AS name, "
        "COUNT(*) AS visits, COUNT(DISTINCT v.user_id) AS players "
        "FROM location_visits v "
        "LEFT JOIN locations l ON l.key = v.location_key "
        f"{where} "
        "GROUP BY v.location_key ORDER BY visits DESC, v.location_key",
        params
    )
    return await cursor.fetchall()


async def get_location_visit_totals(days: int = None):
    """Итоги по переходам: всего входов и уникальных игроков (days=None — всё время)."""
    conn = await get_db()
    where = ""
    params = ()
    if days:
        where = "WHERE created_at >= datetime('now', ?)"
        params = (f"-{days} days",)
    cursor = await conn.execute(
        f"SELECT COUNT(*) AS visits, COUNT(DISTINCT user_id) AS players "
        f"FROM location_visits {where}",
        params
    )
    return await cursor.fetchone()


async def prune_location_visits(days: int = 90):
    """Удалить записи переходов старше заданного числа дней (защита от роста таблицы)."""
    conn = await get_db()
    deleted = await conn.execute(
        "DELETE FROM location_visits WHERE created_at < datetime('now', ?)",
        (f"-{days} days",)
    )
    await conn.commit()
    return deleted.rowcount


async def clear_user_photo(user_id: int):
    """Удалить фото профиля игрока (фото установлено заново нельзя — через /profile)."""
    conn = await get_db()
    await conn.execute(
        "UPDATE users SET photo_file_id = NULL WHERE user_id = ?", (user_id,))
    await conn.commit()


async def get_user_photo(user_id: int):
    """Фото профиля игрока (file_id) или None."""
    conn = await get_db()
    cursor = await conn.execute("SELECT photo_file_id FROM users WHERE user_id = ?", (user_id,))
    row = await cursor.fetchone()
    if not row:
        return None
    return row['photo_file_id']


# ---------- Кланы и партии ----------

KIND_LABELS = {"clan": "клан", "party": "партия"}


async def create_clan(kind: str, name: str, description: str, creator_id: int) -> int:
    conn = await get_db()
    cursor = await conn.execute(
        "INSERT INTO clans (kind, name, description, created_by) VALUES (?, ?, ?, ?)",
        (kind, name, description, creator_id))
    await conn.commit()
    return cursor.lastrowid


async def get_clan(clan_id: int):
    conn = await get_db()
    cursor = await conn.execute("SELECT * FROM clans WHERE id = ?", (clan_id,))
    return await cursor.fetchone()


async def get_clans(kind: str = None):
    conn = await get_db()
    if kind:
        cursor = await conn.execute(
            "SELECT * FROM clans WHERE kind = ? ORDER BY name COLLATE NOCASE", (kind,))
    else:
        cursor = await conn.execute("SELECT * FROM clans ORDER BY kind, name COLLATE NOCASE")
    return await cursor.fetchall()


async def update_clan(clan_id: int, name=None, description=None, photo_file_id=None,
                      leader_id=None, tree_amber_at=None):
    conn = await get_db()
    sets, vals = [], []
    if name is not None:
        sets.append("name = ?")
        vals.append(name)
    if description is not None:
        sets.append("description = ?")
        vals.append(description)
    if photo_file_id is not None:
        sets.append("photo_file_id = ?")
        vals.append(photo_file_id)
    if leader_id is not None:
        sets.append("leader_id = ?")
        vals.append(leader_id)
    if tree_amber_at is not None:
        sets.append("tree_amber_at = ?")
        vals.append(str(tree_amber_at))
    if sets:
        vals.append(clan_id)
        await conn.execute(f"UPDATE clans SET {', '.join(sets)} WHERE id = ?", vals)
        await conn.commit()


async def set_clan_leader(clan_id: int, leader_id: int = None):
    conn = await get_db()
    await conn.execute("UPDATE clans SET leader_id = ? WHERE id = ?", (leader_id, clan_id))
    await conn.commit()
    try:
        await _backfill_clan_member_roles()
    except Exception:
        pass


async def delete_clan(clan_id: int):
    conn = await get_db()
    await conn.execute("DELETE FROM clan_requests WHERE clan_id = ?", (clan_id,))
    await conn.execute("DELETE FROM clan_members WHERE clan_id = ?", (clan_id,))
    await conn.execute("DELETE FROM clan_storage WHERE clan_id = ?", (clan_id,))
    await conn.execute("DELETE FROM clan_build_contrib WHERE clan_id = ?", (clan_id,))
    await conn.execute("DELETE FROM clan_expansions WHERE clan_id = ?", (clan_id,))
    await conn.execute("DELETE FROM clan_garden WHERE clan_id = ?", (clan_id,))
    await conn.execute("DELETE FROM clan_recipes WHERE clan_id = ?", (clan_id,))
    await conn.execute("DELETE FROM clan_library_books WHERE clan_id = ?", (clan_id,))
    await conn.execute("DELETE FROM clan_shop_purchases WHERE clan_id = ?", (clan_id,))
    await conn.execute("DELETE FROM clan_shop_items WHERE clan_id = ?", (clan_id,))
    await conn.execute("DELETE FROM clan_tree_medit WHERE clan_id = ?", (clan_id,))
    await conn.execute("DELETE FROM clan_buildings WHERE clan_id = ?", (clan_id,))
    await conn.execute("DELETE FROM clans WHERE id = ?", (clan_id,))
    await conn.commit()


async def get_clan_storage(clan_id: int) -> list:
    """Содержимое кланового склада: строки qty>0 с названием и категорией."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT cs.item_id AS item_id, cs.qty AS qty, i.name AS name, "
        "i.category AS category "
        "FROM clan_storage cs JOIN items i ON i.id = cs.item_id "
        "WHERE cs.clan_id = ? AND cs.qty > 0 "
        "ORDER BY i.category, i.name COLLATE NOCASE", (clan_id,))
    return await cursor.fetchall()


async def get_clan_storage_qty(clan_id: int, item_id: int) -> int:
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT qty FROM clan_storage WHERE clan_id = ? AND item_id = ?",
        (clan_id, item_id))
    row = await cursor.fetchone()
    return row['qty'] if row else 0


async def add_clan_storage(clan_id: int, item_id: int, qty: int) -> None:
    """Пополнение/списание склада. Отрицательный остаток обрезается до нуля."""
    if not qty:
        return
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT qty FROM clan_storage WHERE clan_id = ? AND item_id = ?",
        (clan_id, item_id))
    row = await cursor.fetchone()
    if row:
        new_qty = max(0, row['qty'] + qty)
        await conn.execute(
            "UPDATE clan_storage SET qty = ?, updated_at = datetime('now') "
            "WHERE clan_id = ? AND item_id = ?",
            (new_qty, clan_id, item_id))
    elif qty > 0:
        await conn.execute(
            "INSERT INTO clan_storage (clan_id, item_id, qty) VALUES (?, ?, ?)",
            (clan_id, item_id, qty))
    await conn.commit()


async def take_clan_storage(clan_id: int, item_id: int, qty: int) -> bool:
    """Списать qty со склада, если хватает. Возвращает успех."""
    if qty <= 0:
        return False
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT qty FROM clan_storage WHERE clan_id = ? AND item_id = ?",
        (clan_id, item_id))
    row = await cursor.fetchone()
    if not row or row['qty'] < qty:
        return False
    await conn.execute(
        "UPDATE clan_storage SET qty = qty - ?, updated_at = datetime('now') "
        "WHERE clan_id = ? AND item_id = ?",
        (qty, clan_id, item_id))
    await conn.commit()
    return True


async def donate_to_clan_storage(clan_id: int, user_id: int, item_id: int,
                                 qty: int) -> bool:
    """Передать ресурс из личного инвентаря на склад клана.

    Вклад невозвратен. Разрешены только предметы категории 'resource'.
    """
    if qty <= 0:
        return False
    item = await get_item(item_id)
    if not item or item['category'] != 'resource' or item['name'] in UNTRANSFERABLE_ITEMS:
        return False
    if not await remove_inventory_item(user_id, item_id, qty):
        return False
    await add_clan_storage(clan_id, item_id, qty)
    conn = await get_db()
    await conn.execute(
        "INSERT INTO clan_build_contrib (clan_id, user_id, item_id, qty) "
        "VALUES (?, ?, ?, ?)", (clan_id, user_id, item_id, qty))
    await conn.commit()
    return True


async def get_clan_contributions(clan_id: int, limit: int = 50) -> list:
    """Последние вклады клана: кто, что и сколько внёс."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT cb.id, cb.user_id, cb.item_id, cb.qty, cb.created_at, "
        "i.name AS item_name, u.first_name AS user_name "
        "FROM clan_build_contrib cb "
        "LEFT JOIN items i ON i.id = cb.item_id "
        "LEFT JOIN users u ON u.user_id = cb.user_id "
        "WHERE cb.clan_id = ? ORDER BY cb.id DESC LIMIT ?",
        (clan_id, limit))
    return await cursor.fetchall()


async def add_clan_member(clan_id: int, user_id: int):
    conn = await get_db()
    await conn.execute(
        "INSERT OR IGNORE INTO clan_members (clan_id, user_id, role) VALUES (?, ?, 'member')",
        (clan_id, user_id))
    await conn.execute("DELETE FROM clan_requests WHERE clan_id = ? AND user_id = ?",
                       (clan_id, user_id))
    await conn.commit()


async def remove_clan_member(clan_id: int, user_id: int):
    conn = await get_db()
    await conn.execute(
        "DELETE FROM clan_members WHERE clan_id = ? AND user_id = ?", (clan_id, user_id))
    await conn.commit()


async def is_clan_member(clan_id: int, user_id: int) -> bool:
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT 1 FROM clan_members WHERE clan_id = ? AND user_id = ?", (clan_id, user_id))
    return await cursor.fetchone() is not None


async def get_clan_members(clan_id: int):
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT u.* FROM clan_members cm JOIN users u ON u.user_id = cm.user_id "
        "WHERE cm.clan_id = ? ORDER BY u.first_name COLLATE NOCASE", (clan_id,))
    return await cursor.fetchall()


async def get_clan_member_ids(clan_id: int) -> list:
    conn = await get_db()
    cursor = await conn.execute("SELECT user_id FROM clan_members WHERE clan_id = ?", (clan_id,))
    rows = await cursor.fetchall()
    return [r['user_id'] for r in rows]


async def get_user_clan(user_id: int, kind: str = 'clan'):
    """Объединение указанного вида (клан/партия), где состоит пилот, или None."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT c.* FROM clans c JOIN clan_members cm ON cm.clan_id = c.id "
        "WHERE cm.user_id = ? AND c.kind = ? LIMIT 1", (user_id, kind))
    return await cursor.fetchone()


async def get_user_clans(user_id: int):
    """Все объединения (клан и/или партия), где состоит пилот."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT c.* FROM clans c JOIN clan_members cm ON cm.clan_id = c.id "
        "WHERE cm.user_id = ?", (user_id,))
    return await cursor.fetchall()


async def is_clan_leader(user_id: int):
    """ID объединения, главой которого является пилот, или None."""
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT id FROM clans WHERE leader_id = ? LIMIT 1", (user_id,))
    row = await cursor.fetchone()
    return row['id'] if row else None


async def add_clan_request(clan_id: int, user_id: int):
    conn = await get_db()
    await conn.execute(
        "INSERT OR IGNORE INTO clan_requests (clan_id, user_id) VALUES (?, ?)",
        (clan_id, user_id))
    await conn.commit()


async def remove_clan_request(clan_id: int, user_id: int):
    conn = await get_db()
    await conn.execute(
        "DELETE FROM clan_requests WHERE clan_id = ? AND user_id = ?", (clan_id, user_id))
    await conn.commit()


async def has_clan_request(clan_id: int, user_id: int) -> bool:
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT 1 FROM clan_requests WHERE clan_id = ? AND user_id = ?", (clan_id, user_id))
    return await cursor.fetchone() is not None


async def get_clan_pending_requests(clan_id: int):
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT u.*, r.created_at FROM clan_requests r JOIN users u ON u.user_id = r.user_id "
        "WHERE r.clan_id = ? ORDER BY r.created_at", (clan_id,))
    return await cursor.fetchall()


# ---------- Рецепты у пилота ----------

async def learn_recipe(user_id: int, recipe_id: int):
    conn = await get_db()
    await conn.execute(
        "INSERT OR IGNORE INTO user_recipes (user_id, recipe_id) VALUES (?, ?)",
        (user_id, recipe_id))
    await conn.commit()


async def recipe_item_already_learned(user_id: int, item) -> bool:
    """Носитель рецепта (свиток или книга) уже не даёт ничего нового: все его рецепты выучены."""
    if not item or item.get('category') != 'recipes':
        return False
    if item['name'] in PROCESSING_RECIPE_SKILLS:
        return await has_processing_skill(user_id, PROCESSING_RECIPE_SKILLS[item['name']][0])
    if item['name'] in CUT_RECIPE_SKILLS:
        return await has_processing_skill(user_id, CUT_RECIPE_SKILLS[item['name']][0])
    if item['name'] == PROCESSING_BOOK_NAME:
        return await processing_book_learned(user_id)
    if item['name'] == CUTTING_BOOK_NAME:
        return await cutting_book_learned(user_id)
    if item['name'] == MUSH_BOOK_NAME:
        return await mushroom_book_learned(user_id)
    if item['name'] in THEMED_BOOKS:
        return await themed_book_learned(user_id, item['name'])
    book_recipes = await get_recipe_book_recipes(item['id'])
    if book_recipes:
        flags = [await has_user_recipe(user_id, r['id']) for r in book_recipes]
        return all(flags)
    name = item['name']
    if name.startswith(RECIPE_ITEM_PREFIX):
        name = name[len(RECIPE_ITEM_PREFIX):]
    conn = await get_db()
    cursor = await conn.execute("SELECT id FROM recipes WHERE name = ?", (name,))
    recipe = await cursor.fetchone()
    return bool(recipe) and await has_user_recipe(user_id, recipe['id'])


async def recipe_unit_sell_value(user_id: int, item) -> int:
    """Цена продажи за штуку. Лишняя копия уже выученного рецепта уходит не ниже
    RECIPE_SCRAP_PRICE; остальные предметы — по sell_price."""
    if not item:
        return 0
    base = item.get('sell_price') or 0
    if item.get('category') == 'recipes' and await recipe_item_already_learned(user_id, item):
        return max(base, config.RECIPE_SCRAP_PRICE)
    if await is_water_fish_name(item.get('name') or ''):
        return round(base * config.FISH_UNIT_MULT * config.FISH_TREASURY_SALE_MULT)
    return base


async def has_user_recipe(user_id: int, recipe_id: int) -> bool:
    conn = await get_db()
    cursor = await conn.execute(
        "SELECT 1 FROM user_recipes WHERE user_id = ? AND recipe_id = ?",
        (user_id, recipe_id))
    return await cursor.fetchone() is not None


async def get_learned_recipes(user_id: int, expansion: str = None, level: int = None):
    """Рецепты, открытые у пилота, в контексте расширения и уровня расширения."""
    conn = await get_db()
    # is_available — только видимость в магазине: выученный рецепт работает всегда
    # (праздничные рецепты скрыты из магазина, а выдаются лавкой и достижением).
    q = ("SELECT r.* FROM recipes r JOIN user_recipes ur ON ur.recipe_id = r.id "
         "WHERE ur.user_id = ?")
    params = [user_id]
    if expansion:
        q += " AND r.required_expansion = ?"
        params.append(expansion)
        if level is not None:
            q += " AND r.required_level <= ?"
            params.append(level)
    q += " ORDER BY r.required_level, r.rarity, r.id"
    cursor = await conn.execute(q, params)
    return await cursor.fetchall()


# ---------- Рецепты как товары магазина ----------

RECIPE_ITEM_PREFIX = "Рецепт: "
# Свиток-награда (RECIPE_REWARD_ONLY) нельзя ни продать, ни передать: пилот учит его из инвентаря.
UNTRANSFERABLE_ITEMS = UNTRANSFERABLE_ITEMS | frozenset(RECIPE_ITEM_PREFIX + n for n in RECIPE_REWARD_ONLY)
UNTRANSFERABLE_ITEMS = UNTRANSFERABLE_ITEMS | frozenset({config.AXE_MASTER_NAME})
BOOK_ITEM_PREFIX = "Книга рецептов: "

RECIPE_ITEM_PRICES = {
    "Жареные рыбные ломтики": 100,
    "Рыбный стейк": 100,
    "Изысканный рыбный стейк": 100,
    "Жареные мясные ломтики": 100,
    "Мясной стейк": 100,
    "Изысканный мясной стейк": 100,
    "Обычное рагу из грибов": 100,
    "Грибное жаркое": 100,
    "Грибное карпачо": 100,
    "Сварить яд": 400,
    "Комбинированная наживка": 90,
    "Пара сапог": 320,
    "Малая настойка здоровья": 150,
    "Энергетик": 280,
    "Улучшенная настойка здоровья": 480,
    "Рыбный пирог": 150,
    "Боевые северные вилы": 300,
}


def recipe_scroll_sell_price(price: int) -> int:
    """Цена продажи свитка рецепта: половина цены, но не ниже RECIPE_SCRAP_PRICE.

    Здесь же место для отдельных цен редких свитков с врагов (решение владельца, позже).
    """
    return max(config.RECIPE_SCRAP_PRICE, price // 2)


async def _merge_inventory(conn, from_item_id: int, to_item_id: int):
    """Переносит строки инвентаря с одного товара на другой, складывая количество.

    Нужна при слиянии дублей товаров: user_id + item_id — первичный ключ, поэтому
    простое UPDATE ... SET item_id упрётся в конфликт. Количество складываем,
    а не затираем, иначе игрок потеряет купленное.
    """
    rows = await (await conn.execute(
        "SELECT user_id, quantity FROM inventory WHERE item_id = ?", (from_item_id,)
    )).fetchall()
    for row in rows:
        target = await (await conn.execute(
            "SELECT quantity FROM inventory WHERE user_id = ? AND item_id = ?",
            (row['user_id'], to_item_id))).fetchone()
        if target:
            await conn.execute(
                "UPDATE inventory SET quantity = ? WHERE user_id = ? AND item_id = ?",
                ((target['quantity'] or 0) + (row['quantity'] or 0),
                 row['user_id'], to_item_id))
            await conn.execute(
                "DELETE FROM inventory WHERE user_id = ? AND item_id = ?",
                (row['user_id'], from_item_id))
        else:
            await conn.execute(
                "UPDATE inventory SET item_id = ? WHERE user_id = ? AND item_id = ?",
                (to_item_id, row['user_id'], from_item_id))


async def ensure_weapon_upgrade_items() -> None:
    """Гравировальный инструмент (магазин, на руках не больше одного) и «Боевые северные вилы»."""
    tool = await get_item_by_name(config.ENGRAVE_TOOL_NAME)
    if tool:
        tool_id = tool["id"]
    else:
        tool_id = await add_item(
            name=config.ENGRAVE_TOOL_NAME,
            description="Инструмент для заточки и гравировки оружия на верстаке. Покупается один раз, "
                        "в крафте не расходуется.",
            price=config.ENGRAVE_TOOL_PRICE, sell_price=config.ENGRAVE_TOOL_PRICE // 2, rarity=2,
            category="special", stock=-1, added_by=0, ap_cost=0, damage=0, heal=0, armor=0)
    await update_item(tool_id, is_available=1, shop_limit=config.ENGRAVE_TOOL_HOLD_LIMIT)
    vily = await get_item_by_name(config.VILY_UPG_NAME)
    upgrade = dict(damage=config.VILY_UPG_DMG, weapon_effect="bleed",
                   weapon_effect_chance=config.VILY_UPG_BLEED_P,
                   weapon_effect_dmg=config.VILY_UPG_BLEED_DMG)
    if vily:
        await update_item(vily["id"], **upgrade)
    else:
        vily_id = await add_item(
            name=config.VILY_UPG_NAME,
            description=(f"Вилы, заточенные и гравированные на верстаке: к удару +{config.VILY_UPG_DMG}, "
                         f"кровотечение {config.VILY_UPG_BLEED_P}% (−{config.VILY_UPG_BLEED_DMG} HP/ход)."),
            price=0, sell_price=180, rarity=3, category="weapon", stock=-1, added_by=0,
            ap_cost=0, heal=0, armor=0, weapon_effect="bleed")
        await update_item(vily_id, is_available=0, **upgrade)
    axe = await get_item_by_name(config.AXE_MASTER_NAME)
    if not axe:
        await add_item(
            name=config.AXE_MASTER_NAME,
            description="Топор от мастеров артели: −1 ОД на рубку деревьев. Базовый топор нужен по-прежнему.",
            price=0, sell_price=0, rarity=3, category="mining", stock=-1, added_by=0,
            ap_cost=0, heal=0, armor=0, market_ok=0)
        axe = await get_item_by_name(config.AXE_MASTER_NAME)
    await update_item(axe["id"], is_available=0)


async def ensure_recipe_shop_items():
    """Создаёт в магазине предметы-рецепты категории 'recipes'.

    Предмет «Рецепт: <название>» при использовании из инвентаря открывает
    соответствующий рецепт для пилота (таблица user_recipes).

    Переименованные рецепты (ключ 'old') тянут за собой и товар: игнорировать
    старый товар нельзя, learn_recipe_from_item() ищет рецепт ровно по имени.
    Товары, чей рецепт в базе отсутствует, гасятся (is_available = 0) — иначе
    они продаются, но выучить их нельзя.
    """
    conn = await get_db()
    changed = False
    for r in RECIPES_DEF:
        old = r.get('old')
        if not old:
            continue
        old_name = RECIPE_ITEM_PREFIX + old
        new_name = RECIPE_ITEM_PREFIX + r['name']
        old_item = await (await conn.execute(
            "SELECT id FROM items WHERE name = ? AND category = 'recipes'", (old_name,)
        )).fetchone()
        if not old_item:
            continue
        new_item = await (await conn.execute(
            "SELECT id FROM items WHERE name = ? AND category = 'recipes'", (new_name,)
        )).fetchone()
        if new_item:
            # Товар с новым именем уже есть (например, «Рецепт: Жареная форель»
            # продавался, пока рецепт назывался «Пожарить форель»). Складываем
            # инвентарь старого товара в существующий и гасим дубль, иначе в магазине
            # один рецепт будет показан дважды, а часть выданного — отыгравшая.
            await _merge_inventory(conn, old_item['id'], new_item['id'])
            await conn.execute(
                "UPDATE items SET is_available = 0 WHERE id = ?", (old_item['id'],))
        else:
            await conn.execute(
                "UPDATE items SET name = ? WHERE id = ?", (new_name, old_item['id']))
        changed = True
    for r in RECIPES_DEF:
        row = await conn.execute(
            "SELECT id FROM recipes WHERE name = ? AND required_expansion = ? AND required_level = ?",
            (r['name'], r['exp'], r['lvl']))
        recipe_row = await row.fetchone()
        if not recipe_row:
            continue
        item_name = RECIPE_ITEM_PREFIX + r['name']
        item = await get_item_by_name(item_name)
        price = RECIPE_ITEM_PRICES.get(r['name'], 100)
        exp_label = {"kitchen": "кухня", "workbench": "верстак"}.get(r['exp'], r['exp'])
        desc = (f"📜 Обучает рецепту: {r['name']}.\n"
                f"Крафтится на: {exp_label} уровня {r['lvl']}.\n"
                f"{r['desc']}\n"
                f"Используй из инвентаря, чтобы выучить рецепт и крафтить в жилье.")
        reward = r['name'] in RECIPE_REWARD_ONLY
        sell = 0 if reward else recipe_scroll_sell_price(price)
        available = 0 if reward else 1
        if item:
            await conn.execute(
                "UPDATE items SET description = ?, price = ?, sell_price = ?, rarity = ?, "
                "category = 'recipes', is_available = ? WHERE id = ?",
                (desc, price, sell, r.get('rarity', 1), available, item['id']))
            changed = True
        else:
            item_id = await add_item(item_name, desc, price, sell, r.get('rarity', 1),
                                     'recipes', -1, 0)
            if reward:
                await update_item(item_id, is_available=0)
            changed = True
    # Гасим товары-рецепты, для которых рецепта в базе нет: продавать их бессмысленно,
    # а learn_recipe_from_item() на них отвечает «Рецепт не найден».
    known = {r['name'] for r in await (await conn.execute(
        "SELECT name FROM recipes WHERE is_available = 1")).fetchall()}
    # Рецепты переработки и разделки — навыки, строки в recipes у них нет: не гасим и включаем обратно
    # (иначе старт скрывал их, и пилот не мог купить).
    for skill_name in list(PROCESSING_RECIPE_SKILLS) + list(CUT_RECIPE_SKILLS):
        await conn.execute(
            "UPDATE items SET is_available = 1 WHERE name = ? AND category = 'recipes'", (skill_name,))
    for it in await (await conn.execute(
            "SELECT id, name FROM items WHERE category = 'recipes' AND is_available = 1"
    )).fetchall():
        title = it['name']
        if title in PROCESSING_RECIPE_SKILLS or title in CUT_RECIPE_SKILLS:
            continue
        if title.startswith(BOOK_ITEM_PREFIX):
            # Книги рецептов — отдельный вид носителя: их состав лежит в
            # recipe_book_items, а видимостью управляет менеджер книг.
            # Без этого пропуска старт гасил бы все созданные книги.
            continue
        if title.startswith(RECIPE_ITEM_PREFIX):
            title = title[len(RECIPE_ITEM_PREFIX):]
        if title not in known:
            await conn.execute(
                "UPDATE items SET is_available = 0 WHERE id = ?", (it['id'],))
            changed = True
    if changed:
        await conn.commit()
    return changed


# Рецепты переработки грибов и ягод (решение владельца 2026-12-07): четыре базовых навыка.
# Покупаются в магазине как рецепты, изучаются использованием предмета и открывают
# переработку всех грибов/ягод своего типа (съедобные/ядовитые) на кухне.
PROCESSING_RECIPE_SKILLS = {
    "Рецепт: Переработка съедобных грибов": ("edible_mushroom", 100),
    "Рецепт: Переработка ядовитых грибов": ("toxic_mushroom", 150),
    "Рецепт: Переработка съедобных ягод": ("edible_berry", 100),
    "Рецепт: Переработка ядовитых ягод": ("toxic_berry", 150),
}


# Рецепты разделки рыбы и мяса (отдельно от книги переработки: книга их не открывает).
CUT_RECIPE_SKILLS = {
    "Рецепт: Разделка рыбы": ("fish_cut", 100),
    "Рецепт: Разделка мяса": ("meat_cut", 100),
    "Рецепт: Разделка грибов": ("mush_cut", 100),
}

# Разделы магазина «Рецепты» (товары категории recipes; разделение только по имени, без миграции).
RECIPE_CRAFT_SCROLL_NAMES = (
    RECIPE_ITEM_PREFIX + "Сварить яд",
    RECIPE_ITEM_PREFIX + "Пара сапог",
    RECIPE_ITEM_PREFIX + "Комбинированная наживка",
    RECIPE_ITEM_PREFIX + "Энергетик",
)
RECIPE_COOK_SCROLL_NAMES = (
    RECIPE_ITEM_PREFIX + "Рыбный пирог",
    RECIPE_ITEM_PREFIX + "Жареные рыбные ломтики",
    RECIPE_ITEM_PREFIX + "Рыбный стейк",
    RECIPE_ITEM_PREFIX + "Изысканный рыбный стейк",
    RECIPE_ITEM_PREFIX + "Жареные мясные ломтики",
    RECIPE_ITEM_PREFIX + "Мясной стейк",
    RECIPE_ITEM_PREFIX + "Изысканный мясной стейк",
    RECIPE_ITEM_PREFIX + "Обычное рагу из грибов",
    RECIPE_ITEM_PREFIX + "Грибное жаркое",
    RECIPE_ITEM_PREFIX + "Грибное карпачо",
    RECIPE_ITEM_PREFIX + "Малая настойка здоровья",
    RECIPE_ITEM_PREFIX + "Улучшенная настойка здоровья",
)


def shop_recipe_group(item_name: str):
    """Раздел товара категории recipes по имени: 'craft' | 'cook' | 'scroll_other' | 'book' | None.

    'scroll_other' — «Рецепт: …», которого нет в известных наборах; витрина относит его к готовке.
    """
    name = item_name or ""
    if name.startswith(BOOK_ITEM_PREFIX):
        return "book"
    if not name.startswith(RECIPE_ITEM_PREFIX):
        return None
    if name in PROCESSING_RECIPE_SKILLS or name in CUT_RECIPE_SKILLS or name in RECIPE_CRAFT_SCROLL_NAMES:
        return "craft"
    if name in RECIPE_COOK_SCROLL_NAMES:
        return "cook"
    return "scroll_other"


async def _sync_recipe_sell_price(name: str, sell: int) -> None:
    """Выставляет цену продажи свитку-навыку (UPDATE на каждом старте, идемпотентно)."""
    conn = await get_db()
    await conn.execute(
        "UPDATE items SET sell_price = ? WHERE name = ? AND category = 'recipes' AND sell_price != ?",
        (sell, name, sell))
    await conn.commit()


async def ensure_cutting_recipes() -> None:
    """Создаёт рецепты разделки как товары магазина (идемпотентно)."""
    for name, (skill, price) in CUT_RECIPE_SKILLS.items():
        if await get_item_by_name(name):
            await _sync_recipe_sell_price(name, config.RECIPE_SCRAP_PRICE)
            continue
        item_id = await add_item(
            name=name,
            description="Открывает разделку рыбы или мяса на кухне: требуха, ломтики, филе. Изучается использованием.",
            price=price, sell_price=config.RECIPE_SCRAP_PRICE, rarity=1, category="recipes", stock=-1, added_by=0,
            ap_cost=0, damage=0, heal=0, market_ok=0)
        await update_item(item_id, is_available=1)


async def ensure_cutting_items() -> None:
    """Продукты разделки (требуха, ломтики, филе) — ресурсы вне магазина (идемпотентно)."""
    from utils.cutting import CUT_ITEM_SEEDS
    for name, desc, price, sell, rarity in CUT_ITEM_SEEDS:
        if await get_item_by_name(name):
            continue
        item_id = await add_item(
            name=name, description=desc, price=price, sell_price=sell,
            rarity=rarity, category="resource", stock=-1, added_by=0,
            ap_cost=0, damage=0, heal=0, market_ok=0)
        await update_item(item_id, is_available=0)


async def ensure_snake_meat_v1() -> None:
    """Однократно: змея лесозаготовки даёт мясо как кабан (50%) — дописываем дроп в уже засеянную базу."""
    if await get_setting("snake_meat_v1"):
        return
    snake = await get_source_enemy_by_key("logging", "snake")
    meat = await get_item_by_name("Мясо змеи")
    if snake and meat:
        await add_source_enemy_drop("logging", snake["id"], meat["id"], 0.5)
    await set_setting("snake_meat_v1", "1")


async def is_water_fish_name(name: str) -> bool:
    """Рыба водоёмов (kind='fish'), а не водоросли и мусор: её разделываем на кухне."""
    conn = await get_db()
    row = await (await conn.execute(
        "SELECT 1 FROM water_fish w JOIN items i ON i.id = w.item_id "
        "WHERE i.name = ? AND w.kind = 'fish' LIMIT 1", (name,))).fetchone()
    return row is not None


async def ensure_processing_recipes() -> None:
    """Создаёт четыре рецепта переработки как товары магазина (идемпотентно)."""
    for name, (skill, price) in PROCESSING_RECIPE_SKILLS.items():
        if await get_item_by_name(name):
            await _sync_recipe_sell_price(name, config.RECIPE_SCRAP_PRICE)
            continue
        item_id = await add_item(
            name=name,
            description="Открывает переработку грибов или ягод этого вида на кухне. Изучается использованием.",
            price=price, sell_price=config.RECIPE_SCRAP_PRICE, rarity=1, category="recipes", stock=-1, added_by=0,
            ap_cost=0, damage=0, heal=0, market_ok=0)
        await update_item(item_id, is_available=1)


# Книга рецептов «Обработка даров северного леса Том 1» (решение владельца 2026-12-07): 400 НМ.
# Изучается пилотом после покупки; открывает четыре навыка переработки и эксклюзивный рецепт
# «Универсальный бодрящий настой» (кухня, 3 уровень). Отдельно рецепты переработки остаются в магазине.
PROCESSING_BOOK_NAME = BOOK_ITEM_PREFIX + "Обработка даров северного леса Том 1: базовые манипуляции"
PROCESSING_BOOK_PRICE = 400
TONIC_RECIPE_NAME = "Универсальный бодрящий настой"
TONIC_AP = 45  # чуть меньше энергетика из водорослей (+50 ОД); дебаф передозировки — общий для расходников ОД
TONIC_INGREDIENTS = [
    ["Пак дров", 1],
    ["Бутылка чистой воды", 1],
    ["Ягодный порошок", 3],
    ["Грибной целебный порошок", 3],
]


async def ensure_processing_book() -> None:
    """Создаёт книгу переработки, эксклюзивный рецепт настоя и предмет настоя (идемпотентно)."""
    conn = await get_db()
    book = await get_item_by_name(PROCESSING_BOOK_NAME)
    if not book:
        book_id = await add_item(
            name=PROCESSING_BOOK_NAME,
            description=("Книга для пилота: изучается после покупки. Открывает переработку грибов и ягод "
                         "(съедобных и ядовитых) и рецепт «Универсальный бодрящий настой»."),
            price=PROCESSING_BOOK_PRICE, sell_price=0, rarity=2, category="recipes", stock=-1,
            added_by=0, ap_cost=0, damage=0, heal=0, market_ok=0)
        await update_item(book_id, is_available=1)
    else:
        book_id = book["id"]
    if not await get_item_by_name(TONIC_RECIPE_NAME):
        tonic = await add_item(
            name=TONIC_RECIPE_NAME,
            description=f"Бодрящий настой: +{TONIC_AP} ОД при использовании. Передозировка даёт те же дебаффы, что и энергетик.",
            price=90, sell_price=45, rarity=2, category="consumable", stock=-1, added_by=0,
            ap_cost=TONIC_AP, damage=0, heal=0, market_ok=0)
        await update_item(tonic, is_available=0)
        cur = await conn.execute(
            "INSERT INTO recipes (name, description, result_item_name, result_quantity, required_expansion, "
            "required_level, ingredients, ap_cost, production_time, rarity, is_available) "
            "VALUES (?, ?, ?, 1, 'kitchen', 3, ?, 15, 45, 2, 1)",
            (TONIC_RECIPE_NAME, "Эксклюзивный рецепт книги «Обработка даров северного леса».",
             TONIC_RECIPE_NAME, json.dumps(TONIC_INGREDIENTS, ensure_ascii=False)))
        recipe_id = cur.lastrowid
        await conn.commit()
    else:
        recipe_row = await (await conn.execute(
            "SELECT id FROM recipes WHERE name = ?", (TONIC_RECIPE_NAME,))).fetchone()
        recipe_id = recipe_row["id"] if recipe_row else None
    if recipe_id:
        await set_recipe_book(book_id, [recipe_id])


BOOKSHELF_ITEM_NAME = "Книжный шкаф"
BOOKSHELF_PRICE = 600
BOOKSHELF_EXPANSION = "bookshelf"


async def ensure_bookshelf_item() -> None:
    """Книжный шкаф — расширение жилья (покупается в магазине, идемпотентно)."""
    if await get_item_by_name(BOOKSHELF_ITEM_NAME):
        return
    item_id = await add_item(
        name=BOOKSHELF_ITEM_NAME,
        description=("Книжный шкаф для жилья: книги рецептов кладутся сюда навсегда, "
                     "и их рецепты открыты пилоту (в том числе при переезде и улучшении жилья)."),
        price=BOOKSHELF_PRICE, sell_price=300, rarity=2, category="furniture", stock=-1,
        added_by=0, ap_cost=0, damage=0, heal=0, market_ok=0)
    await update_item(item_id, is_available=1)


async def has_bookshelf(user_id: int) -> bool:
    slots = await get_housing_slots(user_id)
    return any((s or {}).get("expansion_type") == BOOKSHELF_EXPANSION for s in slots.values())


async def list_bookshelf_books(user_id: int) -> list:
    """Книги, которые стоят на шкафу пилота (с описанием и рецептами)."""
    conn = await get_db()
    cur = await conn.execute(
        "SELECT i.id, i.name, i.description, i.photo_file_id FROM user_bookshelf s "
        "JOIN items i ON i.id = s.book_item_id WHERE s.user_id = ? ORDER BY s.placed_at", (user_id,))
    return await _book_cards(await cur.fetchall())


async def _book_cards(rows) -> list:
    """Карточки книг для шкафа и клановой библиотеки: название, описание, фото и рецепты."""
    cards = []
    for r in rows:
        recipes = [x["name"] for x in await get_recipe_book_recipes(r["id"])]
        cards.append({"id": r["id"], "name": r["name"], "description": r["description"],
                      "photo_file_id": r["photo_file_id"], "recipes": recipes})
    return cards


async def clan_library_book_cards(clan_id: int) -> list:
    """Книги, которые сданы в клановую библиотеку (карточки с фото и рецептами)."""
    conn = await get_db()
    cur = await conn.execute(
        "SELECT i.id, i.name, i.description, i.photo_file_id FROM clan_library_books c "
        "JOIN items i ON i.id = c.book_item_id WHERE c.clan_id = ? ORDER BY c.added_at", (clan_id,))
    return await _book_cards(await cur.fetchall())


async def place_book_on_shelf(user_id: int, book_item_id: int) -> tuple:
    """Кладёт книгу из инвентаря на книжный шкаф: книга уходит в шкаф навсегда, рецепты открываются."""
    book = await get_item(book_item_id)
    if not book or book.get("category") != "recipes" or not book["name"].startswith(BOOK_ITEM_PREFIX):
        return False, "Это не книга рецептов."
    if not await has_bookshelf(user_id):
        return False, "❌ Сначала купи книжный шкаф и поставь его в жильё."
    inv_row = await get_inventory_item(user_id, book_item_id)
    if not inv_row or (inv_row.get("quantity") or 0) < 1:
        return False, "❌ У тебя нет этой книги в инвентаре."
    conn = await get_db()
    cur = await conn.execute(
        "SELECT 1 FROM user_bookshelf WHERE user_id = ? AND book_item_id = ?", (user_id, book_item_id))
    if await cur.fetchone():
        return False, "❌ Эта книга уже стоит у тебя на шкафу."
    await conn.execute(
        "INSERT INTO user_bookshelf (user_id, book_item_id, placed_at) VALUES (?, ?, ?)",
        (user_id, book_item_id, time.time()))
    await conn.commit()
    await remove_inventory_item(user_id, book_item_id, 1)
    if book["name"] == PROCESSING_BOOK_NAME:
        for skill, _ in PROCESSING_RECIPE_SKILLS.values():
            await learn_processing_skill(user_id, skill)
    if book["name"] == CUTTING_BOOK_NAME:
        for skill in CUTTING_SKILLS:
            await learn_processing_skill(user_id, skill)
    if book["name"] == MUSH_BOOK_NAME:
        for skill in MUSH_SKILLS:
            await learn_processing_skill(user_id, skill)
    for recipe in await get_recipe_book_recipes(book_item_id):
        if not await has_user_recipe(user_id, recipe["id"]):
            await learn_recipe(user_id, recipe["id"])
    return True, f"📚 «{book['name'][len(BOOK_ITEM_PREFIX):]}» стоит на шкафу. Рецепты открыты навсегда."


async def bookshelf_unique_recipes(user_id: int) -> list:
    """Рецепты книг на шкафу, которых нет в магазине отдельным свитком (теряются при снятии шкафа)."""
    unique, seen = [], set()
    conn = await get_db()
    for b in await list_bookshelf_books(user_id):
        for r in await get_recipe_book_recipes(b["id"]):
            if r["id"] in seen:
                continue
            cur = await conn.execute("SELECT 1 FROM items WHERE name = ?", (RECIPE_ITEM_PREFIX + r["name"],))
            if not await cur.fetchone():
                seen.add(r["id"])
                unique.append(r)
    return unique


async def bookshelf_books_forget(user_id: int) -> int:
    """Шкаф снят: книги уходят вместе с ним. Уникальные рецепты книг забываются;
    базовые навыки переработки остаются. Возвращает число снятых книг."""
    conn = await get_db()
    books = await list_bookshelf_books(user_id)
    for r in await bookshelf_unique_recipes(user_id):
        await conn.execute("DELETE FROM user_recipes WHERE user_id = ? AND recipe_id = ?", (user_id, r["id"]))
    await conn.execute("DELETE FROM user_bookshelf WHERE user_id = ?", (user_id,))
    await conn.commit()
    return len(books)


async def clan_library_book_ids(clan_id: int) -> set:
    conn = await get_db()
    cur = await conn.execute(
        "SELECT book_item_id FROM clan_library_books WHERE clan_id = ?", (clan_id,))
    return {int(r["book_item_id"]) for r in await cur.fetchall()}


async def clan_has_processing_skill(clan_id: int, skill: str) -> bool:
    """Клановая библиотека открывает переработку всему клану (книга переработки внесена)."""
    if not clan_id:
        return False
    book = await get_item_by_name(PROCESSING_BOOK_NAME)
    if not book:
        return False
    return book["id"] in await clan_library_book_ids(clan_id)


CUTTING_BOOK_NAME = BOOK_ITEM_PREFIX + "Разделка рыбы и мяса"
CUTTING_BOOK_PRICE = 250  # решение владельца 2026-12-09: чуть меньше суммы (2×100 рецепты + эксклюзив)
SAUCE_STAKE_NAME = "Рыбный стейк с грибным соусом"
SAUCE_STAKE_HEAL = 70
SAUCE_STAKE_REGEN_PCT = 43  # 43% от 70 = 30 HP, тики 15/10/5 за 3 хода (линейное затухание)
SAUCE_STAKE_REGEN_TURNS = 3
SAUCE_STAKE_INGREDIENTS = [
    ["Рыбное филе", 1], ["Соль", 1], ["Грибной целебный порошок", 2], ["Мука", 1], ["Пак дров", 1],
]
CUTTING_SKILLS = ("fish_cut", "meat_cut")


async def ensure_cutting_book() -> None:
    """Книга разделки для клановой библиотеки + эксклюзивный рецепт «Рыбный стейк с грибным соусом»."""
    conn = await get_db()
    if not await get_item_by_name(SAUCE_STAKE_NAME):
        item_id = await add_item(
            name=SAUCE_STAKE_NAME,
            description="Рыбный стейк с грибным соусом: лечит 70 HP и даёт затухающую регенерацию на 3 хода в бою.",
            price=0, sell_price=60, rarity=3, category="consumable", stock=-1, added_by=0,
            ap_cost=0, damage=0, heal=SAUCE_STAKE_HEAL, market_ok=1)
        await update_item(item_id, is_available=0, regen=SAUCE_STAKE_REGEN_PCT,
                          regen_turns=SAUCE_STAKE_REGEN_TURNS)
    recipe = await (await conn.execute(
        "SELECT id FROM recipes WHERE name = ?", (SAUCE_STAKE_NAME,))).fetchone()
    if recipe:
        await conn.execute("UPDATE recipes SET ingredients = ? WHERE id = ?",
                           (json.dumps(SAUCE_STAKE_INGREDIENTS, ensure_ascii=False), recipe["id"]))
        await conn.commit()
    if not recipe:
        cur = await conn.execute(
            "INSERT INTO recipes (name, description, result_item_name, result_quantity, required_expansion, "
            "required_level, ingredients, ap_cost, production_time, rarity, is_available) "
            "VALUES (?, ?, ?, 1, 'kitchen', 2, ?, 10, 30, 3, 1)",
            (SAUCE_STAKE_NAME, "Эксклюзивный рецепт книги «Разделка рыбы и мяса».", SAUCE_STAKE_NAME,
             json.dumps(SAUCE_STAKE_INGREDIENTS, ensure_ascii=False)))
        recipe_id = cur.lastrowid
        await conn.commit()
    else:
        recipe_id = recipe["id"]
    book = await get_item_by_name(CUTTING_BOOK_NAME)
    if not book:
        book_id = await add_item(
            name=CUTTING_BOOK_NAME,
            description=("Книга для пилота: изучается на книжном шкафу. Открывает разделку рыбы и мяса на кухне "
                         "и рецепт «Рыбный стейк с грибным соусом». Внесённая в клановую библиотеку — доступна всему клану."),
            price=CUTTING_BOOK_PRICE, sell_price=0, rarity=3, category="recipes", stock=-1,
            added_by=0, ap_cost=0, damage=0, heal=0, market_ok=0)
        await update_item(book_id, is_available=1)
    else:
        book_id = book["id"]
    await set_recipe_book(book_id, [recipe_id])


async def cutting_book_learned(user_id: int) -> bool:
    """Книга разделки выучена: открыты оба навыка разделки и эксклюзивный рецепт."""
    for skill in CUTTING_SKILLS:
        if not await has_processing_skill(user_id, skill):
            return False
    book = await get_item_by_name(CUTTING_BOOK_NAME)
    if not book:
        return False
    for r in await get_recipe_book_recipes(book["id"]):
        if not await has_user_recipe(user_id, r["id"]):
            return False
    return True


MUSH_BOOK_NAME = BOOK_ITEM_PREFIX + "Основы грибной кухни Том 1"
MUSH_BOOK_PRICE = 350  # решение владельца 2026-12-09
MUSH_SKILLS = ("mush_cut",)
MUSH_SOTE_NAME = "Грибное соте с дикими ягодами"
MUSH_SOTE_HEAL = 65
MUSH_SOTE_REGEN_PCT = 46  # 46% от 65 = 30 HP, тики 15/10/5
MUSH_SOTE_REGEN_TURNS = 3
MUSH_BOOK_DISHES = ("Обычное рагу из грибов", "Грибное жаркое", "Грибное карпачо")
MUSH_SOTE_INGREDIENTS = [
    ["Грибные дольки", 1], ["Соль", 1], ["Мука", 1], ["Ягодный порошок", 2],
    ["Бутылка чистой воды", 1], ["Пак дров", 1],
]


async def ensure_mushroom_book() -> None:
    """Книга «Основы грибной кухни Том 1»: три блюда из грибных расходников и эксклюзивное соте."""
    conn = await get_db()
    if not await get_item_by_name(MUSH_SOTE_NAME):
        item_id = await add_item(
            name=MUSH_SOTE_NAME,
            description="Грибное соте с дикими ягодами: лечит 65 HP и даёт затухающую регенерацию на 3 хода в бою.",
            price=0, sell_price=60, rarity=3, category="consumable", stock=-1, added_by=0,
            ap_cost=0, damage=0, heal=MUSH_SOTE_HEAL, market_ok=1)
        await update_item(item_id, is_available=0, regen=MUSH_SOTE_REGEN_PCT,
                          regen_turns=MUSH_SOTE_REGEN_TURNS)
    await conn.execute(
        "UPDATE items SET heal = ?, regen = ?, regen_turns = ? WHERE name = ?",
        (MUSH_SOTE_HEAL, MUSH_SOTE_REGEN_PCT, MUSH_SOTE_REGEN_TURNS, MUSH_SOTE_NAME))
    recipe = await (await conn.execute("SELECT id FROM recipes WHERE name = ?", (MUSH_SOTE_NAME,))).fetchone()
    if not recipe:
        cur = await conn.execute(
            "INSERT INTO recipes (name, description, result_item_name, result_quantity, required_expansion, "
            "required_level, ingredients, ap_cost, production_time, rarity, is_available) "
            "VALUES (?, ?, ?, 1, 'kitchen', 2, ?, 10, 30, 3, 1)",
            (MUSH_SOTE_NAME, "Эксклюзивный рецепт книги «Основы грибной кухни».", MUSH_SOTE_NAME,
             json.dumps(MUSH_SOTE_INGREDIENTS, ensure_ascii=False)))
        sote_id = cur.lastrowid
        await conn.commit()
    else:
        sote_id = recipe["id"]
    book_recipe_ids = [sote_id]
    for name in MUSH_BOOK_DISHES:
        row = await (await conn.execute("SELECT id FROM recipes WHERE name = ?", (name,))).fetchone()
        if row:
            book_recipe_ids.append(row["id"])
    book = await get_item_by_name(MUSH_BOOK_NAME)
    if not book:
        book_id = await add_item(
            name=MUSH_BOOK_NAME,
            description=("Книга для пилота: изучается на книжном шкафу. Открывает три блюда из грибных расходников "
                         "и рецепт «Грибное соте с дикими ягодами». В клановой библиотеке — доступна всему клану."),
            price=MUSH_BOOK_PRICE, sell_price=0, rarity=3, category="recipes", stock=-1,
            added_by=0, ap_cost=0, damage=0, heal=0, market_ok=0)
        await update_item(book_id, is_available=1)
    else:
        book_id = book["id"]
    await set_recipe_book(book_id, book_recipe_ids)


FISH_BOOK_NAME = BOOK_ITEM_PREFIX + "Основы рыбной кухни Севера"
MEAT_BOOK_NAME = BOOK_ITEM_PREFIX + "Основы мясной кухни Севера"
THEMED_BOOKS = {
    FISH_BOOK_NAME: {
        "price": 350,
        "description": ("Книга для пилота: изучается на книжном шкафу. Открывает три базовых рыбных блюда "
                        "и рецепт «Филе северной рыбы в ягодной вуали»."),
        "base": ("Жареные рыбные ломтики", "Рыбный стейк", "Изысканный рыбный стейк"),
        "exclusive": {"name": "Филе северной рыбы в ягодной вуали", "heal": 90, "regen_pct": 33,
                      "ingredients": [["Рыбное филе", 1], ["Соль", 1], ["Мука", 1], ["Бутылка чистой воды", 1],
                                      ["Ягодный порошок", 2], ["Пак дров", 1]],
                      "ap": 10, "time": 30, "rarity": 3},
    },
    MEAT_BOOK_NAME: {
        "price": 350,
        "description": ("Книга для пилота: изучается на книжном шкафу. Открывает три базовых мясных блюда "
                        "и рецепт «Северный гриль в ягодно-грибной глазури»."),
        "base": ("Жареные мясные ломтики", "Мясной стейк", "Изысканный мясной стейк"),
        "exclusive": {"name": "Северный гриль в ягодно-грибной глазури", "heal": 75, "regen_pct": 40,
                      "ingredients": [["Мясное филе", 1], ["Ягодный порошок", 1], ["Бутылка чистой воды", 1],
                                      ["Мука", 1], ["Соль", 1], ["Грибные кубики", 1], ["Пак дров", 1]],
                      "ap": 12, "time": 40, "rarity": 3},
    },
}


async def ensure_themed_books() -> None:
    """Книги «Основы рыбной/мясной кухни Севера»: три базовых блюда и эксклюзивное блюдо с регенерацией."""
    conn = await get_db()
    for book_name, spec in THEMED_BOOKS.items():
        ex = spec["exclusive"]
        if not await get_item_by_name(ex["name"]):
            item_id = await add_item(
                name=ex["name"], description=f"{ex['name']}: лечит {ex['heal']} HP и даёт затухающую регенерацию на 3 хода.",
                price=0, sell_price=80, rarity=ex["rarity"], category="consumable", stock=-1, added_by=0,
                ap_cost=0, damage=0, heal=ex["heal"], market_ok=1)
            await update_item(item_id, is_available=0, regen=ex["regen_pct"], regen_turns=3)
        recipe = await (await conn.execute("SELECT id FROM recipes WHERE name = ?", (ex["name"],))).fetchone()
        if not recipe:
            cur = await conn.execute(
                "INSERT INTO recipes (name, description, result_item_name, result_quantity, required_expansion, "
                "required_level, ingredients, ap_cost, production_time, rarity, is_available) "
                "VALUES (?, ?, ?, 1, 'kitchen', 2, ?, ?, ?, ?, 1)",
                (ex["name"], f"Эксклюзивный рецепт книги «{book_name[len(BOOK_ITEM_PREFIX):]}».", ex["name"],
                 json.dumps(ex["ingredients"], ensure_ascii=False), ex["ap"], ex["time"], ex["rarity"]))
            ex_id = cur.lastrowid
            await conn.commit()
        else:
            ex_id = recipe["id"]
        ids = [ex_id]
        for base in spec["base"]:
            row = await (await conn.execute("SELECT id FROM recipes WHERE name = ?", (base,))).fetchone()
            if row:
                ids.append(row["id"])
        book = await get_item_by_name(book_name)
        if not book:
            book_id = await add_item(
                name=book_name, description=spec["description"], price=spec["price"], sell_price=0,
                rarity=3, category="recipes", stock=-1, added_by=0, ap_cost=0, damage=0, heal=0, market_ok=0)
            await update_item(book_id, is_available=1)
        else:
            book_id = book["id"]
        await set_recipe_book(book_id, ids)


async def themed_book_learned(user_id: int, book_name: str) -> bool:
    """Тематическая книга выучена: все её рецепты открыты пилоту."""
    book = await get_item_by_name(book_name)
    if not book:
        return False
    for r in await get_recipe_book_recipes(book["id"]):
        if not await has_user_recipe(user_id, r["id"]):
            return False
    return True


async def mushroom_book_learned(user_id: int) -> bool:
    """Книга грибов выучена: открыт навык разделки грибов и все рецепты книги."""
    for skill in MUSH_SKILLS:
        if not await has_processing_skill(user_id, skill):
            return False
    book = await get_item_by_name(MUSH_BOOK_NAME)
    if not book:
        return False
    for r in await get_recipe_book_recipes(book["id"]):
        if not await has_user_recipe(user_id, r["id"]):
            return False
    return True


async def clan_has_cutting_skill(clan_id: int, skill: str) -> bool:
    """Клановая библиотека открывает разделку всему клану: рыба/мясо — книгой разделки, грибы — книгой грибов."""
    if not clan_id or skill not in CUTTING_SKILLS + MUSH_SKILLS:
        return False
    book = await get_item_by_name(MUSH_BOOK_NAME if skill in MUSH_SKILLS else CUTTING_BOOK_NAME)
    if not book:
        return False
    return book["id"] in await clan_library_book_ids(clan_id)


async def processing_book_learned(user_id: int) -> bool:
    """Книга переработки «выучена» (можно не покупать снова), если открыты все её навыки и рецепт."""
    book = await get_item_by_name(PROCESSING_BOOK_NAME)
    if not book:
        return False
    for skill, _ in PROCESSING_RECIPE_SKILLS.values():
        if not await has_processing_skill(user_id, skill):
            return False
    for r in await get_recipe_book_recipes(book["id"]):
        if not await has_user_recipe(user_id, r["id"]):
            return False
    return True


async def has_processing_skill(user_id: int, skill: str) -> bool:
    conn = await get_db()
    cur = await conn.execute(
        "SELECT 1 FROM user_processing_skills WHERE user_id = ? AND skill = ?", (user_id, skill))
    return await cur.fetchone() is not None


async def learn_processing_skill(user_id: int, skill: str) -> None:
    conn = await get_db()
    await conn.execute(
        "INSERT OR IGNORE INTO user_processing_skills (user_id, skill) VALUES (?, ?)", (user_id, skill))
    await conn.commit()


async def learn_recipe_from_item(user_id: int, item_id: int):
    """Использование предмета-рецепта: открывает рецепт(ы) навсегда.

    Поддерживает два вида носителей в категории 'recipes':
    - свиток «Рецепт: <название>» — один рецепт, ищется по имени;
    - книга «Книга рецептов: <название>» — набор из `recipe_book_items`,
      открывает все рецепты книги, которые ещё не выучены и не скрыты.
    Возвращает (ok, сообщение). Предмет списывается из инвентаря только если
    реально открылся хотя бы один рецепт.
    """
    item = await get_item(item_id)
    if not item or item.get('category') != 'recipes':
        return False, "Это не рецепт."
    inv_row = await get_inventory_item(user_id, item_id)
    if not inv_row or (inv_row.get('quantity') or 0) < 1:
        return False, "У тебя нет этого рецепта в инвентаре."

    if item['name'] in PROCESSING_RECIPE_SKILLS or item['name'] in CUT_RECIPE_SKILLS:
        skill, _ = (PROCESSING_RECIPE_SKILLS.get(item['name']) or CUT_RECIPE_SKILLS[item['name']])
        if await has_processing_skill(user_id, skill):
            return False, "Этот рецепт переработки уже изучен."
        await learn_processing_skill(user_id, skill)
        await remove_inventory_item(user_id, item_id, 1)
        return True, f"Изучено: {item['name'][len(RECIPE_ITEM_PREFIX):]}."

    if item['name'] == PROCESSING_BOOK_NAME:
        if await processing_book_learned(user_id):
            return False, "Эта книга уже выучена."
        return await place_book_on_shelf(user_id, item_id)
    if item['name'] == CUTTING_BOOK_NAME:
        if await cutting_book_learned(user_id):
            return False, "Эта книга уже выучена."
        return await place_book_on_shelf(user_id, item_id)
    if item['name'] == MUSH_BOOK_NAME:
        if await mushroom_book_learned(user_id):
            return False, "Эта книга уже выучена."
        return await place_book_on_shelf(user_id, item_id)

    if item['name'] in THEMED_BOOKS:
        if await themed_book_learned(user_id, item['name']):
            return False, "Эта книга уже выучена."
        return await place_book_on_shelf(user_id, item_id)

    book_recipes = await get_recipe_book_recipes(item_id)
    if not book_recipes and item['name'].startswith(BOOK_ITEM_PREFIX):
        return False, "В этой книге нет рецептов — предмет испорчен."
    if book_recipes:
        learned, already = [], []
        for recipe in book_recipes:
            if await has_user_recipe(user_id, recipe['id']):
                already.append(recipe['name'])
                continue
            await learn_recipe(user_id, recipe['id'])
            learned.append(recipe['name'])
        if not learned:
            return False, "Все рецепты из этой книги уже выучены или недоступны."
        await remove_inventory_item(user_id, item_id, 1)
        await log_activity(
            user_id, "recipe_learn",
            f"Выучил по книге «{item['name']}»: {', '.join(learned)}")
        msg = f"📖 Ты выучил рецепты: {', '.join(learned)}."
        if already:
            msg += f"\n(уже были: {', '.join(already)})"
        return True, msg

    recipe_name = item['name']
    if recipe_name.startswith(RECIPE_ITEM_PREFIX):
        recipe_name = recipe_name[len(RECIPE_ITEM_PREFIX):]
    conn = await get_db()
    # Свиток работает, даже если рецепт скрыт из магазина: скрытие — про витрину.
    cursor = await conn.execute("SELECT * FROM recipes WHERE name = ?", (recipe_name,))
    recipe = await cursor.fetchone()
    if not recipe:
        return False, "Рецепт не найден."
    if await has_user_recipe(user_id, recipe['id']):
        return False, f"Рецепт «{recipe['name']}» уже выучен."
    await learn_recipe(user_id, recipe['id'])
    await remove_inventory_item(user_id, item_id, 1)
    await log_activity(user_id, "recipe_learn", f"Выучил рецепт «{recipe['name']}»")
    # Хук «Чтящий Предков» (Фаза 4): рецепты — часть набора.
    try:
        if await has_user_recipe(user_id, recipe['id']):
            await check_fire_keeper(user_id)
    except Exception:
        pass
    return True, f"📜 Ты выучил рецепт «{recipe['name']}»! Теперь он доступен в крафте."


async def ensure_user_recipes_backfill():
    """Разово открывает все рецепты существующим игрокам.

    До введения магазинных рецептов все они были доступны всем пилотам сразу;
    после ввода — только покупка/лут/использование. Чтобы не отнимать уже
    привычный крафт, при первом запуске фичи рецепты открываются всем текущим
    пользователям. Новые игроки рецепты не получают.
    """
    conn = await get_db()
    cursor = await conn.execute("SELECT COUNT(*) AS c FROM user_recipes")
    total = await cursor.fetchone()
    if total and total['c'] > 0:
        return False
    rc = await conn.execute("SELECT id FROM recipes")
    recipe_ids = [r['id'] for r in await rc.fetchall()]
    if not recipe_ids:
        return False
    uc = await conn.execute("SELECT user_id FROM users")
    user_ids = [u['user_id'] for u in await uc.fetchall()]
    if not user_ids:
        return False
    pairs = [(uid, rid) for uid in user_ids for rid in recipe_ids]
    await conn.executemany(
        "INSERT OR IGNORE INTO user_recipes (user_id, recipe_id) VALUES (?, ?)", pairs)
    await conn.commit()
    return True


def location_glade_photo(loc):
    if not loc:
        return None
    if isinstance(loc, dict):
        return loc.get('glade_photo') or None
    try:
        return loc['glade_photo']
    except Exception:
        try:
            return dict(loc).get('glade_photo')
        except Exception:
            return None


def location_clearing_photo(loc):
    if not loc:
        return None
    if isinstance(loc, dict):
        return loc.get('clearing_photo') or None
    try:
        return loc['clearing_photo']
    except Exception:
        try:
            return dict(loc).get('clearing_photo')
        except Exception:
            return None

async def _backfill_clan_member_roles():
    """Синхронизирует роли членов клана с главой клана (leader_id)."""
    try:
        conn = await get_db()
        await conn.execute(
            "UPDATE clan_members SET role = 'leader' WHERE role <> 'leader' AND EXISTS ("
            "SELECT 1 FROM clans WHERE clans.id = clan_members.clan_id AND clans.leader_id = clan_members.user_id"
            ")"
        )
        await conn.execute(
            "UPDATE clan_members SET role = 'member' WHERE role = 'leader' AND NOT EXISTS ("
            "SELECT 1 FROM clans WHERE clans.id = clan_members.clan_id AND clans.leader_id = clan_members.user_id"
            ")"
        )
        await conn.commit()
    except Exception:
        pass


async def get_clan_member_role(clan_id: int, user_id: int) -> str:
    conn = await get_db()
    cur = await conn.execute(
        "SELECT role FROM clan_members WHERE clan_id = ? AND user_id = ?",
        (clan_id, user_id))
    row = await cur.fetchone()
    if not row:
        return ''
    return (row['role'] or 'member').strip().lower()


async def get_clan_member_roles(clan_id: int) -> dict:
    """{user_id: role} по всем членам клана (для экрана иерархии)."""
    conn = await get_db()
    cur = await conn.execute(
        "SELECT user_id, role FROM clan_members WHERE clan_id = ?", (clan_id,))
    out = {}
    for r in await cur.fetchall():
        out[int(r['user_id'])] = (r['role'] or 'member').strip().lower()
    return out


async def set_clan_member_role(clan_id: int, user_id: int, role: str) -> bool:
    """Назначает роль члену клана.

    seneschal/banner/elder — эксклюзивные должности: носитель прежний
    автоматически понижается до 'member'. 'leader' идёт через set_clan_leader.
    """
    import config as _config
    role = (role or '').strip().lower()
    # 'leader' смена через set_clan_leader (перекидывает роль автоматически)
    if role == 'leader' or role not in getattr(_config, 'CLAN_ROLES', {}):
        return False
    conn = await get_db()
    cur = await conn.execute(
        "SELECT 1 FROM clan_members WHERE clan_id = ? AND user_id = ?",
        (clan_id, user_id))
    if not await cur.fetchone():
        return False
    # эксклюзивность должности
    await conn.execute(
        "UPDATE clan_members SET role = 'member' WHERE clan_id = ? AND role = ? AND user_id <> ?",
        (clan_id, role, user_id))
    cur = await conn.execute(
        "UPDATE clan_members SET role = ? WHERE clan_id = ? AND user_id = ?",
        (role, clan_id, user_id))
    await conn.commit()
    return cur.rowcount > 0


async def can_manage_clan_hall(clan_id: int, user_id: int) -> bool:
    """Право управлять клан-холлом (выбор/старт/отмена стройки, расширения)."""
    clan = await get_clan(clan_id)
    if not clan or clan['kind'] != 'clan':
        return False
    role = await get_clan_member_role(clan_id, user_id)
    if role in ('leader', 'seneschal'):
        return True
    # fallback на главу клана
    return bool(clan['leader_id'] and int(clan['leader_id']) == int(user_id))


async def can_withdraw_clan_storage(clan_id: int, user_id: int) -> bool:
    """Вывод со склада клана — только глава клана."""
    clan = await get_clan(clan_id)
    if not clan or clan['kind'] != 'clan':
        return False
    role = await get_clan_member_role(clan_id, user_id)
    if role == 'leader':
        return True
    return bool(clan['leader_id'] and int(clan['leader_id']) == int(user_id))


async def can_harvest_clan_garden(clan_id: int, user_id: int) -> bool:
    """Сбор урожая в клановом саду — лидер или офицер клана."""
    clan = await get_clan(clan_id)
    if not clan or clan['kind'] != 'clan':
        return False
    role = await get_clan_member_role(clan_id, user_id)
    if role in ('leader', 'seneschal'):
        return True
    return bool(clan['leader_id'] and int(clan['leader_id']) == int(user_id))


async def get_clan_building(clan_id: int):
    conn = await get_db()
    cur = await conn.execute("SELECT * FROM clan_buildings WHERE clan_id = ?", (clan_id,))
    return await cur.fetchone()


async def get_all_clan_buildings() -> list:
    """Все здания кланов (для админ-менеджера картинок). Пропускают и без статуса."""
    conn = await get_db()
    cur = await conn.execute(
        "SELECT b.*, c.name AS clan_name FROM clan_buildings b "
        "JOIN clans c ON c.id = b.clan_id WHERE c.kind = 'clan' "
        "ORDER BY c.name COLLATE NOCASE")
    return await cur.fetchall()


async def ensure_clan_building(clan_id: int):
    conn = await get_db()
    await conn.execute(
        "INSERT OR IGNORE INTO clan_buildings (clan_id, status) VALUES (?, 'choosing')",
        (clan_id,))
    await conn.commit()
    return await get_clan_building(clan_id)


async def get_clan_construction_photo() -> str | None:
    """Общая картинка-заглушка стройки кланового здания (file_id из settings)."""
    conn = await get_db()
    cur = await conn.execute(
        "SELECT value FROM settings WHERE key = 'clan_construction_photo'")
    row = await cur.fetchone()
    val = (row['value'] or '').strip() if row and row['value'] else ''
    return val or None


async def set_clan_construction_photo(photo_file_id: str | None) -> None:
    """Установить или сбросить общую картинку-заглушку стройки."""
    conn = await get_db()
    if photo_file_id:
        await conn.execute(
            "INSERT OR REPLACE INTO settings (key, value) VALUES ('clan_construction_photo', ?)",
            (photo_file_id.strip(),))
    else:
        await conn.execute("DELETE FROM settings WHERE key = 'clan_construction_photo'")
    await conn.commit()


# --- Картинки расширений клан-холла (Фаза 8) ---
def clan_expansion_photo_key(exp_type: str) -> str:
    """Ключ settings для индивидуальной картинки расширения."""
    return f"clanh_exp_photo_{exp_type}"


async def get_clan_expansion_photo(exp_type: str) -> str | None:
    """Индивидуальная картинка экрана расширения (file_id из settings или None)."""
    conn = await get_db()
    cur = await conn.execute(
        "SELECT value FROM settings WHERE key = ?",
        (clan_expansion_photo_key(exp_type),))
    row = await cur.fetchone()
    val = (row['value'] or '').strip() if row and row['value'] else ''
    return val or None


async def set_clan_expansion_photo(exp_type: str, photo_file_id: str | None) -> None:
    """Установить/сбросить картинку расширения (None — удалить ключ)."""
    conn = await get_db()
    key = clan_expansion_photo_key(exp_type)
    if photo_file_id:
        await conn.execute(
            "INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)",
            (key, photo_file_id.strip()))
    else:
        await conn.execute("DELETE FROM settings WHERE key = ?", (key,))
    await conn.commit()


CLAN_BUILDING_PHOTO_KEYS = ("dawn", "day", "sunset", "night")


async def set_clan_building_photo(clan_id: int, photo_file_id: str | None):
    """Установить или сбросить индивидуальную картинку готового здания клана (legacy-слот)."""
    await ensure_clan_building(clan_id)
    conn = await get_db()
    await conn.execute(
        """UPDATE clan_buildings SET building_photo_file_id = ?, updated_at = datetime('now')
           WHERE clan_id = ?""",
        (photo_file_id, clan_id))
    await conn.commit()


async def update_clan_building_photos(clan_id: int, photos: dict):
    """Задать file_id картинок здания клана по времени суток (ключи CLAN_BUILDING_PHOTO_KEYS).

    Передавай только меняемые ключи (частичное обновление), None очищает.
    """
    await ensure_clan_building(clan_id)
    conn = await get_db()
    cur = await conn.execute(
        "SELECT photo_dawn, photo_day, photo_sunset, photo_night "
        "FROM clan_buildings WHERE clan_id = ?",
        (clan_id,))
    row = await cur.fetchone()
    cur_vals = {k: (row[f"photo_{k}"] if row else None) for k in CLAN_BUILDING_PHOTO_KEYS}
    cur_vals.update({k: v for k, v in photos.items() if k in CLAN_BUILDING_PHOTO_KEYS})
    await conn.execute(
        "UPDATE clan_buildings SET photo_dawn = ?, photo_day = ?, photo_sunset = ?, "
        "photo_night = ?, updated_at = datetime('now') WHERE clan_id = ?",
        (cur_vals["dawn"], cur_vals["day"], cur_vals["sunset"], cur_vals["night"], clan_id))
    await conn.commit()


async def set_clan_building_choice(clan_id: int, building_type: str,
                                   required_json: str, price_nm: int):
    await ensure_clan_building(clan_id)
    conn = await get_db()
    await conn.execute(
        """UPDATE clan_buildings SET building_type = ?, target_type = NULL, status = 'funding',
           required_json = ?, price_nm = ?, chosen_at = datetime('now'),
           started_at = NULL, completes_at = NULL, updated_at = datetime('now')
           WHERE clan_id = ?""",
        (building_type, required_json, int(price_nm), clan_id))
    await conn.commit()


CLAN_BUILDING_CHAIN = ("house", "manor", "castle")


def next_clan_building_type(current: str | None) -> str | None:
    """Следующий уровень здания по цепочке house → manor → castle (или None)."""
    try:
        idx = CLAN_BUILDING_CHAIN.index(current or "")
    except ValueError:
        return None
    if idx + 1 >= len(CLAN_BUILDING_CHAIN):
        return None
    return CLAN_BUILDING_CHAIN[idx + 1]


async def has_clan_project_contributions(clan_id: int) -> bool:
    """Были ли вклады в склад после выбора текущего проекта (chosen_at)."""
    b = await get_clan_building(clan_id)
    if not b or not b['chosen_at']:
        return False
    conn = await get_db()
    cur = await conn.execute(
        "SELECT 1 FROM clan_build_contrib WHERE clan_id = ? AND created_at >= ? LIMIT 1",
        (clan_id, b['chosen_at']))
    return (await cur.fetchone()) is not None


async def choose_clan_building(clan_id: int, user_id: int,
                               building_type: str) -> tuple[bool, str]:
    """Выбор типа здания главой клана (фиксирует снимок required_json и price_nm)."""
    if not await can_manage_clan_hall(clan_id, user_id):
        return False, "❌ Выбирать проект здания может только глава клана."
    btypes = getattr(config, "CLAN_BUILDING_TYPES", {})
    if building_type not in btypes:
        return False, "❌ Неизвестный тип здания."
    b = await ensure_clan_building(clan_id)
    if b['status'] not in ('choosing', 'funding'):
        return False, "❌ Здание уже строится или построено."
    if b['status'] == 'funding' and await has_clan_project_contributions(clan_id):
        return False, "❌ В проект уже внесены ресурсы — сначала отмени сбор или заверши стройку."
    cfg = btypes[building_type]
    req_json = json.dumps(cfg.get('required') or {}, ensure_ascii=False)
    price_nm = int(cfg.get('price_nm') or 0)
    await set_clan_building_choice(clan_id, building_type, req_json, price_nm)
    return True, f"✅ Выбран проект: «{cfg['name']}». Можно собирать ресурсы!"


async def choose_clan_upgrade(clan_id: int, user_id: int) -> tuple[bool, str]:
    """Выбор улучшения построенного здания до следующего уровня (вариант A).

    Строка остаётся одна: `building_type` — текущий уровень, `target_type` —
    цель. Снимок требований и цены фиксируется по целевому уровню.
    """
    if not await can_manage_clan_hall(clan_id, user_id):
        return False, "❌ Улучшать здание может только глава клана."
    b = await ensure_clan_building(clan_id)
    if b['status'] != 'built' or not b['building_type']:
        return False, "❌ Улучшать можно только построенное здание."
    target = next_clan_building_type(b['building_type'])
    if not target:
        return False, "❌ Здание уже улучшено до максимального уровня."
    btypes = getattr(config, "CLAN_BUILDING_TYPES", {})
    tcfg = btypes.get(target)
    if not tcfg:
        return False, "❌ Неизвестный тип здания."
    req_json = json.dumps(tcfg.get('required') or {}, ensure_ascii=False)
    price_nm = int(tcfg.get('price_nm') or 0)
    conn = await get_db()
    await conn.execute(
        """UPDATE clan_buildings SET target_type = ?, status = 'upgrade_funding',
           required_json = ?, price_nm = ?, chosen_at = datetime('now'),
           started_at = NULL, completes_at = NULL, updated_at = datetime('now')
           WHERE clan_id = ?""",
        (target, req_json, price_nm, clan_id))
    await conn.commit()
    return True, f"⬆️ Выбрано улучшение до «{tcfg['name']}». Можно собирать ресурсы!"


async def cancel_clan_building_funding(clan_id: int):
    conn = await get_db()
    await conn.execute(
        """UPDATE clan_buildings SET building_type = NULL, target_type = NULL,
           status = 'choosing', required_json = NULL, price_nm = 0,
           chosen_at = NULL, started_at = NULL, completes_at = NULL,
           updated_at = datetime('now') WHERE clan_id = ?""",
        (clan_id,))
    await conn.commit()


async def cancel_clan_upgrade(clan_id: int):
    """Отмена сбора на улучшение: здание остаётся на текущем уровне (`built`)."""
    conn = await get_db()
    await conn.execute(
        """UPDATE clan_buildings SET target_type = NULL, status = 'built',
           required_json = NULL, price_nm = 0, chosen_at = NULL,
           started_at = NULL, completes_at = NULL,
           updated_at = datetime('now') WHERE clan_id = ?""",
        (clan_id,))
    await conn.commit()


async def cancel_clan_building(clan_id: int, user_id: int) -> tuple[bool, str]:
    """Отмена выбранного проекта/улучшения (ресурсы остаются на складе)."""
    if not await can_manage_clan_hall(clan_id, user_id):
        return False, "❌ Отменить проект может только глава клана."
    b = await ensure_clan_building(clan_id)
    if b['status'] == 'upgrade_funding':
        await cancel_clan_upgrade(clan_id)
        return True, "↩️ Улучшение отменено. Все внесённые ресурсы остались на складе клана."
    if b['status'] != 'funding':
        return False, "❌ Отменить проект можно только на этапе сбора ресурсов."
    await cancel_clan_building_funding(clan_id)
    return True, "↩️ Сбор отменён. Все внесённые ресурсы остались на складе клана."


async def get_clan_project_progress(clan_id: int,
                                    required: dict | None = None) -> tuple[list[dict], bool]:
    """Прогресс по ресурсам проекта: список {name, item_id, need, have, ok} и флаг all_ok."""
    if required is None:
        b = await get_clan_building(clan_id)
        try:
            required = json.loads((b['required_json'] if b else None) or "{}")
        except Exception:
            required = {}
    rows = []
    all_ok = bool(required)
    for name, need in (required or {}).items():
        need = int(need or 0)
        if need <= 0:
            continue
        item = await get_item_by_name(name)
        item_id = item['id'] if item else None
        have = await get_clan_storage_qty(clan_id, item_id) if item_id else 0
        ok = have >= need
        if not ok:
            all_ok = False
        rows.append({
            "name": name,
            "item_id": item_id,
            "need": need,
            "have": have,
            "ok": ok,
        })
    return rows, all_ok


async def start_clan_building(clan_id: int, completes_at: str):
    conn = await get_db()
    await conn.execute(
        """UPDATE clan_buildings SET status = 'building', started_at = datetime('now'),
           completes_at = ?, updated_at = datetime('now') WHERE clan_id = ?""",
        (completes_at, clan_id))
    await conn.commit()


async def start_clan_upgrading(clan_id: int, target_type: str, required_json: str,
                               price_nm: int, completes_at: str):
    conn = await get_db()
    await conn.execute(
        """UPDATE clan_buildings SET target_type = ?, status = 'upgrading',
           required_json = ?, price_nm = ?, started_at = datetime('now'),
           completes_at = ?, updated_at = datetime('now') WHERE clan_id = ?""",
        (target_type, required_json, price_nm, completes_at, clan_id))
    await conn.commit()


async def deduct_clan_storage_items(clan_id: int, items: dict):
    conn = await get_db()
    for item_id, need in items.items():
        if need <= 0:
            continue
        await conn.execute(
            """UPDATE clan_storage SET qty = MAX(0, qty - ?), updated_at = datetime('now')
               WHERE clan_id = ? AND item_id = ?""",
            (need, clan_id, int(item_id)))
    await conn.commit()


async def start_clan_building_project(clan_id: int, user_id: int,
                                      skip_resources: bool = False) -> tuple[bool, str, dict | None]:
    """Старт строительства здания главой клана.

    Два способа оплаты:
    - обычный: на складе клана собраны все ресурсы проекта, с главы списывается
      базовый `price_nm`, ресурсы со склада списываются ровно по норме;
    - без ресурсов (`skip_resources=True`): склад клана не трогаем, глава платит
      `price_nm × config.CLAN_BUILDING_NO_RESOURCES_MULT` (двойная цена).
    """
    if not await can_manage_clan_hall(clan_id, user_id):
        return False, "❌ Запустить стройку может только глава клана.", None
    b = await ensure_clan_building(clan_id)
    if b['status'] not in ('funding', 'upgrade_funding'):
        return False, "❌ Проект здания не находится на этапе сбора ресурсов.", None
    is_upgrade = b['status'] == 'upgrade_funding'
    btypes = getattr(config, "CLAN_BUILDING_TYPES", {})
    if is_upgrade:
        btype = b['target_type']
        current_type = b['building_type']
        if not btype or not current_type or btype not in btypes or current_type not in btypes:
            return False, "❌ Неизвестный тип здания.", None
    else:
        btype = b['building_type']
        current_type = btype
        if not btype or btype not in btypes:
            return False, "❌ Неизвестный тип здания.", None

    price_base = int(b['price_nm'] or 0)
    mult = int(getattr(config, "CLAN_BUILDING_NO_RESOURCES_MULT", 2) or 2)
    progress = []
    if skip_resources:
        price_nm = price_base * mult
    else:
        try:
            required = json.loads(b['required_json'] or "{}")
        except Exception:
            required = {}
        progress, all_ok = await get_clan_project_progress(clan_id, required)
        if not all_ok:
            return False, "❌ На складе клана ещё не собраны все необходимые ресурсы.", None
        price_nm = price_base

    leader = await get_user(user_id)
    have_nm = int((leader['nordmarks'] if leader else 0) or 0)
    if have_nm < price_nm:
        if skip_resources:
            return (False,
                    f"❌ Для стройки без ресурсов нужно {price_nm} НМ "
                    f"(двойная цена), у главы есть {have_nm} НМ.",
                    None)
        return (False,
                f"❌ Недостаточно нордмарок у главы клана: нужно {price_nm} НМ, есть {have_nm} НМ.",
                None)

    # С ресурсами: списываем ровно требуемые ресурсы со склада (излишки остаются).
    # Без ресурсов: склад не трогаем — всё оплачено нордмарками.
    if not skip_resources:
        to_deduct = {r['item_id']: r['need'] for r in progress if r['item_id'] and r['need'] > 0}
        await deduct_clan_storage_items(clan_id, to_deduct)

    # Списываем НМ с лидера (транзакция clan_build)
    bname = btypes[btype]['name']
    if price_nm > 0:
        if is_upgrade:
            reason = (f"Улучшение здания клана «{btypes[current_type]['name']}» "
                      f"до «{bname}»")
        else:
            reason = f"Строительство здания клана «{bname}»"
        if skip_resources:
            reason += " без сбора ресурсов (двойная оплата)"
        await remove_nordmarks(user_id, price_nm, "clan_build", reason)
    days = int(btypes[btype].get('days') or 2)
    completes_at = (datetime.now(timezone.utc) + timedelta(days=days)).strftime("%Y-%m-%d %H:%M:%S")
    if is_upgrade:
        await start_clan_upgrading(clan_id, btype, b['required_json'] or "{}",
                                   price_nm, completes_at)
        msg = f"🚧 Улучшение до «{bname}» начато! Завершится {completes_at[:10]}."
    else:
        await start_clan_building(clan_id, completes_at)
        msg = f"🏗 Строительство «{bname}» начато! Завершится {completes_at[:10]}."
    updated = await get_clan_building(clan_id)
    if skip_resources:
        msg += f" Ресурсы не понадобились: оплачено {price_nm} НМ (двойная цена)."
    return True, msg, updated


async def set_clan_building_built(clan_id: int, building_type: str,
                                  clear_photo: bool = False):
    """Фиксирует готовое здание. При апгрейде (`clear_photo=True`) фото сбрасывается.

    После улучшения индивидуальное фото текущего уровня больше не подходит:
    показываем дефолтную картинку нового уровня, пока админ не загрузит своё.
    """
    conn = await get_db()
    photo_sql = ", building_photo_file_id = NULL" if clear_photo else ""
    await conn.execute(
        f"""UPDATE clan_buildings SET building_type = ?, target_type = NULL,
           status = 'built', required_json = NULL, price_nm = 0,
           started_at = NULL, completes_at = NULL{photo_sql},
           updated_at = datetime('now')
           WHERE clan_id = ?""",
        (building_type, clan_id))
    await conn.commit()


async def resolve_clan_building_with_event(clan_id: int) -> tuple[object, str | None]:
    """Ленивое разрешение таймера стройки/апгрейда.

    Возвращает (row, event), где event in (None, 'built', 'upgraded').
    """
    b = await ensure_clan_building(clan_id)
    if not b or b['status'] not in ('building', 'upgrading') or not b['completes_at']:
        return b, None
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    if str(b['completes_at']) > now_str:
        return b, None
    if b['status'] == 'upgrading':
        new_type = b['target_type'] or b['building_type']
        event = 'upgraded'
        await set_clan_building_built(clan_id, new_type, clear_photo=True)
    else:
        new_type = b['building_type']
        event = 'built'
        await set_clan_building_built(clan_id, new_type)
    return await get_clan_building(clan_id), event


async def resolve_clan_building(clan_id: int):
    """Ленивое разрешение таймера стройки/апгрейда при открытии холла."""
    row, _ = await resolve_clan_building_with_event(clan_id)
    return row


async def resolve_due_clan_buildings() -> list[dict]:
    """Проход по всем активным стройкам/апгрейдам кланов, у которых вышел срок."""
    conn = await get_db()
    now_str = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    cur = await conn.execute(
        """SELECT clan_id FROM clan_buildings
           WHERE status IN ('building', 'upgrading')
             AND completes_at IS NOT NULL AND completes_at <= ?""",
        (now_str,))
    rows = await cur.fetchall()
    done = []
    for r in rows:
        cid = int(r['clan_id'])
        updated, event = await resolve_clan_building_with_event(cid)
        if event and updated:
            done.append({
                "clan_id": cid,
                "event": event,
                "building_type": updated['building_type'],
            })
    return done


# ── Расширения клан-холла (Фаза 3) ────────────────────────────────────────────

CLAN_EXPANSION_RESERVE_SLOT = 7


def clan_expansion_slots(building_type: str | None) -> int:
    """Сколько слотов расширений реально доступно для типа здания.

    У резиденции все 7 слотов доступны сразу (заполнять можно по мере желания).
    """
    cfg = getattr(config, "CLAN_BUILDING_TYPES", {}).get(building_type or "", {})
    return int(cfg.get("slots") or 0)


def clan_expansion_max_level(building_type: str | None) -> int:
    """Максимальный уровень расширения для типа здания (дом/поместье 2, резиденция 4)."""
    cfg = getattr(config, "CLAN_BUILDING_TYPES", {}).get(building_type or "", {})
    return int(cfg.get("max_level") or 1)


def clan_expansion_name(expansion_type: str | None) -> str:
    info = getattr(config, "CLAN_EXPANSION_INFO", {}).get(expansion_type or "", {})
    return info.get("name") or expansion_type or "Расширение"


def clan_expansion_icon(expansion_type: str | None) -> str:
    info = getattr(config, "CLAN_EXPANSION_INFO", {}).get(expansion_type or "", {})
    return info.get("icon") or "🔧"


async def get_clan_expansions(clan_id: int) -> list:
    """Все установленные расширения клана, по порядку слотов."""
    conn = await get_db()
    cur = await conn.execute(
        "SELECT * FROM clan_expansions WHERE clan_id = ? ORDER BY slot_index",
        (clan_id,))
    return await cur.fetchall()


def clan_land_tax_rate(building, clan_id: int) -> int:
    """Ставка земельного налога в месяц. 0 — нет здания, стройка или клан освобождён."""
    from config import CLAN_LAND_TAX, CLAN_LAND_TAX_EXEMPT_IDS
    if not building or building['status'] not in ('built', 'upgrading'):
        return 0
    if clan_id in CLAN_LAND_TAX_EXEMPT_IDS:
        return 0
    return int(CLAN_LAND_TAX.get(building['building_type'] or '', 0))


async def get_clan_blocked_expansion_slots(clan_id: int) -> set:
    """Слоты расширений, заблокированных долгом: по одному на каждый неоплаченный месяц."""
    building = await get_clan_building(clan_id)
    unpaid = int((building['land_tax_unpaid'] or 0) if building else 0)
    if unpaid <= 0:
        return set()
    exps = await get_clan_expansions(clan_id)
    return {e['slot_index'] for e in exps[:unpaid]}


async def get_clan_castle_lock(clan_id: int) -> bool:
    """Закрыт ли вход в замок: долг достиг порога CLAN_LAND_TAX_CASTLE_LOCK_MONTHS."""
    from config import CLAN_LAND_TAX_CASTLE_LOCK_MONTHS
    building = await get_clan_building(clan_id)
    if not building or building['building_type'] != 'castle':
        return False
    if not clan_land_tax_rate(building, clan_id):
        return False
    return int(building['land_tax_unpaid'] or 0) >= CLAN_LAND_TAX_CASTLE_LOCK_MONTHS


async def pay_clan_land_tax(clan_id: int, user_id: int) -> tuple:
    """Оплатить земельный налог за текущий месяц (только глава). Возвращает (ok, code, amount)."""
    from utils.helpers import MOSCOW_TZ
    clan = await get_clan(clan_id)
    if not clan or clan['leader_id'] != user_id:
        return False, "not_leader", 0
    building = await get_clan_building(clan_id)
    if not building:
        return False, "no_building", 0
    rate = clan_land_tax_rate(building, clan_id)
    if rate <= 0:
        return False, "exempt", 0
    current_month = datetime.now(MOSCOW_TZ).strftime("%Y-%m")
    if building['land_tax_last_check'] == current_month:
        return False, "paid", 0
    user = await get_user(user_id)
    if not user or user['nordmarks'] < rate:
        return False, "no_money", rate
    await transfer_to_treasury(user_id, rate, f"Земельный налог клан-холла ({building['building_type']})")
    conn = await get_db()
    await conn.execute(
        "UPDATE clan_buildings SET land_tax_last_check = ? WHERE clan_id = ?", (current_month, clan_id))
    await conn.commit()
    return True, "ok", rate


async def pay_clan_land_debt(clan_id: int, user_id: int) -> tuple:
    """Погасить весь долг по земельному налогу (только глава). Возвращает (ok, code, amount)."""
    clan = await get_clan(clan_id)
    if not clan or clan['leader_id'] != user_id:
        return False, "not_leader", 0
    building = await get_clan_building(clan_id)
    if not building:
        return False, "no_building", 0
    rate = clan_land_tax_rate(building, clan_id)
    unpaid = int(building['land_tax_unpaid'] or 0)
    if rate <= 0 or unpaid <= 0:
        return False, "no_debt", 0
    debt = unpaid * rate
    user = await get_user(user_id)
    if not user or user['nordmarks'] < debt:
        return False, "no_money", debt
    await transfer_to_treasury(user_id, debt,
                               f"Погашение долга по земельному налогу ({unpaid} мес.)")
    conn = await get_db()
    await conn.execute("UPDATE clan_buildings SET land_tax_unpaid = 0 WHERE clan_id = ?", (clan_id,))
    await conn.commit()
    return True, "ok", debt


async def run_clan_land_tax() -> list:
    """Суточный прогон земельного налога: списание в казну у главы, рост долга при нехватке.

    Возвращает [(clan_id, leader_id, unpaid)] по кланам, где в этом прогоне налог не оплачен.
    """
    from utils.helpers import MOSCOW_TZ
    conn = await get_db()
    current_month = datetime.now(MOSCOW_TZ).strftime("%Y-%m")
    cursor = await conn.execute(
        "SELECT cb.clan_id, cb.building_type, cb.status, cb.land_tax_last_check, "
        "cb.land_tax_unpaid, c.leader_id "
        "FROM clan_buildings cb JOIN clans c ON c.id = cb.clan_id "
        "WHERE cb.status IN ('built', 'upgrading')")
    rows = await cursor.fetchall()
    missed = []
    for r in rows:
        clan_id = r['clan_id']
        rate = clan_land_tax_rate(r, clan_id)
        if rate <= 0 or r['land_tax_last_check'] == current_month:
            continue
        unpaid = int(r['land_tax_unpaid'] or 0)
        leader = r['leader_id']
        user = await get_user(leader) if leader else None
        if user and user['nordmarks'] >= rate:
            await transfer_to_treasury(leader, rate, f"Земельный налог клан-холла ({r['building_type']})")
        else:
            unpaid += 1
            missed.append((clan_id, leader, unpaid))
        await conn.execute(
            "UPDATE clan_buildings SET land_tax_last_check = ?, land_tax_unpaid = ? WHERE clan_id = ?",
            (current_month, unpaid, clan_id))
        await conn.commit()
    return missed


async def get_clan_expansion(clan_id: int, slot_index: int):
    conn = await get_db()
    cur = await conn.execute(
        "SELECT * FROM clan_expansions WHERE clan_id = ? AND slot_index = ?",
        (clan_id, int(slot_index)))
    return await cur.fetchone()


async def install_clan_expansion(clan_id: int, user_id: int, slot_index: int,
                                 expansion_type: str) -> tuple[bool, str]:
    """Установка расширения в пустой слот: бесплатно, только глава, только `built`."""
    if not await can_manage_clan_hall(clan_id, user_id):
        return False, "❌ Устанавливать расширения может только глава клана."
    row = await get_clan_building(clan_id)
    if not row or row['status'] != 'built' or not row['building_type']:
        return False, "❌ Установка расширений доступна только в готовом здании (не во время работ)."
    btype = row['building_type']
    max_slot = clan_expansion_slots(btype)
    slot_index = int(slot_index)
    if slot_index < 1 or slot_index > max_slot:
        return False, f"❌ В этом здании доступно слотов: {max_slot}."
    exp_types = getattr(config, "CLAN_EXPANSION_TYPES", ())
    if expansion_type not in exp_types:
        return False, "❌ Неизвестный тип расширения."
    conn = await get_db()
    cur = await conn.execute(
        "SELECT slot_index FROM clan_expansions WHERE clan_id = ? AND slot_index = ?",
        (clan_id, slot_index))
    if await cur.fetchone():
        return False, "❌ Этот слот уже занят расширением."
    cur = await conn.execute(
        "SELECT slot_index FROM clan_expansions WHERE clan_id = ? AND expansion_type = ?",
        (clan_id, expansion_type))
    existing = await cur.fetchone()
    if existing:
        return False, (f"❌ Расширение «{clan_expansion_name(expansion_type)}» "
                       f"уже установлено в слоте {int(existing['slot_index'])}.")
    # Гейт «Древа Пламенного Круговорота»: нужно N Ламп у членов клана.
    if expansion_type == "tree":
        req = int(getattr(config, "FIRE_TREE_CLAN_REQ_LAMPS", 7) or 7)
        have = await count_clan_lanterns(clan_id)
        if have < req:
            return False, (f"🔒 «{clan_expansion_name('tree')}» открывается "
                           f"при {req} Лампах у членов клана — сейчас их {have}.")
    try:
        await conn.execute(
            """INSERT INTO clan_expansions (clan_id, slot_index, expansion_type, expansion_level)
               VALUES (?, ?, ?, 1)""",
            (clan_id, slot_index, expansion_type))
        if expansion_type == "tree":
            # старт таймера Эссии Памяти с момента установки Древа
            ts = (datetime.now(MOSCOW_TZ)
                  + timedelta(days=int(getattr(config, "FIRE_TREE_CLAN_ESSENCE_DAYS", 30) or 30))
                  ).timestamp()
            await conn.execute(
                "UPDATE clans SET tree_amber_at = ? WHERE id = ?",
                (str(int(ts)), clan_id))
        await conn.commit()
    except aiosqlite.IntegrityError:
        return False, "❌ Не удалось установить расширение: слот или тип уже занят."
    return True, (f"✅ В слоте {slot_index} установлено: "
                  f"{clan_expansion_icon(expansion_type)} {clan_expansion_name(expansion_type)}.")


async def upgrade_clan_expansion(clan_id: int, user_id: int,
                                 slot_index: int) -> tuple[bool, str]:
    """Мгновенное улучшение расширения: НМ главы + ресурсы с кланового склада."""
    if not await can_manage_clan_hall(clan_id, user_id):
        return False, "❌ Улучшать расширения может только глава клана."
    exp0 = await get_clan_expansion(clan_id, slot_index)
    if exp0 and exp0['expansion_type'] == 'tree':
        return False, "❌ Древо Пламенного Круговорота не улучшается."
    row = await get_clan_building(clan_id)
    if not row or row['status'] != 'built' or not row['building_type']:
        return False, "❌ Улучшать расширения можно только в готовом здании (не во время работ)."
    exp = await get_clan_expansion(clan_id, slot_index)
    if not exp:
        return False, "❌ В этом слоте нет расширения."
    level = int(exp['expansion_level'] or 1)
    max_level = clan_expansion_max_level(row['building_type'])
    if level >= max_level:
        return False, f"❌ Достигнут максимальный уровень расширения ({max_level})."
    next_level = level + 1
    upgrades = getattr(config, "CLAN_EXPANSION_UPGRADE", {})
    cfg = upgrades.get(next_level) or {}
    price_nm = int(cfg.get("nm") or 0)
    required = cfg.get("required") or {}
    if not cfg:
        return False, "❌ Для этого уровня не настроена стоимость улучшения."
    progress, all_ok = await get_clan_project_progress(clan_id, required)
    if not all_ok:
        missing = ", ".join(f"{r['name']} {r['have']}/{r['need']}"
                            for r in progress if not r['ok'])
        return False, f"❌ На складе клана не хватает ресурсов: {missing}."
    leader = await get_user(user_id)
    have_nm = int((leader['nordmarks'] if leader else 0) or 0)
    if have_nm < price_nm:
        return False, (f"❌ Недостаточно нордмарок у главы: нужно {price_nm} НМ, "
                       f"есть {have_nm} НМ.")
    to_deduct = {r['item_id']: r['need'] for r in progress
                 if r['item_id'] and r['need'] > 0}
    if to_deduct:
        await deduct_clan_storage_items(clan_id, to_deduct)
    if price_nm > 0:
        await remove_nordmarks(
            user_id, price_nm, "clan_expansion",
            f"Улучшение расширения «{clan_expansion_name(exp['expansion_type'])}» "
            f"до уровня {next_level}")
    conn = await get_db()
    await conn.execute(
        """UPDATE clan_expansions SET expansion_level = ?
           WHERE clan_id = ? AND slot_index = ?""",
        (next_level, clan_id, int(slot_index)))
    await conn.commit()
    return True, (f"⬆️ Расширение «{clan_expansion_name(exp['expansion_type'])}» "
                  f"улучшено до уровня {next_level}.")


# --- Клан-холл: библиотека рецептов (Фаза 6) ---

async def get_clan_recipes(clan_id: int):
    """Список рецептов, сданных в клановую библиотеку."""
    conn = await get_db()
    cur = await conn.execute(
        """SELECT cr.recipe_id, cr.donated_by, cr.created_at,
                  r.name as recipe_name, r.result_item_name, r.result_quantity
           FROM clan_recipes cr
           LEFT JOIN recipes r ON r.id = cr.recipe_id
           WHERE cr.clan_id = ?
           ORDER BY cr.created_at ASC""",
        (clan_id,),
    )
    return await cur.fetchall()


async def has_clan_recipe(clan_id: int, recipe_id: int) -> bool:
    conn = await get_db()
    cur = await conn.execute(
        "SELECT 1 FROM clan_recipes WHERE clan_id = ? AND recipe_id = ?",
        (clan_id, recipe_id),
    )
    row = await cur.fetchone()
    return row is not None


async def donate_recipe_to_clan_library(clan_id: int, user_id: int,
                                        item_id: int) -> tuple:
    """Сдаёт предмет-рецепт/книгу в клановую библиотеку (Фаза 6).

    Предмет (items, category='recipes') списывается из инвентаря навсегда;
    все рецепты, которые он открывает (recipe_book_items), пишутся
    в clan_recipes и становятся доступны всем членам клана.

    Возвращает (ok, текст_для_игрока, added_recipe_ids).
    """
    conn = await get_db()
    cur = await conn.execute("SELECT * FROM items WHERE id = ?", (item_id,))
    item = await cur.fetchone()
    if not item:
        return False, "Предмет не найден.", []
    if item.get('category') != 'recipes':
        return False, "Это не предмет-рецепт.", []
    if await get_clan_member_role(clan_id, user_id) != 'leader':
        return False, "В клановую библиотеку книги вносит только глава клана.", []
    inv_row = await get_inventory_item(user_id, item_id)
    if not inv_row or int(inv_row.get('quantity') or 0) < 1:
        return False, "У тебя нет этого предмета.", []
    book_rows = await get_recipe_book_recipes(item_id)
    if book_rows:
        recipe_ids = [int(r['id']) for r in book_rows if r.get('is_available')]
    else:
        # Свиток «Рецепт: <название>»: рецепт ищется по имени носителя.
        title = item.get('name') or ''
        title = title[len(RECIPE_ITEM_PREFIX):] if title.startswith(RECIPE_ITEM_PREFIX) else title
        cur = await conn.execute(
            "SELECT id FROM recipes WHERE name = ? AND is_available = 1", (title,))
        row = await cur.fetchone()
        recipe_ids = [int(row['id'])] if row else []
    if not recipe_ids:
        return False, "В этой книге нет доступных рецептов.", []
    added = []
    for rid in recipe_ids:
        if await has_clan_recipe(clan_id, rid):
            continue
        await conn.execute(
            "INSERT OR IGNORE INTO clan_recipes (clan_id, recipe_id, donated_by) "
            "VALUES (?, ?, ?)", (clan_id, rid, user_id))
        added.append(rid)
    book_new = False
    if item['name'].startswith(BOOK_ITEM_PREFIX) and int(item['id']) not in await clan_library_book_ids(clan_id):
        await conn.execute(
            "INSERT OR IGNORE INTO clan_library_books (clan_id, book_item_id, added_by, added_at) "
            "VALUES (?, ?, ?, ?)", (clan_id, item_id, user_id, time.time()))
        book_new = True
    if not added and not book_new:
        return False, "Все рецепты из этой книги уже есть в клановой библиотеке.", []
    await conn.commit()
    if not await remove_inventory_item(user_id, item_id, 1):
        return False, "Не удалось списать предмет из инвентаря.", []
    return True, f"Книга сдана в клановую библиотеку. Рецепт(ов) открыто: {len(added)}.", added


async def get_clan_recipes_ids(clan_id: int):
    conn = await get_db()
    cur = await conn.execute("SELECT recipe_id FROM clan_recipes WHERE clan_id = ?", (clan_id,))
    res = await cur.fetchall()
    return {r['recipe_id'] for r in res}


# --- Клан-холл: клановая лавка (Фаза 7) ---

async def get_clan_shop_items(clan_id: int, active_only: bool = True) -> list:
    """Витрина клановой лавки: позиции расширения «shop» с данными предметов."""
    conn = await get_db()
    q = ("SELECT csi.item_id, csi.price, csi.stock, csi.is_active, "
         "i.name, i.description, i.category, i.rarity, i.is_available "
         "FROM clan_shop_items csi JOIN items i ON i.id = csi.item_id "
         "WHERE csi.clan_id = ?")
    if active_only:
        q += " AND csi.is_active = 1"
    q += " ORDER BY i.name COLLATE NOCASE"
    cur = await conn.execute(q, (clan_id,))
    return await cur.fetchall()


async def get_clan_shop_item(clan_id: int, item_id: int):
    conn = await get_db()
    cur = await conn.execute(
        "SELECT csi.item_id, csi.price, csi.stock, csi.is_active, "
        "i.name, i.description, i.category, i.rarity, i.is_available "
        "FROM clan_shop_items csi JOIN items i ON i.id = csi.item_id "
        "WHERE csi.clan_id = ? AND csi.item_id = ?", (clan_id, item_id))
    return await cur.fetchone()


async def upsert_clan_shop_item(clan_id: int, item_id: int, price: int,
                                stock: int = -1, is_active: bool = True) -> bool:
    """Добавляет/обновляет позицию витрины клановой лавки (админский метод).

    price >= 1, stock = -1 — безлимит. Используется и для клановой накидки
    (личный предмет каждого клана), и для точечных товаров.
    """
    conn = await get_db()
    await conn.execute(
        "INSERT INTO clan_shop_items (clan_id, item_id, price, stock, is_active) "
        "VALUES (?, ?, ?, ?, ?) "
        "ON CONFLICT(clan_id, item_id) DO UPDATE SET "
        "price = excluded.price, stock = excluded.stock, is_active = excluded.is_active",
        (clan_id, item_id, max(1, int(price)), int(stock), 1 if is_active else 0))
    await conn.commit()
    return True


async def set_clan_shop_active(clan_id: int, item_id: int, is_active: bool) -> bool:
    conn = await get_db()
    cur = await conn.execute(
        "UPDATE clan_shop_items SET is_active = ? WHERE clan_id = ? AND item_id = ?",
        (1 if is_active else 0, clan_id, item_id))
    await conn.commit()
    return cur.rowcount > 0


async def delete_clan_shop_item(clan_id: int, item_id: int) -> bool:
    conn = await get_db()
    cur = await conn.execute(
        "DELETE FROM clan_shop_items WHERE clan_id = ? AND item_id = ?",
        (clan_id, item_id))
    await conn.commit()
    return cur.rowcount > 0


def clan_shop_day() -> str:
    """Игровые сутки лавки (по МСК, как сутки в остальной экономике)."""
    return time.strftime("%Y-%m-%d")


async def get_clan_shop_bought_today(clan_id: int, user_id: int) -> int:
    conn = await get_db()
    cur = await conn.execute(
        "SELECT qty FROM clan_shop_purchases "
        "WHERE clan_id = ? AND user_id = ? AND buy_day = ?",
        (clan_id, user_id, clan_shop_day()))
    row = await cur.fetchone()
    return int(row['qty']) if row else 0


async def buy_clan_shop_item(clan_id: int, user_id: int, item_id: int) -> tuple:
    """Покупка в клановой лавке: проверки и списания атомарной цепочкой.

    Проверяются: позиция в витрине, активность, существование предмета,
    суточный лимит покупок, остаток и баланс НМ. Хранит счётчик в
    clan_shop_purchases, выдаёт предмет в личный инвентарь.
    Возвращает (ok, текст, bought_left).
    """
    row = await get_clan_shop_item(clan_id, item_id)
    if not row:
        return False, "❌ Позиции нет в лавке.", None
    if not row.get('is_active'):
        return False, "❌ Товар скрыт из лавки.", None
    if not row.get('is_available'):
        return False, "❌ Предмет больше не существует.", None

    limit = int(getattr(config, "CLAN_SHOP_DAILY_LIMIT", 3) or 0)
    if limit > 0:
        bought = await get_clan_shop_bought_today(clan_id, user_id)
        if bought >= limit:
            return False, (f"❌ Дневной лимит покупок исчерпан "
                           f"({limit}/день)."), None
    price = max(1, int(row.get('price') or 1))
    user = await get_user(user_id)
    if not user or int(user.get('nordmarks') or 0) < price:
        return False, "❌ Не хватает НМ.", None
    stock = row.get('stock')
    stock = int(stock) if stock is not None else -1
    if stock == 0:
        return False, "❌ Распродано.", None
    conn = await get_db()
    if stock > 0:
        cur = await conn.execute(
            "UPDATE clan_shop_items SET stock = stock - 1 "
            "WHERE clan_id = ? AND item_id = ? AND stock > 0",
            (clan_id, item_id))
        if cur.rowcount == 0:
            return False, "❌ Распродано.", None
    await conn.execute(
        "INSERT INTO clan_shop_purchases (clan_id, user_id, buy_day, qty) "
        "VALUES (?, ?, ?, 1) "
        "ON CONFLICT(clan_id, user_id, buy_day) DO UPDATE SET qty = qty + 1",
        (clan_id, user_id, clan_shop_day()))
    # Баланс уже подтверждён прямой проверкой — списываем.
    await remove_nordmarks(user_id, price, "clan_shop",
                           f"Покупка в клановой лавке")
    # НМ списаны — зачисляем предмет
    await add_inventory_item(user_id, item_id, 1)
    bought_now = await get_clan_shop_bought_today(clan_id, user_id) \
        if limit > 0 else None
    left = (limit - bought_now) if limit > 0 else None
    return True, (f"🏪 Куплено: {row.get('name')} — списано {price} НМ."), left
