"""
Auto-detects available OpenAI chat models for the given API key and picks the best one.
Only selects models that support the /v1/chat/completions endpoint.
Priority: gpt-4o > gpt-4o-mini > gpt-4-turbo > gpt-4 > gpt-3.5-turbo
"""
import streamlit as st
from openai import OpenAI

# Preferred CHAT models in priority order (all support /v1/chat/completions)
PREFERRED_MODELS = [
    "gpt-4o",
    "gpt-4o-mini",
    "gpt-4-turbo",
    "gpt-4-turbo-preview",
    "gpt-4",
    "gpt-4-0125-preview",
    "gpt-4-1106-preview",
    "gpt-3.5-turbo",
    "gpt-3.5-turbo-0125",
    "gpt-3.5-turbo-1106",
    "gpt-3.5-turbo-16k",
]

# Models that do NOT support chat completions — must be excluded
_NON_CHAT_PATTERNS = [
    "instruct", "davinci", "curie", "babbage", "ada",
    "whisper", "tts", "dall-e", "embedding", "moderation",
    "text-", "code-", "if-", "search-", "similarity-",
]


def _is_chat_model(model_id: str) -> bool:
    """Return True only if this model supports /v1/chat/completions."""
    mid = model_id.lower()
    # Must contain 'gpt'
    if "gpt" not in mid:
        return False
    # Must not match any non-chat pattern
    for pat in _NON_CHAT_PATTERNS:
        if pat in mid:
            return False
    return True


def get_available_models(client: OpenAI) -> list:
    """Fetch all chat-compatible models available to this API key."""
    try:
        models = client.models.list()
        return [m.id for m in models.data if _is_chat_model(m.id)]
    except Exception:
        return []


def resolve_model(client: OpenAI) -> str:
    """
    Return the best available chat model for this API key.
    Respects manually selected model. Caches result in session state.
    """
    cache_key = "resolved_model"

    # If user manually selected a model, use it directly
    if st.session_state.get("selected_model"):
        return st.session_state["selected_model"]

    # Return cached auto-detected value
    if st.session_state.get(cache_key):
        return st.session_state[cache_key]

    available = get_available_models(client)

    # Pick highest-priority model that's available
    if available:
        for model in PREFERRED_MODELS:
            if model in available:
                st.session_state[cache_key] = model
                return model
        # Fallback: first available chat model
        st.session_state[cache_key] = available[0]
        return available[0]

    # Last resort — safe default that always supports chat completions
    fallback = "gpt-3.5-turbo"
    st.session_state[cache_key] = fallback
    return fallback


def get_model_for_session() -> str:
    """Get model from session state (set by user or auto-resolved)."""
    return st.session_state.get("selected_model") or st.session_state.get("resolved_model") or "gpt-3.5-turbo"
