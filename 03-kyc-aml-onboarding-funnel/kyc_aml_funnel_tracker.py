"""
SIMULATED DATA ONLY.
KYC/AML onboarding funnel and compliance exception tracker for tokenised
offerings. Fixed seed simulated applicants. No real Zoniqx, investor,
identity document or screening data.
"""
import csv, json, random, statistics
from collections import Counter
from pathlib import Path

SEED = 23
BASE = Path(__file__).resolve().parent
OUT = BASE / "outputs"
OUT.mkdir(exist_ok=True)
rng = random.Random(SEED)
N = 6000

STEPS = ["signup", "identity_document", "address_proof", "liveness_check",
         "source_of_funds", "aml_screening", "accreditation_check", "approved"]
DOC_REASONS = ["blurry_or_cropped_image", "expired_document", "name_mismatch",
               "unsupported_document_type", "address_older_than_90_days"]
SOF_REASONS = ["missing_bank_statement", "income_proof_incomplete",
               "third_party_funding_unexplained", "crypto_wallet_source_unverified"]

def weighted(choices):
    r, acc = rng.random(), 0.0
    for label, p in choices:
        acc += p
        if r <= acc:
            return label
    return choices[-1][0]

applicants = []
for i in range(1, N + 1):
    segment = weighted([("retail", 0.68), ("hni", 0.24), ("institutional", 0.08)])
    channel = weighted([("direct_web", 0.46), ("partner_referral", 0.31), ("mobile_app", 0.23)])
    risk = weighted([("low", 0.62), ("medium", 0.28), ("high", 0.10)])
    # Conditional pass probabilities by step (simulated assumptions).
    risk_drag = {"low": 0.0, "medium": 0.035, "high": 0.10}[risk]
    seg_boost = {"retail": 0.0, "hni": 0.025, "institutional": -0.015}[segment]
    pass_p = {
        "signup": 0.985,
        "identity_document": 0.875 + seg_boost,
        "address_proof": 0.905 + seg_boost,
        "liveness_check": 0.945,
        "source_of_funds": 0.885 + seg_boost - risk_drag,
        "aml_screening": 0.972 - risk_drag * 1.4,
        "accreditation_check": 0.955 if segment != "retail" else 0.985,
    }
    reached = ["signup"]
    failed_step, reason = "", ""
    resubmissions = 0
    tat_days = rng.uniform(0.05, 0.4)
    outcome = "approved"
    for step in STEPS[1:-1]:
        reached.append(step)
        tat_days += {"identity_document": rng.uniform(0.2, 1.2), "address_proof": rng.uniform(0.2, 1.0),
                     "liveness_check": rng.uniform(0.05, 0.5), "source_of_funds": rng.uniform(0.5, 2.6),
                     "aml_screening": rng.uniform(0.2, 1.8 if risk == "high" else 0.9),
                     "accreditation_check": rng.uniform(0.3, 1.6)}[step]
        if rng.random() > pass_p[step]:
            # Some failures resubmit and recover; the rest drop or are rejected.
            recover_p = 0.42 if step in ("identity_document", "address_proof") else 0.28 if step == "source_of_funds" else 0.10
            if rng.random() < recover_p:
                resubmissions += 1
                tat_days += rng.uniform(1.2, 3.4)
                continue
            failed_step = step
            if step in ("identity_document", "address_proof"):
                reason = weighted([(DOC_REASONS[0], 0.34), (DOC_REASONS[1], 0.18), (DOC_REASONS[2], 0.17),
                                   (DOC_REASONS[3], 0.13), (DOC_REASONS[4], 0.18)])
                outcome = "dropped_after_document_rejection"
            elif step == "source_of_funds":
                reason = weighted([(SOF_REASONS[0], 0.36), (SOF_REASONS[1], 0.29),
                                   (SOF_REASONS[2], 0.19), (SOF_REASONS[3], 0.16)])
                outcome = "dropped_after_sof_query"
            elif step == "aml_screening":
                reason = weighted([("sanctions_or_pep_match_review", 0.22), ("adverse_media_review", 0.31),
                                   ("high_risk_jurisdiction_edd", 0.47)])
                outcome = "compliance_exception_open"
            elif step == "liveness_check":
                reason = weighted([("liveness_poor_lighting", 0.42), ("liveness_face_mismatch", 0.33),
                                   ("liveness_session_timeout", 0.25)])
                outcome = "dropped"
            else:
                reason = step + "_not_completed"
                outcome = "dropped"
            break
    else:
        reached.append("approved")
    manual_review = int(risk == "high" or failed_step == "aml_screening" or resubmissions > 0)
    applicants.append({
        "data_label": "SIMULATED", "applicant_id_simulated": f"SIM-APP-{i:05d}",
        "segment": segment, "channel": channel, "risk_band_simulated": risk,
        "furthest_step_reached": reached[-1], "steps_reached": len(reached),
        "failed_step": failed_step, "exception_reason_simulated": reason,
        "outcome": outcome, "resubmissions": resubmissions,
        "manual_review_required": manual_review,
        "turnaround_days_simulated": round(tat_days, 2),
    })

approved = [a for a in applicants if a["outcome"] == "approved"]
funnel = []
prev_count = N
for idx, step in enumerate(STEPS):
    count = sum(a["steps_reached"] > idx for a in applicants) if step != "approved" else len(approved)
    # steps_reached includes signup as first; approved appended only on success.
    if step == "signup":
        count = N
    funnel.append({
        "data_label": "SIMULATED", "funnel_step": step, "applicants_reaching_step": count,
        "share_of_signups_pct": round(100 * count / N, 2),
        "step_conversion_from_previous_pct": round(100 * count / prev_count, 2) if idx else 100.0,
        "drop_attributed_to_previous_step": (prev_count - count) if idx else 0,
    })
    prev_count = count

reason_counts = Counter(a["exception_reason_simulated"] for a in applicants if a["exception_reason_simulated"])
failed_counts = Counter(a["failed_step"] for a in applicants if a["failed_step"])
exceptions = [{
    "data_label": "SIMULATED", "exception_reason_simulated": reason, "applicant_count": count,
    "share_of_exceptions_pct": round(100 * count / sum(reason_counts.values()), 2),
} for reason, count in reason_counts.most_common()]

segment_rows = []
for segment in ["retail", "hni", "institutional"]:
    subset = [a for a in applicants if a["segment"] == segment]
    seg_approved = [a for a in subset if a["outcome"] == "approved"]
    segment_rows.append({
        "data_label": "SIMULATED", "segment": segment, "applicants": len(subset),
        "approved": len(seg_approved),
        "conversion_pct": round(100 * len(seg_approved) / len(subset), 2),
        "median_turnaround_days_approved": round(statistics.median(a["turnaround_days_simulated"] for a in seg_approved), 2),
        "manual_review_share_pct": round(100 * sum(a["manual_review_required"] for a in subset) / len(subset), 2),
    })

# Scenario (deterministic expected-value model on simulated counts):
# document quality pre-checks prevent 45% of identity/address terminal drops;
# source-of-funds checklist prevents 30% of terminal SoF drops. Recovered
# applicants still face downstream pass rates approximated by observed
# approval rate among applicants who reached source_of_funds.
doc_drops = failed_counts.get("identity_document", 0) + failed_counts.get("address_proof", 0)
sof_drops = failed_counts.get("source_of_funds", 0)
reached_sof = next(f["applicants_reaching_step"] for f in funnel if f["funnel_step"] == "source_of_funds")
downstream_approval_rate = len(approved) / reached_sof
recovered_doc = doc_drops * 0.45
recovered_sof = sof_drops * 0.30
additional_approvals = (recovered_doc + recovered_sof) * downstream_approval_rate
scenario_approved = len(approved) + additional_approvals
# Turnaround: pre-check avoids one resubmission cycle (simulated mean 2.3 days)
# for recovered applicants and for 45% of observed resubmitters.
resubmitters = sum(a["resubmissions"] > 0 for a in applicants)
tat_saved_applicant_days = (recovered_doc + recovered_sof) * 2.3 + resubmitters * 0.45 * 2.3
median_tat_approved = statistics.median(a["turnaround_days_simulated"] for a in approved)
# Illustrative median effect: saved days spread over scenario approvals.
scenario_median_tat = max(0.5, median_tat_approved - tat_saved_applicant_days / scenario_approved)

metrics = {
    "data_label": "SIMULATED", "seed": SEED, "applicants": N,
    "approved": len(approved), "conversion_pct": round(100 * len(approved) / N, 2),
    "median_turnaround_days_approved": round(median_tat_approved, 2),
    "p90_turnaround_days_approved": round(sorted(a["turnaround_days_simulated"] for a in approved)[int(0.9 * len(approved)) - 1], 2),
    "manual_review_applicants": sum(a["manual_review_required"] for a in applicants),
    "manual_review_share_pct": round(100 * sum(a["manual_review_required"] for a in applicants) / N, 2),
    "aml_exceptions_open": sum(a["outcome"] == "compliance_exception_open" for a in applicants),
    "document_terminal_drops": doc_drops,
    "sof_terminal_drops": sof_drops,
    "largest_drop_step": STEPS[max(range(1, len(funnel)), key=lambda i: funnel[i]["drop_attributed_to_previous_step"]) - 1],
    "largest_drop_count": max(f["drop_attributed_to_previous_step"] for f in funnel[1:]),
    "top_exception_reason": exceptions[0]["exception_reason_simulated"],
    "top_exception_count": exceptions[0]["applicant_count"],
    "resubmitters": resubmitters,
    "scenario_additional_approvals": round(additional_approvals),
    "scenario_approved": round(scenario_approved),
    "scenario_conversion_pct": round(100 * scenario_approved / N, 2),
    "scenario_conversion_gain_pp": round(100 * scenario_approved / N - 100 * len(approved) / N, 2),
    "scenario_median_turnaround_days": round(scenario_median_tat, 2),
    "scenario_tat_reduction_pct": round(100 * (1 - scenario_median_tat / median_tat_approved), 2),
}

def write_csv(path, data):
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0].keys())); w.writeheader(); w.writerows(data)

write_csv(OUT / "simulated_applicant_funnel.csv", applicants)
write_csv(OUT / "simulated_funnel_summary.csv", funnel)
write_csv(OUT / "simulated_exception_reasons.csv", exceptions)
write_csv(OUT / "simulated_segment_summary.csv", segment_rows)
(OUT / "simulated_metrics.json").write_text(json.dumps(metrics, indent=2) + "\n")

funnel_lines = "\n".join(
    f"- {f['funnel_step']}: {f['applicants_reaching_step']:,} ({f['share_of_signups_pct']}% of signups)"
    for f in funnel)
findings = f"""# Findings: KYC/AML Onboarding Funnel for Tokenised Offerings (SIMULATED)

> SIMULATED DATA ONLY. Fixed seed {SEED}. No real Zoniqx, investor, identity document or screening data was used.

## Headline finding
Of {metrics['applicants']:,} simulated applicants, {metrics['approved']:,} were approved, a {metrics['conversion_pct']}% signup-to-approved conversion. Median turnaround for approved applicants was {metrics['median_turnaround_days_approved']} days and the 90th percentile was {metrics['p90_turnaround_days_approved']} days. {metrics['manual_review_applicants']:,} applicants ({metrics['manual_review_share_pct']}%) needed manual review and {metrics['aml_exceptions_open']} remained as open AML compliance exceptions in the simulation.

## Funnel
{funnel_lines}

The largest single-step drop was at {metrics['largest_drop_step']} ({metrics['largest_drop_count']:,} applicants). Terminal document drops at identity and address steps totalled {metrics['document_terminal_drops']:,}; terminal source-of-funds drops totalled {metrics['sof_terminal_drops']:,}. The most common exception reason was {metrics['top_exception_reason']} ({metrics['top_exception_count']:,} applicants). {metrics['resubmitters']:,} applicants needed at least one resubmission.

## Action scenario
Add in-flow document quality pre-checks (blur, crop, expiry and name-match warnings before submission), a source-of-funds checklist tailored by segment and funding source, and risk-based routing so low-risk applicants are not queued behind enhanced due diligence cases. The simulated scenario assumes pre-checks prevent 45% of terminal document drops and the checklist prevents 30% of terminal source-of-funds drops, with recovered applicants then converting at the observed downstream approval rate.

## Impact
The scenario adds about {metrics['scenario_additional_approvals']:,} approvals per {metrics['applicants']:,} signups, lifting conversion from {metrics['conversion_pct']}% to {metrics['scenario_conversion_pct']}% (+{metrics['scenario_conversion_gain_pp']} percentage points), and cuts illustrative median turnaround from {metrics['median_turnaround_days_approved']} days to {metrics['scenario_median_turnaround_days']} days ({metrics['scenario_tat_reduction_pct']}% lower) by avoiding resubmission cycles. AML exceptions are not assumed away; they stay in compliance review.

## Limitations
Pass rates, recovery rates and turnaround times are simulated assumptions, not observed platform data. The scenario is an expected-value model, so recovered applicants are fractional before rounding. It does not estimate fraud, sanctions or regulatory risk reduction.

## Real fields that would replace assumptions
Applicant and offering identifiers, segment, jurisdiction, channel, timestamp per funnel step, document type and verification vendor result codes, rejection reason codes, resubmission count, source-of-funds evidence type, wallet screening result, sanctions, PEP and adverse-media match scores, enhanced due diligence status, accreditation evidence, reviewer identifier, queue entry and exit timestamps, and final approval or rejection decision.
"""
(BASE / "findings.md").write_text(findings)
print(json.dumps(metrics, indent=2))
print("SIMULATED outputs written to", OUT)
