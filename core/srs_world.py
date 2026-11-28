"""Authoritative world state for the multi-round Strategic Response Simulation (no LLM, no I/O).

    W(r+1) = T(W(r), A(r), R(r))

Agents only PROPOSE: RES proposes reactions, UPDATER proposes parameter changes, COACH proposes the next
action. This module validates those proposals, applies them exactly once, and recomputes every number with
core/engine.py. A change is identified by a unique id; the ledger of applied ids prevents double counting.
Delayed changes wait in `pending` until their round, then apply once.
"""
import copy
from dataclasses import asdict

from core import engine, simulation, vireon

ROUNDS = 5
PERIODS = ["Dec 2026 - Feb 2027", "Mar - May 2027", "Jun - Aug 2027", "Sep - Nov 2027", "Dec 2027 - Feb 2028"]
VERDICTS = ("PASS", "PASS WITH CONDITIONS", "FAIL")


def cfg(company: str = "vireon") -> dict:
    return vireon.config(company)


def _cases(assumptions: dict, company: str) -> tuple[dict, dict]:
    a = vireon.assumption_cases(assumptions, company)
    base = vireon.baseline_params(company)
    base["sea_market_growth_pct"] = a["base"].get("sea_market_growth_pct", base["sea_market_growth_pct"])
    return {"low": {**base, "sea_market_growth_pct": a["low"]["sea_market_growth_pct"]}, "base": dict(base),
            "high": {**base, "sea_market_growth_pct": a["high"]["sea_market_growth_pct"]}}, a


def metrics(world: dict) -> list[dict]:
    """Every number shown to people comes from here (engine.state_metrics on the current parameters)."""
    company = world.get("company", "vireon")
    a = vireon.assumption_cases(world.get("assumptions", {}), company)
    rows = engine.state_metrics(world["params"], {}, a, vireon.constants(company), cfg(company)["horizon_years"])
    return [asdict(m) for m in rows]


def initial_world(simulation_id: str, assumptions: dict | None = None, company: str = "vireon") -> dict:
    params, _ = _cases(assumptions or {}, company)
    w = {"simulation_id": simulation_id, "company": company, "round": 1, "period": PERIODS[0],
         "assumptions": dict(assumptions or {}), "params": params, "pending": [], "ledger": [],
         "commitments": [], "events": []}
    w["metrics"] = metrics(w)
    return w


# ── Validation of agent outputs (shape only; the meaning is VER's job) ─────────────────────────

REQUIRED = {
    "res": {"reactions": list},
    "updater": {"changes": list, "strategic_position": str},
    "gen": {"interpretation": str, "proposed_response": dict, "alternatives": list},
    "ver": {"verdict": str, "findings": list, "checks": list},
    "coach": {"assessment": str, "refined_response": dict, "leadership_summary": str},
    "comp": {"executive_summary_md": str, "strategic_recommendations_md": str, "simulation_comparison_md": str,
             "action_plan_md": str, "contingencies_and_risks_md": str, "opportunities_md": str, "monitoring_signals": list},
}


def validate(stage: str, out, simulation_id: str, round_no: int | None) -> str | None:
    """Returns a reason the output is unusable, else None. Stamps missing ids; rejects wrong ones."""
    if not isinstance(out, dict):
        return "not a JSON object"
    for k, want in (("simulation_id", simulation_id), ("round", round_no)):
        if want is None:
            continue
        if out.get(k) in (None, ""):
            out[k] = want
        elif str(out[k]) != str(want):
            return f"{k} is {out[k]!r}, expected {want!r}"
    for k, typ in REQUIRED[stage].items():
        if not isinstance(out.get(k), typ) or (typ is str and not out[k].strip()):
            return f"missing or wrong type: {k}"
    if stage == "res":
        if not out["reactions"]:
            return "no stakeholder reactions"
        ids = [r.get("id") for r in out["reactions"] if isinstance(r, dict)]
        if len(ids) != len(out["reactions"]) or None in ids or len(set(ids)) != len(ids):
            return "every reaction needs a unique id"
    if stage == "ver" and out["verdict"] not in VERDICTS:
        return f"verdict must be one of {VERDICTS}"
    if stage in ("gen", "coach"):
        resp = out["proposed_response" if stage == "gen" else "refined_response"]
        if not str(resp.get("action", "")).strip():
            return "the response needs an action"
    return None


# ── The transition T ──────────────────────────────────────────────────────────────────────────

def _triple(v):
    try:
        t = [float(x) for x in (v if isinstance(v, list) else [v, v, v])][:3]
    except (TypeError, ValueError):
        return None
    return sorted(t + [t[-1]] * (3 - len(t))) if t else None


def action_shifts(action: dict, round_no: int, spec: dict, levers: list) -> tuple[list[dict], list[str]]:
    """The approved action's own lever shifts as change records (company levers only, capped)."""
    out, notes = [], []
    for k, v in (action.get("param_shifts") or {}).items():
        delay = 0
        if isinstance(v, dict):
            delay, v = int(v.get("delay_rounds", 0) or 0), v.get("shift")
        if k not in levers:
            notes.append(f"action shift on '{k}' dropped: not a company lever")
            continue
        t = _triple(v)
        if t is None:
            notes.append(f"action shift on '{k}' dropped: not numeric")
            continue
        cap = spec[k]["max_shift"]
        out.append({"id": f"ACT-{round_no}-{k}", "source": f"ACT-{round_no}", "param": k,
                    "shift": [max(-cap, min(cap, x)) for x in t], "effective_round": round_no + max(0, delay),
                    "rationale": "direct effect of the approved company action", "basis": "ACTION"})
    return out, notes


def apply_transition(world: dict, action: dict, res: dict, upd: dict, event: dict | None = None) -> tuple[dict, dict]:
    """W(r+1) = T(W(r), A(r), R(r)). Returns (new world, transition record). Never mutates `world`."""
    c = cfg(world.get("company", "vireon"))
    spec, levers = c["params"], c["company_levers"]
    actors = {a["id"]: a for a in c["actors"]}
    r = world["round"]
    new = copy.deepcopy(world)
    applied, deferred, rejected = [], [], []
    ledger, seen_pairs = set(world["ledger"]), set()
    reactions = {x["id"]: x for x in res.get("reactions", []) if isinstance(x, dict)}

    def take(ch: dict, kind: str):
        """Validate one change, then apply it now or defer it. Rejections are recorded, never silent."""
        cid, param, src = str(ch.get("id", "")), ch.get("param"), str(ch.get("source", ""))
        why = None
        if not cid or cid in ledger:
            why = "missing id, or already applied (double counting)"
        elif param not in spec:
            why = f"unknown parameter '{param}'"
        elif (src, param) in seen_pairs:
            why = f"second change from {src} on {param} this round (double counting)"
        elif kind == "reaction":
            rx = reactions.get(src)
            actor = actors.get((rx or {}).get("actor"))
            if rx is None:
                why = f"source '{src}' is not a reaction of this round"
            elif actor is None or param not in actor["params"]:
                why = f"{(rx or {}).get('actor')} cannot move '{param}'"
        elif kind == "action" and param not in levers:
            why = f"'{param}' is not a company lever"
        t = _triple(ch.get("shift"))
        if why is None and t is None:
            why = "shift is not numeric"
        if why:
            rejected.append({**ch, "reason": why})
            return
        cap = spec[param]["max_shift"]
        if any(abs(x) > cap for x in t):
            t = [max(-cap, min(cap, x)) for x in t]
            ch = {**ch, "note": f"capped at ±{cap}"}
        try:
            eff = int(ch.get("effective_round") or r)
        except (TypeError, ValueError):
            eff = r
        rec = {**ch, "id": cid, "shift": t, "effective_round": max(eff, r), "created_round": r}
        seen_pairs.add((src, param))
        ledger.add(cid)
        if rec["effective_round"] > r:
            new["pending"].append(rec)
            deferred.append(rec)
        else:
            simulation.apply_shifts(new["params"], {param: t}, spec)
            applied.append(rec)

    # 1. Delayed consequences whose time has come (each applies once, then leaves `pending`).
    due = [p for p in new["pending"] if p["effective_round"] <= r]
    new["pending"] = [p for p in new["pending"] if p["effective_round"] > r]
    for p in due:
        simulation.apply_shifts(new["params"], {p["param"]: p["shift"]}, spec)
        applied.append({**p, "matured": True})

    # 2. External event scripted for this round (optional, from srs_config.json rounds).
    if event:
        eid = f"EVT-{r}"
        if eid not in ledger:
            for name in new["params"]:
                new["params"][name].update(event.get("set", {}))
            ledger.add(eid)
            applied.append({"id": eid, "source": "external", "param": ",".join(event.get("set", {})),
                            "rationale": event.get("text", ""), "basis": "EVENT"})

    # 3. The company's action, exactly once: its approved shifts, else UPDATER's quantification of it.
    shifts, notes = action_shifts(action, r, spec, levers)
    if not shifts:
        shifts = [{**x, "source": f"ACT-{r}", "id": x.get("id") or f"ACT-{r}-{x.get('param')}"}
                  for x in (upd.get("action_effects") or []) if isinstance(x, dict)]
    for ch in shifts:
        take({**ch, "source": f"ACT-{r}"}, "action")

    # 4. Consequences of the stakeholder reactions.
    for ch in upd.get("changes") or []:
        if isinstance(ch, dict):
            if str(ch.get("source", "")).startswith("ACT-"):
                rejected.append({**ch, "reason": "action effects belong in action_effects (applied once)"})
            else:
                take(ch, "reaction")

    new["ledger"] = sorted(ledger)
    new["metrics"] = metrics(new)
    new["commitments"].append({"round": r, "action": action.get("text", "")})
    new["events"] += [{"id": x["id"], "round": r, "source": x.get("source"), "param": x.get("param"),
                       "shift": x.get("shift"), "why": str(x.get("rationale", ""))[:200]} for x in applied]
    before = {m["key"]: m for m in world["metrics"]}
    deltas = [{"key": m["key"], "label": m["label"], "unit": m["unit"], "before": before[m["key"]]["value"],
               "after": m["value"], "change": round(m["value"] - before[m["key"]]["value"], 3),
               "low": m["low"], "high": m["high"]}
              for m in new["metrics"] if m["key"] in before and m["value"] != before[m["key"]]["value"]]
    transition = {"simulation_id": world["simulation_id"], "round": r, "applied": applied, "deferred": deferred,
                  "rejected": rejected, "notes": notes, "metric_changes": deltas,
                  "flags": simulation.tripwire_flags(new["params"]["base"]),
                  "broken_assumptions": simulation.broken_assumptions(new["params"]["base"])}
    return new, transition


def advance(world: dict) -> dict:
    """The accepted end-of-round world becomes the start of the next round (never a reset)."""
    nxt = copy.deepcopy(world)
    nxt["round"] = world["round"] + 1
    nxt["period"] = PERIODS[min(nxt["round"], ROUNDS) - 1]
    return nxt


# ── Compact views for prompts and for the frontend ──────────────────────────────────────────

def brief(world: dict, compact: bool = False) -> dict:
    """What an agent needs to know about the world, without the full history.
    compact=True drops labels and the event log (for agents that get the transition separately)."""
    spec = cfg(world.get("company", "vireon"))["params"]
    if compact:
        return {"round": world["round"], "period": world["period"],
                "parameters_now": {k: round(v, 3) for k, v in world["params"]["base"].items()},
                "metrics": {m["key"]: [m["value"], m["unit"], m["low"], m["high"]] for m in world["metrics"]},
                "metric_format": "key: [base, unit, low, high]",
                "pending_consequences": [f"{p['id']} ({p.get('source')}) {p['param']} {p['shift']} in round {p['effective_round']}"
                                         for p in world["pending"]],
                "commitments": world["commitments"][-2:]}
    return {
        "round": world["round"], "period": world["period"],
        "parameters": {k: {"label": spec[k]["label"], "unit": spec[k]["unit"], "now": round(v, 3),
                           "max_shift_per_change": spec[k]["max_shift"]} for k, v in world["params"]["base"].items()},
        "metrics": [{k: m[k] for k in ("key", "label", "value", "unit", "low", "high")} for m in world["metrics"]],
        "pending_consequences": [{k: p.get(k) for k in ("id", "source", "param", "shift", "effective_round", "rationale")}
                                 for p in world["pending"]],
        "commitments": world["commitments"],
        "recent_events": world["events"][-12:],
    }


def quantitative_results(initial: dict, finals: list[dict]) -> dict:
    """Initial vs final values, per-round changes and cumulative effects, all from the engine."""
    keys = [m["key"] for m in initial["metrics"]]
    seq = [initial] + finals
    out = []
    for k in keys:
        vals = [next(m for m in w["metrics"] if m["key"] == k) for w in seq]
        out.append({"key": k, "label": vals[0]["label"], "unit": vals[0]["unit"], "initial": vals[0]["value"],
                    "final": vals[-1]["value"], "cumulative_change": round(vals[-1]["value"] - vals[0]["value"], 3),
                    "per_round": [{"round": i + 1, "value": v["value"], "low": v["low"], "high": v["high"],
                                   "change": round(v["value"] - vals[i]["value"], 3)} for i, v in enumerate(vals[1:])],
                    "method": vals[0]["source"], "kind": "SIMULATED (engine on agent-proposed, validated shifts)"})
    # Reconciliation: the per-round changes must add up to initial -> final.
    for row in out:
        row["reconciles"] = abs(sum(p["change"] for p in row["per_round"]) - row["cumulative_change"]) < 1e-6
    return {"simulation_id": initial["simulation_id"], "metrics": out,
            "applied_change_ids": finals[-1]["ledger"] if finals else [],
            "pending_beyond_horizon": finals[-1]["pending"] if finals else []}
