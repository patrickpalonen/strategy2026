**Round 3 of 5** (Jun - Aug 2027) · `srs-20261129T104606Z`

**Strategic action tested:** ADAPT, simplified. Keep all six ACT-2 elements and the held reserve, and add two things.
(a) Win back the 3 lapsed service contracts by name, using service-level terms rather than deeper discounts, within the opex cap. [ASSUMPTION] The cap is funded outside the spearhead budget and its size is not in the data.
(b) Adopt a written separator price-protection policy. It honours the protection requests already in place (C1-6, share 0.413, unchanged) and does not reverse them. It caps any new grants by tying them to delivery dates.
Brno stays on the ACT-2 shift (386/406/426 h/week in round 3), with no further change. The US final-assembly study is pre-scoped now but only launched if Brno reads below 400 h in round 3. SEA incentive effects stay unconfirmed until the fiscal-year start is sourced.

**Most significant stakeholder responses**

- **us_customers** (R3-1, lands round 4): Some of the 3 lapsed accounts re-engage, but they test whether the service-level terms are firm. Equipment customers stop open-ended protection asking and instead reserve claims for late deliveries. Under the policy, new protection appears only if Brno slips.
- **brno_ops** (R3-2, lands round 3): The COO runs the existing overtime band and onboards trainee fitters. Brno reads about 386/406/426 h/week, which is the ACT-2 effect. The COO adds no separate shift and flags the low case early so the study can be launched.
- **tallgrass** (R3-3, lands round 3): Tallgrass keeps working the accounts it already targets and stresses its lead time against Vireon's tariff-exposed delivery. It does not launch a new price move.
- **harbor_ridge** (R3-4, lands round 3): Harbor Ridge uses the delivery-linked policy as a selling assurance on separators but keeps pressing for co-funding. Pump effort stays with local brands while the 15% pump tariff holds.

**Changes to the world state (engine-calculated)**

- 3-year margin net of spend: 81.6 -> 82.15 EUR M (+0.55)
- Annual margin (touched businesses): 27.2 -> 27.38 EUR M (+0.18)
- US margin (equipment + service): 14.78 -> 15.0 EUR M (+0.22)
- SEA margin: 12.42 -> 12.39 EUR M (-0.03)
- Open US orders at delivery risk (Brno): 1.03 -> 0.62 EUR M (-0.41)
- US service renewal rate: 82.0 -> 84.5 % (+2.5)
- US equipment volume change: -2.0 -> -1.0 % (+1.0)
- Brno hours a week for US orders: 376.0 -> 406.0 h/week (+30.0)
- SEA share gain: 0.05 -> 0.03 pts (-0.02)

Applied: C1-2, ACT-2-us_renewal_rate_pct, ACT-2-brno_us_hours_weekly, C2-1, C2-2, C2-3. Rejected by Python checks: 0

**Cumulative since round 1**

| Metric | Start | Now | Change | Unit |
|---|---|---|---|---|
| 3-year margin net of spend | 82.86 | 82.15 | -0.71 | EUR M |
| Annual margin (touched businesses) | 27.62 | 27.38 | -0.24 | EUR M |
| US margin (equipment + service) | 15.29 | 15.0 | -0.29 | EUR M |
| Margin on the 11 open US orders | 18.01 | 18.01 | +0.00 | % |
| Open US orders at delivery risk (Brno) | 1.03 | 0.62 | -0.41 | EUR M |
| US service renewal rate | 84.0 | 84.5 | +0.50 | % |
| US equipment volume change | 0.0 | -1.0 | -1.00 | % |
| Brno hours a week for US orders | 376.0 | 406.0 | +30.00 | h/week |

**Company response (GEN)**

ADAPT, consolidate. Keep ACT-2 and ACT-3 as committed, with the held reserve at EUR 0M, no surcharge and no new Brno shift. Add three changes. (a) Reset the renewal goal: formally re-open the renew-service-contracts decision (owner Oskari Laine), because its tripwire is already met. Measure success in named contracts (16 to 18 of 19) rather than a modelled %. Offer the win-back service-level terms as a standard, capped renewal package, so precedent is priced once rather than negotiated per account. (b) Brno: set a dated trigger. If any monthly reading is below 400 h/week in round 4, launch the pre-scoped US final-assembly study, and tell the four protection requesters their delivery dates first. If it is at 400 or above, keep the study shelved. (c) Table SEA incentive terms (commission for new hires, accelerator parity) for the December 2027 review. They take effect at the next fiscal-year start [ASSUMPTION: calendar fiscal year, so round 5 at the earliest].

**Verification: PASS WITH CONDITIONS**

- [minor] updater: Wrong high renewal path for round 4.
- [major] updater: Spearhead spend stays at EUR 0M although the EUR 2-3M SEA hiring was committed in round 2, so value_3y net of spend may be overstated.
- [minor] gen: GEN re-tables the SEA terms for December 2027 without stating what happened to the December 2026 review that ACT-2 committed to.
- [minor] gen: GEN moves the Brno study trigger from the round-3 reading to round-4 monthly readings without reporting the round-3 outcome.
- [minor] gen: Lost-on-price evidence is labelled 'both pump-related' under a [FACT] tag, and is still used against a separator surcharge.
- Condition: Correct the round-4 high renewal path to 90% in RES and UPDATER, keeping the conclusion that 18/19 is unreachable.
- Condition: Reconcile spend (EUR 0M) with the committed EUR 2-3M SEA hiring, or justify the exclusion.
- Condition: State the status of the December 2026 incentive review before re-dating the SEA terms.
- Condition: Report the round-3 Brno trigger outcome before setting the round-4 trigger.
- Condition: Retag the pump-relatedness of the 30% lost-on-price figure as an assumption.

**Coach**

The position has stabilised: renewals 84.5%, Brno at 406 hours a week, simulated 3-year value EUR 82.15M. Add no new levers. First confirm whether the EUR 2-3M of SEA hiring is counted in spend, because value may be overstated. Measure renewals in named contracts (target 18 of 19). Launch the US assembly study automatically if Brno drops below 400 hours. Put SEA incentive terms on the December 2027 review, because the December 2026 outcome is unknown.

**Risks and assumptions still open**

- A Brno slip to 386 h/week, combined with delivery-linked claims, could lift protection from 0.433 toward 0.463 [CALC] and add to orders at risk (0.35-0.89 EUR M) [SIMULATED].
- A standard service-level package may raise service cost for all renewers, not only the 3 lapsed accounts [ASSUMPTION].
- The fiscal-year start month is unsourced, so SEA incentive timing is round 5 or later [ASSUMPTION].
- How the engine treats committed versus released spearhead budget is unknown.
- Tripwire: Renewal tripwire: 84% (< 90%)
- Tripwire: Tariff tripwire: US duty 15.0% (>= 10%)

**Pending consequences**

- ACT-3-us_renewal_rate_pct (ACT-3): us_renewal_rate_pct [0.0, 1.0, 2.0] in round 4
- C3-1 (R3-1): price_protection_share [0.0, 0.0, 0.03] in round 4

**Proposed next strategic action**

ADAPT, consolidate and reconcile. Keep ACT-2 and ACT-3 as committed: reserve released stays at EUR 0M, no surcharge, no new Brno shift.
(0) Reconcile first. Finance confirms whether the committed EUR 2-3M of SEA hiring [ASSUMPTION, ACT-2] is booked in engine spend (currently EUR 0.0M). If it is not, report value_3y as possibly overstated by up to that amount until it is netted. Record that the December 2026 incentive review outcome is unknown in the data. The small SEA gain (0.03 pts) is consistent with no amendment having taken effect [ASSUMPTION].
(a) Renewal. Oskari Laine re-opens the renew-service-contracts decision. The goal is set in named contracts: 16 to 18 of 19. Win-back terms are offered as one standard, capped service-level package within the opex cap, which is funded outside the spearhead budget and whose size is unknown [ASSUMPTION].
(b) Brno. The round-3 base reading of 406 h/week does not trigger the US final-assembly study. The low case of 386 would have triggered it, so Aino Niemi reports the actual round-3 reading. From round 4, any monthly reading below 400 launches the pre-scoped study, and the four protection requesters receive their delivery dates first.
(c) SEA. Table SEA terms (commission for new hires, accelerator parity) for the December 2027 review under a neutral sponsor. The effect comes at the next fiscal-year start, round 5 at the earliest [ASSUMPTION: calendar FY].
(d) Evidence. Stop using the 30% lost-on-price figure as separator evidence. Its product mix is an [ASSUMPTION].
