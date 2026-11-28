"""SRS engine, data pack and orchestrator. Offline: no API calls."""
import pytest

from core import config, contract, engine, llm, mock, simulation, vireon
from core.contract import Metric, SimulationRequest, SimulationResult

C = vireon.constants()


def _sum(rows, col, cond=lambda r: True):
    return sum(float(r[col]) for r in rows if cond(r))


# ── The data pack reproduces the case facts ────────────────────────────────────

def test_constants_match_the_csvs():
    orders = vireon.read_csv("us_separator_orders_open.csv")
    assert len(orders) == 11
    assert _sum(orders, "order_value_eur_list") == C["open_orders_list_eur"] == 6_200_000
    assert _sum(orders, "cost_of_goods_ex_duty_eur") == C["open_orders_cogs_eur"]
    assert _sum(orders, "assembly_hours_planned") == C["open_orders_hours"]
    protected = _sum(orders, "order_value_eur_list", lambda r: r["price_protection_requested"] == "yes")
    assert round(protected / 6_200_000, 3) == vireon.baseline_params()["price_protection_share"]

    rev = [r for r in vireon.read_csv("revenue_margin_monthly.csv") if r["month"] >= "2025-12"]
    us = lambda pl: _sum(rev, "net_revenue_eur", lambda r: r["market"] == "United States" and r["product_line"] in pl)
    assert us({"Separators"}) == pytest.approx(C["us_sep_net_eur"], rel=0.01)
    assert us({"Dosing pumps", "Process pumps"}) == pytest.approx(C["us_pump_net_eur"], rel=0.01)
    sea = _sum(rev, "net_revenue_eur", lambda r: r["market"] == "Southeast Asia")
    assert sea == pytest.approx(C["sea_net_eur"], rel=0.01)

    q = {r["quarter"]: r for r in vireon.read_csv("us_service_renewals_quarterly.csv")}
    assert float(q["2026-Q3"]["renewal_rate_pct"]) == pytest.approx(84.2)
    assert sum(float(q[f"2026-Q{i}"]["annual_value_due_eur"]) for i in range(1, 5)) == C["us_service_value_due_eur"]

    brno = vireon.read_csv("brno_assembly_hours_weekly.csv")
    assert float(brno[-1]["assembly_hours_us_orders"]) == vireon.baseline_params()["brno_us_hours_weekly"] == 376


def test_open_orders_margin_31_to_18():
    """README / tariff brief: 31% at 5% duty, 18% at 15% duty."""
    assert engine.open_orders_margin_pct(C, 5) == pytest.approx(31.0, abs=0.05)
    assert engine.open_orders_margin_pct(C, 15) == pytest.approx(18.0, abs=0.05)


def test_lower_duty_raises_us_margin_and_clamp_holds_bounds():
    spec, p, a = vireon.config()["params"], vireon.baseline_params(), vireon.assumption_cases({})["base"]
    hi = engine.annual(p, {}, a, C)
    lo = engine.annual({**p, "us_duty_rate_pct": 2.0}, {}, a, C)
    assert lo["us_pumps"] > hi["us_pumps"] and lo["us_separators"] > hi["us_separators"]
    assert engine.clamp({"us_renewal_rate_pct": 140}, spec)["us_renewal_rate_pct"] == 100


def test_paper_breakeven_is_near_the_proposals_own_tripwire():
    cfg, p, a = vireon.config(), vireon.baseline_params(), vireon.assumption_cases({})["base"]
    lv = {x["id"]: x["levers"] for x in cfg["alternatives"]}
    x = engine.breakeven("us_duty_rate_pct", 0, 25, 0.5, (p, lv["A"], a), (p, lv["B"], a), C, 3)
    assert x is not None and 3 <= x <= 8  # decisions.csv: revisit if US duty falls below 5%


# ── Orchestrator ───────────────────────────────────────────────────────────────

def test_mock_replay_has_full_shape_and_labels():
    r = mock.simulate(SimulationRequest())
    assert isinstance(r, SimulationResult) and not r.error
    assert [a.id for a in r.alternatives] == ["A", "B", "C"]
    for a in r.alternatives:
        assert not a.error and len(a.rounds) == 3
        assert all(isinstance(m, Metric) and m.kind in ("FACT", "DERIVED", "ASSUMPTION", "AI_HYPOTHESIS", "SIMULATED")
                   for m in a.outcome + r.initial_state)
        assert a.rounds[1].event and a.triggers and a.contingencies
    assert sorted(r.comparison["ranking"]) == ["A", "B", "C"]
    assert r.comparison["summary_md"] and r.comparison["recommendation_md"]


def test_get_simulator_respects_use_mock(monkeypatch):
    monkeypatch.setattr(config, "USE_MOCK", True)
    assert contract.get_simulator().__module__ == "core.mock"
    monkeypatch.setattr(config, "USE_MOCK", False)
    assert contract.get_simulator().__module__ == "core.simulation"


def test_stubbed_llm_completes_3x3_rounds():
    calls = []

    def ask(role, key, system, prompt):
        calls.append(key)
        return {}

    r = simulation.simulate(SimulationRequest(), ask=ask)
    assert not r.error and all(len(a.rounds) == 3 for a in r.alternatives)
    assert len(calls) == 3 * 3 * 3 + 1  # GEN, VER, COACH per round per alternative + one COMPARE


def test_llm_failure_becomes_an_error_not_a_crash():
    def ask(role, key, system, prompt):
        raise llm.LLMError("boom")

    r = simulation.simulate(SimulationRequest(), ask=ask)
    assert r.error and all("boom" in a.error for a in r.alternatives)


def test_python_ver_rejects_caps_and_drops():
    cfg = vireon.config()
    out = simulation.check_reactions([
        {"actor": "nobody", "action": "x", "because": "y"},
        {"actor": "us_customers", "action": "x", "because": "", "param_shifts": {"us_renewal_rate_pct": [-40, -30, -20]}},
        {"actor": "sea_rival", "action": "x", "because": "y", "param_shifts": {"sep_surcharge_pct": 5}},
    ], cfg)
    assert out[0].verdict == "rejected"
    assert out[1].verdict == "qualified" and out[1].param_shifts["us_renewal_rate_pct"] == [-10, -10, -10]
    assert out[2].param_shifts == {}  # a rival can't move Vireon's surcharge


def test_reserve_release_needs_a_fired_trigger():
    cfg = vireon.config()
    alt_c = next(a for a in cfg["alternatives"] if a["id"] == "C")
    cases = {"base": vireon.baseline_params()}
    shifts, notes = simulation.company_shifts({"param_shifts": {"reserve_released_m": [2, 2, 2]}}, alt_c, cases, cfg)
    assert shifts == {} and notes
    cases["base"]["tariffs_end_probability_pct"] = 80
    shifts, _ = simulation.company_shifts({"param_shifts": {"reserve_released_m": [2, 2, 2]}}, alt_c, cases, cfg)
    assert shifts == {"reserve_released_m": [2.0, 2.0, 2.0]}


def test_budget_cap_stops_live_calls(monkeypatch):
    budget = simulation.Budget(0.5)
    budget.add(0.6)
    monkeypatch.setattr(llm, "ask_json", lambda *a, **k: pytest.fail("must not call the API over the cap"))
    with pytest.raises(llm.LLMError, match="spend cap"):
        simulation.live_ask(budget)("gen", "A:1:gen", "s", "p")


def test_live_ask_passes_role_settings_and_charges_cost(monkeypatch):
    seen = {}

    def fake_ask_json(prompt, system, model, **kw):
        seen.update(model=model, **kw)
        return {"reactions": []}

    class Usage:
        cost, prompt_tokens, completion_tokens = 0.02, 1000, 500

    monkeypatch.setattr(llm, "ask_json", fake_ask_json)
    monkeypatch.setattr(llm, "thread_usage", lambda: Usage())
    monkeypatch.setattr(config, "SRS_MODEL_VER", "x/ver-model")
    budget, record = simulation.Budget(3), {}
    assert simulation.live_ask(budget, record)("ver", "A:1:ver", "s", "p") == {"reactions": []}
    assert seen["model"] == "x/ver-model"
    assert seen["extra_body"]["reasoning"]["effort"] == "medium"  # VER never below medium
    assert budget.spent == pytest.approx(0.02) and record == {"A:1:ver": {"reactions": []}}
