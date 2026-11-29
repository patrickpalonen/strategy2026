**Round 5 of 5** (Dec 2027 - Feb 2028) · `srs-20261129T104606Z`

**Strategic action tested:** MAINTAIN and close out, with no new lever shift.
(1) Finance confirms whether the committed EUR 2-3M of SEA hiring [ASSUMPTION, ACT-2] is booked. Until then, the engine's value_3y of EUR 82.27M stands, with a conditional [CALC] adjustment beside it: base 79.27-80.27 and low 74.67-75.67 EUR M if the cost is unbooked. Spend reconciliation stays open into round 5 and value_3y is not used for decisions until it closes.
(2) The December 2026 incentive review outcome is recorded as unknown. SEA terms stay tabled for the December 2027 review under a neutral sponsor, with any effect in round 5 at the earliest [ASSUMPTION: calendar FY].
(3) Oskari Laine closes renewal pricing at the standard capped package and accepts a 16-17/19 floor, with no bespoke discounts. He makes one service-level retention call to the C4-1 holdout. The round-5 renewal is 85.5% base [SIMULATED], 84.5% if C4-1's low case hits, and the band runs 80-90%. A 90% modelled high does not equal 17/19 = 89.5% [CALC], so the tripwire stays unmet. The flag text should read 85.5%, not 86%.
(4) Jonas Lehto closes hold-us-prices as 'hold, no surcharge'. The US final-assembly study launches only on a monthly Brno reading below 400 h, and the four protection requesters get their delivery dates first.
(5) The reserve stays at EUR 0M unless the amendment is approved or the US duty falls below 5%.
(6) The 30% lost-on-price figure stays out of separator evidence.
All alternatives (early study, surcharge, bespoke discount) are compared qualitatively, because study cost, surcharge elasticity and the opex cap are not in the data.

**Most significant stakeholder responses**

- **finance_service** (R5-1, lands round 5): The CFO reports whether the EUR 2-3M SEA hiring is booked, but the booking status is not in the data. Value_3y is therefore shown as the engine's EUR 82.27M with the conditional [CALC] adjustment (base 79.27-80.27, low 74.67-75.67 EUR M) and is not used for decisions. Laine closes renew-service-contracts at the standard capped package and records the round-5 renewal at 85.5% base [SIMULATED] (84.5% if C4-1's low case hits). The tripwire stays unmet: 17/19 = 89.5% [CALC] < 90%.
- **us_customers** (R5-2, lands round 5): Most renewers stay on the standard package. The price-focused holdout weighs the service-level call. If it lapses, C4-1's low case (-1) applies. If it stays, renewal holds at 85.5%. Equipment customers raise no new protection while Brno reads at or above 400 h, so price_protection_share stays at 0.433.
- **sales_org** (R5-3, lands round 5): If the review approves SEA terms, Singapore sellers convert the pipeline they pre-built (R4-4) into bookings from January. Only about two months remain in the simulation, so the gain is small. If the review does not approve them, sellers stay US-weighted and SEA stays flat.
- **brno_ops** (R5-4, lands round 5): Niemi keeps the overtime band and the trainee fitters, reports monthly readings, and flags any month below 400 h. The simulated base stays at 406 h/week (low 386, high 426), so the study is not launched in the base case.
- **harbor_ridge** (R5-5, lands round 5): Harbor Ridge keeps its separator effort at the level reached in C2-2 and uses the hold and the delivery-first rule as sales assurances. US volume sits at -1%, so it likely earns no growth rebate. It uses this to press again for co-funding in the 2028 terms, while pump effort stays with local brands under the 15% pump tariff.

**Changes to the world state (engine-calculated)**


Applied: C4-1, C5-1. Rejected by Python checks: 0

**Cumulative since round 1**

| Metric | Start | Now | Change | Unit |
|---|---|---|---|---|
| 3-year margin net of spend | 82.86 | 82.27 | -0.59 | EUR M |
| Annual margin (touched businesses) | 27.62 | 27.42 | -0.20 | EUR M |
| US margin (equipment + service) | 15.29 | 15.04 | -0.25 | EUR M |
| Margin on the 11 open US orders | 18.01 | 18.01 | +0.00 | % |
| Open US orders at delivery risk (Brno) | 1.03 | 0.62 | -0.41 | EUR M |
| US service renewal rate | 84.0 | 85.5 | +1.50 | % |
| US equipment volume change | 0.0 | -1.0 | -1.00 | % |
| Brno hours a week for US orders | 376.0 | 406.0 | +30.00 | h/week |

**Company response (GEN)**

MAINTAIN and close out, then hand over. (1) Report value_3y as the engine's EUR 82.27M (77.55-85.3), with a conditional [CALC] unbooked-hiring adjustment beside it: base 79.27-80.27, low 74.55-75.55, high 82.3-83.3 EUR M. The reconciliation stays open in the final readout and value_3y is not used for decisions. (2) Record renewal as 85.5% base [SIMULATED]; C4-1 is already applied (-1/0/0), so its low case sits inside the 80% band low. Correct the flag text '86%' to 85.5%. Close Laine's decision at the standard capped package, with no bespoke discounts. (3) Close hold-us-prices as 'hold, no surcharge'. The US final-assembly study launches only on a monthly Brno reading below 400 h, and the four protection requesters get their delivery dates first. (4) Keep the reserve at EUR 0M. If the Dec 2027 review approves the amendment, or the duty falls below 5%, the release becomes a dated leadership decision in Q1 2028, outside the simulation. (5) Hand over three 2028 items with named owners: the Harbor Ridge co-funding position, the readiness of the pre-scoped US assembly study, and the finance spend booking.

**Verification: PASS WITH CONDITIONS**

- [minor] updater: The conditional value_3y low adjustment is stale.
- [minor] res: Some evidence figures cannot be traced to the reference data.
- [minor] res: The tripwire wording is ambiguous, and the CFO's ownership of the tariff assumption is unsupported.
- [minor] updater: The flag text is still 86% after the round-4 condition.
- Condition: Replace the stale low adjustment 74.67-75.67 with 74.55-75.55 EUR M in RES and UPDATER.
- Condition: Align the renewal flag text to 85.5%.
- Condition: Retag or re-source the -27.0 Harbor Ridge figure and the 84.2% Q3 renewal figure.
- Condition: Keep the spend reconciliation open in the final readout, with value_3y not used for decisions.

**Coach**

Final round: hold course and close out cleanly. We kept prices, discounts and the reserve disciplined, but US renewal (85.5%) and volume (-1%) stay below target [SIMULATED]. The 3-year value of EUR 82.27M may be EUR 2-3M lower if the SEA hiring is unbooked, so finance must confirm before anyone uses it. In 2028, act only on clear triggers: a Brno month below 400 h, SEA terms approval, or the duty falling below 5%.

**Risks and assumptions still open**

- A booked EUR 2-3M hiring cost puts value_3y at EUR 79.27-80.27M base [CALC].
- One sub-400 h Brno month (low case 386) reopens protection claims on EUR 0.62M (0.35-0.89) of orders at risk [SIMULATED].
- Harbor Ridge co-funding pressure lands in the 2028 terms while no growth rebate is earned [ASSUMPTION].
- Whether the EUR 2-3M SEA hiring is booked in spend.
- The outcomes of the Dec 2026 and Dec 2027 incentive reviews.
- Whether fiscal year equals calendar year [ASSUMPTION].
- Tripwire: Renewal tripwire: 86% (< 90%)
- Tripwire: Tariff tripwire: US duty 15.0% (>= 10%)

**Pending consequences**

- none

**Proposed next strategic action**

CLOSE OUT and hand over to 2028 governance, with no lever shift.
(1) Value: report the engine's value_3y of EUR 82.27M (77.55-85.3). Beside it, show the conditional [CALC] adjustment for unbooked SEA hiring of EUR 2-3M [ASSUMPTION, ACT-2]: base 79.27-80.27, low 74.55-75.55, high 82.3-83.3 EUR M. This replaces the stale 74.67-75.67. The spend reconciliation stays open, and value_3y is not used for decisions until finance closes it.
(2) Renewal: record 85.5% base [SIMULATED], band 80-90%. C4-1 is already applied. The flag display reads 85.5%, not 86%. Wording: the 90% target stays unmet (17/19 = 89.5% [CALC]) and the decisions.csv revisit tripwire stays fired. Laine's decision closes at the standard capped package, with no bespoke discounts.
(3) Price: Lehto closes the price hold as 'hold, no surcharge'. Any monthly Brno reading below 400 h launches the pre-scoped US assembly study, and the four protection requesters get their delivery dates first.
(4) Reserve: it stays at EUR 0M. A release becomes a dated leadership decision in Q1 2028, triggered only by amendment approval or a US duty below 5%.
(5) Evidence hygiene: cite the 84% renewal reading (2026-10-16). Tag the Harbor Ridge -27.0 YoY figure and the 84.2% Q3 renewal figure as unverified. Drop the CFO-ownership claim for the tariff assumption, or tag it [ASSUMPTION]. Keep the 30% lost-on-price figure out of separator evidence.
(6) Handover with named owners: CFO for the spend booking, Laine for the renewal count and holdout, Niemi for the monthly Brno readings, and the leadership team for the Dec 2027 review minute and the Harbor Ridge 2028 co-funding position.
