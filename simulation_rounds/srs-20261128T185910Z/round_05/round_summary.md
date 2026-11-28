# Round 5 of 5 (Dec 2027 - Feb 2028): srs-20261128T185910Z

**Strategic action tested:** Adapt: keep the bridge on site, gate on evidence, set FY2028 terms.
(1) Extend the agency fitter through February 2028 from the operations budget, so the delayed ACT-4 bridge actually covers the round-5 window. Keep overtime flat and the 420 h target. The existing shift lead supervises; no fitter is pulled off assembly. If US hours fall below 400 for 2 consecutive weeks, use the overtime or Tampere fallback.
(2) Local-assembly gate: no-go now, with a final re-gate in round 5. The COO and CFO decide and the sales director is recused. The study must give cost, lead time and break-even as [low, base, high] over the value_3y horizon, in both a tariff-stays and a tariff-ends world. Commit no share.
(3) Hold the 12% surcharge, the <10% duty sunset and the cap of 1 CFO waiver a month with 100% audit. Release the top-up only at ≥85% renewals (none at 82.5%). Open a pricing review if renewals fall below 80%.
(4) Bring two FY2028 options to the December review: a Harbor Ridge rebate on volume net of tariff-driven loss, and an SEA accelerator. Slot priority stays firm-date only.

## Most significant stakeholder responses
- **brno_ops** (R5-1, lands round 5): The COO keeps the extended agency fitter and holds overtime flat. Brno runs a year-end holiday shutdown [ASSUMPTION: 1-2 full weeks; basis: common European plant practice, not in case data]. Two consecutive shutdown weeks would trip the action's 400 h fallback, so recovery overtime or Tampere help follows in January.
- **us_customers** (R5-2, lands round 5): About one more unprotected account locks a waiver via a firm date or renewal. Accounts whose dates slip during the shutdown hold or let lapse their service renewals at the Q1 reading.
- **harbor_ridge** (R5-3, lands round 5): Harbor Ridge negotiates the net-of-tariff baseline hard, pushing for a large tariff-loss carve-out. Once the formula is set, it partly returns effort to Vireon separators but keeps pressing for slots.
- **sales_org** (R5-4, lands round 5): The sales director argues for a 'go' and US weighting through the review, not the gate. Sellers chase December US bookings for the 2027 bonus and keep underweighting SEA until FY2028 terms change.

## Changes to the world state (engine-calculated)
- 3-year margin net of spend: 81.61 -> 81.4 EUR M (-0.21)
- Annual margin (touched businesses): 27.3 -> 27.23 EUR M (-0.07)
- US margin (equipment + service): 14.97 -> 14.9 EUR M (-0.07)
- Margin on the 11 open US orders: 20.51 -> 20.16 % (-0.35)
- Open US orders at delivery risk (Brno): 0.59 -> 0.99 EUR M (+0.4)
- US service renewal rate: 82.5 -> 82.3 % (-0.2)
- Brno hours a week for US orders: 408.0 -> 379.0 h/week (-29.0)

Applied: ACT-4-brno_us_hours_weekly, C4-1, C4-3, C4-4, C5-1, C5-2, C5-3. Rejected by Python checks: 0

## Cumulative since round 1
| Metric | Start | Now | Change | Unit |
|---|---|---|---|---|
| 3-year margin net of spend | 82.86 | 81.4 | -1.46 | EUR M |
| Annual margin (touched businesses) | 27.62 | 27.23 | -0.39 | EUR M |
| US margin (equipment + service) | 15.29 | 14.9 | -0.39 | EUR M |
| Margin on the 11 open US orders | 18.01 | 20.16 | +2.15 | % |
| Open US orders at delivery risk (Brno) | 1.03 | 0.99 | -0.04 | EUR M |
| US service renewal rate | 84.0 | 82.3 | -1.70 | % |
| US equipment volume change | 0.0 | -4.7 | -4.70 | % |
| Brno hours a week for US orders | 376.0 | 379.0 | +3.00 | h/week |

## Company response (GEN)
Adapt: execute the fallback, close the gate, fix FY2028 terms.
(1) Fallback sequence: first ask Tampere for one loaned fitter for January-February, only if Tampere confirms its European orders are unaffected. Pre-build long-lead subassemblies before restart and stagger the holiday rota where staff agree. Use capped recovery overtime (no more than +4 h/week, 4 weeks) only if Tampere declines. Keep the agency fitter and the 420 h target, and fund everything from the operations budget, not the EUR 6M spearhead.
(2) Final local-assembly gate: no-go, decided by the COO and CFO with the sales director recused. Reopen only if US duty is still ≥10% at the mid-2028 tariff review and the study's break-even [low, base, high] clears on the value_3y horizon in the tariff-stays world.
(3) Hold the 12% surcharge, the <10% sunset and 1 audited CFO waiver a month. Release no top-up below 85%, open the pricing review if renewals fall below 80%, and pay date-slip service credits from the already-released reserve only.
(4) Adopt FY2028 terms from the fiscal-year start. Harbor Ridge rebate on volume above a net-of-tariff baseline, with the tariff-loss carve-out capped at the engine's US volume change (-4.7%, worst -13.9%). An SEA accelerator replaces part of the North America-only accelerator. Slot priority stays firm-date only.

## Verification: PASS WITH CONDITIONS
- [major] updater: The open C4-1 condition is not closed in the state record.
- [major] gen: GEN misreads the trigger state and treats the fallback as live in the base case.
- [minor] updater: The fallback recovery is netted only in the C5-1 low case, which narrows the downside asymmetrically.
- [minor] res: The overtime figure is tagged FACT without traceable support in the case data.
- [minor] gen: The proposed option's value high exceeds its stated basis.
- [minor] updater: The renewal flag is rounded.
- Condition: Updater: re-issue C4-1 with an ASSUMPTION basis and a rationale consistent with the extension, closing the round-4 condition.
- Condition: Updater: keep C5-1 gross of fallback recovery, or document that the GEN recovery excludes the 8 h already netted.
- Condition: GEN: condition the fallback recovery on a 2-week shutdown, and cap the proposed value_3y high at its stated basis.
- Condition: RES and GEN: retag the 12-16 h overtime figure as an assumption unless a dataset row is cited.

## Coach
Hold the line, and don't overclaim. Brno is below the 400-hour tripwire after the shutdown. We pre-build now and call in Tampere or limited overtime only if hours stay low for two weeks. Pricing rules stay as they are. Local assembly is a final no-go unless tariffs persist past mid-2028. From FY2028, Harbor Ridge is paid on real volume, and part of the sales incentive shifts to Southeast Asia, our untapped growth market.

## Risks and assumptions still open
- Renewal lows (77.7%) breach the 80% pricing-review trigger if the date-slip lows coincide [SIMULATED].
- Fatigue-driven attrition if the overtime leg is used on an already-loaded crew [ASSUMPTION].
- Harbor Ridge stalls on the baseline and keeps favouring full-commission lines into Q1 [SIMULATED].
- Shutdown length (1-2 weeks) and whether the loss unwinds in January [ASSUMPTION].
- Tampere capacity in January-February [ASSUMPTION, may be zero].
- Tariff path: 27% chance tariffs end [SIMULATED parameter]; likelihoods are judgments.
- Tripwire: Brno tripwire: 379 h/week for US orders (< 400)
- Tripwire: Renewal tripwire: 82% (< 90%)
- Tripwire: Tariff tripwire: US duty 15.0% (>= 10%)

## Pending consequences
- ACT-5-brno_us_hours_weekly (ACT-5): brno_us_hours_weekly [-2.0, 3.0, 3.0] in round 6

## Proposed next strategic action
Adapt: protect restart, make the fallback conditional, lock FY2028 terms.
(1) Brno restart: pre-build long-lead subassemblies before the January restart. Keep the agency fitter and the 420 h target. Send Tampere a pre-emptive, non-binding request for one fitter. Activate the loan (only if Tampere confirms its European orders are unaffected), or capped overtime (no more than +4 h/week for 4 weeks), only if US hours are below 400 for 2 consecutive weeks after restart. Fund everything from the operations budget, not the EUR 6M spearhead.
(2) Local-assembly gate: final no-go, signed by the COO and CFO with the sales director recused. Reopen only if US duty is still ≥10% at the mid-2028 tariff review and the study's [low, base, high] break-even clears on the value_3y horizon in the tariff-stays world.
(3) Hold the 12% surcharge, the <10% sunset and 1 audited CFO waiver a month. Release no top-up below 85%. Open the pricing review if renewals fall below 80%. Pay date-slip service credits only from the EUR 0.3M already released.
(4) Adopt FY2028 terms at the fiscal-year start. Pay the Harbor Ridge rebate on volume above a net-of-tariff baseline, with the carve-out capped at the engine's US volume change (base -4.7%, never beyond -13.9%). Shift part of the North America accelerator to an SEA accelerator. Slot priority stays firm-date only.
