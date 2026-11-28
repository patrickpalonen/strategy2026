"""Loads settings from .env. The only place that reads environment variables.

Secrets read here (OPENROUTER_API_KEY, EEVO_API_KEY, <NAME>_API_KEY) must never be logged,
printed, or rendered in the UI. Use openrouter_key_is_set() / eevo_key_is_set() for status displays.
"""
import os

from dotenv import load_dotenv

load_dotenv()

# ── LLM via OpenRouter (OpenAI-compatible API) ───────────────
OPENROUTER_BASE_URL = os.getenv("OPENROUTER_BASE_URL", "").strip() or "https://openrouter.ai/api/v1"
OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY", "").strip()
# Any OpenRouter model ID or alias, e.g. ~openai/gpt-sol-latest, ~google/gemini-pro-latest
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "").strip() or "~anthropic/claude-sonnet-latest"

# Request limits (apply to every LLM call unless overridden per call)
LLM_TIMEOUT_SECONDS = float(os.getenv("LLM_TIMEOUT_SECONDS", "60"))
LLM_MAX_RETRIES = int(os.getenv("LLM_MAX_RETRIES", "2"))
LLM_MAX_TOKENS = int(os.getenv("LLM_MAX_TOKENS", "2000"))
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0.7"))

# ── App ──────────────────────────────────────────────────────
USE_MOCK = os.getenv("USE_MOCK", "1") == "1"

# Strategic Response Simulation: model per role (empty = OPENROUTER_MODEL) and a per-run spend cap
SRS_MODEL_GEN = os.getenv("SRS_MODEL_GEN", "").strip() or OPENROUTER_MODEL
SRS_MODEL_VER = os.getenv("SRS_MODEL_VER", "").strip() or OPENROUTER_MODEL
SRS_MODEL_COACH = os.getenv("SRS_MODEL_COACH", "").strip() or OPENROUTER_MODEL
SRS_MODEL_COMPARE = os.getenv("SRS_MODEL_COMPARE", "").strip() or OPENROUTER_MODEL
SRS_MAX_COST_USD = float(os.getenv("SRS_MAX_COST_USD", "3"))

# ── Eevo decision model (optional; independent of OpenRouter) ─
EEVO_BASE_URL = os.getenv("EEVO_BASE_URL", "").strip() or "https://eevo.io"
EEVO_API_KEY = os.getenv("EEVO_API_KEY", "").strip()
EEVO_MODEL = os.getenv("EEVO_MODEL", "").strip() or "eevo-1"  # alias for the latest Eevo-1 version
EEVO_TIMEOUT_SECONDS = float(os.getenv("EEVO_TIMEOUT_SECONDS", "70"))  # cb-decision answers 202 after ~50s
EEVO_MAX_RETRIES = int(os.getenv("EEVO_MAX_RETRIES", "2"))
EEVO_DECISION_MAX_WAIT_SECONDS = float(os.getenv("EEVO_DECISION_MAX_WAIT_SECONDS", "180"))
# Mock Eevo separately from the LLM; defaults to USE_MOCK
EEVO_USE_MOCK = os.getenv("EEVO_USE_MOCK", "1" if USE_MOCK else "0") == "1"


def eevo_key_is_set() -> bool:
    return bool(EEVO_API_KEY)


def openrouter_key_is_set() -> bool:
    return bool(OPENROUTER_API_KEY)


def source_settings(name: str) -> dict:
    """Settings for an external data API, read from <NAME>_API_* variables.

    e.g. source_settings("partner") reads PARTNER_API_BASE_URL, PARTNER_API_KEY,
    PARTNER_API_AUTH_HEADER (default "Authorization") and PARTNER_API_AUTH_PREFIX (default "Bearer ").
    (Eevo has its own client in core/eevo.py.)
    """
    p = name.upper()
    return {
        "base_url": os.getenv(f"{p}_API_BASE_URL", "").strip(),
        "api_key": os.getenv(f"{p}_API_KEY", "").strip(),
        "auth_header": os.getenv(f"{p}_API_AUTH_HEADER", "Authorization"),
        "auth_prefix": os.getenv(f"{p}_API_AUTH_PREFIX", "Bearer "),
    }
