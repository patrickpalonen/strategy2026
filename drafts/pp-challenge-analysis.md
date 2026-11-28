# Challenge analysis (pp)

Sat 28 Nov 2026, 10:50 EET. Following [workflows/analyse-challenge.md](../workflows/analyse-challenge.md).
Sources: [resources/atenos-brief.md](../resources/atenos-brief.md), [resources/viran-brief.md](../resources/viran-brief.md), [resources/maritime-brief.md](../resources/maritime-brief.md). E = evidence from the brief, A = assumption.

**Platform status (E, `get_my_team`):** our team has already picked **Atenos** on the platform.

## Scores (1–5)

| Criterion | Atenos: response simulation | Viran: pre-tender signals | Maritime: best agent |
|---|---|---|---|
| Stack fit | **5** E. Multi-round LLM role-play of actors is exactly Streamlit + LLM | 3 A. Mostly data work (TED joins, date matching); the LLM is secondary | 4 E. `agents/` loop already exists, but it's a side-prize, not a strategy answer |
| Data | **4** E. Vireon case PDF + 31 mock CSVs provided | 4 E. HF starter set + free TED API, but big and messy | 2 E. None; bring your own |
| Demo-able in ~24h | **5** A. A move → 3 rounds → compare view runs on mocks quickly | 2 A. "Proof on real dated cases" needs real backtesting, which is slow and risky | 4 A |
| Measurable value | 3 A. Hard to put € on "risks surfaced"; can quantify via Vireon figures (e.g. margin at risk per scenario) | **5** E. Days of lead time, contracts won | 2 A |
| Partner appeal | 4 A. Strategy hackathon's core theme; no judges' notes published | 4 E. Clear criteria, but "we don't judge dashboards", so the Streamlit UI scores nothing | 2 E. Prize is credits |
| **Total** | **21** | 18 | 14 |

## Pick: Atenos (main). Backup: none needed; Maritime as an add-on

- Atenos wins on stack fit and demo risk, and it's what the team already picked.
- **Maritime can stack on top** (A: verify that the platform allows two picks): run the simulation as a Maritime agent that re-runs when a "signal to watch" fires. Only if it costs < 2h after the main demo works (rule 12).
- Viran is the strongest on measurable value but needs real backtested proof by Sunday; too risky for two people.

## One-screen brief: Atenos

- **Problem:** a 5–8 person leadership team commits to a big move after one or two meetings, without playing through how competitors, customers, regulators and their own staff will answer (E, brief).
- **User:** the leadership team (CEO/CFO/strategy lead) in a decision meeting; the strategy lead runs it beforehand.
- **Value metric (A, to validate on Vireon data):** per alternative, the € impact range after N rounds (revenue/margin at risk from the mock CSVs), plus the count of risks and decision points surfaced that weren't in the original proposal.
- **MVP scope:** input = a move (e.g. Vireon's spearhead market entry or the US tariff answer) + the Vireon context → the LLM plays 4–6 actors (inside and outside) over 3 rounds, updating a simple world state each round, the company responding → output = a round-by-round timeline, then a compare of 2–3 alternatives with contingencies, decision points and signals to watch.
- **Out of scope:** prediction accuracy claims, live market data, agent frameworks, a custom simulation engine beyond a loop of prompts.
- **Interpretability (A, not required but cheap):** every reaction cites the CSV row or brief fact it rests on.

## Next steps
1. Read the Vireon case PDF and mock-data README (pp), pick the 1–2 moves to demo.
2. Fix the `core/contract.py` shape with Veikka by 13:00.
