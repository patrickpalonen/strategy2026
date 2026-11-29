<!-- srs-20261128T185910Z: simulated rehearsal, not a forecast. Source: simulation_rounds/srs-20261128T185910Z -->

# Monitoring signals

## Brno assembly hours a week for US orders
- **Relevance:** Delivery reliability drives surcharge acceptance, waiver validity and renewals. It is the dominant risk in every round.
- **Data source:** brno_assembly_hours_weekly.csv
- **Baseline:** 379 h/week (engine range 275–476)
- **Threshold:** Below 400 for 2 consecutive weeks; below 350 for any week
- **Frequency:** Weekly
- **Action:** Activate the Tampere loan or capped overtime. Below 350, re-sequence orders and escalate permanent hiring.
- **Assumptions:** The ~520 h ceiling and 8,120 planned hours hold. Shutdown length is an assumption.

## US service renewal rate
- **Relevance:** Lagged victim of date slips and waiver competition, and the trigger for the pricing review.
- **Data source:** instrument_readings.csv (quarterly renewal reading)
- **Baseline:** 82.3% (low 77.7%)
- **Threshold:** Below 80% opens the pricing review; at or above 85% allows the reserve top-up
- **Frequency:** Monthly tracking, with the quarterly official reading
- **Action:** Below 80%: run the pricing and retention review, with no list discounts.
- **Assumptions:** Renewal benefit is modelled only through ACT-2, so there is no double counting.

## Price-protection share and new waivers
- **Relevance:** Measures erosion of the surcharge base, the main reinforcing loop.
- **Data source:** CFO waiver log; us_separator_orders_open.csv
- **Baseline:** 0.703 share; 1 waiver a month
- **Threshold:** Share above 0.75, or more than 1 new waiver a month
- **Frequency:** Weekly log, monthly audit
- **Action:** Freeze new waivers and reassess whether keeping the surcharge is worthwhile.
- **Assumptions:** About 0.09 share per account, an approximation the verifier noted.

## Lost-on-price share of US deals
- **Relevance:** Shows whether the surcharge, not delivery, is driving volume loss.
- **Data source:** instrument_readings.csv
- **Baseline:** 30% (October 2026 case reading)
- **Threshold:** Above 35% for 2 months
- **Frequency:** Monthly
- **Action:** Feed the reading into the pricing review and test a partial surcharge option in simulation first.
- **Assumptions:** The October reading is representative.

## Harbor Ridge separator bookings vs net-of-tariff baseline
- **Relevance:** Tests whether the FY2028 rebate brings channel effort back to separators.
- **Data source:** harbor_ridge_monthly.csv
- **Baseline:** Engine US volume change −4.7%
- **Threshold:** No improvement within 2 months of FY2028 start, or worse than −8%
- **Frequency:** Monthly joint pipeline review
- **Action:** Escalate to the channel-terms review and check the slot-priority demands.
- **Assumptions:** The rebate formula is adopted at fiscal-year start.

## US duty rate on EU equipment
- **Relevance:** Determines the surcharge sunset and the local-assembly re-gate.
- **Data source:** Tariff watch; mid-2028 tariff review
- **Baseline:** 15%; 27% probability tariffs end within 12 months
- **Threshold:** Below 10% triggers the sunset; still ≥10% at mid-2028 triggers the assembly re-gate
- **Frequency:** Monthly
- **Action:** Below 10%: remove the surcharge. Still ≥10%: run the two-world assembly study gate.
- **Assumptions:** The probability is a judgment, not a calibrated forecast.

## Vireon SEA share gain and pipeline
- **Relevance:** SEA was neglected for five rounds and is the main untapped growth lever.
- **Data source:** SEA sales pipeline and market reports
- **Baseline:** 0 pts gain; 10.4% market growth
- **Threshold:** Still 0 gain two quarters after the accelerator starts
- **Frequency:** Quarterly
- **Action:** Re-allocate spearhead budget and seller effort after simulating the effect first.
- **Assumptions:** The accelerator takes effect only at FY2028 start.
