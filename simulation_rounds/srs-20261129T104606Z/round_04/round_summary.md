**Round 4 of 5** (Sep - Nov 2027) · `srs-20261129T104606Z`

**Strategic action tested:** ADAPT, consolidate and reconcile. Keep ACT-2 and ACT-3 as committed: reserve released stays at EUR 0M, no surcharge, no new Brno shift.
(0) Reconcile first. Finance confirms whether the committed EUR 2-3M of SEA hiring [ASSUMPTION, ACT-2] is booked in engine spend (currently EUR 0.0M). If it is not, report value_3y as possibly overstated by up to that amount until it is netted. Record that the December 2026 incentive review outcome is unknown in the data. The small SEA gain (0.03 pts) is consistent with no amendment having taken effect [ASSUMPTION].
(a) Renewal. Oskari Laine re-opens the renew-service-contracts decision. The goal is set in named contracts: 16 to 18 of 19. Win-back terms are offered as one standard, capped service-level package within the opex cap, which is funded outside the spearhead budget and whose size is unknown [ASSUMPTION].
(b) Brno. The round-3 base reading of 406 h/week does not trigger the US final-assembly study. The low case of 386 would have triggered it, so Aino Niemi reports the actual round-3 reading. From round 4, any monthly reading below 400 launches the pre-scoped study, and the four protection requesters receive their delivery dates first.
(c) SEA. Table SEA terms (commission for new hires, accelerator parity) for the December 2027 review under a neutral sponsor. The effect comes at the next fiscal-year start, round 5 at the earliest [ASSUMPTION: calendar FY].
(d) Evidence. Stop using the 30% lost-on-price figure as separator evidence. Its product mix is an [ASSUMPTION].

**Most significant stakeholder responses**

- **us_customers** (R4-1, lands round 5): Accounts that re-engaged after R3-1 mostly take the standard package, which is the effect already pending in ACT-3 (+0/+1/+2). A standard, non-negotiable package gives holdouts who wanted bespoke terms less to bargain for, so one may still lapse at the next renewal. Equipment customers make no new protection requests while Brno reads at or above 400 h.
- **brno_ops** (R4-2, lands round 4): Niemi reports the round-3 reading. The engine's simulated base is 406 h/week (no trigger), but the low case of 386 h would have triggered the study. Actual readings after the case date are simulated, not observed. She keeps the overtime band and trainee onboarding without adding a new shift, and flags any month below 400 h at once, because the four protection requesters now get their delivery dates first.
- **harbor_ridge** (R4-3, lands round 4): Harbor Ridge keeps its separator effort at the level reached in C2-2 and uses the delivery-first rule for the four requesters as a sales assurance. It keeps pressing for co-funding and leaves pump effort with local brands while the 15% pump tariff holds. It makes no new volume move this round.
- **sales_org** (R4-4, lands round 5): Sellers keep US-weighted effort through round 4, because the plan only changes at a fiscal-year start. Singapore staff may start building pipeline ahead of a possible change but will not book effort that earns nothing yet. The small SEA gain (0.03 pts) stays consistent with no amendment having taken effect [ASSUMPTION].

**Changes to the world state (engine-calculated)**

- 3-year margin net of spend: 82.15 -> 82.27 EUR M (+0.12)
- Annual margin (touched businesses): 27.38 -> 27.42 EUR M (+0.04)
- US margin (equipment + service): 15.0 -> 15.04 EUR M (+0.04)
- US service renewal rate: 84.5 -> 85.5 % (+1.0)

Applied: ACT-3-us_renewal_rate_pct, C3-1. Rejected by Python checks: 0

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

MAINTAIN and close out, with no new lever shift. (1) Finance nets the SEA hiring spend: report value_3y as base EUR 79.3-80.3M and low EUR 74.7-75.7M, or confirm the cost is already booked elsewhere. (2) Record the December 2026 incentive review outcome as unknown in the data. Keep SEA terms tabled for the December 2027 review under a neutral sponsor, with any effect in round 5 at the earliest. (3) Oskari Laine formally closes the renewal-pricing response: accept a 16-17/19 floor on the standard capped package, offer no bespoke discounts, and name the C4-1 holdout for one service-level retention call within the existing package. (4) Jonas Lehto closes hold-us-prices as 'hold, no surcharge'. US final assembly stays a pre-scoped study launched only on a Brno reading below 400 h. (5) Keep the reserve at EUR 0M unless the amendment is approved or the US duty falls below 5%. (6) Keep the 30% lost-on-price figure out of separator evidence; its product mix is an [ASSUMPTION].

**Verification: PASS WITH CONDITIONS**

- [minor] gen: Netted value_3y figures (79.3-80.3, low 74.7-75.7) are proposed as the reported value, which risks being read as engine metrics.
- [minor] gen: The round-5 renewal 'base path 84.5-85.5%' mixes the C4-1 low case into the base. C4-1 base is 0, so the round-5 base stays 85.5%.
- [minor] updater: Spearhead spend stays at EUR 0.0M in the engine. This is now justified and quantified but still not netted, carried over from the round-3 major condition.
- [minor] updater: The transition flag shows renewal at 86%, but the world value is 85.5%.
- [minor] gen: Alternatives are compared qualitatively only. The preferred option gets a netted value range, but the alternatives get no comparable value or cost basis.
- Condition: Present the netted value_3y as a conditional [CALC] adjustment to the engine's EUR 82.27M until finance confirms the SEA hiring booking.
- Condition: Correct the round-5 renewal base to 85.5%, with the C4-1 low at 84.5%.
- Condition: Keep the spend reconciliation open into round 5.
- Condition: Align the renewal flag text with 85.5%.
- Condition: Put alternatives on a common comparison basis, or state that the comparison is qualitative for all options.

**Coach**

Hold course with no new spend or levers. Renewal sits at 85.5% and Brno at 406 hours, but the 90% renewal target is out of reach without bespoke discounts we should not offer. The reported 3-year value of EUR 82.3M may be EUR 2-3M high until finance confirms the Singapore hiring cost. Close the pricing and renewal decisions, keep the Brno study trigger armed, and accept that the Singapore incentive fix lands late.

**Risks and assumptions still open**

- [SIMULATED] The Brno band of 386-426 h/week straddles the 400 h tripwire. A dip reopens protection claims above 0.433.
- [ASSUMPTION] A firm package may lose one price-focused holdout (C4-1) to Tallgrass or a local service provider.
- [ASSUMPTION] The US-weighted sales director may resist neutral sponsorship of the SEA terms, delaying them beyond the horizon.
- [ASSUMPTION] Unbooked onboarding or travel costs beyond EUR 3M would widen the value gap.
- Whether the SEA hiring cost is booked anywhere, and its full size.
- The December 2026 review outcome and the actual incentive fiscal-year start.
- Tripwire: Renewal tripwire: 86% (< 90%)
- Tripwire: Tariff tripwire: US duty 15.0% (>= 10%)

**Pending consequences**

- C4-1 (R4-1): us_renewal_rate_pct [-1.0, 0.0, 0.0] in round 5

**Proposed next strategic action**

MAINTAIN and close out, with no new lever shift.
(1) Finance confirms whether the committed EUR 2-3M of SEA hiring [ASSUMPTION, ACT-2] is booked. Until then, the engine's value_3y of EUR 82.27M stands, with a conditional [CALC] adjustment beside it: base 79.27-80.27 and low 74.67-75.67 EUR M if the cost is unbooked. Spend reconciliation stays open into round 5 and value_3y is not used for decisions until it closes.
(2) The December 2026 incentive review outcome is recorded as unknown. SEA terms stay tabled for the December 2027 review under a neutral sponsor, with any effect in round 5 at the earliest [ASSUMPTION: calendar FY].
(3) Oskari Laine closes renewal pricing at the standard capped package and accepts a 16-17/19 floor, with no bespoke discounts. He makes one service-level retention call to the C4-1 holdout. The round-5 renewal is 85.5% base [SIMULATED], 84.5% if C4-1's low case hits, and the band runs 80-90%. A 90% modelled high does not equal 17/19 = 89.5% [CALC], so the tripwire stays unmet. The flag text should read 85.5%, not 86%.
(4) Jonas Lehto closes hold-us-prices as 'hold, no surcharge'. The US final-assembly study launches only on a monthly Brno reading below 400 h, and the four protection requesters get their delivery dates first.
(5) The reserve stays at EUR 0M unless the amendment is approved or the US duty falls below 5%.
(6) The 30% lost-on-price figure stays out of separator evidence.
All alternatives (early study, surcharge, bespoke discount) are compared qualitatively, because study cost, surcharge elasticity and the opex cap are not in the data.
