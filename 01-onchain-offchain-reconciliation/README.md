# On-Chain vs Off-Chain Asset Reconciliation Exception Analyser (SIMULATED)

> SIMULATED DATA ONLY. Fixed seed 42. No real Zoniqx, custodian, blockchain or investor data was used.

## Question
Where do tokenised real-world asset records break between on-chain token supply and off-chain custodian records, how long do exceptions age, what value is at risk, and which control fix removes the most breaks?

## Simulated data
- 2,160 simulated daily records: 12 simulated tokenised assets (treasury, private credit, real estate, commodity, infrastructure debt, trade finance) over 180 days.
- Simulated fields: on-chain token supply, custodian units, simulated price in USD, root cause, break flag and break age in business days.
- Every output row carries `data_label = SIMULATED`.

## Method
- Python standard library only, fixed seed 42, script `reconciliation_analyser.py`.
- A reconciliation break requires both tolerances to be breached: unit difference above 0.05% of on-chain supply and value at risk above USD 1,000.
- Value at risk per break equals absolute unit difference multiplied by simulated price.
- Breaks are grouped by root cause and asset, aged into buckets, and a counterfactual removes stale custodian feed breaks only.

## Finding (simulated)
- 211 breaks from 2,160 records, a 9.77% break rate, with USD 26,660,875 of summed value at risk across break days and USD 126,355 mean value at risk per break.
- Stale custodian feed caused 65 breaks (30.81% of breaks) and USD 6,988,022 (26.21% of value at risk). Missed corporate actions were the largest value driver at USD 8,207,924 across 36 breaks.
- Median break age was 4 business days; 78 breaks (36.97%) aged beyond 5 business days.

## Action recommended
Replace the batch custodian extract with a real-time or intraday custodian feed, add a heartbeat and stale-file alert before the reconciliation cut-off, assign a named operations owner and same-day service level for stale-feed exceptions, and add a corporate-action calendar check for the highest-value break type.

## Impact (simulated scenario)
Removing stale-feed breaks only cuts breaks from 211 to 146 (break rate 9.77% to 6.76%) and summed value at risk from USD 26,660,875 to USD 19,672,854, avoiding 65 breaks and USD 6,988,022 of simulated value at risk over 180 days.

## Limitations
Simulated flows, prices, cause frequencies and ageing do not represent any live platform. Summed value at risk can count the same unresolved units on multiple days, so it is an exception exposure measure, not a loss estimate. The scenario assumes the feed fix fully removes stale-feed breaks.

## Real fields that would replace assumptions
On-chain contract address, block number and timestamp, mint and burn transaction hashes, token supply by wallet class, custodian account and position identifiers, custodian file timestamp, settlement status, corporate-action type and effective date, price source and timestamp, exception owner, opened and closed timestamps, and approved tolerance by asset class.

## Outputs (all simulated)
- `outputs/simulated_daily_reconciliation.csv`
- `outputs/simulated_break_exceptions.csv`
- `outputs/simulated_breaks_by_root_cause.csv`
- `outputs/simulated_breaks_by_asset.csv`
- `outputs/simulated_metrics.json`
- `findings.md`

## Run
```bash
python3 reconciliation_analyser.py
```
