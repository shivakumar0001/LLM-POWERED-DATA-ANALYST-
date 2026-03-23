"""
Smart data cleaner — LLM decides the strategy for each column.
Mirrors Streamline Analyst's automated preprocessing pipeline.
"""
import pandas as pd
import numpy as np
import streamlit as st
from .llm_engine import recommend_null_strategy, recommend_encoding


def smart_clean(df: pd.DataFrame, show_progress: bool = True):
    """
    LLM-driven cleaning pipeline:
    1. Drop duplicates
    2. LLM recommends null strategy per column
    3. LLM recommends encoding for categoricals
    Returns (cleaned_df, report_dict)
    """
    df = df.copy()
    report = {"null_strategies": {}, "encodings": {}, "dropped_cols": [], "duplicates_removed": 0}

    # Step 1: Remove duplicates
    before = len(df)
    df = df.drop_duplicates()
    report["duplicates_removed"] = before - len(df)

    # Step 2: LLM-driven null handling
    null_cols = [c for c in df.columns if df[c].isnull().any()]
    if null_cols and show_progress:
        st.info(f"🤖 LLM analyzing {len(null_cols)} columns with nulls...")

    for col in null_cols:
        null_pct = df[col].isnull().mean() * 100
        sample_vals = df[col].dropna().head(5).tolist()
        dtype = str(df[col].dtype)

        try:
            strategy = recommend_null_strategy(col, dtype, null_pct, sample_vals)
        except Exception:
            strategy = "median" if df[col].dtype in [np.float64, np.int64] else "mode"

        report["null_strategies"][col] = strategy

        if strategy == "drop":
            df = df.drop(columns=[col])
            report["dropped_cols"].append(col)
        elif strategy == "mean" and pd.api.types.is_numeric_dtype(df[col]):
            df[col] = df[col].fillna(df[col].mean())
        elif strategy == "median" and pd.api.types.is_numeric_dtype(df[col]):
            df[col] = df[col].fillna(df[col].median())
        elif strategy == "mode":
            df[col] = df[col].fillna(df[col].mode()[0] if not df[col].mode().empty else "Unknown")
        elif strategy == "interpolate" and pd.api.types.is_numeric_dtype(df[col]):
            df[col] = df[col].interpolate(method="linear").bfill().ffill()
        elif strategy == "new_category":
            df[col] = df[col].fillna("Unknown")
        else:
            # Fallback
            if pd.api.types.is_numeric_dtype(df[col]):
                df[col] = df[col].fillna(df[col].median())
            else:
                df[col] = df[col].fillna("Unknown")

    # Step 3: LLM-driven encoding for object columns
    cat_cols = [c for c in df.columns if df[c].dtype == object]
    if cat_cols and show_progress:
        st.info(f"🤖 LLM recommending encoding for {len(cat_cols)} categorical columns...")

    for col in cat_cols:
        unique_count = df[col].nunique()
        sample_vals = df[col].dropna().unique()[:5].tolist()

        try:
            encoding = recommend_encoding(col, unique_count, sample_vals)
        except Exception:
            encoding = "onehot" if unique_count < 15 else "label"

        report["encodings"][col] = encoding

        if encoding == "onehot" and unique_count <= 20:
            dummies = pd.get_dummies(df[col], prefix=col, drop_first=True)
            df = pd.concat([df.drop(columns=[col]), dummies], axis=1)
        elif encoding == "integer_mapping":
            mapping = {v: i for i, v in enumerate(df[col].unique())}
            df[col] = df[col].map(mapping)
        else:  # label
            from sklearn.preprocessing import LabelEncoder
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col].astype(str))

    return df, report
