"""
SIMULATED DATA ONLY.
Tokenised asset NAV and investor reporting accuracy monitor.
Fixed seed simulated true NAV, reported NAV, stale pricing and distributions.
No real Zoniqx, fund, pricing vendor or investor data.
"""
import csv, json, math, random, statistics
from datetime import date, timedelta
from pathlib import Path

SEED = 7
BASE = Path(__file__).resolve().parent
OUT = BASE / "outputs"
OUT.mkdir(exist_ok=True)
rng = random.Random(SEED)

# name, asset class, simulated AUM USD m, daily volatility, stale-price probability
FUNDS = [
    ("SIM-FUND-TBILL", "Tokenised treasury", 145.0, 0.0006, 0.03),
    ("SIM-FUND-TBOND", "Tokenised treasury", 98.0, 0.0014, 0.05),
    ("SIM-FUND-PC1", "Private credit", 76.0, 0.0022, 0.14),
    ("SIM-FUND-PC2", "Private credit", 54.0, 0.0028, 0.18),
    ("SIM-FUND-RE1", "Real estate", 88.0, 0.0018, 0.20),
    ("SIM-FUND-RE2", "Real estate", 41.0, 0.0024, 0.24),
    ("SIM-FUND-INFRA", "Infrastructure debt", 63.0, 0.0016, 0.12),
    ("SIM-FUND-TRADE", "Trade finance", 37.0, 0.0020, 0.10),
]
DAYS = 180
START = date(2026, 1, 1)

def pctile(values, q):
    s = sorted(values)
    idx = min(len(s) - 1, max(0, math.ceil(q * len(s)) - 1))
    return s[idx]

rows = []
fund_summaries = []
for fund_id, asset_class, aum_m, vol, stale_p in FUNDS:
    true_nav = 100.0
    prev_reported = 100.0
    prev_true = 100.0
    first_true = first_reported = first_scenario = None
    fund_rows = []
    for d in range(DAYS):
        day = START + timedelta(days=d)
        true_nav *= (1 + rng.gauss(0.00025, vol))
        is_stale = rng.random() < stale_p
        pricing_error_bps = rng.gauss(0, 6 if asset_class == "Tokenised treasury" else 11)
        fx_lag_bps = rng.gauss(0, 4)
        if is_stale:
            # Reported NAV carries yesterday's true level plus small noise.
            reported = prev_true * (1 + rng.gauss(0, 0.0004))
            stale_days = rng.randint(1, 4)
        else:
            reported = true_nav * (1 + (pricing_error_bps + fx_lag_bps) / 10000)
            stale_days = 0
        # Scenario: pricing-source hierarchy, independent check price and
        # stale flag after 1 day. Assumes 75% of stale cases corrected and
        # residual pricing error scaled to 40% (simulated scenario inputs).
        if is_stale and rng.random() < 0.75:
            scenario = true_nav * (1 + rng.gauss(0, 0.0006))
        elif is_stale:
            scenario = reported
        else:
            scenario = true_nav * (1 + 0.40 * (pricing_error_bps + fx_lag_bps) / 10000)
        drift_bps = (reported - true_nav) / true_nav * 10000
        scenario_drift_bps = (scenario - true_nav) / true_nav * 10000
        aum_usd = aum_m * 1_000_000 * true_nav / 100
        row = {
            "data_label": "SIMULATED", "date": day.isoformat(),
            "fund_id_simulated": fund_id, "asset_class": asset_class,
            "true_nav_simulated": round(true_nav, 6),
            "reported_nav_simulated": round(reported, 6),
            "scenario_nav_simulated": round(scenario, 6),
            "nav_drift_bps": round(drift_bps, 2),
            "abs_nav_drift_bps": round(abs(drift_bps), 2),
            "scenario_abs_nav_drift_bps": round(abs(scenario_drift_bps), 2),
            "is_stale_pricing": int(is_stale), "stale_days_simulated": stale_days,
            "simulated_aum_usd": round(aum_usd, 2),
            "investor_reporting_error_usd": round(abs(reported - true_nav) / true_nav * aum_usd, 2),
            "scenario_reporting_error_usd": round(abs(scenario - true_nav) / true_nav * aum_usd, 2),
            "breach_25bps": int(abs(drift_bps) > 25),
            "breach_50bps": int(abs(drift_bps) > 50),
            "scenario_breach_25bps": int(abs(scenario_drift_bps) > 25),
        }
        rows.append(row); fund_rows.append(row)
        if d == 0:
            first_true, first_reported, first_scenario = true_nav, reported, scenario
        prev_true, prev_reported = true_nav, reported
    true_ret = (true_nav / first_true - 1) * 10000
    rep_ret = (fund_rows[-1]["reported_nav_simulated"] / first_reported - 1) * 10000
    scen_ret = (fund_rows[-1]["scenario_nav_simulated"] / first_scenario - 1) * 10000
    fund_summaries.append({
        "data_label": "SIMULATED", "fund_id_simulated": fund_id, "asset_class": asset_class,
        "simulated_aum_usd_m": aum_m,
        "mean_abs_drift_bps": round(statistics.mean(r["abs_nav_drift_bps"] for r in fund_rows), 2),
        "p95_abs_drift_bps": round(pctile([r["abs_nav_drift_bps"] for r in fund_rows], 0.95), 2),
        "stale_pricing_days": sum(r["is_stale_pricing"] for r in fund_rows),
        "breach_25bps_days": sum(r["breach_25bps"] for r in fund_rows),
        "breach_50bps_days": sum(r["breach_50bps"] for r in fund_rows),
        "reported_return_distortion_bps": round(rep_ret - true_ret, 2),
        "abs_reported_return_distortion_bps": round(abs(rep_ret - true_ret), 2),
        "scenario_abs_return_distortion_bps": round(abs(scen_ret - true_ret), 2),
    })

# Simulated monthly distributions: 8 funds x 6 months.
distributions = []
for fund_id, asset_class, aum_m, vol, stale_p in FUNDS:
    for m in range(6):
        due_per_unit = rng.uniform(0.35, 0.95)
        units = aum_m * 1_000_000 / 100
        error_rate = rng.gauss(0, 0.0025) + (rng.uniform(0.003, 0.010) if rng.random() < 0.12 else 0)
        paid_per_unit = due_per_unit * (1 + error_rate)
        error_usd = abs(paid_per_unit - due_per_unit) * units
        distributions.append({
            "data_label": "SIMULATED", "fund_id_simulated": fund_id, "asset_class": asset_class,
            "distribution_month_simulated": f"2026-{m+1:02d}",
            "due_per_unit_usd": round(due_per_unit, 6),
            "paid_per_unit_usd": round(paid_per_unit, 6),
            "error_pct": round(error_rate * 100, 4),
            "absolute_error_usd": round(error_usd, 2),
            "material_error_over_0_5pct": int(abs(error_rate) > 0.005),
        })

abs_drift = [r["abs_nav_drift_bps"] for r in rows]
scen_drift = [r["scenario_abs_nav_drift_bps"] for r in rows]
metrics = {
    "data_label": "SIMULATED", "seed": SEED, "records": len(rows), "funds": len(FUNDS), "days": DAYS,
    "mean_abs_drift_bps": round(statistics.mean(abs_drift), 2),
    "median_abs_drift_bps": round(statistics.median(abs_drift), 2),
    "p95_abs_drift_bps": round(pctile(abs_drift, 0.95), 2),
    "max_abs_drift_bps": round(max(abs_drift), 2),
    "stale_days": sum(r["is_stale_pricing"] for r in rows),
    "stale_share_pct": round(100 * sum(r["is_stale_pricing"] for r in rows) / len(rows), 2),
    "breach_25bps_days": sum(r["breach_25bps"] for r in rows),
    "breach_25bps_share_pct": round(100 * sum(r["breach_25bps"] for r in rows) / len(rows), 2),
    "breach_50bps_days": sum(r["breach_50bps"] for r in rows),
    "mean_abs_drift_stale_bps": round(statistics.mean(r["abs_nav_drift_bps"] for r in rows if r["is_stale_pricing"]), 2),
    "mean_abs_drift_fresh_bps": round(statistics.mean(r["abs_nav_drift_bps"] for r in rows if not r["is_stale_pricing"]), 2),
    "total_reporting_error_usd": round(sum(r["investor_reporting_error_usd"] for r in rows), 2),
    "mean_reporting_error_per_fund_day_usd": round(statistics.mean(r["investor_reporting_error_usd"] for r in rows), 2),
    "scenario_mean_reporting_error_per_fund_day_usd": round(statistics.mean(r["scenario_reporting_error_usd"] for r in rows), 2),
    "scenario_mean_abs_drift_bps": round(statistics.mean(scen_drift), 2),
    "scenario_p95_abs_drift_bps": round(pctile(scen_drift, 0.95), 2),
    "scenario_breach_25bps_days": sum(r["scenario_breach_25bps"] for r in rows),
    "scenario_total_reporting_error_usd": round(sum(r["scenario_reporting_error_usd"] for r in rows), 2),
    "drift_reduction_pct": round(100 * (1 - statistics.mean(scen_drift) / statistics.mean(abs_drift)), 2),
    "breach_reduction_pct": round(100 * (1 - sum(r["scenario_breach_25bps"] for r in rows) / sum(r["breach_25bps"] for r in rows)), 2),
    "mean_abs_return_distortion_bps": round(statistics.mean(f["abs_reported_return_distortion_bps"] for f in fund_summaries), 2),
    "scenario_mean_abs_return_distortion_bps": round(statistics.mean(f["scenario_abs_return_distortion_bps"] for f in fund_summaries), 2),
    "distribution_events": len(distributions),
    "material_distribution_errors": sum(d["material_error_over_0_5pct"] for d in distributions),
    "distribution_error_usd": round(sum(d["absolute_error_usd"] for d in distributions), 2),
    "worst_fund_by_p95": max(fund_summaries, key=lambda x: x["p95_abs_drift_bps"])["fund_id_simulated"],
    "worst_fund_p95_bps": max(f["p95_abs_drift_bps"] for f in fund_summaries),
}

def write_csv(path, data):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0].keys())); w.writeheader(); w.writerows(data)

write_csv(OUT / "simulated_daily_nav_monitor.csv", rows)
write_csv(OUT / "simulated_fund_summary.csv", fund_summaries)
write_csv(OUT / "simulated_distribution_errors.csv", distributions)
(OUT / "simulated_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")

findings = f"""# Findings: Tokenised Asset NAV and Investor Reporting Monitor (SIMULATED)

> SIMULATED DATA ONLY. Fixed seed {SEED}. No real Zoniqx, fund, pricing vendor or investor data was used.

## Headline finding
Across {metrics['records']:,} simulated fund-days ({metrics['funds']} tokenised funds over {metrics['days']} days), mean absolute NAV drift was {metrics['mean_abs_drift_bps']} bps and the 95th percentile was {metrics['p95_abs_drift_bps']} bps. {metrics['breach_25bps_days']} fund-days ({metrics['breach_25bps_share_pct']}%) breached a 25 bps reporting tolerance and {metrics['breach_50bps_days']} breached 50 bps. Mean absolute investor reporting error was USD {metrics['mean_reporting_error_per_fund_day_usd']:,.0f} per fund-day on simulated AUM (USD {metrics['total_reporting_error_usd']:,.0f} summed across fund-days).

## Driver
Stale pricing occurred on {metrics['stale_days']} fund-days ({metrics['stale_share_pct']}%). Mean absolute drift on stale days was {metrics['mean_abs_drift_stale_bps']} bps versus {metrics['mean_abs_drift_fresh_bps']} bps on fresh-pricing days. The weakest simulated fund by 95th percentile drift was {metrics['worst_fund_by_p95']} at {metrics['worst_fund_p95_bps']} bps. Separately, {metrics['material_distribution_errors']} of {metrics['distribution_events']} simulated monthly distributions had an error above 0.5%, totalling USD {metrics['distribution_error_usd']:,.0f} in absolute distribution error. Mean absolute reported-return distortion over the period was {metrics['mean_abs_return_distortion_bps']} bps per fund.

## Action scenario
Apply a documented pricing-source hierarchy (primary market or administrator price, then independent valuation, then model price with approval), flag any price older than 1 day before NAV release, require a second-person check above 25 bps movement, and reconcile distributions to record-date holdings before payment. The simulated scenario assumes 75% of stale cases are corrected and residual pricing error falls to 40% of its prior level.

## Impact
Under that simulated scenario, mean absolute drift falls from {metrics['mean_abs_drift_bps']} bps to {metrics['scenario_mean_abs_drift_bps']} bps ({metrics['drift_reduction_pct']}% lower), 25 bps breaches fall from {metrics['breach_25bps_days']} to {metrics['scenario_breach_25bps_days']} ({metrics['breach_reduction_pct']}% fewer), mean reporting error per fund-day falls to USD {metrics['scenario_mean_reporting_error_per_fund_day_usd']:,.0f}, and mean absolute return distortion falls to {metrics['scenario_mean_abs_return_distortion_bps']} bps.

## Limitations
True NAV is unobservable in live illiquid assets, so the simulated true NAV is a modelling device. Scenario correction rates are assumptions, not measured vendor performance. Summed reporting error across days is an exposure measure, not investor loss.

## Real fields that would replace assumptions
Fund and share-class identifiers, NAV date and cut-off, administrator NAV, underlying holding identifiers and quantities, price source hierarchy rank, price timestamp and age, FX rate and timestamp, valuation committee overrides, units in issue, record-date holdings, distribution rate, payment file totals, restatement flag and investor statement version.
"""
(BASE / "findings.md").write_text(findings)
print(json.dumps(metrics, indent=2))
print("SIMULATED outputs written to", OUT)
