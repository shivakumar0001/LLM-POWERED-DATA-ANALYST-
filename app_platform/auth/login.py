import uuid
from datetime import datetime
from database.db_connection import get_conn
from app_platform.auth.password_hash import verify_password
from app_platform.auth.jwt_manager import create_session
from app_platform.tracking.activity_logger import log_activity
from app_platform.notifications.admin_notifier import notify_user_login, notify_failed_login


def login_user(email: str, password: str):
    """
    Returns (token, user_dict) on success, or (None, error_message) on failure.
    Returns ("2fa_required", user_dict) when TOTP is enabled and needs verification.
    """
    conn = get_conn()
    row = conn.execute(
        "SELECT * FROM users WHERE email=? AND is_active=1", (email.strip().lower(),)
    ).fetchone()

    if not row:
        notify_failed_login(email.strip().lower())
        return None, "No account found with that email."

    if not verify_password(password, row["password_hash"]):
        notify_failed_login(email.strip().lower())
        return None, "Incorrect password."

    user = dict(row)

    # Check if 2FA is enabled
    if user.get("totp_enabled") and user.get("totp_secret"):
        return "2fa_required", user

    return _complete_login(conn, user, email)


def _complete_login(conn, user: dict, email: str):
    token = create_session(user["id"])
    conn.execute(
        "UPDATE users SET last_login=? WHERE id=?",
        (datetime.utcnow().isoformat(), user["id"])
    )
    conn.commit()
    # Run notifications and activity logging in background — don't block redirect
    import threading
    def _bg():
        try:
            log_activity(user["id"], "user_login", f"Login from email {email}")
        except Exception:
            pass
        try:
            notify_user_login(user)
        except Exception:
            pass
    threading.Thread(target=_bg, daemon=True).start()
    return token, user


def complete_login_after_2fa(user: dict):
    """Call this after successful TOTP verification."""
    conn = get_conn()
    return _complete_login(conn, user, user.get("email", ""))
