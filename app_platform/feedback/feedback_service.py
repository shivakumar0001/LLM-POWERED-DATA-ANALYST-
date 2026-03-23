import uuid
import streamlit as st
from datetime import datetime
from database.db_connection import get_conn


def submit_feedback(user_id: str, message: str, rating: int = 5):
    rating = max(1, min(5, rating))
    conn = get_conn()
    conn.execute(
        "INSERT INTO feedback(id,user_id,message,rating,created_at) VALUES(?,?,?,?,?)",
        (str(uuid.uuid4()), user_id, message, rating, datetime.utcnow().isoformat())
    )
    conn.commit()
    get_all_feedback.clear()
    get_avg_rating.clear()


@st.cache_data(ttl=30, show_spinner=False)
def get_all_feedback():
    conn = get_conn()
    rows = conn.execute(
        "SELECT f.*, u.name, u.email FROM feedback f "
        "JOIN users u ON f.user_id=u.id ORDER BY f.created_at DESC"
    ).fetchall()
    return [dict(r) for r in rows]


@st.cache_data(ttl=60, show_spinner=False)
def get_avg_rating() -> float:
    conn = get_conn()
    result = conn.execute("SELECT AVG(rating) FROM feedback").fetchone()[0]
    return round(result or 0, 2)
