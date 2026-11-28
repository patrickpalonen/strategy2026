"""The Vireon data pack: config, constants, starting state and the fact sheet the AI roles see.

Another company = another folder with an srs_config.json and its CSVs (blueprint §1).
"""
import csv
import json
from functools import lru_cache
from pathlib import Path

from core.contract import Metric

DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@lru_cache(maxsize=None)
def config(company: str = "vireon") -> dict:
    return json.loads((DATA_DIR / company / "srs_config.json").read_text(encoding="utf-8"))


def read_csv(name: str, company: str = "vireon") -> list[dict]:
    with open(DATA_DIR / company / name, encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def constants(company: str = "vireon") -> dict:
    return {k: v["value"] for k, v in config(company)["constants"].items()}


def baseline_params(company: str = "vireon") -> dict:
    return {k: float(v["baseline"]) for k, v in config(company)["params"].items()}


def assumption_cases(selected: dict[str, str], company: str = "vireon") -> dict[str, dict]:
    """low/base/high cases. The user's choice per assumption sets the base case; low/high span the range."""
    spec = config(company)["assumptions"]
    base = {k: v[selected.get(k, "base")] for k, v in spec.items()}
    return {"low": {k: v["low"] for k, v in spec.items()}, "base": base, "high": {k: v["high"] for k, v in spec.items()}}


def initial_state(company: str = "vireon") -> list[Metric]:
    """Where the company stands today (FACT/DERIVED), shown on the Setup tab."""
    cfg = config(company)
    out = []
    for key in ("us_duty_rate_pct", "us_renewal_rate_pct", "brno_us_hours_weekly", "price_protection_share",
                "tariffs_end_probability_pct", "sea_market_growth_pct"):
        p = cfg["params"][key]
        out.append(Metric(key, p["label"], p["baseline"], p["unit"], p["kind"], source=p["source"]))
    c = constants(company)
    out += [
        Metric("open_orders", "Open US separator orders", c["open_orders_list_eur"] / 1e6, "EUR M", "FACT",
               source=cfg["constants"]["open_orders_list_eur"]["source"]),
        Metric("sea_revenue", "SEA revenue (last 12 months)", c["sea_net_eur"] / 1e6, "EUR M", "FACT",
               source=cfg["constants"]["sea_net_eur"]["source"]),
        Metric("us_equipment_revenue", "US equipment revenue (last 12 months)",
               round((c["us_sep_net_eur"] + c["us_pump_net_eur"]) / 1e6, 2), "EUR M", "FACT", source="revenue_margin_monthly.csv"),
        Metric("spearhead_budget", "Spearhead budget 2027", 6.0, "EUR M", "FACT", source="spearhead_budget.csv"),
    ]
    return out


def fact_sheet(company: str = "vireon") -> str:
    """Compact, citable context for the AI roles: decisions, assumptions, readings, incentives, events."""
    lines = ["# Company: " + config(company)["company_name"], f"Case date: {config(company)['case_date']}", ""]
    lines.append("## Open decisions and tripwires (decisions.csv)")
    for r in read_csv("decisions.csv", company):
        lines.append(f"- {r['decision_id']} ({r['status']}, owner {r['owner']}): {r['description']} "
                     f"Tripwire: {r['tripwire']} Status: {r['tripwire_status_2026_11_23']}")
    lines.append("\n## Load-bearing assumptions (assumptions.csv)")
    for r in read_csv("assumptions.csv", company):
        lines.append(f"- {r['assumption_id']}: {r['statement']} Latest: {r['latest_status'] or 'not read'}")
    lines.append("\n## Latest instrument readings (instrument_readings.csv)")
    for r in read_csv("instrument_readings.csv", company):
        lines.append(f"- {r['read_at']} {r['instrument_id']} = {r['value']} ({r['outcome']}): {r['rationale']}")
    lines.append("\n## 2027 incentive plan (incentive_plan_2027.csv)")
    for r in read_csv("incentive_plan_2027.csv", company):
        lines.append(f"- {r['component']} ({r['who']}): {r['terms']}")
    lines.append("\n## Spearhead proposal (spearhead_market_comparison.csv, spearhead_budget.csv)")
    for r in read_csv("spearhead_market_comparison.csv", company):
        lines.append(f"- {r['attribute']}: SEA {r['southeast_asia']} | US {r['united_states']}")
    lines.append("\n## Recent events (events_log.csv, last 12)")
    for r in read_csv("events_log.csv", company)[-12:]:
        lines.append(f"- {r['date']} [{r['category']}, {r['market']}] {r['event']}")
    return "\n".join(lines)
