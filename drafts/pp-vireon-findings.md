# Vireon case: findings and demo moves (pp)

Sat 28 Nov 2026, ~11:20 EET. Sources: Vireon case background PDF and Atenos brief PDF, and the 31 mock CSVs plus README (downloaded to `data/raw/vireon/`, gitignored; public hackathon mock data). File names below are in `data/raw/vireon/vireon-data/`. E = in the data, A = assumption or my inference.

## TL;DR
- **Demo move: the €6M Southeast Asia spearhead proposal** (`decisions.csv`, `spearhead-southeast-asia`). It is the decision the leadership team has open "today" (case date 2026-11-23). It's high-impact, it involves both inside and outside actors, and the data hides traps that a one-shot analysis misses but a multi-round simulation should catch.
- **Second move, coupled to the first: the open US tariff response** (hold list prices / add a surcharge / bring US final assembly forward). The two decisions interact through the same people, plant and distributor, which is the "effects that compound" story.
- The data is built so that **the proposal looks right on paper but the organisation is wired against it**. Surfacing that automatically is our strongest demo moment.

## The hidden traps (what a good simulation should surface)

| # | Finding | Evidence | Why it matters |
|---|---|---|---|
| 1 | **The incentive plan contradicts the SEA proposal.** The sales director (who wrote the proposal) gets a bonus weighted 60% on US bookings and a one-off bonus for opening a US office. The 1.5x accelerator applies only to North America. SEA quotas are flat, SEA new hires get no commission for 6 months, and the executive LTI vests only if the Americas reach 25% of revenue by 2028 ("SEA revenue does not count"). The plan can only change at the start of a fiscal year. | E `incentive_plan_2027.csv` | The inside actors (sales teams, new SEA hires, leadership) are paid to undermine the move. The brief's "Sales teams" example almost literally. |
| 2 | **Harbor Ridge's rebate is paid from the international growth budget**, so it competes with the €6M. US volume fell 27% YoY in Nov, so the rebate is ~0 now; a US recovery would claw back budget. | E `incentive_plan_2027.csv`, `harbor_ridge_monthly.csv` | Partner reaction: Harbor Ridge loses its growth story if Vireon deprioritises the US; likely to push for terms or drift to local brands. |
| 3 | **The Brno tripwire has already fired, but the decision table says "Armed".** US-order assembly hours: 410 (19 Oct) → 372, 368, 376 in Nov (below 400), with overtime rising to 12–16 h a week. Both fitters have left. | E `brno_assembly_hours_weekly.csv` vs `decisions.csv` | The 11 open US separator orders (€6.2M) are at delivery risk *while* the SEA push pulls attention. Operations example from the brief. |
| 4 | **US service renewals are slipping.** 94% → 84% in Q3 (3 of 19 asked for a discount and lapsed); Q4 so far: 9 of 10 renewed, 1 lapsed after a discount request, 10 open. | E `us_service_renewals_quarterly.csv` | Recurring revenue (~€2M+ per quarter due) that funds the move; customers' reaction to the tariff and the price policy is already visible. |
| 5 | **4 of the 11 open US separator orders ask for price protection.** Margin 31% → 18% at 15% duty if prices hold. | E `us_separator_orders_open.csv`, case PDF p3 | Customer reaction to the tariff response; the "one large customer switches, others follow" cascade. |
| 6 | **The US-tariff indicators are mixed, not clearly "stay high".** Duty is 15.1% (holding), tariffs-end probability 27–31% (holding), but the lost-on-price share fell to 30% in Oct ("weakened"), against the proposal's 40–45%. A local rival (Tallgrass) competes on lead time (8 weeks) rather than price. | E `instrument_readings.csv`, `us_lost_deals_price_share_monthly.csv`, `events_log.csv` | The proposal's main "why not the US" premise is softer than it reads. |
| 7 | **Atenos's own demo scripts a tariff deal in Jan 2027 and tariffs ending in Feb 2027** (deliberately left out of the data). | E README, last line | The organisers' intended "surprise event". Our round 2–3 should be able to inject it. It flips the "US tariffs stay high" assumption and makes an all-in SEA bet look premature. |
| 8 | The SEA market is real but small. Vireon's SEA dosing-pump revenue is €13.4M (2.9% share of a €458M market growing ~10%), against US €28.1M (1.7% of €1.7bn, shrinking share). A regional rival opened a service centre in Ho Chi Minh City in Feb 2026. | E `dosing_pump_market_annual.csv`, `events_log.csv` | SEA competitor reaction is already happening; the US is bigger in absolute terms. |

## Recommended demo setup

**Move under test:** "Put the whole €6M 2027 spearhead budget into Southeast Asia."

**Alternatives to compare in step 6** (A: framing ours):
1. SEA all-in (the proposal as written).
2. US spearhead (local final assembly / US office, which the incentives already favour).
3. SEA spearhead, plus fix the incentive plan and keep a US tripwire-triggered option (e.g. if the tariffs-end probability rises above 70%, release part of the budget to the US).

**Actors (6, from the data, no invented ones needed):**
- Outside: Harbor Ridge (distributor), US customers (the 4 asking for price protection + service-contract holders), US competitor Tallgrass Pump Works, SEA regional competitor, US trade policy / regulator.
- Inside: sales director + regional sales teams (incentives), Brno operations (Aino Niemi, COO), CFO Mikko Saar (margin), service EVP Oskari Laine (renewals).

**Rounds (3):** R1 the announcement and first reactions → R2 the second-order effects (incentive behaviour, Brno delays, renewals) → R3 a surprise event (the tariff deal, from finding 7) and the company's response.

**Outputs that map to the brief:** decision points, contingencies, risks, and *signals to watch* reuse `instruments.csv` (with its thresholds), which gives us traceable tripwires for free.

## Value metric (A, to build)
Per alternative after round 3, computed in plain Python from the CSVs (the LLM narrates, the numbers come from the data):
- € at risk: the open US orders at the 18% vs 31% margin (≈ €0.8M margin gap on €6.2M), plus US service contracts at risk (from the lapse rates), plus SEA revenue upside at 8–11% growth.
- The number of the proposal's load-bearing assumptions that the simulation flagged as broken or weakened (e.g. 3 of 3 for the SEA proposal, counting the incentive misalignment as an unstated assumption).
- "Blind spots found": the traps above that the original proposal doesn't mention (it mentions none of 1–5).

## Implications for the build (rule 1: keep it simple)
- Vireon context = a few CSVs loaded with pandas and summarised into a fixed context block; no RAG.
- Simulation = a loop of LLM calls (one per round, all actors in one structured JSON response per round). That's the cheapest and the most reliable to demo.
- Every actor reaction carries a `because` field that cites the CSV/fact it rests on (interpretability; cheap to add).
- Mock mode replays a pre-recorded run of this exact scenario, so Veikka can build the UI now.
