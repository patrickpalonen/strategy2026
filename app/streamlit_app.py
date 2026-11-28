"""Streamlit UI: Strategic Response Simulation (SRS). Owned by Workstream B.
Talks to core ONLY via core.contract and core.config. Never display secrets;
use config.openrouter_key_is_set() for status. Tabs: Setup / Rehearsal / Compare & decide."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))  # make `core` importable

import altair as alt
import pandas as pd
import streamlit as st

from core import config
from core.contract import SimulationRequest, get_simulator

st.set_page_config(page_title="Strategic Response Simulation", layout="wide")

CFG = json.loads((ROOT / "data" / "vireon" / "srs_config.json").read_text(encoding="utf-8"))
KIND_COLOR = {"FACT": "blue", "DERIVED": "violet", "ASSUMPTION": "orange", "AI_HYPOTHESIS": "red", "SIMULATED": "green"}
STANCE = {-2: ("Hostile", "red"), -1: ("Resists", "orange"), 0: ("Neutral", "gray"), 1: ("Supports", "blue"), 2: ("Strong support", "green")}
VERDICT = {"ok": ("✓ verified", "green"), "qualified": ("~ qualified", "orange"), "rejected": ("✗ rejected", "red")}
TRACKED = ["value_3y", "us_renewal_rate_pct", "brno_us_hours_weekly", "sea_share_gain_pts", "us_volume_change_pct"]


def tag(text: str, color: str) -> str:
    return f":{color}-background[{text}]"


def fmt(m) -> str:
    if m.unit == "EUR M":
        return f"€{m.value:,.1f}M"
    v = f"{m.value:,.2f}".rstrip("0").rstrip(".")
    return f"{v}%" if m.unit == "%" else f"{v} {m.unit}"


def metric_range(m) -> str:
    return f"range {m.low:g}–{m.high:g}" if m.low is not None and m.high is not None and m.low != m.high else ""


def run(mock: bool) -> None:
    req = SimulationRequest(
        assumptions={k: st.session_state.get(f"as_{k}", "base") for k in CFG["assumptions"]},
        surprise=st.session_state.get("surprise", True),
    )
    with st.spinner("Rehearsing three rounds for each alternative…"):
        st.session_state.result = get_simulator(mock=mock)(req)


# ── Sidebar ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.header("Settings")
    mock = st.toggle("Replay recorded run (no API calls)", value=config.USE_MOCK)
    if not mock:
        st.warning("Live mode makes paid LLM calls. Run it only when the team has agreed.")
    st.caption("OpenRouter key: " + ("✅ set" if config.openrouter_key_is_set() else "❌ not set (replay only)"))
    st.divider()
    st.markdown("**Number labels**")
    st.markdown("  \n".join(tag(k, c) for k, c in KIND_COLOR.items()))
    st.caption("Python computes every €. The AI only proposes bounded parameter shifts, each citing the data.")

if "result" not in st.session_state and mock:
    run(mock=True)  # the replay is instant and free, so the demo opens with numbers on screen

st.title("Strategic Response Simulation")
st.caption(f"{CFG['company_name']} · case date {CFG['case_date']} · **rehearsal, not forecast**")

res = st.session_state.get("result")
setup, rehearsal, compare = st.tabs(["① Setup", "② Rehearsal", "③ Compare & decide"])

# ── Tab 1: Setup ─────────────────────────────────────────────────────────────
with setup:
    st.subheader("The move under pressure")
    st.info(CFG["move"])

    if res and res.initial_state:
        st.markdown("**Where Vireon stands today**")
        cols = st.columns(5)
        for i, m in enumerate(res.initial_state):
            with cols[i % 5]:
                st.metric(m.label, fmt(m), help=m.source)
                st.caption(tag(m.kind, KIND_COLOR[m.kind]))

    st.markdown("**Three alternatives to rehearse**")
    for col, a in zip(st.columns(len(CFG["alternatives"])), CFG["alternatives"]):
        with col.container(border=True):
            st.markdown(f"#### {a['id']} · {a['name']}")
            st.write(a["summary"])
            st.caption(f"Source: {a['source']}")

    st.markdown("**Assumptions** " + tag("ASSUMPTION", "orange"))
    for col, (k, a) in zip(st.columns(len(CFG["assumptions"])), CFG["assumptions"].items()):
        with col:
            st.segmented_control(a["label"], ["low", "base", "high"], default="base", key=f"as_{k}", help=a["basis"])
            st.caption(f"low {a['low']:g} · base {a['base']:g} · high {a['high']:g}")

    surprise_event = next((r["event"] for r in CFG["rounds"] if r.get("event")), None)
    if surprise_event:
        st.toggle(f"Inject the round-2 surprise: {surprise_event['text']}", value=True, key="surprise", help=surprise_event["source"])

    if st.button("Run rehearsal", type="primary"):
        run(mock=mock)
        res = st.session_state.result
        if not res.error:
            st.success("Done. Open ② Rehearsal or ③ Compare & decide.")

    if res and res.error:
        st.error(res.error)
    elif res and res.cost_usd:
        st.caption(f"LLM cost of this run: ${res.cost_usd:.2f}")

# ── Tab 2: Rehearsal ─────────────────────────────────────────────────────────
with rehearsal:
    if not res or res.error or not res.alternatives:
        st.info("Run the rehearsal in ① Setup first.")
    else:
        names = {a.id: f"{a.id} · {a.name}" for a in res.alternatives}
        alt_id = st.radio("Alternative", list(names), format_func=names.get, horizontal=True)
        run_ = next(a for a in res.alternatives if a.id == alt_id)
        st.caption(f"Company policy: {run_.policy}")
        if run_.error:
            st.error(run_.error)

        prev = {m.key: m for m in res.initial_state}
        for rnd in run_.rounds:
            with st.container(border=True):
                st.markdown(f"### Round {rnd.n} · {rnd.period}")
                if rnd.event:
                    st.warning(f"⚡ {rnd.event}")

                for i in range(0, len(rnd.reactions), 3):
                    for col, r in zip(st.columns(3), rnd.reactions[i:i + 3]):
                        stance, s_color = STANCE.get(r.stance, (str(r.stance), "gray"))
                        verdict, v_color = VERDICT.get(r.verdict, (r.verdict, "gray"))
                        with col.container(border=True):
                            st.markdown(f"**{r.actor_name}**  \n{tag(r.side, 'gray')} {tag(stance, s_color)} {'●' * r.intensity}{'○' * (3 - r.intensity)}")
                            st.write(r.action)
                            st.caption(f"Because: {r.because}")
                            st.markdown(tag(verdict, v_color) + (f" {r.ver_note}" if r.ver_note else ""))

                cr = rnd.company_response or {}
                if cr.get("action"):
                    st.success(f"**Vireon responds:** {cr['action']}  \n_{cr.get('rationale', '')}_")

                state = {m.key: m for m in rnd.state}
                shown = [k for k in TRACKED if k in state]
                for col, k in zip(st.columns(len(shown) or 1), shown):
                    m, before = state[k], prev.get(k)
                    delta = round(m.value - before.value, 2) if before else None
                    col.metric(m.label, fmt(m), delta=delta, help=metric_range(m) or m.source)
                prev = {**prev, **state}

                for f in rnd.flags:
                    st.caption(f"🚩 {f}")

# ── Tab 3: Compare & decide ──────────────────────────────────────────────────
with compare:
    if not res or res.error or not res.alternatives:
        st.info("Run the rehearsal in ① Setup first.")
    else:
        comp = res.comparison or {}
        ranking = comp.get("ranking", [])
        if ranking:
            st.markdown("**Ranking:** " + "  →  ".join(f"**{r}**" for r in ranking))
        if comp.get("summary_md"):
            st.markdown(comp["summary_md"])

        rows = []
        for a in res.alternatives:
            m = next((m for m in a.outcome if m.key == "value_3y"), None)
            if m:
                rows.append({"alternative": f"{a.id} · {a.name}", "base": m.value,
                             "low": m.low if m.low is not None else m.value, "high": m.high if m.high is not None else m.value})
        if rows:
            st.markdown("**3-year margin net of spend (€M)** " + tag("SIMULATED", "green") + " · dot = base case, line = low–high")
            df = pd.DataFrame(rows)
            base = alt.Chart(df).encode(
                y=alt.Y("alternative:N", title=None, sort=None, axis=alt.Axis(labelLimit=320, labelFontSize=13)),
                color=alt.Color("alternative:N", legend=None),
            )
            chart = base.mark_rule(strokeWidth=4, opacity=0.6).encode(
                x=alt.X("low:Q", title="€M", scale=alt.Scale(zero=False)), x2="high:Q"
            ) + base.mark_circle(size=260, opacity=1).encode(x="base:Q", tooltip=["alternative", "base", "low", "high"]) + \
                base.mark_text(dy=-16, fontSize=13).encode(x="base:Q", text=alt.Text("base:Q", format=".1f"))
            st.altair_chart(chart.properties(height=220), use_container_width=True)

        if comp.get("recommendation_md"):
            with st.container(border=True):
                st.markdown(comp["recommendation_md"])

        if comp.get("breakeven"):
            st.markdown("**Break-even**")
            for k, v in comp["breakeven"].items():
                st.markdown(f"- {k}: **{v}**")

        for col, a in zip(st.columns(len(res.alternatives)), res.alternatives):
            with col.container(border=True):
                st.markdown(f"#### {a.id} · {a.name}")
                for m in a.outcome[:4]:
                    st.metric(m.label, fmt(m), help=metric_range(m) or m.source)
                if a.broken_assumptions:
                    st.markdown("**Assumptions that broke**")
                    st.markdown("\n".join(f"- {b}" for b in a.broken_assumptions))
                if a.contingencies:
                    st.markdown("**Contingencies**")
                    st.markdown("\n".join(f"- {c}" for c in a.contingencies))

        triggers = {t["instrument_id"]: t for a in res.alternatives for t in a.triggers}
        if triggers:
            st.markdown("**Triggers to watch** (instrument → threshold → action)")
            st.dataframe(pd.DataFrame(list(triggers.values()))[["signal", "instrument_id", "threshold", "action"]],
                         hide_index=True, use_container_width=True)
