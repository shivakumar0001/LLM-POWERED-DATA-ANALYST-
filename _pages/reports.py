import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import io
import json
from datetime import datetime

# ── helpers ────────────────────────────────────────────────────────────────────

def _get_df():
    df = st.session_state.get("df")
    if df is not None:
        return df
    # demo fallback
    np.random.seed(42)
    n = 200
    dates = pd.date_range("2023-01-01", periods=n, freq="D")
    return pd.DataFrame({
        "date": dates,
        "sales": np.random.normal(5000, 1200, n).clip(500),
        "profit": np.random.normal(1500, 400, n).clip(50),
        "customers": np.random.randint(20, 300, n),
        "region": np.random.choice(["North", "South", "East", "West"], n),
        "category": np.random.choice(["Electronics", "Clothing", "Food", "Sports"], n),
    })

def _nums(df): return df.select_dtypes(include=np.number).columns.tolist()
def _cats(df): return df.select_dtypes(include="object").columns.tolist()

def _card(title, value, color="#6366f1", sub=""):
    return f"""<div style='background:rgba(255,255,255,0.05);backdrop-filter:blur(20px);
        border-radius:14px;padding:1.2rem 1.4rem;
        border:1px solid rgba(255,255,255,0.1);border-top:4px solid {color};
        box-shadow:0 4px 20px rgba(0,0,0,0.3)'>
        <div style='font-size:.75rem;color:rgba(241,245,249,0.5);font-weight:600;text-transform:uppercase;
            letter-spacing:.5px;margin-bottom:.3rem'>{title}</div>
        <div style='font-size:1.8rem;font-weight:800;color:{color};font-family:Space Grotesk,sans-serif'>{value}</div>
        {f"<div style='font-size:.75rem;color:rgba(241,245,249,0.35);margin-top:.2rem'>{sub}</div>" if sub else ""}
    </div>"""

# ── Tab 1: Overview Report ─────────────────────────────────────────────────────

def _overview():
    st.markdown("### 📋 Dataset Overview Report")
    df = _get_df()
    nums = _nums(df)
    cats = _cats(df)
    is_demo = st.session_state.get("df") is None
    if is_demo:
        st.info("No dataset uploaded — showing demo data preview.")

    # KPI row
    missing = int(df.isnull().sum().sum())
    mem_mb = df.memory_usage(deep=True).sum() / 1024 / 1024
    c1, c2, c3, c4, c5 = st.columns(5)
    c1.markdown(_card("Total Rows", f"{len(df):,}", "#6366f1"), unsafe_allow_html=True)
    c2.markdown(_card("Columns", df.shape[1], "#8b5cf6"), unsafe_allow_html=True)
    c3.markdown(_card("Numeric", len(nums), "#10b981"), unsafe_allow_html=True)
    c4.markdown(_card("Missing", missing, "#f59e0b" if missing else "#10b981"), unsafe_allow_html=True)
    c5.markdown(_card("Memory", f"{mem_mb:.1f} MB", "#6366f1"), unsafe_allow_html=True)

    st.markdown("<div style='height:.8rem'></div>", unsafe_allow_html=True)

    col1, col2 = st.columns(2)

    with col1:
        st.markdown("#### 📊 Column Types")
        type_counts = df.dtypes.astype(str).value_counts().reset_index()
        type_counts.columns = ["dtype", "count"]
        fig = px.pie(type_counts, names="dtype", values="count",
                     color_discrete_sequence=["#6366f1","#10b981","#f59e0b","#ef4444"],
                     hole=0.45, template="plotly")
        fig.update_layout(height=280, margin=dict(l=0,r=0,t=20,b=0), showlegend=True)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        st.markdown("#### 🔍 Missing Values")
        miss = df.isnull().sum()
        miss = miss[miss > 0]
        if len(miss):
            miss_df = miss.reset_index()
            miss_df.columns = ["column", "missing"]
            fig = px.bar(miss_df, x="column", y="missing",
                         color="missing", color_continuous_scale="Reds",
                         template="plotly")
            fig.update_layout(height=280, margin=dict(l=0,r=0,t=20,b=0), showlegend=False)
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.success("✅ No missing values found in this dataset.")
            st.markdown("<div style='height:200px;display:flex;align-items:center;justify-content:center;"
                        "background:#f0fdf4;border-radius:12px;font-size:3rem'>🎉</div>",
                        unsafe_allow_html=True)

    # Stats table
    if nums:
        st.markdown("#### 📈 Numeric Summary")
        stats = df[nums].describe().T.round(3)
        try:
            st.dataframe(stats.style.background_gradient(cmap="Blues"), use_container_width=True)
        except Exception:
            st.dataframe(stats, use_container_width=True)

    # Categorical summary
    if cats:
        st.markdown("#### 🏷️ Categorical Summary")
        cat_rows = []
        for c in cats:
            vc = df[c].value_counts()
            cat_rows.append({
                "Column": c,
                "Unique Values": df[c].nunique(),
                "Top Value": vc.index[0] if len(vc) else "—",
                "Top Frequency": f"{vc.iloc[0]:,} ({vc.iloc[0]/len(df)*100:.1f}%)" if len(vc) else "—",
                "Missing": int(df[c].isnull().sum()),
            })
        st.dataframe(pd.DataFrame(cat_rows), use_container_width=True)


# ── Tab 2: Visual Report ───────────────────────────────────────────────────────

def _visual_report():
    st.markdown("### 🎨 Visual Report Builder")
    df = _get_df()
    nums = _nums(df)
    cats = _cats(df)

    if not nums:
        st.warning("Need numeric columns to build visual report.")
        return

    col1, col2, col3 = st.columns(3)
    report_title = col1.text_input("Report title", "Data Analysis Report")
    theme = col2.selectbox("Theme", ["plotly", "plotly_dark", "ggplot2", "seaborn", "simple_white"])
    palette = col3.selectbox("Color palette", ["Indigo", "Emerald", "Sunset", "Ocean"])

    palettes = {
        "Indigo": ["#6366f1","#8b5cf6","#a855f7","#c084fc","#e879f9"],
        "Emerald": ["#10b981","#059669","#34d399","#6ee7b7","#a7f3d0"],
        "Sunset": ["#f59e0b","#ef4444","#f97316","#ec4899","#8b5cf6"],
        "Ocean": ["#0ea5e9","#06b6d4","#3b82f6","#6366f1","#8b5cf6"],
    }
    colors = palettes[palette]

    st.markdown(f"""
    <div style='background:linear-gradient(135deg,#0f0c29,#302b63);border-radius:14px;
        padding:1.2rem 2rem;color:white;margin:1rem 0'>
      <div style='font-size:.7rem;letter-spacing:1.5px;color:rgba(255,255,255,0.4);
          text-transform:uppercase;margin-bottom:.3rem'>Visual Report</div>
      <div style='font-size:1.5rem;font-weight:800;font-family:Space Grotesk,sans-serif'>{report_title}</div>
      <div style='color:rgba(255,255,255,0.45);font-size:.82rem;margin-top:.3rem'>
        Generated {datetime.now().strftime("%B %d, %Y at %H:%M")} · {len(df):,} rows · {df.shape[1]} columns
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Chart 1 + 2
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("##### Distribution Analysis")
        col = st.selectbox("Column", nums, key="vr_dist")
        fig = px.histogram(df, x=col, template=theme, nbins=30,
                           color_discrete_sequence=[colors[0]], marginal="box")
        fig.update_layout(height=300, margin=dict(l=5,r=5,t=30,b=5))
        st.plotly_chart(fig, use_container_width=True)

    with c2:
        st.markdown("##### Correlation Scatter")
        if len(nums) >= 2:
            xc = st.selectbox("X", nums, key="vr_x")
            yc = st.selectbox("Y", nums, index=min(1,len(nums)-1), key="vr_y")
            fig = px.scatter(df, x=xc, y=yc, template=theme,
                             color_discrete_sequence=[colors[1]],
                             trendline="ols" if len(df) < 5000 else None, opacity=0.7)
            fig.update_layout(height=300, margin=dict(l=5,r=5,t=30,b=5))
            st.plotly_chart(fig, use_container_width=True)

    # Chart 3 + 4
    c3, c4 = st.columns(2)
    with c3:
        st.markdown("##### Category Breakdown")
        if cats:
            cat_col = st.selectbox("Category", cats, key="vr_cat")
            val_col = st.selectbox("Value", nums, key="vr_val")
            agg = df.groupby(cat_col)[val_col].mean().nlargest(10).reset_index()
            fig = px.bar(agg, x=cat_col, y=val_col, template=theme,
                         color=val_col, color_continuous_scale="Viridis")
            fig.update_layout(height=300, margin=dict(l=5,r=5,t=30,b=5))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No categorical columns available.")

    with c4:
        st.markdown("##### Correlation Heatmap")
        if len(nums) >= 2:
            corr = df[nums[:8]].corr()
            fig = px.imshow(corr, template=theme, color_continuous_scale="RdBu_r",
                            aspect="auto", text_auto=".2f")
            fig.update_layout(height=300, margin=dict(l=5,r=5,t=30,b=5))
            st.plotly_chart(fig, use_container_width=True)

    # Chart 5 — full width trend
    st.markdown("##### Trend Overview")
    trend_col = st.selectbox("Trend column", nums, key="vr_trend")
    fig = px.area(df.reset_index(), x="index", y=trend_col, template=theme,
                  color_discrete_sequence=[colors[2]])
    fig.update_layout(height=280, margin=dict(l=5,r=5,t=30,b=5))
    st.plotly_chart(fig, use_container_width=True)


# ── Tab 3: Export Center ───────────────────────────────────────────────────────

def _export_center():
    st.markdown("### 📥 Export Center")
    df = _get_df()
    nums = _nums(df)
    cats = _cats(df)
    is_demo = st.session_state.get("df") is None

    if is_demo:
        st.info("Showing demo data. Upload a dataset to export your own data.")

    st.markdown("#### 📄 Data Exports")
    c1, c2, c3 = st.columns(3)

    # CSV
    with c1:
        st.markdown("""<div style='background:rgba(255,255,255,0.05);backdrop-filter:blur(20px);
            border-radius:12px;padding:1.2rem;
            border:1px solid rgba(255,255,255,0.1);text-align:center'>
            <div style='font-size:2rem'>📄</div>
            <div style='font-weight:700;margin:.4rem 0;color:#f1f5f9'>CSV Export</div>
            <div style='font-size:.8rem;color:rgba(241,245,249,0.45);margin-bottom:.8rem'>Full dataset as comma-separated values</div>
            </div>""", unsafe_allow_html=True)
        csv_buf = df.to_csv(index=False).encode("utf-8")
        st.download_button("⬇ Download CSV", csv_buf,
                           f"report_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                           "text/csv", use_container_width=True)

    # Excel
    with c2:
        st.markdown("""<div style='background:rgba(255,255,255,0.05);backdrop-filter:blur(20px);
            border-radius:12px;padding:1.2rem;
            border:1px solid rgba(255,255,255,0.1);text-align:center'>
            <div style='font-size:2rem'>📊</div>
            <div style='font-weight:700;margin:.4rem 0;color:#f1f5f9'>Excel Export</div>
            <div style='font-size:.8rem;color:rgba(241,245,249,0.45);margin-bottom:.8rem'>Multi-sheet workbook with stats</div>
            </div>""", unsafe_allow_html=True)
        try:
            xl_buf = io.BytesIO()
            with pd.ExcelWriter(xl_buf, engine="openpyxl") as writer:
                df.to_excel(writer, sheet_name="Data", index=False)
                if nums:
                    df[nums].describe().round(3).to_excel(writer, sheet_name="Statistics")
                if cats:
                    cat_summary = pd.DataFrame([{
                        "Column": c, "Unique": df[c].nunique(),
                        "Top": df[c].value_counts().index[0] if df[c].nunique() > 0 else "—"
                    } for c in cats])
                    cat_summary.to_excel(writer, sheet_name="Categories", index=False)
            xl_buf.seek(0)
            st.download_button("⬇ Download Excel", xl_buf.getvalue(),
                               f"report_{datetime.now().strftime('%Y%m%d_%H%M')}.xlsx",
                               "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                               use_container_width=True)
        except ImportError:
            st.warning("Install openpyxl: `pip install openpyxl`")

    # JSON
    with c3:
        st.markdown("""<div style='background:rgba(255,255,255,0.05);backdrop-filter:blur(20px);
            border-radius:12px;padding:1.2rem;
            border:1px solid rgba(255,255,255,0.1);text-align:center'>
            <div style='font-size:2rem'>🗂️</div>
            <div style='font-weight:700;margin:.4rem 0;color:#f1f5f9'>JSON Export</div>
            <div style='font-size:.8rem;color:rgba(241,245,249,0.45);margin-bottom:.8rem'>Structured JSON for APIs & integrations</div>
            </div>""", unsafe_allow_html=True)
        json_buf = df.to_json(orient="records", date_format="iso").encode("utf-8")
        st.download_button("⬇ Download JSON", json_buf,
                           f"report_{datetime.now().strftime('%Y%m%d_%H%M')}.json",
                           "application/json", use_container_width=True)

    st.markdown("#### 📊 Chart Exports")
    st.markdown("Generate and download individual charts as PNG images.")

    if not nums:
        st.warning("Need numeric columns to generate charts.")
        return

    chart_col = st.selectbox("Select column for charts", nums)
    chart_type = st.selectbox("Chart type", ["Histogram", "Box Plot", "Line", "Bar (top categories)"])

    try:
        if chart_type == "Histogram":
            fig = px.histogram(df, x=chart_col, template="plotly_dark",
                               color_discrete_sequence=["#6366f1"], nbins=30, marginal="box",
                               title=f"Distribution of {chart_col}")
        elif chart_type == "Box Plot":
            if cats:
                fig = px.box(df, x=cats[0], y=chart_col, template="plotly_dark",
                             color=cats[0], title=f"{chart_col} by {cats[0]}")
            else:
                fig = px.box(df, y=chart_col, template="plotly_dark",
                             color_discrete_sequence=["#6366f1"], title=f"Box Plot: {chart_col}")
        elif chart_type == "Line":
            fig = px.line(df.reset_index(), x="index", y=chart_col, template="plotly_dark",
                          color_discrete_sequence=["#6366f1"], title=f"Trend: {chart_col}")
        else:
            if cats:
                agg = df.groupby(cats[0])[chart_col].sum().nlargest(10).reset_index()
                fig = px.bar(agg, x=cats[0], y=chart_col, template="plotly_dark",
                             color=chart_col, color_continuous_scale="Viridis",
                             title=f"Top 10 by {chart_col}")
            else:
                fig = px.bar(df[chart_col].nlargest(10).reset_index(),
                             x="index", y=chart_col, template="plotly_dark",
                             color_discrete_sequence=["#6366f1"])

        fig.update_layout(height=400, margin=dict(l=20,r=20,t=50,b=20))
        st.plotly_chart(fig, use_container_width=True)

        # PNG download via kaleido
        try:
            img_bytes = fig.to_image(format="png", width=1200, height=600, scale=2)
            st.download_button("⬇ Download Chart as PNG", img_bytes,
                               f"chart_{chart_col}_{datetime.now().strftime('%Y%m%d_%H%M')}.png",
                               "image/png", use_container_width=True)
        except Exception:
            st.info("Install kaleido for PNG export: `pip install kaleido`")

    except Exception as e:
        st.error(f"Chart error: {e}")

    # Stats report download
    st.markdown("#### 📋 Statistical Report")
    if nums:
        stats = df[nums].describe().round(4)
        stats_csv = stats.to_csv().encode("utf-8")
        st.download_button("⬇ Download Stats Report (CSV)", stats_csv,
                           f"stats_report_{datetime.now().strftime('%Y%m%d_%H%M')}.csv",
                           "text/csv", use_container_width=True)


# ── Tab 4: Profiling Report ────────────────────────────────────────────────────

def _profiling():
    st.markdown("### 🔬 Data Profiling Report")
    df = _get_df()
    nums = _nums(df)
    cats = _cats(df)

    st.markdown(f"""
    <div style='background:linear-gradient(135deg,#6366f1,#8b5cf6);border-radius:12px;
        padding:1rem 1.5rem;color:white;margin-bottom:1rem;display:flex;
        justify-content:space-between;align-items:center;flex-wrap:wrap;gap:.5rem'>
      <div>
        <div style='font-size:1.1rem;font-weight:800'>Full Data Profile</div>
        <div style='font-size:.8rem;opacity:.7'>{len(df):,} rows · {df.shape[1]} columns · 
            {df.memory_usage(deep=True).sum()/1024/1024:.2f} MB</div>
      </div>
      <div style='font-size:.8rem;opacity:.6'>{datetime.now().strftime("%Y-%m-%d %H:%M")}</div>
    </div>
    """, unsafe_allow_html=True)

    # Per-column profile
    for col in df.columns[:20]:  # cap at 20 cols
        dtype = str(df[col].dtype)
        n_missing = int(df[col].isnull().sum())
        n_unique = int(df[col].nunique())
        completeness = (1 - n_missing / len(df)) * 100

        bar_color = "#10b981" if completeness > 90 else ("#f59e0b" if completeness > 70 else "#ef4444")

        with st.expander(f"**{col}** — `{dtype}` · {completeness:.0f}% complete · {n_unique} unique"):
            pc1, pc2 = st.columns([1, 2])

            with pc1:
                st.markdown(f"""
                <div style='font-size:.82rem;line-height:1.9'>
                  <div><b>Type:</b> {dtype}</div>
                  <div><b>Missing:</b> {n_missing} ({100-completeness:.1f}%)</div>
                  <div><b>Unique:</b> {n_unique}</div>
                  <div><b>Completeness:</b>
                    <div style='background:#f3f4f6;border-radius:4px;height:8px;margin-top:4px'>
                      <div style='background:{bar_color};width:{completeness:.0f}%;height:8px;border-radius:4px'></div>
                    </div>
                  </div>
                </div>
                """, unsafe_allow_html=True)

                if col in nums:
                    s = df[col].dropna()
                    st.markdown(f"""
                    <div style='font-size:.82rem;line-height:1.9;margin-top:.5rem'>
                      <div><b>Mean:</b> {s.mean():.3f}</div>
                      <div><b>Std:</b> {s.std():.3f}</div>
                      <div><b>Min:</b> {s.min():.3f}</div>
                      <div><b>Max:</b> {s.max():.3f}</div>
                      <div><b>Median:</b> {s.median():.3f}</div>
                    </div>
                    """, unsafe_allow_html=True)
                else:
                    top5 = df[col].value_counts().head(5)
                    st.markdown("<div style='font-size:.82rem'><b>Top values:</b></div>", unsafe_allow_html=True)
                    for val, cnt in top5.items():
                        pct = cnt / len(df) * 100
                        st.markdown(f"<div style='font-size:.78rem;color:#6b7280'>`{val}` — {cnt} ({pct:.1f}%)</div>",
                                    unsafe_allow_html=True)

            with pc2:
                try:
                    if col in nums:
                        fig = px.histogram(df, x=col, nbins=25, template="plotly",
                                           color_discrete_sequence=["#6366f1"], height=180)
                        fig.update_layout(margin=dict(l=5,r=5,t=5,b=5), showlegend=False)
                        st.plotly_chart(fig, use_container_width=True)
                    else:
                        vc = df[col].value_counts().head(8).reset_index()
                        vc.columns = [col, "count"]
                        fig = px.bar(vc, x=col, y="count", template="plotly",
                                     color="count", color_continuous_scale="Viridis", height=180)
                        fig.update_layout(margin=dict(l=5,r=5,t=5,b=5), showlegend=False)
                        st.plotly_chart(fig, use_container_width=True)
                except Exception:
                    pass


# ── Tab 5: Scheduled Reports ───────────────────────────────────────────────────

def _scheduled():
    st.markdown("### 🕐 Scheduled Reports")

    st.markdown("""
    <div style='background:linear-gradient(135deg,rgba(99,102,241,0.08),rgba(168,85,247,0.05));
        border:1px solid rgba(99,102,241,0.2);border-radius:14px;padding:1.2rem 1.5rem;margin-bottom:1rem'>
      <div style='font-weight:700;color:#6366f1;margin-bottom:.3rem'>📅 Report Scheduler</div>
      <div style='font-size:.85rem;color:#6b7280'>Configure automatic report generation and delivery.</div>
    </div>
    """, unsafe_allow_html=True)

    with st.form("schedule_form"):
        c1, c2 = st.columns(2)
        report_name = c1.text_input("Report name", "Weekly Sales Summary")
        frequency = c2.selectbox("Frequency", ["Daily", "Weekly", "Monthly", "On Upload"])

        c3, c4 = st.columns(2)
        report_type = c3.selectbox("Report type", ["Overview", "Visual Report", "Full Profile", "Stats Only"])
        delivery = c4.selectbox("Delivery", ["Download on demand", "Email (coming soon)", "Slack (coming soon)"])

        include_charts = st.checkbox("Include charts", value=True)
        include_stats = st.checkbox("Include statistics", value=True)
        include_profile = st.checkbox("Include column profiles", value=False)

        submitted = st.form_submit_button("💾 Save Schedule", use_container_width=True, type="primary")

    if submitted:
        if "scheduled_reports" not in st.session_state:
            st.session_state.scheduled_reports = []
        st.session_state.scheduled_reports.append({
            "name": report_name,
            "frequency": frequency,
            "type": report_type,
            "delivery": delivery,
            "charts": include_charts,
            "stats": include_stats,
            "profile": include_profile,
            "created": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "status": "Active",
        })
        st.success(f"✅ Schedule saved: **{report_name}** ({frequency})")

    # Show saved schedules
    schedules = st.session_state.get("scheduled_reports", [])
    if schedules:
        st.markdown("#### 📋 Active Schedules")
        for i, s in enumerate(schedules):
            status_color = "#10b981" if s["status"] == "Active" else "#6b7280"
            c1, c2 = st.columns([5, 1])
            with c1:
                st.markdown(f"""
                <div style='background:rgba(255,255,255,0.05);backdrop-filter:blur(10px);
                    border-radius:10px;padding:.9rem 1.2rem;
                    border:1px solid rgba(255,255,255,0.08);margin:.3rem 0;
                    border-left:4px solid {status_color}'>
                  <div style='display:flex;justify-content:space-between;align-items:center'>
                    <div>
                      <span style='font-weight:700;color:#f1f5f9'>{s["name"]}</span>
                      <span style='background:rgba(99,102,241,0.15);color:#a5b4fc;border-radius:20px;
                          padding:.15rem .6rem;font-size:.72rem;font-weight:700;margin-left:.5rem'>{s["frequency"]}</span>
                    </div>
                    <span style='font-size:.75rem;color:rgba(241,245,249,0.35)'>{s["created"]}</span>
                  </div>
                  <div style='font-size:.8rem;color:rgba(241,245,249,0.45);margin-top:.3rem'>
                    {s["type"]} · {s["delivery"]}
                  </div>
                </div>
                """, unsafe_allow_html=True)
            with c2:
                if st.button("🗑", key=f"del_sched_{i}", help="Delete schedule"):
                    st.session_state.scheduled_reports.pop(i)
                    st.rerun()
    else:
        st.markdown("""
        <div style='text-align:center;padding:2rem;color:#9ca3af;
            background:#f9fafb;border-radius:12px;border:2px dashed #e5e7eb'>
          <div style='font-size:2rem;margin-bottom:.5rem'>📅</div>
          <div>No schedules yet. Create one above.</div>
        </div>
        """, unsafe_allow_html=True)


# ── Main entry ─────────────────────────────────────────────────────────────────

def run():
    st.markdown("## 📈 Reports & Export Center")

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📋 Overview",
        "🎨 Visual Report",
        "📥 Export Center",
        "🔬 Data Profiling",
        "🕐 Scheduled Reports",
    ])

    with tab1: _overview()
    with tab2: _visual_report()
    with tab3: _export_center()
    with tab4: _profiling()
    with tab5: _scheduled()
