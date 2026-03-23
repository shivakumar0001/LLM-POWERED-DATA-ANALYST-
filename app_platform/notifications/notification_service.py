import uuid
from datetime import datetime
from database.db_connection import get_conn


def send_notification(user_id: str, message: str, type: str = "info"):
    conn = get_conn()
    conn.execute(
        "INSERT INTO notifications(id,user_id,message,type,created_at) VALUES(?,?,?,?,?)",
        (str(uuid.uuid4()), user_id, message, type, datetime.utcnow().isoformat())
    )
    conn.commit()


def get_notifications(user_id: str, unread_only: bool = False):
    conn = get_conn()
    q = "SELECT * FROM notifications WHERE user_id=?"
    if unread_only:
        q += " AND read=0"
    q += " ORDER BY created_at DESC LIMIT 20"
    rows = conn.execute(q, (user_id,)).fetchall()
    return [dict(r) for r in rows]


def mark_all_read(user_id: str):
    conn = get_conn()
    conn.execute("UPDATE notifications SET read=1 WHERE user_id=?", (user_id,))
    conn.commit()


def unread_count(user_id: str) -> int:
    conn = get_conn()
    return conn.execute(
        "SELECT COUNT(*) FROM notifications WHERE user_id=? AND read=0", (user_id,)
    ).fetchone()[0]
