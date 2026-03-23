"""
LLM-driven AutoML — LLM selects the best model, then trains and evaluates it.
Mirrors Streamline Analyst's automated modeling pipeline.
"""
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.metrics import (
    accuracy_score, f1_score, roc_auc_score, confusion_matrix,
    r2_score, mean_squared_error, mean_absolute_error,
    silhouette_score, calinski_harabasz_score, davies_bouldin_score
)
from sklearn.preprocessing import LabelEncoder
import streamlit as st
from .llm_engine import select_model, identify_target_variable, recommend_cluster_count


MODEL_MAP = {
    # Classification
    "LogisticRegression": ("sklearn.linear_model", "LogisticRegression"),
    "RandomForest": ("sklearn.ensemble", "RandomForestClassifier"),
    "GradientBoosting": ("sklearn.ensemble", "GradientBoostingClassifier"),
    "SVM": ("sklearn.svm", "SVC"),
    "GaussianNB": ("sklearn.naive_bayes", "GaussianNB"),
    "AdaBoost": ("sklearn.ensemble", "AdaBoostClassifier"),
    # Regression
    "LinearRegression": ("sklearn.linear_model", "LinearRegression"),
    "Ridge": ("sklearn.linear_model", "Ridge"),
    "Lasso": ("sklearn.linear_model", "Lasso"),
    "RandomForestRegressor": ("sklearn.ensemble", "RandomForestRegressor"),
    "GradientBoostingRegressor": ("sklearn.ensemble", "GradientBoostingRegressor"),
    "SVR": ("sklearn.svm", "SVR"),
    # Clustering
    "KMeans": ("sklearn.cluster", "KMeans"),
    "DBSCAN": ("sklearn.cluster", "DBSCAN"),
    "GaussianMixture": ("sklearn.mixture", "GaussianMixture"),
    "AgglomerativeClustering": ("sklearn.cluster", "AgglomerativeClustering"),
}


def _import_model(name: str):
    if name in MODEL_MAP:
        module_path, class_name = MODEL_MAP[name]
    else:
        # Try to parse as module.ClassName
        parts = name.rsplit(".", 1)
        if len(parts) == 2:
            module_path, class_name = parts
        else:
            raise ValueError(f"Unknown model: {name}")
    import importlib
    module = importlib.import_module(module_path)
    return getattr(module, class_name)


def run_classification(df: pd.DataFrame, target_col: str = None, test_size: float = 0.2):
    """LLM selects best classifier, trains and evaluates it."""
    if target_col is None:
        target_col = identify_target_variable(df)

    df = df.copy().reset_index(drop=True)
    numeric_df = df.select_dtypes(include=[np.number])
    if target_col not in numeric_df.columns:
        le = LabelEncoder()
        df[target_col] = le.fit_transform(df[target_col].astype(str))
        numeric_df = df.select_dtypes(include=[np.number])

    X = numeric_df.drop(columns=[target_col], errors="ignore")
    y = numeric_df[target_col] if target_col in numeric_df.columns else df[target_col]
    X = X.fillna(X.median())

    target_info = f"binary={y.nunique()==2}, classes={y.nunique()}, balance={y.value_counts(normalize=True).to_dict()}"
    feature_info = f"{X.shape[1]} numeric features"

    model_name = select_model("classification", len(df), X.shape[1], target_info, feature_info)
    st.info(f"🤖 LLM selected model: **{model_name}**")

    ModelClass = _import_model(model_name)
    model = ModelClass(random_state=42) if "random_state" in ModelClass.__init__.__code__.co_varnames else ModelClass()

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=42)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    metrics = {
        "model": model_name,
        "accuracy": accuracy_score(y_test, y_pred),
        "f1": f1_score(y_test, y_pred, average="weighted", zero_division=0),
        "confusion_matrix": confusion_matrix(y_test, y_pred),
        "target_col": target_col,
        "feature_cols": list(X.columns),
        "model_obj": model,
        "X_test": X_test,
        "y_test": y_test,
        "y_pred": y_pred,
    }
    try:
        metrics["auc"] = roc_auc_score(y_test, model.predict_proba(X_test)[:, 1]) if y.nunique() == 2 else None
    except Exception:
        metrics["auc"] = None

    return metrics


def run_regression(df: pd.DataFrame, target_col: str = None, test_size: float = 0.2):
    """LLM selects best regressor, trains and evaluates it."""
    if target_col is None:
        target_col = identify_target_variable(df)

    df = df.copy().reset_index(drop=True)
    numeric_df = df.select_dtypes(include=[np.number]).fillna(0)
    if target_col not in numeric_df.columns:
        raise ValueError(f"Target '{target_col}' must be numeric for regression.")

    X = numeric_df.drop(columns=[target_col])
    y = numeric_df[target_col]

    target_info = f"continuous, range=[{y.min():.2f}, {y.max():.2f}], mean={y.mean():.2f}"
    feature_info = f"{X.shape[1]} numeric features"

    model_name = select_model("regression", len(df), X.shape[1], target_info, feature_info)
    # Ensure it's a regressor
    if model_name in {"LogisticRegression", "RandomForest", "GradientBoosting", "SVM", "GaussianNB", "AdaBoost"}:
        model_name = "RandomForestRegressor"
    st.info(f"🤖 LLM selected model: **{model_name}**")

    ModelClass = _import_model(model_name)
    model = ModelClass(random_state=42) if "random_state" in ModelClass.__init__.__code__.co_varnames else ModelClass()

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=test_size, random_state=42)
    model.fit(X_train, y_train)
    y_pred = model.predict(X_test)

    return {
        "model": model_name,
        "r2": r2_score(y_test, y_pred),
        "rmse": np.sqrt(mean_squared_error(y_test, y_pred)),
        "mae": mean_absolute_error(y_test, y_pred),
        "mse": mean_squared_error(y_test, y_pred),
        "target_col": target_col,
        "feature_cols": list(X.columns),
        "model_obj": model,
        "X_test": X_test,
        "y_test": y_test,
        "y_pred": y_pred,
    }


def run_clustering(df: pd.DataFrame, k: int = None):
    """LLM recommends cluster count, then clusters the data."""
    numeric_df = df.select_dtypes(include=[np.number]).fillna(0)

    if k is None:
        # Compute elbow + silhouette for k=2..8, let LLM decide
        from sklearn.cluster import KMeans
        sil_scores, inertia = {}, {}
        max_k = min(9, len(numeric_df) - 1)
        for ki in range(2, max_k):
            km = KMeans(n_clusters=ki, random_state=42, n_init=10)
            labels_tmp = km.fit_predict(numeric_df)
            inertia[ki] = km.inertia_
            try:
                sil_scores[ki] = silhouette_score(numeric_df, labels_tmp)
            except Exception:
                sil_scores[ki] = 0
        k = recommend_cluster_count(sil_scores, inertia)
        # Clamp k to valid range
        k = max(2, min(k, max_k - 1))
        st.info(f"🤖 LLM recommended **k={k}** clusters (Elbow + Silhouette analysis)")

    from sklearn.cluster import KMeans
    model = KMeans(n_clusters=k, random_state=42, n_init=10)
    labels = model.fit_predict(numeric_df)

    # Build result df — reset index to avoid length mismatch
    df_result = df.copy().reset_index(drop=True)
    numeric_df = numeric_df.reset_index(drop=True)
    df_result["Cluster"] = labels

    metrics = {
        "k": k,
        "labels": labels,
        "df_clustered": df_result,
        "silhouette": silhouette_score(numeric_df, labels),
        "calinski": calinski_harabasz_score(numeric_df, labels),
        "davies_bouldin": davies_bouldin_score(numeric_df, labels),
        "numeric_df": numeric_df,
    }
    return metrics
