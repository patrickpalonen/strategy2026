"""Core tests. No network: the LLM client and HTTP calls are faked."""
from types import SimpleNamespace

import httpx2
import openai
import pytest

from core import config, data_api, llm, prompts

FAKE_KEY = "test-key-not-real"


class FakeCompletions:
    def __init__(self, reply="hi", error=None, finish_reason="stop"):
        self.reply, self.error, self.finish_reason, self.calls = reply, error, finish_reason, []

    def create(self, **kwargs):
        self.calls.append(kwargs)
        if self.error:
            raise self.error
        choice = SimpleNamespace(message=SimpleNamespace(content=self.reply), finish_reason=self.finish_reason)
        return SimpleNamespace(choices=[choice], model="resolved/model", usage=SimpleNamespace(total_tokens=7))


@pytest.fixture
def fake_llm(monkeypatch):
    monkeypatch.setattr(config, "OPENROUTER_MODEL", "default/model")
    monkeypatch.setattr(config, "OPENROUTER_API_KEY", FAKE_KEY)

    def install(**kwargs):
        completions = FakeCompletions(**kwargs)
        monkeypatch.setattr(llm, "_client", SimpleNamespace(chat=SimpleNamespace(completions=completions)))
        return completions

    return install


def _status_error(cls, status, message="boom"):
    response = httpx2.Response(status, request=httpx2.Request("POST", "https://openrouter.ai/api/v1/chat/completions"))
    return cls(message, response=response, body=None)


def test_ask_uses_configured_model_limits_and_system(fake_llm):
    c = fake_llm(reply="hello")
    assert llm.ask("q", system="sys") == "hello"
    call = c.calls[0]
    assert call["model"] == "default/model"
    assert call["max_tokens"] == config.LLM_MAX_TOKENS
    assert call["messages"][0] == {"role": "system", "content": "sys"}


def test_model_and_limit_overrides(fake_llm):
    c = fake_llm()
    llm.ask("q", model="~openai/gpt-sol-latest", max_tokens=50, temperature=0)
    assert c.calls[0]["model"] == "~openai/gpt-sol-latest"
    assert c.calls[0]["max_tokens"] == 50 and c.calls[0]["temperature"] == 0


def test_ask_json_strips_code_fences(fake_llm):
    fake_llm(reply='```json\n{"a": 1}\n```')
    assert llm.ask_json("q") == {"a": 1}


def test_ask_json_invalid(fake_llm):
    fake_llm(reply="not json")
    with pytest.raises(llm.LLMError, match="valid JSON"):
        llm.ask_json("q")


def test_missing_key_gives_clear_error(monkeypatch):
    monkeypatch.setattr(llm, "_client", None)
    monkeypatch.setattr(config, "OPENROUTER_API_KEY", "")
    with pytest.raises(llm.LLMError, match="OPENROUTER_API_KEY"):
        llm.ask("q")


@pytest.mark.parametrize(
    "error, expected",
    [
        (_status_error(openai.AuthenticationError, 401), "401"),
        (_status_error(openai.NotFoundError, 404), "not found"),
        (_status_error(openai.RateLimitError, 429), "429"),
        (_status_error(openai.APIStatusError, 402), "credits"),
        (openai.APITimeoutError(request=httpx2.Request("POST", "https://x")), "timed out"),
        (openai.APIConnectionError(request=httpx2.Request("POST", "https://x")), "reach OpenRouter"),
    ],
)
def test_api_errors_become_friendly_llm_errors(fake_llm, error, expected):
    fake_llm(error=error)
    with pytest.raises(llm.LLMError, match=expected):
        llm.ask("q")


def test_error_messages_never_contain_the_key(fake_llm):
    fake_llm(error=_status_error(openai.APIStatusError, 500, message=f"upstream echoed {FAKE_KEY}"))
    with pytest.raises(llm.LLMError) as exc:
        llm.ask("q")
    assert FAKE_KEY not in str(exc.value)


def test_truncated_empty_reply(fake_llm):
    fake_llm(reply="", finish_reason="length")
    with pytest.raises(llm.LLMError, match="token limit"):
        llm.ask("q")


def test_check_connection_is_tiny(fake_llm):
    c = fake_llm(reply="OK")
    info = llm.check_connection()
    assert c.calls[0]["max_tokens"] <= 16
    assert info == {"requested_model": "default/model", "resolved_model": "resolved/model", "reply": "OK", "total_tokens": 7}


def test_data_api_builds_url_and_auth(monkeypatch):
    monkeypatch.setenv("PARTNER_API_BASE_URL", "https://api.example.com/v1/")
    monkeypatch.setenv("PARTNER_API_KEY", "secret")
    seen = {}

    def fake_request(method, url, headers, **kwargs):
        seen.update(method=method, url=url, headers=headers)
        return SimpleNamespace(raise_for_status=lambda: None, json=lambda: {"ok": True})

    monkeypatch.setattr(data_api.httpx, "request", fake_request)
    assert data_api.get("partner", "/things", {"q": 1}) == {"ok": True}
    assert seen["url"] == "https://api.example.com/v1/things"
    assert seen["headers"] == {"Authorization": "Bearer secret"}


def test_data_api_unconfigured_source(monkeypatch):
    monkeypatch.delenv("NOPE_API_BASE_URL", raising=False)
    with pytest.raises(RuntimeError, match="NOPE_API_BASE_URL"):
        data_api.get("nope", "/x")


def test_prompts_load_and_fill():
    text = prompts.load("user", question="Q?", data="D")
    assert "Q?" in text and "D" in text
    assert prompts.load("system")


def test_ask_json_tolerates_text_around_the_object(monkeypatch):
    from core import llm
    monkeypatch.setattr(llm, "ask", lambda *a, **k: 'Here is the simulation:\n{"a": {"b": 1}}\nDone.')
    assert llm.ask_json("x") == {"a": {"b": 1}}


def test_ask_json_reports_a_cut_off_reply(monkeypatch):
    import pytest
    from core import llm

    def cut(*a, **k):
        llm.last_finish_reason = "length"
        return '{"a": {"b": 1'
    monkeypatch.setattr(llm, "ask", cut)
    with pytest.raises(llm.LLMError, match="cut off"):
        llm.ask_json("x")
