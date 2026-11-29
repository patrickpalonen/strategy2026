"""InsightLabs: type a strategic move, press "Get insight".

Routes the request exactly like `agent-run "<action>"` in Claude Code (.claude/skills/srs-simulation):
it starts `python -m agents.sim auto "<action>"` in the background (six Maritime agents, five rounds,
then COMP-AGENT) and reads the records it writes to simulation_rounds/<id>/ and outputs/<id>/.
Live agents are the default; the free mock rehearsal is an explicit opt-in switch.
It stops for a person on the same events: PAUSED (verifier failed twice), INTERRUPTED, or the spend cap.

Owned by Workstream B. Imports nothing from core except config. Never displays a key.
"""
import datetime as dt
import html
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

from core import config  # noqa: F401  (loads .env, so MARITIME_TOKEN reaches the agent process)

SIM_DIR, OUT_DIR, RUN_DIR = ROOT / "simulation_rounds", ROOT / "outputs", ROOT / "data" / "cache" / "agent-run"
ROUNDS, CAP_USD = 5, 15
STAGES = [  # (file the stage writes, what the leader sees while it runs)
    ("stakeholder_responses.json", "Customers, rivals and partners are reacting"),
    ("world_state_update.json", "Updating the world state"),
    ("company_response.json", "Drafting Vireon's response"),
    ("verification_report.json", "Verifying every number"),
    ("coach_assessment.json", "Coaching the next move"),
]
# Tile icons as SVG drawn around the centre (12, 12), so the shape sits exactly in the middle of its box
# (text glyphs like ◈ ◎ ⬡ come from fallback fonts whose shapes sit off-centre).
_SVG = '<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round">{}</svg>'
ICONS = {
    "diamond": _SVG.format('<path d="M12 3 21 12 12 21 3 12Z"/><path d="M12 8.5 15.5 12 12 15.5 8.5 12Z" fill="currentColor" stroke="none"/>'),
    "target": _SVG.format('<circle cx="12" cy="12" r="8.5"/><circle cx="12" cy="12" r="3.5" fill="currentColor" stroke="none"/>'),
    "hexagon": _SVG.format('<path d="M12 3 19.8 7.5 19.8 16.5 12 21 4.2 16.5 4.2 7.5Z"/>'),
}
EXAMPLES = [  # (icon, title, the move)
    (ICONS["diamond"], "US tariff surcharge", "Introduce a 12% surcharge on US separator orders to offset the new US import tariffs."),
    (ICONS["target"], "Southeast Asia push", "Commit the EUR 6M 2027 spearhead budget to Southeast Asia while US prices stay on hold."),
    (ICONS["hexagon"], "US final assembly", "Move US separator final assembly from Brno to the United States during 2027."),
]
TODAY = [("us_duty_rate_pct", "US duty"), ("us_renewal_rate_pct", "US renewals"), ("brno_us_hours_weekly", "Brno, US hours")]
KPIS = ["annual_margin", "orders_at_risk", "us_renewal_rate_pct", "brno_us_hours_weekly"]
LOWER_IS_BETTER = {"orders_at_risk"}
GREEN, RED, BLUE, MUTED = "#34D399", "#F87171", "#2AA8FF", "#8B98AB"

st.set_page_config(page_title="InsightLabs", page_icon=str(Path(__file__).parent / "assets" / "favicon.png"), layout="wide", initial_sidebar_state="collapsed")
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
html, body, [class*="st-"], button, input, textarea {font-family: 'Plus Jakarta Sans', 'Segoe UI', system-ui, sans-serif;}
[data-testid="stIconMaterial"], .material-symbols-rounded {font-family: 'Material Symbols Rounded' !important;}
#MainMenu, footer, [data-testid="stAppDeployButton"], [data-testid="stSidebarCollapsedControl"] {display: none;}
header[data-testid="stHeader"] {background: transparent;}
[data-testid="stAppViewContainer"] {background: radial-gradient(1200px 600px at 85% -10%, #12324F 0%, rgba(14,19,25,0) 60%),
    radial-gradient(900px 500px at -10% 110%, #0F2A44 0%, rgba(14,19,25,0) 55%), #0E1319;}
.block-container {max-width: 1200px; padding: 2.4rem 3rem 6rem;}
.space {height: 2.4rem;}
p, li {font-size: 1rem; line-height: 1.6;}
.muted {color: #8B98AB; font-size: .9rem;}

/* top bar */
.brand {display: flex; align-items: center; gap: 14px;}
/* Streamlit gives markdown a -16px bottom margin, which makes these blocks 16px shorter than their text, so rows
   centred on them (logo + agents + Settings, Back + date) sat 8px off. Use their real height. */
[data-testid="stMarkdownContainer"]:has(> .brand), [data-testid="stMarkdownContainer"]:has(.pill),
[data-testid="stMarkdownContainer"]:has(> .rundate) {margin-bottom: 0 !important;}
.rundate {color: #F5F8FC; font-weight: 700; font-size: 1.25rem; line-height: 1.4;}
.logo {width: 46px; height: 46px; border-radius: 50%; display: grid; place-items: center; font-weight: 800; color: #fff; font-size: .95rem; letter-spacing: .02em;
    background: radial-gradient(circle at 30% 30%, #4FC3FF, #1565C0 70%); box-shadow: 0 0 24px rgba(42,168,255,.45);}
.brand .name {font-weight: 700; font-size: 1.15rem; color: #F2F6FB;}
.brand .sub {color: #8B98AB; font-size: .88rem;}
.pill {display: inline-flex; align-items: center; gap: 8px; padding: 7px 14px; border-radius: 999px; font-size: .85rem;
    background: #151C25; border: 1px solid #243042; color: #C9D4E3;}
.dot {width: 9px; height: 9px; border-radius: 50%; background: #34D399; box-shadow: 0 0 10px #34D399;}
.dot.off {background: #F87171; box-shadow: 0 0 10px #F87171;}

/* hero */
.hero h1 {font-size: 2.9rem; line-height: 1.12; font-weight: 800; color: #F5F8FC; margin: 4rem 0 1rem; padding: 0; letter-spacing: -.02em;}
.hero p {color: #9AA7B9; font-size: 1.1rem; margin: 0 0 2.4rem;}

/* search bar + button */
div[data-testid="stForm"] {border: 0; padding: 0;}
div[data-testid="stForm"] [data-testid="stTextInputRootElement"] {height: 3.6rem; border-radius: 16px; background: #151C25;
    border: 1px solid #263345; box-shadow: inset 0 1px 0 rgba(255,255,255,.03), 0 10px 30px rgba(0,0,0,.25);}
div[data-testid="stForm"] [data-testid="stTextInputRootElement"]:focus-within {border-color: #2AA8FF; box-shadow: 0 0 0 3px rgba(42,168,255,.25);}
div[data-testid="stForm"] [data-testid="stTextInputField"] {height: 100%; font-size: 1.08rem; padding-left: 1.2rem; color: #F2F6FB;}
button[data-testid^="stBaseButton-primary"] {min-height: 3.6rem; border-radius: 16px; border: 0; font-weight: 700; font-size: 1.05rem;
    color: #fff; background: linear-gradient(180deg, #2AA8FF 0%, #1677D2 100%); box-shadow: 0 10px 28px rgba(42,168,255,.35);}
button[data-testid^="stBaseButton-primary"]:hover {background: linear-gradient(180deg, #47B6FF 0%, #1A84E6 100%); color: #fff;}
button[data-testid^="stBaseButton-secondary"] {border-radius: 12px; background: #151C25; border: 1px solid #263345; color: #DCE5F0;}
button[data-testid^="stBaseButton-secondary"]:hover {border-color: #2AA8FF; color: #fff;}
button:focus-visible, [role="tab"]:focus-visible {outline: 3px solid #7CCBFF !important; outline-offset: 2px;}

/* cards */
.card {background: linear-gradient(180deg, #171F29 0%, #131A22 100%); border: 1px solid #222D3B; border-radius: 20px; padding: 28px 30px;}
.card .label, .eyebrow {color: #8B98AB; font-size: .78rem; font-weight: 700; letter-spacing: .14em; text-transform: uppercase;}
.eyebrow {margin: 5rem 0 1.2rem;}
[class*="st-key-tile-"] {background: linear-gradient(180deg, #171F29 0%, #131A22 100%);
    border: 1px solid #222D3B !important; border-radius: 18px; padding: 22px 22px 22px;}
.tile .icon {width: 42px; height: 42px; border-radius: 12px; display: grid; place-items: center; font-size: 1.2rem; color: #2AA8FF;
    background: #10263A; border: 1px solid #1D3E5C;}
.tile .icon svg {display: block;}
.tile .title {font-weight: 700; color: #F2F6FB; margin: 18px 0 10px;}
.tile .meta {color: #8B98AB; font-size: .85rem;}
/* recent insights: smaller title capped at three lines (equal card heights), € change as a pill above the button */
.tile.recent .title {font-size: .95rem; font-weight: 600; line-height: 1.5; margin: 12px 0 18px; min-height: 4.5em;
    display: -webkit-box; -webkit-line-clamp: 3; -webkit-box-orient: vertical; overflow: hidden;}
.tile .stat {display: flex; align-items: center; gap: 10px; margin: 0 0 18px; color: #8B98AB; font-size: .8rem;}
.tile .stat .up, .tile .stat .down {font-size: .85rem; padding: 4px 10px; border-radius: 999px; white-space: nowrap;}
.tile .stat .up {background: rgba(52,211,153,.12);} .tile .stat .down {background: rgba(248,113,113,.12);}
.today .big {white-space: nowrap; font-size: 2.6rem; font-weight: 800; color: #F5F8FC; letter-spacing: -.02em;}
.today .big small {font-size: 1rem; font-weight: 500; color: #8B98AB;}
.today .name {color: #2AA8FF; font-weight: 700; font-size: 1.2rem; margin-top: 4px;}
.today .row {display: flex; flex-wrap: wrap; gap: 12px; margin-top: 28px;}
.today .kpi {flex: 1 1 90px; background: #0F151C; border: 1px solid #1F2A38; border-radius: 14px; padding: 10px 12px;}
.today .kpi b {display: block; color: #F2F6FB; font-size: 1.15rem; white-space: nowrap;}
.today .kpi span {color: #8B98AB; font-size: .8rem;}
/* the orb: glossy ball, breathing glow, slow float, a light ring orbiting its edge */
.orb {width: 92px; height: 92px; border-radius: 50%; float: right; margin: 4px 6px 12px 14px; position: relative;
    background: radial-gradient(circle at 34% 28%, #51627A 0%, #1A2431 38%, #0A0E14 72%, #05070A 100%);
    animation: orbGlow 4.5s ease-in-out infinite, orbFloat 7s ease-in-out infinite;}
.orb::before {content: ""; position: absolute; inset: -7px; border-radius: 50%;
    background: conic-gradient(from 0deg, rgba(42,168,255,0) 0 60%, rgba(42,168,255,.85) 82%, #BDE8FF 86%, rgba(42,168,255,0) 92%);
    -webkit-mask: radial-gradient(circle closest-side, transparent 88%, #000 90%, #000 97%, transparent 99%);
    mask: radial-gradient(circle closest-side, transparent 88%, #000 90%, #000 97%, transparent 99%);
    animation: spin 5s linear infinite;}
.orb::after {content: ""; position: absolute; top: 13%; left: 19%; width: 36%; height: 22%; border-radius: 50%;
    background: radial-gradient(ellipse at center, rgba(255,255,255,.42) 0%, rgba(255,255,255,0) 72%); transform: rotate(-32deg);}
@keyframes orbGlow {
    0%, 100% {box-shadow: inset 0 0 0 2px #2A3442, inset 0 -12px 26px rgba(0,0,0,.85), 0 0 26px rgba(42,168,255,.22), 0 0 0 0 rgba(42,168,255,0);}
    50% {box-shadow: inset 0 0 0 2px #2F4A66, inset 0 -12px 26px rgba(0,0,0,.85), 0 0 58px rgba(42,168,255,.55), 0 0 0 10px rgba(42,168,255,.06);}}
@keyframes orbFloat {0%, 100% {transform: translateY(0);} 50% {transform: translateY(-7px);}}

/* insight */
.insight {background: linear-gradient(135deg, #0C3A66 0%, #1268B3 60%, #2AA8FF 100%); border-radius: 20px; padding: 32px 36px;
    box-shadow: 0 18px 50px rgba(18,104,179,.35);}
.insight .label {color: #CFE8FF; font-size: .78rem; font-weight: 700; letter-spacing: .14em; text-transform: uppercase;}
.insight .text {color: #fff; font-size: 1.4rem; line-height: 1.45; font-weight: 700; margin-top: 8px;}
.move {display: flex; align-items: center; gap: 16px;}
.move .icon {width: 52px; height: 52px; flex: none; border-radius: 50%; display: grid; place-items: center; color: #2AA8FF;
    background: #10263A; border: 1px solid #1A2B3D; font-size: 1.45rem; font-weight: 800; font-family: Georgia, "Times New Roman", serif;
    position: relative;}
/* thin blue gradient ring circling the info icon, same arc as the Obtaining insight drum */
.move .icon::before {content: ""; position: absolute; inset: -2px; border-radius: 50%; pointer-events: none;
    background: conic-gradient(from 0deg, rgba(42,168,255,0) 0deg, rgba(42,168,255,.15) 120deg, rgba(42,168,255,.95) 300deg, rgba(42,168,255,0) 302deg);
    -webkit-mask: radial-gradient(farthest-side, transparent calc(100% - 2px), #000 calc(100% - 1.5px));
    mask: radial-gradient(farthest-side, transparent calc(100% - 2px), #000 calc(100% - 1.5px));
    animation: spin 3s linear infinite;}
.move .text {color: #F2F6FB; font-weight: 600; font-size: 1.1rem;}
.move .value {margin-left: auto; text-align: right; white-space: nowrap;}
.move .value b {display: block; color: #F5F8FC; font-size: 1.7rem; font-weight: 800;}
.up {color: #34D399; font-weight: 700;} .down {color: #F87171; font-weight: 700;}
.tip {background: #121922; border: 1px solid #222D3B; border-radius: 18px; padding: 24px 26px; margin-bottom: 18px;}
.tip .head {color: #F2F6FB; font-weight: 700; margin-bottom: 6px;}
.tip .hl {color: #2AA8FF; font-weight: 600; margin-top: 10px;}
[data-testid="stMetric"] {background: linear-gradient(180deg, #171F29 0%, #131A22 100%); border: 1px solid #222D3B;
    border-radius: 18px; padding: 16px 18px;}
[data-testid="stMetricLabel"] p {color: #8B98AB; font-size: .85rem;}
[data-testid="stMetricValue"] {color: #F5F8FC; font-weight: 800;}
[data-testid="stExpander"] details {background: #131A22; border: 1px solid #222D3B; border-radius: 16px; transition: border-color .2s ease;}
[data-testid="stExpander"] details:hover {border-color: #2B4160;}
/* round headers: one centred line, no report line-height or paragraph margin */
[data-testid="stExpander"] summary {padding: 14px 20px; min-height: 58px; align-items: center;}
[data-testid="stExpander"] summary p {margin: 0 !important; line-height: 1.4 !important; font-size: 1rem; font-weight: 600; color: #E6EDF5;}
[data-testid="stExpander"] summary [data-testid="stIconMaterial"] {color: #6F7C8F;}
[data-testid="stExpander"] summary:hover [data-testid="stIconMaterial"] {color: #2AA8FF;}
[role="tab"] p {font-size: 1rem;}
[role="tabpanel"] p, [role="tabpanel"] li {line-height: 1.9; font-size: 1.02rem;}
[role="tabpanel"] p {margin-bottom: 1.1rem;}
[role="tabpanel"] li {margin-bottom: .7rem;}
[role="tabpanel"] ul, [role="tabpanel"] ol {margin-bottom: 1.2rem;}
[role="tabpanel"] {padding-top: 1rem;}

/* progress: the spinning drum */
.drum {width: 210px; height: 210px; margin: 10px auto 6px; border-radius: 50%; position: relative;
    background: radial-gradient(circle at 38% 32%, #2E3846 0%, #10151C 55%, #05070A 100%);
    box-shadow: inset 0 0 0 5px #2A3442, inset 0 0 40px #000, 0 0 60px rgba(42,168,255,.18);}
.drum::after {content: ""; position: absolute; inset: 14px; border-radius: 50%;
    background: conic-gradient(from 0deg, rgba(42,168,255,0) 0deg, rgba(42,168,255,.9) 70deg, rgba(42,168,255,0) 72deg);
    -webkit-mask: radial-gradient(circle, transparent 62%, #000 63%); mask: radial-gradient(circle, transparent 62%, #000 63%);
    animation: spin 2.4s linear infinite;}
@keyframes spin {to {transform: rotate(360deg);}}
@media (prefers-reduced-motion: reduce) {.drum::after {animation: none;}}
.center {text-align: center;}
.center h2 {color: #F5F8FC; font-size: 2rem; font-weight: 800; margin: 1.6rem 0 .6rem; padding: 0;}
.steps {display: flex; gap: 8px; margin: 2rem 0 1rem;}
.step {flex: 1; min-width: 0; display: flex; align-items: center; justify-content: center; gap: 4px; white-space: nowrap;
    overflow: hidden; border-radius: 12px; padding: 10px 3px; font-size: .82rem; font-weight: 600;
    background: #131A22; color: #6F7C8F; border: 1px solid #222D3B;}
[data-testid="stProgress"] [data-testid="stMarkdownContainer"], [data-testid="stProgress"] p {text-align: center; width: 100%;}
.step.done {background: #10263A; color: #8FD3FF; border-color: #1D3E5C;}
.step.now {background: linear-gradient(180deg, #2AA8FF, #1677D2); color: #fff; border-color: transparent;}

/* ── obtaining insight: the box that pops up after Get insight ── */
.pop {animation: popIn .6s cubic-bezier(.2,.9,.3,1.15) both;}
@keyframes popIn {from {opacity: 0; transform: translateY(18px) scale(.95);} to {opacity: 1; transform: none;}}
.obtain {text-align: center; padding: 2.6rem 2rem 2.2rem; margin-top: 1.4rem; border-radius: 26px; border: 1px solid #22344A;
    background: radial-gradient(500px 220px at 50% 0%, rgba(42,168,255,.14), rgba(42,168,255,0) 70%), linear-gradient(180deg, #161F2A, #111820);
    box-shadow: 0 24px 70px rgba(0,0,0,.45), 0 0 0 1px rgba(42,168,255,.06), 0 0 80px rgba(42,168,255,.08);}
.obtain h2 {color: #F5F8FC; font-size: 2.1rem; font-weight: 800; margin: 1.8rem 0 .7rem; padding: 0; letter-spacing: -.01em;}
.obtain p {max-width: 560px; margin: 0 auto;}
/* three fixed dots that only fade in and out, so the heading never moves or wraps */
/* Streamlit's hidden heading-link icon takes 16px and pushes centred headings left; drop it in our own boxes */
.obtain [data-testid="stHeaderActionElements"], .center [data-testid="stHeaderActionElements"],
.hero [data-testid="stHeaderActionElements"] {display: none !important;}
.lastlog {color: #8B98AB; font-size: .85rem; text-align: center; margin: .2rem 0 .6rem;
    font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace; overflow-wrap: anywhere;}
.ot {position: relative;}  /* the words are centred; the dots hang just outside them */
.dots {position: absolute; left: 100%; bottom: 0; white-space: nowrap;}
.dots i {font-style: normal; opacity: 0; animation: dot1 1.8s steps(1, end) infinite;}
.dots i:nth-child(2) {animation-name: dot2;} .dots i:nth-child(3) {animation-name: dot3;}
@keyframes dot1 {0% {opacity: 0;} 25% {opacity: 1;}}
@keyframes dot2 {0% {opacity: 0;} 50% {opacity: 1;}}
@keyframes dot3 {0% {opacity: 0;} 75% {opacity: 1;}}
/* a faint blue shimmer sweeping across the box while the agents work */
.obtain {position: relative; overflow: hidden;}
.obtain.working::after {content: ""; position: absolute; inset: 0; pointer-events: none;
    background: linear-gradient(105deg, transparent 30%, rgba(120,195,255,.07) 45%, rgba(160,215,255,.11) 50%, rgba(120,195,255,.07) 55%, transparent 70%);
    transform: translateX(-100%); animation: shimmer 3.2s ease-in-out infinite;}
@keyframes shimmer {0% {transform: translateX(-100%);} 60%, 100% {transform: translateX(100%);}}
.drum-wrap {position: relative; width: 210px; height: 210px; margin: 0 auto;}
.drum-wrap .drum {margin: 0;}
.ripple {position: absolute; inset: 0; border-radius: 50%; border: 2px solid rgba(42,168,255,.55); pointer-events: none;
    animation: ripple 3s cubic-bezier(.2,.6,.4,1) infinite;}
.ripple.r2 {animation-delay: 1s;} .ripple.r3 {animation-delay: 2s;}
@keyframes ripple {0% {transform: scale(.92); opacity: .7;} 100% {transform: scale(1.2); opacity: 0;}}
.notify {text-align: center; margin: 1rem 0 .4rem;}
.notify button {font: inherit; font-size: .92rem; color: #DCE5F0; background: #151C25; border: 1px solid #263345; border-radius: 999px;
    padding: 9px 18px; cursor: pointer; transition: border-color .2s ease, color .2s ease;}
.notify button:hover:not(:disabled) {border-color: #2AA8FF; color: #fff;}
.notify button:disabled {cursor: default; color: #8B98AB;}
.notify button:focus-visible {outline: 3px solid #7CCBFF; outline-offset: 2px;}

/* ── ready: the check that pops in when the agents finish ── */
.ready {border-color: #1F4A44; background: radial-gradient(500px 220px at 50% 0%, rgba(52,211,153,.14), rgba(52,211,153,0) 70%),
    linear-gradient(180deg, #161F2A, #111820);}
.check-wrap {position: relative; width: 132px; height: 132px; margin: 0 auto;}
.check {position: absolute; inset: 0; border-radius: 50%; display: grid; place-items: center; color: #fff; font-size: 3.6rem; font-weight: 800;
    background: radial-gradient(circle at 32% 28%, #6EF0C2, #19B486 55%, #0B7F61 100%);
    box-shadow: 0 0 0 6px rgba(52,211,153,.12), 0 0 60px rgba(52,211,153,.45);
    animation: checkIn .7s cubic-bezier(.2,.9,.3,1.4) .15s both;}
@keyframes checkIn {from {transform: scale(0) rotate(-20deg); opacity: 0;} to {transform: none; opacity: 1;}}
.burst {position: absolute; inset: 0; border-radius: 50%; border: 3px solid rgba(52,211,153,.7); pointer-events: none;
    animation: burst 1.4s ease-out .45s both;}
.burst.b2 {border-color: rgba(42,168,255,.6); animation-delay: .7s;}
@keyframes burst {0% {transform: scale(.9); opacity: .9;} 100% {transform: scale(2); opacity: 0;}}

/* ── polish: edges, hover, motion, details ── */
::selection {background: rgba(42,168,255,.35); color: #fff;}
::-webkit-scrollbar {width: 10px; height: 10px;}
::-webkit-scrollbar-track {background: #0E1319;}
::-webkit-scrollbar-thumb {background: #243042; border-radius: 10px; border: 2px solid #0E1319;}
::-webkit-scrollbar-thumb:hover {background: #2F4A66;}
input::placeholder {color: #66758A !important;}
[data-testid="InputInstructions"] {display: none !important;}  /* hide "Press Enter to submit form"; Enter still submits */

/* a light hairline along the top edge of every surface */
.card, .tip, [data-testid="stMetric"], [class*="st-key-tile-"] {
    background-image: linear-gradient(90deg, rgba(42,168,255,0) 8%, rgba(120,200,255,.45) 50%, rgba(42,168,255,0) 92%),
        linear-gradient(180deg, #18212C 0%, #121921 100%) !important;
    background-size: 100% 1px, 100% 100% !important; background-repeat: no-repeat !important;
    box-shadow: 0 1px 0 rgba(255,255,255,.02) inset, 0 12px 32px rgba(0,0,0,.28);}

/* hover: lift and a blue edge */
.today, .tip, [data-testid="stMetric"] {
    transition: transform .25s ease, border-color .25s ease, box-shadow .25s ease;}
[class*="st-key-tile-"], [class*="st-key-tile-"][data-rv] {position: relative;
    transition: opacity .7s cubic-bezier(.2,.7,.2,1), transform .3s cubic-bezier(.2,.7,.2,1), border-color .3s ease, box-shadow .3s ease;}
[class*="st-key-tile-"]:hover {transform: translateY(-6px) !important; border-color: #2B4160 !important;
    box-shadow: 0 26px 56px rgba(0,0,0,.5), 0 0 40px rgba(42,168,255,.14) !important;}
/* on hover a thin blue arc circles the card's edge, the same ring as the info icon on the insight page */
@property --ring {syntax: "<angle>"; inherits: false; initial-value: 0deg;}
[class*="st-key-tile-"]::before {content: ""; position: absolute; inset: -1px; border-radius: inherit; padding: 1.5px; pointer-events: none;
    background: conic-gradient(from var(--ring), rgba(42,168,255,0) 0deg, rgba(42,168,255,.15) 120deg, rgba(42,168,255,.95) 300deg, rgba(42,168,255,0) 302deg);
    -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0); -webkit-mask-composite: xor;
    mask: linear-gradient(#000 0 0) content-box exclude, linear-gradient(#000 0 0);
    opacity: 0; transition: opacity .35s ease; animation: ring 3s linear infinite;}
[class*="st-key-tile-"]:hover::before {opacity: 1;}
@keyframes ring {to {--ring: 360deg;}}
.today:hover, .tip:hover, [data-testid="stMetric"]:hover {
    transform: translateY(-3px); border-color: #2E4D70 !important;
    box-shadow: 0 18px 44px rgba(0,0,0,.4), 0 0 0 1px rgba(42,168,255,.12), 0 0 30px rgba(42,168,255,.08);}
.tile .icon {transition: box-shadow .25s ease, transform .25s ease;}
[class*="st-key-tile-"]:hover .tile .icon {box-shadow: 0 0 20px rgba(42,168,255,.5); transform: scale(1.06);}
.today .kpi {transition: border-color .2s ease, background .2s ease;}
.today .kpi:hover {border-color: #2E4D70; background: #111B26;}

/* primary button: a light sweep on hover, a press on click */
button[data-testid^="stBaseButton-primary"] {position: relative; overflow: hidden; transition: transform .15s ease, box-shadow .25s ease;}
button[data-testid^="stBaseButton-primary"]::after {content: ""; position: absolute; top: 0; left: -60%; width: 40%; height: 100%;
    background: linear-gradient(100deg, rgba(255,255,255,0), rgba(255,255,255,.28), rgba(255,255,255,0)); transform: skewX(-20deg);}
button[data-testid^="stBaseButton-primary"]:hover::after {animation: sweep .9s ease;}
button[data-testid^="stBaseButton-primary"]:hover {box-shadow: 0 14px 36px rgba(42,168,255,.5);}
button[data-testid^="stBaseButton-primary"]:active {transform: translateY(1px) scale(.99);}
button[data-testid^="stBaseButton-secondary"] {transition: border-color .2s ease, background .2s ease;}
@keyframes sweep {to {left: 130%;}}

/* live status dot pulses */
.dot {animation: pulse 2.2s ease-out infinite;}
@keyframes pulse {0% {box-shadow: 0 0 0 0 rgba(52,211,153,.55);} 100% {box-shadow: 0 0 0 9px rgba(52,211,153,0);}}
.dot.off {animation: none;}

/* top bar divider, entrance motion, slow sheen on the insight banner */
.topline {height: 1px; margin: 1.4rem 0 0; background: linear-gradient(90deg, rgba(42,168,255,0), rgba(42,168,255,.35), rgba(42,168,255,0));}
.insight {background-size: 180% 180%; animation: sheen 12s ease-in-out infinite;}

/* scroll reveal: REVEAL_JS marks blocks; they fade in when they enter the screen and out once they leave it */
[data-rv] {transition: opacity .7s cubic-bezier(.2,.7,.2,1), transform .7s cubic-bezier(.2,.7,.2,1);}
[data-rv="below"] {opacity: 0; transform: translateY(18px);}
[data-rv="above"] {opacity: 0; transform: translateY(-18px);}
[data-rv="in"] {opacity: 1; transform: none;}
@keyframes sheen {0%, 100% {background-position: 0% 50%;} 50% {background-position: 100% 50%;}}

/* footer */
.foot {margin-top: 6rem; padding-top: 1.6rem; display: flex; justify-content: space-between; flex-wrap: wrap; gap: 10px;
    color: #66758A; font-size: .82rem; border-top: 1px solid #1C2532;}
.foot b {color: #9AA7B9; font-weight: 600;}

@media (prefers-reduced-motion: reduce) {*, *::before, *::after {animation: none !important; transition: none !important;}}
@media (max-width: 900px) {.hero h1 {font-size: 2.1rem; margin-top: 2rem;} .block-container {padding: 1.4rem 1.1rem 3rem;}
    .eyebrow {margin-top: 3rem;}}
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
    """round_summary.md for a round card: its '# Round N of 5 (...): <sim id>' title dropped (the card header
    already names the round) and the other headings shrunk to fit."""
    text = read_md(SIM_DIR / sim / f"round_{n:02d}" / "round_summary.md")
    text = re.sub(r"\A\s*# [^\n]*\n+", "", text)
    return re.sub(r"(?m)^(#{1,3}) ", lambda h: "#" * (len(h.group(1)) + 3) + " ", text)


def manifest(sim: str) -> dict:
    return read_json(SIM_DIR / sim / "manifest.json") or {}


def action_of(sim: str) -> str:
    return (read_json(SIM_DIR / sim / "simulation_config.json") or {}).get("initial_action", "")


def has_insight(sim: str) -> bool:
    return (OUT_DIR / sim / "executive_summary.md").exists()


def recent_insights(limit: int = 3) -> list[str]:
    sims = sorted((p.name for p in SIM_DIR.glob("srs-*") if has_insight(p.name)), reverse=True)
    return sorted(sims, key=lambda s: s.endswith("-mock"))[:limit]  # live runs before rehearsals


def today_metrics() -> dict:
    """Vireon's starting position (every simulation starts from the same accepted world, W1)."""
    for p in sorted(SIM_DIR.glob("srs-*/initial_world_state.json"), reverse=True):
        w = read_json(p)
        if w:
            return {m["key"]: m for m in w.get("metrics", [])}
    return {}


def headline(sim: str) -> str:
    first = read_md(OUT_DIR / sim / "executive_summary.md").split("\n\n")[0]
    return re.sub(r"\s*\[[A-Z_]+[^\]]*\]|\*\*", "", first).strip()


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


@st.cache_data(ttl=60, show_spinner=False)
def shared_runs_synced() -> str:
    """Adds teammates' published simulations (GitHub branch srs-records) to this checkout, at most once a minute.
    Runs started here are published by agents.sim itself. Offline or no git: the UI just shows local runs."""
    try:
        p = subprocess.run([sys.executable, "-m", "agents.records", "sync"], cwd=ROOT, capture_output=True,
                           text=True, timeout=30)
        return p.stdout.strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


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


def sim_of(name: str) -> str | None:
    m = re.search(r"Simulation (srs-\S+) initialised", log_text(name))
    return m.group(1) if m else st.query_params.get("sim")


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


def reset() -> None:
    st.query_params.clear()
    st.session_state.pop("confirm", None)


def fmt(value: float, unit: str) -> str:
    if unit == "EUR M":
        return f"€{value:,.1f}M"
    if unit == "%":
        return f"{value:,.1f}%"
    return f"{value:,.0f} h/wk" if unit == "h/week" else f"{value:,.4g} {unit}"


MEANING = {
    "annual_margin": "Vireon's yearly margin across all businesses.",
    "orders_at_risk": "Value of open US orders at risk if Brno can't build them in time. Lower is better.",
    "us_renewal_rate_pct": "Share of US customers expected to renew their contracts.",
    "brno_us_hours_weekly": "Brno factory hours a week set aside for US orders.",
}


def delta_text(change: float, unit: str) -> str:
    if unit == "h/week":
        return f"{change:+.0f} h/week"
    suffix = " €M" if unit == "EUR M" else " pts" if unit == "%" else f" {unit}"
    return f"{change:+.2f}{suffix}"


def metric_note(x: dict) -> str:
    """Tooltip for a KPI: what it means and how it moved, in plain words (no engine method codes)."""
    unit, rounds = x["unit"], x.get("per_round", [])

    def num(value: float) -> str:  # two decimals for €M, so small moves don't read as "€1.0M to €1.0M"
        return f"€{value:,.2f}M" if unit == "EUR M" else fmt(value, unit)

    change = x.get("cumulative_change", 0)
    lines = [MEANING.get(x["key"], "")]
    if round(change, 2):
        lines.append(f"Moved from {num(x['initial'])} to {num(x['final'])} over {len(rounds)} rounds "
                     f"({delta_text(change, unit)}).")
    else:
        lines.append(f"Held at {num(x['final'])} through all {len(rounds)} rounds.")
    big = max(rounds, key=lambda r: abs(r.get("change", 0)), default=None)
    if big and round(big.get("change", 0), 2) and round(big["change"], 2) != round(change, 2):
        lines.append(f"Biggest shift: round {big['round']} ({delta_text(big['change'], unit)}).")
    if rounds and "low" in rounds[-1] and rounds[-1]["low"] != rounds[-1]["high"]:
        lines.append(f"Likely range at the end: {num(rounds[-1]['low'])} to {num(rounds[-1]['high'])}.")
    lines.append("Simulated from the agents' moves, not a forecast.")
    return "\n\n".join(line for line in lines if line)


def round_label(n: int, verdict: str) -> str:
    """Expander title: 'Round 2' plus the verdict as a small coloured badge in sentence case."""
    v = (verdict or "").strip().upper()
    if not v:
        return f"Round {n}"
    colour = "red" if "FAIL" in v else "blue" if "CONDITION" in v else "green" if "PASS" in v else "gray"
    return f"Round {n} &nbsp; :{colour}-badge[{v.capitalize()}]"


def esc(text: str) -> str:
    return html.escape(text or "")


# ── Views ───────────────────────────────────────────────────────────────────────────────────

# IL mark: an I with its foot sliced off and an L with its stem top sliced, along one diagonal with a thin gap.
# Drawn on a 100x100 grid with its bounding box centred on (50, 50), so it sits exactly in the middle of the circle.
LOGO_MARK = ('<svg viewBox="0 0 100 100" width="28" height="28" aria-hidden="true">'
             '<g fill="#fff" stroke="#fff" stroke-width="3" stroke-linejoin="round" transform="translate(0 -1.5)">'
             '<path d="M22 12 34 12 34 63 17 91 22 79Z"/>'
             '<path d="M45 57 65 23 57 44 57 79 83 79 83 91 45 91Z"/></g></svg>')


def top_bar() -> None:
    online = maritime_connected()
    left, right = st.columns([3, 2], vertical_alignment="center")
    left.markdown("""<div class="brand"><div class="logo" role="img" aria-label="InsightLabs">""" + LOGO_MARK + """</div><div><div class="name">InsightLabs</div>
<div class="sub">Strategic Response Simulation</div></div></div>""", unsafe_allow_html=True)
    with right:
        a, b = st.columns([2, 1], vertical_alignment="center")
        a.markdown(f'<div style="text-align:right"><span class="pill"><span class="dot{"" if online else " off"}"></span>'
                   f'{"6 agents online" if online else "Agents offline"}</span></div>', unsafe_allow_html=True)
        with b.popover("Settings", width="stretch"):
            st.toggle("Rehearsal mode (free mock replies, no agents)", key="rehearsal",
                      help="Off = the real six-agent run on Maritime. On = a free local rehearsal with placeholder text.")
            st.text_input("Objective (optional)", key="objective", placeholder="Default: protect 3-year margin and position")
            st.toggle("Include the scripted US–EU tariff-deal surprise", key="surprise")
            st.caption("Maritime: connected" if online else "Maritime: not connected. Set MARITIME_TOKEN in .env and restart.")
    st.markdown('<div class="topline"></div>', unsafe_allow_html=True)


# Scroll reveal for the whole page. Each block (and, inside report tabs, each paragraph, list and heading)
# fades in when it enters the screen and fades out once it has fully left, so it fades back in on return.
# Set up once per browser tab; a MutationObserver picks up blocks Streamlit adds later (reruns, tab content).
REVEAL_JS = """<script>
(function () {
  if (window.__ilReveal || matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  window.__ilReveal = true;
  const BLOCKS = '[data-testid="stElementContainer"], [data-testid="stExpander"]';
  const TEXT = ":scope > p, :scope > ul > li, :scope > ol > li, :scope > h1, :scope > h2, :scope > h3, :scope > h4, "
             + ":scope > blockquote, :scope > table, :scope > hr, :scope > div";
  const io = new IntersectionObserver(function (entries) {
    const shown = entries.filter(e => e.isIntersecting).sort((a, b) => a.boundingClientRect.top - b.boundingClientRect.top);
    shown.forEach(function (e, i) { e.target.style.transitionDelay = Math.min(i, 6) * 70 + "ms"; e.target.dataset.rv = "in"; });
    entries.filter(e => !e.isIntersecting).forEach(function (e) {
      e.target.style.transitionDelay = "0ms";
      e.target.dataset.rv = e.boundingClientRect.top < 0 ? "above" : "below";
    });
  }, {rootMargin: "0px 0px -5% 0px", threshold: 0});
  function mark(el) {
    if (el.dataset.rv || el.parentElement.closest("[data-rv]")) return;
    el.dataset.rv = "below";
    io.observe(el);
  }
  function scan() {
    const main = document.querySelector('[data-testid="stMain"]') || document.body;
    main.querySelectorAll('[data-testid="stVerticalBlock"]').forEach(function (el) {  // bordered cards fade as one
      if (!el.dataset.rv && getComputedStyle(el).borderTopWidth !== "0px") mark(el);
    });
    main.querySelectorAll(BLOCKS).forEach(function (el) {
      if (el.querySelector(".pop")) return;  // the pop-up boxes have their own entrance
      const md = el.closest('[role="tabpanel"]') && el.querySelector('[data-testid="stMarkdownContainer"]');
      const expander = el.matches('[data-testid="stExpander"]') || el.querySelector('[data-testid="stExpander"]');
      if (md && !expander) {  // expanders (round cards) fade as one piece
        if (el.dataset.rv) { io.unobserve(el); delete el.dataset.rv; el.style.transitionDelay = ""; }  // marked before its text arrived
        md.querySelectorAll(TEXT).forEach(mark);
      }
      else { mark(el); }
    });
  }
  // Switching report tabs reuses the same elements, so nothing leaves the screen: replay the fade on the new tab.
  function replay(panel) {
    const els = [...panel.querySelectorAll("[data-rv]")];
    els.forEach(function (e) { e.style.transition = "none"; e.dataset.rv = "below"; });
    void panel.offsetHeight;  // apply the hidden state at once, then fade in like a scroll
    let i = 0;
    els.sort((a, b) => a.getBoundingClientRect().top - b.getBoundingClientRect().top).forEach(function (e) {
      e.style.transition = "";
      const r = e.getBoundingClientRect();
      if (r.bottom <= 0) { e.dataset.rv = "above"; }
      else if (r.top < innerHeight * 0.95) { e.style.transitionDelay = Math.min(i++, 6) * 70 + "ms"; e.dataset.rv = "in"; }
    });
  }
  let queued = false;
  new MutationObserver(function (records) {
    const tab = records.find(r => r.type === "attributes" && r.target.getAttribute("aria-selected") === "true");
    if (tab) {  // runs before the browser paints the new tab
      scan();
      const tabs = tab.target.closest('[data-testid="stTabs"]');
      const panel = tabs && tabs.querySelector('[role="tabpanel"]:not([hidden])');
      if (panel) replay(panel);
    }
    if (queued) return;
    queued = true;
    requestAnimationFrame(function () { queued = false; scan(); });
  }).observe(document.body, {childList: true, subtree: true, attributes: true, attributeFilter: ["aria-selected"]});
  scan();
})();
</script>"""


def footer() -> None:
    st.html(f'''<div class="foot"><span><b>InsightLabs</b> · Strategic Response Simulation</span>
<span>Simulated rehearsals, not forecasts · © {dt.date.today().year} InsightLabs</span></div>{REVEAL_JS}''', unsafe_allow_javascript=True)


def space(rem: float = 2.4) -> None:
    st.markdown(f'<div style="height:{rem}rem"></div>', unsafe_allow_html=True)


def home() -> None:
    left, right = st.columns([1.55, 1], gap="large")
    with left:
        st.markdown("""<div class="hero"><h1>Simulate your next<br>business decision.</h1>
<p>Our AI agents run simulations for your decision making.</p></div>""", unsafe_allow_html=True)
        with st.form("ask", border=False):
            a, b = st.columns([4, 1.25], vertical_alignment="bottom")
            a.text_input("Your strategic move", key="q", label_visibility="collapsed",
                         placeholder="e.g. Raise US separator prices by 8% to offset tariffs")
            submitted = b.form_submit_button("Get insight", type="primary", width="stretch")
        live = not st.session_state.get("rehearsal")
        if not live:
            st.markdown('<p class="muted" style="margin-top:.8rem">Rehearsal mode</p>', unsafe_allow_html=True)
        if submitted:
            submit(st.session_state.q.strip(), live)
    with right:
        today_card()

    st.markdown('<div class="eyebrow">Suggested moves</div>', unsafe_allow_html=True)
    for i, (col, (icon, title, move)) in enumerate(zip(st.columns(3, gap="large"), EXAMPLES)):
        with col.container(border=True, key=f"tile-move-{i}"):
            st.markdown(f'<div class="tile"><div class="icon">{icon}</div><div class="title">{title}</div></div>',
                        unsafe_allow_html=True)
            st.button("Use this move", key=f"ex-{title}", width="stretch",
                      on_click=lambda m=move: st.session_state.update(q=m))

    sims = recent_insights()
    if sims:
        st.markdown('<div class="eyebrow">Recent insights</div>', unsafe_allow_html=True)
        for i, (col, sim) in enumerate(zip(st.columns(3, gap="large"), sims)):
            with col.container(border=True, key=f"tile-recent-{i}"):
                v = next((x for x in (read_json(OUT_DIR / sim / "quantitative_results.json") or {}).get("metrics", [])
                          if x["key"] == "value_3y"), None)
                change = (f'<span class="{"up" if v["cumulative_change"] >= 0 else "down"}">{v["cumulative_change"]:+.2f} €M</span>'
                          if v else "")
                when = re.sub(r"srs-(\d{4})(\d\d)(\d\d)T(\d\d)(\d\d).*", r"\3.\2.\1 · \4:\5 UTC", sim)
                st.markdown(f'<div class="tile recent"><div class="meta">{when}{" · rehearsal" if sim.endswith("-mock") else ""}</div>'
                            f'<div class="title" title="{esc(action_of(sim))}">{esc(action_of(sim))}</div>'
                            f'<div class="stat">{change}{"<span>3-year value</span>" if change else ""}</div></div>',
                            unsafe_allow_html=True)
                if st.button("Open insight", key=f"open-{sim}", width="stretch"):
                    st.query_params.clear()
                    st.query_params["sim"] = sim
                    st.rerun()


def today_card() -> None:
    m = today_metrics()
    v = m.get("value_3y")
    kpis = "".join(f'<div class="kpi"><b>{fmt(m[k]["value"], m[k]["unit"])}</b><span>{label}</span></div>' for k, label in TODAY if k in m)
    st.markdown(f"""<div class="card today" style="margin-top:4rem"><div class="orb"></div>
<div class="label">Vireon today</div>
<div class="big" style="margin-top:14px">{fmt(v["value"], v["unit"]) if v else "–"}</div>
<div class="muted">3-year margin</div>
<div class="row">{kpis}</div></div>""", unsafe_allow_html=True)


def submit(move: str, live: bool) -> None:
    if len(move.split()) < 5:
        st.warning("Describe the move in one sentence: who does what, and why.")
    elif not live:
        start(move, mock=True)
    elif not maritime_connected():
        st.error("The agents are offline: Maritime isn't connected. Set MARITIME_TOKEN in .env and restart, "
                 "or switch on rehearsal mode in Settings.")
    else:
        st.session_state.confirm = move
        st.rerun()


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
    _, mid, _ = st.columns([1, 2, 1])
    with mid:
        st.markdown(f"""<div class="pop"><div class="center"><div class="drum" style="width:150px;height:150px"></div>
<h2>Ready to rehearse your move</h2></div>
<div class="card" style="margin-top:2rem"><div class="label">Strategic move</div>
<div style="color:#F2F6FB;font-size:1.15rem;font-weight:600;margin-top:10px">{esc(move)}</div></div></div>""",
                    unsafe_allow_html=True)
        space(1.6)
        a, b = st.columns([2, 1])
        if a.button("Start live simulation", type="primary", width="stretch"):
            start(move, mock=False)
        if b.button("Cancel", width="stretch"):
            st.session_state.pop("confirm")
            st.rerun()


def steps_html(current: int, sim: str) -> str:
    rounds = manifest(sim).get("rounds", {})
    out = []
    for n in range(1, ROUNDS + 2):
        name = f"Round {n}" if n <= ROUNDS else "Insight"
        cls = "done" if n < current else "now" if n == current else ""
        verdict = rounds.get(str(n), {}).get("verdict", "")
        out.append(f'<div class="step {cls}" title="{verdict}">{CHECK_SM if cls == "done" else ""}{name}</div>')
    return f'<div class="steps">{"".join(out)}</div>'


CHECK_SM = ('<svg viewBox="0 0 24 24" width="12" height="12" fill="none" stroke="currentColor" stroke-width="3" '
            'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" style="flex:none"><path d="M5 12.5 10 17 19 7"/></svg>')

NOTIFY_BUTTON = """<div class="notify"><button id="il-notify" type="button">🔔&nbsp; Notify me when it's ready</button></div>
<script>
(function () {
  const b = document.getElementById("il-notify");
  if (!b || b.dataset.ready) return;
  b.dataset.ready = "1";
  const N = window.Notification;
  function show() {
    if (!N) { b.textContent = "Desktop notifications aren't supported in this browser"; b.disabled = true; return; }
    if (N.permission === "granted") { b.textContent = "🔔  You'll get a desktop notification when it's ready"; b.disabled = true; }
    else if (N.permission === "denied") { b.textContent = "Notifications are blocked in your browser settings"; b.disabled = true; }
  }
  show();
  b.addEventListener("click", function () { if (N) N.requestPermission().then(show); });
})();
</script>"""


def tracking_header(name: str, state: str, sim: str | None) -> None:
    """The box that pops up after Get insight. Static, so its entrance animation plays once."""
    action = action_of(sim) if sim else st.session_state.get("q", "")
    _, mid, _ = st.columns([1, 2.4, 1])
    with mid:
        if state == "running":
            st.markdown(f"""<div class="obtain working pop">
<div class="drum-wrap"><span class="ripple"></span><span class="ripple r2"></span><span class="ripple r3"></span><div class="drum"></div></div>
<h2><span class="ot">Obtaining Insight<span class="dots" aria-hidden="true"><i>.</i><i>.</i><i>.</i></span></span></h2>
<p class="muted">{esc(action)}</p></div>""", unsafe_allow_html=True)
            st.html(NOTIFY_BUTTON, unsafe_allow_javascript=True)
        else:
            st.markdown(f"""<div class="obtain pop"><h2>The run needs you</h2><p class="muted">{esc(action)}</p></div>""",
                        unsafe_allow_html=True)
    st.session_state.header_state = state


def tracking(name: str) -> None:
    """Live progress under the box; refreshes every 3 s and hands over to the ready screen when done."""
    state = run_state(name)
    sim = sim_of(name)
    if sim and st.query_params.get("sim") != sim:
        st.query_params["sim"] = sim
    if state == "done" or state != st.session_state.get("header_state"):
        st.rerun()  # the page switches to the ready screen (or redraws the header for a stop)

    done, now, current = progress(sim) if sim else (0, "Starting the agents", 1)
    _, mid, _ = st.columns([1, 2.4, 1])
    with mid:
        if not sim:
            if state == "error":
                st.error("The simulation could not start.")
                st.code("\n".join(log_text(name).strip().splitlines()[-6:]) or "(no output)")
            else:
                st.progress(0.0, text="Starting the agents…")
            return
        m = manifest(sim)
        st.markdown(steps_html(current, sim), unsafe_allow_html=True)
        st.progress(min(done / (ROUNDS * len(STAGES) + 1), 1.0), text=now if state == "running" else None)
        st.markdown(f'<p class="muted center">${m.get("cost_usd", 0):.2f} spent</p>', unsafe_allow_html=True)
        space(1.2)
        if state in ("stopped", "error"):
            needs_person(name, sim, m)
            space(1.4)
        for n in range(current - 1, 0, -1):
            summary = round_md(sim, n)
            if summary:
                with st.expander(round_label(n, m.get("rounds", {}).get(str(n), {}).get("verdict", "")), expanded=n == current - 1):
                    st.markdown(summary)


def ready_screen(sim: str) -> None:
    """The run finished: a check pops in, the tab title flashes, a chime plays and a desktop notification goes out."""
    move = action_of(sim)
    _, mid, _ = st.columns([1, 2, 1])
    with mid:
        st.markdown(f"""<div class="obtain ready pop">
<div class="check-wrap"><span class="burst"></span><span class="burst b2"></span><div class="check"><svg viewBox="0 0 24 24" width="58" height="58" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="M6 12 10 16 18 8"/></svg></div></div>
<h2>Your insight is ready</h2><p class="muted">{esc(move)}</p></div>""", unsafe_allow_html=True)
        space(1.4)
        if st.button("View insight", type="primary", width="stretch"):
            st.query_params["seen"] = "1"
            st.rerun()
    st.toast("Your insight is ready", icon="✅")
    st.html("""<script>
(function () {
  if (window.__ilAnnounced === %s) return;
  window.__ilAnnounced = %s;
  const ready = "✓ Insight ready · InsightLabs";
  clearInterval(window.__ilFlash);
  window.__ilFlash = setInterval(function () {
    if (!document.hidden) { document.title = ready; clearInterval(window.__ilFlash); return; }
    document.title = document.title === ready ? "InsightLabs" : ready;
  }, 1000);
  document.title = ready;
  try {
    const A = window.AudioContext || window.webkitAudioContext, ctx = new A();
    [[659.25, 0], [987.77, 0.16]].forEach(function (n) {
      const o = ctx.createOscillator(), g = ctx.createGain(), t = ctx.currentTime + n[1];
      o.type = "sine"; o.frequency.value = n[0]; o.connect(g); g.connect(ctx.destination);
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(0.18, t + 0.02);
      g.gain.exponentialRampToValueAtTime(0.0001, t + 0.6); o.start(t); o.stop(t + 0.65);
    });
  } catch (e) {}
  if (window.Notification && Notification.permission === "granted") {
    const n = new Notification("Your insight is ready", {body: %s, tag: %s});
    n.onclick = function () { window.focus(); n.close(); };
  }
})();
</script>""" % (json.dumps(sim), json.dumps(sim), json.dumps(move[:140]), json.dumps(sim)), unsafe_allow_javascript=True)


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
        a, b = st.columns(2)
        if a.button("Accept and continue", type="primary", width="stretch"):
            launch("-c", f"from agents.sim import run_round, auto; print(run_round({sim!r}, accept_failed=True), flush=True); "
                         f"print(auto({sim!r}), flush=True)")
            st.rerun()
        if b.button("Stop", width="stretch"):
            subprocess.run([sys.executable, "-m", "agents.sim", "stop", sim, "--note", "stopped from the Streamlit UI"], cwd=ROOT)
            reset()
            st.rerun()
    elif "cap" in last:
        st.warning(f"**Spend reached the ${CAP_USD} cap** (${m.get('cost_usd', 0):.2f}). Allow up to $25 to finish the run?")
        if st.button("Allow $25 and resume", type="primary", width="stretch"):
            agent_run(sim, "--max-cost", "25")
            st.rerun()
    else:
        st.error("**The run was interrupted** (for example a Maritime timeout or a spending limit). "
                 "Finished stages are kept and not paid for twice." + (" Resuming makes paid calls." if live else ""))
        why = next((line.strip() for line in reversed(log_text(name).splitlines())
                    if line.strip() and not line.startswith("AGENT-RUN")), "")
        if why:
            st.markdown(f'<p class="lastlog">Last message: {esc(why)}</p>', unsafe_allow_html=True)
        if st.button("Resume", type="primary", width="stretch"):
            agent_run(sim)
            st.rerun()


def trajectory(v: dict):
    """3-year value per round: green segments where it rose, red where it fell, blue low–high band."""
    pts = [("Start", v["initial"], v["initial"], v["initial"])] + [(f"R{p['round']}", p["value"], p["low"], p["high"]) for p in v["per_round"]]
    order = [p[0] for p in pts]
    band = pd.DataFrame([{"x": x, "low": lo, "high": hi} for x, _, lo, hi in pts])
    segs = pd.DataFrame([{"x": pts[i + j][0], "y": pts[i + j][1], "seg": i, "c": GREEN if pts[i + 1][1] >= pts[i][1] else RED}
                         for i in range(len(pts) - 1) for j in (0, 1)])
    dots = pd.DataFrame([{"x": x, "y": y, "low": lo, "high": hi} for x, y, lo, hi in pts])
    xenc = alt.X("x:N", sort=order, title=None, axis=alt.Axis(labelAngle=0))
    chart = alt.Chart(band).mark_area(color=BLUE, opacity=.14).encode(x=xenc, y=alt.Y("low:Q", scale=alt.Scale(zero=False), title="€M"), y2="high:Q") + \
        alt.Chart(segs).mark_line(strokeWidth=3.5).encode(x=xenc, y="y:Q", detail="seg:N", color=alt.Color("c:N", scale=None)) + \
        alt.Chart(dots).mark_circle(size=80, color="#F2F6FB").encode(x=xenc, y="y:Q", tooltip=[
            alt.Tooltip("x:N", title="Round"), alt.Tooltip("y:Q", title="Base €M"), alt.Tooltip("low:Q", title="Low"), alt.Tooltip("high:Q", title="High")])
    return chart.properties(height=300, background="transparent").configure_axis(
        labelColor=MUTED, titleColor=MUTED, gridColor="#1E2833", domainColor="#1E2833", tickColor="#1E2833", labelFontSize=12
    ).configure_view(stroke=None)


def run_date(sim: str) -> str:
    created = (read_json(SIM_DIR / sim / "simulation_config.json") or {}).get("created", "")
    try:
        d = dt.datetime.fromisoformat(created)
        return f"{d.day} {d:%B %Y · %H:%M} UTC"
    except ValueError:
        return sim


def insight(sim: str) -> None:
    out = OUT_DIR / sim
    m, quant = manifest(sim), read_json(out / "quantitative_results.json") or {}
    metrics = {x["key"]: x for x in quant.get("metrics", [])}
    v = metrics.get("value_3y")

    space(1.6)
    back, title = st.columns([1, 8], vertical_alignment="center")
    if back.button("Back", icon=":material/arrow_back:", width="stretch"):
        reset()
        st.rerun()
    title.markdown(f'<div class="rundate">{run_date(sim)}'
                   f'{" · rehearsal" if sim.endswith("-mock") else ""}</div>', unsafe_allow_html=True)

    value_html = ""
    if v:
        pct = v["cumulative_change"] / v["initial"] * 100 if v["initial"] else 0
        value_html = (f'<div class="value"><b>{fmt(v["final"], v["unit"])}</b><span class="{"up" if pct >= 0 else "down"}">'
                      f'({pct:+.2f}%) {"↗" if pct >= 0 else "↘"}</span></div>')
    space(1.4)
    st.markdown(f'<div class="card move"><div class="icon" aria-hidden="true">i</div><div><div class="label">'
                f'Strategic move tested</div><div class="text">{esc(action_of(sim))}</div></div>{value_html}</div>',
                unsafe_allow_html=True)
    space(1.6)
    st.markdown(f'<div class="insight"><div class="label">The insight</div><div class="text">{esc(headline(sim))}</div></div>',
                unsafe_allow_html=True)
    space(3)

    chart_col, side = st.columns([1.7, 1], gap="large")
    with chart_col:
        if v and v.get("per_round"):
            st.markdown('<div style="color:#F2F6FB;font-weight:700;font-size:1.1rem;margin-bottom:1rem">3-year value</div>',
                        unsafe_allow_html=True)
            st.altair_chart(trajectory(v), width="stretch")
    with side:
        coach = (m.get("next_action") or {}).get("text", "")
        first = coach.strip().splitlines()[0] if coach.strip() else ""
        st.markdown(f"""<div class="tip"><div class="head">Coach's next move</div>
<div class="hl">{esc(first) or "No further action proposed."}</div></div>""", unsafe_allow_html=True)
        mode = "Rehearsal" if sim.endswith("-mock") else "Live agents"
        st.markdown(f"""<div class="tip"><div class="head">About this run</div>
<div class="muted">{mode} · {len(m.get("rounds", {}))} rounds · ${m.get("cost_usd", 0):.2f}<br>A rehearsal, not a forecast.</div></div>""",
                    unsafe_allow_html=True)

    space(2)
    shown = [metrics[k] for k in KPIS if k in metrics]
    for col, x in zip(st.columns(len(shown) or 1, gap="medium"), shown):
        change = x.get("cumulative_change", 0)
        col.metric(x["label"], fmt(x["final"], x["unit"]), delta=delta_text(change, x["unit"]),
                   delta_color="off" if not round(change, 2) else "inverse" if x["key"] in LOWER_IS_BETTER else "normal",
                   help=metric_note(x))

    space(3)
    docs = [("Summary", "executive_summary"), ("Recommendations", "strategic_recommendations"), ("Action plan", "action_plan"),
            ("Opportunities", "opportunities"), ("Risks", "contingencies_and_risks"), ("Signals to watch", "monitoring_signals")]
    docs = [(name, f) for name, f in docs if (out / f"{f}.md").exists()]  # runs before COMP's opportunities have no such file
    tabs = st.tabs([name for name, _ in docs] + ["Round by round"])
    for tab, (_, f) in zip(tabs, docs):
        tab.markdown(read_md(out / f"{f}.md"))
    with tabs[-1]:
        for n in range(1, ROUNDS + 1):
            text = round_md(sim, n)
            if text:
                with st.expander(round_label(n, m.get("rounds", {}).get(str(n), {}).get("verdict", ""))):
                    st.markdown(text)


# ── Page ────────────────────────────────────────────────────────────────────────────────────

shared_runs_synced()  # teammates' runs appear in Recent insights (Workstream A hook, agents/records.py)
run = st.query_params.get("run")
sim = st.query_params.get("sim") or (sim_of(run) if run else None)
state = run_state(run) if run else None
top_bar()

if run and state == "done" and sim and has_insight(sim) and not st.query_params.get("seen"):
    ready_screen(sim)
elif run and state in ("running", "stopped", "error") and not (sim and has_insight(sim)):
    tracking_header(run, state, sim)
    st.fragment(run_every=3)(tracking)(run)
elif sim and has_insight(sim):
    insight(sim)
elif st.session_state.get("confirm"):
    confirm(st.session_state.confirm)
else:
    home()
footer()
