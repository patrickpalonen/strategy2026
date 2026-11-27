"""Eevo client (https://eevo.io), a decision model. Optional and independent of OpenRouter.

Docs: https://eevo.io/llms.txt · Spec: https://eevo.io/api/openapi.json
Owned by Workstream A.

Two endpoints:
  POST /api/v1/systemone    typed questions about a state  (~$0.04 per 1M input tokens)
  POST /api/v1/cb-decision  consequence-based decision     ($0.15 per decision)

Helpers:  classify · score · probability · rank   (SystemOne)
          decide · stakeholder_summary             (Consequence-based decision)
          check_key                                (free: GET /api/v1/receipts)

With EEVO_USE_MOCK=1 (defaults to USE_MOCK), every call returns a fake response
in the real response shape and nothing is sent or billed.
"""
import time

import httpx

from core import config


class EevoError(RuntimeError):
    """A safe-to-display Eevo failure (never contains the API key)."""

    def __init__(self, message: str, status: int | None = None, type: str | None = None):
        key = config.EEVO_API_KEY
        super().__init__(message.replace(key, "***") if key else message)
        self.status, self.type = status, type


# ── Transport ────────────────────────────────────────────────

_RETRYABLE = {429, 500, 502, 503, 504}
_MAX_RETRY_WAIT = 15  # seconds; longer waits (e.g. model warming up) fail fast with a clear message


def _request(method: str, path: str, json: dict | None = None, timeout: float | None = None) -> tuple[int, dict]:
    if not config.EEVO_API_KEY:
        raise EevoError("EEVO_API_KEY is not set. Add it to .env, or set EEVO_USE_MOCK=1.")
    url = path if path.startswith("http") else f"{config.EEVO_BASE_URL.rstrip('/')}/{path.lstrip('/')}"
    headers = {"Authorization": f"Bearer {config.EEVO_API_KEY}"}
    for attempt in range(config.EEVO_MAX_RETRIES + 1):
        try:
            resp = httpx.request(method, url, json=json, headers=headers,
                                 timeout=timeout or config.EEVO_TIMEOUT_SECONDS)
        except httpx.TimeoutException:
            raise EevoError(f"Eevo request timed out after {timeout or config.EEVO_TIMEOUT_SECONDS:.0f}s.") from None
        except httpx.HTTPError:
            raise EevoError("Could not reach Eevo. Check your internet connection.") from None
        if resp.status_code < 400:
            return resp.status_code, resp.json()

        etype, emsg = _parse_error(resp)
        retry_after = float(resp.headers.get("Retry-After") or 60)
        retryable = resp.status_code in _RETRYABLE or etype == "model_unavailable"
        if retryable and attempt < config.EEVO_MAX_RETRIES and retry_after <= _MAX_RETRY_WAIT:
            time.sleep(retry_after)
            continue
        hint = f" Retry in ~{retry_after:.0f}s." if retryable else ""
        raise EevoError(f"Eevo {resp.status_code} {etype}: {emsg}{hint}", status=resp.status_code, type=etype)
    raise EevoError("Eevo did not answer after retries.")  # unreachable, keeps type checkers happy


def _parse_error(resp) -> tuple[str, str]:
    """Eevo errors come as {"error": {"type", "message"}} (documented) or, e.g. for 401,
    as {"statusCode", "error": "Unauthorized", "message"}. Handle both, and non-JSON bodies."""
    try:
        body = resp.json()
    except ValueError:
        return "error", resp.reason_phrase
    if not isinstance(body, dict):
        return "error", resp.reason_phrase
    err = body.get("error")
    if isinstance(err, dict):
        return err.get("type", "error"), err.get("message", resp.reason_phrase)
    return (err or "error"), body.get("message", resp.reason_phrase)


def _mock_enabled() -> bool:
    return config.EEVO_USE_MOCK


# ── SystemOne: typed questions about a state ─────────────────

def systemone(state: str | dict, questions: dict, model: str | None = None, **extra) -> dict:
    """Raw SystemOne call. Returns the full response; answers are in ["answers"][<question id>].

    questions: {"id": {"type": "choice"|"score"|"noul", "instructions": "...", "criteria": ...}}
    """
    body = {"model": model or config.EEVO_MODEL, "state": state, "questions": questions, **extra}
    if _mock_enabled():
        return _mock_systemone(body)
    return _request("POST", "/api/v1/systemone", json=body)[1]


def classify(state: str | dict, choices: dict[str, str], instructions: str, multiple: bool = False, **kw) -> dict:
    """Pick one choice (or, with multiple=True, every choice that applies).

    choices: {"key": "description"}. Add an "unknown" choice if the state may not contain the answer.
    Returns e.g. {"type": "choice", "choice": "refund", "confidence": 0.71, "probabilities": {...}}
    """
    q = {"type": "choice", "instructions": instructions, "criteria": choices}
    if multiple:
        q["multiple"] = True
    return systemone(state, {"q": q}, **kw)["answers"]["q"]


def score(state: str | dict, instructions: str, levels: list[str], **kw) -> dict:
    """Place the state on a scale. levels go from lowest to highest; the score is the level's index.

    Returns e.g. {"type": "score", "score": 2, "confidence": 0.58, "legend": {...}, "probabilities": {...}}
    """
    q = {"type": "score", "instructions": instructions, "criteria": levels}
    return systemone(state, {"q": q}, **kw)["answers"]["q"]


def probability(state: str | dict, statement: str, true_if: str | None = None, false_if: str | None = None, **kw) -> float:
    """Probability (0–1) that a single statement about the state is true."""
    q = {"type": "noul", "instructions": statement}
    criteria = {k: v for k, v in (("true", true_if), ("false", false_if)) if v}
    if criteria:
        q["criteria"] = criteria
    return systemone(state, {"q": q}, **kw)["answers"]["q"]["noul"]


DEFAULT_RANK_LEVELS = ["Unrelated to the query", "Related, but does not answer it", "Answers part of it", "Answers all of it"]


def rank(query: str, items: dict[str, str], levels: list[str] | None = None,
         instructions: str = "How well does item {id} answer the query?", **kw) -> list[dict]:
    """Score each item against the query in ONE request and return them best first.

    items: {"item_id": "text"}. Each result: {"id", "expected_score", "score", "confidence", "probabilities"}.
    expected_score is the probability-weighted level, so ties on "score" still sort sensibly.
    """
    levels = levels or DEFAULT_RANK_LEVELS
    questions = {i: {"type": "score", "instructions": instructions.format(id=i), "criteria": levels} for i in items}
    answers = systemone({"query": query, "items": items}, questions, **kw)["answers"]
    ranked = [
        {"id": i, "expected_score": sum(int(k) * p for k, p in a["probabilities"].items()),
         "score": a["score"], "confidence": a.get("confidence"), "probabilities": a["probabilities"]}
        for i, a in answers.items()
    ]
    return sorted(ranked, key=lambda r: r["expected_score"], reverse=True)


# ── Consequence-based decision ───────────────────────────────

def decide(context: str, options: list[dict], stakeholders: list[dict], wait: bool = True,
           model: str | None = None, **extra) -> dict:
    """Weigh each option's consequences per stakeholder. COSTS $0.15 per decision (not in mock mode).

    options:      [{"id": "A", "description": "...", "consequences": [
                     {"id": "a1", "label": "...", "description": "... with amounts ...",
                      "valence": "benefit"|"harm", "stakeholders": ["customers"]}]}]   ids A–H, 2–8 options
    stakeholders: [{"id": "customers", "description": "...", "values": "..."}]          1–8
    Long decisions answer 202; with wait=True this polls until done or EEVO_DECISION_MAX_WAIT_SECONDS.
    Returns the full response; see stakeholder_summary() for a compact view.
    """
    body = {"model": model or config.EEVO_MODEL, "context": context, "options": options,
            "stakeholders": stakeholders, **extra}
    if _mock_enabled():
        return _mock_decision(body)
    status, data = _request("POST", "/api/v1/cb-decision", json=body)
    if status == 202 and wait:
        return _wait_for_decision(data)
    return data


def get_decision(decision_id: str) -> dict:
    """Fetch a decision record (free). When status is "ok", the answer is in ["response"]."""
    return _request("GET", f"/api/v1/decisions/{decision_id}")[1]


def _wait_for_decision(pending: dict) -> dict:
    deadline = time.monotonic() + config.EEVO_DECISION_MAX_WAIT_SECONDS
    poll = pending.get("poll_url") or f"/api/v1/decisions/{pending['id']}"
    delay = pending.get("retry_after", 5)
    while time.monotonic() < deadline:
        time.sleep(min(delay, max(deadline - time.monotonic(), 0)))
        record = _request("GET", poll)[1]
        if record.get("status") == "ok":
            return record["response"]
        if record.get("status") == "error":
            raise EevoError(f"Eevo decision {pending['id']} failed: {record.get('errorMessage')}")
        delay = 5
    raise EevoError(f"Eevo decision {pending['id']} is still running. Fetch it later with get_decision('{pending['id']}').")


def stakeholder_summary(decision: dict) -> list[dict]:
    """Compact per-stakeholder view of a decide() result.

    Each row: {"stakeholder", "best", "confidence", "probabilities", "ev": {option: mean}}.
    EVs are on each stakeholder's own scale: compare options within a stakeholder, not across.
    """
    return [
        {
            "stakeholder": r["stakeholder"]["id"],
            "best": r["best"],
            "confidence": r.get("confidence"),
            "probabilities": r.get("probabilities", {}),
            "ev": {opt: v["mean"] for opt, v in r.get("ev", {}).items()},
        }
        for r in decision.get("results", [])
    ]


# ── Key check ────────────────────────────────────────────────

def check_key() -> int:
    """Confirm EEVO_API_KEY works using the FREE receipts endpoint. Returns the number of receipts."""
    return len(_request("GET", "/api/v1/receipts")[1].get("receipts", []))


# ── Mock responses (same shape as the real API, nothing sent) ─

def _mock_systemone(body: dict) -> dict:
    answers = {}
    for qid, q in body["questions"].items():
        if q["type"] == "noul":
            answers[qid] = {"type": "noul", "noul": 0.5}
        elif q["type"] == "score":
            n = len(q["criteria"])
            probs = {str(i): round(1 / n, 4) for i in range(n)}
            answers[qid] = {"type": "score", "score": n // 2, "confidence": round(1 / n, 4),
                            "legend": {str(i): c for i, c in enumerate(q["criteria"])}, "probabilities": probs}
        else:  # choice
            keys = list(q["criteria"])
            probs = {k: round(1 / len(keys), 4) for k in keys}
            a = {"type": "choice", "probabilities": probs}
            a.update({"multiple": True, "choices": []} if q.get("multiple")
                     else {"choice": keys[0], "confidence": probs[keys[0]]})
            answers[qid] = a
    return {"model": "mock", "answers": answers, "usage": {"input_tokens": 0, "output_tokens": 0}}


def _mock_decision(body: dict) -> dict:
    option_ids = [o["id"] for o in body["options"]]
    p = round(1 / len(option_ids), 4)
    results = [
        {
            "stakeholder": {"id": s["id"], "description": s["description"]},
            "best": option_ids[0],
            "confidence": p,
            "probabilities": {o: p for o in option_ids},
            "ev": {o: {"mean": 0.0, "p10": -0.1, "p90": 0.1} for o in option_ids},
        }
        for s in body["stakeholders"]
    ]
    return {
        "id": "dec_mock", "model": "mock", "mode": "default", "results": results,
        "agreement": {"all_same": True, "best_by_stakeholder": {s["id"]: option_ids[0] for s in body["stakeholders"]}},
        "warnings": ["Mock response: no request was sent."], "usage": {"billed_decisions": 0}, "cost_usd": 0.0,
        "links": {}, "notes": "Mock response.",
    }
