import streamlit as st
from config.settings import APP_TITLE, APP_LAYOUT

# Page config
st.set_page_config(
    page_title=APP_TITLE,
    layout=APP_LAYOUT,
    page_icon="📊",
    initial_sidebar_state="expanded"
)

# ── Platform bootstrap (runs once) ────────────────────────────────────────────
if "platform_ready" not in st.session_state:
    try:
        from app_platform.seed import seed
        seed()
    except Exception as _e:
        pass
    st.session_state["platform_ready"] = True

# ── Performance Agent — start background monitor once per server process ───────
if "perf_agent_started" not in st.session_state:
    try:
        from services.performance_agent import start as _pa_start
        _pa_start()
    except Exception:
        pass
    st.session_state["perf_agent_started"] = True

# ── OAuth callback — must run BEFORE auth gate ────────────────────────────────
_qp = st.query_params.to_dict()
_has_code  = bool(_qp.get("code"))
_state_val = _qp.get("state", "")

if _has_code and not st.session_state.get("_oauth_processing"):
    _cb_provider = None
    if ":" in _state_val:
        _p = _state_val.split(":")[0]
        if _p in ("google", "github"):
            _cb_provider = _p
    if not _cb_provider:
        _cb_provider = st.session_state.get("_oauth_provider_pending")

    if _cb_provider in ("google", "github"):
        # Mark as processing immediately to prevent double-execution on rerun
        st.session_state["_oauth_processing"] = True
        _saved_code = _qp["code"]
        # Clear URL params immediately so code isn't reused on next rerun
        st.query_params.clear()
        try:
            from ui.login_page import _exchange_code, _set_auth
            with st.spinner(f"⏳ Completing {_cb_provider.title()} sign-in..."):
                _cb_token, _cb_user = _exchange_code(
                    _cb_provider, _saved_code, _state_val, "http://localhost:8501"
                )
            st.session_state.pop("_oauth_processing", None)
            st.session_state.pop("_oauth_provider_pending", None)
            _set_auth(_cb_token, _cb_user)
            st.rerun()
        except Exception as _cb_err:
            st.session_state.pop("_oauth_processing", None)
            st.session_state.pop("_oauth_provider_pending", None)
            st.error(f"❌ {_cb_provider.title()} sign-in failed: {_cb_err}")
            st.info("Please try signing in again.")
            if st.button("← Back to Login"):
                st.rerun()
            st.stop()

# ── Auth gate — restore token from cookie on refresh ─────────────────────────
from app_platform.user.session_manager import get_current_user, logout

# Restore auth_token from browser cookie ONLY when missing (not on every rerun)
if "auth_token" not in st.session_state and not st.session_state.get("_cookie_checked"):
    st.session_state["_cookie_checked"] = True
    try:
        import extra_streamlit_components as stx
        _cm = stx.CookieManager(key="_cm_restore")
        _saved_token = _cm.get("auth_token")
        if _saved_token:
            st.session_state["auth_token"] = _saved_token
    except Exception:
        pass

_current_user = get_current_user()
if _current_user is None:
    from ui.login_page import show as _show_login
    _show_login()
    st.stop()

# ── Heavy imports — only reached after successful auth ────────────────────────
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ── CSS — version-keyed cache, auto-reloads when file changes ─────────────────
import os as _os
_css_path = _os.path.join(_os.path.dirname(__file__), "assets", "styles.css")
_css_mtime = int(_os.path.getmtime(_css_path)) if _os.path.exists(_css_path) else 0
_css_key = f"_css_{_css_mtime}"
if _css_key not in st.session_state:
    # Clear any old cached CSS
    for _k in [k for k in st.session_state if k.startswith("_css")]:
        del st.session_state[_k]
    try:
        st.session_state[_css_key] = open(_css_path, encoding="utf-8").read()
    except Exception:
        st.session_state[_css_key] = ""
st.markdown(f"<style>/* v{_css_mtime} */\n{st.session_state[_css_key]}</style>", unsafe_allow_html=True)

# ── Sliding Text Banner ────────────────────────────────────────────────────────
st.markdown("""
<div class="marquee-container">
    <div class="marquee-text">
        <span>🚀 Welcome to COGNIDATA — LLM Powered Data Analyst</span>
        <span>📊 150+ Chart Types Available</span>
        <span>🤖 6 AI Agents Working for You</span>
        <span>⚡ Real-time Data Processing</span>
        <span>🔮 AutoML Powered Insights</span>
        <span>🛡️ Enterprise-Grade Security</span>
        <span>🎯 Production Ready & Validated</span>
        <span>💎 Built with Streamlit &amp; OpenAI GPT-4</span>
        <span>🚀 Welcome to COGNIDATA — LLM Powered Data Analyst</span>
        <span>📊 150+ Chart Types Available</span>
        <span>🤖 6 AI Agents Working for You</span>
        <span>⚡ Real-time Data Processing</span>
        <span>🔮 AutoML Powered Insights</span>
        <span>🛡️ Enterprise-Grade Security</span>
        <span>🎯 Production Ready & Validated</span>
        <span>💎 Built with Streamlit &amp; OpenAI GPT-4</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Glassmorphism design system (CSS already loaded above from file) ──────────

# ── Dark mode — add CSS class instead of re-injecting styles ─────────────────
if st.session_state.get("display_mode") == "Dark":
    st.markdown("""<script>
    document.querySelector('[data-testid="stAppViewContainer"]')?.classList.add('dark-mode');
    </script>""", unsafe_allow_html=True)

# Import modules — use service layer for caching
from services.data_service import DataService
from services.ai_service import AIService
# Keep direct imports as fallback aliases so existing page code still works
from data_pipeline.loader import load_dataset, get_dataset_info
from data_pipeline.cleaner import clean_data, detect_column_types
from ai_agent.controller_agent import decide_task
from ai_agent.data_agent import analyze_data
from ai_agent.visualization_agent import create_visualization
from ai_agent.insight_agent import generate_insight
from ai_agent.ml_agent import detect_anomalies
from dashboards.chart_factory import ChartFactory

# ── Session state defaults ────────────────────────────────────────────────────
if 'df' not in st.session_state:
    st.session_state.df = None
if 'df_original' not in st.session_state:
    st.session_state.df_original = None
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'filters_applied' not in st.session_state:
    st.session_state.filters_applied = False
if 'openai_api_key' not in st.session_state:
    import os
    from dotenv import load_dotenv
    load_dotenv(override=True)
    key = os.getenv("OPENAI_API_KEY", "")
    st.session_state.openai_api_key = "" if key == "your_openai_api_key_here" else key

# ── Restore dataset from temp file if session was refreshed ──────────────────
if st.session_state.df is None:
    try:
        import os, pickle, tempfile
        _uid = st.session_state.get("current_user", {}).get("id", "")
        if _uid:
            _df_path = os.path.join(tempfile.gettempdir(), f"ai_analyst_df_{_uid}.pkl")
            if os.path.exists(_df_path):
                import pandas as _pd_restore
                st.session_state.df = pickle.loads(open(_df_path, "rb").read())
                st.session_state.df_original = st.session_state.df.copy()
    except Exception:
        pass

# ── Sidebar ────────────────────────────────────────────────────────────────────
_u = st.session_state.get("current_user", {})
_uname = _u.get("name", "User")
_urole = _u.get("role", "user")
_is_admin = _urole == "admin"
_is_admin_flag = _is_admin

# Nav pages definition
_NAV = [
    ("📊", "Dashboard"),
    ("📤", "Upload Dataset"),
    ("💬", "AI Chat"),
    ("🧠", "AI Analyst"),
    ("🔬", "Advanced Analytics"),
    ("📡", "Live Visualization"),
    ("🔮", "AutoML"),
    ("📈", "Reports"),
    ("👤", "My Profile"),
    ("⚙️", "Settings"),
]

# Track selected page in session state
if "_nav_page" not in st.session_state:
    st.session_state["_nav_page"] = "Dashboard"

# Handle admin nav overrides
if st.session_state.pop("_goto_admin", False):
    st.session_state["_nav_page"] = "Admin Panel"
if st.session_state.pop("_goto_debug", False):
    st.session_state["_nav_page"] = "Debug Agent"

with st.sidebar:
    # ── Brand ─────────────────────────────────────────────────────────────────
    st.markdown("""
    <div style='text-align:center;padding:1.2rem 0 .8rem'>
      <div style='font-size:2rem'>📊</div>
      <div style='font-family:Space Grotesk,sans-serif;font-size:1rem;font-weight:800;
          color:#a5b4fc;letter-spacing:-.2px;margin-top:.2rem'>COGNIDATA</div>
      <div style='font-size:.62rem;color:rgba(241,245,249,0.3);letter-spacing:1.5px;
          text-transform:uppercase;margin-top:.1rem'>LLM Powered Data Analyst</div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # ── User card ─────────────────────────────────────────────────────────────
    _avatar_letter = _uname[0].upper()
    _role_emoji = "🛡️" if _is_admin_flag else "👤"
    _role_label = "Admin" if _is_admin_flag else "User"
    _av_color = "#ef4444" if _is_admin_flag else "#6366f1"

    st.markdown(f"""
    <div style='display:flex;align-items:center;gap:.7rem;padding:.2rem .5rem .6rem'>
      <div style='width:38px;height:38px;min-width:38px;background:{_av_color};
          border-radius:10px;display:flex;align-items:center;justify-content:center;
          font-size:1rem;font-weight:800;color:white'>{_avatar_letter}</div>
      <div>
        <div style='font-weight:700;font-size:.9rem;color:#f1f5f9'>{_uname}</div>
        <div style='font-size:.72rem;color:rgba(241,245,249,0.45)'>{_role_emoji} {_role_label}</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    # ── Navigation buttons ────────────────────────────────────────────────────
    _cur = st.session_state.get("_nav_page", "Dashboard")
    for _icon, _label in _NAV:
        _selected = _cur == _label
        _btn_style = "primary" if _selected else "secondary"
        if st.button(
            f"{_icon}  {_label}",
            use_container_width=True,
            type=_btn_style,
            key=f"nav_{_label}"
        ):
            st.session_state["_nav_page"] = _label
            st.rerun()

    # ── Admin controls ────────────────────────────────────────────────────────
    if _is_admin:
        st.divider()
        st.caption("🛡️ ADMIN")
        _ac1, _ac2 = st.columns(2)
        if _ac1.button("Admin", use_container_width=True, key="admin_nav_btn"):
            st.session_state["_nav_page"] = "Admin Panel"
            st.rerun()
        if _ac2.button("Debug", use_container_width=True, key="debug_nav_btn"):
            st.session_state["_nav_page"] = "Debug Agent"
            st.rerun()

    st.divider()

    # ── Dataset status ────────────────────────────────────────────────────────
    if st.session_state.get("df") is not None:
        _df_s = st.session_state.df
        st.success(f"✅ {_df_s.shape[0]:,} × {_df_s.shape[1]}")
    else:
        st.warning("No dataset")

    st.caption("🤖 6 Agents · ⚡ Real-time · 🎨 150+ Charts · 🔮 AutoML")

    st.divider()
    if st.button("🚪 Sign Out", use_container_width=True, key="signout_btn"):
        logout()
        st.rerun()

# Map nav page to menu routing key
_menu_map = {
    "Dashboard":          "📊 Dashboard",
    "Upload Dataset":     "📤 Upload Dataset",
    "AI Chat":            "💬 AI Chat",
    "AI Analyst":         "🧠 AI Analyst",
    "Advanced Analytics": "🔬 Advanced Analytics",
    "Live Visualization": "📡 Live Visualization",
    "AutoML":             "🔮 AutoML",
    "Reports":            "📈 Reports",
    "My Profile":         "👤 My Profile",
    "Settings":           "⚙️ Settings",
    "Admin Panel":        "🛡️ Admin Panel",
    "Debug Agent":        "🛠️ Debug Agent",
}
menu = _menu_map.get(st.session_state.get("_nav_page", "Dashboard"), "📊 Dashboard")

# ── Notification sound — DB check throttled to once every 15s ────────────────
import time as _time
if "platform_ready" in st.session_state and _is_admin:
    _now = _time.time()
    _last_notif_check = st.session_state.get("_last_notif_check", 0)
    if _now - _last_notif_check >= 60:
        try:
            from app_platform.notifications.admin_notifier import get_admin_unread_count
            _unread = get_admin_unread_count()
            _prev_unread = st.session_state.get("_prev_unread_count", 0)
            if _unread > _prev_unread:
                st.markdown("""<script>
                (function(){
                    try {
                        var ctx = new (window.AudioContext || window.webkitAudioContext)();
                        var osc = ctx.createOscillator();
                        var gain = ctx.createGain();
                        osc.connect(gain); gain.connect(ctx.destination);
                        osc.type = 'sine'; osc.frequency.setValueAtTime(880, ctx.currentTime);
                        gain.gain.setValueAtTime(0.3, ctx.currentTime);
                        gain.gain.exponentialRampToValueAtTime(0.001, ctx.currentTime + 0.4);
                        osc.start(ctx.currentTime); osc.stop(ctx.currentTime + 0.4);
                    } catch(e) {}
                })();
                </script>""", unsafe_allow_html=True)
            st.session_state["_prev_unread_count"] = _unread
            st.session_state["_last_notif_check"] = _now
        except Exception:
            pass


st.markdown(f"""
<div style='background:linear-gradient(135deg,rgba(99,102,241,0.15) 0%,rgba(139,92,246,0.1) 50%,rgba(6,182,212,0.08) 100%);
    backdrop-filter:blur(20px);-webkit-backdrop-filter:blur(20px);
    border:1px solid rgba(99,102,241,0.25);border-radius:20px;
    padding:1.5rem 2rem;margin-bottom:.8rem;position:relative;overflow:hidden;
    box-shadow:0 8px 40px rgba(0,0,0,0.3),inset 0 1px 0 rgba(255,255,255,0.08)'>
  <div style='position:absolute;top:0;left:0;right:0;height:2px;
      background:linear-gradient(90deg,transparent,rgba(99,102,241,0.8),rgba(6,182,212,0.6),transparent)'></div>
  <div style='position:relative;z-index:1;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:1rem'>
    <div>
      <div style='font-size:.62rem;font-weight:700;letter-spacing:2.5px;
          color:rgba(165,180,252,0.6);text-transform:uppercase;margin-bottom:.4rem'>
          ✦ COGNIDATA</div>
      <div style='font-family:"Space Grotesk",sans-serif;font-size:1.8rem;font-weight:900;
          background:linear-gradient(135deg,#e0e7ff,#a5b4fc,#67e8f9);
          -webkit-background-clip:text;-webkit-text-fill-color:transparent;
          letter-spacing:-.5px;line-height:1.15;margin-bottom:.3rem'>{APP_TITLE}</div>
      <div style='color:rgba(255,255,255,0.4);font-size:.82rem'>
          LLM Powered &nbsp;·&nbsp; Multi-Agent AI &nbsp;·&nbsp; AutoML &nbsp;·&nbsp; Real-time
      </div>
    </div>
    <div style='display:flex;gap:.4rem;flex-wrap:wrap'>
      <span style='background:rgba(99,102,241,0.15);border:1px solid rgba(99,102,241,0.3);
          border-radius:50px;padding:.28rem .8rem;font-size:.7rem;font-weight:700;color:#a5b4fc'>🚀 Real-time</span>
      <span style='background:rgba(168,85,247,0.15);border:1px solid rgba(168,85,247,0.3);
          border-radius:50px;padding:.28rem .8rem;font-size:.7rem;font-weight:700;color:#d8b4fe'>🤖 Multi-Agent</span>
      <span style='background:rgba(6,182,212,0.12);border:1px solid rgba(6,182,212,0.3);
          border-radius:50px;padding:.28rem .8rem;font-size:.7rem;font-weight:700;color:#67e8f9'>📊 Smart Viz</span>
      <span style='background:rgba(16,185,129,0.12);border:1px solid rgba(16,185,129,0.3);
          border-radius:50px;padding:.28rem .8rem;font-size:.7rem;font-weight:700;color:#6ee7b7'>🔮 AutoML</span>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

# Menu routing
if menu == "📤 Upload Dataset":
    st.title("📤 Upload Your Dataset")
    st.caption("Supports CSV, Excel (.xlsx/.xls), and JSON files up to 200MB")

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        uploaded_file = st.file_uploader(
            "Drop your file here or click to browse",
            type=["csv", "xlsx", "xls", "json"],
            help="CSV, Excel, and JSON formats supported"
        )
    
    if uploaded_file:
        with st.spinner("🔄 Loading your data..."):
            df = DataService.load(uploaded_file)

        if df is not None:
            st.session_state.df = df

            # Persist to temp file so dataset survives browser refresh
            try:
                import pickle, tempfile, os as _os
                _uid = st.session_state.get("current_user", {}).get("id", "")
                if _uid:
                    _df_path = _os.path.join(tempfile.gettempdir(), f"ai_analyst_df_{_uid}.pkl")
                    open(_df_path, "wb").write(pickle.dumps(df))
            except Exception:
                pass

            st.success(f"✅ **{uploaded_file.name}** loaded — {df.shape[0]:,} rows × {df.shape[1]} columns")

            info = DataService.info(df)
            st.subheader("📊 Dataset Overview")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Total Rows",     f"{info['rows']:,}")
            col2.metric("Columns",        info['columns'])
            col3.metric("Missing Values", sum(info['missing_values'].values()))
            col4.metric("Memory",         f"{info['memory_mb']:.1f} MB")

            # Data preview with tabs
            st.subheader("👀 Data Preview")
            tab1, tab2, tab3 = st.tabs(["📋 Table View", "📊 Statistics", "🔍 Column Info"])

            with tab1:
                st.dataframe(df.head(10), use_container_width=True, height=380)

            with tab2:
                st.dataframe(DataService.describe(df), use_container_width=True)

            with tab3:
                col_info = pd.DataFrame({
                    'Column': df.columns,
                    'Type': df.dtypes.values,
                    'Non-Null': df.count().values,
                    'Null': df.isnull().sum().values,
                    'Unique': [df[col].nunique() for col in df.columns]
                })
                st.dataframe(col_info, use_container_width=True)

            # Data cleaning
            st.subheader("🧹 Data Cleaning")
            col1, col2, col3 = st.columns(3)
            remove_dup  = col1.checkbox("🔄 Remove duplicates", value=True)
            fill_missing = col2.checkbox("📝 Fill missing values", value=True)
            with col3:
                if st.button("✨ Clean Data", use_container_width=True, type="primary"):
                    with st.spinner("Cleaning..."):
                        df_clean = clean_data(df, remove_dup, fill_missing)
                        st.session_state.df = df_clean
                        st.success("✅ Data cleaned!")
                        st.balloons()
                        st.dataframe(df_clean.head(10), use_container_width=True)

elif menu == "💬 AI Chat":
    st.title("💬 Chat with Your Data")
    st.caption("Ask questions in plain English — the AI agents handle the rest")

    if st.session_state.df is None:
        st.info("📂 No dataset loaded. Upload a dataset first to start chatting.")
    else:
        df = st.session_state.df

        col1, col2, col3 = st.columns(3)
        col1.metric("Rows",    f"{df.shape[0]:,}")
        col2.metric("Columns", df.shape[1])
        col3.metric("Size",    f"{df.memory_usage(deep=True).sum()/1024:.1f} KB")

        st.divider()

        question = st.chat_input("Ask anything about your data…")

        with st.expander("💡 Example questions"):
            c1, c2 = st.columns(2)
            c1.markdown("- What are total sales by country?\n- Show me top 5 products\n- Calculate average revenue")
            c2.markdown("- Group by category and sum sales\n- Find maximum sales value\n- Detect anomalies")

        if question:
            with st.spinner("🤖 AI is analyzing your question..."):
                task_type = AIService.decide_task(question)

                st.markdown(f"""
                <div style='background:rgba(99,102,241,0.1);backdrop-filter:blur(10px);
                    padding:.5rem 1rem;border-radius:8px;margin:1rem 0;
                    border:1px solid rgba(99,102,241,0.2)'>
                    <span style='color:#a5b4fc;font-weight:600'>Task Type:</span>
                    <span style='color:rgba(241,245,249,0.8);margin-left:.5rem'>{task_type.upper()}</span>
                </div>
                """, unsafe_allow_html=True)

                if task_type == "data":
                    result, code, status = AIService.analyze(question, df)
                    with st.expander("📝 View Generated Code", expanded=False):
                        st.code(code, language="python")
                    if isinstance(result, (pd.DataFrame, pd.Series)):
                        st.markdown("<h3>📊 Result</h3>", unsafe_allow_html=True)
                        st.dataframe(DataService.tail(result if isinstance(result, pd.DataFrame) else result.to_frame(), 500), use_container_width=True)
                        fig = AIService.visualize(result)
                        if fig:
                            st.markdown("<h3>📈 Visualization</h3>", unsafe_allow_html=True)
                            st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info(result)

                elif task_type == "insight":
                    insights = AIService.insights(df)
                    st.subheader("🧠 AI-Generated Insights")
                    st.info(insights)

                elif task_type == "anomaly":
                    df_anomalies = AIService.anomalies(df)
                    st.subheader("🔍 Anomaly Detection Results")
                    st.dataframe(df_anomalies[df_anomalies['is_anomaly']], use_container_width=True)

                elif task_type in ("ml", "visualization"):
                    result, code, status = AIService.analyze(question, df)
                    with st.expander("📝 View Generated Code", expanded=False):
                        st.code(code, language="python")
                    if isinstance(result, (pd.DataFrame, pd.Series)):
                        fig = AIService.visualize(result)
                        if fig:
                            st.markdown("<h3>📈 Visualization</h3>", unsafe_allow_html=True)
                            st.plotly_chart(fig, use_container_width=True)
                        else:
                            st.dataframe(result, use_container_width=True)
                    else:
                        st.info(str(result))

elif menu == "📊 Dashboard":
    st.title("📊 Analytics Dashboard")

    if st.session_state.df is None:
        st.info("📂 No dataset loaded yet.")
        st.subheader("Upload a dataset to get started")
        col_l, col_c, col_r = st.columns([1, 2, 1])
        with col_c:
            dash_upload = st.file_uploader(
                "Choose a CSV, Excel or JSON file",
                type=["csv", "xlsx", "xls", "json"],
                key="dash_uploader"
            )

        if dash_upload:
            with st.spinner("🔄 Loading dataset..."):
                _df = load_dataset(dash_upload)
            if _df is not None:
                st.session_state.df = _df
                st.session_state.df_original = _df.copy()
                # Persist to temp file
                try:
                    import pickle, tempfile, os as _os2
                    _uid2 = st.session_state.get("current_user", {}).get("id", "")
                    if _uid2:
                        _df_path2 = _os2.path.join(tempfile.gettempdir(), f"ai_analyst_df_{_uid2}.pkl")
                        open(_df_path2, "wb").write(pickle.dumps(_df))
                except Exception:
                    pass
                st.success(f"✅ Loaded **{dash_upload.name}** — {_df.shape[0]:,} rows × {_df.shape[1]} cols")
                st.rerun()
    else:
        if st.session_state.df_original is None:
            st.session_state.df_original = st.session_state.df.copy()
        df = st.session_state.df

        # ── Dashboard tabs ────────────────────────────────────────────────────
        from dashboards.chart_factory import ChartFactory
        from dashboards.dashboard_builder import DashboardBuilder

        _palette = st.session_state.get("ui_colors", {})
        _pal_name = st.session_state.get("ui_theme", "Indigo (Default)").split(" ")[0]
        _tmpl = st.session_state.get("pref_chart_template", "plotly")

        _dtab0, _dtab1, _dtab2, _dtab3, _dtab4, _dtab5 = st.tabs([
            "🏠 Power BI View", "📈 Overview", "🔍 Filter & Explore", "📊 Chart Builder", "🧩 Custom Dashboard", "🩺 Data Doctor"
        ])

        # ── Tab 0: Power BI Overview ──────────────────────────────────────────
        with _dtab0:
            import plotly.express as _px0
            import numpy as _np0

            _nums0 = df.select_dtypes(include="number").columns.tolist()
            _cats0 = df.select_dtypes(include="object").columns.tolist()

            # ── KPI row ───────────────────────────────────────────────────────
            st.markdown("#### 📦 Key Metrics")
            _kpi_cols = st.columns(4)
            _kpi_data = []
            for _c in _nums0[:4]:
                _kpi_data.append((_c, f"{df[_c].sum():,.0f}", f"avg {df[_c].mean():,.1f}"))
            for _i, (_lbl, _val, _sub) in enumerate(_kpi_data):
                _kpi_cols[_i].metric(_lbl.replace("_"," ").title(), _val, _sub)

            st.divider()

            # ── Row 1: Map + Top Rankings ─────────────────────────────────────
            _mc1, _mc2 = st.columns([3, 2], gap="medium")

            with _mc1:
                st.markdown("#### 🌍 Geographic Distribution")
                _lat_col = next((c for c in df.columns if "lat" in c.lower()), None)
                _lon_col = next((c for c in df.columns if "lon" in c.lower() or "lng" in c.lower()), None)

                if _lat_col and _lon_col and _nums0:
                    _map_df = df[[_lat_col, _lon_col, _nums0[0]]].dropna().sample(min(800, len(df)))
                    _map_fig = _px0.scatter_mapbox(
                        _map_df, lat=_lat_col, lon=_lon_col,
                        size=_map_df[_nums0[0]].abs().clip(lower=1),
                        color=_nums0[0], color_continuous_scale="Viridis",
                        mapbox_style="carto-darkmatter", zoom=2, height=380,
                        title=f"Distribution by {_nums0[0]}",
                    )
                    _map_fig.update_layout(margin=dict(l=0,r=0,t=40,b=0),
                                           paper_bgcolor="rgba(0,0,0,0)")
                    st.plotly_chart(_map_fig, use_container_width=True)
                else:
                    # Demo world map with random data
                    import pandas as _pd0
                    _demo_map = _pd0.DataFrame({
                        "city": ["New York","London","Tokyo","Mumbai","Sydney","Paris","Dubai","Singapore","Toronto","Berlin"],
                        "lat":  [40.71, 51.51, 35.68, 19.08, -33.87, 48.85, 25.20, 1.35, 43.65, 52.52],
                        "lon":  [-74.01,-0.13, 139.69, 72.88, 151.21, 2.35, 55.27, 103.82,-79.38, 13.40],
                        "value":[95,88,92,75,70,85,80,90,72,83],
                    })
                    _map_fig = _px0.scatter_mapbox(
                        _demo_map, lat="lat", lon="lon", size="value",
                        color="value", hover_name="city",
                        color_continuous_scale="Viridis",
                        mapbox_style="carto-darkmatter", zoom=1, height=380,
                        title="Global Distribution (demo — upload data with lat/lon)",
                    )
                    _map_fig.update_layout(margin=dict(l=0,r=0,t=40,b=0),
                                           paper_bgcolor="rgba(0,0,0,0)")
                    st.plotly_chart(_map_fig, use_container_width=True)

            with _mc2:
                st.markdown("#### 🏆 Top Rankings")
                if _cats0 and _nums0:
                    _rank_cat = _cats0[0]
                    _rank_val = _nums0[0]
                    _top = (df.groupby(_rank_cat)[_rank_val]
                              .sum().sort_values(ascending=True).tail(8).reset_index())
                    _rank_fig = _px0.bar(
                        _top, x=_rank_val, y=_rank_cat, orientation="h",
                        color=_rank_val, color_continuous_scale="Blues",
                        template="plotly_dark", height=380,
                        title=f"Top {_rank_cat} by {_rank_val}",
                    )
                    _rank_fig.update_layout(
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        margin=dict(l=10,r=10,t=40,b=10),
                        showlegend=False,
                    )
                    st.plotly_chart(_rank_fig, use_container_width=True)
                else:
                    st.info("Upload data with categorical + numeric columns for rankings.")

            st.divider()

            # ── Row 2: Trend + Distribution ───────────────────────────────────
            _rc1, _rc2 = st.columns(2, gap="medium")

            with _rc1:
                st.markdown("#### 📈 Trend Analysis")
                if _nums0:
                    _trend_col = _nums0[0]
                    _trend_fig = _px0.area(
                        df.reset_index(), x="index", y=_trend_col,
                        template="plotly_dark", height=280,
                        color_discrete_sequence=["#6366f1"],
                        title=f"{_trend_col} Trend",
                    )
                    _trend_fig.update_layout(
                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="rgba(0,0,0,0)",
                        margin=dict(l=10,r=10,t=40,b=10),
                    )
                    st.plotly_chart(_trend_fig, use_container_width=True)

            with _rc2:
                st.markdown("#### 🍩 Category Share")
                if _cats0 and _nums0:
                    _pie_agg = df.groupby(_cats0[0])[_nums0[0]].sum().reset_index()
                    _pie_fig = _px0.pie(
                        _pie_agg, names=_cats0[0], values=_nums0[0],
                        template="plotly_dark", height=280, hole=0.45,
                        title=f"{_nums0[0]} by {_cats0[0]}",
                        color_discrete_sequence=_px0.colors.qualitative.Set2,
                    )
                    _pie_fig.update_layout(
                        paper_bgcolor="rgba(0,0,0,0)",
                        margin=dict(l=10,r=10,t=40,b=10),
                    )
                    st.plotly_chart(_pie_fig, use_container_width=True)
                elif len(_nums0) >= 2:
                    _corr_fig = _px0.imshow(
                        df[_nums0[:6]].corr(), template="plotly_dark",
                        color_continuous_scale="RdBu_r", text_auto=".2f",
                        height=280, title="Correlation Matrix",
                    )
                    _corr_fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",
                                            margin=dict(l=10,r=10,t=40,b=10))
                    st.plotly_chart(_corr_fig, use_container_width=True)

        # ── Tab 1: Overview ───────────────────────────────────────────────────
        with _dtab1:
            _factory = ChartFactory(template=_tmpl, palette=_pal_name)
            _nums_d = df.select_dtypes(include="number").columns.tolist()
            _cats_d = df.select_dtypes(include="object").columns.tolist()
            _missing = int(df.isnull().sum().sum())

            # KPI row — premium card metrics
            _kc1, _kc2, _kc3, _kc4, _kc5 = st.columns(5)
            _kc1.metric("Total Rows",   f"{len(df):,}")
            _kc2.metric("Columns",      df.shape[1])
            _kc3.metric("Numeric",      len(_nums_d))
            _kc4.metric("Categorical",  len(_cats_d))
            _kc5.metric("Missing",      _missing,
                        delta="⚠️ needs attention" if _missing else "✅ clean",
                        delta_color="inverse" if _missing else "normal")

            st.divider()

            # Auto-generated overview charts — cached by df shape+columns hash
            _df_sig = f"{df.shape}_{list(df.columns)[:8]}_{_tmpl}_{_pal_name}"
            if st.session_state.get("_dash_charts_sig") != _df_sig:
                st.session_state["_dash_charts"] = AIService.auto_charts(df, max_charts=6, template=_tmpl, palette=_pal_name)
                st.session_state["_dash_charts_sig"] = _df_sig
            _charts = st.session_state.get("_dash_charts", [])
            for _i in range(0, len(_charts), 2):
                _cc1, _cc2 = st.columns(2, gap="medium")
                for _j, (_name, _fig) in enumerate(_charts[_i:_i+2]):
                    [_cc1, _cc2][_j].plotly_chart(_fig, use_container_width=True)

        # ── Tab 2: Filter & Explore ───────────────────────────────────────────
        with _dtab2:
            _fc1, _fc2, _fc3 = st.columns(3)
            _filter_col = _fc1.selectbox("Filter column", ["None"] + df.columns.tolist(), key="dash_fcol")

            if _filter_col != "None":
                if df[_filter_col].dtype in ["int64", "float64", "float32", "int32"]:
                    _ftype = _fc2.selectbox("Filter type", ["Range", "Greater Than", "Less Than", "Equals"], key="dash_ftype")
                    if _ftype == "Range":
                        _fmin, _fmax = float(df[_filter_col].min()), float(df[_filter_col].max())
                        _frange = _fc3.slider("Range", _fmin, _fmax, (_fmin, _fmax), key="dash_frange")
                    else:
                        _fval = _fc3.number_input("Value", value=float(df[_filter_col].mean()), key="dash_fval")
                else:
                    _ftype = _fc2.selectbox("Filter type", ["Equals", "Contains", "Starts With"], key="dash_ftype2")
                    if _ftype == "Equals":
                        _fval = _fc3.selectbox("Value", df[_filter_col].unique(), key="dash_fval2")
                    else:
                        _fval = _fc3.text_input("Value", key="dash_fval3")

                _fa1, _fa2, _fa3 = st.columns(3)
                if _fa1.button("✅ Apply Filter", use_container_width=True, key="dash_apply"):
                    _dff = df.copy()
                    try:
                        if df[_filter_col].dtype in ["int64", "float64", "float32", "int32"]:
                            if _ftype == "Range":
                                _dff = _dff[(_dff[_filter_col] >= _frange[0]) & (_dff[_filter_col] <= _frange[1])]
                            elif _ftype == "Greater Than":
                                _dff = _dff[_dff[_filter_col] > _fval]
                            elif _ftype == "Less Than":
                                _dff = _dff[_dff[_filter_col] < _fval]
                            else:
                                _dff = _dff[_dff[_filter_col] == _fval]
                        else:
                            if _ftype == "Equals":
                                _dff = _dff[_dff[_filter_col] == _fval]
                            elif _ftype == "Contains":
                                _dff = _dff[_dff[_filter_col].str.contains(_fval, na=False)]
                            else:
                                _dff = _dff[_dff[_filter_col].str.startswith(_fval, na=False)]
                        st.session_state.df = _dff
                        st.session_state.filters_applied = True
                        st.success(f"✅ {len(_dff):,} rows remaining (from {len(df):,})")
                        st.rerun()
                    except Exception as _fe:
                        st.error(f"Filter error: {_fe}")

                if _fa2.button("🔄 Reset Filters", use_container_width=True, key="dash_reset"):
                    st.session_state.df = st.session_state.df_original.copy()
                    st.session_state.filters_applied = False
                    st.rerun()

                if st.session_state.filters_applied:
                    _fa3.info(f"Filtered: {len(df):,} / {len(st.session_state.df_original):,}")

            st.markdown("#### 👀 Data Preview")
            _prev_rows = st.slider("Rows to show", 5, 100, 20, key="dash_prev_rows")
            st.dataframe(df.head(_prev_rows), use_container_width=True)

            if df.select_dtypes(include="number").shape[1] >= 2:
                st.markdown("#### 📊 Quick Stats")
                try:
                    st.dataframe(
                        df.select_dtypes(include="number").describe().T.round(3)
                        .style.background_gradient(cmap="Blues"),
                        use_container_width=True
                    )
                except Exception:
                    st.dataframe(df.select_dtypes(include="number").describe().T.round(3),
                                 use_container_width=True)

        # ── Tab 3: Chart Builder ──────────────────────────────────────────────
        with _dtab3:
            _factory3 = ChartFactory(template=_tmpl, palette=_pal_name)
            _nums3 = df.select_dtypes(include="number").columns.tolist()
            _cats3 = df.select_dtypes(include="object").columns.tolist()
            _all3 = df.columns.tolist()

            _cb1, _cb2, _cb3 = st.columns(3)
            _ctype = _cb1.selectbox("Chart type", [
                "Bar Chart", "Line Chart", "Scatter Plot", "Histogram",
                "Box Plot", "Pie Chart", "Area Chart", "Heatmap", "Treemap"
            ], key="cb_type")
            _cx = _cb2.selectbox("X / Category", _all3, key="cb_x")
            _cy = _cb3.selectbox("Y / Value", _nums3 or _all3, key="cb_y")

            _cb4, _cb5, _cb6 = st.columns(3)
            _ccolor = _cb4.selectbox("Color by", ["None"] + _cats3, key="cb_color")
            _ctitle = _cb5.text_input("Title", value=f"{_cy} by {_cx}", key="cb_title")
            _ctrendline = _cb6.checkbox("Trendline (scatter)", key="cb_trend")

            if st.button("🚀 Generate Chart", use_container_width=True, key="cb_gen"):
                try:
                    _color_arg = _ccolor if _ccolor != "None" else None
                    if _ctype == "Bar Chart":
                        _fig = _factory3.bar(df, _cx, _cy, _ctitle, color=_color_arg)
                    elif _ctype == "Line Chart":
                        _fig = _factory3.line(df, _cx, _cy, _ctitle, color=_color_arg)
                    elif _ctype == "Scatter Plot":
                        _fig = _factory3.scatter(df, _cx, _cy, _ctitle, color=_color_arg, trendline=_ctrendline)
                    elif _ctype == "Histogram":
                        _fig = _factory3.histogram(df, _cx, _ctitle)
                    elif _ctype == "Box Plot":
                        _fig = _factory3.box(df, x=_cx if _cats3 else None, y=_cy, title=_ctitle, color=_color_arg)
                    elif _ctype == "Pie Chart":
                        _agg_pie = df.groupby(_cx)[_cy].sum().reset_index()
                        _fig = _factory3.pie(_agg_pie, _cx, _cy, _ctitle)
                    elif _ctype == "Area Chart":
                        _fig = _factory3.area(df, _cx, _cy, _ctitle, color=_color_arg)
                    elif _ctype == "Heatmap":
                        _fig = _factory3.heatmap(df, title=_ctitle)
                    elif _ctype == "Treemap":
                        if _cats3:
                            _agg_tm = df.groupby(_cx)[_cy].sum().reset_index()
                            _fig = _factory3.treemap(_agg_tm, [_cx], _cy, _ctitle)
                        else:
                            _fig = _factory3.histogram(df, _cx, _ctitle)
                    _fig.update_layout(height=480)
                    st.plotly_chart(_fig, use_container_width=True)

                    # Stats
                    _sc1, _sc2, _sc3 = st.columns(3)
                    _sc1.metric("Data Points", f"{len(df):,}")
                    if _cy in _nums3:
                        _sc2.metric("Mean", f"{df[_cy].mean():.2f}")
                        _sc3.metric("Max", f"{df[_cy].max():.2f}")
                except Exception as _ce:
                    st.error(f"Chart error: {_ce}")

        # ── Tab 4: Custom Dashboard Builder ──────────────────────────────────
        with _dtab4:
            _db_pal = st.session_state.get("ui_theme", "Indigo (Default)").split(" ")[0]
            _builder = DashboardBuilder(df=df, palette=_db_pal, template=_tmpl)

            _dbl1, _dbl2 = st.columns([3, 1])
            _db_layout = _dbl2.selectbox("Layout", ["2 columns", "1 column", "3 columns"], key="db_layout")

            _builder.render_builder()
            _builder.render_controls()
            st.markdown("<div style='height:.4rem'></div>", unsafe_allow_html=True)
            _builder.render_dashboard(layout=_db_layout)

        # ── Tab 5: Data Doctor ────────────────────────────────────────────────
        with _dtab5:
            from ai_agent.data_doctor import scan_dataset, auto_fix_dataset, get_recommended_packages, export_cleaned_data

            st.caption("🩺 Data Doctor scans your dataset for issues, provides health scores, and offers one-click fixes.")

            col_scan, col_export = st.columns([3, 1])
            if col_scan.button("🔍 Scan Dataset", use_container_width=True, type="primary"):
                with st.spinner("Scanning dataset for issues..."):
                    scan_results = scan_dataset(df)
                    st.session_state["_scan_results"] = scan_results
            
            if col_export.button("💾 Export Clean Data", use_container_width=True):
                st.session_state["_show_export"] = True
            
            # Show scan results
            if "_scan_results" in st.session_state:
                results = st.session_state["_scan_results"]
                
                # Health Score
                score = results["health_score"]
                score_color = "#10b981" if score >= 80 else "#f59e0b" if score >= 60 else "#ef4444"
                st.markdown(f"""
                <div style='background:linear-gradient(135deg,rgba(16,185,129,0.15),rgba(5,150,105,0.1));
                    border:1px solid rgba(16,185,129,0.3);border-radius:16px;
                    padding:1.5rem 2rem;margin-bottom:1rem;text-align:center'>
                  <div style='font-size:.75rem;color:rgba(255,255,255,0.5);font-weight:700;
                      text-transform:uppercase;letter-spacing:1px;margin-bottom:.5rem'>Dataset Health Score</div>
                  <div style='font-size:3.5rem;font-weight:900;color:{score_color};
                      font-family:Space Grotesk,sans-serif;line-height:1'>{score}</div>
                  <div style='font-size:.85rem;color:rgba(255,255,255,0.6);margin-top:.3rem'>
                    {'Excellent' if score >= 80 else 'Good' if score >= 60 else 'Needs Attention'}</div>
                </div>""", unsafe_allow_html=True)
                
                # Issues Summary
                c1, c2, c3, c4 = st.columns(4)
                for col, icon, label, val, color in [
                    (c1, "❌", "Missing Values", len(results["missing_values"]), "#ef4444"),
                    (c2, "🔄", "Duplicates", results["duplicates"], "#f59e0b"),
                    (c3, "🔤", "Type Issues", len(results["data_types"]), "#8b5cf6"),
                    (c4, "📊", "Outliers", len(results["outliers"]), "#06b6d4"),
                ]:
                    col.markdown(f"""
                    <div style='background:rgba(255,255,255,0.05);border-radius:12px;
                        padding:1rem;border-left:3px solid {color};text-align:center'>
                      <div style='font-size:1.5rem;font-weight:800;color:{color}'>{val}</div>
                      <div style='font-size:.7rem;color:rgba(241,245,249,0.5);
                          text-transform:uppercase;margin-top:.2rem'>{icon} {label}</div>
                    </div>""", unsafe_allow_html=True)
                
                st.markdown("<div style='height:.8rem'></div>", unsafe_allow_html=True)
                
                # Detailed Issues
                if results["recommendations"]:
                    st.markdown("### 🔍 Issues Found")
                    for rec in results["recommendations"]:
                        priority_color = {"high": "#ef4444", "medium": "#f59e0b", "low": "#06b6d4"}[rec["priority"]]
                        st.markdown(f"""
                        <div style='background:rgba(255,255,255,0.03);border:1px solid rgba(255,255,255,0.1);
                            border-left:3px solid {priority_color};border-radius:10px;
                            padding:.8rem 1rem;margin:.4rem 0'>
                          <div style='font-weight:700;color:{priority_color};font-size:.85rem;
                              text-transform:uppercase;margin-bottom:.2rem'>{rec["priority"]} Priority</div>
                          <div style='color:rgba(241,245,249,0.85);font-size:.9rem;margin-bottom:.3rem'>{rec["message"]}</div>
                          <div style='color:rgba(241,245,249,0.5);font-size:.8rem'>💡 {rec["action"]}</div>
                        </div>""", unsafe_allow_html=True)
                
                # Auto-Fix Options
                if results["recommendations"]:
                    st.markdown("### ⚡ Auto-Fix Options")
                    st.markdown("""
                    <div style='background:rgba(99,102,241,0.08);border:1px solid rgba(99,102,241,0.2);
                        border-radius:10px;padding:.7rem 1rem;margin-bottom:.8rem;font-size:.85rem'>
                      Select which fixes to apply automatically:
                    </div>""", unsafe_allow_html=True)
                    
                    fix_col1, fix_col2 = st.columns(2)
                    fix_options = {}
                    with fix_col1:
                        fix_options["remove_duplicates"] = st.checkbox("🔄 Remove duplicate rows", value=True)
                        fix_options["handle_missing"] = st.checkbox("❌ Fill missing values", value=True)
                        fix_options["standardize_text"] = st.checkbox("🔤 Standardize text (lowercase, trim)", value=False)
                    with fix_col2:
                        fix_options["fix_types"] = st.checkbox("🔢 Fix data types", value=True)
                        fix_options["remove_outliers"] = st.checkbox("📊 Remove outliers (aggressive)", value=False)
                    
                    if st.button("⚡ Apply Fixes", type="primary", use_container_width=True):
                        with st.spinner("Applying fixes..."):
                            df_fixed, actions = auto_fix_dataset(df, fix_options)
                            st.session_state.df = df_fixed
                            st.session_state["_fix_actions"] = actions
                        st.success("✅ Fixes applied successfully!")
                        st.rerun()
                
                # Show fix actions if any
                if "_fix_actions" in st.session_state:
                    st.markdown("### ✅ Actions Taken")
                    for action in st.session_state["_fix_actions"]:
                        st.markdown(f"""
                        <div style='background:rgba(16,185,129,0.08);border:1px solid rgba(16,185,129,0.2);
                            border-radius:8px;padding:.6rem .9rem;margin:.3rem 0;font-size:.85rem;
                            color:rgba(241,245,249,0.85)'>{action}</div>""", unsafe_allow_html=True)
                    if st.button("🔄 Scan Again", key="rescan"):
                        del st.session_state["_fix_actions"]
                        st.rerun()
                
                # Recommended Packages
                st.markdown("### 📦 Recommended Tools & Packages")
                packages = get_recommended_packages(df)
                for pkg in packages:
                    with st.expander(f"📦 {pkg['name']} - {pkg['description'][:50]}..."):
                        st.markdown(f"""
                        <div style='background:rgba(255,255,255,0.03);border-radius:10px;padding:1rem'>
                          <div style='font-weight:700;color:#a5b4fc;margin-bottom:.5rem'>{pkg['name']}</div>
                          <div style='color:rgba(241,245,249,0.75);font-size:.9rem;margin-bottom:.7rem'>{pkg['description']}</div>
                          <div style='background:rgba(99,102,241,0.1);border:1px solid rgba(99,102,241,0.2);
                              border-radius:6px;padding:.5rem .7rem;margin-bottom:.5rem'>
                            <code style='color:#c7d2fe;font-size:.85rem'>{pkg['install']}</code>
                          </div>
                          <div style='color:rgba(241,245,249,0.5);font-size:.82rem'>
                            💡 Use case: {pkg['use_case']}</div>
                        </div>""", unsafe_allow_html=True)
            
            # Export Dialog
            if st.session_state.get("_show_export", False):
                st.markdown("### 💾 Export Cleaned Dataset")
                export_format = st.selectbox("Format", ["CSV", "Excel", "JSON"], key="export_format")
                if st.button("⬇️ Download", type="primary"):
                    fmt = export_format.lower()
                    data = export_cleaned_data(df, fmt)
                    st.download_button(
                        label=f"📥 Download {export_format}",
                        data=data,
                        file_name=f"cleaned_data.{fmt if fmt != 'excel' else 'xlsx'}",
                        mime=f"application/{fmt if fmt != 'excel' else 'vnd.openxmlformats-officedocument.spreadsheetml.sheet'}",
                        use_container_width=True
                    )
                if st.button("✖ Cancel"):
                    st.session_state["_show_export"] = False
                    st.rerun()

elif menu == "🧠 AI Analyst":
    if st.session_state.df is None:
        st.title("🧠 AI Analyst")
        st.info("📂 Upload a dataset first to start automated analysis.")
    else:
        with open("_pages/ai_analyst.py", encoding="utf-8") as _f:
            exec(compile(_f.read(), "_pages/ai_analyst.py", "exec"))

elif menu == "🔬 Advanced Analytics":
    if st.session_state.df is None:
        st.title("🔬 Advanced Analytics")
        st.info("📂 Upload a dataset first to use Advanced Analytics.")
    else:
        with open("_pages/advanced_analytics.py", encoding="utf-8") as _f:
            exec(compile(_f.read(), "_pages/advanced_analytics.py", "exec"))

elif menu == "📡 Live Visualization":
    import importlib.util as _ilu_lv, sys as _sys_lv
    _sys_lv.modules.pop("_pages.live_viz", None)
    _s = _ilu_lv.spec_from_file_location("_pages.live_viz", "_pages/live_visualization.py")
    _m = _ilu_lv.module_from_spec(_s); _sys_lv.modules["_pages.live_viz"] = _m; _s.loader.exec_module(_m)
    _m.run()

elif menu == "🔮 AutoML":
    if st.session_state.df is None:
        st.title("🔮 AutoML Studio")
        st.info("📂 Upload a dataset to start automated machine learning.")
    else:
        with open("_pages/automl.py", encoding="utf-8") as _f:
            exec(compile(_f.read(), "_pages/automl.py", "exec"))

elif menu == "📈 Reports":
    import importlib.util as _ilu, sys as _sys
    _sys.modules.pop("_pages.reports", None)
    _rspec = _ilu.spec_from_file_location("_pages.reports", "_pages/reports.py")
    _rmod = _ilu.module_from_spec(_rspec); _sys.modules["_pages.reports"] = _rmod; _rspec.loader.exec_module(_rmod)
    _rmod.run()

elif menu == "👤 My Profile":
    from ui.profile_page import show as _show_profile
    _show_profile()

elif menu == "🛡️ Admin Panel" or st.session_state.get("current_page") == "admin":
    from ui.admin_page import show as _show_admin
    _show_admin()

elif menu == "⚙️ Settings":
    import importlib.util as _ilu2, sys as _sys2
    _sys2.modules.pop("_pages.settings", None)
    _sspec = _ilu2.spec_from_file_location("_pages.settings", "_pages/settings.py")
    _smod = _ilu2.module_from_spec(_sspec); _sys2.modules["_pages.settings"] = _smod; _sspec.loader.exec_module(_smod)
    _smod.run()

elif menu == "🛠️ Debug Agent":
    if _current_user.get("role") != "admin":
        st.title("🛡️ Admin Access Required")
        st.error("The Debug Agent is restricted to administrators only.")
    else:
        import importlib.util as _ilu_dbg, sys as _sys_dbg
        _dbg_key = "_pages.debug_agent"
        if _dbg_key in _sys_dbg.modules:
            del _sys_dbg.modules[_dbg_key]  # always reload so scan is fresh
        _dbg_spec = _ilu_dbg.spec_from_file_location(_dbg_key, "_pages/debug_agent.py")
        _dbg_mod = _ilu_dbg.module_from_spec(_dbg_spec)
        _sys_dbg.modules[_dbg_key] = _dbg_mod
        _dbg_spec.loader.exec_module(_dbg_mod)
        _dbg_mod.run()

# Footer
st.divider()
st.caption("Powered by Multi-Agent AI · Built with Streamlit & OpenAI GPT-4 · v2.0.0 · © 2026 COGNIDATA — LLM Powered Data Analyst")
