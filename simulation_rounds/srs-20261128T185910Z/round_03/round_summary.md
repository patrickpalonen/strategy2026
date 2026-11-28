# Round 3 of 5 (Jun - Aug 2027): srs-20261128T185910Z

**Strategic action tested:** Adapt and harden, simplified. (1) Keep the 12% surcharge, the <10% duty sunset and CFO-only waivers, capped at 1 new waiver a month with a 100% audit. A waiver reverses only if the customer moves its firm date or fails to sign the multi-year renewal. If Brno misses a committed date, the customer gets a service credit from the existing reserve. (2) Brno: close the 2 fitter hires for a June start and keep the 420 h target. Hold overtime at its current level as a bridge, with no increase, given crew fatigue. Keep the Tampere loan only if Tampere confirms its European orders are unaffected. Fund Brno from the operations budget. (3) Harbor Ridge: sign the commission-base exclusion in writing. Sequence Brno priority by firm delivery date, not by account. Log the rebate request for the December 2027 incentive review. (4) Release no further reserve. A top-up of 0.1-0.2 EUR M happens only if the round-3 renewal reading is at least 85%, and it counts against the EUR 6M spearhead budget. (5) Deliver the local-assembly study, with cost, lead time and tariff break-even, by the end of round 3.

## Most significant stakeholder responses
- **us_customers** (R3-1, lands round 3): The remaining unprotected customers compete for the few capped slots. The likely winner in the period is one account that signs a renewal to lock its waiver. Customers that miss out accept the surcharge but hold service renewals open as leverage, and some let them lapse.
- **harbor_ridge** (R3-2, lands round 4): Harbor Ridge signs the exclusion, but only after negotiating a written commitment that the rebate will be reviewed in December 2027. Until then it quietly gives priority to lines with commission on the full list price, and it lobbies to route its four protection accounts' dates into early Brno slots.
- **brno_ops** (R3-3, lands round 3): The COO onboards the hires in June, but they need ramp-up time under the remaining staff. Tampere is likely to recall its loaned fitter part-way through the period because of its European summer load. US hours dip slightly below 401 until the hires become productive.
- **tallgrass** (R3-4, lands round 3): Tallgrass keeps steady outreach to irritated pump buyers using its 8-week lead times. It does not escalate, and it does not attack separators.

## Changes to the world state (engine-calculated)
- 3-year margin net of spend: 82.01 -> 81.94 EUR M (-0.07)
- Annual margin (touched businesses): 27.44 -> 27.41 EUR M (-0.03)
- US margin (equipment + service): 15.1 -> 15.08 EUR M (-0.02)
- Margin on the 11 open US orders: 21.2 -> 20.86 % (-0.34)
- Open US orders at delivery risk (Brno): 0.69 -> 0.8 EUR M (+0.11)
- US service renewal rate: 82.0 -> 83.0 % (+1.0)
- Brno hours a week for US orders: 401.0 -> 393.0 h/week (-8.0)

Applied: ACT-2-us_renewal_rate_pct, C2-2, C2-5, C3-1, C3-4. Rejected by Python checks: 0

## Cumulative since round 1
| Metric | Start | Now | Change | Unit |
|---|---|---|---|---|
| 3-year margin net of spend | 82.86 | 81.94 | -0.92 | EUR M |
| Annual margin (touched businesses) | 27.62 | 27.41 | -0.21 | EUR M |
| US margin (equipment + service) | 15.29 | 15.08 | -0.21 | EUR M |
| Margin on the 11 open US orders | 18.01 | 20.86 | +2.85 | % |
| Open US orders at delivery risk (Brno) | 1.03 | 0.8 | -0.23 | EUR M |
| US service renewal rate | 84.0 | 83.0 | -1.00 | % |
| US equipment volume change | 0.0 | -4.5 | -4.50 | % |
| Brno hours a week for US orders | 376.0 | 393.0 | +17.00 | h/week |

## Company response (GEN)
Adapt, bridge Brno, hold the rest.
(1) Replace the recalled Tampere fitter with one contracted agency fitter for July-September, funded from the operations budget. Keep overtime flat and the 420 h target.
(2) Keep the 12% surcharge, the <10% sunset and the cap of 1 CFO waiver a month with 100% audit. Release no reserve top-up, because 83% < 85%.
(3) The COO and CFO jointly own the firm-date Brno sequence. The sales director is recused from sequencing because his bonus depends on Harbor Ridge bookings. Any Harbor Ridge date change goes through the waiver-reversal clause.
(4) Tell Harbor Ridge in writing that the December review covers process only. Any rebate change can take effect only at the start of fiscal 2028.
(5) Present the local-assembly study at end of round 3 with a go/no-go gate in round 4. No assembly share is committed now.

## Verification: PASS WITH CONDITIONS
- [major] gen: Round-4 Brno downside is understated by using the round-3 base (393) as the low case.
- [minor] gen: The recall is presented as having happened, and the bridge is justified as replacing hours already removed.
- [minor] updater: The C3-4 low-case arithmetic ignores the accumulated range.
- [minor] gen: The alternatives are not compared on a common financial method, and the top-up threshold is misstated.
- Condition: GEN and updater: restate the Brno low cases from the engine bounds (round 3 ≈336; round 4 ≈336 plus 0) and recompare the alternatives.
- Condition: GEN: treat the Tampere recall as uncertain (base -8 h), and state that the bridge is additive if no recall occurs.
- Condition: GEN: give local assembly cost and value ranges on the same horizon and method, and fix the ≥85% top-up wording.

## Coach
Pricing is holding: the surcharge recovers about EUR 0.3M and spending is contained. Brno is the real risk. Next round's base is about 416 hours with the agency bridge, but the worst case is still about 336, below the 400 tripwire. Hire the agency fitter now, keep the CFO waiver cap, keep the sales director out of sequencing, and decide on US assembly at a round-4 gate. Release no reserve top-up unless renewals reach at least 85%.

## Risks and assumptions still open
- Hiring slips and a full Tampere recall coincide, leaving round-4 Brno near 336 h/week. Orders at risk would then trend toward the 1.58 EUR M high bound [SIMULATED].
- Harbor Ridge favours full-commission lines (pending C3-3) and reads the letter as a rebuff [SIMULATED].
- Crew fatigue rises as three ramp-ups (two hires and the agency fitter) run at once [SIMULATED].
- Tampere's European summer load, and therefore the recall, is unknown. The base case is -8 h and the tail is -30 h [SIMULATED].
- Whether an agency fitter can be placed in Brno within 4-8 weeks [ASSUMPTION].
- How the engine propagates Brno range bounds in round 4. The verifier flags this as unknown.
- Tripwire: Brno tripwire: 393 h/week for US orders (< 400)
- Tripwire: Renewal tripwire: 83% (< 90%)
- Tripwire: Tariff tripwire: US duty 15.0% (>= 10%)

## Pending consequences
- ACT-3-brno_us_hours_weekly (ACT-3): brno_us_hours_weekly [0.0, 15.0, 35.0] in round 4
- C3-2 (R3-1): us_renewal_rate_pct [-1.0, -0.5, 0.0] in round 4
- C3-3 (R3-2): us_volume_change_pct [-0.6, -0.2, 0.0] in round 4

## Proposed next strategic action
Adapt, bridge Brno, hold the rest.
(1) Contract one agency fitter for July-September as an additive bridge, whether or not Tampere recalls its fitter. Fund it from the operations budget. Keep overtime flat and the 420 h target.
(2) Keep the 12% surcharge, the <10% duty sunset, and the cap of 1 CFO waiver a month with 100% audit. Release the 0.1-0.2 EUR M top-up only if renewals are at least 85%. At 83% now, none is released.
(3) The COO and CFO jointly own the firm-date Brno sequence. The sales director is recused from sequencing. Harbor Ridge date changes go through the waiver-reversal clause.
(4) Send Harbor Ridge a letter stating that the December review covers process only, with any rebate change taking effect at the start of fiscal 2028. Pair it with a monthly joint separator-pipeline review so the letter does not read as a rebuff.
(5) Present the local-assembly study at the end of round 3, with a go/no-go gate in round 4. Commit no assembly share now.
