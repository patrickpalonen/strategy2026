# Task for the GeneratorAgent

The team edits this file; the CoachAgent never changes it.

## Challenge
Atenos, "See the response before you move" (resources/atenos-brief.md). Build a **Strategic Response Simulation** for the fictional company Vireon: play a strategic move against its environment over several rounds, so a leadership team of 5-8 people can see how competitors, customers, distributors, regulators and their own people respond **before** they commit. The aim is to expose weaknesses, interactions and opportunities. It is a rehearsal, not a forecast.

Case snapshot date: **2026-11-23**. Anything after this date is simulated, never observed.

## The move to test
Commit the EUR 6M 2027 spearhead budget, while the US tariff response (hold prices, surcharge or bring US final assembly forward) is still open.

## Alternatives (evaluate all three from the same starting point, horizon and method)
- **A. Southeast Asia all-in:** The proposal as written: all EUR 6M into Southeast Asia, US prices held, Brno unchanged. (source: decisions.csv spearhead-southeast-asia; spearhead_budget.csv)
- **B. US spearhead:** EUR 6M into the US: own US sales office plus bringing separator final assembly to the US forward. (source: decisions.csv spearhead-southeast-asia alternative; hold-us-prices tripwire response options)
- **C. Staged SEA + incentive fix + US option:** EUR 4M into SEA now, EUR 2M held as a reserve released to the US if a tariff signal fires; the 2027 incentive plan is re-aligned at the December review. (source: assumption (our framing); incentive_plan_2027.csv Review row (changed only at the start of a fiscal year, reviewed each December))

Horizon: 3 years. Spend is a one-off in 2027; revenue and margin effects are assumed to persist for 3 years (assumption, rehearsal not forecast).

## Actors (pick the ones that matter; each acts on its own incentives and only on what it can know)
- Harbor Ridge (US distributor) (outside)
- US customers (utilities and food processors) (outside)
- Tallgrass Pump Works (US rival) (outside)
- Regional SEA competitor (outside)
- US trade policy (outside)
- Sales director and regional sales teams (inside)
- Brno operations (COO Aino Niemi) (inside)
- CFO Mikko Saar and Service EVP Oskari Laine (inside)

## Rounds
- Round 1 (Dec 2026 - Feb 2027): The announcement and first reactions.
- Round 2 (Mar - Jun 2027): Second-order effects (incentive behaviour, Brno delivery, renewals) and a surprise. Optional surprise you may use: Surprise: a US-EU tariff deal is announced in January 2027 and US tariffs on EU goods end in February 2027.
- Round 3 (Jul - Dec 2027): Consolidation: who has gained, who has lost, and where the plan now stands.

## Reference figures for the open US separator book (us_separator_orders_open.csv, tariff_schedule.csv)
- 11 open US separator orders, EUR 6.2M at list value. 4 customers ask for price protection (US-SEP-2601, 2603, 2604, 2605; EUR 2.25M of list).
- Distributor commission (Harbor Ridge) 23% of list = EUR 1.426M; net revenue EUR 4.774M; cost of goods excluding duty EUR 2.984M.
- Duty is charged on list value: EUR 310k at 5%, EUR 930k at 15%. Margin = (net revenue - cost of goods - duty) / net revenue: 31% at 5% duty, 18% at 15% duty.
- Separator tariff: 2% until 2026-07-31, 5% Aug-Oct 2026, 15% from 2026-11-01. Pump tariff (EU-made dosing and process pumps): 15% since 2025-09-01. They are different products; don't mix them.
- The 11 orders plan 8,120 Brno assembly hours in total.

## Starting state (core/vireon.py initial_state)
- US duty rate on EU equipment: 15.0 % [FACT] (source: tariff_schedule.csv (15% from 2026-11-01))
- US service renewal rate: 84.0 % [FACT] (source: us_service_renewals_quarterly.csv 2026-Q3 84.2%)
- Brno assembly hours a week for US orders: 376.0 h/week [FACT] (source: brno_assembly_hours_weekly.csv 2026-11-23 (plan))
- Share of separator value with price protection: 0.363 share [DERIVED] (source: us_separator_orders_open.csv: EUR 2.25M of EUR 6.2M list asks for protection)
- Probability US tariffs end within 12 months: 27.0 % [FACT] (source: us_tariffs_end_probability_daily.csv 2026-11-23)
- SEA dosing-pump market growth: 10.4 % [FACT] (source: dosing_pump_market_annual.csv 2026E; proposal range 8-11%)
- Open US separator orders: 6.2 EUR M [FACT] (source: us_separator_orders_open.csv)
- SEA revenue (last 12 months): 32.1 EUR M [FACT] (source: revenue_margin_monthly.csv SEA all lines Dec 2025-Nov 2026)
- US equipment revenue (last 12 months): 58.03 EUR M [FACT] (source: revenue_margin_monthly.csv)
- Spearhead budget 2027: 6.0 EUR M [FACT] (source: spearhead_budget.csv)

## Competitors in the data (us_pipeline_deals.csv: US deals Vireon lost, by competitor; events_log.csv)
- Pump rivals, which won only dosing- and process-pump deals: Tallgrass Pump Works (52 won, 29 on price), Keelson Metering (56) and Bramwell Fluid Controls (56).
- Separator rivals: Cobalt Creek Process (8 separator deals won) and Northgate Separation (5).
- Tallgrass and Keelson raised US list prices about 1.5% (events_log.csv, 2025-07). Tallgrass opened a second US plant with 8-week lead times (events_log.csv, 2026-05-14).
- The data has nothing on any competitor's duty position, separator plans, quotes to Vireon's customers, or knowledge of the price-protection requests. Those requests went to Harbor Ridge (events_log.csv, 2026-10-22).

## Output requirements
- Tag every number and claim inline: [FACT: file.csv], [CALC], [ASSUMPTION], [SIMULATED]. Simulated outcomes are ranges or directions, not false-precision point values.
- Every simulated consequence names its trigger and the mechanism that links them.
- Each round builds on the previous round's world state; don't drop or double-count earlier effects.
- Respect capacity (Brno hours, fitters leaving), budget (EUR 6M) and the incentive plan (changed only at the start of a fiscal year).
- Name the load-bearing assumptions, the break-even points where the ranking of alternatives flips, and the signals to watch.
- State the draft's own limitations and open questions.
- Stay compact: one or two sentences per field, at most about 1,800 words in total.

## Lessons from verifier rejections (the reviewer can't see the datasets, only your draft)
- Cite the file for every figure, even well-known ones: group revenue about EUR 520M (company_profile.csv), the US 12% surcharge (spearhead_market_comparison.csv). Anything not in the case data is an [ASSUMPTION] with a one-line basis. Never tag something FACT from a source you say you didn't read.
- Probabilities and thresholds (for example a tariff-persistence flip point) need a stated basis: a case figure or a CALC shown once.
- Play the rounds in the world where US tariffs stay. That's the base case: the market prices a 27% chance they end (us_tariffs_end_probability_daily.csv). In the comparison, also state how each alternative changes if the tariff-end surprise happens. Claim robustness across both worlds only if you show both.
- Treat the alternatives alike. A fix that doesn't depend on the budget split (such as re-aligning incentives at the December review) is either available to every alternative, or you say why it isn't. Compare all of them with the same simple method over the 3-year horizon: incremental gross margin minus spend, as a [SIMULATED] range.
- Actors who lose pay, commission or status push back. Sales teams paid on US bookings resist a shift away from the US, and Harbor Ridge resists losing commission. Show the reaction and its cost.
- Every revenue or margin change needs a trigger, a mechanism and a basis for its size (case growth rates, pipeline, price position). No "both channels grow" without a mechanism.
- Keep the book consistent across rounds. Orders shipped in an earlier round keep the duty they shipped at, and later changes apply only to what's left.
- Any capacity increase (Brno fitters, hours) needs who, when and the cost, or the alternative carries the shortfall as a risk.
- Label time status: historical figures with their date, estimates such as 2026E as estimates, and everything after 2026-11-23 as [SIMULATED].
- Under limitations, list what you didn't simulate and any inconsistency you know of.
- Competitors: use only the facts in the Competitors section. Anything else about a competitor (its duty position, separator plans, quotes to Vireon's customers, what it knows) is an [ASSUMPTION] with a basis, never a FACT.

## Case data (generated from data/vireon by core/vireon.py fact_sheet())
# Company: Vireon (fictional industrial pump and separator maker, ~EUR 520M revenue)
Case date: 2026-11-23

## Open decisions and tripwires (decisions.csv)
- renew-service-contracts (adopted, owner Oskari Laine): Renew US lifecycle service contracts at list price without renewal discounts. Tripwire: Revisit renewal pricing when fewer than 90 percent of contracts renew. Status: Condition met: 84% on 2026-10-16
- hold-us-prices (adopted, owner Jonas Lehto): Keep US list prices on Tampere-built separators and absorb the US tariff on EU process equipment in the margin. Tripwire: Revisit US pricing when the tariff reaches 10 percent. Status: Fired: 15% on 2026-10-21; response (hold, surcharge or bring US final assembly forward) still open
- brno-assembly (adopted, owner Aino Niemi): Assemble the separators of US orders at the Brno plant and keep Tampere for European orders. Tripwire: Revisit when Brno's assembly hours for US orders fall below 400 a week. Status: Armed: last instrument reading 410 on 2026-10-19 (weekly data in brno_assembly_hours_weekly.csv)
- spearhead-southeast-asia (proposed, owner Demo presenter (sales director)): Invest next year's EUR 6 million spearhead market budget in Southeast Asia, building on the Singapore team, and do not make the US the spearhead market this year. Tripwire: Revisit if the effective US duty rate on EU dosing-pump imports falls below 5%. Status: Armed: 15.1% on 2026-11-04

## Load-bearing assumptions (assumptions.csv)
- us-tariff: The US tariff on EU process equipment stays below 10 percent. Latest: not holding
- brno-hours: The Brno plant gives at least 400 assembly hours a week to US orders. Latest: holding
- renewal-rate: At least 90 percent of US lifecycle service contracts renew at list price. Latest: weakened
- sea-demand: Demand for dosing pumps in Southeast Asia keeps growing at least 8% a year. Latest: not read
- us-tariffs-stay-high: US tariffs on EU-made pumps stay high, which limits Vireon's ability to compete against local US players. Latest: holding
- one-market-focus: Putting the whole 6 million and Vireon's effort behind one market grows revenue faster than splitting it between two. Latest: not read

## Latest instrument readings (instrument_readings.csv)
- 2026-07-06 renewals = 94 (holding): 17 of 18 contracts renewed.
- 2026-08-03 tariff-rate = 5 (holding): The tariff is 5 percent.
- 2026-09-14 brno-assembly-hours = 480 (holding): Brno is fully staffed.
- 2026-10-16 renewals = 84 (weakened): Three of 19 contracts asked for a discount and lapsed.
- 2026-10-19 brno-assembly-hours = 410 (holding): Two fitters leave Brno in November.
- 2026-10-21 tariff-rate = 15 (not holding): The US raises the tariff to 15 percent from November.
- 2026-11-04 us-duty-rate = 15.1 (holding): Read from the sales notes.
- 2026-11-04 tariffs-end-probability = 29 (holding): Read from the sales notes.
- 2026-11-04 lost-on-price = 30 (weakened): Read from the sales notes (October).
- 2026-11-15 tariffs-end-probability = 31 (holding): Prediction market price.

## 2027 incentive plan (incentive_plan_2027.csv)
- Sales leadership bonus (Sales director): Annual bonus weighted 60% on US bookings growth through Harbor Ridge and 40% on group bookings growth
- US entry bonus (Sales director): One-time bonus of three months' salary when Vireon opens its own US sales office in 2027
- New-market accelerator (Regional sales teams): 1.5x commission applies only to bookings in North America
- Southeast Asia quotas (Singapore, Jakarta and Ho Chi Minh City teams): Flat quotas with standard commission and no new-market accelerator
- Southeast Asia new hires (New hires in Southeast Asia): No commission in the first six months
- Executive long-term incentive (Leadership team): Share awards vest only when the Americas reach 25% of group revenue by end of 2028; Southeast Asia revenue does not count
- Distributor rebate (Harbor Ridge): 3% rebate on US volume growth, paid from the international growth budget
- Review (Leadership team): Reviewed each December; changed only at the start of a fiscal year

## Spearhead proposal (spearhead_market_comparison.csv, spearhead_budget.csv)
- Market growth for dosing pumps: SEA 8-11% a year | US 5-6% a year
- Existing presence: SEA Sales and service team in Singapore | US Distribution through Harbor Ridge
- Tariff on pumps shipped from Europe: SEA 0-5% under trade agreements | US 15% on EU-made pumps
- Price position against local competitors: SEA At par | US 12% surcharge on the US price list to cover the tariff
- Lost deals with price as the reason: SEA - | US 40-45% of lost deals (Harbor Ridge pipeline)

## Recent events (events_log.csv, last 12)
- 2026-10-20 [meeting, ] Leadership team weekly: US tariff, Brno staffing, US service renewals
- 2026-10-21 [tariff, United States] US raises its tariff on EU process equipment from 5% to 15% from 1 November
- 2026-10-22 [distributor, United States] Harbor Ridge reports that four of the eleven open separator customers ask for price protection (Juniper Reach Poultry Processing; Brindlemoor Regional Water Utility; Juniper Reach Wastewater Commission; Rushholt Produce Packers)
- 2026-10-26 [meeting, United States] US tariff response meeting: hold list prices, add a surcharge, or bring US final assembly forward (outcome open)
- 2026-10-28 [meeting, Czechia] Brno assembly capacity meeting
- 2026-10-31 [orders, United States] US separator shipments pulled forward before the 15% tariff: 5 units in October, none in November
- 2026-11-01 [tariff, United States] 15% US tariff on EU process equipment takes effect: 15% on everything Vireon ships from Europe
- 2026-11-04 [reading, United States] Spearhead indicators: US duty rate 15.1%, tariff-end probability 29%, lost-on-price share 30% (October)
- 2026-11-06 [people, Czechia] First Brno fitter leaves
- 2026-11-15 [market, United States] Prediction market: 31% that US tariffs on EU goods end within 12 months
- 2026-11-16 [decision, Southeast Asia] Sales director proposes Southeast Asia as the 2027 spearhead market (EUR 6M)
- 2026-11-20 [people, Czechia] Second Brno fitter leaves
