# Consolidated Automated Test Results (Audited V2)

All checks executed locally AFTER our final application and model changes:

| Suite | Command | Passed | Failed | Skipped | Duration / Notes |
| --- | --- | ---: | ---: | ---: | --- |
| **Backend API, Concurrency, Security & 120-Case Parity (`Pytest`)** | `pytest tests/ -v` | **14** | **0** | **0** | `9.50s` (`test_backend_api.py` `5`, `test_browser_server_parity.py` `1` covering `120` cases, `test_security_suite.py` `8`) |
| **Frontend Unit Tests (`Vitest`)** | `cd frontend && npm test` | **3** | **0** | **0** | `1.31s` (`PrivacyShield` `2` + `LightGBM Browser-50 JSON` evaluator `1`) |
| **TypeScript + Vite Production Build** | `cd frontend && npm run build` | **1** | **0** | **0** | `1.67s` (`283.01 KB` main JS / `90.31 KB` gz, zero WASM) |
| **Playwright Full Browser E2E** | `python scripts/04_e2e_playwright_and_screenshots.py` | **12** | **0** | **0** | All `12` user flows (`1280x840` + `390x844` mobile), `Pure JS LightGBM Browser-50` verified live (`0.0000` delta) |
| **`axe-core` WCAG 2.0 A/AA Accessibility Audit (`15` Routes)** | `python scripts/04b_axe_network_and_walkthrough.py` | **15** routes (`0` violations) | **0** | **0** | Verified `0` broken images, `1` `<h1>` each, tab focus, `DEMO MODE ACTIVE` banner, `1.35 MB` live walkthrough MP4 |
| **Isolated Clean-Checkout Build Test** | `python scripts/09_test_clean_checkout.py` | **1** | **0** | **0** | `11.88s` (`prepare_assets.py` -> `npm ci --offline` -> `vite build` -> FastAPI boot -> live inference) |
| **Portable Kaggle Notebook Smoke Test** | `python scripts/05b_smoke_test_notebook.py` | **5** code cells | **0** | **0** | `110.64s` against `petfinder-adoption-prediction` (`0.76393` nested OOF AUC) |
| **Docker Desktop Container Build** | `docker build -f deployment/Dockerfile ...` | **0** | **0** | **1** | **Skipped/Unverified:** Docker CLI v29.9.3 exists, Docker Desktop daemon not running (`//./pipe/dockerDesktopLinuxEngine` offline) |

*Explicit Scope Disclosure:* Tests run against isolated local temporary SQLite databases and Playwright headless Chromium; Kaggle Cloud remote runtime execution, live Volunteer Pilot surveys (`n = 0`), and live Docker daemon build remain explicitly unexecuted.
