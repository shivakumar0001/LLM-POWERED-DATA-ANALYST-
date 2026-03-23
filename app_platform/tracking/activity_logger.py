import uuid
import streamlit as st
from datetime import datetime
from database.db_connection import get_conn


def log_activity(user_id: str, action: str, detail: str = "", ip: str = ""):
    try:
        conn = get_conn()
        conn.execute(
            "INSERT INTO user_activity(id,user_id,action,detail,ip,created_at) VALUES(?,?,?,?,?,?)",
            (str(uuid.uuid4()), user_id, action, detail, ip, datetime.utcnow().isoformat())
        )
        conn.commit()
        # Bust caches so admin panel reflects new activity quickly
        get_recent_activity.clear()
        get_activity_stats.clear()
    except Exception:
        pass  # Never crash the app due to logging


@st.cache_data(ttl=30, show_spinner=False)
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


@st.cache_data(ttl=30, show_spinner=False)
def get_activity_stats():
    conn = get_conn()
    today = datetime.utcnow().date().isoformat()
    return {
        "total_events": conn.execute("SELECT COUNT(*) FROM user_activity").fetchone()[0],
        "today_events": conn.execute(
            "SELECT COUNT(*) FROM user_activity WHERE created_at LIKE ?", (f"{today}%",)
        ).fetchone()[0],
        "logins_today": conn.execute(
            "SELECT COUNT(*) FROM user_activity WHERE action='user_login' AND created_at LIKE ?",
            (f"{today}%",)
        ).fetchone()[0],
        "ai_queries_today": conn.execute(
            "SELECT COUNT(*) FROM user_activity WHERE action='ai_query' AND created_at LIKE ?",
            (f"{today}%",)
        ).fetchone()[0],
    }
