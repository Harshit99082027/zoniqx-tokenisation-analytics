# KYC/AML Onboarding Funnel and Compliance Exception Tracker for Tokenised Offerings (SIMULATED)

> SIMULATED DATA ONLY. Fixed seed 23. No real Zoniqx, investor, identity document or screening data was used.

## Question
Where do investors drop out of KYC/AML onboarding for tokenised offerings, which document and source-of-funds exceptions drive the loss, how large is the manual compliance queue, and what pre-checks lift conversion without weakening AML controls?

## Simulated data
- 6,000 simulated applicants across retail, HNI and institutional segments, three channels and three risk bands.
- Funnel steps: signup, identity document, address proof, liveness check, source of funds, AML screening, accreditation check, approved.
- Simulated fields: furthest step reached, failed step, exception reason, outcome, resubmissions, manual review flag and turnaround days.
- Every output row carries `data_label = SIMULATED`.

## Method
- Python standard library only, fixed seed 23, script `kyc_aml_funnel_tracker.py`.
- Conditional pass probabilities vary by segment and risk band; some document and source-of-funds failures resubmit and recover, the rest drop or stay as compliance exceptions.
- Scenario is a deterministic expected-value model: document pre-checks prevent 45% of terminal document drops, a source-of-funds checklist prevents 30% of terminal source-of-funds drops, and recovered applicants convert at the observed downstream approval rate.

## Finding (simulated)
- 4,251 of 6,000 simulated applicants were approved, a 70.85% signup-to-approved conversion. Median turnaround for approved applicants was 5.08 days, 90th percentile 6.87 days.
- Source of funds was the largest single-step drop at 456 applicants; terminal identity and address document drops totalled 712.
- The most common exception reason was blurry or cropped document image (211 applicants). 719 applicants needed at least one resubmission.
- 1,358 applicants (22.63%) needed manual review and 212 remained as open AML compliance exceptions.

## Action recommended
Add in-flow document quality pre-checks (blur, crop, expiry and name-match warnings before submission), a source-of-funds checklist tailored by segment and funding source including crypto wallet evidence, and risk-based routing so low-risk applicants are not queued behind enhanced due diligence cases. AML exceptions stay in compliance review; the scenario does not assume them away.

## Impact (simulated scenario)
About 388 additional approvals per 6,000 signups, lifting conversion from 70.85% to 77.32% (plus 6.47 percentage points), with illustrative median turnaround falling from 5.08 days to 4.69 days (7.62% lower) by avoiding resubmission cycles.

## Limitations
Pass rates, recovery rates and turnaround times are simulated assumptions, not observed platform data. The scenario is an expected-value model, so recovered applicants are fractional before rounding. It does not estimate fraud, sanctions or regulatory risk reduction.

## Real fields that would replace assumptions
Applicant and offering identifiers, segment, jurisdiction, channel, timestamp per funnel step, document type and verification vendor result codes, rejection reason codes, resubmission count, source-of-funds evidence type, wallet screening result, sanctions, PEP and adverse-media match scores, enhanced due diligence status, accreditation evidence, reviewer identifier, queue entry and exit timestamps, and final approval or rejection decision.

## Outputs (all simulated)
- `outputs/simulated_applicant_funnel.csv`
- `outputs/simulated_funnel_summary.csv`
- `outputs/simulated_exception_reasons.csv`
- `outputs/simulated_segment_summary.csv`
- `outputs/simulated_metrics.json`
- `findings.md`

## Run
```bash
python3 kyc_aml_funnel_tracker.py
```
