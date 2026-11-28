# Atenos SRS: implementation blueprint (pp, Session 00 PM; approved Sat 28 Nov ~11:40 EET)

## Context
- **Challenge:** Atenos "See the response before you move" (picked on the platform). Submission is due **Sun 29 Nov 15:00 EET (strict)**, then a 5–10 min partner demo.
- **What we'll do:** demonstrate an AI-assisted Strategic Response Simulation (SRS) on the Vireon case, so a leadership team can rehearse how others answer a move before they commit to it.
- **Decisions:** Patrick approved all six defaults on Sat ~11:35. Veikka still has to confirm D3–D10 at the 13:00 sync.
- **What this PM session does after approval:**
  - Commit this blueprint and the decision log.
  - Draft the shared contract for Veikka's sign-off.
  - Hand off to sessions 01–03 (04 starts at 21:00).
- No product code is written in this session.

Sources:
- `resources/atenos-brief.md`
- `data/raw/vireon/brief.pdf` and `case.pdf`
- `data/vireon/README.md` + CSVs
- `drafts/pp-vireon-findings.md`
- the prompthack MCP
- a code audit of `core/` and `agents/`

E = confirmed, A = our assumption.

## 1. Objective and value proposition
- **Product:** a reusable SRS engine demonstrated on Vireon. The company is a *data pack* (CSVs + `srs_config.json`). Only the Vireon pack ships.
- **Move under test:** the €6M 2027 spearhead, coupled with the US tariff response. The alternatives:
  - **A** SEA all-in
  - **B** US spearhead (US final assembly + office)
  - **C** staged SEA + incentive-plan fix + a US option released by a tripwire
- **Value:** in minutes rather than weeks, the team sees how the move plays out: the € range per alternative, the broken load-bearing assumptions, and the contingencies and signals to watch. It is strategic rehearsal, not a forecast.
- **The memorable insight** (A, to be confirmed by the live run): "The SEA plan is undermined from inside before any competitor moves. The incentives pay for the US, and the Brno tripwire has already fired. The round-2 tariff deal flips the ranking, unless you fix incentives first (C)."

## 2. Method and architecture
```
Setup (move, alternative, low/base/high assumptions, surprise toggle)
  └─ vireon.load_state()  → initial state Metrics (FACT/DERIVED)
for alt in A,B,C   (parallel threads)
  for round 1..3   (sequential; periods: R1 Dec–Feb, R2 Mar–Jun + scripted tariff deal, R3 Jul–Dec 2027)
    GEN   1 batched call: 6 actors react to state + prior reactions → bounded param shifts + "because"
    VER   Python checks (bounds, citations exist, sign vs stance) + 1 medium-effort LLM check → ok/qualified/rejected
    ENGINE deterministic: apply accepted shifts (low/base/high) → new state Metrics (SIMULATED)
    COACH 1 call: choose company counter-response within the alt's policy → feeds next round
COMPARE (Opus 1 call): rank, contingencies, decision triggers mapped to instruments.csv
```
- **Actors (6):**
  - Outside: Harbor Ridge (distributor); US customers (price protection, service renewals); Tallgrass (US rival); SEA regional rival; US trade policy.
  - Inside: Sales director + sales teams (incentives); Brno operations; CFO / service EVP.
- **Cross-actor effects:** each actor sees the previous round's reactions. There are no within-round interactions.
- **User input:** none mid-run in the MVP (an interactive pause is a stretch goal).

## 3. AI roles and OpenRouter configuration (all in-process through `core/llm.py`)

| Role | Model | Effort | Calls per run |
|---|---|---|---|
| GEN | Sonnet 5.5 | medium | 9 |
| VER | Python + Sonnet 5.5 | **medium** (minimum; it's the convergent agent that weighs the evidence into a concise verdict) | 9 |
| COACH | Sonnet 5.5 | medium | 9 |
| COMPARE | Opus 5.5 | high | 1 |

- **Model IDs:** set from `.env`/options, never hardcoded (CLAUDE.md). They're added as `SRS_MODEL_GEN`, `SRS_MODEL_COACH` and `SRS_MODEL_COMPARE`, falling back to `OPENROUTER_MODEL`. Effort goes through `extra_body={"reasoning":{"effort":…}}`, the pattern already in `agents/common.py:125`.
- **JSON handling:** use `llm.ask_json`. Check the shape in Python, retry once, and on failure set `Result(error=…)` for that round only.
- **Maritime:** off the critical path. The VMs are async git-cycle workers (E: `agents/server.py:30-38`), so they can't sit in the loop. The optional add-on after 21:00 is a signal-watcher agent. Leave the error-state `*-agent-1` VMs alone; cleaning them up needs a person's OK.

## 4. Data and quant method
**CSVs used (14):**
- decisions, assumptions, instruments, instrument_readings
- spearhead_budget, spearhead_market_comparison, dosing_pump_market_annual
- us_separator_orders_open, us_service_renewals_quarterly, harbor_ridge_monthly
- brno_assembly_hours_weekly, incentive_plan_2027, tariff_schedule, events_log
- plus people for the actor names

**Deterministic engine** (`core/engine.py`, pure functions, all money in €):
- **US separator margin** on the €6.2M of open orders, as a function of duty rate and the price-protection share. Duty is on list and the 23% commission comes off revenue. It must reproduce 31.0% at 5% duty and 18.0% at 15% duty.
- **US service revenue at risk** = annual value due × (1 − renewal rate). Base: 84%, Q3 2026.
- **Harbor Ridge:** the rebate and volume as a function of YoY growth.
- **Brno:** US assembly hours vs the 400 h tripwire → € of orders at delivery risk.
- **SEA 2027 revenue:** €13.4M base × (market growth 8–11% + share gain from spend).
- **Budget:** allocation per alternative.
- **Output:** the 2027 gross-margin delta vs baseline, low/base/high per alternative.
- **Sensitivity:** the break-even US duty rate and the break-even renewal rate at which A and B swap.

**How the AI feeds the engine:** it may only output `param_shifts` within bounds set in `data/vireon/srs_config.json` (e.g. renewal_rate −15…+3 pts), each with a `because` citation. The engine clamps them, and VER flags anything out of bounds.

**Labels on every Metric:**
- FACT: from a CSV
- DERIVED: calculated from facts
- ASSUMPTION: a user slider
- AI_HYPOTHESIS: a GEN shift
- SIMULATED: an engine output after the shifts

The UI shows "rehearsal, not forecast". **Data rules:** the platform publishes none, and the Vireon data is public mock data (E). The tariff deal is the README's scripted event, shown with its source.

## 5. Shared contract (`core/contract.py`, shared, one dedicated commit after Veikka OKs it)
Add the following and keep `Query`/`Result` working:
```python
Kind = Literal["FACT","DERIVED","ASSUMPTION","AI_HYPOTHESIS","SIMULATED"]
@dataclass Metric:      key, label, value, unit, kind, low=None, high=None, source=""
@dataclass Reaction:    actor, side("outside"|"inside"), action, stance(-2..2), intensity(1..3),
                        because, param_shifts: dict[str, list[float]] (low,base,high),
                        verdict("ok"|"qualified"|"rejected"), ver_note=""
@dataclass Round:       n, period, event: str|None, reactions: list[Reaction],
                        company_response: dict(action, rationale), state: list[Metric], flags: list[str]
@dataclass AlternativeRun: id, name, policy, rounds: list[Round], outcome: list[Metric],
                        broken_assumptions: list[str], contingencies: list[str],
                        triggers: list[dict(signal, instrument_id, threshold, action)]
@dataclass SimulationRequest: company="vireon", move, alternatives=["A","B","C"],
                        assumptions: dict[str,"low"|"base"|"high"], surprise=True, rounds=3
@dataclass SimulationResult: initial_state: list[Metric], alternatives: list[AlternativeRun],
                        comparison: dict(ranking, recommendation_md, summary_md), cost_usd=0.0, error=""
def get_simulator(mock=None) -> Callable[[SimulationRequest], SimulationResult]
```
**Mock:** `core/mock.py` gets `simulate()`, which loads `data/fixtures/vireon_srs.json`.
- First, a hand-written fixture by 13:30 (session 02), so the UI can start.
- At 21:00 it's replaced with a recorded live run.

## 6. UX and demo
- **Tab 1, Setup:** initial-state KPI tiles (FACT labels), the move, the alternatives A/B/C, low/base/high assumption selectors, the surprise toggle and the Run button.
- **Tab 2, Rehearsal:** an alternative selector and a round timeline. Each round shows an event banner, 6 actor cards (stance colour, intensity, `because`, VER verdict badge), the company response, and KPI deltas.
- **Tab 3, Compare & decide:** a low/base/high € bar per alternative, broken assumptions, contingencies, a trigger table (instrument → threshold → action) and the recommendation.
- **Demo (5 min):**
  1. Problem: 30 s
  2. Setup: 30 s
  3. Replay alternative A, R1 → R2 (tariff-deal surprise): 1.5 min
  4. Compare tab: the ranking flip and C's fixes: 1.5 min
  5. Live re-run of one alternative, or the triggers: 30 s
  6. What's next: 30 s
- **Fallback:** `USE_MOCK=1` replay.

## 7. Tasks (owner · depends on · acceptance)

| # | Task | Owner / session | Depends on | Acceptance | Due |
|---|---|---|---|---|---|
| T1 | Confirm D3–D10 + the contract with Veikka | pp (00) + vk | — | Contract committed to main | 13:00 |
| T2 | `srs_config.json`: actors, alternatives' policies, param bounds, surprise script, assumption ranges | 01 | — | Every bound cites a CSV/README fact or is marked A | 14:00 |
| T3 | Hand-written mock fixture + `mock.simulate()` | 02 | T1 | Loads into the contract types; UI can render all 3 tabs | 13:30 |
| T4 | `core/vireon.py` (load state) + `core/engine.py` | 02 | T2 | Tests reproduce 31.0%/18.0%, 84%, €6.2M | 15:00 |
| T5 | Prompts `prompts/srs_{gen,ver,coach,compare}.md` + `core/simulation.py` orchestrator | 02 | T4 | Offline run with a stubbed LLM completes 3×3 rounds | 17:00 |
| T6 | Engine/contract tests, VER rule tests, a per-run cost guard (stop above $3), timeouts | 03 | T4/T5 | `pytest` green; the guard is tested | 17:30 |
| T7 | Streamlit 3-tab UI against the mock | vk | T3 | All tabs render from the fixture; no keys shown | 18:00 |
| T8 | Integration on main: end-to-end with `USE_MOCK=1` | pp + vk | T5, T7 | A fresh pull runs | 18:00 |
| T9 | First paid live run (**needs Patrick's OK**), then record the fixture | 02/03 | T8 | Cost logged; the insight checked against the data | 21:00 |
| T10 | Write-up, pitch, demo script, cover screenshot | 04 | T9 | `templates/submission-checklist.md` complete | Sun 12:00 |
| T11 | Optional: Maritime signal-watcher add-on | 02 | T9 + spare time | Only if it costs < 2h | Sun 10:00 |

**Critical path:** T1 → T3 → T7 → T8 and T2 → T4 → T5 → T8 → T9 → T10. **Integration deadline:** Sat 18:00.

## 8. Git and collaboration
- **Branches:**
  - Patrick: `a/srs-engine` for `core/` (not contract/config), `prompts/`, `data/vireon/srs_config.json`, `data/fixtures/`, `tests/test_core*.py`.
  - Veikka: `b/srs-ui` for `app/` and `tests/test_ui*.py`.
- **Shared commits on main:** `core/contract.py`, `.env.example` (`SRS_MODEL_*`) and `requirements.txt` (pin `pandas`, which Streamlit already pulls in).
- **Merging:** merge to main at 15:00, 18:00 and 21:00 (`git pull --rebase`, then `pytest`). Each commit gets a `versions/README.md` entry (rule 14).

## 9. Cost and time (A; Opus price is from aggregators)
- **Per run:** 28 calls, about 6k tokens in and 2k out each (VER at medium adds reasoning tokens). Sonnet calls $2/$10 per 1M, the Opus compare about $4/$20 → **≈ $1.0 per run**. The $30 credit allows about 25 runs, and the plan is about 10.
- **Latency:** about 3–5 min per run (alternatives in parallel, rounds sequential), so the stage demo uses the recorded replay.

## 10. Risks and contingencies

| Risk | Mitigation |
|---|---|
| Invalid JSON from the AI | Schema check + 1 retry; on failure that round is shown as an error, not a crash |
| Too slow live | Recorded replay; re-run a single alternative live |
| Budget overrun | Per-run guard at $3; mocks during development; paid runs only on Patrick's OK |
| Numbers read as forecasts | Kind labels on every number + a "rehearsal" banner + low/base/high ranges |
| The insight doesn't emerge | `srs_config` actor briefs point to the traps (incentives, Brno, renewals) with citations; VER rejects unsupported claims |
| Windows setup (Veikka) unverified | vk runs `pytest` at 13:00 |
| Integration slip | Contract frozen at 13:00; 18:00 hard deadline; the mock keeps the UI independent |

## 11. Session handoffs (briefs to start them)
- **01 Research & Strategy** (fresh, pp): writes `data/vireon/srs_config.json` + `drafts/pp-srs-quant-spec.md`.
  - Actor profiles with data citations.
  - Alternative policies.
  - Param bounds (low/base/high).
  - The R2 surprise (tariff deal per the README).
  - The trigger mapping to `instruments.csv`.
  - No code.
- **02 Backend & AI** (fresh, pp, `a/srs-engine`): T3, T4, T5, T9 and T11. Reuse `core/llm.ask_json`, `core/prompts.load`, and the effort pattern from `agents/common.py`. Never call an SDK directly. Mock first.
- **03 QA** (fresh, pp): T6. Engine fact tests, VER rule tests, cost guard, a demo dry run with `USE_MOCK=1`. Later it reviews the live fixture for unsupported claims.
- **04 Final deliverables** (starts Sat 21:00): T10, using `templates/submission-checklist.md` and the platform write-up guide. It never submits without Patrick's explicit yes.
- **00 PM (this session):** the board, the decisions, the milestone check-ins, the platform actions (only on a yes).

## What this PM session does right after approval
1. Write this blueprint to `drafts/pp-srs-blueprint.md`. Add D5–D10 (approved Q1–Q6) and T1–T11 to `drafts/pp-coordination.md`. Add a `versions/README.md` entry, commit to main and push.
2. Propose sessions 01, 02 and 03 as cards with the briefs above, and give Patrick the 13:00 contract agenda for Veikka.

## Verification
- **This session:** `pytest` stays green (docs only), and `git show --stat` lists only the drafts and version-log files.
- **The build:**
  - Engine tests reproduce the README facts.
  - `USE_MOCK=1` runs end to end in Streamlit.
  - One live run is logged with its cost from `llm.last_usage`.
  - The insight is checked against the CSVs before it goes into the pitch.
