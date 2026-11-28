# SRS quant spec: the deterministic engine (pp)

Sat 28 Nov 2026. Session 01 output for [pp-srs-blueprint.md](pp-srs-blueprint.md) §4. The parameters, constants and their sources are in [data/vireon/srs_config.json](../data/vireon/srs_config.json). E = checked against the CSVs, A = assumption.

**Principle:** the AI never writes a € figure. It shifts parameters within the bounds in `srs_config.json` (`max_shift` per reaction, `min`/`max` overall), and `core/engine.py` turns parameters into €. Every output is labelled SIMULATED and is a rehearsal, not a forecast.

## Inputs
- **Params** (state that moves each round):
  - US side: duty rate, separator surcharge, price-protection share, local-assembly share, US volume change, renewal rate
  - Brno hours
  - SEA market growth
  - SEA and US share gains
  - tariffs-end probability
  - reserve released
- **Alternative levers** (fixed per alternative): `spend_sea_m`, `spend_us_m`, `reserve_m`, `local_assembly_share`, `incentive_fixed`.
- **User assumptions** (low/base/high): SEA market growth (8 / 10.4 / 11 %), SEA share gain per €M (0.1 / 0.2 / 0.3 pts, A), US share gain per €M (0.03 / 0.05 / 0.08 pts, A).

## Formulas (d = duty rate as a fraction, s = surcharge, pp = price-protection share)

1. **Open US separator orders margin** (the €6.2M of orders): L_eff = L·(1 + s·(1−pp)); net = 0.77·L_eff; margin% = (net − COGS − d·L_eff) / net.
   - Duty is charged on list value and the 23% commission comes off revenue (README).
   - **Check (E):** 31.0% at d = 5%, 18.0% at d = 15%, s = 0. Both reproduce exactly (COGS €2,984,060).
2. **US separators, annual:**
   - list = €13.7M / 0.77 · (1 + vol), net = 0.77·list·(1 + s·(1−pp))
   - duty = d·list·(1 + s·(1−pp))·(1 − local_assembly_share)
   - COGS = 0.4813·list
   - margin = net − COGS − duty
3. **US pumps, annual:** net = €44.33M·(1 + vol) + US share-gain revenue; margin% = 21.3 + 1.3·(15 − duty%).
   - 21.3% is the last 12 months, all at 15% duty (E). The slope is 1 / 0.77 = 1.3 margin pts per duty pt (E, README).
   - US share-gain revenue = (us_share_gain_pts + us_spend·us_pts_per_m)/100 · €1,695M·1.058. Here us_spend = spend_us_m + reserve_released_m.
4. **US service:** margin = €8.876M due a year · renewal% · 45.3% (E: 2026 Q1–Q4 value due; the US service margin over the last 12 months).
5. **Southeast Asia:** revenue = €32.1M·(1 + g) + (sea_share_gain_pts + spend_sea·sea_pts_per_m)/100 · €458.1M·(1 + g); margin = revenue · 34.8% (E: SEA last 12 months).
6. **Harbor Ridge rebate:** 0.03 · max(0, vol) · US equipment net. It's paid from the international growth budget (E, incentive plan).
7. **Brno delivery risk:** coverage = min(1, hours/week · 18 weeks / 8,120 h); orders at delivery risk = €6.2M · (1 − coverage).
   - At 376 h this is **€1.03M** (A: the remaining hours equal the planned hours).
   - The figure is a risk metric. It's not deducted from margin, but GEN may react to it (customers delay or cancel).
8. **3-year value** (headline, SIMULATED) = 3 · (annual margin of US separators + US pumps + US service + SEA) − spearhead spend − 3 · rebate.
   - Spend = spend_sea + spend_us + reserve released. An unreleased reserve is kept.
   - **Baseline** = the same calculation with no spend and no shifts.
9. **Break-even:** a scan of the US duty rate (0–25%) and the renewal rate (60–100%) for the point where the ranking of two alternatives flips.

## Starting values (base, no AI shifts, no surprise; A for the spend effect)

| | Annual margin | 3-year value |
|---|---|---|
| Baseline (no spearhead) | ≈ €27.6M | ≈ €82.9M |
| A SEA all-in (+1.2 pts SEA) | +€2.1M a year from SEA | ≈ baseline +€0.3M |
| B US spearhead (+0.3 pts US, 30% local assembly) | +€1.95M a year | ≈ baseline −€0.2M |
| C staged (+0.8 pts SEA, €2M kept) | +€1.4M a year | ≈ baseline +€0.2M |

Before any reactions, the three alternatives are within €0.5M of each other. **The ranking is decided by the reactions and the surprise**, which is the point of the simulation:
- **Incentives:** the incentive misalignment lowers SEA share gain in A (`sales_org`).
- **Tariff deal:** the R2 tariff deal lifts US pump margin from 21% to 38% for everyone, and makes US share and volume worth about 1.8× more.
- **Brno and renewals:** the Brno delivery risk and the renewals erode the US base unless the company responds.

## Data checks (E)
- **Open orders:** €6.2M list; 4 orders ask for price protection, €2.25M = 36.3% of value.
- **Brno:** 376 h planned for the week of 23 Nov, below the 400 h tripwire.
- **Renewals:** 84.2% in Q3 2026. The tripwire fired at < 90%.
- **Harbor Ridge:** US volume −27% YoY in Nov 2026 (flash).
- **Tariff signals:** tariffs-end probability 27% (23 Nov); lost-on-price share 30% (Oct).
- **Surprise:** the tariff deal (Jan 2027) and the tariffs ending (Feb 2027) are scripted in the README and left out of the data. We use them as the optional R2 event, setting duty to 2% (the pre-tariff separator rate in `tariff_schedule.csv`).
