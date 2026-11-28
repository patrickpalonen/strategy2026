"""Strategic Response Simulation orchestrator (blueprint §2).

for each alternative (in parallel threads):
    for each round: [surprise event] -> GEN reactions -> VER (Python checks + LLM) -> engine -> COACH response
then COMPARE: narrative over a ranking that the engine decides.

All LLM calls go through `ask(role, key, system, prompt) -> dict`. Live runs use core/llm.py;
mock runs replay a recorded script (core/mock.py), so both return the same SimulationResult.
"""
import copy
import json
import threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import openai

from core import config, engine, llm, prompts, vireon
from core.contract import AlternativeRun, Reaction, Round, SimulationRequest, SimulationResult

ROLE_MODEL = {"gen": "SRS_MODEL_GEN", "ver": "SRS_MODEL_VER", "coach": "SRS_MODEL_COACH", "compare": "SRS_MODEL_COMPARE"}
ROLE_EFFORT = {"gen": "medium", "ver": "medium", "coach": "medium", "compare": "high"}  # VER never below medium
ROLE_MAX_TOKENS = {"gen": 6000, "ver": 3000, "coach": 3000, "compare": 6000}
FALLBACK_PRICE = (5.0, 25.0)  # USD per 1M tokens in/out, deliberately high, used only if OpenRouter reports no cost


class Budget:
    """Shared per-run spend cap across threads."""

    def __init__(self, cap: float):
        self.cap, self.spent, self._lock = cap, 0.0, threading.Lock()

    def check(self):
        with self._lock:
            if self.spent >= self.cap:
                raise llm.LLMError(f"Simulation stopped: spend cap of ${self.cap:.2f} reached.")

    def add(self, usd: float):
        with self._lock:
            self.spent += usd


def live_ask(budget: Budget, record: dict | None = None):
    """An `ask` that calls OpenRouter through core/llm.py, tracks cost, and optionally records replies."""

    def ask(role: str, key: str, system: str, prompt: str) -> dict:
        budget.check()
        try:
            reply = None
            for attempt in range(2):  # one retry on invalid JSON
                try:
                    reply = llm.ask_json(
                        prompt, system=system, model=getattr(config, ROLE_MODEL[role]),
                        max_tokens=ROLE_MAX_TOKENS[role], temperature=openai.NOT_GIVEN,
                        extra_body={"reasoning": {"effort": ROLE_EFFORT[role], "exclude": True}, "usage": {"include": True}},
                    )
                    break
                except llm.LLMError as e:
                    if "valid JSON" not in str(e) or attempt == 1:
                        raise
                    _charge(budget, len(system) + len(prompt), ROLE_MAX_TOKENS[role])
        finally:
            _charge(budget, len(system) + len(prompt), ROLE_MAX_TOKENS[role])
        if record is not None:
            record[key] = reply
        return reply

    return ask


def _charge(budget: Budget, prompt_chars: int, max_tokens: int):
    u = llm.thread_usage()
    cost = getattr(u, "cost", None) if u is not None else None
    if cost is None and u is not None and getattr(u, "prompt_tokens", None) is not None:
        cost = (u.prompt_tokens * FALLBACK_PRICE[0] + u.completion_tokens * FALLBACK_PRICE[1]) / 1e6
    if cost is None:  # nothing reported: count a worst case
        cost = (prompt_chars / 3 * FALLBACK_PRICE[0] + max_tokens * FALLBACK_PRICE[1]) / 1e6
    budget.add(float(cost))


# ── Python side of VER: hard checks that need no model ─────────────────────────────────────────

def check_reactions(raw: list, cfg: dict) -> list[Reaction]:
    actors, spec = {a["id"]: a for a in cfg["actors"]}, cfg["params"]
    out = []
    for r in raw if isinstance(raw, list) else []:
        if not isinstance(r, dict):
            continue
        actor = actors.get(r.get("actor"))
        notes, verdict, shifts = [], "ok", {}
        if actor is None:
            verdict, notes = "rejected", [f"unknown actor '{r.get('actor')}'"]
        for k, v in (r.get("param_shifts") or {}).items():
            if k not in spec or k in cfg["company_levers"] and k not in (actor or {}).get("params", []):
                notes.append(f"dropped shift on '{k}' (not this actor's lever)")
                continue
            try:
                trip = [float(x) for x in (v if isinstance(v, list) else [v, v, v])][:3]
                trip += [trip[-1]] * (3 - len(trip))
            except (TypeError, ValueError):
                notes.append(f"dropped non-numeric shift on '{k}'")
                continue
            cap = spec[k]["max_shift"]
            if any(abs(x) > cap for x in trip):
                trip = [max(-cap, min(cap, x)) for x in trip]
                notes.append(f"'{k}' shift capped at ±{cap}")
                verdict = "qualified" if verdict == "ok" else verdict
            shifts[k] = sorted(trip)  # low <= base <= high
        if not str(r.get("because", "")).strip():
            verdict, notes = ("qualified" if verdict == "ok" else verdict), notes + ["no data citation"]
        out.append(Reaction(
            actor=r.get("actor", "?"), actor_name=(actor or {}).get("name", r.get("actor", "?")),
            side=(actor or {}).get("side", "outside"), action=str(r.get("action", "")),
            stance=int(max(-2, min(2, _num(r.get("stance"), 0)))), intensity=int(max(1, min(3, _num(r.get("intensity"), 1)))),
            because=str(r.get("because", "")), param_shifts=shifts, verdict=verdict, ver_note="; ".join(notes)))
    return out


def _num(x, default):
    try:
        return float(x)
    except (TypeError, ValueError):
        return default


def merge_verdicts(reactions: list[Reaction], ver: dict):
    """LLM VER may downgrade (ok -> qualified -> rejected), never upgrade a Python finding."""
    rank = {"ok": 0, "qualified": 1, "rejected": 2}
    by_actor = {v.get("actor"): v for v in (ver.get("verdicts") or []) if isinstance(v, dict)}
    for r in reactions:
        v = by_actor.get(r.actor)
        if v and v.get("verdict") in rank and rank[v["verdict"]] > rank[r.verdict]:
            r.verdict = v["verdict"]
        if v and v.get("note"):
            r.ver_note = "; ".join(x for x in (r.ver_note, str(v["note"])) if x)


def apply_shifts(cases: dict, shifts: dict, spec: dict, weight: float = 1.0):
    for k, (lo, base, hi) in shifts.items():
        for name, x in (("low", lo), ("base", base), ("high", hi)):
            cases[name][k] = cases[name].get(k, 0.0) + weight * x
    for name in cases:
        cases[name] = engine.clamp(cases[name], spec)


def company_shifts(coach: dict, alt: dict, cases: dict, cfg: dict) -> tuple[dict, list[str]]:
    """Keep only levers the company controls and the alternative's policy allows."""
    notes, out = [], {}
    for k, v in (coach.get("param_shifts") or {}).items():
        if k not in cfg["company_levers"]:
            notes.append(f"COACH tried to move '{k}', which the company does not control")
            continue
        if k == "reserve_released_m":
            p = cases["base"]
            fired = p["tariffs_end_probability_pct"] >= 70 or p["us_duty_rate_pct"] < 6
            if alt["levers"].get("reserve_m", 0) <= 0 or not fired:
                notes.append("reserve release blocked: no reserve, or no trigger has fired")
                continue
        if k == "local_assembly_share" and alt["id"] == "A":
            notes.append("local US assembly is outside alternative A's policy")
            continue
        try:
            trip = [float(x) for x in (v if isinstance(v, list) else [v, v, v])][:3]
        except (TypeError, ValueError):
            continue
        trip += [trip[-1]] * (3 - len(trip))
        cap = cfg["params"][k]["max_shift"]
        out[k] = sorted(max(-cap, min(cap, x)) for x in trip)
    return out, notes


def tripwire_flags(p: dict) -> list[str]:
    flags = []
    if p["brno_us_hours_weekly"] < 400:
        flags.append(f"Brno tripwire: {p['brno_us_hours_weekly']:.0f} h/week for US orders (< 400)")
    if p["us_renewal_rate_pct"] < 90:
        flags.append(f"Renewal tripwire: {p['us_renewal_rate_pct']:.0f}% (< 90%)")
    if p["us_duty_rate_pct"] >= 10:
        flags.append(f"Tariff tripwire: US duty {p['us_duty_rate_pct']:.1f}% (>= 10%)")
    if p["us_duty_rate_pct"] < 6:
        flags.append(f"Spearhead premise: US duty {p['us_duty_rate_pct']:.1f}% (< 6%, 'US tariffs stay high' not holding)")
    if p["tariffs_end_probability_pct"] >= 70:
        flags.append(f"Tariffs-end probability {p['tariffs_end_probability_pct']:.0f}% (>= 70%): release trigger")
    return flags


def broken_assumptions(p: dict) -> list[str]:
    """assumptions.csv statements checked against the final base-case parameters."""
    checks = [
        ("us-tariff", "US tariff on EU process equipment stays below 10%", p["us_duty_rate_pct"] < 10),
        ("brno-hours", "Brno gives at least 400 h a week to US orders", p["brno_us_hours_weekly"] >= 400),
        ("renewal-rate", "At least 90% of US service contracts renew", p["us_renewal_rate_pct"] >= 90),
        ("sea-demand", "SEA dosing-pump demand grows at least 8% a year", p["sea_market_growth_pct"] >= 8),
        ("us-tariffs-stay-high", "US tariffs on EU pumps stay high (duty >= 12%)", p["us_duty_rate_pct"] >= 12),
    ]
    return [f"{aid}: {text}" for aid, text, ok in checks if not ok]


# ── Prompt context ───────────────────────────────────────────────────────────────────────────

def _context(cfg, alt, rnd, event, cases, history, years, a_cases) -> str:
    state = engine.state_metrics(cases, alt["levers"], a_cases, vireon.constants(cfg["company"]), years)
    actors = [{k: a[k] for k in ("id", "name", "side", "brief", "params", "evidence")} for a in cfg["actors"]]
    params = {k: {"label": v["label"], "unit": v["unit"], "now": round(cases["base"][k], 2), "max_shift": v["max_shift"]}
              for k, v in cfg["params"].items()}
    return "\n\n".join([
        vireon.fact_sheet(cfg["company"]),
        f"## The move\n{cfg['move']}",
        f"## Alternative {alt['id']}: {alt['name']}\n{alt['summary']}\nCompany policy: {alt['policy']}",
        f"## Round {rnd['n']} ({rnd['period']}): {rnd['focus']}" + (f"\nEVENT THIS ROUND: {event}" if event else ""),
        "## World state now (engine output, base case)\n" + "\n".join(f"- {m.label}: {m.value} {m.unit}" for m in state),
        "## Parameters you may shift (deltas, within ±max_shift)\n" + json.dumps(params, indent=1),
        "## Actors\n" + json.dumps(actors, indent=1),
        "## Previous rounds\n" + (json.dumps(history, indent=1) if history else "(none, this is round 1)"),
    ])


# ── One alternative ────────────────────────────────────────────────────────────────────────────

def run_alternative(alt: dict, req: SimulationRequest, ask) -> AlternativeRun:
    cfg = vireon.config(req.company)
    spec, c, years = cfg["params"], vireon.constants(req.company), cfg["horizon_years"]
    a_cases = vireon.assumption_cases(req.assumptions, req.company)
    base = vireon.baseline_params(req.company)
    base["sea_market_growth_pct"] = a_cases["base"].get("sea_market_growth_pct", base["sea_market_growth_pct"])
    cases = {"low": {**base, "sea_market_growth_pct": a_cases["low"]["sea_market_growth_pct"]},
             "base": dict(base),
             "high": {**base, "sea_market_growth_pct": a_cases["high"]["sea_market_growth_pct"]}}
    run = AlternativeRun(id=alt["id"], name=alt["name"], policy=alt["policy"], rounds=[], outcome=[])
    history = []
    try:
        for rnd in cfg["rounds"][: req.rounds]:
            ev = rnd.get("event") if req.surprise else None
            if ev:
                for name in cases:
                    cases[name].update(ev["set"])
            event_text = ev["text"] if ev else None
            ctx = _context(cfg, alt, rnd, event_text, cases, history, years, a_cases)
            key = f"{alt['id']}:{rnd['n']}"

            gen = ask("gen", key + ":gen", prompts.load("srs_gen"), ctx)
            reactions = check_reactions(gen.get("reactions"), cfg)
            ver = ask("ver", key + ":ver", prompts.load("srs_ver"),
                      ctx + "\n\n## Reactions to verify\n" + json.dumps([r.__dict__ for r in reactions], indent=1))
            merge_verdicts(reactions, ver)
            for r in reactions:
                if r.verdict != "rejected":
                    apply_shifts(cases, r.param_shifts, spec, 1.0 if r.verdict == "ok" else 0.5)

            ctx2 = _context(cfg, alt, rnd, event_text, cases, history, years, a_cases)
            coach = ask("coach", key + ":coach", prompts.load("srs_coach"),
                        ctx2 + "\n\n## This round's verified reactions\n"
                        + json.dumps([{k: r.__dict__[k] for k in ("actor", "action", "verdict")} for r in reactions], indent=1))
            shifts, notes = company_shifts(coach, alt, cases, cfg)
            apply_shifts(cases, shifts, spec)

            flags = list(ver.get("flags") or []) + notes + tripwire_flags(cases["base"])
            state = engine.state_metrics(cases, alt["levers"], a_cases, c, years)
            response = {"action": str(coach.get("action", "")), "rationale": str(coach.get("rationale", "")), "param_shifts": shifts}
            run.rounds.append(Round(rnd["n"], rnd["period"], event_text, reactions, response, state, flags))
            history.append({"round": rnd["n"], "event": event_text,
                            "reactions": [{"actor": r.actor, "action": r.action, "verdict": r.verdict} for r in reactions],
                            "company_response": response["action"]})
    except llm.LLMError as e:
        run.error = f"Round {len(run.rounds) + 1}: {e}"
    except Exception as e:  # never crash the demo
        run.error = f"Round {len(run.rounds) + 1}: {type(e).__name__}: {e}"
    run.outcome = engine.state_metrics(cases, alt["levers"], a_cases, c, years)
    run.broken_assumptions = broken_assumptions(cases["base"])
    run.triggers = copy.deepcopy(cfg["triggers"])
    run._final = (cases["base"], alt["levers"], a_cases["base"])  # for break-even, not part of the contract
    return run


# ── Entry point ────────────────────────────────────────────────────────────────────────────────

def simulate(req: SimulationRequest, ask=None) -> SimulationResult:
    cfg = vireon.config(req.company)
    budget = Budget(config.SRS_MAX_COST_USD)
    record = {} if req.options.get("record") else None
    ask = ask or live_ask(budget, record)
    alts = [a for a in cfg["alternatives"] if a["id"] in req.alternatives]
    try:
        with ThreadPoolExecutor(max_workers=len(alts) or 1) as pool:
            runs = list(pool.map(lambda a: run_alternative(a, req, ask), alts))
    except Exception as e:  # noqa: BLE001
        return SimulationResult(move=cfg["move"], initial_state=vireon.initial_state(req.company), alternatives=[],
                                error=f"{type(e).__name__}: {e}", cost_usd=budget.spent)

    comparison = compare(runs, cfg, ask, req)
    contingencies = comparison.pop("contingencies", {}) or {}
    for r in runs:
        r.contingencies = [str(x) for x in contingencies.get(r.id, [])] if isinstance(contingencies, dict) else []
        r.__dict__.pop("_final", None)
    if record is not None:
        Path(req.options["record"]).write_text(json.dumps(record, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    errors = [r.error for r in runs if r.error]
    return SimulationResult(move=cfg["move"], initial_state=vireon.initial_state(req.company), alternatives=runs,
                            comparison=comparison, cost_usd=round(budget.spent, 3),
                            error="; ".join(errors) if errors and len(errors) == len(runs) else "")


def compare(runs: list[AlternativeRun], cfg: dict, ask, req: SimulationRequest) -> dict:
    """The engine ranks; the COMPARE role explains, and proposes contingencies per alternative."""
    c, years = vireon.constants(req.company), cfg["horizon_years"]
    ok = [r for r in runs if r.outcome]
    ranking = sorted(ok, key=lambda r: -next(m.value for m in r.outcome if m.key == "value_3y"))
    finals = {r.id: r._final for r in runs if hasattr(r, "_final")}
    # Break-even on paper: the alternatives' levers alone, before any reaction (where does the ranking flip?)
    breakeven = {}
    levers = {a["id"]: a["levers"] for a in cfg["alternatives"]}
    p0, a0 = vireon.baseline_params(req.company), vireon.assumption_cases(req.assumptions, req.company)["base"]
    if "A" in finals and "B" in finals:
        x = engine.breakeven("us_duty_rate_pct", 0, 25, 0.5, (p0, levers["A"], a0), (p0, levers["B"], a0), c, years)
        breakeven["On paper, B (US) beats A (SEA) when US duty is below"] = f"{x}%" if x is not None else "never in 0-25%"
        x = engine.breakeven("us_duty_rate_pct", 0, 25, 0.5, finals["A"], finals["B"], c, years)
        breakeven["After the simulated reactions, A vs B flip at US duty"] = f"{x}%" if x is not None else "no flip in 0-25% (one leads throughout)"
    summary = [{"id": r.id, "name": r.name, "error": r.error,
                "outcome": {m.key: [m.low, m.value, m.high] for m in r.outcome},
                "broken_assumptions": r.broken_assumptions,
                "rounds": [{"n": x.n, "event": x.event, "flags": x.flags,
                            "reactions": [f"{y.actor_name}: {y.action} [{y.verdict}]" for y in x.reactions],
                            "company_response": x.company_response["action"]} for x in r.rounds]} for r in runs]
    prompt = (f"## The move\n{cfg['move']}\n\n## Engine ranking (by {years}-year value, base case)\n"
              + ", ".join(r.id for r in ranking)
              + "\n\n## Break-even points\n" + json.dumps(breakeven)
              + "\n\n## Decision triggers available\n" + json.dumps(cfg["triggers"], indent=1)
              + "\n\n## Simulation results\n" + json.dumps(summary, indent=1))
    try:
        out = ask("compare", "compare", prompts.load("srs_compare"), prompt)
    except llm.LLMError as e:
        out = {"summary_md": f"Comparison narrative unavailable: {e}"}
    return {"ranking": [r.id for r in ranking], "breakeven": breakeven,
            "recommendation_md": str(out.get("recommendation_md", "")), "summary_md": str(out.get("summary_md", "")),
            "contingencies": out.get("contingencies", {})}
