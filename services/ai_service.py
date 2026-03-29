"""
AI Service — cached wrappers around all AI agent calls.

Every function here is decorated with @st.cache_data so identical
inputs return instantly without hitting the LLM or running heavy pandas.

Usage:
    from services.ai_service import AIService
    task = AIService.decide_task(question)
    result, code, status = AIService.analyze(question, df)
    insights = AIService.insights(df)
"""
import hashlib
import pandas as pd
import streamlit as st


def _df_hash(df: pd.DataFrame) -> str:
    """Stable hash of a dataframe for use as cache key."""
    try:
        return hashlib.md5(
            pd.util.hash_pandas_object(df, index=True).values.tobytes()
        ).hexdigest()[:16]
    except Exception:
        return str(len(df)) + str(list(df.columns))


class AIService:

    # ── Task routing (pure Python — no cache needed, it's instant) ────────────

    @staticmethod
    def decide_task(question: str) -> str:
        from ai_agent.controller_agent import decide_task
        return decide_task(question)

    # ── Data analysis — cached per (question, df_hash) ────────────────────────

    @staticmethod
    @st.cache_data(ttl=600, show_spinner=False)
    def analyze(question: str, df: pd.DataFrame):
        """Run data agent — cached 10 min per unique (question, df)."""
        from ai_agent.data_agent import analyze_data
        return analyze_data(question, df)

    # ── Insights — cached per df_hash (expensive LLM call) ───────────────────

    @staticmethod
    @st.cache_data(ttl=900, show_spinner=False)
    def insights(df: pd.DataFrame) -> str:
        """Generate insights — cached 15 min."""
        from ai_agent.insight_agent import generate_insight
        return generate_insight(df)

    # ── Anomaly detection — cached per df_hash ────────────────────────────────

    @staticmethod
    @st.cache_data(ttl=600, show_spinner=False)
    def anomalies(df: pd.DataFrame) -> pd.DataFrame:
        """Detect anomalies — cached 10 min."""
        from ai_agent.ml_agent import detect_anomalies
        return detect_anomalies(df)

    # ── Visualization — NOT cached (depends on result shape) ─────────────────

    @staticmethod
    def visualize(result):
        """Create chart from analysis result — lightweight, no cache needed."""
        from ai_agent.visualization_agent import create_visualization
        return create_visualization(result)

    # ── Chart factory overview — cached per df_hash ───────────────────────────

    @staticmethod
    @st.cache_data(ttl=900, show_spinner=False)
    def auto_charts(df: pd.DataFrame, max_charts: int = 6, template: str = "plotly",
                    palette: str = "Indigo") -> list:
        """Auto-generate overview charts — cached 15 min."""
        from dashboards.chart_factory import ChartFactory
        factory = ChartFactory(template=template, palette=palette)
        return factory.auto_overview(df, max_charts=max_charts)
