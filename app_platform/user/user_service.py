import streamlit as st
from database.db_connection import get_conn
from app_platform.auth.password_hash import hash_password
from datetime import datetime


def get_user_by_id(user_id: str):
    conn = get_conn()
    row = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
    return dict(row) if row else None


@st.cache_data(ttl=30, show_spinner=False)
def get_all_users():
    conn = get_conn()
    rows = conn.execute("SELECT * FROM users ORDER BY created_at DESC").fetchall()
    return [dict(r) for r in rows]


@st.cache_data(ttl=60, show_spinner=False)
def get_user_stats(user_id: str):
    conn = get_conn()
    return {
        "total_actions": conn.execute(
            "SELECT COUNT(*) FROM user_activity WHERE user_id=?", (user_id,)
        ).fetchone()[0],
        "datasets_uploaded": conn.execute(
            "SELECT COUNT(*) FROM user_activity WHERE user_id=? AND action='dataset_upload'",
            (user_id,)
        ).fetchone()[0],
        "ai_queries": conn.execute(
            "SELECT COUNT(*) FROM user_activity WHERE user_id=? AND action='ai_query'",
            (user_id,)
        ).fetchone()[0],
        "reports_generated": conn.execute(
            "SELECT COUNT(*) FROM user_activity WHERE user_id=? AND action='report_export'",
            (user_id,)
        ).fetchone()[0],
    }


def update_user_profile(user_id: str, name: str = None, avatar: str = None):
    conn = get_conn()
    if name:
        conn.execute("UPDATE users SET name=? WHERE id=?", (name.strip(), user_id))
    if avatar is not None:
        conn.execute("UPDATE users SET avatar=? WHERE id=?", (avatar, user_id))
    conn.commit()
    get_all_users.clear()


def change_password(user_id: str, new_password: str):
    if len(new_password) < 6:
        return False, "Password must be at least 6 characters."
    conn = get_conn()
    conn.execute(
        "UPDATE users SET password_hash=? WHERE id=?",
        (hash_password(new_password), user_id)
    )
    conn.commit()
    return True, "Password updated."


def toggle_user_active(user_id: str):
    conn = get_conn()
    current = conn.execute("SELECT is_active FROM users WHERE id=?", (user_id,)).fetchone()
    if current:
        new_val = 0 if current["is_active"] else 1
        conn.execute("UPDATE users SET is_active=? WHERE id=?", (new_val, user_id))
        conn.commit()
        get_all_users.clear()
        return new_val == 1


def set_user_role(user_id: str, role: str):
    conn = get_conn()
    conn.execute("UPDATE users SET role=? WHERE id=?", (role, user_id))
    conn.commit()
    get_all_users.clear()
