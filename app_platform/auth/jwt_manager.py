"""
Lightweight session token manager (no PyJWT dependency).
Uses HMAC-SHA256 signed tokens stored in SQLite.
"""
import uuid, hmac, hashlib, os
from datetime import datetime, timedelta
from database.db_connection import get_conn

SECRET = os.getenv("SESSION_SECRET", "ai_analyst_secret_key_change_in_prod")
SESSION_HOURS = 24 * 7  # 7 days


def _sign(token_id: str) -> str:
    return hmac.new(SECRET.encode(), token_id.encode(), hashlib.sha256).hexdigest()


def create_session(user_id: str) -> str:
    token_id = str(uuid.uuid4())
    token = f"{token_id}.{_sign(token_id)}"
    now = datetime.utcnow()
    expires = now + timedelta(hours=SESSION_HOURS)
    conn = get_conn()
    conn.execute(
        "INSERT INTO sessions(token,user_id,created_at,expires_at) VALUES(?,?,?,?)",
        (token, user_id, now.isoformat(), expires.isoformat())
    )
    conn.commit()
    return token


def validate_session(token: str):
    """Returns user_id if valid, else None."""
    if not token or "." not in token:
        return None
    try:
        token_id, sig = token.rsplit(".", 1)
        if not hmac.compare_digest(_sign(token_id), sig):
            return None
        conn = get_conn()
        row = conn.execute(
            "SELECT user_id, expires_at FROM sessions WHERE token=?", (token,)
        ).fetchone()
        if not row:
            return None
        if datetime.utcnow() > datetime.fromisoformat(row["expires_at"]):
            conn.execute("DELETE FROM sessions WHERE token=?", (token,))
            conn.commit()
            return None
        return row["user_id"]
    except Exception:
        return None


def revoke_session(token: str):
    conn = get_conn()
    conn.execute("DELETE FROM sessions WHERE token=?", (token,))
    conn.commit()
