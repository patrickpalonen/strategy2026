# Round 4 of 5 (Sep - Nov 2027): srs-20261128T233124Z

**Strategic action tested:** Hold and measure, with no lever shifts. (1) Keep the surcharge at 5% on new US separator quotes and keep list held on the 11 open orders. (2) Gate metric: reason-coded lost-on-price share on surcharged new separator quotes, ≤35% (30% reference + 5 pts, CFO). Log quotes opened, split Harbor Ridge vs Vireon-direct, so a channel slowdown is not read as price loss. Use direct inquiries as the control group. (3) Replace the conditional letter with a time-boxed joint quote review with Harbor Ridge. Say that the commission base will be discussed at the round-4 review on the logged data, with no precondition stated as a threat. (4) The gate counts only sustained, trained Brno US hours ≥400. Bridge hours are reported separately. (5) Laine's capped term is final. Track renewals against 84.2% and the 90% tripwire. (6) Before round 4, finance prepares one decision table: the 5% hold, 8%, local assembly and gate reversal, each as a value_3y range from 81.5 [76.83-84.66] EUR M over 3 years. It includes the break-even formula outside and inside the commission base. (7) Keep the pump-tariff owner and the December 2027 SEA weighting draft as standing items, not new work.

## Most significant stakeholder responses
- **harbor_ridge** (R4-1, lands round 5): It joins the review and reopens some separator quoting so the log does not pin the volume gap on its own slowdown. It still argues hard at the review for surcharge-inclusive commission, citing customer price resistance.
- **brno_ops** (R4-2, lands round 4): The COO winds down the overtime and contractor bridge as recruits arrive. She reports trained hours separately, with new fitters below full productivity this period.
- **finance_service** (R4-3, lands round 4): The CFO builds the table so that 8% looks favourable outside the commission base and argues against moving the surcharge into it. Laine refuses further renewal concessions. The surcharge stays at 5% this round as the action directs, so there is no shift.
- **sales_org** (R4-4, lands round 4): The sales director lobbies for bridge hours to count toward the gate and for a 35% tolerance read loosely. He resists SEA weighting in the December draft. Sellers stay US-first, and no new shift is added beyond the existing SEA drift.
- **us_customers** (R4-5, lands round 4): Most customers sign the capped multi-year term. A minority of the discount-seekers let contracts lapse or delay once the cap stops moving. Open-order customers raise no further protection demands, because the book is fully held.

## Changes to the world state (engine-calculated)
- 3-year margin net of spend: 81.5 -> 81.4 EUR M (-0.1)
- Annual margin (touched businesses): 27.33 -> 27.3 EUR M (-0.03)
- US margin (equipment + service): 15.26 -> 15.23 EUR M (-0.03)
- Open US orders at delivery risk (Brno): 0.96 -> 0.61 EUR M (-0.35)
- US service renewal rate: 84.2 -> 84.0 % (-0.2)
- US equipment volume change: -0.1 -> -0.3 % (-0.2)
- Brno hours a week for US orders: 381.0 -> 407.0 h/week (+26.0)

Applied: ACT-2-brno_us_hours_weekly, C3-3, C4-2, C4-3. Rejected by Python checks: 0

## Cumulative since round 1
| Metric | Start | Now | Change | Unit |
|---|---|---|---|---|
| 3-year margin net of spend | 82.86 | 81.4 | -1.46 | EUR M |
| Annual margin (touched businesses) | 27.62 | 27.3 | -0.32 | EUR M |
| US margin (equipment + service) | 15.29 | 15.23 | -0.06 | EUR M |
| Margin on the 11 open US orders | 18.01 | 18.01 | +0.00 | % |
| Open US orders at delivery risk (Brno) | 1.03 | 0.61 | -0.42 | EUR M |
| US service renewal rate | 84.0 | 84.0 | +0.00 | % |
| US equipment volume change | 0.0 | -0.3 | -0.30 | % |
| Brno hours a week for US orders | 376.0 | 407.0 | +31.00 | h/week |

## Company response (GEN)
Decide at the review with no lever shifts. (1) Keep the surcharge at 5%. Move to 8% in round 5 only if both conditions hold: reason-coded lost-on-price share on surcharged quotes is ≤30%, and the Vireon-direct quote count holds against Harbor Ridge's. (2) Keep the funding gate closed until trained-only Brno US hours are ≥400 for 4 consecutive weeks, with bridge hours reported separately. (3) Keep the surcharge outside the commission base. Offer Harbor Ridge a transparent table, and confirm that surcharged separator volume counts toward its existing 3% growth rebate [FACT: incentive_plan_2027.csv], which is budgeted already. (4) Keep local assembly as a study, because it cannot land within the horizon. (5) Accept 84% renewals; no further concessions.

## Verification: PASS WITH CONDITIONS
- [major] gen: The alternatives use inconsistent uncertainty treatment. (a) shows the engine range, (b)-(d) show narrow, point-anchored ranges, and the ranking claims (a) has the smallest downside.
- [minor] gen: Arithmetic slips in the option ranges.
- [minor] gen: The basis for m=14% and the per-point values is weak. m is in fact derivable from case data, and the break-even ignores duty on the surcharged invoice.
- [minor] gen: The rebate concession is called 'no new cost', but the rebate pays on volume growth. The 69-73% figure is tagged FACT although it is derived.
- [minor] res: The R4-5 renewal-lapse evidence cites events_log 2026-10-22, which is the price-protection event. The updater carries the same citation into C4-3.
- Condition: GEN restates all four options on one uncertainty basis (deltas from 81.4, or the same range propagation) and re-justifies the downside ranking.
- Condition: GEN corrects the (b) high to about 82.3 and the C4-1 add-on to -0.05 to +0.15.
- Condition: GEN cites m≈13.9% as a [CALC] from case data, addresses duty on the surcharge, and costs the rebate concession as an assumption range.
- Condition: RES and the updater re-cite the R4-5/C4-3 renewal evidence to instrument_readings 2026-10-16.

## Coach
Hold the 5% surcharge through the final round and keep the funding gate shut until trained Brno hours reach 400 for four weeks. A late move to 8% risks as much as it gains. Decide 8% and Harbor Ridge's commission in the FY2028 plan, using the logged data. Check urgently whether duty applies to the surcharge. If it does, 8% inside the commission base could lose money.

## Risks and assumptions still open
- If duty applies to the surcharged invoice value, the break-even for 8% inside the commission base falls to about 26.3% [CALC: 4.96/18.86]. That is below the 30% lost-on-price reference, which would make that option value-destroying.
- Trained hours may fall below 400 as the bridge winds down, pushing orders_at_risk toward the 1.31 EUR M high [SIMULATED].
- Renewals at 84.0% against the 90% tripwire keep eroding US service margin [SIMULATED].
- Whether the 15% duty is levied on the surcharge, which depends on the customs-value basis. This is unknown and must be checked by finance.
- The true contribution margin m. The 13.9% figure is computed from open-order data and may differ on new quotes [ASSUMPTION].
- The tariff-end probability: 27% is the engine parameter and 31% is the latest market reading.
- Tripwire: Renewal tripwire: 84% (< 90%)
- Tripwire: Tariff tripwire: US duty 15.0% (>= 10%)

## Pending consequences
- C4-1 (R4-1): us_volume_change_pct [-0.1, 0.1, 0.3] in round 5

## Proposed next strategic action
Final-round hold, no lever shifts.
(1) Keep the surcharge at 5% on new US separator quotes through round 5 and keep list held on the 11 open orders. Drop the in-horizon conditional 8% switch.
(2) Move both the 8% question and the commission-base question to the FY2028 incentive-plan cycle, which is the only point the plan can change [FACT: incentive_plan_2027.csv]. Decide them on the logged lost-on-price and quote-conversion data.
(3) Keep the funding gate closed. Open it only on trained-only Brno US hours ≥400 for 4 consecutive weeks, signed off by the COO, with bridge hours reported separately. Release no further reserve beyond the EUR 0.5M.
(4) Send Harbor Ridge a written clarification that surcharged separator volume counts toward its existing 3% growth rebate. Cost this as an [ASSUMPTION] of EUR 0-0.1M, paid only if the growth threshold is crossed.
(5) Finance restates the decision table as deltas from 81.4 EUR M on one basis:
- (a) hold: -0.05 to +0.15
- (b) 8%: -0.9 to +0.9, i.e. 80.5-82.3
- (c) local assembly: -2.0 to -0.5
- (d) gate reversal: -1.85 to -0.25
The common engine band of 76.45-84.72 applies to all four. Show break-evens with m≈13.9% [CALC] and with and without duty on the surcharge.
(6) Laine's renewal terms stay final. Keep the pump-tariff owner and the December SEA weighting draft as standing items.
