"""
TOTP-based 2FA service using pyotp.
Falls back gracefully if pyotp is not installed.
"""
import os
import uuid

def _import_pyotp():
    try:
        import pyotp
        return pyotp
    except ImportError:
        return None


def generate_totp_secret() -> str:
    pyotp = _import_pyotp()
    if pyotp:
        return pyotp.random_base32()
    # Fallback: random 32-char base32-like string
    import secrets, string
    alphabet = string.ascii_uppercase + "234567"
    return "".join(secrets.choice(alphabet) for _ in range(32))


def get_totp_uri(secret: str, email: str, issuer: str = "AI Data Analyst") -> str:
    pyotp = _import_pyotp()
    if pyotp:
        totp = pyotp.TOTP(secret)
        return totp.provisioning_uri(name=email, issuer_name=issuer)
    return ""


def verify_totp(secret: str, code: str) -> bool:
    pyotp = _import_pyotp()
    if not pyotp:
        return False
    try:
        totp = pyotp.TOTP(secret)
        return totp.verify(code.strip(), valid_window=1)
    except Exception:
        return False


def enable_totp(user_id: str, secret: str):
    from database.db_connection import get_conn
    conn = get_conn()
    conn.execute(
        "UPDATE users SET totp_secret=?, totp_enabled=1 WHERE id=?",
        (secret, user_id)
    )
    conn.commit()


def disable_totp(user_id: str):
    from database.db_connection import get_conn
    conn = get_conn()
    conn.execute(
        "UPDATE users SET totp_secret='', totp_enabled=0 WHERE id=?",
        (user_id,)
    )
    conn.commit()


def get_totp_status(user_id: str) -> dict:
    from database.db_connection import get_conn
    conn = get_conn()
    row = conn.execute(
        "SELECT totp_secret, totp_enabled FROM users WHERE id=?", (user_id,)
    ).fetchone()
    if not row:
        return {"enabled": False, "secret": ""}
    return {"enabled": bool(row["totp_enabled"]), "secret": row["totp_secret"] or ""}
