"""
Data Service — centralised, cached data operations.
All heavy pandas work lives here so Streamlit only renders.

Usage:
    from services.data_service import DataService
    df = DataService.load(uploaded_file)
    info = DataService.info(df)
    df_clean = DataService.clean(df)
"""
import pandas as pd
import numpy as np
import streamlit as st
from typing import Optional


class DataService:

    # ── Loading ───────────────────────────────────────────────────────────────

    @staticmethod
    def load(file) -> Optional[pd.DataFrame]:
        """Load CSV / Excel / JSON from a Streamlit UploadedFile or BytesIO."""
        try:
            ext = getattr(file, "name", "file.csv").rsplit(".", 1)[-1].lower()
            if ext == "csv":
                return pd.read_csv(file)
            elif ext in ("xlsx", "xls"):
                return pd.read_excel(file)
            elif ext == "json":
                return pd.read_json(file)
            else:
                st.error(f"Unsupported format: {ext}")
                return None
        except Exception as e:
            st.error(f"Load error: {e}")
            return None

    # ── Info (cached per dataframe hash) ─────────────────────────────────────

    @staticmethod
    @st.cache_data(ttl=900, show_spinner=False)
    def info(df: pd.DataFrame) -> dict:
        """Return shape, dtypes, missing counts — cached 5 min."""
        return {
            "rows": len(df),
            "columns": len(df.columns),
            "column_names": list(df.columns),
            "dtypes": {c: str(t) for c, t in df.dtypes.items()},
            "missing_values": df.isnull().sum().to_dict(),
            "memory_mb": round(df.memory_usage(deep=True).sum() / 1024 / 1024, 2),
        }

    # ── Cleaning (cached per dataframe + options) ─────────────────────────────

    @staticmethod
    @st.cache_data(ttl=900, show_spinner=False)
    def clean(df: pd.DataFrame,
              remove_duplicates: bool = True,
              fill_missing: bool = True) -> pd.DataFrame:
        """Clean dataset — cached so repeated calls are instant."""
        out = df.copy()
        if remove_duplicates:
            out = out.drop_duplicates()
        if fill_missing:
            num_cols = out.select_dtypes(include=np.number).columns
            out[num_cols] = out[num_cols].fillna(out[num_cols].mean())
            cat_cols = out.select_dtypes(include="object").columns
            for col in cat_cols:
                mode = out[col].mode()
                out[col] = out[col].fillna(mode[0] if not mode.empty else "Unknown")
        return out

    # ── Column type detection (cached) ────────────────────────────────────────

    @staticmethod
    @st.cache_data(ttl=900, show_spinner=False)
    def column_types(df: pd.DataFrame) -> dict:
        """Categorise columns — cached."""
        result = {"numeric": [], "categorical": [], "datetime": [], "text": []}
        for col in df.columns:
            if pd.api.types.is_numeric_dtype(df[col]):
                result["numeric"].append(col)
            elif pd.api.types.is_datetime64_any_dtype(df[col]):
                result["datetime"].append(col)
            elif df[col].nunique() < len(df) * 0.5:
                result["categorical"].append(col)
            else:
                result["text"].append(col)
        return result

    # ── Safe tail — never send >1000 rows to the UI ───────────────────────────

    @staticmethod
    def tail(df: pd.DataFrame, n: int = 500) -> pd.DataFrame:
        """Return last n rows — keeps UI rendering fast."""
        return df.tail(n) if len(df) > n else df

    # ── Describe (cached) ─────────────────────────────────────────────────────

    @staticmethod
    @st.cache_data(ttl=900, show_spinner=False)
    def describe(df: pd.DataFrame) -> pd.DataFrame:
        """Numeric describe — cached."""
        return df.select_dtypes(include=np.number).describe().T.round(3)
