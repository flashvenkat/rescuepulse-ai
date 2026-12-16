# RescuePulse AI — Production Security Audit Report (Hardened V2)

> **License:** **CC BY 4.0** | **Verification Date:** `2026-12-16` | **Automated Verification:** `14/14` passing in `pytest tests/ -v` (`test_security_suite.py` + `test_backend_api.py`).

## 1. Production Security Hardening Fixes Applied (Priority 6)

| Vulnerability / Control Gap | V1 Weak State | V2 Hardened Control | Verified Test |
| --- | --- | --- | --- |
| **Predictable Auth Secret Fallback** | Hardcoded static `"rescuepulse_local_dev_only..."` accepted regardless of `APP_ENV` / `DEMO_MODE`. | `validate_auth_secret()` fails closed (`RuntimeError`) in non-demo/production modes if `AUTH_SECRET_KEY` is missing, `<32` chars, low entropy (`<10` unique chars), or matches dev strings; dev fallback uses per-process `secrets.token_hex(32)`. | `test_fail_closed_production_secret_and_no_prod_demo_seeding` |
| **Demo Account Seeding in Production** | `init_and_seed()` seeded `.demo` passwords unconditionally on empty DBs. | Seeding demo accounts strictly gated on `DEMO_MODE and APP_ENV in ("development", "test", "ci")`; production DB initializes empty (`0` seeded backdoors). | Verified `0` users created when `APP_ENV="production"` |
| **Concurrent Transaction / Budget Races** | Unlocked read-then-write updates allowed CSR `budget_cap_myr` TOCTOU overspend or concurrent double-refund balance subtraction. | SQLite WAL + `busy_timeout=10s` + module `DB_WRITE_LOCK` + atomic conditional `UPDATE ... WHERE allocated + ? <= budget_cap` and `WHERE status = 'simulated_succeeded'` (`rowcount == 1`). | `test_concurrent_sponsor_budget_and_double_refund_atomicity` (`2/6` pool matches, `1/4` refund succeed cleanly) |
| **Demo Showcase Integrity** | Admin review rejection could hide shared demo seed listings (`pet_demo_*`). | Protected showcase seed IDs stay visible in `DEMO_MODE` even during public reviewer tests; non-owner edits blocked `403`. | `test_seed_isolation_and_path_traversal_blocked` |
| **XSS CSP & Static Traversal** | Allowed `'unsafe-inline'` and `'wasm-unsafe-eval'` in `script-src`; naive `candidate.exists()` static check. | Tightened to **`script-src 'self'`** (confirmed live when Playwright inline script injection was rejected cleanly!) and `candidate.resolve().is_relative_to(root_resolved)`. | `test_sqli_parameterization_and_csp_headers`, `test_seed_isolation_and_path_traversal_blocked` |
| **Auth, RBAC, Upload, Rate Limit & Supply Chain** | Checked | PBKDF2-SHA256 (`200k`), HS256 JWT (`alg:none` & expired blocked `401`), strict `require_roles` (`403`), JPEG/PNG magic-bytes (`400`), HTTP `429`, `ALLOW_REAL_PAYMENTS=false`, `0` prod `npm` vulns, `pip check` clean, `0` leaked secrets. | Full `test_security_suite.py` (`8/8` passing) |
