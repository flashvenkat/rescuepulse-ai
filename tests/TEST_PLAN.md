# Test Plan — RescuePulse AI

> **License:** **CC BY 4.0**  
> **Automation Frameworks:** `pytest` (Backend API & Security Suite), `vitest` (Browser Privacy & Edge Utilities), `Playwright` Chromium Headless E2E, Python Notebook Cell Smoke Harness.

## 1. Test Coverage Matrix

| Workflow / Requirement | Verification Method | File Reference |
| --- | --- | --- |
| Health flags, `ALLOW_REAL_PAYMENTS=false`, Security headers | Pytest unit test | `tests/test_backend_api.py` (`test_health_and_demo_guardrails`) |
| RescueRisk AI fresh inputs + sparse missing-data warnings | Pytest unit test | `tests/test_backend_api.py` (`test_ml_assess_risk_fresh_and_missing_inputs`) |
| PrivacyShield redaction, RBAC unauth `401` / forbid `403`, missing human confirm `400` | Pytest + Vitest | `tests/test_backend_api.py`, `frontend/src/lib/__tests__/edge.test.ts` |
| Adoption inquiry logging, FPX fee calculation, failure sim, duplicate `409` idempotency | Pytest + Playwright | `tests/test_backend_api.py`, `scripts/04_e2e_playwright_and_screenshots.py` |
| Sponsor pool cap enforcement (`400`), admin RBAC review resolution, magic-byte upload block | Pytest | `tests/test_backend_api.py`, `tests/test_security_suite.py` |
| JWT `alg:none` & expiry rejection, SQLi parameterization, CSP headers, HTTP `429` rate limit | Pytest | `tests/test_security_suite.py` |
| Full 15-page React SPA routing, Browser ONNX Runtime Web WASM inference, Canvas PawStudio, mobile `390x844` drawer | Playwright Chromium | `scripts/04_e2e_playwright_and_screenshots.py` |
| Reproducible Kaggle Notebook execution end-to-end | Python cell harness | `scripts/05b_smoke_test_notebook.py` |
