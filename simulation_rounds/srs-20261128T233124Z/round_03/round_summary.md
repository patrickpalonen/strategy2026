# Round 3 of 5 (Jun - Aug 2027): srs-20261128T233124Z

**Strategic action tested:** Maintain the round-2 package with no new lever shifts.
(1) Hold the separator surcharge at 5% through round 3. Revisit 8% only at the round-4 review, on the gate metrics.
(2) Confirm in writing to the 11 open-order customers that list prices are held and no surcharge applies. Keep the surcharge outside Harbor Ridge's commission base for now. Revisit at round 3 if Harbor Ridge's separator quoting drops.
(3) Have Laine sign the capped multi-year renewal terms before the round-3 renewal cycle.
(4) Keep the funding gate closed until the round-4 review. Open it only if both hold:
- Brno reaches at least 400 h/week for US orders.
- Lost-on-price share on surcharged new separator quotes is no worse than the 30% reference plus a tolerance [ASSUMPTION: +5 to +10 pts, to be set by finance at the start of round 3]. Also track a separator quote-conversion baseline built from the first round-3 quotes [ASSUMPTION].
(5) Treat local assembly as a costed study only, for decision in round 4.
(6) Assign one owner for pump-tariff pricing against Tallgrass, so that point (4) of the round-1 action is not orphaned.

## Most significant stakeholder responses
- **harbor_ridge** (R3-1, lands round 4): It lets separator quoting soften: slower follow-up on surcharged quotes and fewer new separator quotes opened. It then points to the weak quote count to argue at the round-4 review for surcharge-inclusive commission or a capped surcharge. Pump and service effort continues.
- **us_customers** (R3-2, lands round 3): Open-order customers accept the written hold, so no further protection requests arise. The open book is already covered (0.853 plus the pending +0.147 updater correction), so there is no new protection shift. On renewals, some customers take the capped multi-year term. The three-of-19 discount-seekers and others treat the cap as a floor to negotiate from, and some delay signing past the cycle. New separator buyers keep benchmarking the surcharged quotes against Cobalt Creek and Northgate.
- **finance_service** (R3-3, lands round 3): The CFO sets a tight tolerance (+5 pts, i.e. 35% against the 30% reference). That keeps the gate hard to open and lays the ground for arguing 8% at round 4. Laine signs, but with a narrow cap. The surcharge stays at 5% as the action directs, so there is no shift on sep_surcharge_pct.
- **brno_ops** (R3-4, lands round 3): The COO keeps the bridge running but refuses to count contractor or overtime hours as sustained capacity. She flags that the new fitters need training before the round-4 +30 is fully productive. [CALC] 376 + 5 = 381 h/week in round 3, still below 400. The base reaches about 411 in round 4 only if recruitment delivers. The sales org lobbies to count bridge hours toward the gate.

## Changes to the world state (engine-calculated)
- 3-year margin net of spend: 82.21 -> 81.5 EUR M (-0.71)
- Annual margin (touched businesses): 27.59 -> 27.33 EUR M (-0.26)
- US margin (equipment + service): 15.43 -> 15.26 EUR M (-0.17)
- SEA margin: 12.16 -> 12.07 EUR M (-0.09)
- Margin on the 11 open US orders: 18.47 -> 18.01 % (-0.46)
- Open US orders at delivery risk (Brno): 1.03 -> 0.96 EUR M (-0.07)
- US service renewal rate: 83.0 -> 84.2 % (+1.2)
- US equipment volume change: 1.0 -> -0.1 % (-1.1)
- Brno hours a week for US orders: 376.0 -> 381.0 h/week (+5.0)
- SEA share gain: -0.1 -> -0.15 pts (-0.05)

Applied: ACT-2-us_renewal_rate_pct, C2-2, C2-3, C2-4, C2-5, C3-1, C3-2. Rejected by Python checks: 0

## Cumulative since round 1
| Metric | Start | Now | Change | Unit |
|---|---|---|---|---|
| 3-year margin net of spend | 82.86 | 81.5 | -1.36 | EUR M |
| Annual margin (touched businesses) | 27.62 | 27.33 | -0.29 | EUR M |
| US margin (equipment + service) | 15.29 | 15.26 | -0.03 | EUR M |
| Margin on the 11 open US orders | 18.01 | 18.01 | +0.00 | % |
| Open US orders at delivery risk (Brno) | 1.03 | 0.96 | -0.07 | EUR M |
| US service renewal rate | 84.0 | 84.2 | +0.20 | % |
| US equipment volume change | 0.0 | -0.1 | -0.10 | % |
| Brno hours a week for US orders | 376.0 | 381.0 | +5.00 | h/week |

## Company response (GEN)
Adapt the measurement and channel terms, with no lever shifts. (1) Hold the surcharge at 5%. (2) Make lost-on-price share (reason-coded, surcharged new separator quotes) the gate's primary price metric. Track quotes opened per week and follow-up time separately, split into Harbor Ridge-originated and Vireon-direct inquiries, so that a channel slowdown is not counted as price loss. (3) Tell Harbor Ridge in writing that surcharge-inclusive commission will be discussed at round 4 only if its separator quote volume and follow-up return to the first round-3 weeks' level. (4) The gate counts only sustained, trained Brno hours of at least 400. (5) Laine's rule is that the capped term is final, with no stacked discounts. (6) The pump-tariff owner reports on Tallgrass separately. (7) Draft SEA quota weighting for the December 2027 review.

## Verification: PASS WITH CONDITIONS
- [major] gen: This is the third round in which the alternatives are not quantified on the same value_3y basis. Only (c) has a value_3y effect; (a), (b) and (d) are ranked qualitatively.
- [minor] gen: The break-even of about 26% is inherited and not recomputed or shown. 'Roughly a fifth' tightening understates the 23% drop in the retained surcharge.
- [minor] gen: Unit mislabel, plus attribution of the sales notes to Harbor Ridge without data support.
- [minor] res: Inconsistent cross-references. R3-3 cites the sales director's lobbying as R3-4, but R3-4 is brno_ops. R3-2 says 'no new protection shift', yet the updater sources C3-1 to R3-2.
- [minor] updater: The open-orders margin range high is 18.18%, which implies residual surcharge exposure in the C1-2 low case despite the 'whole open book' protection claim.
- Condition: GEN gives per-option value_3y ranges for the 5% hold, 8% surcharge, local assembly and gate reversal from 81.5 EUR M over the same 3-year horizon.
- Condition: GEN shows and recomputes the surcharge break-even with the surcharge both outside and inside the commission base.
- Condition: RES fixes the R3-3 and R3-4 cross-references. The updater aligns the sourcing of C3-1 with RES's statement that there is no new protection shift.
- Condition: The updater explains or removes the residual 18.18% high on open-orders margin, given that full protection is claimed.
- Condition: GEN tags the Harbor Ridge authorship of the sales notes as an [ASSUMPTION] and corrects the C3-3 unit to %.

## Coach
Hold course: 5% surcharge, open orders protected, no extra sales money. Brno is at 381 hours against the 400 gate, and Harbor Ridge is slowing quotes to pressure us on commission. Read that as channel pressure, not proof our price is wrong. Track Harbor Ridge and direct quotes separately. Offer Harbor Ridge a joint review instead of a threat. Before round 4, finance must put all four options in one value table so the 5% vs 8% and funding decisions rest on comparable numbers.

## Risks and assumptions still open
- [ASSUMPTION] A conditional or threatening commission letter could lead Harbor Ridge to soften pump and service effort too. That would spread R3-1 beyond separators. The joint review lowers this risk.
- [SIMULATED] The renewal cap may become an anchor (R3-2). 84.2% sits well below the 90% tripwire, and the low case is 80.0%.
- [ASSUMPTION] Full open-book protection may hold only in the base case. The open-orders margin high of 18.18% suggests residual exposure that the updater must explain.
- [ASSUMPTION] ACT-2 recruitment delivers 0 to 60 trained h/week by round 4 (base +30). This alone decides whether the Brno gate can open.
- [ASSUMPTION] Tariff persistence: the engine parameter is 27% end probability, while the latest market reading is 31% [FACT: instrument_readings.csv]. A higher end probability weakens the case for local assembly.
- Tripwire: Brno tripwire: 381 h/week for US orders (< 400)
- Tripwire: Renewal tripwire: 84% (< 90%)
- Tripwire: Tariff tripwire: US duty 15.0% (>= 10%)

## Pending consequences
- ACT-2-brno_us_hours_weekly (ACT-2): brno_us_hours_weekly [0.0, 30.0, 60.0] in round 4
- C3-3 (R3-1): us_volume_change_pct [-0.8, -0.2, 0.1] in round 4

## Proposed next strategic action
Hold and measure, with no lever shifts. (1) Keep the surcharge at 5% on new US separator quotes and keep list held on the 11 open orders. (2) Gate metric: reason-coded lost-on-price share on surcharged new separator quotes, ≤35% (30% reference + 5 pts, CFO). Log quotes opened, split Harbor Ridge vs Vireon-direct, so a channel slowdown is not read as price loss. Use direct inquiries as the control group. (3) Replace the conditional letter with a time-boxed joint quote review with Harbor Ridge. Say that the commission base will be discussed at the round-4 review on the logged data, with no precondition stated as a threat. (4) The gate counts only sustained, trained Brno US hours ≥400. Bridge hours are reported separately. (5) Laine's capped term is final. Track renewals against 84.2% and the 90% tripwire. (6) Before round 4, finance prepares one decision table: the 5% hold, 8%, local assembly and gate reversal, each as a value_3y range from 81.5 [76.83-84.66] EUR M over 3 years. It includes the break-even formula outside and inside the commission base. (7) Keep the pump-tariff owner and the December 2027 SEA weighting draft as standing items, not new work.
