"""
AI Analyst Page — Streamline Analyst style:
Upload data → LLM cleans it → LLM selects model → Train → Visualize results
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import io

# ── helpers ──────────────────────────────────────────────────────────────────

def _check_key():
    key = st.session_state.get("openai_api_key", "")
    if not key or key == "your_openai_api_key_here":
        st.warning("⚠️ No API key set. Go to ⚙️ Settings and enter your OpenAI API key.")
        return False
    return True


def _render_metrics(cols_data: list):
    cols = st.columns(len(cols_data))
    for col, (label, value) in zip(cols, cols_data):
        col.metric(label, value)


# ── main ─────────────────────────────────────────────────────────────────────

st.markdown("<h2>🧠 AI Analyst — Automated End-to-End Analysis</h2>", unsafe_allow_html=True)
st.markdown("Upload data, pick a mode, and let the LLM handle everything — cleaning, model selection, training, and visualization.")

if not _check_key():
    pass  # warning already shown inside _check_key()
else:
    tab1, tab2, tab3, tab4 = st.tabs([
        "🧹 Smart Data Cleaning",
        "🎯 Classification",
        "📈 Regression",
        "🔵 Clustering",
    ])

    df = st.session_state.get("df")
    if df is None:
        for _t in [tab1, tab2, tab3, tab4]:
            with _t:
                st.info("Upload a dataset from the sidebar first.")
    else:
        # ─────────────────────────────────────────────────────────────────────
        # TAB 1: Smart Data Cleaning
        # ─────────────────────────────────────────────────────────────────────
        with tab1:
            st.markdown("### 🧹 LLM-Driven Data Cleaning")
            st.markdown("The LLM analyzes each column and recommends the best strategy for nulls and encoding.")

            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**Original Data**")
                st.dataframe(df.head(10), use_container_width=True)
                null_info = df.isnull().sum()
                null_info = null_info[null_info > 0]
                if len(null_info):
                    st.markdown("**Null counts:**")
                    st.dataframe(null_info.to_frame("nulls"), use_container_width=True)
                else:
                    st.success("✅ No null values found!")

            with col2:
                if st.button("🤖 Run LLM Cleaning Pipeline", use_container_width=True, type="primary"):
                    with st.spinner("LLM is analyzing your data..."):
                        try:
                            from ai_agent.smart_cleaner import smart_clean
                            df_clean, report = smart_clean(df, show_progress=True)
                            st.session_state["df_cleaned"] = df_clean
                            st.session_state["clean_report"] = report
                            st.success("✅ Cleaning complete!")
                        except Exception as e:
                            st.error(f"Error: {e}")

            if "df_cleaned" in st.session_state:
                report = st.session_state.get("clean_report", {})
                df_clean = st.session_state["df_cleaned"]

                st.markdown("---")
                _render_metrics([
                    ("Duplicates Removed", report.get("duplicates_removed", 0)),
                    ("Columns Dropped", len(report.get("dropped_cols", []))),
                    ("Null Strategies Applied", len(report.get("null_strategies", {}))),
                    ("Encodings Applied", len(report.get("encodings", {}))),
                ])

                col1, col2 = st.columns(2)
                with col1:
                    if report.get("null_strategies"):
                        st.markdown("**LLM Null Strategies:**")
                        ns_df = pd.DataFrame(list(report["null_strategies"].items()), columns=["Column", "Strategy"])
                        st.dataframe(ns_df, use_container_width=True)
                with col2:
                    if report.get("encodings"):
                        st.markdown("**LLM Encoding Decisions:**")
                        enc_df = pd.DataFrame(list(report["encodings"].items()), columns=["Column", "Encoding"])
                        st.dataframe(enc_df, use_container_width=True)

                st.markdown("**Cleaned Data Preview:**")
                st.dataframe(df_clean.head(10), use_container_width=True)

                csv = df_clean.to_csv(index=False).encode("utf-8")
                st.download_button("⬇️ Download Cleaned Data", csv, "cleaned_data.csv", "text/csv", use_container_width=True)

                if st.button("✅ Use Cleaned Data for Analysis", use_container_width=True):
                    st.session_state.df = df_clean
                    st.success("✅ Session data updated with cleaned version!")

        # ─────────────────────────────────────────────────────────────────────
        # TAB 2: Classification
        # ─────────────────────────────────────────────────────────────────────
        with tab2:
            st.markdown("### 🎯 LLM-Driven Classification")

            col1, col2 = st.columns([2, 1])
            with col1:
                target_options = ["🤖 Let LLM decide"] + list(df.columns)
                target_sel = st.selectbox("Target Variable", target_options, key="cls_target")
            with col2:
                test_size = st.slider("Test Size", 0.1, 0.4, 0.2, 0.05, key="cls_test")

            if st.button("🚀 Run LLM Classification", use_container_width=True, type="primary"):
                with st.spinner("LLM selecting model and training..."):
                    try:
                        from ai_agent.smart_automl import run_classification
                        target = None if target_sel.startswith("🤖") else target_sel
                        result = run_classification(df.copy(), target_col=target, test_size=test_size)
                        st.session_state["cls_result"] = result
                    except Exception as e:
                        st.error(f"Error: {e}")

            if "cls_result" in st.session_state:
                r = st.session_state["cls_result"]
                st.markdown("---")
                auc_str = f"{r['auc']:.4f}" if r.get("auc") else "N/A"
                _render_metrics([
                    ("Model", r["model"]),
                    ("Accuracy", f"{r['accuracy']:.4f}"),
                    ("F1 Score", f"{r['f1']:.4f}"),
                    ("AUC", auc_str),
                ])

                col1, col2 = st.columns(2)
                with col1:
                    cm = r["confusion_matrix"]
                    fig_cm = px.imshow(cm, text_auto=True, color_continuous_scale="Blues",
                                       title="Confusion Matrix", labels=dict(x="Predicted", y="Actual"))
                    st.plotly_chart(fig_cm, use_container_width=True)

                with col2:
                    model_obj = r["model_obj"]
                    if hasattr(model_obj, "feature_importances_"):
                        fi = pd.DataFrame({
                            "Feature": r["feature_cols"],
                            "Importance": model_obj.feature_importances_
                        }).sort_values("Importance", ascending=True).tail(15)
                        fig_fi = px.bar(fi, x="Importance", y="Feature", orientation="h",
                                        title="Feature Importance", color="Importance",
                                        color_continuous_scale="Viridis")
                        st.plotly_chart(fig_fi, use_container_width=True)
                    elif hasattr(model_obj, "coef_"):
                        coef = model_obj.coef_[0] if model_obj.coef_.ndim > 1 else model_obj.coef_
                        fi = pd.DataFrame({
                            "Feature": r["feature_cols"][:len(coef)],
                            "Coefficient": np.abs(coef)
                        }).sort_values("Coefficient", ascending=True).tail(15)
                        fig_fi = px.bar(fi, x="Coefficient", y="Feature", orientation="h",
                                        title="Feature Coefficients")
                        st.plotly_chart(fig_fi, use_container_width=True)

                try:
                    from sklearn.metrics import roc_curve
                    if r.get("auc"):
                        fpr, tpr, _ = roc_curve(r["y_test"], r["model_obj"].predict_proba(r["X_test"])[:, 1])
                        fig_roc = go.Figure()
                        fig_roc.add_trace(go.Scatter(x=fpr, y=tpr, name=f"ROC (AUC={r['auc']:.3f})", line=dict(color="#6366f1")))
                        fig_roc.add_trace(go.Scatter(x=[0,1], y=[0,1], name="Random", line=dict(dash="dash", color="gray")))
                        fig_roc.update_layout(title="ROC Curve", xaxis_title="FPR", yaxis_title="TPR", template="plotly_dark")
                        st.plotly_chart(fig_roc, use_container_width=True)
                except Exception:
                    pass

        # ─────────────────────────────────────────────────────────────────────
        # TAB 3: Regression
        # ─────────────────────────────────────────────────────────────────────
        with tab3:
            st.markdown("### 📈 LLM-Driven Regression")

            col1, col2 = st.columns([2, 1])
            with col1:
                num_cols = df.select_dtypes(include=[np.number]).columns.tolist()
                target_options_r = ["🤖 Let LLM decide"] + num_cols
                target_sel_r = st.selectbox("Target Variable", target_options_r, key="reg_target")
            with col2:
                test_size_r = st.slider("Test Size", 0.1, 0.4, 0.2, 0.05, key="reg_test")

            if st.button("🚀 Run LLM Regression", use_container_width=True, type="primary"):
                with st.spinner("LLM selecting model and training..."):
                    try:
                        from ai_agent.smart_automl import run_regression
                        target = None if target_sel_r.startswith("🤖") else target_sel_r
                        result = run_regression(df.copy(), target_col=target, test_size=test_size_r)
                        st.session_state["reg_result"] = result
                    except Exception as e:
                        st.error(f"Error: {e}")

            if "reg_result" in st.session_state:
                r = st.session_state["reg_result"]
                st.markdown("---")
                _render_metrics([
                    ("Model", r["model"]),
                    ("R² Score", f"{r['r2']:.4f}"),
                    ("RMSE", f"{r['rmse']:.4f}"),
                    ("MAE", f"{r['mae']:.4f}"),
                ])

                col1, col2 = st.columns(2)
                with col1:
                    try:
                        fig_pred = px.scatter(x=r["y_test"], y=r["y_pred"],
                                              labels={"x": "Actual", "y": "Predicted"},
                                              title="Predicted vs Actual", trendline="ols",
                                              color_discrete_sequence=["#6366f1"])
                    except Exception:
                        fig_pred = px.scatter(x=r["y_test"], y=r["y_pred"],
                                              labels={"x": "Actual", "y": "Predicted"},
                                              title="Predicted vs Actual",
                                              color_discrete_sequence=["#6366f1"])
                    fig_pred.add_shape(type="line", x0=r["y_test"].min(), y0=r["y_test"].min(),
                                       x1=r["y_test"].max(), y1=r["y_test"].max(),
                                       line=dict(dash="dash", color="red"))
                    st.plotly_chart(fig_pred, use_container_width=True)

                with col2:
                    residuals = r["y_test"] - r["y_pred"]
                    fig_res = px.scatter(x=r["y_pred"], y=residuals,
                                         labels={"x": "Predicted", "y": "Residuals"},
                                         title="Residual Plot", color_discrete_sequence=["#f59e0b"])
                    fig_res.add_hline(y=0, line_dash="dash", line_color="red")
                    st.plotly_chart(fig_res, use_container_width=True)

                try:
                    import scipy.stats as stats
                    (osm, osr), (slope, intercept, r_val) = stats.probplot(residuals)
                    fig_qq = go.Figure()
                    fig_qq.add_trace(go.Scatter(x=osm, y=osr, mode="markers", name="Residuals",
                                                marker=dict(color="#6366f1")))
                    fig_qq.add_trace(go.Scatter(x=osm, y=slope * np.array(osm) + intercept,
                                                mode="lines", name="Normal", line=dict(color="red", dash="dash")))
                    fig_qq.update_layout(title="Q-Q Plot", xaxis_title="Theoretical Quantiles",
                                         yaxis_title="Sample Quantiles", template="plotly_dark")
                    st.plotly_chart(fig_qq, use_container_width=True)
                except Exception:
                    pass

        # ─────────────────────────────────────────────────────────────────────
        # TAB 4: Clustering
        # ─────────────────────────────────────────────────────────────────────
        with tab4:
            st.markdown("### 🔵 LLM-Driven Clustering")
            st.markdown("LLM uses Elbow Rule + Silhouette Coefficient to recommend optimal cluster count.")

            col1, col2 = st.columns([2, 1])
            with col1:
                k_mode = st.radio("Cluster count", ["🤖 Let LLM decide", "Manual"], horizontal=True, key="clust_mode")
            with col2:
                k_manual = st.number_input("k (if manual)", 2, 20, 3, key="clust_k") if k_mode == "Manual" else None

            if st.button("� Run LLM Clustering", use_container_width=True, type="primary"):
                with st.spinner("LLM analyzing optimal clusters..."):
                    try:
                        from ai_agent.smart_automl import run_clustering
                        k = None if k_mode.startswith("🤖") else int(k_manual)
                        result = run_clustering(df.copy(), k=k)
                        st.session_state["clust_result"] = result
                    except Exception as e:
                        st.error(f"Error: {e}")

            if "clust_result" in st.session_state:
                r = st.session_state["clust_result"]
                st.markdown("---")
                _render_metrics([
                    ("Clusters (k)", r["k"]),
                    ("Silhouette Score", f"{r['silhouette']:.4f}"),
                    ("Calinski-Harabasz", f"{r['calinski']:.2f}"),
                    ("Davies-Bouldin", f"{r['davies_bouldin']:.4f}"),
                ])

                numeric_df = r["numeric_df"]
                labels = r["labels"]
                cols = numeric_df.columns.tolist()

                col1, col2 = st.columns(2)
                with col1:
                    if len(cols) >= 2:
                        fig_sc = px.scatter(numeric_df, x=cols[0], y=cols[1],
                                            color=labels.astype(str),
                                            title="Cluster Scatter Plot",
                                            color_discrete_sequence=px.colors.qualitative.Set2)
                        st.plotly_chart(fig_sc, use_container_width=True)

                with col2:
                    cluster_counts = pd.Series(labels).value_counts().sort_index()
                    fig_pie = px.pie(values=cluster_counts.values,
                                     names=[f"Cluster {i}" for i in cluster_counts.index],
                                     title="Cluster Distribution",
                                     color_discrete_sequence=px.colors.qualitative.Set2)
                    st.plotly_chart(fig_pie, use_container_width=True)

                if len(cols) >= 3:
                    fig_3d = px.scatter_3d(numeric_df, x=cols[0], y=cols[1], z=cols[2],
                                           color=labels.astype(str),
                                           title="3D Cluster View",
                                           color_discrete_sequence=px.colors.qualitative.Set2)
                    st.plotly_chart(fig_3d, use_container_width=True)

                csv = r["df_clustered"].to_csv(index=False).encode("utf-8")
                st.download_button("⬇️ Download Clustered Data", csv, "clustered_data.csv", "text/csv", use_container_width=True)
