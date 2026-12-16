# RescuePulse AI — Fundraising Validation & Ethical Field-Test Protocol

> **License:** **CC BY 4.0**  
> **Strict Truthfulness Statement:** The historical PetFinder.my Adoption Prediction dataset (`14,993` train listings, `3,972` test listings) contains **zero donation transactions, zero donor behavioral logs, and zero sponsor conversion records**. Accordingly, no real-world conversion rate or human trial metric is claimed or fabricated below. Instead, this document specifies our validated incentive design, ethical human-testing protocol (ready for IRB/shelter execution), and clearly labeled synthetic usability scenarios.

---

## 1. Stakeholder Value Propositions

| Stakeholder | Core Friction Identified from Audit & Domain Context | RescuePulse AI Solution & Incentive |
| --- | --- | --- |
| **Donors / Supporters** ("Want to help, cannot adopt") | Many urban Malaysians (especially apartment renters) cannot adopt a medium/mixed-breed dog (`27.99%` remain unadopted `>100d`, `AdoptionSpeed == 4`), leaving zero actionable way to support that specific animal beyond generic charity links. | **Adopt or Sponsor** lets non-adopters become transparent **Virtual Fosters** starting at **RM15/RM25/RM50**, showing FPX fee retention (`RM1.00` flat on ToyyibPay vs `3% + RM1.00` card) and specific itemized care milestones (vaccines, spay, kibble) on an auditable **Impact Ledger**. |
| **Individual Rescuers & Small Shelters** (`67.61%` single-listing rescuers) | Lack copywriting time, photo feedback, or PII hygiene awareness (`PrivacyShield` catches phone numbers/emails before accidental public leakage). Paid SaaS/LLM fundraising tools eat into small donations. | **Smart Campaign Builder + RescueRisk AI** offers zero-cost bilingual (`EN/BM`) structured campaign drafts, missing-data prompts (vaccination/sterilization warnings), and browser Canvas photo QA (`PawStudio`) in under 3 minutes, requiring human confirmation before publishing. |
| **CSR / Pet-Brand Sponsors** | Hesitate to grant unrestricted cash due to budget overrun risk or unverified duplicate listings. | **Sponsor Dashboard** enforces server-side budget caps (per-campaign match cap & total pool cap), pairs sponsor funds with verified community actions/campaigns, and flags duplicate photo hashes or rescuer anomalies to a human Admin Review Queue (`manual_review_queue`). |

---

## 2. Production Payment, Allocation & Transparency Flows (vs Local Demo)

- **Local Demonstration Adapter (`backend/app/payments.py`):** Simulates Malaysian FPX (`toyyibpay_fpx_sim`: `RM1.00` flat; `billplz_fpx_sim`: `RM1.25`) and Card (`stripe_card_sim`: `3.0% + RM1.00`) strictly locally, enforcing mandatory `Idempotency-Key` headers (rejecting replay with `409 Conflict`) and recording `is_simulated = 1` on every receipt.
- **Planned Production Settlement Flow (Not Active):** In authorized production deployment with registered Malaysian animal welfare NGOs, funds would route directly via ToyyibPay/Billplz split-settlement or verified charity bank accounts after manual KYC verification of shelter registration / veterinary clinic receipts. RescuePulse AI would maintain an immutable audit log distinguishing:
  1. `Verified Gateway Receipts` (webhook-signed settlement, never auto-trusted from browser client),
  2. `Rescuer-Reported Expenses` (milestone receipts uploaded by rescuers), and
  3. `Admin-Verified Disbursements`.
- **Ethical Allocation Guardrail:** Predictions from **RescueRisk AI** (`Calibrated CatBoost + Isotonic`, `ECE = 0.00868`, `ROC-AUC = 0.74614`) help prioritize outreach and care storytelling—they **never** auto-hide lower-risk animals or assert that long-stay risk measures veterinary severity or intrinsic worth.

---

## 3. Unexecuted Ethical User-Testing Protocol (Ready for Live Pilot)

Because zero live shelter users were recruited prior to submission, **all metrics below are an unexecuted study plan** (`n = 0` observed human participants to date):

1. **Inclusion & Consent:** Recruit `15–20` consenting adult participants (`5–8` Malaysian independent rescuers/shelter coordinators, `10–12` potential pet lovers/renters) via written digital consent clarifying non-binding simulation status (no real RM collected).
2. **Privacy Protection:** Sessions use throwaway local demo accounts; no personal phone numbers or bank details entered during testing are retained (`PrivacyShield` tests use synthetic placeholder numbers).
3. **Rescuer Task (`T1`):** Enter a fresh rescue pet's details, run RescueRisk AI, inspect PawStudio sharpness feedback, confirm PrivacyShield redaction, and publish a campaign (`Target: >=85% completion, <4 minutes median time`).
4. **Supporter Task (`T2`):** Filter Discovery for senior/adult pets, open Adopt or Sponsor, simulate RM25 Virtual Foster checkout, verify Net Welfare Allocation (`RM24.00` after `RM1.00` FPX fee) in Impact Ledger (`Target: >=90% comprehension of simulated fee split & non-binding nature`).
5. **Post-Task Instrument (5-point Likert, Never Treated as Revenue Proof):** Measure perceived clarity, trust in Impact Ledger separation (`Simulated vs Verified`), and willingness to share with peers. Explicitly prohibit multiplying stated willingness-to-give (`%`) directly into projected donation revenue.

---

## 4. Clearly Labeled Synthetic Usability Walkthrough Scenarios (Internal QA Only)

The following scenarios are **synthetic QA personas** verified end-to-end against the local SQLite database and React UI—**not** real donor outcomes:

- **Synthetic Scenario S1 (Overworked Solo Rescuer — Klang Valley):** Inputs a `24m` mixed-breed dog with `"012-345 6789"` accidentally pasted in the rescue note and a dark/blurry smartphone photo. System redacts phone to `[REDACTED_PHONE_MY]`, flags low Laplacian sharpness + brightness, surfaces missing vaccination impact, and blocks publishing until `human_reviewed = true` is checked.
- **Synthetic Scenario S2 (Cat-Lover Apartment Renter — Supporter):** Browses Discovery -> filters for Penang/Selangor High-Priority animals (`Kopi`, `72m`, calibrated risk `67.4%`), selects **Virtual Foster RM25/mo** via ToyyibPay FPX (`RM1.00` modeled fee -> `RM24.00` net care pool), tests duplicate click rejection (`409 Conflict`), and verifies ledger progress update.
- **Synthetic Scenario S3 (Budget-Capped Corporate Sponsor):** Creates an `RM500` regional match pool (`max RM50 per campaign`), triggers a simulated match allocation on `cmp_tuah`, attempts an `RM600` excess commitment which server-side validation blocks (`400 Bad Request`), and exports the CSV impact statement.
