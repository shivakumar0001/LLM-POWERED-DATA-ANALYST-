"""
SQLite database connection — zero external dependencies.
All tables and indexes are created on first run.
"""
import sqlite3, os, threading

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "platform_data.db")
_local = threading.local()


def get_conn() -> sqlite3.Connection:
    if not hasattr(_local, "conn") or _local.conn is None:
        _local.conn = sqlite3.connect(DB_PATH, check_same_thread=False)
        _local.conn.row_factory = sqlite3.Row
        _local.conn.execute("PRAGMA journal_mode=WAL")
        _local.conn.execute("PRAGMA foreign_keys=ON")
        _local.conn.execute("PRAGMA cache_size=-16000")  # 16 MB page cache
        _local.conn.execute("PRAGMA synchronous=NORMAL") # faster writes
        _local.conn.execute("PRAGMA temp_store=MEMORY")  # temp tables in RAM
        _local.conn.execute("PRAGMA mmap_size=268435456") # 256 MB memory-mapped I/O
        _local.conn.execute("PRAGMA optimize")           # auto query planner hints
    return _local.conn


def init_db():
    conn = get_conn()
    c = conn.cursor()

    c.executescript("""
    CREATE TABLE IF NOT EXISTS users (
        id          TEXT PRIMARY KEY,
        name        TEXT NOT NULL,
        email       TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL DEFAULT '',
        role        TEXT DEFAULT 'user',
        avatar      TEXT DEFAULT '',
        is_active   INTEGER DEFAULT 1,
        created_at  TEXT NOT NULL,
        last_login  TEXT,
        oauth_provider TEXT DEFAULT '',
        oauth_id    TEXT DEFAULT ''
    );

    CREATE TABLE IF NOT EXISTS sessions (
        token       TEXT PRIMARY KEY,
        user_id     TEXT NOT NULL,
        created_at  TEXT NOT NULL,
        expires_at  TEXT NOT NULL,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS user_activity (
        id          TEXT PRIMARY KEY,
        user_id     TEXT NOT NULL,
        action      TEXT NOT NULL,
        detail      TEXT DEFAULT '',
        ip          TEXT DEFAULT '',
        created_at  TEXT NOT NULL,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS workspaces (
        id          TEXT PRIMARY KEY,
        name        TEXT NOT NULL,
        owner_id    TEXT NOT NULL,
        created_at  TEXT NOT NULL,
        FOREIGN KEY(owner_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS workspace_users (
        workspace_id TEXT NOT NULL,
        user_id      TEXT NOT NULL,
        role         TEXT DEFAULT 'viewer',
        PRIMARY KEY(workspace_id, user_id)
    );

    CREATE TABLE IF NOT EXISTS api_keys (
        id          TEXT PRIMARY KEY,
        user_id     TEXT NOT NULL,
        name        TEXT NOT NULL,
        api_key     TEXT UNIQUE NOT NULL,
        created_at  TEXT NOT NULL,
        last_used   TEXT,
        is_active   INTEGER DEFAULT 1,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS notifications (
        id          TEXT PRIMARY KEY,
        user_id     TEXT NOT NULL,
        message     TEXT NOT NULL,
        type        TEXT DEFAULT 'info',
        read        INTEGER DEFAULT 0,
        created_at  TEXT NOT NULL,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS feedback (
        id          TEXT PRIMARY KEY,
        user_id     TEXT NOT NULL,
        message     TEXT NOT NULL,
        rating      INTEGER DEFAULT 5,
        created_at  TEXT NOT NULL,
        FOREIGN KEY(user_id) REFERENCES users(id)
    );

    CREATE TABLE IF NOT EXISTS admin_notifications (
        id          TEXT PRIMARY KEY,
        event_type  TEXT NOT NULL,
        user_id     TEXT,
        message     TEXT NOT NULL,
        read        INTEGER DEFAULT 0,
        created_at  TEXT NOT NULL
    );

    -- Performance indexes
    CREATE INDEX IF NOT EXISTS idx_sessions_token       ON sessions(token);
    CREATE INDEX IF NOT EXISTS idx_sessions_user_id     ON sessions(user_id);
    CREATE INDEX IF NOT EXISTS idx_sessions_expires     ON sessions(expires_at);
    CREATE INDEX IF NOT EXISTS idx_activity_user_id     ON user_activity(user_id);
    CREATE INDEX IF NOT EXISTS idx_activity_created     ON user_activity(created_at);
    CREATE INDEX IF NOT EXISTS idx_activity_action      ON user_activity(action);
    CREATE INDEX IF NOT EXISTS idx_activity_user_date   ON user_activity(user_id, created_at);
    CREATE INDEX IF NOT EXISTS idx_admin_notif_read     ON admin_notifications(read);
    CREATE INDEX IF NOT EXISTS idx_admin_notif_created  ON admin_notifications(created_at);
    CREATE INDEX IF NOT EXISTS idx_notif_user_id        ON notifications(user_id);
    CREATE INDEX IF NOT EXISTS idx_notif_user_read      ON notifications(user_id, read);
    CREATE INDEX IF NOT EXISTS idx_feedback_user_id     ON feedback(user_id);
    CREATE INDEX IF NOT EXISTS idx_users_email          ON users(email);
    CREATE INDEX IF NOT EXISTS idx_users_oauth          ON users(oauth_provider, oauth_id);
    """)
    conn.commit()

    # ── Migrate existing DBs: add oauth columns if missing ────────────────
    existing_cols = [r[1] for r in conn.execute("PRAGMA table_info(users)").fetchall()]
    if "oauth_provider" not in existing_cols:
        conn.execute("ALTER TABLE users ADD COLUMN oauth_provider TEXT DEFAULT ''")
    if "oauth_id" not in existing_cols:
        conn.execute("ALTER TABLE users ADD COLUMN oauth_id TEXT DEFAULT ''")
    if "totp_secret" not in existing_cols:
        conn.execute("ALTER TABLE users ADD COLUMN totp_secret TEXT DEFAULT ''")
    if "totp_enabled" not in existing_cols:
        conn.execute("ALTER TABLE users ADD COLUMN totp_enabled INTEGER DEFAULT 0")
    conn.commit()
