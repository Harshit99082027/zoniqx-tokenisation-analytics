# Findings: KYC/AML Onboarding Funnel for Tokenised Offerings (SIMULATED)

> SIMULATED DATA ONLY. Fixed seed 23. No real Zoniqx, investor, identity document or screening data was used.

## Headline finding
Of 6,000 simulated applicants, 4,251 were approved, a 70.85% signup-to-approved conversion. Median turnaround for approved applicants was 5.08 days and the 90th percentile was 6.87 days. 1,358 applicants (22.63%) needed manual review and 212 remained as open AML compliance exceptions in the simulation.

## Funnel
- signup: 6,000 (100.0% of signups)
- identity_document: 6,000 (100.0% of signups)
- address_proof: 5,586 (93.1% of signups)
- liveness_check: 5,288 (88.13% of signups)
- source_of_funds: 5,009 (83.48% of signups)
- aml_screening: 4,553 (75.88% of signups)
- accreditation_check: 4,341 (72.35% of signups)
- approved: 4,251 (70.85% of signups)

The largest single-step drop was at source_of_funds (456 applicants). Terminal document drops at identity and address steps totalled 712; terminal source-of-funds drops totalled 456. The most common exception reason was blurry_or_cropped_image (211 applicants). 719 applicants needed at least one resubmission.

## Action scenario
Add in-flow document quality pre-checks (blur, crop, expiry and name-match warnings before submission), a source-of-funds checklist tailored by segment and funding source, and risk-based routing so low-risk applicants are not queued behind enhanced due diligence cases. The simulated scenario assumes pre-checks prevent 45% of terminal document drops and the checklist prevents 30% of terminal source-of-funds drops, with recovered applicants then converting at the observed downstream approval rate.

## Impact
The scenario adds about 388 approvals per 6,000 signups, lifting conversion from 70.85% to 77.32% (+6.47 percentage points), and cuts illustrative median turnaround from 5.08 days to 4.69 days (7.62% lower) by avoiding resubmission cycles. AML exceptions are not assumed away; they stay in compliance review.

## Limitations
Pass rates, recovery rates and turnaround times are simulated assumptions, not observed platform data. The scenario is an expected-value model, so recovered applicants are fractional before rounding. It does not estimate fraud, sanctions or regulatory risk reduction.

## Real fields that would replace assumptions
Applicant and offering identifiers, segment, jurisdiction, channel, timestamp per funnel step, document type and verification vendor result codes, rejection reason codes, resubmission count, source-of-funds evidence type, wallet screening result, sanctions, PEP and adverse-media match scores, enhanced due diligence status, accreditation evidence, reviewer identifier, queue entry and exit timestamps, and final approval or rejection decision.
