import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import sys, platform as _plat

_PCFG = {"responsive": True, "displayModeBar": False}


def _require_admin():
    user = st.session_state.get("current_user", {})
    if user.get("role") != "admin":
        st.markdown("""
        <div style='background:#0f0c29;border-radius:20px;padding:4rem 2rem;
            text-align:center;margin-top:2rem;border:1px solid rgba(239,68,68,0.3)'>
          <div style='font-size:4rem;margin-bottom:1rem'>⛔</div>
          <div style='font-size:1.4rem;font-weight:800;color:#ef4444;margin-bottom:.5rem'>
            Admin Access Required</div>
          <div style='color:rgba(255,255,255,0.4);font-size:.9rem'>
            This area is restricted to platform administrators only.</div>
        </div>""", unsafe_allow_html=True)
        return False
    return True


def _stat_card(col, icon, label, value, color, sub=""):
    col.markdown(f"""
    <div style='background:linear-gradient(135deg,#1a1535,#0f0c29);border-radius:14px;
        padding:1.2rem 1.4rem;border:1px solid rgba(255,255,255,0.07);
        border-left:3px solid {color};position:relative;overflow:hidden'>
      <div style='position:absolute;top:-15px;right:-10px;font-size:3rem;opacity:.06'>{icon}</div>
      <div style='font-size:.65rem;color:rgba(255,255,255,0.4);font-weight:700;
          text-transform:uppercase;letter-spacing:.8px;margin-bottom:.3rem'>{label}</div>
      <div style='font-size:1.9rem;font-weight:900;color:{color};
          font-family:Space Grotesk,sans-serif;line-height:1'>{value}</div>
      {f"<div style='font-size:.72rem;color:rgba(255,255,255,0.3);margin-top:.3rem'>{sub}</div>" if sub else ""}
    </div>""", unsafe_allow_html=True)


def show():
    if not _require_admin():
        return

    # Admin glassmorphism CSS — deep space red theme
    st.markdown("""<style>
[data-testid="stAppViewContainer"]{
    background:
        radial-gradient(ellipse at 20% 20%,rgba(239,68,68,0.14) 0%,transparent 45%),
        radial-gradient(ellipse at 80% 80%,rgba(245,158,11,0.09) 0%,transparent 45%),
        radial-gradient(ellipse at 50% 50%,rgba(220,38,38,0.05) 0%,transparent 65%),
        linear-gradient(135deg,#080305 0%,#130608 40%,#0b0408 70%,#080305 100%) !important;
}
.main,.main .block-container,section[data-testid="stMain"]{
    background:transparent !important;color:#f1f5f9 !important;
}
.main *,[data-testid="stMarkdownContainer"] *{color:#f1f5f9 !important;}
.main h1,.main h2,.main h3,.main h4{color:#fca5a5 !important;}
.main label{color:rgba(252,165,165,0.8) !important;}
[data-testid="metric-container"]{
    background:rgba(239,68,68,0.07) !important;
    backdrop-filter:blur(20px) !important;
    border:1px solid rgba(239,68,68,0.2) !important;
    border-radius:16px !important;
    box-shadow:0 4px 20px rgba(0,0,0,0.4),inset 0 1px 0 rgba(255,255,255,0.05) !important;
}
[data-testid="metric-container"]:hover{
    border-color:rgba(239,68,68,0.4) !important;
    box-shadow:0 8px 32px rgba(239,68,68,0.2) !important;
    transform:translateY(-3px) !important;
}
[data-testid="stMetricValue"],[data-testid="stMetricValue"] *{
    color:#fca5a5 !important;-webkit-text-fill-color:#fca5a5 !important;
    font-family:'Space Grotesk',sans-serif !important;font-weight:800 !important;
}
[data-testid="stMetricLabel"],[data-testid="stMetricLabel"] *{
    color:rgba(252,165,165,0.55) !important;font-size:.75rem !important;
    text-transform:uppercase !important;letter-spacing:.5px !important;
}
.stTabs [data-baseweb="tab-list"]{
    background:rgba(239,68,68,0.06) !important;
    backdrop-filter:blur(10px) !important;
    border:1px solid rgba(239,68,68,0.15) !important;
    border-radius:14px !important;padding:5px !important;gap:4px !important;
}
.stTabs [data-baseweb="tab"]{
    color:rgba(255,255,255,0.5) !important;font-weight:600 !important;
    font-size:.85rem !important;border-radius:10px !important;
}
.stTabs [data-baseweb="tab"]:hover{
    background:rgba(239,68,68,0.12) !important;color:rgba(255,255,255,0.9) !important;
}
.stTabs [data-baseweb="tab"][aria-selected="true"]{
    background:linear-gradient(135deg,#ef4444,#dc2626) !important;
    color:white !important;box-shadow:0 4px 16px rgba(239,68,68,0.45) !important;
}
.stTextInput>div>div>input,.stTextArea>div>div>textarea,.stNumberInput>div>div>input{
    background:rgba(239,68,68,0.07) !important;backdrop-filter:blur(10px) !important;
    border:1.5px solid rgba(239,68,68,0.2) !important;border-radius:10px !important;
    color:#f1f5f9 !important;
}
.stTextInput>div>div>input:focus,.stTextArea>div>div>textarea:focus{
    border-color:#ef4444 !important;box-shadow:0 0 0 3px rgba(239,68,68,0.2) !important;
}
.stSelectbox>div>div,.stMultiSelect>div>div{
    background:rgba(239,68,68,0.07) !important;backdrop-filter:blur(10px) !important;
    border:1.5px solid rgba(239,68,68,0.2) !important;border-radius:10px !important;
    color:#f1f5f9 !important;
}
[data-baseweb="popover"],[data-baseweb="menu"]{background:#130608 !important;}
[data-baseweb="option"]{background:#130608 !important;color:#f1f5f9 !important;}
[data-baseweb="option"]:hover,[data-baseweb="option"][aria-selected="true"]{
    background:rgba(239,68,68,0.2) !important;
}
.streamlit-expanderHeader,.streamlit-expanderHeader *{
    background:rgba(239,68,68,0.07) !important;color:#fca5a5 !important;
    border:1px solid rgba(239,68,68,0.15) !important;border-radius:10px !important;
}
.streamlit-expanderContent{
    background:rgba(239,68,68,0.04) !important;
    border:1px solid rgba(239,68,68,0.1) !important;border-top:none !important;
}
.stAlert,[data-testid="stAlert"]{
    background:rgba(239,68,68,0.08) !important;
    border-left:3px solid #ef4444 !important;border-radius:12px !important;
}
.stAlert *,[data-testid="stAlert"] *{color:#f1f5f9 !important;}
[data-testid="stDataFrame"]{
    background:rgba(239,68,68,0.05) !important;
    border:1px solid rgba(239,68,68,0.15) !important;border-radius:12px !important;
}
[data-testid="stDataFrame"] *{color:#f1f5f9 !important;}
.stButton>button{
    background:linear-gradient(135deg,#ef4444,#dc2626) !important;
    color:white !important;border:none !important;border-radius:10px !important;
    box-shadow:0 4px 16px rgba(239,68,68,0.4) !important;font-weight:700 !important;
}
.stButton>button:hover{
    transform:translateY(-2px) !important;
    box-shadow:0 8px 28px rgba(239,68,68,0.55) !important;
}
.stButton>button[kind="secondary"]{
    background:rgba(239,68,68,0.1) !important;
    border:1px solid rgba(239,68,68,0.3) !important;
    color:#fca5a5 !important;
}
[data-testid="stForm"]{
    background:rgba(239,68,68,0.04) !important;
    border:1px solid rgba(239,68,68,0.15) !important;border-radius:16px !important;
}
hr{border-color:rgba(239,68,68,0.15) !important;}
::-webkit-scrollbar-thumb{background:linear-gradient(180deg,#ef4444,#dc2626) !important;}
</style>
<div class='admin-wrap'>""", unsafe_allow_html=True)

    from app_platform.user.user_service import get_all_users, toggle_user_active, set_user_role
    from app_platform.tracking.activity_logger import get_recent_activity, get_activity_stats
    from app_platform.feedback.feedback_service import get_all_feedback, get_avg_rating
    from app_platform.notifications.notification_service import send_notification
    from app_platform.notifications.admin_notifier import (
        get_admin_notifications, get_admin_unread_count, mark_admin_notifications_read
    )
    from database.db_connection import get_conn

    users      = get_all_users()
    act_stats  = get_activity_stats()
    avg_rating = get_avg_rating()
    conn       = get_conn()

    total_u   = len(users)
    active_u  = sum(1 for u in users if u["is_active"])
    blocked_u = total_u - active_u
    admin_u   = sum(1 for u in users if u["role"] == "admin")

    # ── Admin Header ──────────────────────────────────────────────────────
    st.markdown(f"""
    <div style='background:linear-gradient(135deg,#1a0a0a 0%,#2d0a0a 40%,#1a0a1a 100%);
        border-radius:18px;padding:1.8rem 2.2rem;color:white;margin-bottom:1.2rem;
        border:1px solid rgba(239,68,68,0.2);
        box-shadow:0 8px 40px rgba(239,68,68,0.15);
        display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:1rem'>
      <div>
        <div style='display:flex;align-items:center;gap:.7rem;margin-bottom:.4rem'>
          <div style='width:36px;height:36px;background:linear-gradient(135deg,#ef4444,#dc2626);
              border-radius:10px;display:flex;align-items:center;justify-content:center;
              font-size:1.1rem;box-shadow:0 4px 14px rgba(239,68,68,0.4)'>🛡️</div>
          <div style='font-size:.6rem;color:rgba(239,68,68,0.7);font-weight:800;
              text-transform:uppercase;letter-spacing:2px'>ADMIN CONTROL CENTER</div>
        </div>
        <div style='font-size:1.8rem;font-weight:900;font-family:Space Grotesk,sans-serif;
            letter-spacing:-.5px;color:white'>Platform Administration</div>
        <div style='color:rgba(255,255,255,0.35);font-size:.82rem;margin-top:.2rem'>
          Full visibility · User management · System monitoring · Security
        </div>
      </div>
      <div style='display:flex;gap:.5rem;flex-wrap:wrap'>
        <span style='background:rgba(239,68,68,0.15);border:1px solid rgba(239,68,68,0.35);
            border-radius:20px;padding:.3rem .9rem;font-size:.72rem;font-weight:700;
            color:#fca5a5'>🛡️ ADMIN MODE</span>
        <span style='background:rgba(16,185,129,0.12);border:1px solid rgba(16,185,129,0.3);
            border-radius:20px;padding:.3rem .9rem;font-size:.72rem;font-weight:700;
            color:#6ee7b7'>✅ {active_u} Active</span>
        <span style='background:rgba(245,158,11,0.12);border:1px solid rgba(245,158,11,0.3);
            border-radius:20px;padding:.3rem .9rem;font-size:.72rem;font-weight:700;
            color:#fde68a'>⚡ {act_stats['today_events']} Events</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── KPI Row ───────────────────────────────────────────────────────────
    c1, c2, c3, c4, c5, c6 = st.columns(6)
    _stat_card(c1, "👥", "Total Users",   total_u,                   "#6366f1")
    _stat_card(c2, "✅", "Active",        active_u,                  "#10b981")
    _stat_card(c3, "🚫", "Blocked",       blocked_u,                 "#ef4444")
    _stat_card(c4, "🛡️", "Admins",        admin_u,                   "#f59e0b")
    _stat_card(c5, "⚡", "Events Today",  act_stats["today_events"], "#8b5cf6")
    _stat_card(c6, "⭐", "Avg Rating",    f"{avg_rating}",           "#ec4899", "out of 5")
    st.markdown("<div style='height:.8rem'></div>", unsafe_allow_html=True)

    # ── Tabs ──────────────────────────────────────────────────────────────
    tabs = st.tabs([
        "📊 Overview", "👥 Users", "📋 Activity",
        "🤖 AI Usage", "⚙️ System", "🔒 Security",
        "🔔 Broadcast", "💬 Feedback", "🚨 Admin Alerts"
    ])

    # ══ TAB 0: OVERVIEW ══════════════════════════════════════════════════
    with tabs[0]:
        st.markdown("### 📊 Platform Overview")
        col_l, col_r = st.columns([3, 2])
        with col_l:
            if users:
                df_g = pd.DataFrame(users)
                df_g["date"] = df_g["created_at"].str[:10]
                growth = df_g.groupby("date").size().reset_index(name="new_users")
                growth["cumulative"] = growth["new_users"].cumsum()
                fig = px.area(growth, x="date", y="cumulative",
                              title="📈 Cumulative User Growth",
                              color_discrete_sequence=["#ef4444"], template="plotly_dark")
                fig.update_traces(fill="tozeroy", fillcolor="rgba(239,68,68,0.1)",
                                  line=dict(color="#ef4444", width=2.5))
                fig.update_layout(height=280, margin=dict(l=10,r=10,t=40,b=10),
                                  paper_bgcolor="rgba(26,5,5,0.6)",
                                  plot_bgcolor="rgba(26,5,5,0.4)")
                st.plotly_chart(fig, use_container_width=True, config=_PCFG)
        with col_r:
            roles = pd.DataFrame(users)["role"].value_counts().reset_index()
            roles.columns = ["role", "count"]
            fig2 = px.pie(roles, names="role", values="count", title="👥 User Roles",
                          hole=0.55, color_discrete_sequence=["#ef4444","#f59e0b","#6366f1"],
                          template="plotly_dark")
            fig2.update_layout(height=280, margin=dict(l=10,r=10,t=40,b=10),
                               paper_bgcolor="rgba(26,5,5,0.6)")
            st.plotly_chart(fig2, use_container_width=True, config=_PCFG)

        activity_all = get_recent_activity(limit=200)
        if activity_all:
            df_act = pd.DataFrame(activity_all)
            df_act["date"] = df_act["created_at"].str[:10]
            daily = df_act.groupby("date").size().reset_index(name="events")
            fig3 = px.bar(daily, x="date", y="events", title="📅 Daily Platform Activity",
                          color="events", color_continuous_scale=["#450a0a","#ef4444","#fca5a5"],
                          template="plotly_dark")
            fig3.update_layout(height=240, margin=dict(l=10,r=10,t=40,b=10),
                               coloraxis_showscale=False,
                               paper_bgcolor="rgba(26,5,5,0.6)",
                               plot_bgcolor="rgba(26,5,5,0.4)")
            st.plotly_chart(fig3, use_container_width=True, config=_PCFG)

        st.markdown("#### 📌 Quick Stats")
        q1, q2, q3, q4 = st.columns(4)
        q1.metric("Logins Today",     act_stats["logins_today"])
        q2.metric("AI Queries Today", act_stats["ai_queries_today"])
        q3.metric("Total Events",     act_stats["total_events"])
        q4.metric("Avg Rating",       f"{avg_rating} / 5")

    # ══ TAB 1: USER MANAGEMENT ═══════════════════════════════════════════
    with tabs[1]:
        st.markdown("### 👥 User Management")
        col_s, col_f = st.columns([3, 1])
        search = col_s.text_input("🔍 Search users", placeholder="Name or email...", label_visibility="collapsed")
        role_filter = col_f.selectbox("Role", ["All", "user", "admin"], label_visibility="collapsed")

        filtered = [u for u in users
                    if (not search or search.lower() in u["name"].lower() or search.lower() in u["email"].lower())
                    and (role_filter == "All" or u["role"] == role_filter)]

        if filtered:
            df_u = pd.DataFrame(filtered)[["name","email","role","is_active","created_at","last_login"]]
            df_u["Status"]     = df_u["is_active"].map({1:"✅ Active", 0:"🚫 Blocked"})
            df_u["created_at"] = df_u["created_at"].str[:10]
            df_u["last_login"] = df_u["last_login"].fillna("Never").apply(lambda x: x[:10] if x != "Never" else x)
            st.dataframe(
                df_u[["name","email","role","Status","created_at","last_login"]].rename(
                    columns={"name":"Name","email":"Email","role":"Role",
                             "created_at":"Joined","last_login":"Last Login"}),
                use_container_width=True, height=280)
        else:
            st.info("No users match.")

        st.markdown("---")
        st.markdown("#### ⚙️ Manage User")
        sel_email = st.selectbox("Select user", [u["email"] for u in users], key="admin_sel_user")
        sel_user  = next((u for u in users if u["email"] == sel_email), None)
        if sel_user:
            st.markdown(f"""
            <div style='background:linear-gradient(135deg,rgba(239,68,68,0.08),rgba(220,38,38,0.04));
                border:1px solid rgba(239,68,68,0.2);border-radius:12px;padding:1rem 1.3rem;
                margin-bottom:1rem;display:flex;align-items:center;gap:1rem'>
              <div style='width:44px;height:44px;background:linear-gradient(135deg,#ef4444,#dc2626);
                  border-radius:50%;display:flex;align-items:center;justify-content:center;
                  font-size:1.2rem;font-weight:800;color:white;flex-shrink:0'>
                {sel_user["name"][0].upper()}</div>
              <div>
                <div style='font-weight:700'>{sel_user["name"]}</div>
                <div style='font-size:.8rem;color:#6b7280'>{sel_user["email"]} ·
                  Role: <b>{sel_user["role"]}</b> ·
                  {"✅ Active" if sel_user["is_active"] else "🚫 Blocked"}</div>
              </div>
            </div>""", unsafe_allow_html=True)

            c1, c2, c3, c4 = st.columns(4)
            lbl = "🔓 Unblock" if not sel_user["is_active"] else "🚫 Block"
            if c1.button(lbl, use_container_width=True, key="admin_toggle"):
                toggle_user_active(sel_user["id"]); st.success("Status updated!"); st.rerun()
            new_role = c2.selectbox("New role", ["user","admin"],
                                    index=0 if sel_user["role"]=="user" else 1, key="admin_role")
            if c3.button("💾 Save Role", use_container_width=True, key="admin_save_role"):
                set_user_role(sel_user["id"], new_role); st.success("Role updated!"); st.rerun()
            if c4.button("🔔 Notify", use_container_width=True, key="admin_notify"):
                send_notification(sel_user["id"], "A message from the admin team.", "info")
                st.success("Notification sent!")

    # ══ TAB 2: ACTIVITY LOGS ═════════════════════════════════════════════
    with tabs[2]:
        st.markdown("### 📋 Activity Logs")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Total Events",     act_stats["total_events"])
        c2.metric("Today",            act_stats["today_events"])
        c3.metric("Logins Today",     act_stats["logins_today"])
        c4.metric("AI Queries Today", act_stats["ai_queries_today"])

        activity = get_recent_activity(limit=200)
        if activity:
            df_act = pd.DataFrame(activity)
            col_l, col_r = st.columns(2)
            with col_l:
                ac = df_act["action"].value_counts().reset_index()
                ac.columns = ["action","count"]
                fig = px.pie(ac, names="action", values="count", title="Events by Type",
                             hole=0.45, color_discrete_sequence=px.colors.qualitative.Set2,
                             template="plotly_dark")
                fig.update_layout(height=300, margin=dict(l=10,r=10,t=40,b=10),
                                  paper_bgcolor="rgba(26,5,5,0.6)")
                st.plotly_chart(fig, use_container_width=True, config=_PCFG)
            with col_r:
                df_act["date"] = df_act["created_at"].str[:10]
                daily = df_act.groupby("date").size().reset_index(name="events")
                fig2 = px.bar(daily, x="date", y="events", title="Daily Events",
                              color_discrete_sequence=["#ef4444"], template="plotly_dark")
                fig2.update_layout(height=300, margin=dict(l=10,r=10,t=40,b=10),
                                   paper_bgcolor="rgba(26,5,5,0.6)",
                                   plot_bgcolor="rgba(26,5,5,0.4)")
                st.plotly_chart(fig2, use_container_width=True, config=_PCFG)

            action_filter = st.selectbox("Filter by action",
                                         ["All"] + sorted(df_act["action"].unique().tolist()))
            df_show = df_act[df_act["action"] == action_filter].copy() if action_filter != "All" else df_act.copy()
            df_show["created_at"] = df_show["created_at"].str[:19]
            st.dataframe(
                df_show[["name","email","action","detail","created_at"]].rename(
                    columns={"name":"User","email":"Email","action":"Action",
                             "detail":"Detail","created_at":"Time"}).head(50),
                use_container_width=True, height=300)
        else:
            st.info("No activity recorded yet.")

    # ══ TAB 3: AI USAGE ══════════════════════════════════════════════════
    with tabs[3]:
        st.markdown("### 🤖 AI Usage Monitor")
        activity_all = get_recent_activity(limit=500)
        if activity_all:
            df_ai = pd.DataFrame(activity_all)
            c1, c2, c3 = st.columns(3)
            c1.metric("Total AI Queries",  len(df_ai[df_ai["action"]=="ai_query"]))
            c2.metric("Datasets Uploaded", len(df_ai[df_ai["action"]=="dataset_upload"]))
            c3.metric("Reports Exported",  len(df_ai[df_ai["action"]=="report_export"]))

            ai_actions = df_ai[df_ai["action"].isin(["ai_query","dataset_upload","report_export"])]
            if not ai_actions.empty:
                user_usage = ai_actions.groupby(["name","action"]).size().reset_index(name="count")
                fig = px.bar(user_usage, x="name", y="count", color="action",
                             title="AI Usage per User",
                             color_discrete_sequence=["#ef4444","#f59e0b","#6366f1"],
                             template="plotly_dark", barmode="group")
                fig.update_layout(height=320, margin=dict(l=10,r=10,t=40,b=10),
                                  paper_bgcolor="rgba(26,5,5,0.6)",
                                  plot_bgcolor="rgba(26,5,5,0.4)")
                st.plotly_chart(fig, use_container_width=True, config=_PCFG)

                top_users = (df_ai[df_ai["action"]=="ai_query"]
                             .groupby(["name","email"]).size()
                             .reset_index(name="ai_queries")
                             .sort_values("ai_queries", ascending=False))
                st.markdown("#### 🏆 Top AI Users")
                st.dataframe(top_users.head(10), use_container_width=True)

                # Subscription plan simulation
                st.markdown("#### 💳 Plan Limits Monitor")
                plan_limits = {"free": 20, "pro": 500, "enterprise": 99999}
                for _, row in top_users.head(5).iterrows():
                    plan = "free"
                    limit = plan_limits[plan]
                    pct = min(row["ai_queries"] / limit * 100, 100)
                    bar_color = "#ef4444" if pct > 80 else ("#f59e0b" if pct > 50 else "#10b981")
                    st.markdown(f"""
                    <div style='background:rgba(255,255,255,0.03);border-radius:8px;
                        padding:.7rem 1rem;margin:.3rem 0;border:1px solid rgba(255,255,255,0.06)'>
                      <div style='display:flex;justify-content:space-between;margin-bottom:.3rem'>
                        <span style='font-size:.85rem;font-weight:600'>{row["name"]}</span>
                        <span style='font-size:.75rem;color:rgba(255,255,255,0.4)'>
                          {row["ai_queries"]} / {limit} queries · {plan.upper()}</span>
                      </div>
                      <div style='background:rgba(255,255,255,0.08);border-radius:4px;height:6px'>
                        <div style='background:{bar_color};width:{pct:.0f}%;height:6px;border-radius:4px'></div>
                      </div>
                    </div>""", unsafe_allow_html=True)
            else:
                st.info("No AI usage data yet.")
        else:
            st.info("No activity data yet.")

    # ══ TAB 4: SYSTEM HEALTH ═════════════════════════════════════════════
    with tabs[4]:
        st.markdown("### ⚙️ System Health")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Python",       sys.version[:6])
        c2.metric("OS",           _plat.system())
        c3.metric("Architecture", _plat.machine())
        c4.metric("DB Tables",    "8")

        st.markdown("#### 🗄️ Database Statistics")
        table_names = ["users","sessions","user_activity","api_keys",
                       "notifications","feedback","workspaces","workspace_users"]
        rows_data = []
        for t in table_names:
            try:
                count = conn.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
                rows_data.append({"Table": t, "Rows": count})
            except Exception:
                pass
        if rows_data:
            df_db = pd.DataFrame(rows_data)
            col_l, col_r = st.columns([2, 3])
            with col_l:
                st.dataframe(df_db, use_container_width=True)
            with col_r:
                fig = px.bar(df_db, x="Table", y="Rows", title="Rows per Table",
                             color="Rows", color_continuous_scale=["#450a0a","#ef4444"],
                             template="plotly_dark")
                fig.update_layout(height=280, margin=dict(l=10,r=10,t=40,b=10),
                                  coloraxis_showscale=False,
                                  paper_bgcolor="rgba(26,5,5,0.6)",
                                  plot_bgcolor="rgba(26,5,5,0.4)")
                st.plotly_chart(fig, use_container_width=True, config=_PCFG)

        st.markdown("#### 🔐 Active Sessions")
        try:
            sessions = conn.execute(
                "SELECT COUNT(*) FROM sessions WHERE expires_at > ?",
                (datetime.utcnow().isoformat(),)
            ).fetchone()[0]
            st.metric("Active Sessions", sessions)
        except Exception:
            st.info("Session data unavailable.")

    # ══ TAB 5: SECURITY ══════════════════════════════════════════════════
    with tabs[5]:
        st.markdown("### 🔒 Security Monitor")
        try:
            failed = conn.execute(
                "SELECT COUNT(*) FROM user_activity WHERE action='login_failed'"
            ).fetchone()[0]
        except Exception:
            failed = 0
        try:
            api_total  = conn.execute("SELECT COUNT(*) FROM api_keys").fetchone()[0]
            api_active = conn.execute("SELECT COUNT(*) FROM api_keys WHERE is_active=1").fetchone()[0]
        except Exception:
            api_total = api_active = 0

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Failed Logins",   failed,
                  delta=f"{'⚠️ High' if failed > 5 else 'Normal'}", delta_color="inverse")
        c2.metric("API Keys Total",  api_total)
        c3.metric("Active API Keys", api_active)
        c4.metric("Blocked Users",   blocked_u)

        # Threat level indicator
        threat = "🟢 Low" if failed < 3 else ("🟡 Medium" if failed < 10 else "🔴 High")
        st.markdown(f"""
        <div style='background:{"rgba(16,185,129,0.08)" if failed < 3 else "rgba(239,68,68,0.08)"};
            border:1px solid {"rgba(16,185,129,0.25)" if failed < 3 else "rgba(239,68,68,0.25)"};
            border-radius:10px;padding:.8rem 1.2rem;margin:.5rem 0'>
          <span style='font-weight:700'>Threat Level: {threat}</span>
          <span style='color:#6b7280;font-size:.82rem;margin-left:1rem'>
            {failed} failed login attempts detected</span>
        </div>""", unsafe_allow_html=True)

        st.markdown("#### 🔑 API Key Overview")
        try:
            keys = conn.execute(
                "SELECT k.name, k.api_key, k.created_at, k.is_active, u.email "
                "FROM api_keys k JOIN users u ON k.user_id=u.id "
                "ORDER BY k.created_at DESC LIMIT 20"
            ).fetchall()
            if keys:
                df_keys = pd.DataFrame([dict(k) for k in keys])
                df_keys["is_active"]  = df_keys["is_active"].map({1:"✅ Active", 0:"🚫 Revoked"})
                df_keys["api_key"]    = df_keys["api_key"].apply(lambda x: x[:16]+"...")
                df_keys["created_at"] = df_keys["created_at"].str[:10]
                st.dataframe(df_keys[["email","name","api_key","is_active","created_at"]],
                             use_container_width=True)
            else:
                st.info("No API keys generated yet.")
        except Exception as e:
            st.warning(f"Could not load API keys: {e}")

        st.markdown("#### 🚨 Blocked Users")
        blocked = [u for u in users if not u["is_active"]]
        if blocked:
            df_bl = pd.DataFrame(blocked)[["name","email","role","created_at"]]
            df_bl["created_at"] = df_bl["created_at"].str[:10]
            st.dataframe(df_bl, use_container_width=True)
        else:
            st.success("✅ No blocked users.")

    # ══ TAB 6: BROADCAST ═════════════════════════════════════════════════
    with tabs[6]:
        st.markdown("### 🔔 Broadcast Notifications")
        st.markdown("""
        <div style='background:rgba(239,68,68,0.08);border:1px solid rgba(239,68,68,0.2);
            border-radius:10px;padding:.8rem 1.2rem;margin-bottom:1rem;font-size:.85rem'>
          📢 Messages sent here will appear in users' notification panels immediately.
        </div>""", unsafe_allow_html=True)

        with st.form("broadcast_form"):
            msg = st.text_area("Message", placeholder="Enter announcement for all users...")
            col_t, col_s = st.columns([2, 1])
            notif_type = col_t.selectbox("Type", ["info","success","warning","error"])
            target     = col_s.selectbox("Send to", ["All Users","Admins Only"])
            send_btn   = st.form_submit_button("📢 Send Broadcast", use_container_width=True, type="primary")

        if send_btn and msg:
            targets = users if target == "All Users" else [u for u in users if u["role"] == "admin"]
            for u in targets:
                send_notification(u["id"], msg, notif_type)
            st.success(f"✅ Sent to {len(targets)} users!")

        st.markdown("---")
        st.markdown("#### 📊 Notification Stats")
        try:
            total_n  = conn.execute("SELECT COUNT(*) FROM notifications").fetchone()[0]
            unread_n = conn.execute("SELECT COUNT(*) FROM notifications WHERE read=0").fetchone()[0]
            c1, c2, c3 = st.columns(3)
            c1.metric("Total Sent", total_n)
            c2.metric("Unread",     unread_n)
            c3.metric("Read Rate",  f"{round((1 - unread_n / max(total_n,1)) * 100)}%")
        except Exception:
            pass

    # ══ TAB 7: FEEDBACK ══════════════════════════════════════════════════
    with tabs[7]:
        st.markdown("### 💬 User Feedback")
        feedback = get_all_feedback()
        if feedback:
            df_fb = pd.DataFrame(feedback)
            c1, c2, c3 = st.columns(3)
            c1.metric("Total Feedback", len(df_fb))
            c2.metric("Average Rating", f"{avg_rating} / 5 ⭐")
            c3.metric("5-Star Reviews", len(df_fb[df_fb["rating"] == 5]))

            col_l, col_r = st.columns(2)
            with col_l:
                rd = df_fb["rating"].value_counts().sort_index().reset_index()
                rd.columns = ["rating","count"]
                fig = px.bar(rd, x="rating", y="count", title="⭐ Rating Distribution",
                             color="rating", color_continuous_scale="RdYlGn",
                             template="plotly_dark")
                fig.update_layout(height=280, margin=dict(l=10,r=10,t=40,b=10),
                                  coloraxis_showscale=False,
                                  paper_bgcolor="rgba(26,5,5,0.6)",
                                  plot_bgcolor="rgba(26,5,5,0.4)")
                st.plotly_chart(fig, use_container_width=True, config=_PCFG)
            with col_r:
                df_fb["date"] = df_fb["created_at"].str[:10]
                avg_t = df_fb.groupby("date")["rating"].mean().reset_index()
                fig2 = px.line(avg_t, x="date", y="rating", title="📈 Avg Rating Over Time",
                               color_discrete_sequence=["#10b981"], template="plotly_dark")
                fig2.update_layout(height=280, margin=dict(l=10,r=10,t=40,b=10),
                                   yaxis=dict(range=[0,5.5]),
                                   paper_bgcolor="rgba(26,5,5,0.6)",
                                   plot_bgcolor="rgba(26,5,5,0.4)")
                st.plotly_chart(fig2, use_container_width=True, config=_PCFG)

            cols_avail = [c for c in ["name","rating","message","created_at"] if c in df_fb.columns]
            df_show = df_fb[cols_avail].copy()
            if "created_at" in df_show.columns:
                df_show["created_at"] = df_show["created_at"].str[:16]
            st.dataframe(df_show.head(30), use_container_width=True, height=300)
        else:
            st.info("No feedback submitted yet.")

    # ══ TAB 8: ADMIN ALERTS ══════════════════════════════════════════════
    with tabs[8]:
        st.markdown("### 🚨 Admin Alerts & Login Notifications")

        unread = get_admin_unread_count()
        alert_events = get_admin_notifications(limit=200)

        col_a, col_b, col_c, col_d = st.columns(4)
        col_a.metric("Total Events", len(alert_events))
        col_b.metric("Unread", unread)
        logins     = sum(1 for e in alert_events if e["event_type"] == "user_login")
        failed     = sum(1 for e in alert_events if e["event_type"] == "failed_login")
        col_c.metric("Logins", logins)
        col_d.metric("Failed Attempts", failed, delta=f"-{failed}" if failed else None,
                     delta_color="inverse")

        if unread > 0:
            if st.button("✅ Mark All Read", key="admin_mark_read"):
                mark_admin_notifications_read()
                st.success("All marked as read.")
                st.rerun()

        st.markdown("---")

        # Filter
        _event_types = ["All", "user_login", "failed_login", "new_user"]
        _filter = st.selectbox("Filter by event", _event_types, key="admin_alert_filter")

        filtered = alert_events if _filter == "All" else [
            e for e in alert_events if e["event_type"] == _filter
        ]

        _icons = {
            "user_login":    ("🟢", "rgba(16,185,129,0.12)", "#10b981"),
            "failed_login":  ("🔴", "rgba(239,68,68,0.12)",  "#ef4444"),
            "new_user":      ("🔵", "rgba(99,102,241,0.12)", "#6366f1"),
        }

        if filtered:
            for ev in filtered[:50]:
                icon, bg, color = _icons.get(ev["event_type"], ("⚪", "rgba(255,255,255,0.05)", "#aaa"))
                read_style = "opacity:.5" if ev["read"] else "font-weight:600"
                ts = ev["created_at"][:16].replace("T", " ")
                st.markdown(f"""
                <div style='background:{bg};border-left:3px solid {color};
                    border-radius:8px;padding:.6rem 1rem;margin:.3rem 0;{read_style}'>
                  <span style='font-size:1rem'>{icon}</span>
                  <span style='color:{color};font-size:.75rem;font-weight:700;
                      text-transform:uppercase;margin:0 .5rem'>{ev["event_type"].replace("_"," ")}</span>
                  <span style='font-size:.88rem'>{ev["message"]}</span>
                  <span style='float:right;font-size:.75rem;color:#888'>{ts}</span>
                </div>""", unsafe_allow_html=True)
        else:
            st.info("No events yet. Events appear here when users log in.")

        st.markdown("""
        <div style='margin-top:1.5rem;background:rgba(239,68,68,0.06);border:1px solid rgba(239,68,68,0.15);
            border-radius:10px;padding:.8rem 1.2rem;font-size:.82rem;color:rgba(255,255,255,0.6)'>
          💡 <b>Email alerts</b> can be enabled by setting <code>ALERT_EMAIL_ENABLED=true</code>
          and filling in <code>SMTP_USER</code>, <code>SMTP_PASSWORD</code>, <code>ADMIN_EMAIL</code>
          in your <code>.env</code> file.
        </div>""", unsafe_allow_html=True)

    st.markdown("</div>", unsafe_allow_html=True)
