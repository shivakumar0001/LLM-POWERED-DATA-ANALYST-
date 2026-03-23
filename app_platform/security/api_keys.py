import uuid, secrets
from datetime import datetime
from database.db_connection import get_conn


def generate_api_key(user_id: str, name: str) -> str:
    key = "aida_" + secrets.token_urlsafe(32)
    conn = get_conn()
    conn.execute(
        "INSERT INTO api_keys(id,user_id,name,api_key,created_at) VALUES(?,?,?,?,?)",
        (str(uuid.uuid4()), user_id, name, key, datetime.utcnow().isoformat())
    )
    conn.commit()
    return key


def get_user_api_keys(user_id: str):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM api_keys WHERE user_id=? ORDER BY created_at DESC", (user_id,)
    ).fetchall()
    return [dict(r) for r in rows]


def revoke_api_key(key_id: str, user_id: str):
    conn = get_conn()
    conn.execute(
        "UPDATE api_keys SET is_active=0 WHERE id=? AND user_id=?", (key_id, user_id)
    )
    conn.commit()


def validate_api_key(api_key: str):
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM api_keys WHERE api_key=? AND is_active=1", (api_key,)
    ).fetchone()
    if row:
        conn.execute(
            "UPDATE api_keys SET last_used=? WHERE api_key=?",
            (datetime.utcnow().isoformat(), api_key)
        )
        conn.commit()
        return dict(row)
    return None
