<!-- srs-20261128T233124Z: simulated rehearsal, not a forecast. Source: simulation_rounds/srs-20261128T233124Z -->

# Monitoring signals

## Reason-coded lost-on-price share on surcharged new separator quotes (Vireon-direct vs Harbor Ridge)
- **Relevance:** Decides 5% vs 8% and detects elasticity risk; direct quotes are the control group
- **Data source:** instrument_readings.csv lost-on-price reading plus the channel-split quote log
- **Baseline:** 30% (2026-11-04 reading)
- **Threshold:** >35% on direct quotes for a quarter; ≤30% sustained to consider 8%
- **Frequency:** Weekly log, monthly review
- **Action:** Above 35%: hold or cut the surcharge, no 8%. At or below 30%: table 8% once the duty question is resolved
- **Assumptions:** Reason coding is consistent across channels [ASSUMPTION]

## Trained-only Brno US assembly hours
- **Relevance:** Binding capacity constraint and funding-gate test; drives orders at risk
- **Data source:** COO weekly report (bridge hours separate)
- **Baseline:** 408 h/week total [SIMULATED], trained-only share not yet certified
- **Threshold:** ≥400 trained-only for 4 consecutive weeks; <390 is an alert
- **Frequency:** Weekly
- **Action:** Certify capacity. Below 390: reactivate the bridge and re-check delivery dates on open orders
- **Assumptions:** Engine band 351–457 h/week reflects attrition and ramp uncertainty

## US service renewal rate
- **Relevance:** Tripwire breached throughout; service margin leak
- **Data source:** Quarterly renewal cycle report (instrument_readings.csv)
- **Baseline:** 83.9% [SIMULATED]
- **Threshold:** Tripwire 90%; alert below 82%
- **Frequency:** Quarterly, with a monthly lapse list
- **Action:** Owner runs service-value outreach on the lapsed tail; no discounts beyond Laine's cap
- **Assumptions:** The capped multi-year term holds as final

## SEA share gain and SEA seller time allocation
- **Relevance:** Largest single source of value loss in the trajectory
- **Data source:** SEA sales pipeline and the FY2028 incentive plan draft
- **Baseline:** −0.15 pts [SIMULATED]
- **Threshold:** Any further decline, or FY2028 plan keeping 60% US weight with no meaningful SEA line
- **Frequency:** Monthly; one-off at the December review
- **Action:** CEO escalation; separate SEA quota from the US accelerator
- **Assumptions:** The incentive plan can change only at fiscal-year start [FACT: incentive_plan_2027.csv]

## Harbor Ridge separator quotes opened and follow-up time
- **Relevance:** Detects channel slowdown used as commission leverage (R3-1, R5-1)
- **Data source:** Channel-split quote log
- **Baseline:** First round-3 weeks' quote level
- **Threshold:** More than 20% below baseline for 4 weeks [ASSUMPTION]
- **Frequency:** Weekly
- **Action:** Joint quote review; keep the commission-base question inside the FY2028 cycle
- **Assumptions:** Rebate clarification is in effect

## Probability that US tariffs end within 12 months
- **Relevance:** Triggers the surcharge sunset and the local-assembly decision
- **Data source:** Engine parameter and the prediction market reading (instrument_readings.csv)
- **Baseline:** 27% engine; 31% market
- **Threshold:** >50%: prepare the sunset. <20% for two quarters: refresh the local-assembly study
- **Frequency:** Monthly
- **Action:** Finance owns the sunset trigger; strategy owns the study
- **Assumptions:** Subjective likelihood, not calibrated

## Pump deals lost to Tallgrass
- **Relevance:** US share gain is negative (−0.03 pts); the pump track has no lever behind it
- **Data source:** Lost-deal log, pump segment
- **Baseline:** Current Tallgrass loss share in the lost-deal log
- **Threshold:** Rising for two consecutive months
- **Frequency:** Monthly
- **Action:** Pump-tariff owner proposes a lead-time and selective-pricing response
- **Assumptions:** Tallgrass is a pump-only rival
