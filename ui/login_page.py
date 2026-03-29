import os
import streamlit as st
from dotenv import load_dotenv
from app_platform.auth.login import login_user
from app_platform.auth.register import register_user

load_dotenv()


def _set_auth(token: str, user: dict):
    """Set auth token in session state AND persist to browser cookie."""
    import time
    st.session_state["auth_token"] = token
    st.session_state["current_user"] = user
    st.session_state["_session_validated_at"] = time.time()
    # Write cookie so token survives browser refresh
    try:
        import extra_streamlit_components as stx
        _cm = stx.CookieManager(key="_cm_login")
        _cm.set("auth_token", token, max_age=60 * 60 * 24 * 7)  # 7 days
    except Exception:
        pass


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
        _set_auth(auth_token, user)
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


def _build_google_url(state: str, redirect_uri: str) -> str:
    import urllib.parse
    client_id = os.getenv("GOOGLE_CLIENT_ID", "")
    params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "response_type": "code",
        "scope": "openid email profile",
        "state": state,
        "prompt": "select_account",
        "access_type": "offline",
    }
    return "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode(params)


def _build_github_url(state: str, redirect_uri: str) -> str:
    import urllib.parse
    client_id = os.getenv("GITHUB_CLIENT_ID", "")
    params = {
        "client_id": client_id,
        "redirect_uri": redirect_uri,
        "scope": "read:user user:email",
        "state": state,
    }
    return "https://github.com/login/oauth/authorize?" + urllib.parse.urlencode(params)


def _exchange_code(provider: str, code: str, state: str, redirect_uri: str):
    """Exchange auth code for token and return (auth_token, user) tuple."""
    import httpx
    if provider == "google":
        resp = httpx.post("https://oauth2.googleapis.com/token", data={
            "code": code,
            "client_id": os.getenv("GOOGLE_CLIENT_ID"),
            "client_secret": os.getenv("GOOGLE_CLIENT_SECRET"),
            "redirect_uri": redirect_uri,
            "grant_type": "authorization_code",
        }, timeout=15)
        if resp.status_code != 200:
            raise ValueError(f"Google token exchange failed: {resp.text[:300]}")
        from app_platform.auth.oauth_handler import fetch_google_user
        return fetch_google_user(resp.json())
    else:
        resp = httpx.post(
            "https://github.com/login/oauth/access_token",
            data={
                "code": code,
                "client_id": os.getenv("GITHUB_CLIENT_ID"),
                "client_secret": os.getenv("GITHUB_CLIENT_SECRET"),
                "redirect_uri": redirect_uri,
            },
            headers={"Accept": "application/json"},
            timeout=15,
        )
        if resp.status_code != 200:
            raise ValueError(f"GitHub token exchange failed: {resp.text[:300]}")
        token_data = resp.json()
        if "error" in token_data:
            raise ValueError(f"GitHub error: {token_data.get('error_description', token_data['error'])}")
        from app_platform.auth.oauth_handler import fetch_github_user
        return fetch_github_user(token_data)


def _render_oauth_buttons(key_suffix: str):
    import secrets as _secrets
    REDIRECT_URI = "http://localhost:8501"

    # ── Handle OAuth callback (code returned in URL after provider redirect) ──
    qp = st.query_params.to_dict()
    code  = qp.get("code", "")
    state = qp.get("state", "")  # format: "provider:randomstate"

    if code and state and ":" in state:
        provider_from_state = state.split(":")[0]
        if provider_from_state in ("google", "github"):
            try:
                with st.spinner(f"Signing in with {provider_from_state.title()}..."):
                    auth_token, user = _exchange_code(
                        provider_from_state, code, state, REDIRECT_URI
                    )
                st.query_params.clear()
                _set_auth(auth_token, user)
                st.rerun()
            except Exception as _e:
                st.error(f"OAuth sign-in failed: {_e}")
                st.query_params.clear()
        else:
            st.query_params.clear()

    st.markdown("""
    <div style='text-align:center;font-size:.68rem;font-weight:700;letter-spacing:2px;
        color:rgba(255,255,255,.35);text-transform:uppercase;margin-bottom:.6rem'>
        ── Continue with ──
    </div>""", unsafe_allow_html=True)

    oc1, oc2 = st.columns(2)

    with oc1:
        if _oauth_configured("google"):
            _state = f"google:{_secrets.token_urlsafe(12)}"
            _url   = _build_google_url(_state, REDIRECT_URI)
            # Store provider as fallback in case state param is stripped
            if st.link_button("🔵  Google", url=_url, use_container_width=True):
                st.session_state["_oauth_provider_pending"] = "google"
        else:
            st.button("🔵  Google", use_container_width=True,
                      key=f"g_{key_suffix}", disabled=True,
                      help="Configure GOOGLE_CLIENT_ID in .env")

    with oc2:
        if _oauth_configured("github"):
            _state2 = f"github:{_secrets.token_urlsafe(12)}"
            _url2   = _build_github_url(_state2, REDIRECT_URI)
            if st.link_button("⚫  GitHub", url=_url2, use_container_width=True):
                st.session_state["_oauth_provider_pending"] = "github"
        else:
            st.button("⚫  GitHub", use_container_width=True,
                      key=f"gh_{key_suffix}", disabled=True,
                      help="Configure GITHUB_CLIENT_ID in .env")


def show():
    st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=Space+Grotesk:wght@600;700;800&display=swap');

#MainMenu,footer,header,[data-testid="stToolbar"]{display:none!important}
[data-testid="stSidebar"]{display:none!important}
[data-testid="stSidebarNav"],[data-testid="stSidebarNavItems"]{display:none!important}
.main .block-container{padding:0!important;max-width:100%!important}
/* OAuth link buttons */
[data-testid="stLinkButton"] a {
    background:rgba(255,255,255,0.08)!important;
    border:1px solid rgba(255,255,255,0.18)!important;
    border-radius:12px!important;
    color:#f1f5f9!important;
    font-weight:600!important;
    font-size:.88rem!important;
    padding:.55rem 1rem!important;
    text-decoration:none!important;
    display:flex!important;align-items:center!important;justify-content:center!important;
    transition:all .2s!important;
}
[data-testid="stLinkButton"] a:hover {
    background:rgba(99,102,241,0.2)!important;
    border-color:rgba(99,102,241,0.5)!important;
    transform:translateY(-1px)!important;
}
.main{background:transparent!important}

/* ── Keyframes ── */
@keyframes bgShift{0%,100%{background-position:0% 50%}50%{background-position:100% 50%}}
@keyframes orbA{0%,100%{transform:translate(0,0) scale(1);opacity:.4}40%{transform:translate(60px,-80px) scale(1.1);opacity:.55}70%{transform:translate(-40px,50px) scale(.95);opacity:.3}}
@keyframes orbB{0%,100%{transform:translate(0,0) scale(1);opacity:.3}35%{transform:translate(-70px,60px) scale(1.08);opacity:.45}65%{transform:translate(50px,-40px) scale(.92);opacity:.22}}
@keyframes orbC{0%,100%{transform:translate(0,0) scale(1);opacity:.2}50%{transform:translate(30px,80px) scale(1.15);opacity:.35}}
@keyframes slideDown{from{transform:translateY(-35px);opacity:0}to{transform:translateY(0);opacity:1}}
@keyframes slideUp{from{transform:translateY(50px);opacity:0}to{transform:translateY(0);opacity:1}}
@keyframes fadeIn{from{opacity:0}to{opacity:1}}
@keyframes badgePop{0%{transform:scale(.6);opacity:0}80%{transform:scale(1.08)}100%{transform:scale(1);opacity:1}}
@keyframes marquee{0%{transform:translateX(0%)}100%{transform:translateX(-50%)}}
@keyframes shimmerTitle{0%,100%{background-position:0% 50%}50%{background-position:100% 50%}}
@keyframes cardGlow{0%,100%{box-shadow:0 20px 60px rgba(99,102,241,.25),0 0 0 1px rgba(255,255,255,.08)}50%{box-shadow:0 20px 60px rgba(99,102,241,.5),0 0 0 1px rgba(99,102,241,.3)}}
@keyframes scanline{0%{transform:translateY(-100%)}100%{transform:translateY(100vh)}}
@keyframes particleDrift{0%{transform:translateY(0) translateX(0);opacity:0}10%{opacity:.6}90%{opacity:.3}100%{transform:translateY(-100vh) translateX(40px);opacity:0}}

/* ── Background — cinematic deep space ── */
[data-testid="stAppViewContainer"]{
    background:
        radial-gradient(ellipse at 15% 15%,rgba(99,102,241,.5) 0%,transparent 40%),
        radial-gradient(ellipse at 85% 85%,rgba(168,85,247,.4) 0%,transparent 40%),
        radial-gradient(ellipse at 50% 0%,rgba(6,182,212,.15) 0%,transparent 50%),
        radial-gradient(ellipse at 50% 100%,rgba(99,102,241,.1) 0%,transparent 50%),
        linear-gradient(160deg,#020210 0%,#06041a 30%,#040c1a 60%,#020210 100%) !important;
    min-height:100vh;
    background-size:400% 400%;
    animation:bgShift 25s ease infinite;
}
/* Floating orb 1 — top left */
[data-testid="stAppViewContainer"]::before{
    content:'';position:fixed;top:5%;left:5%;
    width:600px;height:600px;
    background:radial-gradient(circle,rgba(99,102,241,.18) 0%,rgba(99,102,241,.05) 40%,transparent 70%);
    border-radius:50%;animation:orbA 28s ease-in-out infinite;pointer-events:none;z-index:0;
}
/* Floating orb 2 — bottom right */
[data-testid="stAppViewContainer"]::after{
    content:'';position:fixed;bottom:5%;right:5%;
    width:500px;height:500px;
    background:radial-gradient(circle,rgba(168,85,247,.15) 0%,rgba(168,85,247,.04) 40%,transparent 70%);
    border-radius:50%;animation:orbB 35s ease-in-out infinite;pointer-events:none;z-index:0;
}
/* Scanline effect — subtle moving line */
.main::before{
    content:'';position:fixed;top:0;left:0;right:0;height:2px;
    background:linear-gradient(90deg,transparent,rgba(99,102,241,.4),rgba(6,182,212,.3),transparent);
    animation:scanline 8s linear infinite;pointer-events:none;z-index:1;opacity:.5;
}
/* Grid overlay — subtle dot pattern */
.main::after{
    content:'';position:fixed;top:0;left:0;right:0;bottom:0;
    background-image:radial-gradient(rgba(99,102,241,.08) 1px,transparent 1px);
    background-size:40px 40px;pointer-events:none;z-index:0;
}

/* ── Marquee banner ── */
.mq-wrap{
    overflow:hidden;
    background:linear-gradient(90deg,rgba(99,102,241,.12),rgba(139,92,246,.1),rgba(6,182,212,.08));
    border:1px solid rgba(99,102,241,.25);
    border-radius:14px;padding:.7rem 0;margin-bottom:1.6rem;
    animation:slideDown .7s ease-out;
    position:relative;
}
.mq-inner{
    display:inline-block;white-space:nowrap;
    animation:marquee 55s linear infinite;
    font-size:.88rem;font-weight:600;
    color:rgba(241,245,249,.95);letter-spacing:.3px;
    text-shadow:none;
    -webkit-text-fill-color:rgba(241,245,249,.95);
}
.mq-inner span{margin:0 1.2rem;}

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

/* ── Card — premium glass ── */
.login-card{
    background:rgba(10,8,28,.65);
    backdrop-filter:blur(40px) saturate(180%);-webkit-backdrop-filter:blur(40px) saturate(180%);
    border:1px solid rgba(255,255,255,.12);
    border-radius:28px;padding:2.6rem;
    animation:slideUp .9s ease-out,cardGlow 6s ease-in-out infinite;
    position:relative;overflow:hidden;
    box-shadow:0 32px 80px rgba(0,0,0,.6),inset 0 1px 0 rgba(255,255,255,.1);
}
/* Top shimmer line */
.login-card::before{
    content:'';position:absolute;top:0;left:0;right:0;height:1px;
    background:linear-gradient(90deg,transparent,rgba(99,102,241,.8),rgba(6,182,212,.5),transparent);
}
/* Inner glow orb */
.login-card::after{
    content:'';position:absolute;top:-80px;right:-80px;
    width:240px;height:240px;
    background:radial-gradient(circle,rgba(99,102,241,.12),transparent 70%);
    border-radius:50%;pointer-events:none;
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
            <span>🧠 COGNIDATA</span>
            <span>📊 150+ Chart Types</span>
            <span>🤖 6 Intelligent AI Agents</span>
            <span>⚡ Real-time Data Processing</span>
            <span>🔮 AutoML Powered Insights</span>
            <span>🛡️ Enterprise-Grade Security</span>
            <span>🎯 Production Ready Platform</span>
            <span>💎 GPT-4 Intelligence</span>
            <span>🧠 COGNIDATA</span>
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
        <div class='hero-title'>🧠 COGNIDATA</div>
        <div class='hero-sub'>LLM Powered Data Analyst Platform</div>
        <div class='badges-row'>
          <span class='badge-item' style='animation-delay:.1s'>🤖 6 AI Agents</span>
          <span class='badge-item' style='animation-delay:.2s'>📊 150+ Charts</span>
          <span class='badge-item' style='animation-delay:.3s'>⚡ Real-time</span>
          <span class='badge-item' style='animation-delay:.4s'>🔮 AutoML</span>
          <span class='badge-item' style='animation-delay:.5s'>🔐 Secure</span>
        </div>
        """, unsafe_allow_html=True)

        # ── Login card ────────────────────────────────────────────────────────
        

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
                        _set_auth(token, result)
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
                        _set_auth(token, user)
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
            &copy; 2026 COGNIDATA &nbsp;·&nbsp; LLM Powered Data Analyst
          </div>
        </div>""", unsafe_allow_html=True)
