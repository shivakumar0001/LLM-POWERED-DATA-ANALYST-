import uuid, re
from datetime import datetime
from database.db_connection import get_conn
from app_platform.auth.password_hash import hash_password
from app_platform.auth.jwt_manager import create_session
from app_platform.tracking.activity_logger import log_activity
from app_platform.notifications.admin_notifier import notify_new_user


def _valid_email(email: str) -> bool:
    return bool(re.match(r"^[^@\s]+@[^@\s]+\.[^@\s]+$", email))


def register_user(name: str, email: str, password: str, role: str = "user"):
    """
    Returns (token, user_dict) on success, or (None, error_message) on failure.
    """
    name = name.strip()
    email = email.strip().lower()
    if not name or len(name) < 2:
        return None, "Name must be at least 2 characters."
    if not _valid_email(email):
        return None, "Invalid email address."
    if len(password) < 6:
        return None, "Password must be at least 6 characters."
    conn = get_conn()
    existing = conn.execute("SELECT id FROM users WHERE email=?", (email,)).fetchone()
    if existing:
        return None, "An account with this email already exists."
    user_id = str(uuid.uuid4())
    now = datetime.utcnow().isoformat()
    conn.execute(
        "INSERT INTO users(id,name,email,password_hash,role,created_at) VALUES(?,?,?,?,?,?)",
        (user_id, name, email, hash_password(password), role, now)
    )
    conn.commit()
    token = create_session(user_id)
    user = dict(conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone())
    log_activity(user_id, "user_register", f"New account: {email}")
    notify_new_user(user)
    return token, user
