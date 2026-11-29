**Round 2 of 5** (Mar - May 2027) · `srs-20261129T104606Z`

**Strategic action tested:** Frame the move as 'SEA added, US defended', not a US exit. (1) Commit EUR 2-3M of the EUR 6M to SEA hiring now [ASSUMPTION]. Release the rest only when the incentive amendment is approved or the US duty rate falls below 5% (decisions.csv tripwire); do not trigger on tariff-end probability. (2) Offer capped renewal concessions to at-risk US service contracts, funded from an approved opex cap outside the spearhead budget. (3) Approve Brno overtime and replacement fitters toward ≥400 h/week. (4) Hold separator prices, with no surcharge. (5) Put SEA terms in the December incentive review, effective round 2 at the earliest. (6) Brief Harbor Ridge and US sales directly on the US commitment.

**Most significant stakeholder responses**

- **us_customers** (R2-1, lands round 3): At-risk service customers accept the capped concessions and renew. Getting from 16/19 (84.2%) to the 90% tripwire needs 18/19, so 2 more renewals [CALC]. Equipment customers outside the four requesters treat the service concessions as a sign that terms are negotiable and add price-protection requests.
- **harbor_ridge** (R2-2, lands round 3): Harbor Ridge partly redirects effort back to Vireon separators and keeps pressing for co-funding. Price-sensitive pump deals stay with local brands, because the 15% pump tariff is unchanged.
- **brno_ops** (R2-3, lands round 3): The COO extends overtime within the existing 12-16 h/week band and starts recruiting and training fitters. The company's shift (+10/+30/+50, delay 1) is the effect, and Brno adds no separate shift on top. If about 5,264 h were spent on the 11 orders from 2026-11-23 to 2027-03-01 (14 weeks × 376 h), about 2,856 h of the 8,120 h remain [CALC; ASSUMPTION that all US hours went to these orders]. New US orders may refill the load [ASSUMPTION].
- **tallgrass** (R2-4, lands round 3): Tallgrass keeps working the lapsed and price-sensitive pump accounts already counted in C1-4. Capped concessions shrink its target pool slightly, so it adds no new share loss this round.
- **sales_org** (R2-5, lands round 3): US-weighted effort continues. Singapore hires join but earn no commission for six months, so SEA gain stays small until an amendment takes effect at a fiscal-year start (round 2 at the earliest, and not confirmed in the data).

**Changes to the world state (engine-calculated)**

- 3-year margin net of spend: 82.86 -> 81.6 EUR M (-1.26)
- Annual margin (touched businesses): 27.62 -> 27.2 EUR M (-0.42)
- US margin (equipment + service): 15.29 -> 14.78 EUR M (-0.51)
- SEA margin: 12.33 -> 12.42 EUR M (+0.09)
- US service renewal rate: 84.0 -> 82.0 % (-2.0)
- US equipment volume change: 0.0 -> -2.0 % (-2.0)
- SEA share gain: 0.0 -> 0.05 pts (+0.05)

Applied: C1-1, C1-3, C1-4, C1-5, C1-6, ACT-2-sep_surcharge_pct. Rejected by Python checks: 0

**Cumulative since round 1**

| Metric | Start | Now | Change | Unit |
|---|---|---|---|---|
| 3-year margin net of spend | 82.86 | 81.6 | -1.26 | EUR M |
| Annual margin (touched businesses) | 27.62 | 27.2 | -0.42 | EUR M |
| US margin (equipment + service) | 15.29 | 14.78 | -0.51 | EUR M |
| Margin on the 11 open US orders | 18.01 | 18.01 | +0.00 | % |
| Open US orders at delivery risk (Brno) | 1.03 | 1.03 | +0.00 | EUR M |
| US service renewal rate | 84.0 | 82.0 | -2.00 | % |
| US equipment volume change | 0.0 | -2.0 | -2.00 | % |
| Brno hours a week for US orders | 376.0 | 376.0 | +0.00 | h/week |

**Company response (GEN)**

ADAPT. Keep all six ACT-2 elements and the held reserve, and add three things. (a) A named-account win-back of the 3 lapsed service contracts, offering service-level terms (response-time and uptime commitments) rather than deeper discounts, within the same opex cap outside the spearhead budget. (b) A written separator price-protection policy that limits protection to the four requesting open orders [FACT: events_log.csv 2026-10-22], is tied to delivery dates, and is not extended to new requesters. (c) Brno gets no extra headcount shift: fitter recruiting stays the ACT-2 replacement-fitter mechanism, and the combined effect is capped at ACT-2's high case of 426 h/week. A US final-assembly study is a contingency only, if round 3 reads under 400 h.

**Verification: PASS WITH CONDITIONS**

- [minor] gen: The renewal baseline is stated as 16/19, which conflicts with the accepted 82% world state.
- [minor] gen: The modelled 90% high case does not equal the 18/19 contract count that GEN itself names (94.7%).
- [minor] gen: The proposed protection policy limits protection to four requesters, but the world already includes the C1-6 new requests (0.413).
- [minor] gen: A FACT tag is attached to a funding assumption.
- [minor] res: R2-1 anchors on 84.2% (16/19) rather than the post-C1-5 state.
- Condition: Restate the renewal baseline as the accepted 82% world state and recompute the gap to 18/19 in RES and GEN.
- Condition: Clarify how the GEN protection policy interacts with the C1-6 requests already applied (0.413) and the pending C2-1.
- Condition: Retag the funding-outside-budget statement as [ASSUMPTION].
- Condition: Note that a 90% modelled rate does not equal clearing the tripwire at 19 contracts (17/19 = 89.5%).

**Coach**

Keep defending the US while SEA builds slowly. Brno should get back above 400 hours a week in most cases. Service renewals will not reach the 90% tripwire next period, even in the best case, so aim for 18 of 19 contracts by round 4. Win back the lapsed contracts with service terms, not discounts. Honour existing price-protection requests but cap new ones. Keep the reserve locked until the duty falls below 5% or the incentive change is approved.

**Risks and assumptions still open**

- [ASSUMPTION] Lapsed accounts may already have gone to Tallgrass, putting the win-back at 0.
- [ASSUMPTION] A firm protection policy may slow Harbor Ridge's separator recovery (C2-2 low case of 0) or cost deals, pushing US volume toward -5%.
- [SIMULATED] Rival defence C1-2 (-0.03 base pts) lands in round 3 while SEA gain is only 0.05 pts.
- [ASSUMPTION] The size of the 19-contract pool after Q1 2027 renewals, and the mapping from modelled rate to contract count.
- [ASSUMPTION] The opex cap size and the availability of replacement fitters. Neither is in the case data.
- The fiscal-year start for the incentive amendment is unsourced.
- Tripwire: Brno tripwire: 376 h/week for US orders (< 400)
- Tripwire: Renewal tripwire: 82% (< 90%)
- Tripwire: Tariff tripwire: US duty 15.0% (>= 10%)

**Pending consequences**

- C1-2 (R1-4): sea_share_gain_pts [-0.1, -0.03, 0.0] in round 3
- ACT-2-us_renewal_rate_pct (ACT-2): us_renewal_rate_pct [1.0, 2.5, 4.0] in round 3
- ACT-2-brno_us_hours_weekly (ACT-2): brno_us_hours_weekly [10.0, 30.0, 50.0] in round 3
- C2-1 (R2-1): price_protection_share [0.0, 0.02, 0.06] in round 3
- C2-2 (R2-2): us_volume_change_pct [0.0, 1.0, 2.0] in round 3
- C2-3 (R2-5): sea_share_gain_pts [0.0, 0.01, 0.03] in round 3

**Proposed next strategic action**

ADAPT, simplified. Keep all six ACT-2 elements and the held reserve, and add two things.
(a) Win back the 3 lapsed service contracts by name, using service-level terms rather than deeper discounts, within the opex cap. [ASSUMPTION] The cap is funded outside the spearhead budget and its size is not in the data.
(b) Adopt a written separator price-protection policy. It honours the protection requests already in place (C1-6, share 0.413, unchanged) and does not reverse them. It caps any new grants by tying them to delivery dates.
Brno stays on the ACT-2 shift (386/406/426 h/week in round 3), with no further change. The US final-assembly study is pre-scoped now but only launched if Brno reads below 400 h in round 3. SEA incentive effects stay unconfirmed until the fiscal-year start is sourced.
