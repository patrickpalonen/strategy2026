# Coordination board: Veikka & Patrick

This board is the single source of truth for the timeline, our decisions and who does what. It's maintained by Patrick's PM session (`pp`). Veikka: add your notes in `drafts/vk-*.md` or tell Patrick, and they'll be merged in here.

**All times are EET (Helsinki).** Submission is **Sun 29 Nov 15:00 (strict, no late entries)**. Judging is right after: a 5–10 min demo and discussion with partners.

## Timeline and internal deadlines

| When | Milestone | Done? |
|---|---|---|
| Sat 10:00 | Opening ceremony: challenges revealed | done |
| Sat 11:00 | **Challenge picked** ([workflows/analyse-challenge.md](../workflows/analyse-challenge.md)). The platform allows picks until 18:00; we decide early | done (D3) |
| Sat 13:00 | MVP scope agreed, `core/contract.py` shape fixed (after lunch 13:00–14:00) | |
| Sat 18:00 | End-to-end demo runs on mocks (`USE_MOCK=1`). Challenge pick confirmed on the platform | |
| Sat 21:00 | Runs on real data/LLM; write-up draft exists | |
| Sun 10:00 | **Feature freeze**: only fixes and polish after this | |
| Sun 12:00 | Write-up, pitch and demo script final ([templates/submission-checklist.md](../templates/submission-checklist.md)) | |
| Sun 14:30 | **Submitted** on the platform (30 min buffer) | |
| Sun 15:10 | Judging demos | |

**Sync rhythm:** a 5-minute check-in at each internal deadline. Update the board and log the decisions made.

## Default split

| Area | Owner |
|---|---|
| Core: data, LLM pipeline, prompts (Workstream A) | Patrick (`pp`) |
| Strategic analysis, business case, PM board | Patrick (`pp`) |
| UI, demo flow (Workstream B) | Veikka (`vk`) |
| Pitch visuals, cover screenshot | Veikka (`vk`) |
| Write-up on the platform | Patrick drafts, Veikka reviews |

## Decision log

E = validated evidence, A = assumption (rule 9).

| # | When | Decision | Options considered | Rationale | Owner | E/A |
|---|---|---|---|---|---|---|
| D1 | Sat 09:30 | The coordination board lives in the repo (`drafts/pp-coordination.md`) | Repo markdown / Claude Doc / both | Versioned with the code, and both Claude sessions can read it | pp | E |
| D2 | Sat 09:30 | Minimal kit before the reveal: board, challenge-analysis workflow, submission checklist | Minimal kit / board only | Ready to score the challenges the moment they're revealed; no code, so the infra stays unchanged | pp | E |
| D3 | Sat 10:50 | **Main challenge: Atenos** (strategic response simulation). Maritime only as an add-on if it costs < 2h after the demo works | Atenos 21 / Viran 18 / Maritime 14 ([pp-challenge-analysis.md](pp-challenge-analysis.md)) | Best stack fit and lowest demo risk; Vireon data provided; already picked on the platform. Viran needs real backtested proof by Sunday | pp (vk to confirm) | E (scores partly A) |
| D4 | Sat 11:20 | **Demo move: the €6M Southeast Asia spearhead proposal**, coupled with the open US tariff response; 3 alternatives, 6 actors, 3 rounds, with a surprise tariff deal in round 3 | SEA spearhead / US tariff response alone / both | The open decision in the case; the data hides an incentive plan that contradicts it, a Brno tripwire that has already fired, and slipping US renewals, all of which a multi-round simulation can surface ([pp-vireon-findings.md](pp-vireon-findings.md)) | pp (vk to confirm) | E (findings), A (framing) |
| D5 | Sat 11:35 | **Scope:** a reusable SRS engine (company = data pack) demoed on Vireon. Alternatives: A SEA all-in, B US spearhead, C staged SEA + incentive fix + a US tripwire option | SEA+tariff / tariff only / SEA vs US only | Strongest inside-company story; the scripted tariff surprise fits. Blueprint: [pp-srs-blueprint.md](pp-srs-blueprint.md) | pp (vk to confirm) | E data, A framing |
| D6 | Sat 11:35 | **Mechanics:** 3 rounds over 12 months; the **tariff-deal surprise moves to R2** (replaces D4's R3); one batched GEN call per round for all 6 actors; COACH picks the response; no mid-run intervention in the MVP | batched / per-actor calls / interactive | Fewest calls, still shows second-order effects | pp (vk to confirm) | A |
| D7 | Sat 11:35 | **GEN, VER and COACH run as in-process roles** through `core/llm.py`, not on the Maritime VMs. Sonnet 5.5 at medium effort (VER medium minimum); Opus 5.5 high for the final compare. Maritime is an optional add-on after 21:00 | in-process / all Opus / Maritime workers | The audit found the VMs are async git-cycle workers with ~30 s `/chat` timeouts, so they can't sit inside an interactive loop | pp | E (code audit) |
| D8 | Sat 11:35 | **Python computes every €**. The AI gives only bounded param shifts with a `because` citation; every number is labelled FACT / DERIVED / ASSUMPTION / AI_HYPOTHESIS / SIMULATED | engine / AI-estimated / qualitative | The numbers stay defensible: rehearsal, not forecast | pp | E (README formulas) |
| D9 | Sat 11:35 | **UX: 3 tabs** (Setup / Rehearsal / Compare & decide). The demo replays a recorded run and re-runs one alternative live. Key insight: the SEA plan is undermined from inside, and the tariff deal flips the ranking unless the incentives are fixed | 3 tabs / single page / € first | Clear product feel; a reliable live demo | pp (vk to confirm) | A (insight to verify) |
| D10 | Sat 11:35 | **Execution:** the split and milestones in the blueprint §7; Claude sessions 01 Research, 02 Backend & AI, 03 QA, 04 Final | as proposed / pp helps UI / merge 01+02 | Parallel work against a frozen contract and a mock fixture | pp | — |

## Task board

Status: todo / doing / blocked / done.

| Task | Owner | Stream | Status | Due |
|---|---|---|---|---|
| Fetch the challenge briefs and save them to `resources/<partner>-brief.md` | pp | strategy | done | Sat 10:15 |
| Score the challenges and pick one (+ ≤1 backup) | pp + vk | strategy | doing (pp proposes Atenos, vk to confirm) | Sat 11:00 |
| Read Vireon case PDF + mock-data README, choose 1–2 demo moves ([pp-vireon-findings.md](pp-vireon-findings.md)) | pp | strategy | done | Sat 12:30 |
| Pick the challenge on the platform team page | pp | strategy | done (Atenos is picked) | Sat 18:00 |
| OpenRouter credit ($30, team key): **approved**. Each person copies it from the platform team page into their local `.env` (never commit it) | pp + vk | A | todo | now |
| T1: Confirm D3–D10 and the `contract.py` shape with Veikka. The contract is on main (v1.12): `get_simulator(mock=True)` returns a full `SimulationResult` | pp + vk | A/B | todo (vk to review) | Sat 13:00 |
| T2: `data/vireon/srs_config.json` (actors, policies, bounds, surprise, assumption ranges) + [pp-srs-quant-spec.md](pp-srs-quant-spec.md) | pp (00) | strategy | done (v1.11) | Sat 14:00 |
| T3: Hand-written mock fixture + `mock.simulate()` (replays `data/fixtures/vireon_srs_script.json` through the real engine) | pp (00) | A | done (v1.13) | Sat 13:30 |
| T4: `core/vireon.py` + `core/engine.py`, with tests that reproduce the README facts | pp (00) | A | done (v1.13) | Sat 15:00 |
| T5: SRS prompts + `core/simulation.py` orchestrator | pp (00) | A | done (v1.13) | Sat 17:00 |
| T6: Engine/VER tests, a per-run cost guard ($3), timeouts | pp (00) | A | mostly done (v1.13: 12 tests, cost cap); a demo dry run is still open | Sat 17:30 |
| T7: Streamlit 3-tab UI against the mock | vk | B | todo | Sat 18:00 |
| T8: Integration on main, end-to-end with `USE_MOCK=1` | pp + vk | A/B | todo | Sat 18:00 |
| T9: First paid live run (**pp's OK**), recorded as the demo fixture | session 02/03 | A | todo | Sat 21:00 |
| T10: Write-up, pitch, demo script | session 04 | strategy | todo | Sun 12:00 |
| T11: Optional Maritime signal-watcher add-on (< 2h) | session 02 | A | todo | Sun 10:00 |
| Fill in the write-up (name, tagline, story, cover, links) | pp (vk reviews) | strategy | todo | Sun 12:00 |
| Book a demo slot if the organisers publish slots | pp | strategy | todo | when published |

## Open questions / risks

- The OpenRouter key is approved, but still develop on mocks (`USE_MOCK=1`). Paid runs only on Patrick's OK.
- Maritime: `gen-agent`, `ver-agent` and `coach-agent` are sleeping; the `*-agent-1` duplicates are in an error state. Leave them alone (D7); cleaning up needs pp's OK.
- Mock replay result (hand-written replies, real engine numbers): A, the proposal, comes last with and without the tariff deal; C is the most robust. On paper, B beats A below ~5.5% US duty, close to the proposal's own 5% tripwire. To confirm in the first live run (T9).
- Opus 5.5 pricing comes from aggregators only (~$4/$20 per 1M tokens); check `llm.last_usage` on the first live run.
- Windows setup (Veikka) isn't verified yet (see v1.05). Veikka should run `pytest` early on Sat.
