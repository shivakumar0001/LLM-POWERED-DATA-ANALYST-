"""
OAuth handler — Google, GitHub
Uses streamlit-oauth (httpx-oauth under the hood).
Each provider creates/finds a user in the DB and returns (token, user_dict).
"""
import os
import uuid
from datetime import datetime
from dotenv import load_dotenv

# Always reload .env from project root
_ENV_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".env")
load_dotenv(dotenv_path=_ENV_PATH, override=True)

from database.db_connection import get_conn
from app_platform.auth.jwt_manager import create_session
from app_platform.tracking.activity_logger import log_activity
from app_platform.notifications.admin_notifier import notify_user_login, notify_new_user


# ── Upsert OAuth user ─────────────────────────────────────────────────────────

def _upsert_oauth_user(provider: str, oauth_id: str, email: str, name: str) -> tuple:
    """Find or create a user from OAuth data. Returns (token, user_dict)."""
    if not email:
        raise ValueError(f"Could not retrieve email from {provider}. Check OAuth app permissions.")
    if not oauth_id:
        raise ValueError(f"Could not retrieve user ID from {provider}.")

    conn = get_conn()

    # Try by oauth_id + provider first
    row = conn.execute(
        "SELECT * FROM users WHERE oauth_provider=? AND oauth_id=?",
        (provider, str(oauth_id))
    ).fetchone()

    if row is None:
        # Try by email (user may have registered with email before)
        row = conn.execute("SELECT * FROM users WHERE email=?", (email.lower(),)).fetchone()
        if row:
            # Link OAuth to existing account
            conn.execute(
                "UPDATE users SET oauth_provider=?, oauth_id=? WHERE id=?",
                (provider, str(oauth_id), row["id"])
            )
            conn.commit()
        else:
            # Brand new user via OAuth
            user_id = str(uuid.uuid4())
            now = datetime.utcnow().isoformat()
            conn.execute(
                """INSERT INTO users(id,name,email,password_hash,role,created_at,oauth_provider,oauth_id)
                   VALUES(?,?,?,?,?,?,?,?)""",
                (user_id, name, email.lower(), "", "user", now, provider, str(oauth_id))
            )
            conn.commit()
            row = conn.execute("SELECT * FROM users WHERE id=?", (user_id,)).fetchone()
            import threading
            _new_user = dict(row)
            threading.Thread(target=lambda: notify_new_user(_new_user), daemon=True).start()

    # Update last_login
    conn.execute(
        "UPDATE users SET last_login=? WHERE id=?",
        (datetime.utcnow().isoformat(), row["id"])
    )
    conn.commit()

    user = dict(row)
    token = create_session(user["id"])
    # Run post-login tasks in background — don't block the redirect
    import threading
    def _bg():
        try:
            log_activity(user["id"], "oauth_login", f"OAuth login via {provider}")
        except Exception:
            pass
        try:
            notify_user_login(user)
        except Exception:
            pass
    threading.Thread(target=_bg, daemon=True).start()
    return token, user


# ── Provider configs ──────────────────────────────────────────────────────────

def get_google_oauth():
    from streamlit_oauth import OAuth2Component
    return OAuth2Component(
        client_id=os.getenv("GOOGLE_CLIENT_ID", ""),
        client_secret=os.getenv("GOOGLE_CLIENT_SECRET", ""),
        authorize_endpoint="https://accounts.google.com/o/oauth2/v2/auth",
        token_endpoint="https://oauth2.googleapis.com/token",
        refresh_token_endpoint="https://oauth2.googleapis.com/token",
        revoke_token_endpoint="https://oauth2.googleapis.com/revoke",
    )


def get_github_oauth():
    from streamlit_oauth import OAuth2Component
    return OAuth2Component(
        client_id=os.getenv("GITHUB_CLIENT_ID", ""),
        client_secret=os.getenv("GITHUB_CLIENT_SECRET", ""),
        authorize_endpoint="https://github.com/login/oauth/authorize",
        token_endpoint="https://github.com/login/oauth/access_token",
    )


# ── Fetch user info from provider ─────────────────────────────────────────────

def fetch_google_user(token: dict) -> tuple:
    import httpx

    access_token = token.get("access_token") or token.get("token", {}).get("access_token", "")
    if not access_token:
        raise ValueError("No access_token in Google OAuth response.")

    resp = httpx.get(
        "https://www.googleapis.com/oauth2/v3/userinfo",
        headers={"Authorization": f"Bearer {access_token}"},
        timeout=15,
    )
    if resp.status_code != 200:
        raise ValueError(f"Google userinfo failed: {resp.status_code} — {resp.text[:200]}")

    data = resp.json()
    email = data.get("email", "")
    name = data.get("name") or data.get("given_name") or email.split("@")[0] or "Google User"
    sub = data.get("sub", "")

    return _upsert_oauth_user(provider="google", oauth_id=sub, email=email, name=name)


def fetch_github_user(token: dict) -> tuple:
    import httpx

    # token can be a raw dict from streamlit-oauth — extract access_token safely
    access_token = (
        token.get("access_token")
        or token.get("token", {}).get("access_token", "")
        if isinstance(token, dict) else ""
    )
    if not access_token:
        raise ValueError("No access_token in GitHub OAuth response.")

    headers = {
        "Authorization": f"Bearer {access_token}",
        "Accept": "application/vnd.github+json",
        "X-GitHub-Api-Version": "2022-11-28",
    }

    # Fetch user profile
    user_resp = httpx.get("https://api.github.com/user", headers=headers, timeout=15)
    if user_resp.status_code != 200:
        raise ValueError(f"GitHub /user failed: {user_resp.status_code} — {user_resp.text[:200]}")

    user_data = user_resp.json()
    if not isinstance(user_data, dict):
        raise ValueError(f"GitHub returned unexpected response: {str(user_data)[:200]}")

    github_id = str(user_data.get("id", ""))
    login = user_data.get("login", "github_user")
    name = user_data.get("name") or login

    # Try public email first
    email = user_data.get("email") or ""

    # If no public email, fetch from /user/emails
    if not email:
        emails_resp = httpx.get("https://api.github.com/user/emails", headers=headers, timeout=15)
        if emails_resp.status_code == 200:
            emails_data = emails_resp.json()
            if isinstance(emails_data, list):
                # Prefer primary + verified
                primary = next(
                    (e["email"] for e in emails_data if e.get("primary") and e.get("verified")),
                    None
                )
                if not primary:
                    primary = next((e["email"] for e in emails_data if e.get("primary")), None)
                if not primary and emails_data:
                    primary = emails_data[0].get("email", "")
                email = primary or ""

    # Last resort — use a placeholder so the account can still be created
    if not email:
        email = f"{login}@github-noemail.local"

    return _upsert_oauth_user(provider="github", oauth_id=github_id, email=email, name=name)
