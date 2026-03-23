import os
import streamlit as st
from dotenv import load_dotenv
from app_platform.auth.login import login_user
from app_platform.auth.register import register_user

load_dotenv()


def _oauth_configured(provider: str) -> bool:
    keys = {
        "google": ("GOOGLE_CLIENT_ID", "GOOGLE_CLIENT_SECRET"),
        "github": ("GITHUB_CLIENT_ID", "GITHUB_CLIENT_SECRET"),
    }
    return all(
        os.getenv(k, "").strip() not in ("", "your_google_client_id", "your_google_client_secret",
                                          "your_github_client_id", "your_github_client_secret")
        for k in keys[provider]
    )


def _handle_oauth_result(token, provider: str):
    if not token:
        return
    try:
        from app_platform.auth.oauth_handler import fetch_google_user, fetch_github_user
        fetchers = {"google": fetch_google_user, "github": fetch_github_user}
        auth_token, user = fetchers[provider](token)
        st.session_state["auth_token"] = auth_token
        st.session_state["current_user"] = user
        st.success(f"Welcome, {user['name']}! 👋")
        st.rerun()
    except Exception as e:
        st.error(f"OAuth error: {e}")


def _render_oauth_buttons(key_suffix: str):
    from app_platform.auth.oauth_handler import get_google_oauth, get_github_oauth

    st.markdown("""
    <div style='text-align:center;font-size:.7rem;font-weight:700;letter-spacing:1.5px;
        color:rgba(0,0,0,0.3);text-transform:uppercase;margin-bottom:1rem'>
        Continue with</div>""", unsafe_allow_html=True)

    oc1, oc2, oc3 = st.columns(3)
    with oc1:
        if _oauth_configured("google"):
            oauth = get_google_oauth()
            result = oauth.authorize_button(
                name="Google", icon="https://www.google.com/favicon.ico",
                redirect_uri="http://localhost:8501", scope="openid email profile",
                key=f"google_{key_suffix}", width='stretch',
                extras_params={"prompt": "select_account"},
            )
            if result and result.get("token"):
                _handle_oauth_result(result["token"], "google")
        else:
            if st.button("🔵 Google", width='stretch', key=f"g_{key_suffix}"):
                st.warning("Configure GOOGLE_CLIENT_ID in .env")

    with oc2:
        if _oauth_configured("github"):
            oauth = get_github_oauth()
            result = oauth.authorize_button(
                name="GitHub", icon="https://github.com/favicon.ico",
                redirect_uri="http://localhost:8501", scope="read:user user:email",
                key=f"github_{key_suffix}", width='stretch',
            )
            if result and result.get("token"):
                _handle_oauth_result(result["token"], "github")
        else:
            if st.button("⚫ GitHub", width='stretch', key=f"gh_{key_suffix}"):
                st.warning("Configure GITHUB_CLIENT_ID in .env")

    with oc3:
        if st.button("🟦 Microsoft", width='stretch', key=f"ms_{key_suffix}"):
            st.info("Microsoft OAuth - Coming soon")


def show():
    # Clean white background styling
    st.markdown("""
    <style>
    #MainMenu, footer, header, [data-testid="stToolbar"] {
        display: none !important;
    }
    [data-testid="stSidebar"] {
        display: none !important;
    }
    .main .block-container {
        padding: 2rem !important;
        max-width: 500px !important;
        background: white !important;
    }
    .main {
        background: white !important;
    }
    body {
        background: white !important;
    }
    [data-testid="stAppViewContainer"] {
        background: white !important;
    }
    .stTabs [data-baseweb="tab-list"] {
        background: #f8f9fa !important;
        border-radius: 8px !important;
        border: 1px solid #dee2e6 !important;
    }
    .stTabs [data-baseweb="tab"] {
        color: #495057 !important;
        font-weight: 500 !important;
    }
    .stTabs [data-baseweb="tab"][aria-selected="true"] {
        background: white !important;
        color: #007bff !important;
        border-bottom: 2px solid #007bff !important;
    }
    .stButton > button {
        background: white !important;
        color: #495057 !important;
        border: 1px solid #dee2e6 !important;
        border-radius: 6px !important;
        font-weight: 500 !important;
    }
    .stButton > button:hover {
        background: #f8f9fa !important;
        border-color: #adb5bd !important;
    }
    .stTextInput > div > div > input, .stTextArea > div > div > textarea {
        background: white !important;
        border: 1px solid #ced4da !important;
        border-radius: 6px !important;
        color: #495057 !important;
    }
    .stTextInput > div > div > input:focus, .stTextArea > div > div > textarea:focus {
        border-color: #007bff !important;
        box-shadow: 0 0 0 0.2rem rgba(0, 123, 255, 0.25) !important;
    }
    label {
        color: #495057 !important;
        font-weight: 500 !important;
    }
    </style>
    """, unsafe_allow_html=True)

    _, col, _ = st.columns([1, 2, 1])

    with col:
        st.markdown("<div style='height:2rem'></div>", unsafe_allow_html=True)

        # Header
        st.markdown("""
        <div style='text-align:center;margin-bottom:2rem'>
          <div style='font-size:2rem;font-weight:700;color:#212529;margin-bottom:0.5rem'>
            AI Data Analyst
          </div>
          <div style='color:#6c757d;font-size:1rem'>
            Enterprise Multi-Agent Analytics Platform
          </div>
        </div>
        """, unsafe_allow_html=True)

        # Dashboard Preview Button
        if st.button("📊 Dashboard Preview", width='stretch'):
            st.info("Dashboard preview - This would show sample dashboard")

        # Login container
        st.markdown("""
        <div style='background:white;border:1px solid #dee2e6;border-radius:8px;padding:2rem;margin-top:1rem'>
        """, unsafe_allow_html=True)

        tab_login, tab_reg = st.tabs(["🔑 Sign In", "✨ Create Account"])

        _reg_done = st.session_state.pop("_reg_success", None)
        _reg_email = st.session_state.pop("_reg_email", "")

        with tab_login:
            st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)

            if _reg_done:
                st.success("🎉 Account created! Sign in below.")

            _render_oauth_buttons("login")

            st.markdown("""
            <div style='text-align:center;margin:1rem 0;color:#6c757d;font-size:0.9rem'>
                or sign in with email
            </div>""", unsafe_allow_html=True)

            with st.form("login_form", clear_on_submit=False):
                email = st.text_input("Email", value=_reg_email, placeholder="you@company.com")
                password = st.text_input("Password", type="password", placeholder="Enter password")
                remember = st.checkbox("Remember me")
                submitted = st.form_submit_button("Sign In", width='stretch', type="primary")

            if submitted:
                if not email or not password:
                    st.error("⚠️ Please enter both email and password.")
                else:
                    with st.spinner("Authenticating..."):
                        token, result = login_user(email, password)
                    if token == "2fa_required":
                        st.session_state["_2fa_pending_user"] = result
                        st.rerun()
                    elif token:
                        st.session_state["auth_token"] = token
                        st.session_state["current_user"] = result
                        st.success(f"Welcome back, {result['name']}! 👋")
                        st.rerun()
                    else:
                        st.error(f"Sign in failed: {result}")

            st.markdown("""
            <p style='text-align:center;margin-top:1rem;'>
                <a href='#' style='color:#007bff;text-decoration:none;'>Forgot password?</a>
            </p>
            """, unsafe_allow_html=True)

        with tab_reg:
            st.markdown("<div style='height:1rem'></div>", unsafe_allow_html=True)
            _render_oauth_buttons("reg")

            st.markdown("""
            <div style='text-align:center;margin:1rem 0;color:#6c757d;font-size:0.9rem'>
                or create with email
            </div>""", unsafe_allow_html=True)

            with st.form("reg_form", clear_on_submit=True):
                name = st.text_input("Full Name", placeholder="Jane Smith")
                email_r = st.text_input("Email", placeholder="you@company.com", key="reg_email")
                password_r = st.text_input("Password", type="password", placeholder="Min 6 chars", key="reg_pw")
                password_r2 = st.text_input("Confirm Password", type="password", placeholder="Repeat", key="reg_pw2")
                agree = st.checkbox("I agree to Terms of Service")
                submitted_r = st.form_submit_button("Create Account", width='stretch', type="primary")

            if submitted_r:
                if not name or not email_r or not password_r:
                    st.error("⚠️ Please fill in all fields")
                elif not agree:
                    st.warning("📋 Please accept the Terms")
                elif password_r != password_r2:
                    st.error("🔒 Passwords do not match")
                elif len(password_r) < 6:
                    st.error("🔒 Password must be at least 6 characters")
                else:
                    with st.spinner("Creating account..."):
                        token, result = register_user(name, email_r, password_r)
                    if token:
                        st.session_state["_reg_success"] = True
                        st.session_state["_reg_email"] = email_r
                        st.rerun()
                    else:
                        st.error(f"Registration failed: {result}")

        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("""
        <div style='text-align:center;margin-top:2rem;color:#6c757d;font-size:0.85rem'>
            © 2026 AI Data Analyst Platform • Privacy • Terms
        </div>
        """, unsafe_allow_html=True)
