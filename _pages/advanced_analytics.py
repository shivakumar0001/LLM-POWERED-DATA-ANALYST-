"""
Advanced Analytics Page
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import numpy as np

# ── CSS injected every render (Streamlit re-renders DOM on each rerun) ────────
st.markdown("""<style>
.insight-box{background:linear-gradient(135deg,#667eea 0%,#764ba2 100%);
    padding:1rem;border-radius:8px;color:white;margin:.5rem 0}
</style>""", unsafe_allow_html=True)

st.markdown("""
<div style='text-align:center;padding:1rem 0'>
  <h1 style='font-size:2.5rem'>🔬 Advanced Analytics</h1>
  <p style='color:rgba(241,245,249,0.5)'>Deep insights and comprehensive data analysis</p>
</div>""", unsafe_allow_html=True)

if st.session_state.get("df") is None:
    st.warning("Please upload a dataset first from the main app!")
else:
    # Use a view — never mutate session df
    df = st.session_state.df
    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
    cat_cols     = df.select_dtypes(include=["object"]).columns.tolist()

    # Cache expensive correlation matrix
    @st.cache_data(ttl=300, show_spinner=False)
    def _corr(df): return df.select_dtypes(include="number").corr()

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📊 Multi-Chart Dashboard", "🔍 Deep Dive Analysis",
        "📈 Trend Analysis", "🎯 Comparison View", "💡 Auto Insights",
    ])

    # ── Tab 1 ─────────────────────────────────────────────────────────────────
    with tab1:
        st.markdown("### 📊 Multi-Chart Dashboard")
        if len(numeric_cols) < 2:
            st.warning("Need at least 2 numeric columns.")
        else:
            c1, c2 = st.columns(2)
            with c1:
                sel1 = st.selectbox("Distribution column", numeric_cols, key="dist_col")
                fig = px.histogram(df, x=sel1, title=f"Distribution of {sel1}",
                                   color_discrete_sequence=["#667eea"])
                fig.update_layout(template="plotly_dark", height=350)
                st.plotly_chart(fig, use_container_width=True)

                sel3 = st.selectbox("Box plot column", numeric_cols, key="box_col")
                fig = px.box(df, y=sel3, title=f"Box Plot of {sel3}",
                             color_discrete_sequence=["#4facfe"])
                fig.update_layout(template="plotly_dark", height=350)
                st.plotly_chart(fig, use_container_width=True)

            with c2:
                cx = st.selectbox("Scatter X-axis", numeric_cols, key="scatter_x")
                cy_opts = [c for c in numeric_cols if c != cx] or numeric_cols
                cy = st.selectbox("Scatter Y-axis", cy_opts, key="scatter_y")
                try:
                    fig = px.scatter(df.sample(min(1000, len(df))), x=cx, y=cy, title=f"{cy} vs {cx}",
                                     color_discrete_sequence=["#f093fb"], trendline="ols")
                except Exception:
                    fig = px.scatter(df.sample(min(1000, len(df))), x=cx, y=cy, title=f"{cy} vs {cx}",
                                     color_discrete_sequence=["#f093fb"])
                fig.update_layout(template="plotly_dark", height=350)
                st.plotly_chart(fig, use_container_width=True)

                if cat_cols:
                    cc = st.selectbox("Top values category", cat_cols, key="top_cat")
                    vc = st.selectbox("Top values metric", numeric_cols, key="top_val")
                    top_data = df.groupby(cc)[vc].sum().nlargest(10).reset_index()
                    fig = px.bar(top_data, x=cc, y=vc, title=f"Top 10 {cc} by {vc}",
                                 color_discrete_sequence=["#43e97b"])
                    fig.update_layout(template="plotly_dark", height=350)
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("No categorical columns found.")

    # ── Tab 2 ─────────────────────────────────────────────────────────────────
    with tab2:
        st.markdown("### 🔍 Deep Dive Analysis")
        analysis_col = st.selectbox("Select column to analyze", df.columns.tolist())
        if pd.api.types.is_numeric_dtype(df[analysis_col]):
            c1, c2, c3 = st.columns(3)
            c1.metric("Mean",   f"{df[analysis_col].mean():.2f}")
            c1.metric("Median", f"{df[analysis_col].median():.2f}")
            c2.metric("Std Dev", f"{df[analysis_col].std():.2f}")
            c2.metric("Min",     f"{df[analysis_col].min():.2f}")
            c3.metric("Max",     f"{df[analysis_col].max():.2f}")
            c3.metric("Range",   f"{(df[analysis_col].max()-df[analysis_col].min()):.2f}")
            c1, c2 = st.columns(2)
            with c1:
                fig = px.histogram(df, x=analysis_col, marginal="box",
                                   title="Distribution with Box Plot")
                fig.update_layout(template="plotly_dark")
                st.plotly_chart(fig, use_container_width=True)
            with c2:
                try:
                    fig = px.violin(df, y=analysis_col, title=f"Violin Plot - {analysis_col}")
                    fig.update_layout(template="plotly_dark")
                    st.plotly_chart(fig, use_container_width=True)
                except Exception:
                    st.info("Violin plot not available for this data.")
            st.markdown("#### 📊 Percentile Analysis")
            pcts = df[analysis_col].quantile([0.25, 0.5, 0.75, 0.9, 0.95, 0.99])
            st.dataframe(pd.DataFrame({
                "Percentile": ["25th","50th","75th","90th","95th","99th"],
                "Value": pcts.values,
            }), use_container_width=True)
        else:
            vc = df[analysis_col].value_counts()
            c1, c2 = st.columns(2)
            c1.metric("Unique Values",      df[analysis_col].nunique())
            c1.metric("Most Common",        str(vc.index[0]))
            c2.metric("Most Common Count",  int(vc.values[0]))
            c2.metric("Least Common",       str(vc.index[-1]))
            fig = px.bar(x=vc.index[:20], y=vc.values[:20],
                         title=f"Top 20 Values - {analysis_col}",
                         labels={"x": analysis_col, "y": "Count"})
            fig.update_layout(template="plotly_dark")
            st.plotly_chart(fig, use_container_width=True)

    # ── Tab 3 ─────────────────────────────────────────────────────────────────
    with tab3:
        st.markdown("### 📈 Trend Analysis")
        _df3 = df  # use view, not copy — date parsing creates new column only if needed

        # Only try to parse date from non-numeric string columns
        date_cols = _df3.select_dtypes(include=["datetime64"]).columns.tolist()
        if not date_cols:
            for col in _df3.select_dtypes(include=["object"]).columns:
                try:
                    parsed = pd.to_datetime(_df3[col], infer_datetime_format=True, errors="coerce")
                    if parsed.notna().sum() > len(_df3) * 0.5:   # >50% parsed successfully
                        _df3[col] = parsed
                        date_cols.append(col)
                except Exception:
                    pass

        if date_cols and numeric_cols:
            date_col   = st.selectbox("Date column", date_cols)
            metric_col = st.selectbox("Metric to analyze", numeric_cols)

            if date_col not in _df3.columns or metric_col not in _df3.columns:
                st.error("Selected columns not found in dataset.")
            else:
                df_sorted = _df3[[date_col, metric_col]].copy()
                df_sorted[metric_col] = pd.to_numeric(df_sorted[metric_col].astype(str), errors="coerce")
                df_sorted = df_sorted.dropna(subset=[metric_col]).sort_values(date_col)

                if len(df_sorted) == 0:
                    st.warning("No valid numeric data found for the selected metric.")
                else:
                    # Line chart
                    fig = px.line(df_sorted, x=date_col, y=metric_col,
                                  title=f"{metric_col} Over Time")
                    fig.update_layout(template="plotly_dark", height=400)
                    st.plotly_chart(fig, use_container_width=True)

                    # Moving average slider — defined inside the else block
                    max_win     = max(2, len(df_sorted) - 1)
                    default_win = min(7, max_win)
                    window = st.slider("Moving Average Window", 2, max_win, default_win)

                    if len(df_sorted) > window:
                        df_sorted["_MA"] = df_sorted[metric_col].rolling(window=window).mean()
                        fig = go.Figure()
                        fig.add_trace(go.Scatter(x=df_sorted[date_col], y=df_sorted[metric_col],
                                                 name="Actual", line=dict(color="#667eea")))
                        fig.add_trace(go.Scatter(x=df_sorted[date_col], y=df_sorted["_MA"],
                                                 name=f"{window}-Period MA", line=dict(color="#f093fb")))
                        fig.update_layout(title=f"{metric_col} with Moving Average",
                                          template="plotly_dark", height=400)
                        st.plotly_chart(fig, use_container_width=True)

                    # Summary metrics
                    c1, c2, c3 = st.columns(3)
                    first_val = df_sorted[metric_col].iloc[0]
                    last_val  = df_sorted[metric_col].iloc[-1]
                    if first_val != 0:
                        c1.metric("Overall Change", f"{((last_val / first_val) - 1) * 100:.2f}%")
                    else:
                        c1.metric("Overall Change", "N/A")
                    c2.metric("Average Value",    f"{df_sorted[metric_col].mean():.2f}")
                    c3.metric("Volatility (Std)", f"{df_sorted[metric_col].std():.2f}")
        else:
            st.info("No datetime columns found. Upload data with date information for trend analysis.")

    # ── Tab 4: Comparison View ────────────────────────────────────────────────
    with tab4:
        st.markdown("### 🎯 Comparison View")
        if cat_cols and numeric_cols:
            compare_by = st.selectbox("Compare by", cat_cols)
            metric     = st.selectbox("Metric", numeric_cols, key="compare_metric")
            try:
                comp = df.groupby(compare_by)[metric].agg(["mean","sum","count"]).reset_index()
                comp.columns = [compare_by, "Average", "Total", "Count"]
                c1, c2 = st.columns(2)
                with c1:
                    fig = px.bar(comp, x=compare_by, y="Average",
                                 title=f"Average {metric} by {compare_by}",
                                 color="Average", color_continuous_scale="Blues")
                    fig.update_layout(template="plotly_dark")
                    st.plotly_chart(fig, use_container_width=True)
                with c2:
                    fig = px.bar(comp, x=compare_by, y="Total",
                                 title=f"Total {metric} by {compare_by}",
                                 color="Total", color_continuous_scale="Reds")
                    fig.update_layout(template="plotly_dark")
                    st.plotly_chart(fig, use_container_width=True)
                st.markdown("#### 📊 Detailed Comparison")
                st.dataframe(comp.sort_values("Total", ascending=False), use_container_width=True)
            except Exception as e:
                st.error(f"Comparison error: {e}")
        else:
            st.info("Need categorical and numeric columns for comparison analysis.")

    # ── Tab 5: Auto Insights ──────────────────────────────────────────────────
    with tab5:
        st.markdown("### 💡 Automated Insights")
        if st.button("🚀 Generate Insights", use_container_width=True):
            with st.spinner("🤖 Analyzing your data..."):
                try:
                    insights = []
                    insights.append(f"📊 Dataset Overview: {len(df):,} rows and {len(df.columns)} columns.")
                    missing = int(df.isnull().sum().sum())
                    if missing > 0:
                        pct = missing / (len(df) * len(df.columns)) * 100
                        insights.append(f"⚠️ Missing Data: {missing:,} missing values ({pct:.2f}% of total).")
                    else:
                        insights.append("✅ Data Quality: No missing values detected!")
                    for col in numeric_cols[:3]:
                        try:
                            mean_val = float(df[col].mean())
                            std_val  = float(df[col].std())
                            cv = (std_val / mean_val * 100) if mean_val != 0 else 0
                            insights.append(f"📈 {col}: Avg={mean_val:.2f}, Std={std_val:.2f}, CV={cv:.2f}%")
                            if cv > 50:
                                insights.append(f"  💡 High variability in {col} — consider investigating outliers.")
                        except Exception:
                            continue
                    for col in cat_cols[:2]:
                        try:
                            vc2  = df[col].value_counts()
                            pct2 = vc2.values[0] / len(df) * 100
                            insights.append(f"📊 {col}: {df[col].nunique()} unique values. Most common: '{vc2.index[0]}' ({pct2:.1f}%)")
                        except Exception:
                            continue
                    if len(numeric_cols) >= 2:
                        try:
                            corr_matrix = _corr(df)
                            pairs = [
                                (corr_matrix.columns[i], corr_matrix.columns[j], corr_matrix.iloc[i,j])
                                for i in range(len(corr_matrix.columns))
                                for j in range(i+1, len(corr_matrix.columns))
                            ]
                            if pairs:
                                strongest = max(pairs, key=lambda x: abs(x[2]))
                                if abs(strongest[2]) > 0.7:
                                    insights.append(f"🔗 Strong Correlation: {strongest[0]} & {strongest[1]} (r={strongest[2]:.2f})")
                        except Exception:
                            pass
                    for insight in insights:
                        st.markdown(f"<div class='insight-box'>{insight}</div>", unsafe_allow_html=True)
                    st.success("✅ Insights generated successfully!")
                except Exception as e:
                    st.error(f"❌ Error generating insights: {e}")

    st.markdown("---")
    st.markdown(
        "<div style='text-align:center;color:rgba(241,245,249,0.3)'>🔬 Advanced Analytics | AI Data Analyst Platform</div>",
        unsafe_allow_html=True
    )
