"""
Admin notification system.
- Always writes to admin_notifications table (shown in Admin Panel)
- Optionally sends email via SMTP when ALERT_EMAIL_ENABLED=true in .env
"""
import os
import uuid
import smtplib
import traceback
import streamlit as st
from datetime import datetime
from email.mime.text import MIMEText
from dotenv import load_dotenv
from database.db_connection import get_conn

# Resolve .env from project root (2 levels up from this file)
_ENV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".env")
_LOG_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "email_errors.log")

load_dotenv(dotenv_path=_ENV_PATH, override=True)


def _get_email_config():
    """Always reload from .env so changes take effect without restart."""
    load_dotenv(dotenv_path=_ENV_PATH, override=True)
    return {
        "host":    os.getenv("SMTP_HOST", "smtp.gmail.com"),
        "port":    int(os.getenv("SMTP_PORT", 587)),
        "user":    os.getenv("SMTP_USER", ""),
        "passwd":  os.getenv("SMTP_PASSWORD", ""),
        "to":      os.getenv("ADMIN_EMAIL", ""),
        "enabled": os.getenv("ALERT_EMAIL_ENABLED", "false").lower() == "true",
    }


def _log_email_error(msg: str):
    """Write email errors to a log file so they're visible outside Streamlit stdout."""
    try:
        with open(_LOG_PATH, "a", encoding="utf-8") as f:
            f.write(f"[{datetime.utcnow().isoformat()}] {msg}\n")
    except Exception:
        pass


# ── DB notification ────────────────────────────────────────────────────────────

def log_admin_event(event_type: str, message: str, user_id: str = None):
    """Write an event to admin_notifications table."""
    try:
        conn = get_conn()
        conn.execute(
            "INSERT INTO admin_notifications(id,event_type,user_id,message,created_at) "
            "VALUES(?,?,?,?,?)",
            (str(uuid.uuid4()), event_type, user_id, message, datetime.utcnow().isoformat())
        )
        conn.commit()
        try:
            get_admin_notifications.clear()
            get_admin_unread_count.clear()
        except Exception:
            pass
    except Exception as e:
        _log_email_error(f"DB log_admin_event failed: {e}")


# ── Email alert ────────────────────────────────────────────────────────────────

def _send_email_alert(subject: str, body: str):
    """Send email to admin. Logs errors to email_errors.log."""
    cfg = _get_email_config()

    if not cfg["enabled"]:
        _log_email_error(f"Email skipped (ALERT_EMAIL_ENABLED != true). Subject: {subject}")
        return
    if not cfg["user"] or not cfg["passwd"] or not cfg["to"]:
        _log_email_error(
            f"Email skipped — missing config. user={cfg['user']!r} "
            f"passwd={'***' if cfg['passwd'] else '(empty)'} to={cfg['to']!r}. Subject: {subject}"
        )
        return

    try:
        msg = MIMEText(body, "plain")
        msg["Subject"] = subject
        msg["From"]    = cfg["user"]
        msg["To"]      = cfg["to"]
        with smtplib.SMTP(cfg["host"], cfg["port"], timeout=15) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(cfg["user"], cfg["passwd"])
            server.sendmail(cfg["user"], cfg["to"], msg.as_string())
        _log_email_error(f"OK — sent: {subject}")
    except smtplib.SMTPAuthenticationError as e:
        _log_email_error(f"SMTP AUTH FAILED: {e} | user={cfg['user']}")
    except smtplib.SMTPException as e:
        _log_email_error(f"SMTP ERROR: {e}\n{traceback.format_exc()}")
    except Exception as e:
        _log_email_error(f"UNEXPECTED EMAIL ERROR: {e}\n{traceback.format_exc()}")


# ── High-level event helpers ───────────────────────────────────────────────────

def notify_user_login(user: dict):
    name  = user.get("name", "Unknown")
    email = user.get("email", "")
    role  = user.get("role", "user")
    ts    = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    msg   = f"{name} ({email}) logged in — {ts}"
    log_admin_event("user_login", msg, user_id=user.get("id"))
    if role == "admin":
        _send_email_alert(
            subject="[Admin Login] Admin account accessed",
            body=f"Admin login detected.\n\nUser: {name}\nEmail: {email}\nTime: {ts}"
        )
    else:
        _send_email_alert(
            subject=f"[User Login] {name} logged in",
            body=f"User login detected.\n\nUser: {name}\nEmail: {email}\nTime: {ts}"
        )


def notify_failed_login(email: str):
    ts  = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    msg = f"Failed login attempt for {email} — {ts}"
    log_admin_event("failed_login", msg)
    _send_email_alert(
        subject="[Security] Failed login attempt",
        body=f"Failed login attempt.\n\nEmail tried: {email}\nTime: {ts}"
    )


def notify_new_user(user: dict):
    name  = user.get("name", "Unknown")
    email = user.get("email", "")
    ts    = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    msg   = f"New user registered: {name} ({email}) — {ts}"
    log_admin_event("new_user", msg, user_id=user.get("id"))
    _send_email_alert(
        subject=f"[New User] {name} registered",
        body=f"New user registered.\n\nName: {name}\nEmail: {email}\nTime: {ts}"
    )


def notify_user_logout(user: dict):
    name  = user.get("name", "Unknown")
    email = user.get("email", "")
    ts    = datetime.utcnow().strftime("%Y-%m-%d %H:%M UTC")
    msg   = f"{name} ({email}) logged out — {ts}"
    log_admin_event("user_logout", msg, user_id=user.get("id"))
    _send_email_alert(
        subject=f"[Logout] {name} signed out",
        body=f"User signed out.\n\nName: {name}\nEmail: {email}\nTime: {ts}"
    )


# ── Read helpers (cached) ──────────────────────────────────────────────────────

@st.cache_data(ttl=30, show_spinner=False)
def get_admin_notifications(limit: int = 100):
    conn = get_conn()
    rows = conn.execute(
        "SELECT * FROM admin_notifications ORDER BY created_at DESC LIMIT ?", (limit,)
    ).fetchall()
    return [dict(r) for r in rows]


@st.cache_data(ttl=30, show_spinner=False)
def get_admin_unread_count() -> int:
    conn = get_conn()
    return conn.execute(
        "SELECT COUNT(*) FROM admin_notifications WHERE read=0"
    ).fetchone()[0]


def mark_admin_notifications_read():
    conn = get_conn()
    conn.execute("UPDATE admin_notifications SET read=1")
    conn.commit()
    get_admin_notifications.clear()
    get_admin_unread_count.clear()
