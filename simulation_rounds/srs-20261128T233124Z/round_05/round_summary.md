# Round 5 of 5 (Dec 2027 - Feb 2028): srs-20261128T233124Z

**Strategic action tested:** Final-round hold, no lever shifts.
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

## Most significant stakeholder responses
- **harbor_ridge** (R5-1, lands round 5): It accepts the clarification and keeps the reopened separator quoting (R4-1) running to chase the rebate threshold. It also builds a file of customer price-resistance notes to argue surcharge-inclusive commission in the FY2028 cycle.
- **brno_ops** (R5-2, lands round 5): The COO finishes winding down the remaining bridge as the recruits from round 4 reach productivity. She reports trained-only hours weekly and withholds sign-off until 4 clean weeks are logged.
- **us_customers** (R5-3, lands round 5): Most remaining renewals sign the capped term. A small tail of discount-seekers lapses or delays, and a few late signers return. Open-order customers raise no new protection requests.
- **sales_org** (R5-4, lands round 5): The sales director argues in the FY2028 review for keeping the 60% US weighting and the North America accelerator. He accepts SEA weighting only as a minor line. Sellers stay US-first through the period.

## Changes to the world state (engine-calculated)
- 3-year margin net of spend: 81.4 -> 81.43 EUR M (+0.03)
- Annual margin (touched businesses): 27.3 -> 27.31 EUR M (+0.01)
- US margin (equipment + service): 15.23 -> 15.24 EUR M (+0.01)
- Open US orders at delivery risk (Brno): 0.61 -> 0.59 EUR M (-0.02)
- US service renewal rate: 84.0 -> 83.9 % (-0.1)
- US equipment volume change: -0.3 -> -0.2 % (+0.1)
- Brno hours a week for US orders: 407.0 -> 408.0 h/week (+1.0)

Applied: C4-1, C5-1, C5-2. Rejected by Python checks: 0

## Cumulative since round 1
| Metric | Start | Now | Change | Unit |
|---|---|---|---|---|
| 3-year margin net of spend | 82.86 | 81.43 | -1.43 | EUR M |
| Annual margin (touched businesses) | 27.62 | 27.31 | -0.31 | EUR M |
| US margin (equipment + service) | 15.29 | 15.24 | -0.05 | EUR M |
| Margin on the 11 open US orders | 18.01 | 18.01 | +0.00 | % |
| Open US orders at delivery risk (Brno) | 1.03 | 0.59 | -0.44 | EUR M |
| US service renewal rate | 84.0 | 83.9 | -0.10 | % |
| US equipment volume change | 0.0 | -0.2 | -0.20 | % |
| Brno hours a week for US orders | 376.0 | 408.0 | +32.00 | h/week |

## Company response (GEN)
Maintain the round-5 hold with no lever shifts. (1) Keep the 5% surcharge on new US separator quotes and the list hold on the 11 open orders. (2) Keep the funding gate closed until there are 4 consecutive trained-only weeks at ≥400 h/week with COO sign-off. (3) Close the open verifier conditions: put all four options on one basis and give the break-evens below. (4) Take one FY2028 decision pack to the December review: 8%, the commission base, SEA weighting and renewal pricing. It uses the channel-split lost-on-price log and adds a written rule that Harbor Ridge's resistance notes count only when reason-coded in that log.

## Verification: PASS WITH CONDITIONS
- [minor] gen: m≈13.9% is still not traced to case data. The round-4 condition asked for it to be shown as a [CALC] from case figures.
- [minor] gen: The rebate is said to apply to both (a) and (b), but only (a)'s low is adjusted. The deltas are also anchored to 81.4 while being applied to 81.43.
- [minor] gen: There is a spurious 'data conflict', and it sits under an incentive_plan FACT tag. 407 is world_before and 408 is the post-transition value, so the two figures do not conflict.
- [minor] updater: C5-1's low (-5) is widened beyond RES's -3 without a new RES source. The 18.18% open-orders high is still only asserted to be an engine artefact.
- Condition: GEN shows the m≈13.9% derivation from case data.
- Condition: GEN applies the rebate contingency to (b)'s low and states that the deltas are re-anchored to 81.43.
- Condition: GEN removes the mislabelled 407/408 'data conflict'.
- Condition: The updater links C5-1's -5 low to R5-2's attrition alternative and explains the 18.18% high.

## Coach
Hold the course: 5% surcharge on new quotes, open orders protected, and no new sales funding until Brno proves 400 trained hours for four weeks. Value stays around EUR 81.4M, and holding has the safest downside of the options. Fix the open finance-table items. Decide 8% on logged lost-price data, separately from the commission fight with Harbor Ridge. Put an owner on slipping service renewals. Add a tariff-end exit for the surcharge.

## Risks and assumptions still open
- Brno is 8 h/week above the tripwire, with a low case of 351. One attrition event resets the 4-week clock [SIMULATED].
- Harbor Ridge and the sales director are aligned on surcharge-inclusive commission and the US weighting. Refusing without a counter-offer risks a channel pullback [ASSUMPTION].
- Reading the 18-37% volume break-even as a lost-on-price threshold could wrongly trigger 8%.
- Lost-on-price is 30% (instrument_readings) vs 40-45% (spearhead_market_comparison). This conflict decides the 8% call and is unresolved.
- m≈13.9%: a ±3 pts change moves the 5% break-even (outside commission, no duty) to about 22.8-31.4% [CALC].
- The updater's 18.18% open-orders high and the C5-1 -5 low are still not fully sourced.
- Tripwire: Renewal tripwire: 84% (< 90%)
- Tripwire: Tariff tripwire: US duty 15.0% (>= 10%)

## Pending consequences
- none

## Proposed next strategic action
Carry the hold beyond the horizon with no lever shifts.
(1) Keep 5% on new US separator quotes and list held on the 11 open orders. Add a written sunset: drop the surcharge on new quotes if US separator duty ends [ASSUMPTION: trigger owned by finance].
(2) Funding gate: trained-only Brno US hours ≥400 for 4 consecutive weeks, signed off by the COO, with bridge hours separate. No reserve beyond EUR 0.5M.
(3) Finance re-anchors the four deltas to 81.43 and applies the contingent rebate (0 to -0.1) to both (a) and (b):
- (a) 76.19-84.99
- (b) 75.34-85.74
- (c) 74.34-84.34
- (d) 74.49-84.59
Show m = 18% × 4.774/6.2 ≈ 13.9% as a [CALC] from case data, and label 407→408 as before/after, not a conflict.
(4) Split the December pack:
- The commission base and SEA weighting are incentive-plan items, effective at FY2028 start.
- 8% is a pricing decision, taken on the reason-coded, channel-split lost-on-price log against ≤35%, never on the volume break-even.
(5) Name an owner for the lapsed-renewal tail, using existing service capacity and no new spend.
