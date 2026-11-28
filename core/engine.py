"""Deterministic SRS engine: parameters in, euros out. No LLM, no I/O.

Formulas and sources: drafts/pp-srs-quant-spec.md and data/vireon/srs_config.json.
The AI only shifts parameters (within bounds); every euro figure comes from here.
"""
from core.contract import Metric

M = 1_000_000


def clamp(params: dict, spec: dict) -> dict:
    """Keep every parameter inside its configured min/max."""
    return {k: min(max(v, spec[k]["min"]), spec[k]["max"]) if k in spec else v for k, v in params.items()}


def open_orders_margin_pct(c: dict, duty_pct: float, surcharge_pct: float = 0.0, protected_share: float = 0.0) -> float:
    """Margin % on the 11 open US separator orders (duty on list, 23% commission off revenue)."""
    lst = c["open_orders_list_eur"] * (1 + surcharge_pct / 100 * (1 - protected_share))
    net = lst * (1 - c["harbor_ridge_commission"])
    margin = net - c["open_orders_cogs_eur"] - duty_pct / 100 * lst
    return 100 * margin / net


def annual(p: dict, levers: dict, a: dict, c: dict) -> dict:
    """One year of margin (EUR) for the businesses the move touches, given parameters p."""
    d, s, pp = p["us_duty_rate_pct"] / 100, p["sep_surcharge_pct"] / 100, p["price_protection_share"]
    vol = p["us_volume_change_pct"] / 100
    local = max(p["local_assembly_share"], levers.get("local_assembly_share", 0.0))
    commission = c["harbor_ridge_commission"]

    # US separators
    lst = c["us_sep_net_eur"] / (1 - commission) * (1 + vol)
    billed = lst * (1 + s * (1 - pp))
    sep = billed * (1 - commission) - c["sep_cogs_ratio"] * lst - d * billed * (1 - local)

    # US pumps (+ share gained by US spend)
    us_spend = levers.get("spend_us_m", 0.0) + p["reserve_released_m"]
    us_market = c["us_pump_market_eur_2026"] * (1 + c["us_market_growth_pct"] / 100)
    us_gain_rev = (p["us_share_gain_pts"] + us_spend * a["us_pts_per_eur_m"]) / 100 * us_market
    pump_net = c["us_pump_net_eur"] * (1 + vol) + us_gain_rev
    pump_margin_pct = c["us_pump_margin_pct_at_15"] + c["margin_pts_per_duty_pt"] * (15 - p["us_duty_rate_pct"])
    pumps = pump_net * pump_margin_pct / 100

    # US service contracts
    service = c["us_service_value_due_eur"] * p["us_renewal_rate_pct"] / 100 * c["us_service_margin_pct"] / 100

    # Southeast Asia
    g = p["sea_market_growth_pct"] / 100
    sea_gain = p["sea_share_gain_pts"] + levers.get("spend_sea_m", 0.0) * a["sea_pts_per_eur_m"]
    sea_rev = c["sea_net_eur"] * (1 + g) + sea_gain / 100 * c["sea_pump_market_eur_2026"] * (1 + g)
    sea = sea_rev * c["sea_margin_pct"] / 100

    rebate = c["hr_growth_rebate"] * max(0.0, vol) * (c["us_sep_net_eur"] + c["us_pump_net_eur"])
    coverage = min(1.0, p["brno_us_hours_weekly"] * c["weeks_to_ship"] / c["open_orders_hours"])
    return {
        "us_separators": sep, "us_pumps": pumps, "us_service": service, "sea": sea,
        "total": sep + pumps + service + sea, "rebate": rebate,
        "spend": levers.get("spend_sea_m", 0.0) * M + us_spend * M,
        "orders_at_risk": c["open_orders_list_eur"] * (1 - coverage),
        "pump_margin_pct": pump_margin_pct, "sea_share_gain_pts": sea_gain,
    }


def value(p: dict, levers: dict, a: dict, c: dict, years: int) -> float:
    """Headline: multi-year margin of the touched businesses, net of spearhead spend and rebates (EUR)."""
    y = annual(p, levers, a, c)
    return years * (y["total"] - y["rebate"]) - y["spend"]


def state_metrics(cases: dict[str, dict], levers: dict, a: dict, c: dict, years: int, kind: str = "SIMULATED") -> list[Metric]:
    """Metrics for the base case, with low/high from the pessimistic/optimistic cases."""
    rows = {name: annual(p, levers, a[name], c) for name, p in cases.items()}
    vals = {name: value(p, levers, a[name], c, years) for name, p in cases.items()}

    def metric(key, label, unit, f, source):
        v = {name: f(name) for name in cases}
        lo, hi = min(v.values()), max(v.values())
        return Metric(key, label, round(v["base"], 2), unit, kind,
                      round(lo, 2) if lo != hi else None, round(hi, 2) if lo != hi else None, source)

    base = cases["base"]
    return [
        metric("value_3y", f"{years}-year margin net of spend", "EUR M", lambda n: vals[n] / M,
               "engine.value: US separators + pumps + service + SEA, minus spend and rebate"),
        metric("annual_margin", "Annual margin (touched businesses)", "EUR M", lambda n: rows[n]["total"] / M, "engine.annual"),
        metric("us_margin", "US margin (equipment + service)", "EUR M",
               lambda n: (rows[n]["us_separators"] + rows[n]["us_pumps"] + rows[n]["us_service"]) / M, "engine.annual"),
        metric("sea_margin", "SEA margin", "EUR M", lambda n: rows[n]["sea"] / M, "engine.annual"),
        metric("open_orders_margin_pct", "Margin on the 11 open US orders", "%",
               lambda n: open_orders_margin_pct(c, cases[n]["us_duty_rate_pct"], cases[n]["sep_surcharge_pct"],
                                                cases[n]["price_protection_share"]),
               "us_separator_orders_open.csv + duty/commission formula"),
        metric("orders_at_risk", "Open US orders at delivery risk (Brno)", "EUR M", lambda n: rows[n]["orders_at_risk"] / M,
               "Brno hours x 18 weeks vs 8,120 planned hours"),
        metric("us_renewal_rate_pct", "US service renewal rate", "%", lambda n: cases[n]["us_renewal_rate_pct"], "param"),
        metric("us_duty_rate_pct", "US duty rate", "%", lambda n: cases[n]["us_duty_rate_pct"], "param"),
        metric("us_volume_change_pct", "US equipment volume change", "%", lambda n: cases[n]["us_volume_change_pct"], "param"),
        metric("brno_us_hours_weekly", "Brno hours a week for US orders", "h/week", lambda n: cases[n]["brno_us_hours_weekly"], "param"),
        metric("sea_share_gain_pts", "SEA share gain", "pts", lambda n: rows[n]["sea_share_gain_pts"], "param + spend effect"),
        metric("spend", "Spearhead spend", "EUR M", lambda n: rows[n]["spend"] / M, "alternative levers"),
    ] if base else []


def breakeven(param: str, lo: float, hi: float, step: float, alt1: tuple, alt2: tuple, c: dict, years: int) -> float | None:
    """First value of `param` (scanning lo..hi) at which the better of alt1/alt2 changes.

    alt1/alt2 = (params, levers, assumptions). Returns None if one stays ahead over the whole range.
    """
    def ahead(x):
        v1 = value({**alt1[0], param: x}, alt1[1], alt1[2], c, years)
        v2 = value({**alt2[0], param: x}, alt2[1], alt2[2], c, years)
        return v2 >= v1

    start, x = ahead(lo), lo + step
    while x <= hi + 1e-9:
        if ahead(x) != start:
            return round(x, 2)
        x += step
    return None
