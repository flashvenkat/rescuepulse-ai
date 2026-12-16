# RescuePulse AI — System Architecture (Audited V2)

See visual diagrams [`docs/SYSTEM_ARCHITECTURE.png`](SYSTEM_ARCHITECTURE.png) and [`docs/DATA_FLOW_DIAGRAM.png`](DATA_FLOW_DIAGRAM.png).

## 1. Thin Client Layer (`frontend/` — React 19 + TypeScript + Vite)
- **Zero-ML Landing Footprint:** Root shell loads only Landing UI + Core Router (`283 KB` JS raw / `90.3 KB` gzip + `26 KB` CSS / `5.8 KB` gzip + `~401 KB` quantized pet portraits). Secondary 14 routes load asynchronously via `React.lazy`.
- **Browser Edge AI (`edgeMl.ts` + `edgeCv.ts`):** When visiting `/risk-ai` or `/builder`, HTML5 Canvas computes 11 brightness/contrast/Laplacian sharpness/center-focus features locally (`$0` server GPU), and `edgeMl.ts` lazily fetches `/models/rescue_risk_browser_lgbm.json` (`27.97 KB` gzipped over HTTP wire) to run bit-exact (`0.0000` diff) inference in `<1 ms` warm JS (`1.5 KB` `rescue_risk_lr50_fallback.json` backup).

## 2. Fail-Closed Backend API (`backend/app/` — FastAPI + Python 3.12)
- **Security & Compression Middleware:** `GZipMiddleware` (`>=500 B`), `CORSMiddleware`, strict `script-src 'self'` CSP, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, immutable cache headers on hashed `/assets/`, and sliding-window `HTTP 429` rate limiter.
- **ML Serving (`ml_service.py`):** Scores identical `50` features via `lightgbm_browser50.joblib` + `isotonic_calibrator_lgb50.joblib`, adding local perturbation explanations and non-circular auxiliary injury/rescuer pattern screens.
- **Transactional Integrity (`db.py` & `main.py`):** SQLite in WAL mode with `busy_timeout=10s`, `DB_WRITE_LOCK`, mandatory `Idempotency-Key` uniqueness (`HTTP 409`), atomic sponsor cap/refund conditional `UPDATE`s, `ALLOW_REAL_PAYMENTS=false`, and PrivacyShield (`P=1.00, R=1.00, F1=1.00` synthetic) human-review publishing gates.
