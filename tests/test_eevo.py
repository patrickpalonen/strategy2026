"""Eevo client tests. No network: httpx.request is faked, nothing is sent or billed."""
import pytest

from core import config, eevo

FAKE_KEY = "test-key-not-real"


class FakeResponse:
    def __init__(self, status=200, body=None, headers=None):
        self.status_code, self._body, self.headers = status, body or {}, headers or {}
        self.reason_phrase = "error"

    def json(self):
        return self._body


@pytest.fixture
def http(monkeypatch):
    """Queue fake responses; records every request made."""
    monkeypatch.setattr(config, "EEVO_API_KEY", FAKE_KEY)
    monkeypatch.setattr(config, "EEVO_USE_MOCK", False)
    monkeypatch.setattr(eevo.time, "sleep", lambda s: None)
    calls, queue = [], []

    def fake_request(method, url, json=None, headers=None, timeout=None):
        calls.append({"method": method, "url": url, "json": json, "headers": headers, "timeout": timeout})
        return queue.pop(0)

    monkeypatch.setattr(eevo.httpx, "request", fake_request)
    return lambda *responses: (queue.extend(responses), calls)[1]


def test_missing_key(monkeypatch):
    monkeypatch.setattr(config, "EEVO_API_KEY", "")
    monkeypatch.setattr(config, "EEVO_USE_MOCK", False)
    with pytest.raises(eevo.EevoError, match="EEVO_API_KEY"):
        eevo.probability("state", "A statement.")


def test_classify_request_and_auth(http):
    answer = {"type": "choice", "choice": "b", "confidence": 0.8, "probabilities": {"a": 0.2, "b": 0.8}}
    calls = http(FakeResponse(200, {"answers": {"q": answer}}))
    assert eevo.classify("ticket text", {"a": "Option A", "b": "Option B"}, "Which?") == answer
    c = calls[0]
    assert c["method"] == "POST" and c["url"] == "https://eevo.io/api/v1/systemone"
    assert c["headers"] == {"Authorization": f"Bearer {FAKE_KEY}"}
    assert c["json"]["model"] == "eevo-1"
    assert c["json"]["questions"]["q"] == {"type": "choice", "instructions": "Which?", "criteria": {"a": "Option A", "b": "Option B"}}


def test_probability_with_criteria(http):
    calls = http(FakeResponse(200, {"answers": {"q": {"type": "noul", "noul": 0.9}}}))
    assert eevo.probability("s", "It is refundable.", true_if="damaged", false_if="changed mind") == 0.9
    assert calls[0]["json"]["questions"]["q"]["criteria"] == {"true": "damaged", "false": "changed mind"}


def test_rank_sorts_by_expected_score(http):
    def ans(score, probs):
        return {"type": "score", "score": score, "confidence": max(probs.values()), "probabilities": probs}

    http(FakeResponse(200, {"answers": {
        "r1": ans(1, {"0": 0.1, "1": 0.5, "2": 0.4, "3": 0.0}),  # expected 1.3
        "r2": ans(3, {"0": 0.0, "1": 0.0, "2": 0.2, "3": 0.8}),  # expected 2.8
        "r3": ans(1, {"0": 0.0, "1": 0.5, "2": 0.5, "3": 0.0}),  # expected 1.5
    }}))
    ranked = eevo.rank("query", {"r1": "a", "r2": "b", "r3": "c"})
    assert [r["id"] for r in ranked] == ["r2", "r3", "r1"]


def test_decide_polls_202_until_done(http):
    final = {"id": "dec_1", "results": []}
    calls = http(
        FakeResponse(202, {"id": "dec_1", "status": "running", "poll_url": "https://eevo.io/api/v1/decisions/dec_1", "retry_after": 1}),
        FakeResponse(200, {"id": "dec_1", "status": "running"}),
        FakeResponse(200, {"id": "dec_1", "status": "ok", "response": final}),
    )
    assert eevo.decide("ctx", [{"id": "A"}, {"id": "B"}], [{"id": "s"}]) == final
    assert [c["method"] for c in calls] == ["POST", "GET", "GET"]
    assert calls[0]["url"].endswith("/api/v1/cb-decision")


def test_non_retryable_error_is_clear_and_not_retried(http):
    calls = http(FakeResponse(402, {"error": {"type": "insufficient_credit", "message": "Your balance is $0.00."}}))
    with pytest.raises(eevo.EevoError, match="402 insufficient_credit") as exc:
        eevo.probability("s", "x")
    assert exc.value.status == 402 and len(calls) == 1


def test_flat_401_error_format(http):
    # The real API answers 401 in this shape, not the documented {"error": {...}} one.
    http(FakeResponse(401, {"statusCode": 401, "error": "Unauthorized", "message": "Missing or invalid API key."}))
    with pytest.raises(eevo.EevoError, match="401 Unauthorized: Missing or invalid API key") as exc:
        eevo.check_key()
    assert exc.value.status == 401


def test_retries_short_retry_after(http):
    calls = http(
        FakeResponse(429, {"error": {"type": "rate_limited", "message": "slow down"}}, {"Retry-After": "2"}),
        FakeResponse(200, {"answers": {"q": {"type": "noul", "noul": 0.3}}}),
    )
    assert eevo.probability("s", "x") == 0.3
    assert len(calls) == 2


def test_long_retry_after_fails_fast(http):
    calls = http(FakeResponse(503, {"error": {"type": "model_warming", "message": "starting"}}, {"Retry-After": "180"}))
    with pytest.raises(eevo.EevoError, match="model_warming.*Retry in ~180s"):
        eevo.probability("s", "x")
    assert len(calls) == 1


def test_errors_never_contain_the_key(http):
    http(FakeResponse(400, {"error": {"type": "invalid_request", "message": f"bad {FAKE_KEY}"}}))
    with pytest.raises(eevo.EevoError) as exc:
        eevo.probability("s", "x")
    assert FAKE_KEY not in str(exc.value)


def test_check_key_uses_free_receipts_endpoint(http):
    calls = http(FakeResponse(200, {"receipts": [{"id": 1}]}))
    assert eevo.check_key() == 1
    assert calls[0]["method"] == "GET" and calls[0]["url"].endswith("/api/v1/receipts")


def test_mock_mode_sends_nothing(monkeypatch):
    monkeypatch.setattr(config, "EEVO_USE_MOCK", True)
    monkeypatch.setattr(config, "EEVO_API_KEY", "")

    def no_network(*a, **k):
        raise AssertionError("mock mode must not send requests")

    monkeypatch.setattr(eevo.httpx, "request", no_network)
    assert eevo.classify("s", {"a": "A", "b": "B"}, "?")["choice"] in {"a", "b"}
    assert eevo.classify("s", {"a": "A", "b": "B"}, "?", multiple=True)["choices"] == []
    assert eevo.score("s", "?", ["low", "mid", "high"])["score"] == 1
    assert 0 <= eevo.probability("s", "x") <= 1
    assert [r["id"] for r in eevo.rank("q", {"x": "1", "y": "2"})] == ["x", "y"]
    decision = eevo.decide(
        "ctx",
        [{"id": "A", "description": "a", "consequences": []}, {"id": "B", "description": "b", "consequences": []}],
        [{"id": "team", "description": "Our team"}],
    )
    summary = eevo.stakeholder_summary(decision)
    assert summary[0]["stakeholder"] == "team" and set(summary[0]["ev"]) == {"A", "B"}
    assert decision["cost_usd"] == 0.0
