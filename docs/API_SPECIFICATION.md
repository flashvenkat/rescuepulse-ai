# PHASE 3 — REST API SPECIFICATION (`RescuePulse AI`)

**Base Prefix:** `/api/v1`  
**Auth Header:** `Authorization: Bearer <token>` (PBKDF2 + HMAC-SHA256 demo token; RBAC enforced server-side)  
**Replay / Idempotency Headers:** `Idempotency-Key: <uuid>` (required on checkout), `X-Request-Timestamp` / `X-Request-Nonce` (optional replay protection)

| Method & Endpoint | Auth / Role | Request / Query | Response Summary | Safeguards |
|---|---|---|---|---|
| `GET /api/v1/health` | Public | None | Status, demo_mode=true, real_payments=false, model loaded flag, DB status | No secrets exposed |
| `POST /api/v1/auth/login` | Public | `{email, password}` | `{access_token, user: {id, name, role}}` | PBKDF2 constant-time verify, rate limited |
| `GET /api/v1/pets` | Public | `species, state, risk_band, search, sort` | Filtered list of active pets + campaign progress + simulated totals | Only PII-redacted text returned |
| `GET /api/v1/pets/{pet_id}` | Public | Path `pet_id` | Pet profile, milestones, calibrated risk, explanation, ledger entries | `404` on unknown ID |
| `POST /api/v1/pets` | `rescuer`, `admin` | Pet traits, story, milestones, target_myr, optional photo metadata | Created pet + campaign + PrivacyShield scan + duplicate image warning | Validates bounds, redacts PII, flags dup hashes |
| `POST /api/v1/ml/assess-risk` | Public (rate-limited) | Fresh pet attributes + text + optional photo metrics | Calibrated `prob_long_stay`, 95% CI / uncertainty, top drivers, missing-data warnings, profile tips, server latency ms | Strict Pydantic bounds, graceful missing-value handling |
| `POST /api/v1/ml/analyze-photo` | Public (rate-limited) | Multipart JPEG/PNG (`<= 5 MB`) | Sharpness, brightness, contrast, resolution, center-focus, SHA-256/dHash dup check | Magic-byte MIME verify, size cap, non-exec storage |
| `POST /api/v1/privacy/scan` | Public (rate-limited) | `{text}` | `{findings, redacted_text, counts_by_type}` | Deterministic regex, zero external upload |
| `POST /api/v1/campaigns/draft` | `rescuer`, `admin` | Structured pet info + care tags + target MYR | Suggested bilingual EN/BM title, structured story, care milestones, accessibility check, PrivacyShield scan | Field-locked template (zero hallucinated medical claims) |
| `POST /api/v1/inquiries` | Public / `supporter` | `{pet_id, inquirer_name, household_note}` | Simulated adoption inquiry receipt | Input length/HTML sanitization |
| `POST /api/v1/sponsorships/checkout` | `supporter`, `admin`, `rescuer` | `Idempotency-Key` + `{campaign_id, amount_myr, payment_rail, frequency, allocation_category, simulate_outcome}` | Simulated receipt, fee breakdown, updated campaign progress, optional sponsor match | Idempotent replay check, rate limit, `is_simulated=1` locked |
| `POST /api/v1/sponsorships/{id}/action` | Owner `supporter` or `admin` | `{action: 'cancel' | 'refund_sim' | 'update_pref'}` | Updated simulated sponsorship status + ledger update | Ownership check (`403` if another user) |
| `GET /api/v1/supporter/dashboard` | Authenticated | None | User's simulated sponsorships, monthly total, cancellation controls | Scoped to `current_user.id` |
| `GET /api/v1/ledger` | Public | `campaign_id`, `entry_type` | Combined transparent ledger separating simulated inflows, rescuer-reported expenses, and verified expenses | Read-only public transparency |
| `POST /api/v1/expenses` | `rescuer` (owner) or `admin` | `{campaign_id, category, description, amount_myr}` | Created expense marked `rescuer_reported` | Ownership verified, positive amount bounds |
| `GET /api/v1/sponsor/pools` & `POST /api/v1/sponsor/pools` | `sponsor`, `admin` | Budget cap, state filter, per-campaign cap, trigger action | Active CSR match pools & spending cap enforcement | Daily/total budget cap (`<= 10,000 MYR`) |
| `POST /api/v1/sponsor/allocate` | `sponsor`, `admin` | `{pool_id, campaign_id, action_type}` | Match allocation ledger entry if within remaining budget cap | Enforces `allocated + amt <= budget_cap` |
| `GET /api/v1/admin/review-queue` & `POST .../resolve` | **`admin` ONLY** | Status filter / `{decision, note}` | Suspicious-pattern queue (`IsolationForest` / duplicate hash / high velocity) | Strict `403` for non-admin roles, audit logged |
| `GET /api/v1/transparency/stats` | Public | None | Model card metrics, calibration bins, inference benchmarks, audit findings | No raw dataset records |
