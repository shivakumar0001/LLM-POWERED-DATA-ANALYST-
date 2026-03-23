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
        os.getenv(k, "").strip() not in (
            "", "your_google_client_id", "your_google_client_secret",
            "your_github_client_id", "your_github_client_secret"
        )
        for k in keys[provider]
    )


def _handle_oauth_result(token, provider: str):
    if not token:
        return
    try:
        from app_platform.auth.oauth_handler import fetch_google_user, fetch_github_user
        fetchers = {"google": fetch_google_user, "github": fetch_github_user}
        auth_token, user = fetchers[provider](token)
        import time
        st.session_state["auth_token"] = auth_token
        st.session_state["current_user"] = user
        st.session_state["_session_validated_at"] = time.time()
        st.rerun()
    except Exception as e:
        st.error(f"OAuth error: {e}")


def _is_state_error(e) -> bool:
    msg = str(e).upper()
    return "STATE" in msg and ("DOES NOT MATCH" in msg or "OUT OF DATE" in msg)


def _is_rerun(e) -> bool:
    """Streamlit rerun raises an internal exception — never catch it."""
    t = type(e).__name__
    return "Rerun" in t or "StopException" in t or "RerunData" in str(e)[:60]


def _render_oauth_buttons(key_suffix: str):
    from app_platform.auth.oauth_handler import get_google_oauth, get_github_oauth

    REDIRECT_URI = "http://localhost:8501"

    # Clear stale OAuth state params on fresh render
    qp = st.query_params.to_dict()
    if "code" in qp and "state" not in qp:
        st.query_params.clear()

    st.markdown("""
    <div style='text-align:center;font-size:.68rem;font-weight:700;letter-spacing:2px;
        color:rgba(255,255,255,.25);text-transform:uppercase;margin-bottom:.8rem'>
        ── Continue with ──
    </div>""", unsafe_allow_html=True)

    oc1, oc2 = st.columns(2)
    with oc1:
        if _oauth_configured("google"):
            try:
                oauth = get_google_oauth()
                result = oauth.authorize_button(
                    name="Google", icon="https://www.google.com/favicon.ico",
                    redirect_uri=REDIRECT_URI, scope="openid email profile",
                    key=f"google_{key_suffix}", use_container_width=True,
                    extras_params={"prompt": "select_account"},
                )
                if result and result.get("token"):
                    _handle_oauth_result(result["token"], "google")
            except BaseException as _e:
                if _is_rerun(_e):
                    raise
                if _is_state_error(_e):
                    st.query_params.clear()
                    st.rerun()
                else:
                    st.error(f"Google OAuth error: {_e}")
        else:
            if st.button("🔵 Google", use_container_width=True, key=f"g_{key_suffix}"):
                st.warning("Configure GOOGLE_CLIENT_ID in .env")

    with oc2:
        if _oauth_configured("github"):
            try:
                oauth = get_github_oauth()
                result = oauth.authorize_button(
                    name="GitHub", icon="https://github.com/favicon.ico",
                    redirect_uri=REDIRECT_URI, scope="read:user user:email",
                    key=f"github_{key_suffix}", use_container_width=True,
                )
                if result and result.get("token"):
                    _handle_oauth_result(result["token"], "github")
            except BaseException as _e:
                if _is_rerun(_e):
                    raise
                if _is_state_error(_e):
                    st.query_params.clear()
                    st.rerun()
                else:
                    st.error(f"GitHub OAuth error: {_e}")
        else:
            if st.button("⚫ GitHub", use_container_width=True, key=f"gh_{key_suffix}"):
                st.warning("Configure GITHUB_CLIENT_ID in .env")


def show():
    st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Space+Grotesk:wght@600;700;800&display=swap');

#MainMenu,footer,header,[data-testid="stToolbar"]{display:none!important}
[data-testid="stSidebar"]{display:none!important}
.main .block-container{padding:0!important;max-width:100%!important}
.main{background:transparent!important}

/* ── Keyframes ── */
@keyframes bgShift{0%,100%{background-position:0% 50%}50%{background-position:100% 50%}}
@keyframes orbA{0%,100%{transform:translate(0,0);opacity:.35}40%{transform:translate(50px,-60px);opacity:.5}70%{transform:translate(-30px,40px);opacity:.28}}
@keyframes orbB{0%,100%{transform:translate(0,0);opacity:.25}35%{transform:translate(-60px,50px);opacity:.4}65%{transform:translate(40px,-30px);opacity:.2}}
@keyframes slideDown{from{transform:translateY(-35px);opacity:0}to{transform:translateY(0);opacity:1}}
@keyframes slideUp{from{transform:translateY(50px);opacity:0}to{transform:translateY(0);opacity:1}}
@keyframes fadeIn{from{opacity:0}to{opacity:1}}
@keyframes badgePop{0%{transform:scale(.6);opacity:0}80%{transform:scale(1.08)}100%{transform:scale(1);opacity:1}}
@keyframes marquee{0%{transform:translateX(100%)}100%{transform:translateX(-100%)}}
@keyframes shimmerTitle{0%,100%{background-position:0% 50%}50%{background-position:100% 50%}}
@keyframes cardGlow{0%,100%{box-shadow:0 8px 40px rgba(99,102,241,.2),0 0 0 1px rgba(255,255,255,.08)}50%{box-shadow:0 8px 40px rgba(99,102,241,.4),0 0 0 1px rgba(99,102,241,.25)}}

/* ── Background ── */
[data-testid="stAppViewContainer"]{
    background:
        radial-gradient(ellipse at 12% 12%,rgba(99,102,241,.45) 0%,transparent 42%),
        radial-gradient(ellipse at 88% 88%,rgba(168,85,247,.35) 0%,transparent 42%),
        radial-gradient(ellipse at 50% 50%,rgba(6,182,212,.1) 0%,transparent 55%),
        linear-gradient(135deg,#020210 0%,#080618 40%,#050c18 70%,#020210 100%) !important;
    min-height:100vh;
    background-size:400% 400%;
    animation:bgShift 20s ease infinite;
}
[data-testid="stAppViewContainer"]::before{
    content:'';position:fixed;top:3%;left:3%;
    width:520px;height:520px;
    background:radial-gradient(circle,rgba(99,102,241,.15),transparent 70%);
    border-radius:50%;animation:orbA 25s ease-in-out infinite;pointer-events:none;z-index:0;
}
[data-testid="stAppViewContainer"]::after{
    content:'';position:fixed;bottom:3%;right:3%;
    width:420px;height:420px;
    background:radial-gradient(circle,rgba(168,85,247,.12),transparent 70%);
    border-radius:50%;animation:orbB 30s ease-in-out infinite;pointer-events:none;z-index:0;
}

/* ── Marquee banner ── */
.mq-wrap{
    overflow:hidden;
    background:linear-gradient(90deg,rgba(99,102,241,.1),rgba(139,92,246,.08),rgba(6,182,212,.07));
    border:1px solid rgba(99,102,241,.22);
    border-radius:14px;padding:.7rem 0;margin-bottom:1.6rem;
    animation:slideDown .7s ease-out;
}
.mq-inner{
    display:inline-block;white-space:nowrap;
    animation:marquee 24s linear infinite;
    font-size:.87rem;font-weight:600;
    color:rgba(165,180,252,.82);letter-spacing:.3px;
}
.mq-inner span{margin:0 2.5rem;}

/* ── Hero ── */
.hero-title{
    font-family:'Space Grotesk',sans-serif;
    font-size:2.9rem;font-weight:800;
    background:linear-gradient(135deg,#fff 0%,#a5b4fc 35%,#c084fc 65%,#67e8f9 100%);
    background-size:300% 300%;
    -webkit-background-clip:text;-webkit-text-fill-color:transparent;
    animation:shimmerTitle 7s ease infinite,slideDown .8s ease-out;
    text-align:center;line-height:1.1;margin-bottom:.45rem;
}
.hero-sub{
    text-align:center;color:rgba(255,255,255,.42);
    font-size:.93rem;font-weight:500;letter-spacing:.4px;
    animation:fadeIn 1.2s ease-out .3s both;margin-bottom:1.1rem;
}
.badges-row{
    display:flex;justify-content:center;flex-wrap:wrap;gap:.45rem;
    margin-bottom:1.7rem;animation:fadeIn 1s ease-out .5s both;
}
.badge-item{
    display:inline-block;padding:.32rem .85rem;
    background:rgba(99,102,241,.11);border:1px solid rgba(99,102,241,.28);
    border-radius:20px;color:rgba(165,180,252,.88);
    font-size:.78rem;font-weight:600;
    animation:badgePop .5s ease-out both;
}

/* ── Card ── */
.login-card{
    background:rgba(255,255,255,.05);
    backdrop-filter:blur(28px);-webkit-backdrop-filter:blur(28px);
    border:1px solid rgba(255,255,255,.1);
    border-radius:26px;padding:2.4rem;
    animation:slideUp .9s ease-out,cardGlow 5s ease-in-out infinite;
    position:relative;overflow:hidden;
}
.login-card::before{
    content:'';position:absolute;top:-70px;right:-70px;
    width:220px;height:220px;
    background:radial-gradient(circle,rgba(99,102,241,.1),transparent);
    border-radius:50%;animation:orbA 18s ease-in-out infinite;pointer-events:none;
}

/* ── Inputs ── */
[data-baseweb="input"],[data-baseweb="base-input"]{
    background:#12102a !important;
    border:1.5px solid rgba(255,255,255,.12) !important;
    border-radius:12px !important;transition:all .3s ease !important;
}
[data-baseweb="input"] input,input{
    background:#12102a !important;color:#fff !important;
    -webkit-text-fill-color:#fff !important;
}
input:-webkit-autofill{
    -webkit-box-shadow:0 0 0 1000px #12102a inset !important;
    -webkit-text-fill-color:#fff !important;
}
[data-baseweb="input"]:focus-within{
    border-color:#6366f1 !important;
    box-shadow:0 0 0 3px rgba(99,102,241,.28),0 0 18px rgba(99,102,241,.18) !important;
    transform:translateY(-1px);
}

/* ── Tabs ── */
.stTabs [data-baseweb="tab-list"]{
    background:rgba(255,255,255,.05) !important;
    border-radius:14px !important;border:1px solid rgba(255,255,255,.08) !important;
    padding:4px !important;
}
.stTabs [data-baseweb="tab"]{
    color:rgba(255,255,255,.5) !important;border-radius:10px !important;
    transition:all .3s ease !important;font-weight:600 !important;
}
.stTabs [data-baseweb="tab"]:hover{color:rgba(255,255,255,.85) !important;}
.stTabs [data-baseweb="tab"][aria-selected="true"]{
    background:linear-gradient(135deg,#6366f1,#a855f7) !important;
    color:#fff !important;box-shadow:0 4px 15px rgba(99,102,241,.4) !important;
}

/* ── Buttons ── */
.stButton>button{
    background:linear-gradient(135deg,#6366f1,#8b5cf6,#a855f7) !important;
    color:#fff !important;border:none !important;border-radius:12px !important;
    font-weight:700 !important;letter-spacing:.3px !important;
    transition:all .3s ease !important;
    box-shadow:0 4px 15px rgba(99,102,241,.35) !important;
}
.stButton>button:hover{
    transform:translateY(-2px) !important;
    box-shadow:0 8px 25px rgba(99,102,241,.55) !important;
}
.stButton>button:active{transform:translateY(0) !important;}

/* ── OR divider ── */
.or-div{
    display:flex;align-items:center;gap:.9rem;
    margin:1.1rem 0;color:rgba(255,255,255,.2);
    font-size:.72rem;font-weight:700;letter-spacing:1px;text-transform:uppercase;
}
.or-div::before,.or-div::after{
    content:'';flex:1;height:1px;
    background:linear-gradient(90deg,transparent,rgba(255,255,255,.13),transparent);
}

/* ── Misc ── */
.pw-hint{
    background:rgba(99,102,241,.07);border-left:3px solid rgba(99,102,241,.45);
    border-radius:0 8px 8px 0;padding:.65rem .9rem;
    font-size:.8rem;color:rgba(255,255,255,.45);margin:.7rem 0;
}
.success-banner{
    background:linear-gradient(135deg,rgba(16,185,129,.14),rgba(6,182,212,.1));
    border:1px solid rgba(16,185,129,.32);border-radius:12px;
    padding:.9rem;text-align:center;margin-bottom:.9rem;
    animation:slideDown .5s ease-out;
}
.twofa-box{
    background:rgba(99,102,241,.08);border:1px solid rgba(99,102,241,.22);
    border-radius:14px;padding:1.1rem;text-align:center;
    margin:1rem 0;animation:fadeIn .5s ease-out;
}
.login-footer{
    text-align:center;margin-top:1.8rem;animation:fadeIn 1.5s ease-out 1s both;
}
p,span,div,label{color:rgba(255,255,255,.85) !important;}
[style*="-webkit-text-fill-color: transparent"]{-webkit-text-fill-color:transparent !important;}
</style>
""", unsafe_allow_html=True)

    _, col, _ = st.columns([1, 2, 1])

    with col:
        st.markdown("<div style='height:1.8rem'></div>", unsafe_allow_html=True)

        # ── Scrolling marquee ─────────────────────────────────────────────────
        st.markdown("""
        <div class='mq-wrap'>
          <div class='mq-inner'>
            <span>🚀 AI-Powered Analytics</span>
            <span>📊 150+ Chart Types</span>
            <span>🤖 6 Intelligent AI Agents</span>
            <span>⚡ Real-time Data Processing</span>
            <span>🔮 AutoML Powered Insights</span>
            <span>🛡️ Enterprise-Grade Security</span>
            <span>🎯 Production Ready Platform</span>
            <span>💎 GPT-4 Intelligence</span>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Hero title + badges ───────────────────────────────────────────────
        st.markdown("""
        <div class='hero-title'>🚀 AI Data Analyst</div>
        <div class='hero-sub'>Enterprise Multi-Agent Analytics Platform</div>
        <div class='badges-row'>
          <span class='badge-item' style='animation-delay:.1s'>🤖 6 AI Agents</span>
          <span class='badge-item' style='animation-delay:.2s'>📊 150+ Charts</span>
          <span class='badge-item' style='animation-delay:.3s'>⚡ Real-time</span>
          <span class='badge-item' style='animation-delay:.4s'>🔮 AutoML</span>
          <span class='badge-item' style='animation-delay:.5s'>🔐 Secure</span>
        </div>
        """, unsafe_allow_html=True)

        # ── Login card ────────────────────────────────────────────────────────
        st.markdown("<div class='login-card'>", unsafe_allow_html=True)

        tab_login, tab_reg = st.tabs(["🔑  Sign In", "✨  Create Account"])

        _reg_done = st.session_state.pop("_reg_success", None)
        _reg_email = st.session_state.pop("_reg_email", "")

        # ── SIGN IN ───────────────────────────────────────────────────────────
        with tab_login:
            st.markdown("<div style='height:.5rem'></div>", unsafe_allow_html=True)

            if _reg_done:
                st.markdown("""
                <div class='success-banner'>
                  <div style='color:#10b981;font-weight:700;font-size:1rem'>🎉 Account created!</div>
                  <div style='color:rgba(255,255,255,.5);font-size:.85rem;margin-top:.25rem'>Sign in below to get started</div>
                </div>""", unsafe_allow_html=True)

            _render_oauth_buttons("login")

            st.markdown("<div class='or-div'>or sign in with email</div>", unsafe_allow_html=True)

            with st.form("login_form", clear_on_submit=False):
                email = st.text_input("📧 Email", value=_reg_email, placeholder="you@company.com")
                password = st.text_input("🔒 Password", type="password", placeholder="Enter your password")
                st.checkbox("Remember me", value=False)
                submitted = st.form_submit_button("🚀  Sign In", use_container_width=True, type="primary")

            if submitted:
                if not email or not password:
                    st.error("⚠️ Please enter both email and password.")
                else:
                    with st.spinner("🔐 Authenticating..."):
                        token, result = login_user(email, password)
                    if token == "2fa_required":
                        st.session_state["_2fa_pending_user"] = result
                        st.rerun()
                    elif token:
                        st.session_state["auth_token"] = token
                        st.session_state["current_user"] = result
                        # Pre-stamp validation time so app.py skips DB check immediately
                        import time
                        st.session_state["_session_validated_at"] = time.time()
                        st.rerun()
                    else:
                        st.error(f"🔐 {result}")

            _pending = st.session_state.get("_2fa_pending_user")
            if _pending:
                st.markdown("""
                <div class='twofa-box'>
                  <div style='color:rgba(165,180,252,.9);font-weight:700;font-size:.98rem'>🔐 Two-Factor Authentication</div>
                  <div style='color:rgba(255,255,255,.42);font-size:.83rem;margin-top:.35rem'>Enter the 6-digit code from your authenticator app</div>
                </div>""", unsafe_allow_html=True)
                with st.form("totp_form"):
                    totp_code = st.text_input("Code", placeholder="000000", max_chars=6)
                    c1, c2 = st.columns(2)
                    verify_btn = c1.form_submit_button("✅ Verify", use_container_width=True)
                    cancel_btn = c2.form_submit_button("✖ Cancel", use_container_width=True)
                if verify_btn and totp_code:
                    from app_platform.auth.totp_service import verify_totp
                    from app_platform.auth.login import complete_login_after_2fa
                    if verify_totp(_pending["totp_secret"], totp_code):
                        token, user = complete_login_after_2fa(_pending)
                        del st.session_state["_2fa_pending_user"]
                        st.session_state["auth_token"] = token
                        st.session_state["current_user"] = user
                        import time
                        st.session_state["_session_validated_at"] = time.time()
                        st.rerun()
                    else:
                        st.error("❌ Invalid code")
                if cancel_btn:
                    del st.session_state["_2fa_pending_user"]
                    st.rerun()

        # ── CREATE ACCOUNT ────────────────────────────────────────────────────
        with tab_reg:
            st.markdown("<div style='height:.5rem'></div>", unsafe_allow_html=True)
            _render_oauth_buttons("reg")

            st.markdown("<div class='or-div'>or create with email</div>", unsafe_allow_html=True)

            with st.form("reg_form", clear_on_submit=True):
                name = st.text_input("👤 Full Name", placeholder="Jane Smith")
                email_r = st.text_input("📧 Email", placeholder="you@company.com", key="reg_email")
                password_r = st.text_input("🔒 Password", type="password", placeholder="Min 6 characters", key="reg_pw")
                password_r2 = st.text_input("🔒 Confirm Password", type="password", placeholder="Repeat password", key="reg_pw2")
                agree = st.checkbox("✅ I agree to the Terms of Service & Privacy Policy")
                submitted_r = st.form_submit_button("✨  Create Account", use_container_width=True, type="primary")

            st.markdown("""
            <div class='pw-hint'>
              🔑 Use at least 6 characters with a mix of letters and numbers.
            </div>""", unsafe_allow_html=True)

            if submitted_r:
                if not name or not email_r or not password_r:
                    st.error("⚠️ Please fill in all fields")
                elif not agree:
                    st.warning("📋 Please accept the Terms of Service")
                elif password_r != password_r2:
                    st.error("🔒 Passwords do not match")
                elif len(password_r) < 6:
                    st.error("🔒 Password must be at least 6 characters")
                else:
                    with st.spinner("✨ Creating your account..."):
                        token, result = register_user(name, email_r, password_r)
                    if token:
                        import time
                        st.session_state["_reg_success"] = True
                        st.session_state["_reg_email"] = email_r
                        st.rerun()
                    else:
                        st.error(f"❌ {result}")

        st.markdown("</div>", unsafe_allow_html=True)

        # ── Footer ────────────────────────────────────────────────────────────
        st.markdown("""
        <div class='login-footer'>
          <div style='color:rgba(255,255,255,.22);font-size:.76rem;margin-bottom:.35rem'>
            🔒 256-bit encrypted &nbsp;·&nbsp; SOC 2 compliant &nbsp;·&nbsp; GDPR ready
          </div>
          <div style='color:rgba(255,255,255,.1);font-size:.68rem'>
            &copy; 2026 AI Data Analyst Platform &nbsp;·&nbsp; Enterprise Analytics
          </div>
        </div>""", unsafe_allow_html=True)
