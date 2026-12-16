# Security & Parity Regression Test Results (V2)

Verified via `pytest tests/ -v` (**14/14 PASSED in `9.50s`**, `0` failures, `0` skipped):

| Test Function | Security / Correctness Verification | Outcome |
| --- | --- | --- |
| `test_fail_closed_production_secret_and_no_prod_demo_seeding` | Rejects missing/weak/dev `AUTH_SECRET_KEY` in prod/non-demo; unique CSPRNG dev key; `0` demo users seeded in prod | **PASSED** |
| `test_concurrent_sponsor_budget_and_double_refund_atomicity` | 6 concurrent CSR pool allocations capped cleanly (`2x 200, 4x 400`); 4 concurrent refunds bounded (`1x 200, 3x 409`) | **PASSED** |
| `test_seed_isolation_and_path_traversal_blocked` | Shared demo showcase pets protected; `/../../backend/app/config.py` static traversal leak prevented | **PASSED** |
| `test_jwt_tampering_alg_none_and_expired_rejected` | Rejects `alg:none`, payload role escalation, and expired tokens (`401`) | **PASSED** |
| `test_rbac_privilege_boundaries` | Cross-role authorization blocked cleanly across `supporter`, `rescuer`, `sponsor`, `admin` (`403`) | **PASSED** |
| `test_sqli_parameterization_and_csp_headers` | SQLi payloads neutralized; `script-src 'self'` CSP, `X-Frame-Options: DENY`, `nosniff` verified | **PASSED** |
| `test_file_upload_spoofing_and_rate_limiting` | Fake HTML `.jpg` & empty `.png` blocked (`400`); rate limit returns `HTTP 429` cleanly | **PASSED** |
| `test_payment_integrity_and_zero_secrets_exposed` | Confirms `allow_real_payments=False`, missing/negative checks, cross-user cancel `403` | **PASSED** |
| `test_browser_server_120_fresh_input_parity` | Bit-exact (`max_abs_diff = 0.0000`) parity between Python CPU & TypeScript `edgeMl.ts` across `120` fresh inputs | **PASSED** |
| `test_backend_api.py` (all `5` integration tests) | Health, Risk AI fresh & sparse warnings, PrivacyShield redaction, Checkout + `409` idempotency, Sponsor caps & Photo QA | **PASSED** |
