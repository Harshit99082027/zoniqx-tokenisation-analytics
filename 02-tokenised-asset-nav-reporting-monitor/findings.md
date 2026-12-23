# Findings: Tokenised Asset NAV and Investor Reporting Monitor (SIMULATED)

> SIMULATED DATA ONLY. Fixed seed 7. No real Zoniqx, fund, pricing vendor or investor data was used.

## Headline finding
Across 1,440 simulated fund-days (8 tokenised funds over 180 days), mean absolute NAV drift was 9.51 bps and the 95th percentile was 26.06 bps. 85 fund-days (5.9%) breached a 25 bps reporting tolerance and 2 breached 50 bps. Mean absolute investor reporting error was USD 67,831 per fund-day on simulated AUM (USD 97,676,272 summed across fund-days).

## Driver
Stale pricing occurred on 184 fund-days (12.78%). Mean absolute drift on stale days was 17.0 bps versus 8.41 bps on fresh-pricing days. The weakest simulated fund by 95th percentile drift was SIM-FUND-PC2 at 31.5 bps. Separately, 8 of 48 simulated monthly distributions had an error above 0.5%, totalling USD 88,426 in absolute distribution error. Mean absolute reported-return distortion over the period was 9.66 bps per fund.

## Action scenario
Apply a documented pricing-source hierarchy (primary market or administrator price, then independent valuation, then model price with approval), flag any price older than 1 day before NAV release, require a second-person check above 25 bps movement, and reconcile distributions to record-date holdings before payment. The simulated scenario assumes 75% of stale cases are corrected and residual pricing error falls to 40% of its prior level.

## Impact
Under that simulated scenario, mean absolute drift falls from 9.51 bps to 4.01 bps (57.78% lower), 25 bps breaches fall from 85 to 16 (81.18% fewer), mean reporting error per fund-day falls to USD 28,476, and mean absolute return distortion falls to 3.86 bps.

## Limitations
True NAV is unobservable in live illiquid assets, so the simulated true NAV is a modelling device. Scenario correction rates are assumptions, not measured vendor performance. Summed reporting error across days is an exposure measure, not investor loss.

## Real fields that would replace assumptions
Fund and share-class identifiers, NAV date and cut-off, administrator NAV, underlying holding identifiers and quantities, price source hierarchy rank, price timestamp and age, FX rate and timestamp, valuation committee overrides, units in issue, record-date holdings, distribution rate, payment file totals, restatement flag and investor statement version.
