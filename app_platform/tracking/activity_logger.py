import uuid
import threading
import streamlit as st
from datetime import datetime
from database.db_connection import get_conn

# Thread pool for async logging — prevents blocking the UI
_log_lock = threading.Lock()


def log_activity(user_id: str, action: str, detail: str = "", ip: str = ""):
    """Non-blocking activity log — runs in background thread."""
    def _write():
        try:
            conn = get_conn()
            conn.execute(
                "INSERT INTO user_activity(id,user_id,action,detail,ip,created_at) VALUES(?,?,?,?,?,?)",
                (str(uuid.uuid4()), user_id, action, detail, ip, datetime.utcnow().isoformat())
            )
            conn.commit()
            # Bust caches
            try:
                get_recent_activity.clear()
                get_activity_stats.clear()
            except Exception:
                pass
        except Exception:
            pass
    threading.Thread(target=_write, daemon=True).start()


@st.cache_data(ttl=60, show_spinner=False)
def get_recent_activity(user_id: str = None, limit: int = 50):
    conn = get_conn()
    if user_id:
        rows = conn.execute(
            "SELECT a.*, u.name, u.email FROM user_activity a "
            "JOIN users u ON a.user_id=u.id WHERE a.user_id=? "
            "ORDER BY a.created_at DESC LIMIT ?", (user_id, limit)
        ).fetchall()
    else:
        rows = conn.execute(
            "SELECT a.*, u.name, u.email FROM user_activity a "
            "JOIN users u ON a.user_id=u.id "
            "ORDER BY a.created_at DESC LIMIT ?", (limit,)
        ).fetchall()
    return [dict(r) for r in rows]


@st.cache_data(ttl=60, show_spinner=False)
def get_activity_stats():
    """Single query for all stats — 4x fewer DB hits."""
    conn = get_conn()
    today = datetime.utcnow().date().isoformat()
    row = conn.execute("""
        SELECT
            COUNT(*) AS total_events,
            SUM(CASE WHEN created_at LIKE ? THEN 1 ELSE 0 END) AS today_events,
            SUM(CASE WHEN action='user_login' AND created_at LIKE ? THEN 1 ELSE 0 END) AS logins_today,
            SUM(CASE WHEN action='ai_query' AND created_at LIKE ? THEN 1 ELSE 0 END) AS ai_queries_today
        FROM user_activity
    """, (f"{today}%", f"{today}%", f"{today}%")).fetchone()
    return {
        "total_events":    row[0] or 0,
        "today_events":    row[1] or 0,
        "logins_today":    row[2] or 0,
        "ai_queries_today":row[3] or 0,
    }
