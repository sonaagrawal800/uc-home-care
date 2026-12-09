"""HomeCare AI — Streamlit host (free by default).

AI_MODE (set in Streamlit Secrets)
  "rules"   (default) free built-in engine in the browser: no key, no cost.
  "llm"     free-tier AI from Groq, Google Gemini or OpenRouter (OpenAI-compatible APIs).
            Falls back to the rules engine automatically if the free tier is busy or rate-limited.
  "claude"  optional paid Anthropic API.

Links (APP_URL = your Streamlit address):
  APP_URL/?view=intro   mentor demo (professional intro + QR, fresh every time)
  APP_URL/?view=chat    customer link (what the QR code encodes)
"""
from pathlib import Path

import requests  # installed with Streamlit
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="HomeCare AI",
    page_icon="🏡",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
    #MainMenu, header, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] { display: none !important; }
    .block-container { padding: 0 !important; max-width: 100% !important; }
    [data-testid="stAppViewContainer"], .stApp { background: #e9efe9; }
    iframe { display: block; border: 0; }
    </style>
    """,
    unsafe_allow_html=True,
)


def secret(name, default=None):
    try:
        return st.secrets.get(name, default)
    except Exception:  # no secrets configured
        return default


# Free-tier providers with OpenAI-compatible chat endpoints:
# (base URL, secret holding the key, default model)
PROVIDERS = {
    "groq": ("https://api.groq.com/openai/v1", "GROQ_API_KEY", "openai/gpt-oss-120b"),
    "gemini": ("https://generativelanguage.googleapis.com/v1beta/openai", "GEMINI_API_KEY", "gemini-2.5-flash"),
    "openrouter": ("https://openrouter.ai/api/v1", "OPENROUTER_API_KEY", None),  # pick a model ending in ":free"
}

APP_URL = str(secret("APP_URL", "")).strip().rstrip("/")
REQUESTED_MODE = str(secret("AI_MODE", "rules")).lower()
PROVIDER = str(secret("LLM_PROVIDER", "groq")).lower()
MAX_AI_CALLS_PER_SESSION = int(secret("MAX_AI_CALLS_PER_SESSION", 30))

if REQUESTED_MODE == "llm" and PROVIDER in PROVIDERS and secret(PROVIDERS[PROVIDER][1]):
    AI_MODE = "llm"
elif REQUESTED_MODE == "claude" and secret("ANTHROPIC_API_KEY"):
    AI_MODE = "claude"
else:
    AI_MODE = "rules"

entry = "#chat" if st.query_params.get("view", "intro") == "chat" else "#intro"
homecare = components.declare_component(
    "homecare",
    path=str(Path(__file__).parent / "homecare_component"),
)


def ask_free_llm(prompt: str) -> dict:
    base, key_name, default_model = PROVIDERS[PROVIDER]
    model = secret("LLM_MODEL", default_model)
    if not model:
        return {
            "error": "Set LLM_MODEL in Secrets (for OpenRouter, a model ending in ':free').",
            "code": "unavailable",
        }
    try:
        resp = requests.post(
            f"{base}/chat/completions",
            headers={
                "Authorization": f"Bearer {secret(key_name)}",
                "Content-Type": "application/json",
            },
            json={
                "model": model,
                "temperature": 0.4,
                "max_tokens": 1500,
                "messages": [{"role": "user", "content": prompt}],
            },
            timeout=60,
        )
        if resp.status_code == 429:
            return {"error": "Free tier is busy right now.", "code": "rate_limited"}
        resp.raise_for_status()
        return {"text": resp.json()["choices"][0]["message"].get("content") or ""}
    except Exception as exc:
        return {"error": f"Free AI request failed: {type(exc).__name__}", "code": "api_error"}


def ask_claude(prompt: str) -> dict:
    try:
        import anthropic  # only needed in Claude mode
    except ImportError:
        return {
            "error": "Add 'anthropic' to requirements.txt to use Claude mode.",
            "code": "unavailable",
        }
    try:
        client = anthropic.Anthropic(api_key=secret("ANTHROPIC_API_KEY"))
        msg = client.messages.create(
            model=str(secret("ANTHROPIC_MODEL", "claude-haiku-5-5")),
            max_tokens=4000,
            messages=[{"role": "user", "content": prompt}],
        )
        return {"text": "".join(b.text for b in msg.content if getattr(b, "type", "") == "text")}
    except Exception as exc:
        return {"error": f"Claude request failed: {type(exc).__name__}", "code": "api_error"}


def answer(prompt: str) -> dict:
    if st.session_state.ai_calls >= MAX_AI_CALLS_PER_SESSION:
        # page falls back to free rules
        return {"error": "Session AI limit reached.", "code": "rate_limited"}
    st.session_state.ai_calls += 1
    return ask_free_llm(prompt) if AI_MODE == "llm" else ask_claude(prompt)


if "responses" not in st.session_state:
    st.session_state.responses = {}
    st.session_state.ai_calls = 0

value = homecare(
    entry=entry,
    app_url=APP_URL,
    ai_mode=AI_MODE,
    responses=st.session_state.responses,
    key="homecare",
    default=None,
)

# AI modes only: answer the page's requests, then rerun so the answers reach the page.
if AI_MODE != "rules" and isinstance(value, dict):
    new = [r for r in value.get("requests", []) if r.get("id") not in st.session_state.responses]
    if new:
        for req in new[:3]:
            st.session_state.responses[req["id"]] = answer(str(req.get("prompt", ""))[:60000])
        if len(st.session_state.responses) > 30:
            st.session_state.responses = dict(list(st.session_state.responses.items())[-30:])
        st.rerun()
