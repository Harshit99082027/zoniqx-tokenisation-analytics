# Findings: On-Chain vs Off-Chain Reconciliation (SIMULATED)

> SIMULATED DATA ONLY. Fixed seed 42. No real Zoniqx, custodian, blockchain or investor data was used.

## Headline finding
Across 2,160 simulated daily asset records (12 tokenised assets over 180 days), 211 records (9.77%) breached both tolerances (difference above 0.05% of on-chain supply and value at risk above USD 1,000). Total simulated value at risk across break days was USD 26,660,875, averaging USD 126,355 per break.

## Root cause and ageing
Stale custodian feed was the largest controllable driver: 65 breaks (30.81% of breaks) and USD 6,988,022 (26.21% of value at risk). Median break age was 4 business days and 78 breaks (36.97%) aged beyond 5 business days, creating regulatory reporting and investor statement risk if unresolved at period end. The highest value-at-risk asset was SIM-TREASURY-01 at USD 3,719,055 across its break days.

## Action scenario
Replace the batch custodian extract with a real-time or intraday custodian feed, add a heartbeat and stale-file alert before the reconciliation cut-off, and route stale-feed exceptions to an operations owner with a same-day service level. In the simulated counterfactual that removes stale-feed breaks only, breaks fall from 211 to 146 (break rate 9.77% to 6.76%) and value at risk falls to USD 19,672,854.

## Impact
The scenario avoids 65 simulated breaks and USD 6,988,022 of simulated value at risk over 180 days, before any improvement in corporate-action or settlement-timing controls. This is a scenario result on simulated data, not a forecast.

## Limitations
Simulated flows, prices, cause frequencies and ageing do not represent any live platform. Value at risk sums absolute break values across days, so the same unresolved units can be counted on multiple days; it is an exception exposure measure, not a loss estimate.

## Real fields that would replace assumptions
On-chain contract address, block number and timestamp, mint and burn transaction hashes, token supply by wallet class, custodian account and position identifiers, custodian file timestamp, settlement status, corporate-action type and effective date, price source and timestamp, exception owner, opened and closed timestamps, and approved tolerance by asset class.
