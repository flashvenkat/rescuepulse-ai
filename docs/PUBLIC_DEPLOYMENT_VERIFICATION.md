# Public Deployment Verification Report — RescuePulse AI V3

**Live Public HTTPS URL:** https://rescuepulse-ai.onrender.com  
**Hosting Provider:** Render Free Web Service (`$0/month`, Docker Runtime)  
**Render Service Dashboard:** `https://dashboard.render.com/web/srv-dch5au2vcj2c739v4srg`  
**Render Blueprint:** `https://dashboard.render.com/blueprint/exs-dch5amdg1s2s73bcusc0` (`deployment/render.yaml`)  
**GitHub Source:** https://github.com/flashvenkat/rescuepulse-ai (`main`, deployed commit `1d5c831`, deploy `dep-dch5auqvcj2c739v4uk0`, build `1m 49s`)  
**Verification Date:** 2026-12-16

---

## 1. Hosting Selection Summary
- **Hugging Face Docker Spaces (`mepokemon/rescuepulse-ai`):** Stopped cleanly after `api.create_repo` returned **`402 Payment Required`** (Docker/Gradio Spaces require HF PRO; no paid upgrade initiated).
- **Render Free Web Service (`rescuepulse-ai`):** Deployed cleanly on `$0/mo` `Free` tier (`512 MB` RAM, `<1 CPU`, auto-spins down after 15 min idle with ~30–60s cold-start recovery; ephemeral `/tmp/rescuepulse_demo.db` re-seeds showcase demo data on cold start).

---

## 2. Live HTTPS API & Security Checks (`tests/public_deployment_e2e_report.json`)

- **`GET https://rescuepulse-ai.onrender.com/api/v1/health`:** HTTP `200` (`378.3 ms`), `{"status": "ok", "app": "RescuePulse AI", "demo_mode": true, "allow_real_payments": false, "ml_loaded": true}`.
- **Security Headers:** `x-content-type-options: nosniff`, `x-frame-options: DENY`, `Content-Security-Policy` enabled; `AUTH_SECRET_KEY` auto-generated securely via Render Blueprint (`never exposed`).
- **`GET /api/v1/pets`:** Showcase demo profiles active (`6` core seeded pets + live test campaign items).
- **`POST /api/v1/ml/assess-risk` Invalid Input (`age_months=-5, species=99`):** Safely rejected with **`HTTP 422`** (never 500).

---

## 3. Live Playwright Chromium E2E Results (`7 / 7 Passed`, `0` Failed)

1. **Landing Page (`/`):** Loaded over HTTPS (`4,533.0 ms`), visible `DEMO MODE ACTIVE` banner, `0` broken images ([live_render_home.png](../screenshots/live_render_home.png)).
2. **Discovery (`/discover`):** Rendered live showcase animals (`1,077.0 ms`).
3. **Fresh ML Inference & Parity (`/risk-ai`):** Uploaded `test_dark_blurry_pet.jpg`, Server CPU `33.285 ms` (`0.6659`), Browser Pure-JS `Cold: 170.2 ms · Warm: 0.3 ms` (`0.6659`), **`Server/Browser Delta: 0.0000`** ([live_render_risk_ai.png](../screenshots/live_render_risk_ai.png)).
4. **Rescuer Campaign Builder + PrivacyShield + PawStudio (`/builder`):** Client Canvas QA, `[REDACTED_PHONE_MY]` redaction, and live campaign publishing verified.
5. **Simulated Checkout + `409` Guard (`/sponsor/checkout/cmp_tuah?amount=25`):** `RM25` ToyyibPay FPX `simulated_succeeded` + `Duplicate transaction rejected` (`HTTP 409`) verified ([live_render_checkout.png](../screenshots/live_render_checkout.png)).
6. **All Secondary Routes:** `/supporter`, `/rescuer`, `/sponsor-portal`, `/ledger`, `/transparency`, `/calculator`, `/privacy-security` rendered cleanly (`0` unexpected console errors, `0` failed requests).
7. **Mobile `390×844` Layout:** Navigation drawer opened cleanly with `0` horizontal overflow ([live_render_mobile.png](../screenshots/live_render_mobile.png)).
