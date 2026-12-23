# Tokenised Asset NAV and Investor Reporting Accuracy Monitor (SIMULATED)

> SIMULATED DATA ONLY. Fixed seed 7. No real Zoniqx, fund, pricing vendor or investor data was used.

## Question
How far does reported NAV drift from underlying value in tokenised asset funds, how much of that drift comes from stale pricing, what does it do to reported returns and distributions, and what control set reduces reporting error?

## Simulated data
- 1,440 simulated fund-days: 8 simulated tokenised funds (treasury, private credit, real estate, infrastructure debt, trade finance) over 180 days, plus 48 simulated monthly distribution events.
- Simulated fields: true NAV, reported NAV, scenario NAV, drift in basis points, stale-pricing flag, simulated AUM and investor reporting error in USD.
- Every output row carries `data_label = SIMULATED`.

## Method
- Python standard library only, fixed seed 7, script `nav_reporting_monitor.py`.
- NAV drift equals reported NAV minus simulated true NAV, divided by true NAV, expressed in basis points.
- Breaches are counted above 25 bps and 50 bps reporting tolerances; drift is split by stale versus fresh pricing.
- Scenario NAV assumes a pricing-source hierarchy corrects 75% of stale cases and cuts residual pricing error to 40% of its prior level. These are simulated scenario inputs.

## Finding (simulated)
- Mean absolute NAV drift was 9.51 bps, 95th percentile 26.06 bps, with 85 fund-days (5.90%) breaching 25 bps and 2 breaching 50 bps.
- Stale pricing occurred on 184 fund-days (12.78%); mean absolute drift was 17.0 bps on stale days versus 8.41 bps on fresh-pricing days.
- Mean absolute investor reporting error was USD 67,831 per fund-day on simulated AUM. Mean absolute reported-return distortion was 9.66 bps per fund over the period.
- 8 of 48 simulated monthly distributions had a material error above 0.5%, totalling USD 88,426 in absolute distribution error.

## Action recommended
Apply a documented pricing-source hierarchy (primary market or administrator price, then independent valuation, then model price with approval), flag any price older than 1 day before NAV release, require a second-person check above 25 bps movement, and reconcile distributions to record-date holdings before payment.

## Impact (simulated scenario)
Mean absolute drift falls from 9.51 bps to 4.01 bps (57.78% lower), 25 bps breaches fall from 85 to 16 fund-days (81.18% fewer), mean reporting error per fund-day falls from USD 67,831 to USD 28,476, and mean absolute return distortion falls from 9.66 bps to 3.86 bps.

## Limitations
True NAV is unobservable for live illiquid assets, so simulated true NAV is a modelling device. Scenario correction rates are assumptions, not measured vendor performance. Reporting error is an exposure measure, not investor loss.

## Real fields that would replace assumptions
Fund and share-class identifiers, NAV date and cut-off, administrator NAV, underlying holding identifiers and quantities, price source hierarchy rank, price timestamp and age, FX rate and timestamp, valuation committee overrides, units in issue, record-date holdings, distribution rate, payment file totals, restatement flag and investor statement version.

## Outputs (all simulated)
- `outputs/simulated_daily_nav_monitor.csv`
- `outputs/simulated_fund_summary.csv`
- `outputs/simulated_distribution_errors.csv`
- `outputs/simulated_metrics.json`
- `findings.md`

## Run
```bash
python3 nav_reporting_monitor.py
```
