# Zoniqx Business Analyst Projects (SIMULATED)

> SIMULATED DATA ONLY. All three projects use fixed-seed simulated data. No real Zoniqx, custodian, fund, pricing vendor, investor, identity document or screening data was used, and no one was contacted.

Three distinct projects for a tokenised real-world assets Business Analyst angle: reconciliation, regulatory and investor reporting, asset workflows, KYC/AML compliance operations and NISM-relevant market and compliance knowledge.

## Projects
1. `01-onchain-offchain-reconciliation/` - On-Chain vs Off-Chain Asset Reconciliation Exception Analyser (SIMULATED). Token supply versus custodian records, break ageing, root-cause analysis and a stale custodian feed fix scenario. Script: `reconciliation_analyser.py` (seed 42).
2. `02-tokenised-asset-nav-reporting-monitor/` - Tokenised Asset NAV and Investor Reporting Accuracy Monitor (SIMULATED). NAV drift, stale pricing, distribution errors and a pricing-source hierarchy scenario. Script: `nav_reporting_monitor.py` (seed 7).
3. `03-kyc-aml-onboarding-funnel/` - KYC/AML Onboarding Funnel and Compliance Exception Tracker for Tokenised Offerings (SIMULATED). Drop-off by step, document rejection reasons, manual review queue and a pre-check scenario. Script: `kyc_aml_funnel_tracker.py` (seed 23).

Each project folder contains the Python script, generated CSV outputs under `outputs/` (each file under 2 MB), `findings.md` generated from the actual run, and a `README.md` covering question, simulated data, method, finding, action, impact, limitations and the real fields that would replace assumptions.

## Keyword coverage
Tokenised real-world assets (RWA), on-chain vs off-chain reconciliation, token supply, custodian records, mint and burn, settlement timing, corporate actions, exception management, break ageing, value at risk, root-cause analysis, NAV calculation and drift, stale pricing, pricing-source hierarchy, investor reporting, regulatory reporting, distribution reconciliation, reported returns, basis points, KYC, AML, enhanced due diligence, sanctions and PEP screening, source of funds, accreditation, onboarding funnel, conversion, turnaround time, manual review queue, compliance exceptions, asset workflows, operations controls, scenario modelling, Python, CSV data analysis, NISM Series VIII and Series XV relevance.

## Run all (simulated)
```bash
python3 01-onchain-offchain-reconciliation/reconciliation_analyser.py
python3 02-tokenised-asset-nav-reporting-monitor/nav_reporting_monitor.py
python3 03-kyc-aml-onboarding-funnel/kyc_aml_funnel_tracker.py
```
