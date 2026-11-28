"""Leadership UI: type a strategic move, press "Get insight".

Routes the request exactly like `agent-run "<action>"` in Claude Code (.claude/skills/srs-simulation):
it starts `python -m agents.sim auto "<action>"` in the background (six Maritime agents, five rounds,
then COMP-AGENT) and reads the records it writes to simulation_rounds/<id>/ and outputs/<id>/.
It stops for a person on the same events: PAUSED (verifier failed twice), INTERRUPTED, or the spend cap.

Owned by Workstream B. Imports nothing from core except config. Never displays a key.
"""
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))  # make `core` importable

import altair as alt
import pandas as pd
import streamlit as st

from core import config

SIM_DIR, OUT_DIR, RUN_DIR = ROOT / "simulation_rounds", ROOT / "outputs", ROOT / "data" / "cache" / "agent-run"
ROUNDS = 5
STAGES = [  # (file the stage writes, what the leader sees while it runs)
    ("stakeholder_responses.json", "Stakeholders are reacting"),
    ("world_state_update.json", "Updating the world state"),
    ("company_response.json", "Drafting the company response"),
    ("verification_report.json", "Verifying the numbers"),
    ("coach_assessment.json", "Coaching the response"),
]
EXAMPLES = {
    "US tariff surcharge": "Introduce a 12% surcharge on US separator orders to offset the new US import tariffs.",
    "Southeast Asia push": "Commit the EUR 6M 2027 spearhead budget to Southeast Asia while US prices stay on hold.",
    "US final assembly": "Move US separator final assembly from Brno to the United States during 2027.",
}
KPIS = ["value_3y", "annual_margin", "orders_at_risk", "us_renewal_rate_pct"]
LOWER_IS_BETTER = {"orders_at_risk"}

st.set_page_config(page_title="Strategic Insight", page_icon="◆", layout="centered", initial_sidebar_state="collapsed")
st.markdown("""
<style>
#MainMenu, footer, [data-testid="stAppDeployButton"], [data-testid="stSidebarCollapsedControl"] {display: none;}
header[data-testid="stHeader"] {background: transparent;}
.block-container {max-width: 920px; padding-top: 3.2rem; padding-bottom: 4rem;}
.eyebrow {color: #2563EB; font-size: .78rem; font-weight: 700; letter-spacing: .16em; text-transform: uppercase;}
.hero h1 {font-size: 2.55rem; line-height: 1.15; font-weight: 750; color: #0B1F3A; margin: .35rem 0 .5rem; padding: 0;}
.hero p {color: #475A7A; font-size: 1.08rem; margin: 0 0 1.4rem;}
div[data-testid="stForm"] [data-testid="stTextInputRootElement"] {height: 3.45rem; border-radius: 14px;
    border: 1px solid #C9D6EE; background: #FFFFFF; box-shadow: 0 8px 28px rgba(29, 78, 216, .08);}
div[data-testid="stForm"] [data-testid="stTextInputRootElement"]:focus-within {border-color: #1D4ED8;}
div[data-testid="stForm"] [data-testid="stTextInputField"] {height: 100%; font-size: 1.08rem; padding-left: 1.1rem;}
button[data-testid^="stBaseButton-primary"] {height: 3.45rem; border-radius: 14px; border: 0; font-weight: 650;
    font-size: 1.02rem; background: linear-gradient(135deg, #1D4ED8, #3B82F6); box-shadow: 0 8px 22px rgba(29, 78, 216, .28);}
button[data-testid^="stBaseButton-primary"]:hover {background: linear-gradient(135deg, #1E40AF, #2563EB);}
[data-testid="stMetric"] {background: #FFFFFF; border: 1px solid #E1E8F5; border-radius: 14px; padding: 14px 16px;}
[data-testid="stMetricLabel"] p {color: #5B6B88; font-size: .82rem;}
.card {background: #FFFFFF; border: 1px solid #E1E8F5; border-radius: 16px; padding: 18px 22px; margin-bottom: 14px;}
.card .label {color: #5B6B88; font-size: .74rem; font-weight: 700; letter-spacing: .12em; text-transform: uppercase;}
.card .text {color: #0B1F3A; font-size: 1.04rem; margin-top: 4px;}
.insight {background: linear-gradient(135deg, #0B1F3A 0%, #1E3A8A 55%, #2563EB 100%); color: #FFFFFF;
    border-radius: 18px; padding: 26px 30px; margin: 6px 0 18px; box-shadow: 0 14px 40px rgba(11, 31, 58, .25);}
.insight .label {color: #BFD3FF; font-size: .74rem; font-weight: 700; letter-spacing: .14em; text-transform: uppercase;}
.insight .text {font-size: 1.32rem; line-height: 1.45; font-weight: 600; margin-top: 8px;}
.steps {display: flex; gap: 8px; margin: 10px 0 6px;}
.step {flex: 1; text-align: center; border-radius: 10px; padding: 9px 4px; font-size: .8rem; font-weight: 600;
    background: #EEF2FA; color: #7A8AA6; border: 1px solid #E1E8F5;}
.step.done {background: #DBE7FF; color: #1E3A8A; border-color: #BFD3FF;}
.step.now {background: #1D4ED8; color: #FFFFFF; border-color: #1D4ED8;}
.muted {color: #6B7A94; font-size: .86rem;}
</style>
""", unsafe_allow_html=True)


# ── Files written by agents.sim ─────────────────────────────────────────────────────────────

def read_json(path: Path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def read_md(path: Path) -> str:
    try:
        text = path.read_text(encoding="utf-8")
    except OSError:
        return ""
    return re.sub(r"^<!--.*?-->\s*", "", text, flags=re.S).strip()  # drop the provenance comment


def round_md(sim: str, n: int) -> str:
    """round_summary.md with its headings shrunk to fit inside an expander."""
    text = read_md(SIM_DIR / sim / f"round_{n:02d}" / "round_summary.md")
    return re.sub(r"(?m)^(#{1,3}) ", lambda h: "#" * (len(h.group(1)) + 3) + " ", text)


def manifest(sim: str) -> dict:
    return read_json(SIM_DIR / sim / "manifest.json") or {}


def action_of(sim: str) -> str:
    return (read_json(SIM_DIR / sim / "simulation_config.json") or {}).get("initial_action", "")


def has_insight(sim: str) -> bool:
    return (OUT_DIR / sim / "executive_summary.md").exists()


def recent_insights(limit: int = 4) -> list[str]:
    sims = sorted((p.name for p in SIM_DIR.glob("srs-*") if has_insight(p.name)), reverse=True)
    return (sorted(sims, key=lambda s: s.endswith("-mock")))[:limit]  # live runs before rehearsals


def progress(sim: str) -> tuple[int, str, int]:
    """(stages done out of 26, what is happening now, current round)."""
    done, now, current = 0, "", 1
    for n in range(1, ROUNDS + 1):
        rd = SIM_DIR / sim / f"round_{n:02d}"
        for f, label in STAGES:
            if (rd / f).exists():
                done += 1
            elif not now:
                now, current = f"Round {n} of {ROUNDS} · {label}", n
    if manifest(sim).get("status") == "compared":
        done += 1
    return done, now or "Comparing all five rounds", current if now else ROUNDS + 1


# ── Background agent-run (same command as Claude Code) ──────────────────────────────────────

@st.cache_resource
def processes() -> dict:
    return {}  # log name -> Popen, shared across reruns and browser sessions of this server


@st.cache_data(ttl=60, show_spinner=False)
def maritime_connected() -> bool:
    """Free local check; the CLI reads MARITIME_TOKEN (from .env) or its saved login."""
    try:
        return subprocess.run(["maritime", "whoami", "--json"], capture_output=True, timeout=15).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def launch(*argv: str) -> None:
    RUN_DIR.mkdir(parents=True, exist_ok=True)
    name = time.strftime("%Y%m%dT%H%M%S") + ".log"
    env = {**os.environ, "PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8"}
    kw = {"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt" else {"start_new_session": True}
    with open(RUN_DIR / name, "w", encoding="utf-8") as log:
        processes()[name] = subprocess.Popen([sys.executable, *argv], cwd=ROOT, stdout=log, stderr=subprocess.STDOUT, env=env, **kw)
    st.query_params["run"] = name


def agent_run(*args: str) -> None:
    launch("-m", "agents.sim", "auto", *args)


def log_text(name: str) -> str:
    try:
        return (RUN_DIR / name).read_text(encoding="utf-8")
    except OSError:
        return ""


def run_state(name: str) -> str:
    """running | done | stopped | error."""
    text = log_text(name)
    if "AGENT-RUN DONE" in text:
        return "done"
    if "AGENT-RUN STOPPED" in text:
        return "stopped"
    proc = processes().get(name)
    if proc is not None and proc.poll() is None:
        return "running"
    if proc is None:  # the app restarted while a run was going: trust the manifest
        sim = sim_of(name)
        return "running" if sim and manifest(sim).get("status") in ("running", "ready", "awaiting_approval", "complete") else "error"
    return "error"


def sim_of(name: str) -> str | None:
    m = re.search(r"Simulation (srs-\S+) initialised", log_text(name))
    return m.group(1) if m else st.query_params.get("sim")


def reset() -> None:
    st.query_params.clear()
    st.session_state.pop("confirm", None)


def fmt(value: float, unit: str) -> str:
    if unit == "EUR M":
        return f"€{value:,.1f}M"
    return f"{value:,.1f}%" if unit == "%" else f"{value:,.4g} {unit}"


# ── Views ───────────────────────────────────────────────────────────────────────────────────

def hero() -> None:
    st.markdown("""<div class="hero"><div class="eyebrow">Vireon · Strategic Response Simulation</div>
<h1>What strategic move are you weighing?</h1>
<p>Six AI agents rehearse how customers, rivals, partners and your own organisation respond over five quarters,
check every number, and tell you what to do next.</p></div>""", unsafe_allow_html=True)


def ask() -> None:
    with st.form("ask", border=False):
        left, right = st.columns([5, 1.25], vertical_alignment="bottom")
        left.text_input("Strategic move", key="q", label_visibility="collapsed",
                        placeholder="e.g. Introduce a 12% surcharge on US separator orders to offset tariffs")
        submitted = right.form_submit_button("Get insight", type="primary", use_container_width=True)

    c1, c2 = st.columns([5, 1.25])
    with c1:
        st.pills("Try", list(EXAMPLES), key="example", label_visibility="collapsed",
                 on_change=lambda: st.session_state.update(q=EXAMPLES.get(st.session_state.example) or st.session_state.q))
    with c2.popover("Options", use_container_width=True):
        st.radio("Mode", ["Live agents", "Free rehearsal"], key="mode", index=1 if config.USE_MOCK else 0,
                 captions=["Six Maritime agents · about $5, capped at $15 · 45–75 min", "Mock replies · free · seconds"])
        st.text_input("Objective (optional)", key="objective", placeholder="Default: protect 3-year margin and position")
        st.toggle("Include the scripted tariff-deal surprise", key="surprise")
        st.caption(("🟢 Maritime connected" if maritime_connected() else "🔴 Maritime not connected: set MARITIME_TOKEN in .env"))

    if submitted:
        move = st.session_state.q.strip()
        if len(move.split()) < 5:
            st.warning("Describe the move in one sentence: who does what, and why.")
        elif st.session_state.mode == "Free rehearsal":
            start(move, mock=True)
        elif not maritime_connected():
            st.error("Maritime isn't connected, so the live agents can't run. Add MARITIME_TOKEN to .env, or use Free rehearsal.")
        else:
            st.session_state.confirm = move


def start(move: str, mock: bool) -> None:
    args = [move] + (["--mock"] if mock else [])
    if st.session_state.get("objective", "").strip():
        args += ["--objective", st.session_state.objective.strip()]
    if st.session_state.get("surprise"):
        args.append("--surprise")
    st.query_params.pop("sim", None)
    agent_run(*args)
    st.session_state.pop("confirm", None)
    st.rerun()


def confirm(move: str) -> None:
    st.markdown(f"""<div class="card"><div class="label">Ready to run the live agents</div>
<div class="text">{move}</div><p class="muted" style="margin:.6rem 0 0">Five rounds on six Maritime agents, then a final
comparison. Typically about $5 of model spend, hard cap $15, 45–75 minutes. You can close this page; the run continues.</p></div>""",
                unsafe_allow_html=True)
    a, b, _ = st.columns([1.4, 1, 2.6])
    if a.button("Start simulation", type="primary", use_container_width=True):
        start(move, mock=False)
    if b.button("Cancel", use_container_width=True):
        st.session_state.pop("confirm")
        st.rerun()


def steps_html(current: int, sim: str) -> str:
    rounds = manifest(sim).get("rounds", {})
    out = []
    for n in range(1, ROUNDS + 2):
        name = f"Round {n}" if n <= ROUNDS else "Insight"
        cls = "done" if n < current else "now" if n == current else ""
        verdict = rounds.get(str(n), {}).get("verdict", "")
        out.append(f'<div class="step {cls}" title="{verdict}">{"✓ " if cls == "done" else ""}{name}</div>')
    return f'<div class="steps">{"".join(out)}</div>'


def tracking(name: str) -> None:
    state = run_state(name)
    sim = sim_of(name)
    if sim:
        st.query_params["sim"] = sim
    if state == "done" and sim and has_insight(sim):
        st.rerun()

    action = action_of(sim) if sim else st.session_state.get("q", "")
    st.markdown(f'<div class="card"><div class="label">Simulating</div><div class="text">{action}</div></div>', unsafe_allow_html=True)
    if not sim:
        if state == "error":
            st.error("The simulation could not start.")
            st.code("\n".join(log_text(name).strip().splitlines()[-6:]) or "(no output)")
        else:
            st.progress(0.0, text="Starting the agents…")
        return

    done, now, current = progress(sim)
    m = manifest(sim)
    st.markdown(steps_html(current, sim), unsafe_allow_html=True)
    st.progress(min(done / (ROUNDS * len(STAGES) + 1), 1.0), text=now if state == "running" else None)
    st.markdown(f'<p class="muted">Spend so far ${m.get("cost_usd", 0):.2f} · cap $15 · {sim}</p>', unsafe_allow_html=True)

    if state in ("stopped", "error"):
        needs_person(name, sim, m)

    for n in range(current - 1, 0, -1):
        summary = round_md(sim, n)
        if summary:
            with st.expander(f"Round {n} · {m.get('rounds', {}).get(str(n), {}).get('verdict', '')}", expanded=n == current - 1):
                st.markdown(summary)


def needs_person(name: str, sim: str, m: dict) -> None:
    """The same stops as agent-run in Claude Code; each button is the person's explicit OK."""
    last = next((line for line in reversed(log_text(name).splitlines()) if line.strip()), "")
    live = not sim.endswith("-mock")
    if m.get("status") == "needs_human":
        n = m.get("current_round", 1)
        ver = (read_json(SIM_DIR / sim / f"round_{n:02d}" / "verification_report.json") or {}).get("output", {})
        st.warning(f"**Paused in round {n}.** The verifier still found problems after one correction. "
                   "Accept the findings and continue, or stop here.")
        for f in ver.get("findings", [])[:5]:
            st.markdown(f"- **{f.get('severity', '')}** {f.get('agent', '')}: {f.get('issue', '')}")
        a, b, _ = st.columns([1.6, 1, 2.4])
        if a.button("Accept and continue", type="primary", use_container_width=True):
            launch("-c", f"from agents.sim import run_round, auto; print(run_round({sim!r}, accept_failed=True), flush=True); "
                         f"print(auto({sim!r}), flush=True)")
            st.rerun()
        if b.button("Stop", use_container_width=True):
            subprocess.run([sys.executable, "-m", "agents.sim", "stop", sim, "--note", "stopped from the Streamlit UI"], cwd=ROOT)
            reset()
            st.rerun()
    elif "cap" in last:
        st.warning(f"**Spend reached the $15 cap** (${m.get('cost_usd', 0):.2f}). Allow up to $25 to finish the run?")
        if st.button("Allow $25 and resume", type="primary"):
            agent_run(sim, "--max-cost", "25")
            st.rerun()
    else:
        st.error("**The run was interrupted** (for example a Maritime timeout or a spending limit). "
                 "Finished stages are kept and not paid for twice." + (" Resuming makes paid calls." if live else ""))
        st.code("\n".join(log_text(name).strip().splitlines()[-4:]) or "(no output)")
        if st.button("Resume", type="primary"):
            agent_run(sim)
            st.rerun()


def insight(sim: str) -> None:
    out = OUT_DIR / sim
    m, quant = manifest(sim), read_json(out / "quantitative_results.json") or {}
    metrics = {x["key"]: x for x in quant.get("metrics", [])}

    st.markdown(f'<div class="card"><div class="label">Strategic move tested</div><div class="text">{action_of(sim)}</div></div>',
                unsafe_allow_html=True)
    summary = read_md(out / "executive_summary.md")
    headline = re.sub(r"\s*\[[A-Z_]+[^\]]*\]|\*\*", "", summary.split("\n\n")[0]).strip()
    st.markdown(f'<div class="insight"><div class="label">The insight</div><div class="text">{headline}</div></div>',
                unsafe_allow_html=True)

    shown = [metrics[k] for k in KPIS if k in metrics]
    for col, x in zip(st.columns(len(shown) or 1), shown):
        change = x.get("cumulative_change", 0)
        col.metric(x["label"], fmt(x["final"], x["unit"]),
                   delta=f"{change:+.2f}{' €M' if x['unit'] == 'EUR M' else ' pts' if x['unit'] == '%' else ''}",
                   delta_color="off" if not round(change, 2) else "inverse" if x["key"] in LOWER_IS_BETTER else "normal",
                   help=x.get("method", ""))

    v = metrics.get("value_3y")
    if v and v.get("per_round"):
        rows = [{"Round": "Start", "base": v["initial"], "low": v["initial"], "high": v["initial"]}] + \
               [{"Round": f"R{p['round']}", "base": p["value"], "low": p["low"], "high": p["high"]} for p in v["per_round"]]
        df = pd.DataFrame(rows)
        enc = alt.Chart(df).encode(x=alt.X("Round:N", sort=None, title=None, axis=alt.Axis(labelAngle=0)))
        chart = enc.mark_area(color="#93B4F5", opacity=.35).encode(y=alt.Y("low:Q", scale=alt.Scale(zero=False), title="€M"), y2="high:Q") + \
            enc.mark_line(color="#1D4ED8", strokeWidth=3, point=alt.OverlayMarkDef(color="#1D4ED8", size=70)).encode(
                y="base:Q", tooltip=["Round", "base", "low", "high"])
        st.markdown("**3-year margin net of spend, round by round** <span class='muted'>· line = base case, band = low–high</span>",
                    unsafe_allow_html=True)
        st.altair_chart(chart.properties(height=230).configure_view(stroke=None), use_container_width=True)

    tabs = st.tabs(["Summary", "Recommendations", "Action plan", "Risks", "Signals to watch", "Round by round"])
    for tab, f in zip(tabs, ["executive_summary", "strategic_recommendations", "action_plan", "contingencies_and_risks", "monitoring_signals"]):
        tab.markdown(read_md(out / f"{f}.md") or "_Not available._")
    with tabs[-1]:
        for n in range(1, ROUNDS + 1):
            text = round_md(sim, n)
            if text:
                with st.expander(f"Round {n} · {m.get('rounds', {}).get(str(n), {}).get('verdict', '')}"):
                    st.markdown(text)

    mode = "free rehearsal (mock replies)" if sim.endswith("-mock") else "six Maritime agents"
    st.markdown(f'<p class="muted">Simulated rehearsal, not a forecast · {mode} · model spend ${m.get("cost_usd", 0):.2f} · '
                f'{sim}</p>', unsafe_allow_html=True)


def recent() -> None:
    sims = recent_insights()
    if not sims:
        return
    st.markdown('<div class="eyebrow" style="margin-top:2.2rem">Recent insights</div>', unsafe_allow_html=True)
    for sim in sims:
        with st.container(border=True):
            a, b = st.columns([5, 1], vertical_alignment="center")
            when = re.sub(r"srs-(\d{4})(\d\d)(\d\d)T(\d\d)(\d\d).*", r"\3.\2.\1 \4:\5 UTC", sim)
            a.markdown(f"**{action_of(sim)}**  \n<span class='muted'>{when}{' · rehearsal' if sim.endswith('-mock') else ''}</span>",
                       unsafe_allow_html=True)
            if b.button("Open", key=f"open-{sim}", use_container_width=True):
                st.query_params.clear()
                st.query_params["sim"] = sim
                st.rerun()


# ── Page ────────────────────────────────────────────────────────────────────────────────────

run, sim = st.query_params.get("run"), st.query_params.get("sim")

if run and run_state(run) in ("running", "stopped", "error") and not (sim and has_insight(sim)):
    if st.button("← New question"):
        reset()
        st.rerun()
    st.fragment(run_every=3 if run_state(run) == "running" else None)(tracking)(run)
elif sim and has_insight(sim):
    if st.button("← New question"):
        reset()
        st.rerun()
    insight(sim)
else:
    hero()
    if st.session_state.get("confirm"):
        confirm(st.session_state.confirm)
    else:
        ask()
        recent()
