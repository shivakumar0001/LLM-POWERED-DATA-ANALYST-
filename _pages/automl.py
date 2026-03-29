"""
AutoML Page - Full ML suite: Classification, Regression, Clustering, Anomaly Detection
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

# ── CSS injected every render (Streamlit re-renders DOM on each rerun) ────────
st.markdown("""<style>
.model-card{background:rgba(255,255,255,0.05);backdrop-filter:blur(20px);padding:1.2rem;border-radius:10px;
    border:1px solid rgba(255,255,255,0.1);margin-bottom:1rem;border-left:4px solid #6366f1}
.metric-pill{display:inline-block;background:linear-gradient(135deg,#6366f1,#8b5cf6);
    color:white;padding:.3rem .8rem;border-radius:20px;font-size:.85rem;font-weight:600;margin:.2rem}
</style>""", unsafe_allow_html=True)

# ── Lazy sklearn imports — only loaded when actually needed ───────────────────
def _sklearn():
    from sklearn.model_selection import train_test_split
    from sklearn.preprocessing import LabelEncoder, StandardScaler
    from sklearn.metrics import (
        accuracy_score, classification_report, confusion_matrix,
        roc_curve, auc, mean_squared_error, mean_absolute_error, r2_score,
        silhouette_score, davies_bouldin_score
    )
    from sklearn.linear_model import LogisticRegression, LinearRegression, Ridge, Lasso
    from sklearn.ensemble import (
        RandomForestClassifier, RandomForestRegressor,
        GradientBoostingClassifier, GradientBoostingRegressor, IsolationForest
    )
    from sklearn.svm import SVC, SVR
    from sklearn.naive_bayes import GaussianNB
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.cluster import KMeans, DBSCAN, AgglomerativeClustering
    from sklearn.mixture import GaussianMixture
    import types
    ns = types.SimpleNamespace()
    ns.train_test_split = train_test_split
    ns.LabelEncoder = LabelEncoder; ns.StandardScaler = StandardScaler
    ns.accuracy_score = accuracy_score; ns.classification_report = classification_report
    ns.confusion_matrix = confusion_matrix; ns.roc_curve = roc_curve; ns.auc = auc
    ns.mean_squared_error = mean_squared_error; ns.mean_absolute_error = mean_absolute_error
    ns.r2_score = r2_score; ns.silhouette_score = silhouette_score
    ns.davies_bouldin_score = davies_bouldin_score; ns.davies_bouldin_score = davies_bouldin_score
    ns.LogisticRegression = LogisticRegression; ns.LinearRegression = LinearRegression
    ns.Ridge = Ridge; ns.Lasso = Lasso
    ns.RandomForestClassifier = RandomForestClassifier; ns.RandomForestRegressor = RandomForestRegressor
    ns.GradientBoostingClassifier = GradientBoostingClassifier
    ns.GradientBoostingRegressor = GradientBoostingRegressor
    ns.IsolationForest = IsolationForest
    ns.SVC = SVC; ns.SVR = SVR; ns.GaussianNB = GaussianNB
    ns.KNeighborsClassifier = KNeighborsClassifier
    ns.KMeans = KMeans; ns.DBSCAN = DBSCAN
    ns.AgglomerativeClustering = AgglomerativeClustering
    ns.GaussianMixture = GaussianMixture
    return ns

st.markdown("""
<div style='text-align:center;padding:1rem 0'>
  <h1 style='background:linear-gradient(90deg,#6366f1,#8b5cf6,#a855f7);
      -webkit-background-clip:text;-webkit-text-fill-color:transparent;font-size:2.5rem'>
    🔮 AutoML Studio
  </h1>
  <p style='color:rgba(241,245,249,0.5)'>Automated Machine Learning — Classification, Regression &amp; Clustering</p>
</div>""", unsafe_allow_html=True)

# ── helpers ────────────────────────────────────────────────────────────────────
def encode_features(X):
    X = X.copy()
    sk = _sklearn()
    for col in X.select_dtypes(include=["object"]).columns:
        X[col] = sk.LabelEncoder().fit_transform(X[col].astype(str))
    return X

def plot_confusion(cm, labels):
    fig = px.imshow(cm, text_auto=True, color_continuous_scale="Blues",
                    x=labels, y=labels, labels=dict(x="Predicted", y="Actual"),
                    title="Confusion Matrix")
    fig.update_layout(template="plotly_dark", height=400)
    return fig

def plot_feature_importance(model, feature_names, title="Feature Importance"):
    if hasattr(model, "feature_importances_"):
        imp = pd.Series(model.feature_importances_, index=feature_names).sort_values(ascending=True)
    elif hasattr(model, "coef_"):
        coef = model.coef_.flatten() if model.coef_.ndim > 1 else model.coef_
        imp = pd.Series(np.abs(coef), index=feature_names).sort_values(ascending=True)
    else:
        return None
    fig = px.bar(x=imp.values, y=imp.index, orientation="h", title=title,
                 color=imp.values, color_continuous_scale="Viridis")
    fig.update_layout(template="plotly_dark", height=400)
    return fig

# ── guard: no dataset ─────────────────────────────────────────────────────────
if st.session_state.get("df") is None:
    st.warning("⚠️ Please upload a dataset first from the main app!")
else:
    df = st.session_state.df  # use view — training blocks make their own copies
    numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
    cat_cols     = df.select_dtypes(include=["object"]).columns.tolist()
    all_cols     = df.columns.tolist()

    tab1, tab2, tab3, tab4 = st.tabs([
        "🎯 Classification", "📈 Regression", "🔵 Clustering", "🔍 Anomaly Detection"
    ])

    # ── Tab 1: Classification ─────────────────────────────────────────────────
    with tab1:
        st.markdown("### 🎯 Classification")
        if not all_cols:
            st.warning("No columns available.")
        else:
            c1, c2 = st.columns(2)
            target_cls = c1.selectbox("Target column (label)", all_cols, key="cls_target")
            cls_model_name = c2.selectbox("Model", [
                "Logistic Regression", "Random Forest", "Gradient Boosting",
                "Support Vector Machine", "Gaussian Naive Bayes", "K-Nearest Neighbors"
            ], key="cls_model")
            feature_cols_cls = st.multiselect(
                "Feature columns (leave empty = all except target)",
                [c for c in all_cols if c != target_cls], key="cls_features"
            )
            test_size = st.slider("Test split %", 10, 40, 20, key="cls_split")

            if st.button("🚀 Train Classifier", use_container_width=True):
                with st.spinner("Training..."):
                    try:
                        sk = _sklearn()
                        feat_cols = feature_cols_cls or [c for c in all_cols if c != target_cls]
                        X = encode_features(df[feat_cols].fillna(0))
                        le = sk.LabelEncoder()
                        y = le.fit_transform(df[target_cls].astype(str))
                        unique_classes, class_counts = np.unique(y, return_counts=True)
                        min_count = class_counts.min()
                        n_classes = len(unique_classes)
                        if n_classes < 2:
                            st.error("❌ Target column needs at least 2 unique classes for classification.")
                        elif min_count < 2:
                            st.error(f"❌ Some classes have only 1 sample. Need at least 2 per class.")
                        else:
                            X_tr, X_te, y_tr, y_te = sk.train_test_split(
                                X, y, test_size=test_size/100, random_state=42,
                                stratify=y if min_count >= 2 else None
                            )
                            models_cls = {
                                "Logistic Regression": sk.LogisticRegression(max_iter=1000),
                                "Random Forest": sk.RandomForestClassifier(n_estimators=100, random_state=42),
                                "Gradient Boosting": sk.GradientBoostingClassifier(random_state=42),
                                "Support Vector Machine": sk.SVC(probability=True, random_state=42),
                                "Gaussian Naive Bayes": sk.GaussianNB(),
                                "K-Nearest Neighbors": sk.KNeighborsClassifier(),
                            }
                            scaler = sk.StandardScaler()
                            X_tr_s = scaler.fit_transform(X_tr)
                            X_te_s = scaler.transform(X_te)
                            model = models_cls[cls_model_name]
                            model.fit(X_tr_s, y_tr)
                            y_pred = model.predict(X_te_s)
                            acc = sk.accuracy_score(y_te, y_pred)
                            cm  = sk.confusion_matrix(y_te, y_pred)
                            labels = le.classes_.tolist()
                            st.success(f"✅ {cls_model_name} trained!")
                            m1, m2, m3 = st.columns(3)
                            m1.metric("Accuracy", f"{acc:.4f}")
                            m2.metric("Train Samples", len(X_tr))
                            m3.metric("Test Samples", len(X_te))
                            c1, c2 = st.columns(2)
                            with c1:
                                st.plotly_chart(plot_confusion(cm, labels), use_container_width=True)
                            with c2:
                                fi = plot_feature_importance(model, feat_cols, f"{cls_model_name} - Feature Importance")
                                if fi: st.plotly_chart(fi, use_container_width=True)
                                else: st.info("Feature importance not available for this model.")
                            if len(labels) == 2 and hasattr(model, "predict_proba"):
                                proba = model.predict_proba(X_te_s)[:, 1]
                                fpr, tpr, _ = sk.roc_curve(y_te, proba)
                                roc_auc = sk.auc(fpr, tpr)
                                fig_roc = go.Figure()
                                fig_roc.add_trace(go.Scatter(x=fpr, y=tpr, name=f"AUC={roc_auc:.3f}", line=dict(color="#6366f1", width=2)))
                                fig_roc.add_trace(go.Scatter(x=[0,1], y=[0,1], name="Random", line=dict(dash="dash", color="gray")))
                                fig_roc.update_layout(title="ROC Curve", xaxis_title="FPR", yaxis_title="TPR", template="plotly_dark", height=400)
                                st.plotly_chart(fig_roc, use_container_width=True)
                            with st.expander("📋 Classification Report"):
                                report = sk.classification_report(y_te, y_pred, target_names=labels, output_dict=True)
                                st.dataframe(pd.DataFrame(report).transpose(), use_container_width=True)
                    except Exception as e:
                        st.error(f"❌ Error: {e}")

    # ── Tab 2: Regression ─────────────────────────────────────────────────────
    with tab2:
        st.markdown("### 📈 Regression")
        if not numeric_cols:
            st.warning("No numeric columns available.")
        else:
            c1, c2 = st.columns(2)
            target_reg = c1.selectbox("Target column (numeric)", numeric_cols, key="reg_target")
            reg_model_name = c2.selectbox("Model", [
                "Linear Regression", "Ridge Regression", "Lasso Regression",
                "Random Forest", "Gradient Boosting", "Support Vector Regression"
            ], key="reg_model")
            feature_cols_reg = st.multiselect(
                "Feature columns (leave empty = all numeric except target)",
                [c for c in all_cols if c != target_reg], key="reg_features"
            )
            test_size_reg = st.slider("Test split %", 10, 40, 20, key="reg_split")

            if st.button("🚀 Train Regressor", use_container_width=True):
                with st.spinner("Training..."):
                    try:
                        sk = _sklearn()
                        feat_cols = feature_cols_reg or [c for c in numeric_cols if c != target_reg]
                        if not feat_cols:
                            st.error("No feature columns available.")
                        else:
                            X = encode_features(df[feat_cols].fillna(0))
                            y = pd.to_numeric(df[target_reg], errors="coerce").fillna(0)
                            X_tr, X_te, y_tr, y_te = sk.train_test_split(X, y, test_size=test_size_reg/100, random_state=42)
                            models_reg = {
                                "Linear Regression": sk.LinearRegression(),
                                "Ridge Regression": sk.Ridge(),
                                "Lasso Regression": sk.Lasso(),
                                "Random Forest": sk.RandomForestRegressor(n_estimators=100, random_state=42),
                                "Gradient Boosting": sk.GradientBoostingRegressor(random_state=42),
                                "Support Vector Regression": sk.SVR(),
                            }
                            scaler = sk.StandardScaler()
                            X_tr_s = scaler.fit_transform(X_tr); X_te_s = scaler.transform(X_te)
                            model = models_reg[reg_model_name]
                            model.fit(X_tr_s, y_tr)
                            y_pred = model.predict(X_te_s)
                            rmse = np.sqrt(sk.mean_squared_error(y_te, y_pred))
                            mae  = sk.mean_absolute_error(y_te, y_pred)
                            r2   = sk.r2_score(y_te, y_pred)
                            st.success(f"✅ {reg_model_name} trained!")
                            m1,m2,m3,m4 = st.columns(4)
                            m1.metric("R²", f"{r2:.4f}"); m2.metric("RMSE", f"{rmse:.4f}")
                            m3.metric("MAE", f"{mae:.4f}"); m4.metric("MSE", f"{rmse**2:.4f}")
                            c1, c2 = st.columns(2)
                            with c1:
                                fig = px.scatter(x=y_te, y=y_pred, labels={"x":"Actual","y":"Predicted"},
                                                 title="Predicted vs Actual", color_discrete_sequence=["#6366f1"])
                                min_v = min(float(y_te.min()), float(y_pred.min()))
                                max_v = max(float(y_te.max()), float(y_pred.max()))
                                fig.add_trace(go.Scatter(x=[min_v,max_v], y=[min_v,max_v], mode="lines",
                                                         name="Perfect fit", line=dict(dash="dash", color="red")))
                                fig.update_layout(template="plotly_dark", height=400)
                                st.plotly_chart(fig, use_container_width=True)
                            with c2:
                                residuals = np.array(y_te) - y_pred
                                fig = px.scatter(x=y_pred, y=residuals, labels={"x":"Predicted","y":"Residual"},
                                                 title="Residual Plot", color_discrete_sequence=["#f093fb"])
                                fig.add_hline(y=0, line_dash="dash", line_color="red")
                                fig.update_layout(template="plotly_dark", height=400)
                                st.plotly_chart(fig, use_container_width=True)
                            fi = plot_feature_importance(model, feat_cols, f"{reg_model_name} - Feature Importance")
                            if fi: st.plotly_chart(fi, use_container_width=True)
                    except Exception as e:
                        st.error(f"❌ Error: {e}")

    # ── Tab 3: Clustering ─────────────────────────────────────────────────────
    with tab3:
        st.markdown("### 🔵 Clustering")
        if not numeric_cols:
            st.warning("No numeric columns available.")
        else:
            c1, c2 = st.columns(2)
            cluster_model_name = c1.selectbox("Algorithm", [
                "K-Means", "DBSCAN", "Agglomerative", "Gaussian Mixture"
            ], key="clust_model")
            with c2:
                if cluster_model_name == "DBSCAN":
                    eps         = st.slider("Epsilon (eps)", 0.1, 5.0, 0.5, step=0.1, key="dbscan_eps")
                    min_samples = st.slider("Min samples", 2, 20, 5, key="dbscan_min")
                    n_clusters  = None
                else:
                    n_clusters = st.slider("Clusters / Components", 2, 10, 3, key="n_clusters")
                    eps = min_samples = None

            feature_cols_clust = st.multiselect(
                "Feature columns (leave empty = all numeric)", numeric_cols, key="clust_features"
            )

            if st.button("🚀 Run Clustering", use_container_width=True):
                with st.spinner("Clustering..."):
                    try:
                        sk = _sklearn()
                        feat_cols = feature_cols_clust or numeric_cols
                        if len(feat_cols) < 2:
                            st.error("Need at least 2 numeric feature columns.")
                        else:
                            X = df[feat_cols].fillna(0).reset_index(drop=True)
                            scaler = sk.StandardScaler()
                            X_scaled = scaler.fit_transform(X)
                            if cluster_model_name == "K-Means":
                                model = sk.KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
                            elif cluster_model_name == "DBSCAN":
                                model = sk.DBSCAN(eps=eps, min_samples=min_samples)
                            elif cluster_model_name == "Agglomerative":
                                model = sk.AgglomerativeClustering(n_clusters=n_clusters)
                            else:
                                model = sk.GaussianMixture(n_components=n_clusters, random_state=42)
                            labels_c = model.fit_predict(X_scaled)
                            df_clust = X.copy(); df_clust["Cluster"] = labels_c.astype(str)
                            n_unique = len(set(labels_c)) - (1 if -1 in labels_c else 0)
                            st.success(f"✅ Found {n_unique} clusters!")
                            m1, m2 = st.columns(2)
                            m1.metric("Clusters Found", n_unique); m2.metric("Total Points", len(labels_c))
                            if n_unique > 1:
                                try:
                                    sil = sk.silhouette_score(X_scaled, labels_c)
                                    db  = sk.davies_bouldin_score(X_scaled, labels_c)
                                    m3, m4 = st.columns(2)
                                    m3.metric("Silhouette Score", f"{sil:.4f}"); m4.metric("Davies-Bouldin", f"{db:.4f}")
                                except Exception: pass
                            c1, c2 = st.columns(2)
                            with c1:
                                fig = px.scatter(df_clust, x=feat_cols[0], y=feat_cols[1], color="Cluster",
                                                 title="Cluster Scatter", color_discrete_sequence=px.colors.qualitative.Set2)
                                fig.update_layout(template="plotly_dark", height=400)
                                st.plotly_chart(fig, use_container_width=True)
                            with c2:
                                cc = pd.Series(labels_c.astype(str)).value_counts().reset_index()
                                cc.columns = ["Cluster","Count"]
                                fig = px.pie(cc, names="Cluster", values="Count", title="Cluster Distribution",
                                             color_discrete_sequence=px.colors.qualitative.Set2)
                                fig.update_layout(template="plotly_dark", height=400)
                                st.plotly_chart(fig, use_container_width=True)
                            corr = df[feat_cols].corr()
                            fig = px.imshow(corr, color_continuous_scale="RdBu", title="Feature Correlation Matrix", text_auto=".2f")
                            fig.update_layout(template="plotly_dark", height=450)
                            st.plotly_chart(fig, use_container_width=True)
                            with st.expander("📋 Cluster Summary"):
                                tmp = X.copy(); tmp["Cluster"] = labels_c
                                st.dataframe(tmp.groupby("Cluster")[feat_cols].mean().round(3), use_container_width=True)
                    except Exception as e:
                        st.error(f"❌ Error: {e}")

    # ── Tab 4: Anomaly Detection ──────────────────────────────────────────────
    with tab4:
        st.markdown("### 🔍 Anomaly Detection")
        st.info("Uses Isolation Forest to detect unusual patterns and outliers in your data.")
        if not numeric_cols:
            st.warning("No numeric columns available.")
        else:
            contamination  = st.slider("Expected anomaly rate", 0.01, 0.3, 0.1, step=0.01)
            feat_cols_anom = st.multiselect(
                "Feature columns (leave empty = all numeric)", numeric_cols, key="anom_features"
            )
            if st.button("🚀 Detect Anomalies", use_container_width=True):
                with st.spinner("Analyzing..."):
                    try:
                        sk = _sklearn()
                        feat_cols = feat_cols_anom or numeric_cols
                        X = df[feat_cols].fillna(0)
                        model = sk.IsolationForest(contamination=contamination, random_state=42)
                        preds  = model.fit_predict(X)
                        scores = model.decision_function(X)
                        df_out = df.copy()
                        df_out["Is_Anomaly"]   = preds == -1
                        df_out["Anomaly_Score"] = scores
                        n_anom   = int(df_out["Is_Anomaly"].sum())
                        n_normal = len(df_out) - n_anom
                        m1, m2, m3 = st.columns(3)
                        m1.metric("Total Records", len(df_out))
                        m2.metric("Normal", n_normal)
                        m3.metric("Anomalies", n_anom)
                        if len(feat_cols) >= 2:
                            fig = px.scatter(df_out, x=feat_cols[0], y=feat_cols[1],
                                             color="Is_Anomaly",
                                             color_discrete_map={True: "#ef4444", False: "#6366f1"},
                                             title="Anomaly Scatter Plot")
                            fig.update_layout(template="plotly_dark", height=450)
                            st.plotly_chart(fig, use_container_width=True)
                        fig = px.histogram(df_out, x="Anomaly_Score", color="Is_Anomaly",
                                           color_discrete_map={True: "#ef4444", False: "#6366f1"},
                                           title="Anomaly Score Distribution")
                        fig.update_layout(template="plotly_dark", height=350)
                        st.plotly_chart(fig, use_container_width=True)
                        if n_anom > 0:
                            with st.expander(f"📋 View {n_anom} Anomalous Records"):
                                st.dataframe(
                                    df_out[df_out["Is_Anomaly"]].drop(
                                        columns=["Is_Anomaly", "Anomaly_Score"], errors="ignore"
                                    ), use_container_width=True
                                )
                        st.success("✅ Anomaly detection complete!")
                    except Exception as e:
                        st.error(f"❌ Error: {e}")

st.markdown("---")
st.markdown(
    "<div style='text-align:center;color:rgba(241,245,249,0.3)'>🔮 AutoML Studio | AI Data Analyst Platform</div>",
    unsafe_allow_html=True
)
