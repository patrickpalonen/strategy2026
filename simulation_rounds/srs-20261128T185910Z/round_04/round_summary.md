# Round 4 of 5 (Sep - Nov 2027): srs-20261128T185910Z

**Strategic action tested:** Adapt, bridge Brno, hold the rest.
(1) Contract one agency fitter for July-September as an additive bridge, whether or not Tampere recalls its fitter. Fund it from the operations budget. Keep overtime flat and the 420 h target.
(2) Keep the 12% surcharge, the <10% duty sunset, and the cap of 1 CFO waiver a month with 100% audit. Release the 0.1-0.2 EUR M top-up only if renewals are at least 85%. At 83% now, none is released.
(3) The COO and CFO jointly own the firm-date Brno sequence. The sales director is recused from sequencing. Harbor Ridge date changes go through the waiver-reversal clause.
(4) Send Harbor Ridge a letter stating that the December review covers process only, with any rebate change taking effect at the start of fiscal 2028. Pair it with a monthly joint separator-pipeline review so the letter does not read as a rebuff.
(5) Present the local-assembly study at the end of round 3, with a go/no-go gate in round 4. Commit no assembly share now.

## Most significant stakeholder responses
- **brno_ops** (R4-1, lands round 5): The COO onboards the agency fitter, who covers at most the September tail of the contract unless it is extended. The June hires carry the base. Overtime stays flat, so hours sit near the pending ACT-3 base of 408 h, not the 416 h assumed.
- **us_customers** (R4-2, lands round 4): Unprotected accounts again compete for the three capped slots. About one wins by locking a firm date or a renewal. Other customers tie service renewal decisions to whether Brno meets committed dates.
- **harbor_ridge** (R4-3, lands round 5): Harbor Ridge accepts the letter without escalating and uses the pipeline reviews to press for slot priority and an FY2028 rebate formula excluding tariff loss. It keeps favouring full-commission lines through December, then partly returns effort if the FY2028 terms look credible.
- **sales_org** (R4-4, lands round 5): The sales director accepts the recusal but lobbies at the gate for a 'go' and for keeping US weighting in the December review. Sellers continue to underweight SEA.

## Changes to the world state (engine-calculated)
- 3-year margin net of spend: 81.94 -> 81.61 EUR M (-0.33)
- Annual margin (touched businesses): 27.41 -> 27.3 EUR M (-0.11)
- US margin (equipment + service): 15.08 -> 14.97 EUR M (-0.11)
- Margin on the 11 open US orders: 20.86 -> 20.51 % (-0.35)
- Open US orders at delivery risk (Brno): 0.8 -> 0.59 EUR M (-0.21)
- US service renewal rate: 83.0 -> 82.5 % (-0.5)
- US equipment volume change: -4.5 -> -4.7 % (-0.2)
- Brno hours a week for US orders: 393.0 -> 408.0 h/week (+15.0)

Applied: ACT-3-brno_us_hours_weekly, C3-2, C3-3, C4-2. Rejected by Python checks: 0

## Cumulative since round 1
| Metric | Start | Now | Change | Unit |
|---|---|---|---|---|
| 3-year margin net of spend | 82.86 | 81.61 | -1.25 | EUR M |
| Annual margin (touched businesses) | 27.62 | 27.3 | -0.32 | EUR M |
| US margin (equipment + service) | 15.29 | 14.97 | -0.32 | EUR M |
| Margin on the 11 open US orders | 18.01 | 20.51 | +2.50 | % |
| Open US orders at delivery risk (Brno) | 1.03 | 0.59 | -0.44 | EUR M |
| US service renewal rate | 84.0 | 82.5 | -1.50 | % |
| US equipment volume change | 0.0 | -4.7 | -4.70 | % |
| Brno hours a week for US orders | 376.0 | 408.0 | +32.00 | h/week |

## Company response (GEN)
Adapt: extend the bridge, gate on evidence, set FY2028 terms.
(1) Extend the agency fitter contract through February 2028 from the operations budget. Keep overtime flat and the 420 h target. Assign one named lead fitter to supervise, so the existing crew carries no extra load.
(2) Local-assembly gate: record 'no-go now, re-gate at round 5'. The COO and CFO decide; the sales director is recused because of the US entry bonus. The leadership LTI conflict is minuted. The study must show cost, lead time and tariff break-even as [low, base, high] ranges over the same 3-year horizon and method as value_3y, in both a tariff-stays world and a tariff-ends world. Commit no assembly share.
(3) Hold the 12% surcharge, the <10% duty sunset, and the cap of 1 CFO waiver a month with 100% audit. Release the 0.1-0.2 EUR M top-up only when the renewal reading is at or above 85%. At 82.5% now, none is released.
(4) Put two FY2028 options to the December review: a Harbor Ridge rebate formula on volume net of tariff-driven loss, and an SEA accelerator. Both take effect only at fiscal-year start. Slot priority stays firm-date only, run by the COO and CFO.

## Verification: PASS WITH CONDITIONS
- [major] updater: C4-1 and ACT-4 use inconsistent timing. A July-September 2027 contract cannot overlap the round-5 window (Dec 2027-Feb 2028), yet C4-1 keeps about 3 h of base bridge hours.
- [major] gen: The alternatives are still not compared on a common horizon and method. 'Ranges overlap' is asserted without value_3y figures for each option, which repeats an open condition from rounds 2 and 3.
- [minor] gen: The extension shift [0,5,6] partly double counts. Its high case adds +6 while C4-1's high case of 0 already covers an extension. Its base also depends on the flawed C4-1 offset.
- [minor] gen: Naming a lead fitter to supervise means drawing from the same thin trained crew. The claim that the crew 'carries no extra load' is unsupported.
- [minor] res: The overtime figure of 12-16 h is now tagged FACT. It is not visible in the reference data, so this traceability gap from round 2 is not verifiable.
- Condition: Updater: correct C4-1 so the July-September contract has no overlap with round 5 (or justify the carry-over), and relabel its basis as ASSUMPTION.
- Condition: GEN: compare all alternatives on a common horizon and method with value or hours ranges and cost ranges, closing the condition open since round 2.
- Condition: GEN: re-derive the extension shift against the corrected C4-1 without double counting the high case, and net the lead fitter's supervision hours.
- Condition: RES: verify the source of the 12-16 h overtime figure or retag it.

## Coach
We are holding the line, not gaining ground. Margin slipped slightly and renewals sit at 82.5%. Keep the agency fitter through February so the Brno bridge actually covers the next period. That lifts base hours to about 414, but the downside stays near 328. Keep pricing and waiver discipline. Say no to local assembly until the study shows real numbers, with a final decision next round. Prepare Harbor Ridge and Southeast Asia incentive changes for fiscal 2028.

## Risks and assumptions still open
- A Brno date slip feeds renewals through R4-2 and draws service credits from the reserve. The renewal low is 79% [SIMULATED].
- If the updater corrects C4-1 to a full offset (base -8), round-5 base without the extension falls to about 400 h [CALC], right at the tripwire.
- The round-5 re-gate is the last in the horizon, so a late study turns the assembly option into an untested default.
- Whether the engine's one-round delay represents the contract period itself, which decides how C4-1 should be corrected.
- The agency fitter cost and its net output after supervision. Neither is in the case data [ASSUMPTION].
- Tripwire: Renewal tripwire: 82% (< 90%)
- Tripwire: Tariff tripwire: US duty 15.0% (>= 10%)

## Pending consequences
- ACT-4-brno_us_hours_weekly (ACT-4): brno_us_hours_weekly [0.0, 8.0, 15.0] in round 5
- C4-1 (R4-1): brno_us_hours_weekly [-6.0, -5.0, 0.0] in round 5
- C4-3 (R4-2): us_renewal_rate_pct [-0.5, 0.0, 0.5] in round 5
- C4-4 (R4-3): us_volume_change_pct [-0.3, 0.0, 0.2] in round 5

## Proposed next strategic action
Adapt: keep the bridge on site, gate on evidence, set FY2028 terms.
(1) Extend the agency fitter through February 2028 from the operations budget, so the delayed ACT-4 bridge actually covers the round-5 window. Keep overtime flat and the 420 h target. The existing shift lead supervises; no fitter is pulled off assembly. If US hours fall below 400 for 2 consecutive weeks, use the overtime or Tampere fallback.
(2) Local-assembly gate: no-go now, with a final re-gate in round 5. The COO and CFO decide and the sales director is recused. The study must give cost, lead time and break-even as [low, base, high] over the value_3y horizon, in both a tariff-stays and a tariff-ends world. Commit no share.
(3) Hold the 12% surcharge, the <10% duty sunset and the cap of 1 CFO waiver a month with 100% audit. Release the top-up only at ≥85% renewals (none at 82.5%). Open a pricing review if renewals fall below 80%.
(4) Bring two FY2028 options to the December review: a Harbor Ridge rebate on volume net of tariff-driven loss, and an SEA accelerator. Slot priority stays firm-date only.
