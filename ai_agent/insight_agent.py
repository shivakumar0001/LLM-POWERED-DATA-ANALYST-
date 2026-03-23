import pandas as pd
import streamlit as st
from .prompt_templates import insight_prompt
from .pandas_agent import _get_client, _call_with_fallback


def generate_insight(df) -> str:
    """Insight agent - generates business insights from data."""
    summary = get_data_summary(df)
    try:
        prompt = insight_prompt(summary)
        client = _get_client()
        content, _ = _call_with_fallback(client, [
            {"role": "system", "content": "You are a business analyst expert. Be concise and actionable."},
            {"role": "user", "content": prompt},
        ], max_tokens=600)
        return content
    except Exception as e:
        return f"Error generating insights: {str(e)}"


def get_data_summary(df) -> str:
    """Get statistical summary of dataframe."""
    lines = [
        f"Dataset: {df.shape[0]} rows x {df.shape[1]} columns",
        f"Columns: {list(df.columns)}",
        f"\nNumeric summary:\n{df.describe().to_string()}",
    ]
    return "\n".join(lines)
