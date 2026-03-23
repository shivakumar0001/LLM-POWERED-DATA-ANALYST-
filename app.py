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

# ── Auth gate ─────────────────────────────────────────────────────────────────
from app_platform.user.session_manager import get_current_user, logout
_current_user = get_current_user()
if _current_user is None:
    from ui.login_page import show as _show_login
    _show_login()
    st.stop()

# ── Heavy imports — only reached after successful auth ────────────────────────
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

# ── Sliding Text Banner (Top Announcement Bar) ────────────────────────────────
st.markdown("""
<style>
@keyframes marquee {
    0% { transform: translateX(100%); }
    100% { transform: translateX(-100%); }
}
.marquee-container {
    width: 100%;
    overflow: hidden;
    background: linear-gradient(90deg, rgba(99,102,241,0.15), rgba(139,92,246,0.12), rgba(6,182,212,0.1));
    border-bottom: 1px solid rgba(99,102,241,0.25);
    padding: 0.6rem 0;
    position: relative;
}
.marquee-text {
    display: inline-block;
    white-space: nowrap;
    animation: marquee 30s linear infinite;
    color: rgba(241,245,249,0.85);
    font-size: 0.85rem;
    font-weight: 600;
    letter-spacing: 0.3px;
}
.marquee-text span {
    margin: 0 3rem;
}
</style>
<div class="marquee-container">
    <div class="marquee-text">
        <span>🚀 Welcome to AI Data Analyst Platform - Enterprise Multi-Agent Analytics</span>
        <span>📊 150+ Chart Types Available</span>
        <span>🤖 6 AI Agents Working for You</span>
        <span>⚡ Real-time Data Processing</span>
        <span>🔮 AutoML Powered Insights</span>
        <span>🛡️ Enterprise-Grade Security</span>
        <span>🎯 Production Ready & Validated</span>
        <span>💎 Built with Streamlit & OpenAI GPT-4</span>
    </div>
</div>
""", unsafe_allow_html=True)

# ── Global UI (injected every render — no session gate) ───────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=Space+Grotesk:wght@400;500;600;700&display=swap');
*{font-family:'Inter',sans-serif;box-sizing:border-box}
@keyframes fadeUp{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:translateY(0)}}
@keyframes fadeIn{from{opacity:0}to{opacity:1}}
@keyframes shimmer{0%,100%{background-position:0% 50%}50%{background-position:100% 50%}}
@keyframes pulse{0%,100%{opacity:1}50%{opacity:.6}}
@keyframes spin{to{transform:rotate(360deg)}}
h1{font-family:'Space Grotesk',sans-serif !important;font-weight:800 !important;color:#c4b5fd !important}
h2{font-family:'Space Grotesk',sans-serif !important;font-weight:700 !important;color:#a5b4fc !important;font-size:1.4rem !important;margin-bottom:.8rem !important}
h3{font-family:'Space Grotesk',sans-serif !important;font-weight:600 !important;color:#93c5fd !important;font-size:1.1rem !important}
</style>
""", unsafe_allow_html=True)
# ── Glassmorphism design system ───────────────────────────────────────────────
st.markdown("""<style>
/* ═══════════════════════════════════════════════════════════
   GLASSMORPHISM DESIGN SYSTEM — Deep Space Theme
═══════════════════════════════════════════════════════════ */
:root {
    --c1:#6366f1; --c2:#8b5cf6; --c3:#a855f7; --c4:#06b6d4; --c5:#10b981;
    --warn:#f59e0b; --danger:#ef4444;
    --text:#f1f5f9; --text-muted:rgba(241,245,249,0.55);
    --glass:rgba(255,255,255,0.06); --glass-border:rgba(255,255,255,0.12);
    --glass-hover:rgba(255,255,255,0.1);
    --radius:16px; --radius-sm:10px;
    --shadow:0 8px 32px rgba(0,0,0,0.4); --shadow-sm:0 4px 16px rgba(0,0,0,0.25);
    --glow:0 0 40px rgba(99,102,241,0.2);
}

/* App background — animated deep space */
[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(ellipse at 15% 15%, rgba(99,102,241,0.2) 0%, transparent 45%),
        radial-gradient(ellipse at 85% 85%, rgba(168,85,247,0.18) 0%, transparent 45%),
        radial-gradient(ellipse at 50% 50%, rgba(6,182,212,0.07) 0%, transparent 65%),
        linear-gradient(135deg,#060612 0%,#0d0b1e 40%,#0a0f1e 70%,#060612 100%) !important;
    min-height:100vh;
}

/* ── MAIN CONTENT TEXT ── */
.main { background:transparent !important; color:#f1f5f9 !important; }
.main .block-container { padding:1.2rem 2rem 3rem !important; max-width:1440px !important; }
/* Force all main text to be light */
.main p, .main span, .main div, .main li, .main td, .main th,
.main .stMarkdown, .main .stMarkdown *,
[data-testid="stMarkdownContainer"], [data-testid="stMarkdownContainer"] * {
    color:#f1f5f9 !important;
}
/* Headings */
.main h1,.main h2,.main h3,.main h4,.main h5,.main h6 { color:#c4b5fd !important; }
/* Labels for all widgets */
.stTextInput label, .stTextArea label, .stNumberInput label,
.stSelectbox label, .stSlider label, .stCheckbox label,
.stRadio label, .stMultiSelect label, .stFileUploader label,
.stDateInput label, .stTimeInput label, .stColorPicker label,
label, .stForm label {
    color:rgba(241,245,249,0.8) !important;
    -webkit-text-fill-color:rgba(241,245,249,0.8) !important;
}
/* Checkbox and radio text */
.stCheckbox span, .stRadio span,
.stCheckbox p, .stRadio p {
    color:rgba(241,245,249,0.85) !important;
    -webkit-text-fill-color:rgba(241,245,249,0.85) !important;
}
/* Info/warning/error/success boxes */
.stAlert, [data-testid="stAlert"],
.stAlert *, [data-testid="stAlert"] * {
    color:#f1f5f9 !important;
    -webkit-text-fill-color:#f1f5f9 !important;
}
/* Captions */
.stCaption, .stCaption *, small, .stText {
    color:rgba(241,245,249,0.45) !important;
}
/* Info boxes specifically */
[data-testid="stInfo"], [data-testid="stInfo"] *,
[data-testid="stWarning"], [data-testid="stWarning"] *,
[data-testid="stError"], [data-testid="stError"] *,
[data-testid="stSuccess"], [data-testid="stSuccess"] * {
    color:#f1f5f9 !important;
    -webkit-text-fill-color:#f1f5f9 !important;
}

/* ── SIDEBAR ── */
[data-testid="stSidebar"] {
    background:linear-gradient(180deg,#0a081e 0%,#0f0c28 50%,#080619 100%) !important;
    border-right:1px solid rgba(99,102,241,0.25) !important;
    box-shadow:4px 0 40px rgba(0,0,0,0.7) !important;
}
/* Force ALL sidebar text white */
[data-testid="stSidebar"],
[data-testid="stSidebar"] *,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] span,
[data-testid="stSidebar"] div,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] small,
[data-testid="stSidebar"] .stMarkdown,
[data-testid="stSidebar"] .stMarkdown *,
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] * {
    color:rgba(241,245,249,0.92) !important;
    -webkit-text-fill-color:rgba(241,245,249,0.92) !important;
}
/* Sidebar selectbox */
[data-testid="stSidebar"] .stSelectbox>div>div,
[data-testid="stSidebar"] .stSelectbox>div>div>div,
[data-testid="stSidebar"] .stSelectbox [data-baseweb="select"] {
    background:rgba(255,255,255,0.08) !important;
    border:1px solid rgba(255,255,255,0.18) !important;
    border-radius:10px !important;
    color:rgba(241,245,249,0.92) !important;
}
[data-testid="stSidebar"] .stSelectbox [data-baseweb="select"] * {
    color:rgba(241,245,249,0.92) !important;
    -webkit-text-fill-color:rgba(241,245,249,0.92) !important;
}
/* Sidebar buttons */
[data-testid="stSidebar"] .stButton>button {
    background:rgba(99,102,241,0.15) !important;
    border:1px solid rgba(99,102,241,0.3) !important;
    color:rgba(241,245,249,0.92) !important;
    -webkit-text-fill-color:rgba(241,245,249,0.92) !important;
}
[data-testid="stSidebar"] .stButton>button:hover {
    background:rgba(99,102,241,0.3) !important;
    border-color:rgba(99,102,241,0.6) !important;
}

/* Metric cards */
[data-testid="metric-container"] {
    background:var(--glass) !important;
    backdrop-filter:blur(20px) !important;
    -webkit-backdrop-filter:blur(20px) !important;
    border:1px solid var(--glass-border) !important;
    border-radius:var(--radius) !important;
    padding:1.2rem 1.5rem !important;
    box-shadow:var(--shadow-sm),inset 0 1px 0 rgba(255,255,255,0.08) !important;
    transition:transform .2s,box-shadow .2s !important;
}
[data-testid="metric-container"]:hover {
    transform:translateY(-4px) !important;
    box-shadow:var(--shadow),var(--glow) !important;
    border-color:rgba(99,102,241,0.35) !important;
}
[data-testid="stMetricValue"] {
    font-family:'Space Grotesk',sans-serif !important;
    font-size:2rem !important; font-weight:800 !important;
    background:linear-gradient(135deg,var(--c1),var(--c4)) !important;
    -webkit-background-clip:text !important; -webkit-text-fill-color:transparent !important;
}
[data-testid="stMetricLabel"] {
    font-size:.78rem !important; color:var(--text-muted) !important;
    font-weight:600 !important; text-transform:uppercase !important; letter-spacing:.5px !important;
}

/* Buttons */
.stButton>button,
[data-testid="stFormSubmitButton"]>button,
.stFormSubmitButton>button {
    background:linear-gradient(135deg,var(--c1),var(--c2),var(--c3)) !important;
    color:white !important;
    -webkit-text-fill-color:white !important;
    border:none !important;
    border-radius:var(--radius-sm) !important;
    padding:.65rem 1.8rem !important; font-weight:700 !important;
    box-shadow:0 4px 20px rgba(99,102,241,0.4),inset 0 1px 0 rgba(255,255,255,0.15) !important;
    transition:all .25s ease !important;
}
.stButton>button p, .stButton>button span,
[data-testid="stFormSubmitButton"]>button p,
[data-testid="stFormSubmitButton"]>button span {
    color:white !important;
    -webkit-text-fill-color:white !important;
}
.stButton>button:hover,
[data-testid="stFormSubmitButton"]>button:hover {
    transform:translateY(-2px) !important;
    box-shadow:0 8px 30px rgba(99,102,241,0.55) !important;
}
.stButton>button[kind="secondary"] {
    background:var(--glass) !important;
    border:1px solid var(--glass-border) !important;
    color:var(--text) !important;
    -webkit-text-fill-color:var(--text) !important;
    box-shadow:var(--shadow-sm) !important;
}
.stButton>button[kind="secondary"]:hover {
    background:var(--glass-hover) !important;
    border-color:rgba(99,102,241,0.4) !important;
}
.stDownloadButton>button {
    background:linear-gradient(135deg,var(--c5),#059669) !important;
    color:white !important; border:none !important;
    border-radius:var(--radius-sm) !important; font-weight:700 !important;
    box-shadow:0 4px 20px rgba(16,185,129,0.35) !important;
}
.stDownloadButton>button:hover { transform:translateY(-2px) !important; }

/* ── INPUTS ── */
/* Target baseweb wrapper — this is what Streamlit actually renders */
[data-baseweb="input"],
[data-baseweb="base-input"] {
    background:rgba(20,18,50,0.9) !important;
    border:1.5px solid rgba(255,255,255,0.15) !important;
    border-radius:var(--radius-sm) !important;
}
[data-baseweb="input"]:focus-within,
[data-baseweb="base-input"]:focus-within {
    border-color:#6366f1 !important;
    background:rgba(30,28,58,0.95) !important;
    box-shadow:0 0 0 3px rgba(99,102,241,0.2) !important;
}
/* The actual input element */
[data-baseweb="input"] input,
[data-baseweb="base-input"] input,
.stTextInput>div>div>input,
.stTextArea>div>div>textarea,
.stNumberInput>div>div>input {
    background:transparent !important;
    color:#f1f5f9 !important;
    -webkit-text-fill-color:#f1f5f9 !important;
    caret-color:#f1f5f9 !important;
    padding:.65rem 1rem !important;
    transition:all .2s !important;
}
/* ── AUTOFILL override ── */
input:-webkit-autofill,
input:-webkit-autofill:hover,
input:-webkit-autofill:focus,
input:-webkit-autofill:active {
    -webkit-box-shadow: 0 0 0 1000px #14123a inset !important;
    box-shadow: 0 0 0 1000px #14123a inset !important;
    -webkit-text-fill-color: #f1f5f9 !important;
    caret-color: #f1f5f9 !important;
    transition: background-color 9999s ease-in-out 0s !important;
}
[data-baseweb="input"] input:focus,
[data-baseweb="base-input"] input:focus,
.stTextInput>div>div>input:focus,
.stTextArea>div>div>textarea:focus {
    color:#f1f5f9 !important;
    -webkit-text-fill-color:#f1f5f9 !important;
}
.stTextInput>div>div>input::placeholder,
.stTextArea>div>div>textarea::placeholder,
input::placeholder { color:rgba(241,245,249,0.3) !important; -webkit-text-fill-color:rgba(241,245,249,0.3) !important; }
/* Password eye icon */
[data-baseweb="input"] div, [data-baseweb="base-input"] div {
    background:transparent !important;
    color:rgba(241,245,249,0.5) !important;
}
[data-baseweb="input"] button svg,
[data-baseweb="base-input"] button svg,
button[aria-label="Show password text"] svg,
button[aria-label="Hide password text"] svg {
    fill:rgba(241,245,249,0.85) !important;
    stroke:rgba(241,245,249,0.85) !important;
}

/* ── SELECTBOX ── */
[data-baseweb="select"],
[data-baseweb="select"] > div {
    background:rgba(20,18,50,0.9) !important;
    border:1.5px solid rgba(255,255,255,0.15) !important;
    border-radius:var(--radius-sm) !important;
    color:#f1f5f9 !important;
}
[data-baseweb="select"]:hover > div,
.stSelectbox>div>div:hover,.stMultiSelect>div>div:hover {
    border-color:rgba(99,102,241,0.5) !important;
}
/* Selected value text */
[data-baseweb="select"] span,
[data-baseweb="select"] div,
.stSelectbox>div>div>div,
.stMultiSelect>div>div>div {
    color:#f1f5f9 !important;
    -webkit-text-fill-color:#f1f5f9 !important;
    background:transparent !important;
}
/* Dropdown menu */
[data-baseweb="popover"], [data-baseweb="popover"] *,
[data-baseweb="menu"], [data-baseweb="menu"] * {
    background:#0d0b1e !important;
    color:#f1f5f9 !important;
    -webkit-text-fill-color:#f1f5f9 !important;
    border-color:rgba(255,255,255,0.1) !important;
}
[data-baseweb="option"] {
    color:#f1f5f9 !important;
    -webkit-text-fill-color:#f1f5f9 !important;
}
[data-baseweb="option"]:hover,
[data-baseweb="option"][aria-selected="true"] {
    background:rgba(99,102,241,0.25) !important;
}

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap:4px !important;
    background:rgba(255,255,255,0.04) !important;
    backdrop-filter:blur(10px) !important;
    padding:5px !important; border-radius:14px !important;
    border:1px solid rgba(255,255,255,0.08) !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius:10px !important; padding:9px 18px !important;
    font-weight:600 !important; font-size:.85rem !important;
    transition:all .2s !important;
    color:rgba(241,245,249,0.55) !important; background:transparent !important;
}
.stTabs [data-baseweb="tab"]:hover {
    background:rgba(99,102,241,0.12) !important;
    color:rgba(241,245,249,0.9) !important;
}
.stTabs [data-baseweb="tab"][aria-selected="true"] {
    background:linear-gradient(135deg,var(--c1),var(--c2)) !important;
    color:white !important;
    box-shadow:0 4px 16px rgba(99,102,241,0.4) !important;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background:rgba(99,102,241,0.06) !important;
    border:2px dashed rgba(99,102,241,0.4) !important;
    border-radius:var(--radius) !important;
    backdrop-filter:blur(10px) !important;
}
[data-testid="stFileUploader"]:hover {
    border-color:var(--c2) !important;
    background:rgba(99,102,241,0.1) !important;
    box-shadow:0 8px 30px rgba(99,102,241,0.2) !important;
    transform:translateY(-2px) !important;
}
/* Force all text inside uploader to be light */
[data-testid="stFileUploader"] *,
[data-testid="stFileUploader"] p,
[data-testid="stFileUploader"] span,
[data-testid="stFileUploader"] div,
[data-testid="stFileUploader"] small,
[data-testid="stFileUploader"] label {
    color:#f1f5f9 !important;
    -webkit-text-fill-color:#f1f5f9 !important;
}
/* The "Browse files" button inside uploader */
[data-testid="stFileUploader"] button,
[data-testid="stFileUploaderDropzone"] button {
    background:rgba(99,102,241,0.2) !important;
    border:1px solid rgba(99,102,241,0.4) !important;
    color:#f1f5f9 !important;
    -webkit-text-fill-color:#f1f5f9 !important;
    border-radius:8px !important;
}
[data-testid="stFileUploader"] button:hover,
[data-testid="stFileUploaderDropzone"] button:hover {
    background:rgba(99,102,241,0.35) !important;
}
/* Dropzone area */
[data-testid="stFileUploaderDropzone"] {
    background:transparent !important;
}
[data-testid="stFileUploaderDropzone"] * {
    color:#f1f5f9 !important;
    -webkit-text-fill-color:#f1f5f9 !important;
}

/* Alerts */
.stAlert,[data-testid="stAlert"] {
    border-radius:var(--radius) !important; border:none !important;
    border-left:3px solid var(--c1) !important;
    background:rgba(99,102,241,0.08) !important;
    backdrop-filter:blur(10px) !important;
}
.stAlert *,[data-testid="stAlert"] * { color:var(--text) !important; }

/* ── EXPANDERS ── */
.streamlit-expanderHeader {
    background:rgba(255,255,255,0.06) !important;
    backdrop-filter:blur(10px) !important;
    border-radius:var(--radius-sm) !important;
    border:1px solid rgba(255,255,255,0.12) !important;
    font-weight:600 !important;
    color:#f1f5f9 !important;
    -webkit-text-fill-color:#f1f5f9 !important;
}
.streamlit-expanderHeader:hover { background:rgba(255,255,255,0.1) !important; }
.streamlit-expanderHeader * {
    color:#f1f5f9 !important;
    -webkit-text-fill-color:#f1f5f9 !important;
}
.streamlit-expanderContent {
    background:rgba(255,255,255,0.03) !important;
    border:1px solid rgba(255,255,255,0.08) !important;
    border-top:none !important;
}
.streamlit-expanderContent * {
    color:#f1f5f9 !important;
}

/* ── DATAFRAME ── */
[data-testid="stDataFrame"] {
    background:rgba(255,255,255,0.04) !important;
    border-radius:var(--radius) !important;
    border:1px solid rgba(255,255,255,0.1) !important;
}
[data-testid="stDataFrame"] * { color:#f1f5f9 !important; }

/* ── CODE ── */
.stCodeBlock, .stCodeBlock pre, code, pre {
    background:rgba(255,255,255,0.05) !important;
    color:#a5b4fc !important;
    border:1px solid rgba(255,255,255,0.08) !important;
    border-radius:var(--radius-sm) !important;
}

/* ── MISC ── */
.stSlider>div>div>div { background:linear-gradient(90deg,#6366f1,#06b6d4) !important; }
hr { border-color:rgba(255,255,255,0.08) !important; }
.stCaption, .stCaption * { color:rgba(241,245,249,0.4) !important; }
.stSpinner>div { color:#6366f1 !important; }
.stProgress>div>div { background:linear-gradient(90deg,#6366f1,#06b6d4) !important; }
[data-testid="stForm"] {
    background:rgba(255,255,255,0.03) !important;
    border:1px solid rgba(255,255,255,0.1) !important;
    border-radius:var(--radius) !important;
    backdrop-filter:blur(10px) !important;
}
::-webkit-scrollbar { width:6px; height:6px; }
::-webkit-scrollbar-track { background:rgba(255,255,255,0.03); border-radius:6px; }
::-webkit-scrollbar-thumb { background:linear-gradient(180deg,#6366f1,#8b5cf6); border-radius:6px; }

/* Tabs */
.stTabs [data-baseweb="tab-list"] {
    gap:4px !important;
    background:rgba(255,255,255,0.04) !important;
    backdrop-filter:blur(10px) !important;
    padding:5px !important; border-radius:14px !important;
    border:1px solid rgba(255,255,255,0.08) !important;
}
.stTabs [data-baseweb="tab"] {
    border-radius:10px !important; padding:9px 18px !important;
    font-weight:600 !important; font-size:.85rem !important;
    transition:all .2s !important;
    color:rgba(241,245,249,0.6) !important;
    -webkit-text-fill-color:rgba(241,245,249,0.6) !important;
    background:transparent !important;
}
.stTabs [data-baseweb="tab"]:hover {
    background:rgba(99,102,241,0.12) !important;
    color:rgba(241,245,249,0.95) !important;
    -webkit-text-fill-color:rgba(241,245,249,0.95) !important;
}
.stTabs [data-baseweb="tab"][aria-selected="true"] {
    background:linear-gradient(135deg,#6366f1,#8b5cf6) !important;
    color:white !important;
    -webkit-text-fill-color:white !important;
    box-shadow:0 4px 16px rgba(99,102,241,0.4) !important;
}
.stTabs [data-baseweb="tab"][aria-selected="true"] * {
    color:white !important;
    -webkit-text-fill-color:white !important;
}

/* Custom components */
.glass-card {
    background:rgba(255,255,255,0.05);
    backdrop-filter:blur(20px); -webkit-backdrop-filter:blur(20px);
    border:1px solid rgba(255,255,255,0.1);
    border-radius:20px; padding:1.5rem;
    box-shadow:0 8px 32px rgba(0,0,0,0.3),inset 0 1px 0 rgba(255,255,255,0.08);
    transition:all .25s;
}
.glass-card:hover {
    border-color:rgba(99,102,241,0.3);
    box-shadow:0 12px 40px rgba(0,0,0,0.4),0 0 30px rgba(99,102,241,0.12);
    transform:translateY(-3px);
}
.kpi-card {
    background:rgba(255,255,255,0.05);
    backdrop-filter:blur(20px);
    border:1px solid rgba(255,255,255,0.1);
    border-radius:18px; padding:1.4rem 1.6rem;
    box-shadow:0 4px 24px rgba(0,0,0,0.3);
    transition:all .25s; position:relative; overflow:hidden;
}
.kpi-card::before {
    content:''; position:absolute; top:0; left:0; right:0; height:3px;
    background:linear-gradient(90deg,#6366f1,#06b6d4);
}
.kpi-card:hover {
    transform:translateY(-4px);
    box-shadow:0 12px 40px rgba(0,0,0,0.4),0 0 30px rgba(99,102,241,0.15);
    border-color:rgba(99,102,241,0.3);
}
.kpi-value {
    font-family:'Space Grotesk',sans-serif; font-size:2rem; font-weight:800;
    background:linear-gradient(135deg,var(--c1),var(--c4));
    -webkit-background-clip:text; -webkit-text-fill-color:transparent;
}
.kpi-label { font-size:.75rem; color:rgba(241,245,249,0.5); font-weight:600; text-transform:uppercase; letter-spacing:.6px; margin-top:.3rem; }
.chat-bubble-user {
    background:linear-gradient(135deg,#6366f1,#8b5cf6); color:white;
    border-radius:18px 18px 4px 18px; padding:.9rem 1.2rem;
    margin:.5rem 0; max-width:80%; margin-left:auto; font-size:.92rem;
    box-shadow:0 4px 20px rgba(99,102,241,0.35);
}
.chat-bubble-ai {
    background:rgba(255,255,255,0.06); backdrop-filter:blur(10px);
    color:#f1f5f9; border:1px solid rgba(255,255,255,0.1);
    border-radius:18px 18px 18px 4px; padding:.9rem 1.2rem;
    margin:.5rem 0; max-width:85%; font-size:.92rem;
    box-shadow:0 4px 16px rgba(0,0,0,0.2);
}
.badge { display:inline-block; padding:.25rem .75rem; border-radius:50px; font-size:.72rem; font-weight:700; letter-spacing:.5px; }
.badge-primary { background:rgba(99,102,241,0.15); color:#a5b4fc; border:1px solid rgba(99,102,241,0.3); }
.badge-success { background:rgba(16,185,129,0.15); color:#6ee7b7; border:1px solid rgba(16,185,129,0.3); }
.badge-warn    { background:rgba(245,158,11,0.15);  color:#fde68a; border:1px solid rgba(245,158,11,0.3); }
.badge-danger  { background:rgba(239,68,68,0.15);   color:#fca5a5; border:1px solid rgba(239,68,68,0.3); }
.divider { height:1px; background:linear-gradient(90deg,transparent,rgba(255,255,255,0.1),transparent); margin:1.5rem 0; }
@keyframes fadeUp  { from{opacity:0;transform:translateY(20px)} to{opacity:1;transform:translateY(0)} }
@keyframes fadeIn  { from{opacity:0} to{opacity:1} }
@keyframes glow    { 0%,100%{box-shadow:0 0 20px rgba(99,102,241,0.3)} 50%{box-shadow:0 0 40px rgba(99,102,241,0.6)} }
@keyframes float   { 0%,100%{transform:translateY(0)} 50%{transform:translateY(-8px)} }
</style>""", unsafe_allow_html=True)

# ── Dark mode — deeper background variant ─────────────────────────────────────
if st.session_state.get("display_mode") == "Dark":
    st.markdown("""<style>
[data-testid="stAppViewContainer"] {
    background:
        radial-gradient(ellipse at 15% 15%, rgba(99,102,241,0.12) 0%, transparent 45%),
        radial-gradient(ellipse at 85% 85%, rgba(168,85,247,0.1) 0%, transparent 45%),
        linear-gradient(135deg,#020208 0%,#06051a 40%,#040810 70%,#020208 100%) !important;
}
</style>""", unsafe_allow_html=True)

# Import modules
from data_pipeline.loader import load_dataset, get_dataset_info
from data_pipeline.cleaner import clean_data, detect_column_types
from ai_agent.controller_agent import decide_task
from ai_agent.data_agent import analyze_data
from ai_agent.visualization_agent import create_visualization
from ai_agent.insight_agent import generate_insight
from ai_agent.ml_agent import detect_anomalies
from dashboards.chart_factory import ChartFactory

# Initialize session state
if 'df' not in st.session_state:
    st.session_state.df = None
if 'df_original' not in st.session_state:
    st.session_state.df_original = None
if 'chat_history' not in st.session_state:
    st.session_state.chat_history = []
if 'filters_applied' not in st.session_state:
    st.session_state.filters_applied = False
if 'openai_api_key' not in st.session_state:
    # Load from .env if available — use override=True to always get latest
    import os
    from dotenv import load_dotenv
    load_dotenv(override=True)
    key = os.getenv("OPENAI_API_KEY", "")
    # Don't store placeholder
    st.session_state.openai_api_key = "" if key == "your_openai_api_key_here" else key

# ── Sidebar ────────────────────────────────────────────────────────────────────
_u = st.session_state.get("current_user", {})
_uname = _u.get("name", "User")
_urole = _u.get("role", "user")
_is_admin = _urole == "admin"

_avatar_bg = "linear-gradient(135deg,#ef4444,#dc2626)" if _is_admin else "linear-gradient(135deg,#6366f1,#a855f7)"
_role_color = "#fca5a5" if _is_admin else "#a5b4fc"
_role_icon = "🛡️" if _is_admin else "👤"
_accent = "rgba(239,68,68,0.4)" if _is_admin else "rgba(99,102,241,0.4)"

st.sidebar.markdown(f"""
<div style='padding:1.2rem 1rem 1rem;'>
  <div style='display:flex;align-items:center;gap:.8rem;margin-bottom:.8rem'>
    <div style='width:44px;height:44px;background:{_avatar_bg};
        border-radius:14px;display:flex;align-items:center;justify-content:center;
        font-size:1.15rem;font-weight:800;color:white;flex-shrink:0;
        box-shadow:0 4px 16px {_accent},inset 0 1px 0 rgba(255,255,255,0.2)'>{_uname[0].upper()}</div>
    <div style='overflow:hidden;flex:1'>
      <div style='font-size:.92rem;font-weight:700;color:white;white-space:nowrap;
          overflow:hidden;text-overflow:ellipsis;letter-spacing:-.2px'>{_uname}</div>
      <div style='margin-top:.2rem'>
        <span style='background:rgba(255,255,255,0.08);border:1px solid rgba(255,255,255,0.12);
            border-radius:20px;padding:.15rem .55rem;font-size:.68rem;font-weight:700;
            color:{_role_color};letter-spacing:.4px'>{_role_icon} {_urole.upper()}</span>
      </div>
    </div>
  </div>
  <div style='height:1px;background:linear-gradient(90deg,transparent,{_accent},transparent)'></div>
</div>
""", unsafe_allow_html=True)

_user_pages = ["📊 Dashboard", "📤 Upload Dataset", "💬 AI Chat", "🧠 AI Analyst",
               "🔬 Advanced Analytics", "📡 Live Visualization", "🔮 AutoML",
               "📈 Reports", "👤 My Profile", "⚙️ Settings"]

if _is_admin:
    st.sidebar.markdown("""
    <div style='padding:.1rem .8rem .3rem;font-size:.62rem;font-weight:800;
        text-transform:uppercase;letter-spacing:1.4px;color:rgba(255,255,255,0.25)'>
        Analytics Tools</div>""", unsafe_allow_html=True)

menu = st.sidebar.selectbox("Navigation", _user_pages, label_visibility="collapsed")

if _is_admin:
    st.sidebar.markdown("""
    <div style='height:1px;background:linear-gradient(90deg,transparent,rgba(239,68,68,0.35),transparent);
        margin:.5rem .5rem .3rem'></div>
    <div style='padding:.1rem .8rem .3rem;font-size:.62rem;font-weight:800;
        text-transform:uppercase;letter-spacing:1.4px;color:rgba(239,68,68,0.55)'>
        🛡️ Admin Controls</div>""", unsafe_allow_html=True)
    if st.sidebar.button("🛡️ Admin Panel", use_container_width=True, key="admin_nav_btn"):
        st.session_state["_goto_admin"] = True
        st.rerun()
    if st.sidebar.button("🛠️ Debug Agent", use_container_width=True, key="debug_nav_btn"):
        st.session_state["_goto_debug"] = True
        st.rerun()

if st.session_state.pop("_goto_admin", False):
    menu = "🛡️ Admin Panel"

if st.session_state.pop("_goto_debug", False):
    menu = "🛠️ Debug Agent"

if st.sidebar.button("🚪 Sign Out", use_container_width=True):
    logout()
    st.rerun()

# Dataset status pill
st.sidebar.markdown("<div style='height:.4rem'></div>", unsafe_allow_html=True)
if st.session_state.get("df") is not None:
    _df_s = st.session_state.df
    st.sidebar.markdown(f"""
    <div style='background:rgba(16,185,129,0.1);border:1px solid rgba(16,185,129,0.25);
        border-radius:12px;padding:.6rem 1rem;margin:.2rem'>
      <div style='display:flex;align-items:center;gap:.5rem'>
        <div style='width:8px;height:8px;background:#10b981;border-radius:50%;
            box-shadow:0 0 8px rgba(16,185,129,0.6)'></div>
        <div>
          <div style='color:#6ee7b7;font-weight:700;font-size:.78rem'>Dataset Active</div>
          <div style='color:rgba(255,255,255,0.4);font-size:.7rem'>{_df_s.shape[0]:,} rows · {_df_s.shape[1]} cols</div>
        </div>
      </div>
    </div>""", unsafe_allow_html=True)
else:
    st.sidebar.markdown("""
    <div style='background:rgba(245,158,11,0.08);border:1px solid rgba(245,158,11,0.2);
        border-radius:12px;padding:.6rem 1rem;margin:.2rem'>
      <div style='display:flex;align-items:center;gap:.5rem'>
        <div style='width:8px;height:8px;background:#f59e0b;border-radius:50%;
            box-shadow:0 0 8px rgba(245,158,11,0.5)'></div>
        <div>
          <div style='color:#fde68a;font-weight:700;font-size:.78rem'>No Dataset</div>
          <div style='color:rgba(255,255,255,0.35);font-size:.7rem'>Upload to get started</div>
        </div>
      </div>
    </div>""", unsafe_allow_html=True)

st.sidebar.markdown("""
<div style='height:1px;background:linear-gradient(90deg,transparent,rgba(255,255,255,0.07),transparent);margin:.7rem .5rem .5rem'></div>
<div style='display:grid;grid-template-columns:1fr 1fr;gap:.3rem;padding:0 .5rem .8rem'>
  <div style='background:rgba(99,102,241,0.1);border:1px solid rgba(99,102,241,0.2);border-radius:8px;padding:.4rem .6rem;font-size:.7rem;color:rgba(255,255,255,0.65)'>🤖 6 Agents</div>
  <div style='background:rgba(6,182,212,0.1);border:1px solid rgba(6,182,212,0.2);border-radius:8px;padding:.4rem .6rem;font-size:.7rem;color:rgba(255,255,255,0.65)'>⚡ Real-time</div>
  <div style='background:rgba(168,85,247,0.1);border:1px solid rgba(168,85,247,0.2);border-radius:8px;padding:.4rem .6rem;font-size:.7rem;color:rgba(255,255,255,0.65)'>🎨 150+ Charts</div>
  <div style='background:rgba(16,185,129,0.1);border:1px solid rgba(16,185,129,0.2);border-radius:8px;padding:.4rem .6rem;font-size:.7rem;color:rgba(255,255,255,0.65)'>🔮 AutoML</div>
</div>""", unsafe_allow_html=True)

# ── Notification sound (plays when new admin alert arrives) ──────────────────
if "platform_ready" in st.session_state and _is_admin:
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
    except Exception:
        pass


st.markdown(f"""
<div style='background:linear-gradient(135deg,rgba(99,102,241,0.15) 0%,rgba(139,92,246,0.1) 50%,rgba(6,182,212,0.08) 100%);
    backdrop-filter:blur(20px);-webkit-backdrop-filter:blur(20px);
    border:1px solid rgba(99,102,241,0.25);border-radius:20px;
    padding:1.5rem 2rem;margin-bottom:.8rem;position:relative;overflow:hidden;
    box-shadow:0 8px 40px rgba(0,0,0,0.3),inset 0 1px 0 rgba(255,255,255,0.08)'>
  <div style='position:absolute;top:0;left:0;right:0;height:1px;
      background:linear-gradient(90deg,transparent,rgba(99,102,241,0.6),rgba(6,182,212,0.4),transparent)'></div>
  <div style='position:absolute;top:-80px;right:-40px;width:280px;height:280px;
      background:radial-gradient(circle,rgba(99,102,241,0.15) 0%,transparent 70%);
      border-radius:50%;pointer-events:none'></div>
  <div style='position:relative;z-index:1;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:1rem'>
    <div>
      <div style='font-size:.65rem;font-weight:700;letter-spacing:2px;
          color:rgba(165,180,252,0.7);text-transform:uppercase;margin-bottom:.4rem'>
          ✦ AI-Powered Analytics Platform</div>
      <div style='font-family:"Space Grotesk",sans-serif;font-size:1.75rem;font-weight:900;
          color:white;letter-spacing:-.5px;line-height:1.15;margin-bottom:.3rem'>{APP_TITLE}</div>
      <div style='color:rgba(255,255,255,0.45);font-size:.82rem'>
          Multi-agent AI &nbsp;·&nbsp; AutoML &nbsp;·&nbsp; Real-time Visualizations
      </div>
    </div>
    <div style='display:flex;gap:.45rem;flex-wrap:wrap'>
      <span style='display:inline-flex;align-items:center;gap:.35rem;
          background:rgba(99,102,241,0.15);border:1px solid rgba(99,102,241,0.3);
          border-radius:50px;padding:.3rem .85rem;font-size:.72rem;font-weight:600;color:#a5b4fc'>🚀 Real-time</span>
      <span style='display:inline-flex;align-items:center;gap:.35rem;
          background:rgba(168,85,247,0.15);border:1px solid rgba(168,85,247,0.3);
          border-radius:50px;padding:.3rem .85rem;font-size:.72rem;font-weight:600;color:#d8b4fe'>🤖 Multi-Agent</span>
      <span style='display:inline-flex;align-items:center;gap:.35rem;
          background:rgba(6,182,212,0.12);border:1px solid rgba(6,182,212,0.3);
          border-radius:50px;padding:.3rem .85rem;font-size:.72rem;font-weight:600;color:#67e8f9'>📊 Smart Viz</span>
      <span style='display:inline-flex;align-items:center;gap:.35rem;
          background:rgba(16,185,129,0.12);border:1px solid rgba(16,185,129,0.3);
          border-radius:50px;padding:.3rem .85rem;font-size:.72rem;font-weight:600;color:#6ee7b7'>🔮 AutoML</span>
    </div>
  </div>
</div>
""", unsafe_allow_html=True)

# Menu routing
if menu == "📤 Upload Dataset":
    st.markdown("<h2>📤 Upload Your Dataset</h2>", unsafe_allow_html=True)
    
    # Create attractive upload section
    col1, col2, col3 = st.columns([1, 2, 1])
    
    with col2:
        st.markdown("""
        <div style='background:rgba(99,102,241,0.08);backdrop-filter:blur(20px);
            padding:1.5rem;border-radius:16px;
            border:1px solid rgba(99,102,241,0.2);text-align:center;margin-bottom:1rem'>
            <div style='font-size:1.1rem;font-weight:700;color:#a5b4fc;margin-bottom:.5rem'>Drop Your Data Here</div>
            <div style='color:rgba(241,245,249,0.45);font-size:.85rem'>Supports CSV, Excel, and JSON files</div>
        </div>
        """, unsafe_allow_html=True)
        
        uploaded_file = st.file_uploader(
            "Choose a file",
            type=["csv", "xlsx", "xls", "json"],
            label_visibility="collapsed"
        )
    
    if uploaded_file:
        with st.spinner("🔄 Loading your data..."):
            df = load_dataset(uploaded_file)
        
        if df is not None:
            st.session_state.df = df
            
            # Success message with animation
            st.success(f"✅ Dataset loaded successfully! ({uploaded_file.name})")
            
            # Show dataset info in attractive cards
            st.markdown("<h3 style='margin-top: 2rem;'>📊 Dataset Overview</h3>", unsafe_allow_html=True)
            
            info = get_dataset_info(df)
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown("""
                <div style='background:linear-gradient(135deg,rgba(99,102,241,0.2),rgba(139,92,246,0.15));
                            backdrop-filter:blur(20px);
                            padding:1.5rem;border-radius:12px;text-align:center;color:white;
                            border:1px solid rgba(99,102,241,0.3)'>
                    <div style='font-size:2rem;font-weight:800;font-family:Space Grotesk,sans-serif'>{}</div>
                    <div style='opacity:.7;margin-top:.3rem;font-size:.85rem'>Total Rows</div>
                </div>
                """.format(info['rows']), unsafe_allow_html=True)
            
            with col2:
                st.markdown("""
                <div style='background:linear-gradient(135deg,rgba(168,85,247,0.2),rgba(236,72,153,0.15));
                            backdrop-filter:blur(20px);
                            padding:1.5rem;border-radius:12px;text-align:center;color:white;
                            border:1px solid rgba(168,85,247,0.3)'>
                    <div style='font-size:2rem;font-weight:800;font-family:Space Grotesk,sans-serif'>{}</div>
                    <div style='opacity:.7;margin-top:.3rem;font-size:.85rem'>Columns</div>
                </div>
                """.format(info['columns']), unsafe_allow_html=True)
            
            with col3:
                st.markdown("""
                <div style='background:linear-gradient(135deg,rgba(6,182,212,0.2),rgba(59,130,246,0.15));
                            backdrop-filter:blur(20px);
                            padding:1.5rem;border-radius:12px;text-align:center;color:white;
                            border:1px solid rgba(6,182,212,0.3)'>
                    <div style='font-size:2rem;font-weight:800;font-family:Space Grotesk,sans-serif'>{}</div>
                    <div style='opacity:.7;margin-top:.3rem;font-size:.85rem'>Missing Values</div>
                </div>
                """.format(sum(info['missing_values'].values())), unsafe_allow_html=True)
            
            with col4:
                memory_mb = df.memory_usage(deep=True).sum() / 1024 / 1024
                st.markdown("""
                <div style='background:linear-gradient(135deg,rgba(16,185,129,0.2),rgba(5,150,105,0.15));
                            backdrop-filter:blur(20px);
                            padding:1.5rem;border-radius:12px;text-align:center;color:white;
                            border:1px solid rgba(16,185,129,0.3)'>
                    <div style='font-size:2rem;font-weight:800;font-family:Space Grotesk,sans-serif'>{:.1f} MB</div>
                    <div style='opacity:.7;margin-top:.3rem;font-size:.85rem'>Memory Usage</div>
                </div>
                """.format(memory_mb), unsafe_allow_html=True)

            # Data preview with tabs
            st.markdown("<h3 style='margin-top: 2rem;'>👀 Data Preview</h3>", unsafe_allow_html=True)
            
            tab1, tab2, tab3 = st.tabs(["📋 Table View", "📊 Statistics", "🔍 Column Info"])
            
            with tab1:
                st.dataframe(
                    df.head(10), 
                    use_container_width=True,
                    height=400
                )
            
            with tab2:
                st.dataframe(
                    df.describe(),
                    use_container_width=True
                )
            
            with tab3:
                col_info = pd.DataFrame({
                    'Column': df.columns,
                    'Type': df.dtypes.values,
                    'Non-Null': df.count().values,
                    'Null': df.isnull().sum().values,
                    'Unique': [df[col].nunique() for col in df.columns]
                })
                st.dataframe(col_info, use_container_width=True)
            
            # Data cleaning options in an attractive card
            st.markdown("<h3 style='margin-top: 2rem;'>🧹 Data Cleaning</h3>", unsafe_allow_html=True)
            
            col1, col2, col3 = st.columns([1, 1, 1])
            
            with col1:
                remove_dup = st.checkbox("🔄 Remove duplicates", value=True)
            with col2:
                fill_missing = st.checkbox("📝 Fill missing values", value=True)
            with col3:
                if st.button("✨ Clean Data", use_container_width=True):
                    with st.spinner("🧹 Cleaning your data..."):
                        df_clean = clean_data(df, remove_dup, fill_missing)
                        st.session_state.df = df_clean
                        st.success("✅ Data cleaned successfully!")
                        st.balloons()
                        st.dataframe(df_clean.head(10), use_container_width=True)

elif menu == "💬 AI Chat":
    st.markdown("<h2>💬 Chat with Your Data</h2>", unsafe_allow_html=True)
    
    if st.session_state.df is None:
        st.markdown("""
        <div style='background:linear-gradient(135deg,rgba(99,102,241,0.15),rgba(139,92,246,0.1));
                    backdrop-filter:blur(20px);
                    padding:3rem;border-radius:16px;text-align:center;color:white;
                    border:1px solid rgba(99,102,241,0.25)'>
            <div style='font-size:2rem;margin-bottom:.5rem'>⚠️</div>
            <div style='font-size:1.3rem;font-weight:700;margin-bottom:.5rem'>No Dataset Loaded</div>
            <div style='opacity:.6;font-size:.95rem'>Please upload a dataset first to start chatting!</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        df = st.session_state.df
        
        # Display dataset info in a card
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("📊 Rows", f"{df.shape[0]:,}")
        with col2:
            st.metric("📋 Columns", df.shape[1])
        with col3:
            st.metric("💾 Size", f"{df.memory_usage(deep=True).sum() / 1024:.1f} KB")
        
        st.markdown("---")
        
        # Chat input with better styling
        st.markdown("""
        <div style='background:rgba(99,102,241,0.08);backdrop-filter:blur(20px);
            padding:1.2rem 1.5rem;border-radius:12px;
            border:1px solid rgba(99,102,241,0.2);margin-bottom:1rem'>
            <div style='font-size:1rem;font-weight:700;color:#a5b4fc'>Ask Your Question</div>
        </div>
        """, unsafe_allow_html=True)
        
        question = st.text_input(
            "Type your question here:", 
            placeholder="e.g., What are the top 5 products by sales?",
            label_visibility="collapsed"
        )
        
        # Example questions
        with st.expander("💡 Example Questions"):
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("""
                - What are total sales by country?
                - Show me top 5 products
                - Calculate average revenue
                - Filter data where sales > 10000
                """)
            with col2:
                st.markdown("""
                - Group by category and sum sales
                - Find maximum sales value
                - Count unique customers
                - Show sales trends over time
                """)
        
        if question:
            with st.spinner("🤖 AI is analyzing your question..."):
                # Determine task type
                task_type = decide_task(question)
                
                st.markdown(f"""
                <div style='background:rgba(99,102,241,0.1);backdrop-filter:blur(10px);
                    padding:.5rem 1rem;border-radius:8px;margin:1rem 0;
                    border:1px solid rgba(99,102,241,0.2)'>
                    <span style='color:#a5b4fc;font-weight:600'>Task Type:</span>
                    <span style='color:rgba(241,245,249,0.8);margin-left:.5rem'>{task_type.upper()}</span>
                </div>
                """, unsafe_allow_html=True)
                
                # Execute based on task type
                if task_type == "data":
                    result, code, status = analyze_data(question, df)
                    
                    # Show generated code in an attractive expander
                    with st.expander("📝 View Generated Code", expanded=False):
                        st.code(code, language="python")
                    
                    # Show result
                    if isinstance(result, pd.DataFrame) or isinstance(result, pd.Series):
                        st.markdown("<h3>📊 Result</h3>", unsafe_allow_html=True)
                        st.dataframe(result, use_container_width=True)
                        
                        # Auto-generate visualization
                        fig = create_visualization(result)
                        if fig:
                            st.markdown("<h3>📈 Visualization</h3>", unsafe_allow_html=True)
                            st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info(result)
                
                elif task_type == "insight":
                    insights = generate_insight(df)
                    st.markdown("""
                    <div style='background:linear-gradient(135deg,rgba(99,102,241,0.15),rgba(139,92,246,0.1));
                                backdrop-filter:blur(20px);
                                padding:1.5rem;border-radius:12px;color:white;margin:1rem 0;
                                border:1px solid rgba(99,102,241,0.25)'>
                        <div style='font-size:1rem;font-weight:700;margin-bottom:.5rem'>AI-Generated Insights</div>
                    </div>
                    """, unsafe_allow_html=True)
                    st.write(insights)
                
                elif task_type == "anomaly":
                    df_anomalies = detect_anomalies(df)
                    st.markdown("<h3>🔍 Anomaly Detection Results</h3>", unsafe_allow_html=True)
                    st.dataframe(df_anomalies[df_anomalies['is_anomaly']], use_container_width=True)

                elif task_type == "ml":
                    # Route ML questions through data agent (generates code)
                    result, code, status = analyze_data(question, df)
                    with st.expander("📝 View Generated Code", expanded=False):
                        st.code(code, language="python")
                    if isinstance(result, (pd.DataFrame, pd.Series)):
                        st.markdown("<h3>📊 Result</h3>", unsafe_allow_html=True)
                        st.dataframe(result, use_container_width=True)
                        fig = create_visualization(result)
                        if fig:
                            st.plotly_chart(fig, use_container_width=True)
                    else:
                        st.info(str(result))

                elif task_type == "visualization":
                    result, code, status = analyze_data(question, df)
                    with st.expander("📝 View Generated Code", expanded=False):
                        st.code(code, language="python")
                    if isinstance(result, (pd.DataFrame, pd.Series)):
                        fig = create_visualization(result)
                        if fig:
                            st.markdown("<h3>📈 Visualization</h3>", unsafe_allow_html=True)
                            st.plotly_chart(fig, use_container_width=True)
                        else:
                            st.dataframe(result, use_container_width=True)
                    else:
                        st.info(str(result))

elif menu == "📊 Dashboard":
    st.markdown("<h2>📊 Analytics Dashboard</h2>", unsafe_allow_html=True)

    if st.session_state.df is None:
        st.markdown("""
        <div style='background:linear-gradient(135deg,#0f0c29 0%,#302b63 50%,#24243e 100%);
                    border-radius:16px;padding:2rem 2.5rem;color:white;margin-bottom:1.2rem;
                    display:flex;align-items:center;gap:2rem;flex-wrap:wrap'>
          <div style='font-size:3rem;line-height:1'>📂</div>
          <div style='flex:1;min-width:200px'>
            <div style='font-size:1.3rem;font-weight:800;margin-bottom:.3rem'>Upload Your Dataset</div>
            <div style='color:rgba(255,255,255,0.55);font-size:.88rem'>Drop a CSV, Excel or JSON file to instantly load your dashboard</div>
          </div>
          <div style='display:flex;gap:.5rem'>
            <span style='background:rgba(255,255,255,0.1);border:1px solid rgba(255,255,255,0.2);border-radius:20px;padding:.25rem .75rem;font-size:.75rem;font-weight:600'>CSV</span>
            <span style='background:rgba(255,255,255,0.1);border:1px solid rgba(255,255,255,0.2);border-radius:20px;padding:.25rem .75rem;font-size:.75rem;font-weight:600'>Excel</span>
            <span style='background:rgba(255,255,255,0.1);border:1px solid rgba(255,255,255,0.2);border-radius:20px;padding:.25rem .75rem;font-size:.75rem;font-weight:600'>JSON</span>
          </div>
        </div>
        """, unsafe_allow_html=True)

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

        _dtab1, _dtab2, _dtab3, _dtab4, _dtab5 = st.tabs([
            "📈 Overview", "🔍 Filter & Explore", "📊 Chart Builder", "🧩 Custom Dashboard", "🩺 Data Doctor"
        ])

        # ── Tab 1: Overview ───────────────────────────────────────────────────
        with _dtab1:
            _factory = ChartFactory(template=_tmpl, palette=_pal_name)
            _nums_d = df.select_dtypes(include="number").columns.tolist()
            _cats_d = df.select_dtypes(include="object").columns.tolist()
            _missing = int(df.isnull().sum().sum())

            # KPI row
            _kc1, _kc2, _kc3, _kc4, _kc5 = st.columns(5)
            for _col, _val, _lbl, _clr in [
                (_kc1, f"{len(df):,}", "Total Rows", "#6366f1"),
                (_kc2, df.shape[1], "Columns", "#8b5cf6"),
                (_kc3, len(_nums_d), "Numeric", "#10b981"),
                (_kc4, len(_cats_d), "Categorical", "#f59e0b"),
                (_kc5, _missing, "Missing", "#ef4444" if _missing else "#10b981"),
            ]:
                _col.markdown(f"""<div style='background:rgba(255,255,255,0.05);backdrop-filter:blur(20px);
                    border-radius:14px;padding:1rem 1.2rem;
                    border:1px solid rgba(255,255,255,0.1);border-top:3px solid {_clr};
                    box-shadow:0 4px 20px rgba(0,0,0,0.3)'>
                    <div style='font-size:.72rem;color:rgba(241,245,249,0.5);font-weight:600;
                        text-transform:uppercase;letter-spacing:.5px'>{_lbl}</div>
                    <div style='font-size:1.7rem;font-weight:800;color:{_clr};
                        font-family:Space Grotesk,sans-serif'>{_val}</div>
                    </div>""", unsafe_allow_html=True)

            st.markdown("<div style='height:.6rem'></div>", unsafe_allow_html=True)

            # Auto-generated overview charts
            _charts = _factory.auto_overview(df, max_charts=6)
            for _i in range(0, len(_charts), 2):
                _cc1, _cc2 = st.columns(2)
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
            
            st.markdown("""
            <div style='background:rgba(16,185,129,0.08);border:1px solid rgba(16,185,129,0.25);
                border-radius:12px;padding:.9rem 1.2rem;margin-bottom:1.2rem;font-size:.88rem;
                color:rgba(241,245,249,0.75)'>
              🩺 <b>Data Doctor</b> scans your dataset for issues, provides health scores, 
              and offers one-click fixes for common data quality problems.
            </div>""", unsafe_allow_html=True)
            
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
        st.markdown("""
        <div style='background:linear-gradient(135deg,rgba(99,102,241,0.15),rgba(139,92,246,0.1));
                    backdrop-filter:blur(20px);
                    padding:3rem;border-radius:16px;text-align:center;color:white;
                    border:1px solid rgba(99,102,241,0.25)'>
            <div style='font-size:2rem;margin-bottom:.5rem'>🧠</div>
            <div style='font-size:1.3rem;font-weight:700;margin-bottom:.5rem'>AI Analyst</div>
            <div style='opacity:.6;font-size:.95rem'>Upload a dataset first to start automated analysis!</div>
        </div>
        """, unsafe_allow_html=True)
    else:
        with open("_pages/ai_analyst.py", encoding="utf-8") as _f:
            exec(compile(_f.read(), "_pages/ai_analyst.py", "exec"))

elif menu == "🔬 Advanced Analytics":
    if st.session_state.df is None:
        st.markdown("""
        <div style='background:linear-gradient(135deg,rgba(99,102,241,0.15),rgba(139,92,246,0.1));
                    backdrop-filter:blur(20px);
                    padding:3rem;border-radius:16px;text-align:center;color:white;
                    border:1px solid rgba(99,102,241,0.25)'>
            <div style='font-size:2rem;margin-bottom:.5rem'>🔬</div>
            <div style='font-size:1.3rem;font-weight:700;margin-bottom:.5rem'>No Data Loaded</div>
            <div style='opacity:.6;font-size:.95rem'>Upload a dataset first to use Advanced Analytics!</div>
        </div>
        """, unsafe_allow_html=True)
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
        st.markdown("""
        <div style='background:linear-gradient(135deg,rgba(6,182,212,0.15),rgba(59,130,246,0.1));
                    backdrop-filter:blur(20px);
                    padding:3rem;border-radius:16px;text-align:center;color:white;
                    border:1px solid rgba(6,182,212,0.25)'>
            <div style='font-size:2rem;margin-bottom:.5rem'>🔮</div>
            <div style='font-size:1.3rem;font-weight:700;margin-bottom:.5rem'>AutoML Ready</div>
            <div style='opacity:.6;font-size:.95rem'>Upload a dataset to start automated machine learning!</div>
        </div>
        """, unsafe_allow_html=True)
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
    # Admin-only access
    if _current_user.get("role") != "admin":
        st.markdown("""
        <div style='background:rgba(239,68,68,0.08);border:1px solid rgba(239,68,68,0.25);
            border-radius:16px;padding:3rem 2rem;text-align:center;margin-top:2rem'>
          <div style='font-size:3.5rem;margin-bottom:1rem'>🛡️</div>
          <div style='font-size:1.4rem;font-weight:800;color:#fca5a5;margin-bottom:.5rem'>
            Admin Access Required</div>
          <div style='color:rgba(255,255,255,0.45);font-size:.95rem'>
            The Debug Agent is restricted to administrators only.</div>
        </div>""", unsafe_allow_html=True)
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
st.markdown("---")
st.markdown("""
<div style='text-align:center;padding:2rem 0;'>
    <div style='color:rgba(241,245,249,0.25);font-size:.85rem'>
        Powered by Multi-Agent AI System &nbsp;·&nbsp; Built with Streamlit &amp; OpenAI GPT-4
    </div>
    <div style='color:rgba(241,245,249,0.15);font-size:.78rem;margin-top:.3rem'>
        Version 2.0.0 &nbsp;·&nbsp; © 2026 AI Data Analyst Platform
    </div>
</div>
""", unsafe_allow_html=True)
