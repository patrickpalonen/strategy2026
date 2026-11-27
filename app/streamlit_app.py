"""Streamlit UI. Owned by Workstream B. Talks to core ONLY via core.contract and core.config.
Never display config values that are secrets; use config.openrouter_key_is_set() for status."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # make `core` importable

import streamlit as st

from core import config
from core.contract import Query, get_runner

st.set_page_config(page_title="Strategy Workspace", layout="wide")

with st.sidebar:
    st.header("Settings")
    mock = st.toggle("Mock mode (no API calls)", value=config.USE_MOCK)
    model = st.text_input("OpenRouter model", value=config.OPENROUTER_MODEL, help="e.g. ~openai/gpt-sol-latest")
    st.caption("OpenRouter key: " + ("✅ set" if config.openrouter_key_is_set() else "❌ not set (mock mode only)"))

st.title("Strategy Workspace")

text = st.text_area("Question or task")
if st.button("Run", type="primary") and text:
    with st.spinner("Thinking…"):
        result = get_runner(mock=mock)(Query(text=text, options={"model": model or None}))
    if result.error:
        st.error(result.error)
    else:
        st.markdown(result.answer)
        if result.data.get("series"):
            st.line_chart(result.data["series"], x="x", y="y")
        for s in result.sources:
            st.markdown(f"- [{s.title}]({s.url})")
