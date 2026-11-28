# Round 1 of 5 (Dec 2026 - Feb 2027): srs-20261128T185910Z

**Strategic action tested:** Vireon introduces a 12% surcharge on US separator orders in response to increased import tariffs.

## Most significant stakeholder responses
- **us_customers** (R1-1, lands round 1): More customers demand price protection or surcharge waivers on open orders. Some delay new separator orders, and service renewals are used as bargaining leverage.
- **harbor_ridge** (R1-2, lands round 2): Lobbies Vireon for case-by-case surcharge waivers on the four protection accounts and for better terms or support. It may shift selling effort toward easier lines.
- **sales_org** (R1-3, lands round 1): Sellers push for exceptions and waivers to save US deals and concentrate effort on the US. SEA effort stays secondary.
- **tallgrass** (R1-4, lands round 2): Targets irritated Vireon US accounts with pump and service offers built on lead time. It cannot attack separators directly, because the data shows no separator deals won by Tallgrass.

## Changes to the world state (engine-calculated)
- 3-year margin net of spend: 82.86 -> 83.62 EUR M (+0.76)
- Annual margin (touched businesses): 27.62 -> 27.87 EUR M (+0.25)
- US margin (equipment + service): 15.29 -> 15.54 EUR M (+0.25)
- Margin on the 11 open US orders: 18.01 -> 21.8 % (+3.79)
- US service renewal rate: 84.0 -> 82.0 % (-2.0)
- US equipment volume change: 0.0 -> -3.0 % (-3.0)

Applied: A1-1, C1-1, C1-2, C1-3, C1-5. Rejected by Python checks: 0

## Cumulative since round 1
| Metric | Start | Now | Change | Unit |
|---|---|---|---|---|
| 3-year margin net of spend | 82.86 | 83.62 | +0.76 | EUR M |
| Annual margin (touched businesses) | 27.62 | 27.87 | +0.25 | EUR M |
| US margin (equipment + service) | 15.29 | 15.54 | +0.25 | EUR M |
| Margin on the 11 open US orders | 18.01 | 21.8 | +3.79 | % |
| Open US orders at delivery risk (Brno) | 1.03 | 1.03 | +0.00 | EUR M |
| US service renewal rate | 84.0 | 82.0 | -2.00 | % |
| US equipment volume change | 0.0 | -3.0 | -3.00 | % |
| Brno hours a week for US orders | 376.0 | 376.0 | +0.00 | h/week |

## Company response (GEN)
Adapt: keep the 12% surcharge but trade it for commitment. (1) Waivers are decided centrally by the CFO, and only in exchange for firm delivery dates or multi-year service renewal. (2) Restore Brno US hours now via overtime and temporary fitters loaned from Tampere, with replacement hiring behind it. (3) Release a small ring-fenced US reserve for non-price renewal retention (service credits, response-time guarantees). No list discounts. (4) Write the surcharge into the Harbor Ridge terms as excluded from the 23% commission base, with a sunset if the US tariff falls below 10%.

## Verification: PASS WITH CONDITIONS
- [major] updater: C1-1 rationale arithmetic is inconsistent with the order book: 2 accounts ≈ 0.18 share, not 0.10; 4 accounts ≈ 0.36, above the 0.25 high case.
- [major] gen: Surcharge recovery is computed on the 3.95M unprotected base even though the world now has 0.463 protection (≈ 3.33M unprotected).
- [minor] res: Harbor Ridge's '27% YoY' volume decline is not in the reference case data, yet it is tagged as fact.
- [minor] res: Tallgrass is credited with US service offers, but the data shows only pump deal wins and an 8-week lead time.
- [minor] gen: The direct us_renewal_rate_pct shift is customer-driven and may double count the reserve_released_m retention effect.
- [minor] gen: The Brno recovery plan does not cost overtime or check Tampere capacity, or the 8,120-hour order load, against the delivery dates.
- [minor] gen: The alternatives are not evaluated on a common financial basis: local assembly has no cost or value estimate while the reverse option is quantified.
- Condition: Correct the C1-1 account-to-share mapping, or justify it, before round 2 builds on the 0.463 protection share.
- Condition: Recompute GEN's surcharge recovery on the post-round unprotected base and relabel the base as [CALC].
- Condition: Verify or relabel Harbor Ridge's 27% YoY decline, and tag Tallgrass's service capability as an assumption.
- Condition: Avoid double counting renewal uplift across reserve_released_m and us_renewal_rate_pct.
- Condition: Add cost and funding ranges for Brno overtime and the Tampere loan, and compare the alternatives on a common basis.

## Coach
Keep the 12% surcharge. It is adding value but recovers only about 80% of the duty, less if Harbor Ridge takes commission on it. The real risk is delivery: Brno is below its 400-hour tripwire. Fix capacity first with overtime and loaned fitters, let only the CFO grant waivers in exchange for firm commitments, spend a small reserve on service retention, and negotiate the commission treatment. Review at end-January against Brno hours, renewals and tariff signals.

## Risks and assumptions still open
- [ASSUMPTION] Loaned fitters ramp slowly, leaving Brno near 386 h/week (low case) and still under the tripwire.
- [ASSUMPTION] Sales escalates waivers past the CFO, given the 60% booking-weighted bonus [FACT: incentive_plan_2027.csv].
- [SIMULATED] Pending C1-4, C1-6 and C1-7 together could take up to -3.5 pts of volume and -0.2 pts of share in round 2.
- Whether the 23% commission applies to the surcharge is unknown [FACT: harbor_ridge_monthly.csv shows 23% on US revenue only].
- [ASSUMPTION] Overtime costs about EUR 50–90 per hour for roughly 390 extra hours over 13 weeks, about EUR 20–35k in total [CALC]. Basis: generic loaded overtime rates; Tampere spare capacity is unknown.
- Tariff-end probability is 27% in the world model against a 31% market reading [FACT: instrument_readings.csv], an open conflict.
- Tripwire: Brno tripwire: 376 h/week for US orders (< 400)
- Tripwire: Renewal tripwire: 82% (< 90%)
- Tripwire: Tariff tripwire: US duty 15.0% (>= 10%)

## Pending consequences
- C1-4 (R1-2): us_volume_change_pct [-2.0, -0.5, 0.0] in round 2
- C1-6 (R1-4): us_share_gain_pts [-0.2, -0.05, 0.0] in round 2
- C1-7 (R1-4): us_volume_change_pct [-1.5, -0.5, 0.0] in round 2

## Proposed next strategic action
Adapt, simplified. (1) Keep the 12% surcharge as a tariff pass-through with a written sunset if US duty falls below 10%. (2) The CFO alone grants waivers, and only for firm delivery dates or multi-year renewals; a weekly log tracks them. (3) Restore Brno US hours above 400 within the period through overtime and 1–2 loaned Tampere fitters, if Tampere confirms spare capacity, and open 2 fitter requisitions. Fund this from the operations budget, not the EUR 6M spearhead budget. (4) Ring-fence a small US retention reserve for service credits and response-time guarantees, with no list discounts. The reserve is the cost entry and the renewal shift is the only benefit channel. (5) Negotiate with Harbor Ridge to treat the surcharge as duty pass-through outside the 23% commission base, rather than imposing it unilaterally. Defer local assembly to a quantified study.
