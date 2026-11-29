**Round 1 of 5** (Dec 2026 - Feb 2027) · `srs-20261129T104606Z`

**Strategic action tested:** What will happen inside the company and how will partners react to proposition to invest in Singapore team instead of breaking into US market?

**Most significant stakeholder responses**

- **sales_org** (R1-1, lands round 2): Regional sellers formally back the SEA plan but keep effort on US deals until the plan changes. Singapore hires stay hard to attract while SEA new hires earn no commission for six months.
- **harbor_ridge** (R1-2, lands round 2): Harbor Ridge pushes for better terms or co-funding and shifts selling effort toward local brands on price-sensitive pump deals.
- **us_customers** (R1-3, lands round 2): The four customers press harder for price protection, and more service customers seek discounts or let contracts lapse.
- **sea_rival** (R1-4, lands round 2): The rival defends key utilities with service contracts from its Ho Chi Minh City centre and prices at or below par.
- **tallgrass** (R1-5, lands round 2): Tallgrass targets lapsed and price-sensitive US pump customers, using its 8-week lead time.

**Changes to the world state (engine-calculated)**


Applied: none. Rejected by Python checks: 0

**Cumulative since round 1**

| Metric | Start | Now | Change | Unit |
|---|---|---|---|---|
| 3-year margin net of spend | 82.86 | 82.86 | +0.00 | EUR M |
| Annual margin (touched businesses) | 27.62 | 27.62 | +0.00 | EUR M |
| US margin (equipment + service) | 15.29 | 15.29 | +0.00 | EUR M |
| Margin on the 11 open US orders | 18.01 | 18.01 | +0.00 | % |
| Open US orders at delivery risk (Brno) | 1.03 | 1.03 | +0.00 | EUR M |
| US service renewal rate | 84.0 | 84.0 | +0.00 | % |
| US equipment volume change | 0.0 | 0.0 | +0.00 | % |
| Brno hours a week for US orders | 376.0 | 376.0 | +0.00 | h/week |

**Company response (GEN)**

Run a staged SEA spearhead with a US defence: (1) commit only part of the EUR 6M to SEA now, with the rest released on dated triggers; (2) close the renewal-pricing tripwire with selective, capped renewal concessions on at-risk service contracts; (3) restore Brno US hours to at least 400 through overtime and replacement fitters; (4) hold separator prices for now (no surcharge); (5) put SEA-inclusive incentive amendments on the December plan review.

**Verification: PASS WITH CONDITIONS**

- [minor] gen: The renewal break-even calculation is wrong.
- [minor] gen: Pump lost-deal data is used to justify the separator surcharge decision.
- [minor] gen: The timing of the incentive change is inconsistent across stages.
- [minor] gen: The response costs are unfunded and capacity is not checked against the order load.
- [minor] res: The November 2026 Harbor Ridge volume is used as a final figure on the snapshot date of 23 Nov.
- [minor] gen: The alternatives are not evaluated on the same basis as the preferred option, and the staging triggers are undated.
- Condition: Correct the renewal break-even to 2 contracts (18/19) and recheck the low case.
- Condition: Separate the pump lost-deal evidence from the separator surcharge reasoning, or label it an assumption.
- Condition: Align the timing of the incentive-plan effect across RES, UPDATER and GEN (round 2 at the earliest unless a sourced fiscal-year start says otherwise).
- Condition: Identify the funding for concessions and overtime, and check Brno hours against the 8,120 h open-order load.
- Condition: Label the Harbor Ridge November 2026 volume as month-to-date or flash.
- Condition: Resolve the conflict between the engine's 27% and the observed 31% tariff-end probability before setting staging triggers. Define the trigger thresholds.

**Coach**

Shifting to Singapore is reasonable, but the US still earns over half our margin and its erosion arrives next quarter. Commit only part of the SEA budget now. Release the rest when incentives reward SEA selling or US duties fall below 5%. Meanwhile, fund capped renewal discounts and Brno overtime, hold separator prices, and tell Harbor Ridge and US sales clearly that we are not leaving. These steps soften the US losses but will not fully clear the tripwires.

**Risks and assumptions still open**

- [ASSUMPTION] Executives whose LTI excludes SEA may dilute the December amendment, leaving SEA blocked through 2027. That is the single largest execution risk.
- [ASSUMPTION] Concessions leak to the four price-protection customers and widen C1-6 toward its high end.
- [ASSUMPTION] Harbor Ridge diversifies regardless (C1-3), especially if its November -27% (month-to-date/flash, not final) persists.
- The fiscal-year start is not in the data. The incentive effect is assumed for round 2 at the earliest.
- Tariff-end probability: the engine's 27% is authoritative for the model, while the case readings show 29% and 31%. Triggers therefore use the duty rate, not this probability.
- Cohort sizes vary by quarter, so the 19-contract break-even is indicative only.
- Tripwire: Brno tripwire: 376 h/week for US orders (< 400)
- Tripwire: Renewal tripwire: 84% (< 90%)
- Tripwire: Tariff tripwire: US duty 15.0% (>= 10%)

**Pending consequences**

- C1-1 (R1-1): sea_share_gain_pts [0.0, 0.05, 0.12] in round 2
- C1-2 (R1-4): sea_share_gain_pts [-0.1, -0.03, 0.0] in round 3
- C1-3 (R1-2): us_volume_change_pct [-5.0, -2.0, 0.0] in round 2
- C1-4 (R1-5): us_share_gain_pts [-0.15, -0.05, 0.0] in round 2
- C1-5 (R1-3): us_renewal_rate_pct [-4.0, -2.0, 0.0] in round 2
- C1-6 (R1-3): price_protection_share [0.0, 0.05, 0.15] in round 2

**Proposed next strategic action**

Frame the move as 'SEA added, US defended', not a US exit. (1) Commit EUR 2-3M of the EUR 6M to SEA hiring now [ASSUMPTION]. Release the rest only when the incentive amendment is approved or the US duty rate falls below 5% (decisions.csv tripwire); do not trigger on tariff-end probability. (2) Offer capped renewal concessions to at-risk US service contracts, funded from an approved opex cap outside the spearhead budget. (3) Approve Brno overtime and replacement fitters toward ≥400 h/week. (4) Hold separator prices, with no surcharge. (5) Put SEA terms in the December incentive review, effective round 2 at the earliest. (6) Brief Harbor Ridge and US sales directly on the US commitment.
