"""
SIMULATED DATA ONLY.
On-chain vs off-chain asset reconciliation exception analyser.
Fixed seed simulated token supply and custodian records for tokenised
real-world assets. No real Zoniqx, custodian, chain or investor data.
"""
import csv, json, random, statistics
from collections import Counter, defaultdict
from datetime import date, timedelta
from pathlib import Path

SEED = 42
BASE = Path(__file__).resolve().parent
OUT = BASE / "outputs"
OUT.mkdir(exist_ok=True)
rng = random.Random(SEED)

ASSETS = [
    ("SIM-TREASURY-01", "Tokenised treasury", 420000, 102.40),
    ("SIM-TREASURY-02", "Tokenised treasury", 310000, 99.85),
    ("SIM-PCREDIT-01", "Private credit", 180000, 148.20),
    ("SIM-PCREDIT-02", "Private credit", 95000, 211.60),
    ("SIM-PCREDIT-03", "Private credit", 140000, 126.75),
    ("SIM-REALEST-01", "Real estate", 75000, 342.00),
    ("SIM-REALEST-02", "Real estate", 62000, 418.50),
    ("SIM-REALEST-03", "Real estate", 88000, 265.30),
    ("SIM-COMMOD-01", "Commodity", 260000, 58.90),
    ("SIM-COMMOD-02", "Commodity", 195000, 74.25),
    ("SIM-INFRA-01", "Infrastructure debt", 110000, 189.40),
    ("SIM-TRADE-01", "Trade finance", 230000, 96.10),
]
DAYS = 180
START = date(2026, 1, 1)
TOL_PCT = 0.0005          # 0.05 percent of on-chain supply
TOL_VALUE = 1000.0        # USD

def cause_for_day():
    r = rng.random()
    if r < 0.040: return "stale_custodian_feed"
    if r < 0.070: return "settlement_timing"
    if r < 0.085: return "missed_corporate_action"
    if r < 0.105: return "pending_mint_burn"
    if r < 0.145: return "rounding"
    return "matched"

rows, breaks = [], []
for asset_id, asset_class, base_units, base_price in ASSETS:
    units = float(base_units)
    price = float(base_price)
    prev_units = units
    for d in range(DAYS):
        day = START + timedelta(days=d)
        # Simulated subscriptions / redemptions and price drift.
        flow_pct = rng.gauss(0.0012, 0.0060)
        flow_pct = max(-0.018, min(0.022, flow_pct))
        prev_units = units
        units = max(1000.0, units * (1 + flow_pct))
        price = max(1.0, price * (1 + rng.gauss(0.0002, 0.0028)))
        cause = cause_for_day()
        if cause == "stale_custodian_feed":
            custodian = prev_units
        elif cause == "settlement_timing":
            custodian = units - (units - prev_units) * rng.uniform(0.55, 0.95)
        elif cause == "missed_corporate_action":
            custodian = units * (1 - rng.uniform(0.004, 0.012))
        elif cause == "pending_mint_burn":
            custodian = units * (1 + rng.choice([-1, 1]) * rng.uniform(0.0015, 0.006))
        elif cause == "rounding":
            custodian = units * (1 + rng.gauss(0, 0.00004))
        else:
            custodian = units * (1 + rng.gauss(0, 0.000015))
        diff = units - custodian
        diff_pct = diff / units
        value_at_risk = abs(diff) * price
        is_break = abs(diff_pct) > TOL_PCT and value_at_risk > TOL_VALUE
        # Simulated exception ageing in business days by root cause.
        if is_break:
            age = {
                "stale_custodian_feed": rng.randint(2, 11),
                "settlement_timing": rng.randint(1, 4),
                "missed_corporate_action": rng.randint(3, 14),
                "pending_mint_burn": rng.randint(1, 6),
                "rounding": rng.randint(1, 2),
                "matched": rng.randint(1, 3),
            }[cause]
        else:
            age = 0
        row = {
            "data_label": "SIMULATED",
            "date": day.isoformat(),
            "asset_id_simulated": asset_id,
            "asset_class": asset_class,
            "onchain_token_supply": round(units, 4),
            "custodian_units": round(custodian, 4),
            "unit_difference": round(diff, 4),
            "difference_pct_of_supply": round(diff_pct * 100, 5),
            "simulated_price_usd": round(price, 4),
            "value_at_risk_usd": round(value_at_risk, 2),
            "root_cause_simulated": cause,
            "is_reconciliation_break": int(is_break),
            "break_age_business_days": age,
            "age_bucket": ("0" if age == 0 else "1-2" if age <= 2 else "3-5" if age <= 5 else "6-10" if age <= 10 else "11+"),
        }
        rows.append(row)
        if is_break:
            breaks.append(row)

# Scenario: real-time custodian feed plus heartbeat alert removes stale-feed breaks.
stale_breaks = [r for r in breaks if r["root_cause_simulated"] == "stale_custodian_feed"]
total_var = sum(r["value_at_risk_usd"] for r in breaks)
stale_var = sum(r["value_at_risk_usd"] for r in stale_breaks)
by_cause = []
for cause in sorted(set(r["root_cause_simulated"] for r in breaks)):
    subset = [r for r in breaks if r["root_cause_simulated"] == cause]
    by_cause.append({
        "data_label": "SIMULATED", "root_cause_simulated": cause,
        "break_count": len(subset),
        "share_of_breaks_pct": round(100 * len(subset) / len(breaks), 2),
        "value_at_risk_usd": round(sum(r["value_at_risk_usd"] for r in subset), 2),
        "share_of_value_at_risk_pct": round(100 * sum(r["value_at_risk_usd"] for r in subset) / total_var, 2),
        "median_age_business_days": statistics.median(r["break_age_business_days"] for r in subset),
        "breaks_aged_over_5_days": sum(r["break_age_business_days"] > 5 for r in subset),
    })
by_cause.sort(key=lambda x: x["value_at_risk_usd"], reverse=True)

by_asset = []
for asset_id, asset_class, _, _ in ASSETS:
    subset = [r for r in breaks if r["asset_id_simulated"] == asset_id]
    by_asset.append({
        "data_label": "SIMULATED", "asset_id_simulated": asset_id, "asset_class": asset_class,
        "break_count": len(subset),
        "value_at_risk_usd": round(sum(r["value_at_risk_usd"] for r in subset), 2),
        "max_break_age_business_days": max([r["break_age_business_days"] for r in subset], default=0),
    })
by_asset.sort(key=lambda x: x["value_at_risk_usd"], reverse=True)

metrics = {
    "data_label": "SIMULATED", "seed": SEED, "records": len(rows), "assets": len(ASSETS), "days": DAYS,
    "breaks": len(breaks), "break_rate_pct": round(100 * len(breaks) / len(rows), 2),
    "total_value_at_risk_usd": round(total_var, 2),
    "mean_value_at_risk_per_break_usd": round(total_var / len(breaks), 2),
    "median_break_age_days": statistics.median(r["break_age_business_days"] for r in breaks),
    "breaks_aged_over_5_days": sum(r["break_age_business_days"] > 5 for r in breaks),
    "breaks_aged_over_5_days_pct": round(100 * sum(r["break_age_business_days"] > 5 for r in breaks) / len(breaks), 2),
    "stale_feed_breaks": len(stale_breaks),
    "stale_feed_share_of_breaks_pct": round(100 * len(stale_breaks) / len(breaks), 2),
    "stale_feed_value_at_risk_usd": round(stale_var, 2),
    "stale_feed_share_of_var_pct": round(100 * stale_var / total_var, 2),
    "scenario_breaks_after_stale_feed_fix": len(breaks) - len(stale_breaks),
    "scenario_break_rate_after_fix_pct": round(100 * (len(breaks) - len(stale_breaks)) / len(rows), 2),
    "scenario_value_at_risk_after_fix_usd": round(total_var - stale_var, 2),
    "top_cause_by_value": by_cause[0]["root_cause_simulated"],
    "top_asset_by_value": by_asset[0]["asset_id_simulated"],
    "top_asset_value_at_risk_usd": by_asset[0]["value_at_risk_usd"],
}

def write_csv(path, data):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0].keys())); w.writeheader(); w.writerows(data)

write_csv(OUT / "simulated_daily_reconciliation.csv", rows)
write_csv(OUT / "simulated_break_exceptions.csv", breaks)
write_csv(OUT / "simulated_breaks_by_root_cause.csv", by_cause)
write_csv(OUT / "simulated_breaks_by_asset.csv", by_asset)
(OUT / "simulated_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")

findings = f"""# Findings: On-Chain vs Off-Chain Reconciliation (SIMULATED)

> SIMULATED DATA ONLY. Fixed seed {SEED}. No real Zoniqx, custodian, blockchain or investor data was used.

## Headline finding
Across {metrics['records']:,} simulated daily asset records ({metrics['assets']} tokenised assets over {metrics['days']} days), {metrics['breaks']} records ({metrics['break_rate_pct']}%) breached both tolerances (difference above 0.05% of on-chain supply and value at risk above USD 1,000). Total simulated value at risk across break days was USD {metrics['total_value_at_risk_usd']:,.0f}, averaging USD {metrics['mean_value_at_risk_per_break_usd']:,.0f} per break.

## Root cause and ageing
Stale custodian feed was the largest controllable driver: {metrics['stale_feed_breaks']} breaks ({metrics['stale_feed_share_of_breaks_pct']}% of breaks) and USD {metrics['stale_feed_value_at_risk_usd']:,.0f} ({metrics['stale_feed_share_of_var_pct']}% of value at risk). Median break age was {metrics['median_break_age_days']} business days and {metrics['breaks_aged_over_5_days']} breaks ({metrics['breaks_aged_over_5_days_pct']}%) aged beyond 5 business days, creating regulatory reporting and investor statement risk if unresolved at period end. The highest value-at-risk asset was {metrics['top_asset_by_value']} at USD {metrics['top_asset_value_at_risk_usd']:,.0f} across its break days.

## Action scenario
Replace the batch custodian extract with a real-time or intraday custodian feed, add a heartbeat and stale-file alert before the reconciliation cut-off, and route stale-feed exceptions to an operations owner with a same-day service level. In the simulated counterfactual that removes stale-feed breaks only, breaks fall from {metrics['breaks']} to {metrics['scenario_breaks_after_stale_feed_fix']} (break rate {metrics['break_rate_pct']}% to {metrics['scenario_break_rate_after_fix_pct']}%) and value at risk falls to USD {metrics['scenario_value_at_risk_after_fix_usd']:,.0f}.

## Impact
The scenario avoids {metrics['stale_feed_breaks']} simulated breaks and USD {metrics['stale_feed_value_at_risk_usd']:,.0f} of simulated value at risk over {metrics['days']} days, before any improvement in corporate-action or settlement-timing controls. This is a scenario result on simulated data, not a forecast.

## Limitations
Simulated flows, prices, cause frequencies and ageing do not represent any live platform. Value at risk sums absolute break values across days, so the same unresolved units can be counted on multiple days; it is an exception exposure measure, not a loss estimate.

## Real fields that would replace assumptions
On-chain contract address, block number and timestamp, mint and burn transaction hashes, token supply by wallet class, custodian account and position identifiers, custodian file timestamp, settlement status, corporate-action type and effective date, price source and timestamp, exception owner, opened and closed timestamps, and approved tolerance by asset class.
"""
(BASE / "findings.md").write_text(findings)
print(json.dumps(metrics, indent=2))
print("SIMULATED outputs written to", OUT)
