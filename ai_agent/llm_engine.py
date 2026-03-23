"""
LLM Engine — central module for all LLM calls.
Mirrors Streamline Analyst: every data decision is made by the LLM.
"""
import os
import streamlit as st
from openai import OpenAI
from dotenv import load_dotenv
from .model_resolver import resolve_model


def get_client() -> OpenAI:
    """Get OpenAI client with freshest API key."""
    api_key = st.session_state.get("openai_api_key", "")
    if not api_key or api_key == "your_openai_api_key_here":
        load_dotenv(override=True)
        api_key = os.getenv("OPENAI_API_KEY", "")
    if not api_key or api_key == "your_openai_api_key_here":
        raise ValueError("No OpenAI API key. Please set it in ⚙️ Settings.")
    return OpenAI(api_key=api_key)


def llm_call(system_msg: str, user_msg: str, max_tokens: int = 300, temperature: float = 0.1) -> str:
    """Single LLM call — returns text response."""
    client = get_client()
    model = resolve_model(client)
    try:
        resp = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": system_msg},
                {"role": "user", "content": user_msg},
            ],
            temperature=temperature,
            max_tokens=max_tokens,
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        err = str(e)
        if "429" in err or "quota" in err.lower():
            raise Exception("OpenAI quota exceeded. Add credits at platform.openai.com/settings/billing")
        raise


def identify_target_variable(df) -> str:
    """LLM identifies the most likely target variable."""
    from .prompt_templates import target_variable_prompt
    dtypes = "\n".join(f"  {c}: {t}" for c, t in df.dtypes.items())
    sample = df.head(3).to_string()
    prompt = target_variable_prompt(list(df.columns), dtypes, sample)
    result = llm_call(
        "You are a data scientist. Return ONLY the column name, nothing else.",
        prompt, max_tokens=30
    )
    # Validate it's an actual column
    result = result.strip().strip('"').strip("'")
    if result in df.columns:
        return str(result)
    # Fallback: pick last column
    return str(df.columns[-1])


def recommend_null_strategy(column_name: str, dtype, null_pct: float, sample_values) -> str:
    """LLM recommends null handling strategy for a column."""
    from .prompt_templates import null_handling_prompt
    prompt = null_handling_prompt(column_name, dtype, null_pct, sample_values)
    result = llm_call(
        "Return ONLY one strategy word: mean, median, mode, interpolate, new_category, or drop.",
        prompt, max_tokens=10
    )
    valid = {"mean", "median", "mode", "interpolate", "new_category", "drop"}
    result = result.strip().lower()
    return result if result in valid else "median"


def recommend_encoding(column_name: str, unique_count: int, sample_values) -> str:
    """LLM recommends encoding strategy for a categorical column."""
    from .prompt_templates import encoding_prompt
    prompt = encoding_prompt(column_name, unique_count, sample_values)
    result = llm_call(
        "Return ONLY one word: onehot, label, or integer_mapping.",
        prompt, max_tokens=10
    )
    valid = {"onehot", "label", "integer_mapping"}
    result = result.strip().lower()
    return result if result in valid else "label"


def select_model(task_type: str, n_rows: int, n_features: int, target_info: str, feature_info: str) -> str:
    """LLM selects the best ML model for the task."""
    from .prompt_templates import model_selection_prompt
    prompt = model_selection_prompt(task_type, n_rows, n_features, target_info, feature_info)
    result = llm_call(
        "Return ONLY the exact sklearn model class name, nothing else.",
        prompt, max_tokens=30
    )
    return result.strip()


def recommend_cluster_count(silhouette_scores: dict, inertia_values: dict) -> int:
    """LLM recommends optimal cluster count from elbow + silhouette data."""
    from .prompt_templates import cluster_count_prompt
    prompt = cluster_count_prompt(silhouette_scores, inertia_values)
    result = llm_call(
        "Return ONLY a single integer.",
        prompt, max_tokens=5
    )
    try:
        return int(result.strip())
    except Exception:
        return 3


def select_chart_type(columns: list, dtypes: dict, question: str = "") -> str:
    """LLM selects best chart type for result data."""
    from .prompt_templates import chart_selection_prompt
    prompt = chart_selection_prompt(columns, dtypes, question)
    result = llm_call(
        "Return ONLY one chart type: bar, line, scatter, pie, heatmap, histogram, or box.",
        prompt, max_tokens=10
    )
    valid = {"bar", "line", "scatter", "pie", "heatmap", "histogram", "box"}
    result = result.strip().lower()
    return result if result in valid else "bar"


def generate_data_summary(df) -> str:
    """LLM generates a natural language summary of the dataset."""
    from .prompt_templates import data_summary_prompt
    info_lines = [
        f"Shape: {df.shape[0]} rows x {df.shape[1]} columns",
        f"Columns: {list(df.columns)}",
        f"Dtypes:\n{df.dtypes.to_string()}",
        f"Null counts:\n{df.isnull().sum().to_string()}",
        f"Numeric summary:\n{df.describe().to_string()}",
    ]
    prompt = data_summary_prompt("\n".join(info_lines))
    return llm_call(
        "You are a data analyst. Write a concise, insightful dataset summary.",
        prompt, max_tokens=300, temperature=0.3
    )


def answer_question(question: str, df) -> str:
    """Generate pandas code to answer a natural language question."""
    from .prompt_templates import pandas_prompt
    columns = list(df.columns)
    dtypes = {col: str(df[col].dtype) for col in columns}
    dtype_info = ", ".join(f"{c}({t})" for c, t in dtypes.items())
    sample = df.head(3).to_string()

    system_msg = (
        "You are a Python data analyst. The dataframe is named 'df'. "
        f"Columns and types: {dtype_info}. "
        "Return ONLY executable Python code. "
        "Assign the final answer to a variable named 'result'. "
        "No explanations, no markdown fences."
    )

    code = llm_call(system_msg, pandas_prompt(question, columns, sample), max_tokens=600)

    # Strip markdown fences
    for fence in ["```python", "```"]:
        if code.startswith(fence):
            code = code[len(fence):]
    if code.endswith("```"):
        code = code[:-3]
    return code.strip()
