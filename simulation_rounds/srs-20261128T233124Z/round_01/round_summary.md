# Round 1 of 5 (Dec 2026 - Feb 2027): srs-20261128T233124Z

**Strategic action tested:** Planning to increase sales team funding to boost sales to US market amidst tariff changes

## Most significant stakeholder responses
- **harbor_ridge** (R1-1, lands round 2): Welcomes the funding and asks Vireon to route it through Harbor Ridge as co-marketing money and price support for quotes. It pushes Vireon to answer the four price-protection requests rather than adding its own effort.
- **us_customers** (R1-2, lands round 1): Customers use the extra attention as leverage. More open-order customers ask for price protection, and service customers keep asking for renewal discounts rather than renewing at list.
- **tallgrass** (R1-3, lands round 2): Tallgrass defends with its 8-week lead time and selective price matching in contested pump deals. This blunts the extra sales effort.
- **brno_ops** (R1-4, lands round 1): The COO warns that new US separator orders cannot be promised before Q2 and asks for the funding to cover fitter hiring or for the tripwire to be formally fired. Brno holds overtime at current levels rather than raising it.
- **sales_org** (R1-5, lands round 2): Sellers and the sales director redirect effort and senior people to US deals. SEA teams on flat quotas lose attention, which weakens the SEA spearhead the same director proposed.

## Changes to the world state (engine-calculated)
- 3-year margin net of spend: 82.86 -> 82.65 EUR M (-0.21)
- Annual margin (touched businesses): 27.62 -> 27.72 EUR M (+0.1)
- US margin (equipment + service): 15.29 -> 15.38 EUR M (+0.09)
- Spearhead spend: 0.0 -> 0.5 EUR M (+0.5)

Applied: A1-1, C1-2, C1-5. Rejected by Python checks: 0

## Cumulative since round 1
| Metric | Start | Now | Change | Unit |
|---|---|---|---|---|
| 3-year margin net of spend | 82.86 | 82.65 | -0.21 | EUR M |
| Annual margin (touched businesses) | 27.62 | 27.72 | +0.10 | EUR M |
| US margin (equipment + service) | 15.29 | 15.38 | +0.09 | EUR M |
| Margin on the 11 open US orders | 18.01 | 18.01 | +0.00 | % |
| Open US orders at delivery risk (Brno) | 1.03 | 1.03 | +0.00 | EUR M |
| US service renewal rate | 84.0 | 84.0 | +0.00 | % |
| US equipment volume change | 0.0 | 0.0 | +0.00 | % |
| Brno hours a week for US orders | 376.0 | 376.0 | +0.00 | h/week |

## Company response (GEN)
Adapt. Keep the EUR 0.5M already released but redirect it from generic sales coverage to two uses: Brno fitter hiring to restore US capacity, and a decided tariff response. That response is a separator surcharge on NEW US quotes only, with list price held on the 11 open orders. Formally fire the Brno tripwire. Do not route the money to Harbor Ridge as price support. Offer a bounded multi-year renewal option (no single-year list discounts) to stop renewal lapses.

## Verification: PASS WITH CONDITIONS
- [major] gen: The separator surcharge risk is attributed to Tallgrass, which is a pump-only rival. This mixes the separator and pump competitive sets.
- [minor] gen: A simulated state value is tagged as a case fact.
- [minor] gen: The incentive plan is overstated.
- [minor] gen: The interpretation conflicts with the engine output. GEN says concessions erode margin, while the engine shows us_margin up 0.09 after C1-2.
- [minor] res: The cited source file name is not in the reference data. The 30% October figure comes from instrument_readings.csv.
- [minor] gen: The alternatives are qualitative only and are not assessed on the same financial basis or horizon as the adapt option. The break-even for surcharge-driven deal loss is missing.
- Condition: GEN replaces Tallgrass with the separator rivals (Cobalt Creek, Northgate) in the surcharge risks and expected reactions.
- Condition: GEN retags 0.453 as [SIMULATED].
- Condition: GEN reconciles its margin-erosion claim with the engine's us_margin increase.
- Condition: RES corrects the lost-on-price source to instrument_readings.csv.
- Condition: Future rounds compare the alternatives on the same basis and add a surcharge break-even.

## Coach
Extra US sales money alone lowers three-year value (82.86 to 82.65 EUR M) because it does not fix the real limits: the 15% duty and short-staffed Brno. Redirect the EUR 0.5M to hiring fitters. Add a 3-8% surcharge on new separator quotes only; it pays unless new volume falls more than about 11-25%. Offer multi-year renewals, and fix SEA incentives in December. Expand sales funding only once Brno exceeds 400 h/week.

## Risks and assumptions still open
- Cobalt Creek or Northgate undercut surcharged separator quotes [ASSUMPTION: their duty exposure unknown]. Separately, Tallgrass keeps pressure on pump deals.
- Harbor Ridge resists the surcharge and seeks a higher rebate. The sales director resists redirection because 60% of the bonus weights US bookings through Harbor Ridge [SIMULATED].
- Fitter hiring slips past round 3, leaving Brno below 400 h/week and the EUR 1.03M at-risk orders unresolved.
- [CALC][ASSUMPTION: 18.01% open-book margin as a proxy for new-quote margin] Break-even volume loss is 0.0385/(0.1801+0.0385) ≈ 17.6% of new separator volume for a 5% surcharge. The range is about 11.4% (3%) to 25.5% (8%). Price elasticity is untested.
- Tariff-end likelihood: the engine shows 27%, while the last reading was 31% on 2026-11-15. A sharp rise would favour holding price over surcharging.
- Whether the EUR 0.5M comes from the reserve or the EUR 6M spearhead budget is unconfirmed.
- Tripwire: Brno tripwire: 376 h/week for US orders (< 400)
- Tripwire: Renewal tripwire: 84% (< 90%)
- Tripwire: Tariff tripwire: US duty 15.0% (>= 10%)

## Pending consequences
- C1-1 (R1-1): us_volume_change_pct [-2.0, 1.0, 3.0] in round 2
- C1-3 (R1-2): us_renewal_rate_pct [-3.0, -1.0, 1.0] in round 2
- C1-4 (R1-3): us_share_gain_pts [-0.1, -0.03, 0.0] in round 2
- C1-6 (R1-5): sea_share_gain_pts [-0.2, -0.1, 0.0] in round 2

## Proposed next strategic action
Adapt, decision-gated. (1) Keep the EUR 0.5M released and redirect it from generic coverage to Brno fitter recruitment, with the brno-assembly tripwire formally fired. (2) Apply a dated separator surcharge to NEW US quotes only, hold list on the 11 open orders and handle pump tariffs separately. (3) Offer a bounded multi-year renewal option, subject to Oskari Laine formally revisiting 'renew at list'. (4) Use the December incentive review to add SEA weighting before the fiscal-year start. Release no further sales funding unless Brno is at least 400 h/week and surcharged win rates hold.
