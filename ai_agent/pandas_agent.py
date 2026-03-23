"""
Pandas agent — uses llm_engine for all OpenAI calls.
"""
import streamlit as st
from .llm_engine import get_client, answer_question, llm_call
from .model_resolver import resolve_model


# Keep _get_client and _call_with_fallback for backward compat (insight_agent uses them)
def _get_client():
    return get_client()


def _call_with_fallback(client, messages, max_tokens=500):
    model = resolve_model(client)
    resp = client.chat.completions.create(
        model=model, messages=messages, temperature=0.1, max_tokens=max_tokens
    )
    return resp.choices[0].message.content.strip(), model


def generate_pandas_code(question: str, df) -> str:
    """Generate Pandas code using the best available OpenAI model."""
    try:
        return answer_question(question, df)
    except Exception as e:
        err = str(e)
        if "quota" in err.lower() or "429" in err:
            return "# ERROR: OpenAI quota exceeded. Add credits at platform.openai.com/settings/billing"
        elif "401" in err or "invalid_api_key" in err.lower():
            return "# ERROR: Invalid API key. Go to Settings and enter a valid key."
        elif "model_not_found" in err.lower() or "404" in err:
            return "# ERROR: Model not available. Go to Settings > Model Settings > Auto-Detect."
        return f"# Error generating code: {err}"
