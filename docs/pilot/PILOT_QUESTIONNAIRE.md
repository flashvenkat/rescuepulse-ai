# RescuePulse AI — Anonymous Post-Task Usability Questionnaire

Record answers cleanly in `docs/pilot/pilot_responses_template.csv` without storing real participant names or personal contact details.

## Section A — Participant Profile & Task Measurements
- `participant_id`: `P01` .. `P20`
- `role_group`: `rescuer` | `adopter_browser` | `pet_lover_non_adopter` | `csr_or_ngo_staff`
- `t1_rescuer_completed`: `1` (unassisted pass) | `0` (failed/abandoned)
- `t1_rescuer_seconds`: numeric seconds to publish verified campaign
- `t2_donor_completed`: `1` (unassisted pass) | `0` (failed/abandoned)
- `t2_donor_seconds`: numeric seconds from `/discover` to `/ledger` verification

## Section B — Understanding, Trust & Transparency (1 = Strongly Disagree .. 5 = Strongly Agree)
1. `q_understood_risk_guardrail` (1–5): *"I clearly understood that prolonged-stay risk highlights overlooked pets rather than rating animal worth or medical urgency."*
2. `q_privacy_trust` (1–5): *"PrivacyShield automatic phone/email redaction plus required human review increased my confidence sharing rescue stories."*
3. `q_fpx_fee_clarity` (1–5): *"Viewing the RM1.00 FPX gateway fee vs RM24.00 Net Welfare split made contribution allocation clear and transparent."*
4. `q_ledger_trust` (1–5): *"Separating Simulated/Verified Gifts from Rescuer-Reported Expenses on the Impact Ledger makes the platform more trustworthy than plain social media appeals."*
5. `q_simulated_disclosure_clear` (1–5): *"It was unmistakable at all times that this demonstration collects zero real money."*

## Section C — Willingness to Use & Optional Hypothetical Contribution (Strict Disclaimer)
6. `q_willingness_to_use` (1–5): *"If launched with verified local shelters/NGOs, I would use RescuePulse AI (to browse/support or manage rescue campaigns)."*
7. `hypothetical_tier_interest` *(Optional, categorical)*: `none` | `one_time_rm15` | `one_time_rm25` | `monthly_rm15` | `monthly_rm25` | `monthly_rm50`
   > **Analytical Guardrail:** Hypothetical stated interest in a prototype evaluation suffers from known hypothetical bias and **MUST NEVER** be multiplied directly into forecasted actual donation revenue.
8. `qualitative_friction_note` *(Optional text)*: Short anonymous note on confusing screens, wording, or accessibility barriers.
