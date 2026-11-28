"""Centralized LLM client: OpenRouter through the OpenAI Python SDK. Owned by Workstream A.

The model comes from OPENROUTER_MODEL in .env, and every function also takes
`model=`, so Claude, GPT, Gemini or any other OpenRouter model can be swapped in
without code changes. All failures raise LLMError with a short, key-free message.
"""
import json
import threading

import openai
from openai import OpenAI

from core import config

_client: OpenAI | None = None
last_usage = None  # token usage of the most recent chat() call (used by agents/ for budget tracking)
last_finish_reason = None  # "stop", "length", ... of the most recent chat() call
_local = threading.local()  # per-thread copy, for callers that run chat() in parallel threads


def thread_usage():
    """Usage of the most recent chat() call made in the current thread (None if unknown)."""
    return getattr(_local, "usage", None)


class LLMError(RuntimeError):
    """A safe-to-display LLM failure (never contains the API key)."""


def _redact(text: str) -> str:
    key = config.OPENROUTER_API_KEY
    return text.replace(key, "***") if key else text


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        if not config.OPENROUTER_API_KEY:
            raise LLMError("OPENROUTER_API_KEY is not set. Add it to .env, or turn on mock mode (USE_MOCK=1).")
        _client = OpenAI(
            base_url=config.OPENROUTER_BASE_URL,
            api_key=config.OPENROUTER_API_KEY,
            timeout=config.LLM_TIMEOUT_SECONDS,
            max_retries=config.LLM_MAX_RETRIES,  # SDK retries connection errors, 408/409/429/5xx
        )
    return _client


def _create(model: str, messages: list[dict], temperature: float | None, max_tokens: int | None, **kwargs):
    try:
        return _get_client().chat.completions.create(
            model=model,
            messages=messages,
            temperature=config.LLM_TEMPERATURE if temperature is None else temperature,
            max_tokens=config.LLM_MAX_TOKENS if max_tokens is None else max_tokens,
            **kwargs,
        )
    except openai.AuthenticationError:
        raise LLMError("OpenRouter rejected the API key (401). Check OPENROUTER_API_KEY in .env.") from None
    except openai.NotFoundError:
        raise LLMError(f"Model '{model}' was not found on OpenRouter (404). Check OPENROUTER_MODEL.") from None
    except openai.RateLimitError:
        raise LLMError("OpenRouter rate limit hit (429). Wait a moment, or try another model.") from None
    except openai.APITimeoutError:
        raise LLMError(f"LLM request timed out after {config.LLM_TIMEOUT_SECONDS:.0f}s.") from None
    except openai.APIConnectionError:
        raise LLMError("Could not reach OpenRouter. Check your internet connection.") from None
    except openai.APIStatusError as e:
        hint = " (out of credits?)" if e.status_code == 402 else ""
        raise LLMError(_redact(f"OpenRouter error {e.status_code}{hint}: {e.message}")) from None


def chat(
    messages: list[dict],
    model: str | None = None,
    temperature: float | None = None,
    max_tokens: int | None = None,
    **kwargs,
) -> str:
    """Send a message list ([{"role": "system"|"user"|"assistant", "content": ...}]); return the reply text."""
    global last_usage, last_finish_reason
    model = model or config.OPENROUTER_MODEL
    last_usage = _local.usage = last_finish_reason = None
    response = _create(model, messages, temperature, max_tokens, **kwargs)
    last_usage = _local.usage = getattr(response, "usage", None)
    if not getattr(response, "choices", None):
        raise LLMError(f"OpenRouter returned no answer for model '{model}'.")
    choice = response.choices[0]
    text = choice.message.content or ""
    last_finish_reason = choice.finish_reason
    if not text and choice.finish_reason == "length":
        raise LLMError("The reply was cut off by the token limit. Raise LLM_MAX_TOKENS or max_tokens=.")
    return text


def ask(prompt: str, system: str = "", model: str | None = None, **kwargs) -> str:
    """One-shot prompt; return the reply text."""
    messages = ([{"role": "system", "content": system}] if system else []) + [{"role": "user", "content": prompt}]
    return chat(messages, model=model, **kwargs)


def ask_json(prompt: str, system: str = "", model: str | None = None, **kwargs) -> dict:
    """Like ask(), but asks for a JSON object back and parses it."""
    system = (system + "\n\n" if system else "") + "Respond with a single valid JSON object and nothing else."
    text = ask(prompt, system=system, model=model, **kwargs).strip()
    if text.startswith("```"):  # tolerate ```json fences
        text = text.strip("`").removeprefix("json").strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    start, end = text.find("{"), text.rfind("}")  # tolerate a sentence before or after the object
    if 0 <= start < end:
        try:
            return json.loads(text[start:end + 1])
        except json.JSONDecodeError:
            pass
    if last_finish_reason == "length":
        raise LLMError("The reply was cut off by the token limit before the JSON was complete. Raise max_tokens.")
    raise LLMError("The model did not return valid JSON.")


def check_connection(model: str | None = None) -> dict:
    """One tiny, cheap request to confirm the key and model work. Returns what actually answered."""
    model = model or config.OPENROUTER_MODEL
    response = _create(model, [{"role": "user", "content": "Reply with exactly: OK"}], temperature=0, max_tokens=16)
    usage = getattr(response, "usage", None)
    return {
        "requested_model": model,
        "resolved_model": response.model,  # aliases like ~anthropic/claude-sonnet-latest resolve to a concrete model
        "reply": (response.choices[0].message.content or "").strip(),
        "total_tokens": getattr(usage, "total_tokens", None),
    }
