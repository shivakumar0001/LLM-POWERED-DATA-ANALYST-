import time
import streamlit as st
from app_platform.auth.jwt_manager import validate_session, revoke_session
from app_platform.user.user_service import get_user_by_id

# Re-validate session at most once every 5 minutes
_SESSION_CACHE_TTL = 300


def get_current_user():
    """Returns user dict if session is valid, else None.
    Caches the DB validation result for _SESSION_CACHE_TTL seconds to avoid
    hitting SQLite on every Streamlit rerun.
    """
    token = st.session_state.get("auth_token")
    if not token:
        return None

    # Return cached user immediately if still fresh — no DB hit
    cached_user = st.session_state.get("current_user")
    last_validated = st.session_state.get("_session_validated_at", 0)
    if cached_user and (time.time() - last_validated) < _SESSION_CACHE_TTL:
        return cached_user

    # Full DB validation (only runs once per TTL window)
    user_id = validate_session(token)
    if not user_id:
        st.session_state.pop("auth_token", None)
        st.session_state.pop("current_user", None)
        st.session_state.pop("_session_validated_at", None)
        return None

    if not cached_user or cached_user.get("id") != user_id:
        cached_user = get_user_by_id(user_id)
        st.session_state["current_user"] = cached_user

    st.session_state["_session_validated_at"] = time.time()
    return cached_user


def logout():
    token = st.session_state.get("auth_token")
    user = st.session_state.get("current_user", {})
    if token:
        revoke_session(token)
    # Clear browser cookie
    try:
        import extra_streamlit_components as stx
        _cm = stx.CookieManager(key="_cm_logout")
        _cm.delete("auth_token")
    except Exception:
        pass
    # Send logout notification in background
    if user:
        import threading
        threading.Thread(
            target=lambda: __import__("app_platform.notifications.admin_notifier",
                                      fromlist=["notify_user_logout"]).notify_user_logout(user),
            daemon=True
        ).start()
    for key in ("auth_token", "current_user", "_session_validated_at", "df", "df_original"):
        st.session_state.pop(key, None)
