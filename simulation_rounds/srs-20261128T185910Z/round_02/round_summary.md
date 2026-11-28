# Round 2 of 5 (Mar - May 2027): srs-20261128T185910Z

**Strategic action tested:** Adapt, simplified. (1) Keep the 12% surcharge as a tariff pass-through with a written sunset if US duty falls below 10%. (2) The CFO alone grants waivers, and only for firm delivery dates or multi-year renewals; a weekly log tracks them. (3) Restore Brno US hours above 400 within the period through overtime and 1–2 loaned Tampere fitters, if Tampere confirms spare capacity, and open 2 fitter requisitions. Fund this from the operations budget, not the EUR 6M spearhead budget. (4) Ring-fence a small US retention reserve for service credits and response-time guarantees, with no list discounts. The reserve is the cost entry and the renewal shift is the only benefit channel. (5) Negotiate with Harbor Ridge to treat the surcharge as duty pass-through outside the 23% commission base, rather than imposing it unilaterally. Defer local assembly to a quantified study.

## Most significant stakeholder responses
- **us_customers** (R2-1, lands round 2): Unprotected customers try to qualify for waivers by committing to firm dates or offering multi-year renewals. They push renewal decisions into the reserve window to capture service credits. Others accept the surcharge but wait for Brno delivery proof.
- **harbor_ridge** (R2-2, lands round 3): Harbor Ridge accepts the exclusion conditionally. In return it asks that the 3% growth rebate be measured excluding tariff-driven volume loss, and for priority Brno slots for its four protection accounts.
- **brno_ops** (R2-3, lands round 2): The COO raises overtime and secures one Tampere fitter part-way through the period. The requisitions do not fill before the end of May.
- **sales_org** (R2-4, lands round 2): Sellers lose discretionary exceptions. They frame deals as firm-date or multi-year renewals to qualify, and escalate borderline cases. Some deals saved in round 1 are lost.
- **tallgrass** (R2-5, lands round 3): Tallgrass keeps targeting pump buyers among irritated accounts with its 8-week lead times. It does not escalate, and it cannot attack separators.

## Changes to the world state (engine-calculated)
- 3-year margin net of spend: 83.62 -> 82.01 EUR M (-1.61)
- Annual margin (touched businesses): 27.87 -> 27.44 EUR M (-0.43)
- US margin (equipment + service): 15.54 -> 15.1 EUR M (-0.44)
- Margin on the 11 open US orders: 21.8 -> 21.2 % (-0.6)
- Open US orders at delivery risk (Brno): 1.03 -> 0.69 EUR M (-0.34)
- US equipment volume change: -3.0 -> -4.5 % (-1.5)
- Brno hours a week for US orders: 376.0 -> 401.0 h/week (+25.0)
- Spearhead spend: 0.0 -> 0.3 EUR M (+0.3)

Applied: C1-4, C1-6, C1-7, ACT-2-brno_us_hours_weekly, ACT-2-reserve_released_m, C2-1, C2-3, C2-4. Rejected by Python checks: 0

## Cumulative since round 1
| Metric | Start | Now | Change | Unit |
|---|---|---|---|---|
| 3-year margin net of spend | 82.86 | 82.01 | -0.85 | EUR M |
| Annual margin (touched businesses) | 27.62 | 27.44 | -0.18 | EUR M |
| US margin (equipment + service) | 15.29 | 15.1 | -0.19 | EUR M |
| Margin on the 11 open US orders | 18.01 | 21.2 | +3.19 | % |
| Open US orders at delivery risk (Brno) | 1.03 | 0.69 | -0.34 | EUR M |
| US service renewal rate | 84.0 | 82.0 | -2.00 | % |
| US equipment volume change | 0.0 | -4.5 | -4.50 | % |
| Brno hours a week for US orders | 376.0 | 401.0 | +25.00 | h/week |

## Company response (GEN)
Adapt and harden. (1) Keep the 12% surcharge, the sunset and CFO-only waivers. Add a monthly cap of 1 new waiver and audit 100% of logged waivers against delivered firm dates; a missed date reverses the waiver. (2) Make Brno robust: hires from the open requisitions land in round 3. Run Brno at a 420 h target with overtime as a bridge only. (3) Answer Harbor Ridge: give priority Brno slots only to firm-date orders, sequenced by delivery date rather than by account. Put the rebate redefinition on the December 2027 incentive review, with no change now. Close the commission exclusion in writing. (4) Release no further reserve. Any top-up of 0.1-0.2 EUR M happens only if the round-3 renewal reading is at least 85%. (5) Keep the local-assembly study and report it by the end of round 3.

## Verification: PASS WITH CONDITIONS
- [major] gen: GEN misreads the C1-1 resolution. It treats the 0.36 implied by the four named accounts as a FACT ceiling and says the mapping is unresolved.
- [minor] gen: GEN labels the open-book base as an inferred assumption, although EUR 6.2M is a case fact.
- [minor] gen: The Brno low case is wrong. GEN adds the low shift to the base case rather than to the world low case.
- [minor] gen: Alternatives are not compared on a common basis, and the Tampere loan cost is still missing. This round-1 condition is only partly met.
- [minor] updater: The updater says spearhead spend stays at 0, but the engine books the 0.3M reserve as spearhead spend.
- [minor] res: RES gives an unsourced overtime level and uses a November YoY figure without flagging it as month-to-date.
- Condition: GEN: replace the ≈0.36 FACT benchmark with the 0.363 + 0.10 + 0.09 decomposition, and drop the claim that C1-1 is unresolved.
- Condition: GEN: cite EUR 6.2M as [FACT: us_separator_orders_open.csv] and correct the Brno round-3 low case to ≈366.
- Condition: GEN: compare the alternatives on a common horizon and method, and add an assumed range for the Tampere loan cost.
- Condition: Updater: reconcile which budget the 0.3M reserve sits in with the engine's spend metric.
- Condition: RES: source or tag the 12-16 h overtime level, and flag the November Harbor Ridge figure as month-to-date.

## Coach
Keep the 12% surcharge and strict CFO waivers, but stop penalising customers when we miss delivery dates; offer service credits instead. Brno is our weak point at 401 hours, with a low case of 366. Hire two fitters now, without pushing a tired crew harder. Close the Harbor Ridge commission deal and defer its rebate to December. Spend no more retention money unless renewals reach 85%. Decide on US assembly after the round-3 study.

## Risks and assumptions still open
- Hiring may slip past round 3 [ASSUMPTION: 2-4 month CZ fitter hiring lag]. That would leave Brno at 366-401 h and the firm-date waivers exposed [SIMULATED].
- 60% of the sales director's bonus rides on US bookings [FACT: incentive_plan_2027.csv], which creates pressure to soften the waiver cap.
- Deferring the rebate may cool Harbor Ridge's effort beyond the pending C2-2 range [ASSUMPTION].
- Tampere loan cost: 1 fitter × ~520 h a quarter × EUR 50-80/h including travel ≈ EUR 26-42k [ASSUMPTION]. Overtime bridge ≈ EUR 12-34k and two hires ≈ EUR 25-40k a quarter [ASSUMPTION]. The engine does not model any of these.
- Common-basis annual comparison on the open book. Refined plan: keeps ≈0.33 EUR M of recovery (12% × 6.2 × 0.447) and saves ≈0.08 EUR M of commission [CALC]. 8% surcharge: −0.11 EUR M recovery [CALC], and it pays only if protection falls by more than ≈0.13 [CALC]. Reserve top-up: −0.2 EUR M with an unquantified renewal benefit. US pilot: capex unknown [ASSUMPTION].
- The current overtime level (12-16 h/week) is unsourced [ASSUMPTION]. Harbor Ridge's −27% YoY is month-to-date at the 2026-11-23 snapshot.
- Tripwire: Renewal tripwire: 82% (< 90%)
- Tripwire: Tariff tripwire: US duty 15.0% (>= 10%)

## Pending consequences
- ACT-2-us_renewal_rate_pct (ACT-2): us_renewal_rate_pct [0.0, 1.0, 3.0] in round 3
- C2-2 (R2-2): us_volume_change_pct [-0.5, 0.0, 0.3] in round 3
- C2-5 (R2-5): us_share_gain_pts [-0.1, 0.0, 0.0] in round 3

## Proposed next strategic action
Adapt and harden, simplified. (1) Keep the 12% surcharge, the <10% duty sunset and CFO-only waivers, capped at 1 new waiver a month with a 100% audit. A waiver reverses only if the customer moves its firm date or fails to sign the multi-year renewal. If Brno misses a committed date, the customer gets a service credit from the existing reserve. (2) Brno: close the 2 fitter hires for a June start and keep the 420 h target. Hold overtime at its current level as a bridge, with no increase, given crew fatigue. Keep the Tampere loan only if Tampere confirms its European orders are unaffected. Fund Brno from the operations budget. (3) Harbor Ridge: sign the commission-base exclusion in writing. Sequence Brno priority by firm delivery date, not by account. Log the rebate request for the December 2027 incentive review. (4) Release no further reserve. A top-up of 0.1-0.2 EUR M happens only if the round-3 renewal reading is at least 85%, and it counts against the EUR 6M spearhead budget. (5) Deliver the local-assembly study, with cost, lead time and tariff break-even, by the end of round 3.
