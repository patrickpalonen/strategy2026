# Round 2 of 5 (Mar - May 2027): srs-20261128T233124Z

**Strategic action tested:** Adapt, decision-gated. (1) Keep the EUR 0.5M released and redirect it from generic coverage to Brno fitter recruitment, with the brno-assembly tripwire formally fired. (2) Apply a dated separator surcharge to NEW US quotes only, hold list on the 11 open orders and handle pump tariffs separately. (3) Offer a bounded multi-year renewal option, subject to Oskari Laine formally revisiting 'renew at list'. (4) Use the December incentive review to add SEA weighting before the fiscal-year start. Release no further sales funding unless Brno is at least 400 h/week and surcharged win rates hold.

## Most significant stakeholder responses
- **us_customers** (R2-1, lands round 3): Open-order customers without protection ask for written confirmation that the held list cannot be surcharged later. Prospective separator buyers either pull quotes forward before the surcharge date or benchmark against the separator rivals Cobalt Creek and Northgate, so some new-quote conversion is lost.
- **harbor_ridge** (R2-2, lands round 3): Harbor Ridge lobbies for a lower or capped surcharge and for surcharged revenue to count toward its commission and rebate base. It tilts sales effort toward unsurcharged lines and toward deals it can close quickly.
- **brno_ops** (R2-3, lands round 3): The COO starts recruitment, which the action already models at +30 h/week in round 4. Because the funding is secured, she also authorises a short overtime or contractor bridge, while warning that new fitters need training.
- **finance_service** (R2-4, lands round 3): The CFO backs the surcharge and pushes it to the mid-to-high end of the range. Laine approves a bounded multi-year option only with tight terms and a cap, which delays the offer to customers into late period.
- **sales_org** (R2-5, lands round 3): Sellers keep US-first effort for all of 2027, because SEA weighting cannot pay before fiscal 2028. The sales director also lobbies to lift the funding gate early so US bookings keep growing.

## Changes to the world state (engine-calculated)
- 3-year margin net of spend: 82.65 -> 82.21 EUR M (-0.44)
- Annual margin (touched businesses): 27.72 -> 27.59 EUR M (-0.13)
- US margin (equipment + service): 15.38 -> 15.43 EUR M (+0.05)
- SEA margin: 12.33 -> 12.16 EUR M (-0.17)
- Margin on the 11 open US orders: 18.01 -> 18.47 % (+0.46)
- US service renewal rate: 84.0 -> 83.0 % (-1.0)
- US equipment volume change: 0.0 -> 1.0 % (+1.0)
- SEA share gain: 0.0 -> -0.1 pts (-0.1)

Applied: C1-1, C1-3, C1-4, C1-6, ACT-2-sep_surcharge_pct, C2-1. Rejected by Python checks: 0

## Cumulative since round 1
| Metric | Start | Now | Change | Unit |
|---|---|---|---|---|
| 3-year margin net of spend | 82.86 | 82.21 | -0.65 | EUR M |
| Annual margin (touched businesses) | 27.62 | 27.59 | -0.03 | EUR M |
| US margin (equipment + service) | 15.29 | 15.43 | +0.14 | EUR M |
| Margin on the 11 open US orders | 18.01 | 18.47 | +0.46 | % |
| Open US orders at delivery risk (Brno) | 1.03 | 1.03 | +0.00 | EUR M |
| US service renewal rate | 84.0 | 83.0 | -1.00 | % |
| US equipment volume change | 0.0 | 1.0 | +1.00 | % |
| Brno hours a week for US orders | 376.0 | 376.0 | +0.00 | h/week |

## Company response (GEN)
Maintain the round-2 package with no new lever shifts. (1) Hold the separator surcharge at 5% and resist the CFO's push to 8% until a full quarter of surcharged win-rate data exists. (2) Give the 11 open-order customers written confirmation that held list prices will not be surcharged, and refuse to add the surcharge to Harbor Ridge's commission and rebate base. (3) Make the capped multi-year renewal option concrete for customers by the start of round 3. (4) Keep the funding gate closed, with a dated test: open it only if Brno reaches at least 400 h/week AND separator win rate on surcharged quotes is at least the October baseline, at the round-4 review. (5) Scope bringing US final assembly forward (local_assembly_share) as a costed study only.

## Verification: PASS WITH CONDITIONS
- [major] updater: The accepted state leaves 0.147 of the open book exposed to the surcharge, so open_orders_margin (18.47%) and us_margin are overstated, contrary to the 'hold list on 11 orders' action.
- [minor] updater: The artefact estimate uses an unexplained 0.62 factor, and its result does not reconcile with the engine's +0.46 pt open-order margin change.
- [minor] updater: C2-1 is sourced to customer reaction R2-1 and labelled 'Verifier correction', but no such open verifier condition exists in the history. The shift is really the effect of the action's list hold.
- [major] gen: The alternatives are still not compared on the same value_3y basis, and the comparison is again deferred to 'next round'. The open round-1 condition remains unresolved.
- [minor] gen: The break-even assumes commission is paid on the surcharge, yet the response refuses to include the surcharge in Harbor Ridge's commission base. It also ignores the possibility of duty on the surcharge.
- [minor] gen: The gate test uses a 'separator win rate October baseline' that does not exist in the data. Lost-on-price 30% is a loss-reason share, not a win rate.
- [minor] res: RES calls the engine's 27% a market probability, but the prediction market read 31%. RES also assigns a gender to the COO, which the data does not give.
- Condition: Updater corrects the open-book artefact in round 3 with a traceable +0.147 price_protection_share shift (source ACT-2) and re-reports open_orders_margin, us_margin and value_3y.
- Condition: Updater states the basis of the 0.62 factor or recomputes the artefact at 0.77, reconciling with the engine delta.
- Condition: GEN compares the 5% hold, 8% surcharge, local assembly and gate reversal on the same value_3y basis and horizon.
- Condition: GEN aligns the break-even with its commission-base stance (about 26% without commission) and defines a measurable win-rate baseline.
- Condition: RES/GEN describe 27% as the engine parameter, not the market reading (31%).

## Coach
Stay the course. The plan targets the real bottleneck, Brno capacity, and prices duty instead of buying volume. Its benefits land in rounds 3-4, so do not add new moves now. Tighten three things. Use a measurable gate: Brno at 400 h and lost-on-price near 30%. Note that the surcharge break-even is about 23-26% of new-separator volume. Name an owner for pump pricing. Judge the result only after the open-order correction. Decide on 8%, the funding gate and local assembly at round 4.

## Risks and assumptions still open
- Refusing commission on the surcharge may push Harbor Ridge toward unsurcharged lines. This goes beyond the C2-3 effect already pending [ASSUMPTION].
- Fitter hiring may slip, leaving Brno at 381-386 h in round 3 and below 400 in round 4. That keeps the gate shut and the 11 orders at delivery risk [CALC from C2-4, ACT-2].
- Renewal may stay near 84.5% base (83-86) after round 3, still well below the 90% tripwire [CALC]. That would put sustained pressure on service margin.
- The separator share of US equipment volume is an assumption (20-40%). The break-even only holds on a separator-only basis [ASSUMPTION].
- Cobalt Creek and Northgate pricing and duty positions are unknown. Nothing beyond their role as the benchmark is inferred [ASSUMPTION].
- The engine's open-order margin formula is not visible. The artefact's size (about EUR 0.02-0.03M) is pending the updater's reconciliation.
- Tripwire: Brno tripwire: 376 h/week for US orders (< 400)
- Tripwire: Renewal tripwire: 83% (< 90%)
- Tripwire: Tariff tripwire: US duty 15.0% (>= 10%)

## Pending consequences
- ACT-2-brno_us_hours_weekly (ACT-2): brno_us_hours_weekly [0.0, 30.0, 60.0] in round 4
- ACT-2-us_renewal_rate_pct (ACT-2): us_renewal_rate_pct [0.0, 1.5, 3.0] in round 3
- C2-2 (R2-1): us_volume_change_pct [-2.5, -0.8, 0.5] in round 3
- C2-3 (R2-2): us_volume_change_pct [-1.0, -0.3, 0.3] in round 3
- C2-4 (R2-3): brno_us_hours_weekly [0.0, 5.0, 10.0] in round 3
- C2-5 (R2-5): sea_share_gain_pts [-0.1, -0.05, 0.0] in round 3

## Proposed next strategic action
Maintain the round-2 package with no new lever shifts.
(1) Hold the separator surcharge at 5% through round 3. Revisit 8% only at the round-4 review, on the gate metrics.
(2) Confirm in writing to the 11 open-order customers that list prices are held and no surcharge applies. Keep the surcharge outside Harbor Ridge's commission base for now. Revisit at round 3 if Harbor Ridge's separator quoting drops.
(3) Have Laine sign the capped multi-year renewal terms before the round-3 renewal cycle.
(4) Keep the funding gate closed until the round-4 review. Open it only if both hold:
- Brno reaches at least 400 h/week for US orders.
- Lost-on-price share on surcharged new separator quotes is no worse than the 30% reference plus a tolerance [ASSUMPTION: +5 to +10 pts, to be set by finance at the start of round 3]. Also track a separator quote-conversion baseline built from the first round-3 quotes [ASSUMPTION].
(5) Treat local assembly as a costed study only, for decision in round 4.
(6) Assign one owner for pump-tariff pricing against Tallgrass, so that point (4) of the round-1 action is not orphaned.
