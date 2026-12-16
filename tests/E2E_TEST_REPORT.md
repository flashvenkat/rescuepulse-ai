# Playwright End-to-End Test Report

> **Harness:** `scripts/04_e2e_playwright_and_screenshots.py` launching fresh Uvicorn + Temp SQLite on `http://127.0.0.1:8011` with headless Chromium (`1280x840` desktop & `390x844` mobile).  
> **Machine Output:** [`tests/e2e_report.json`](e2e_report.json)

## 1. All 12 Verified End-to-End User Journeys (`12/12 PASSED`)

1. **Landing Page:** Renders hero, `DEMO MODE ACTIVE` disclosure banner, empirical stats, and local `pet-media` portraits (`desktop_home.png`, `1157.5 ms` full wait).
2. **Discovery & Filters:** Lists seeded rescue campaigns cleanly (`discovery_page.png`, `1004.7 ms`).
3. **Individual Animal Profile (`/pets/pet_demo_tuah`):** Displays calibrated badge, contributing drivers, and milestones (`pet_profile.png`, `1000.6 ms`).
4. **Adopt or Sponsor + Inquiry Submission (`/adopt-or-sponsor/pet_demo_tuah`):** Submits demo adoption inquiry (`adopt_or_sponsor.png`, confirmation notice verified).
5. **RescueRisk AI Fresh Input + Dual ONNX Verification (`/risk-ai`):** Uploads `test_dark_blurry_pet.jpg`, evaluates fresh risk, observes **both**:
   - **Server Runtime (`ONNX Runtime CPU`, 75 features + perturbation explanations):** `20.886 ms`, `Prob = 0.4926`
   - **Browser Edge Runtime (`ONNX Runtime Web (CatBoost ONNX)` WASM):** `Cold: 578.3 ms · Warm: 11.1 ms · Prob = 0.4841`
   - Missing-data & dark/blurry photo warnings rendered (`adoption_risk_assessment.png`).
6. **Simulated Checkout & Duplicate Rejection (`/sponsor/checkout`):** Signs in as Demo Supporter, executes RM25 ToyyibPay FPX (`RM24.00 net`), triggers duplicate `Idempotency-Key` click -> observes live **`409 Conflict`** rejection (`virtual_sponsorship_checkout.png`).
7. **Supporter Dashboard (`/supporter`):** Renders simulated receipts cleanly (`supporter_dashboard.png`, `999.3 ms`).
8. **Ledger, Model Transparency, Cost Calculator, Privacy Pages:** All render real charts/tables cleanly (`impact_ledger.png`, `model_transparency.png`, `cost_calculator.png`, `privacy_security.png`).
9. **Campaign Builder + PrivacyShield + PawStudio + Publish (`/builder`):** Signs in as Rescuer, redacts `012-345 6789` / `rescue@mail.com`, analyzes `pet_tuah.png` on HTML5 Canvas, generates EN/BM draft, checks human review checkbox, and publishes -> navigates to `/pets/pet_*` showing `[REDACTED_PHONE_MY]` (`campaign_builder_pawstudio.png`).
10. **Rescuer Dashboard & Admin RBAC Review Queue (`/rescuer`):** Signs in as Admin Reviewer, inspects queue & audit log (`rescuer_dashboard.png`, `998.9 ms`).
11. **Sponsor CSR Dashboard (`/sponsor-portal`):** Verifies budget pools (`sponsor_dashboard.png`, `1002.6 ms`).
12. **Mobile Responsive Layout (`390x844`):** Opens accessible hamburger drawer and confirms mobile layout (`mobile_discovery.png`).

## 2. Browser Console & Network Findings
- **Fatal JS / Uncaught Exceptions (`pageerror`):** `0`
- **Observed Console Messages (2 non-bug entries):**
  1. `ONNX Runtime Web` info warning (`VerifyOutputSizes: Expected shape {-1} vs actual {1,1}` — CatBoost regressor output scalar tensor info message during WASM execution).
  2. Intentional `HTTP 409 (Conflict)` logged by Chromium when testing duplicate `Idempotency-Key` checkout protection cleanly.
